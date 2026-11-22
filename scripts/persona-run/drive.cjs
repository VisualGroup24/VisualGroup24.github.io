/*
 * HK Housing Atlas persona runner.
 *
 * Drives the real UI in Chromium through the three-stage journey for each
 * persona in a scenario file: fills the brief rail, chooses buy or rent, picks
 * a district, applies shortlist filters, opens an estate profile and stars
 * estates. Records every stage as JSON and screenshots.
 *
 * Usage: node drive.cjs <scenario.json> [--out <dir>] [--base <url>]
 *                                    [--browser <path>] [--headed] [--quiet]
 */
const fs = require("fs");
const os = require("os");
const path = require("path");
const puppeteer = require("puppeteer-core");

const DEFAULT_BASE = "http://127.0.0.1:5173";
const RUNS_ROOT = path.resolve(__dirname, "runs");
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function parseArgs(argv) {
  const options = { scenario: null, out: null, base: DEFAULT_BASE, browser: null, headed: false, quiet: false };
  const valueAfter = (name) => {
    const value = argv[++i];
    if (value === undefined || value.startsWith("-")) throw new Error(`${name} requires a value`);
    return value;
  };
  let i = 0;
  for (; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--out") options.out = valueAfter("--out");
    else if (arg === "--base") options.base = valueAfter("--base");
    else if (arg === "--browser") options.browser = valueAfter("--browser");
    else if (arg === "--headed") options.headed = true;
    else if (arg === "--quiet") options.quiet = true;
    else if (arg.startsWith("-")) throw new Error(`unknown option: ${arg}`);
    else if (!options.scenario) options.scenario = arg;
    else throw new Error(`unexpected argument: ${arg}`);
  }
  if (!options.scenario) {
    throw new Error(
      "usage: node drive.cjs <scenario.json> [--out <dir>] [--base <url>] [--browser <path>] [--headed] [--quiet]",
    );
  }
  return options;
}

/** Find a Chromium binary: explicit path, env vars, Puppeteer cache, then system Chrome/Edge. */
function findBrowser(explicit) {
  const checked = [];
  const exists = (candidate) => {
    if (!candidate) return false;
    checked.push(candidate);
    return fs.existsSync(candidate);
  };

  if (explicit) {
    if (!fs.existsSync(explicit)) throw new Error(`no browser at ${explicit}`);
    return { path: explicit, origin: "explicit" };
  }
  for (const name of ["CHROME_PATH", "PUPPETEER_EXECUTABLE_PATH"]) {
    if (exists(process.env[name])) return { path: process.env[name], origin: `$${name}` };
  }

  const caches = [
    process.env.PUPPETEER_CACHE_DIR,
    path.join(os.homedir(), ".cache", "puppeteer"),
    path.join(process.cwd(), ".cache", "puppeteer"),
  ].filter(Boolean);
  for (const cache of caches) {
    const chromeDir = path.join(cache, "chrome");
    if (!fs.existsSync(chromeDir)) continue;
    for (const build of fs.readdirSync(chromeDir).sort().reverse()) {
      const candidates = [
        path.join(chromeDir, build, "chrome-win64", "chrome.exe"),
        path.join(chromeDir, build, "chrome-win32", "chrome.exe"),
        path.join(chromeDir, build, "chrome-mac-arm64", "Google Chrome for Testing.app", "Contents", "MacOS", "Google Chrome for Testing"),
        path.join(chromeDir, build, "chrome-mac-x64", "Google Chrome for Testing.app", "Contents", "MacOS", "Google Chrome for Testing"),
        path.join(chromeDir, build, "chrome-linux64", "chrome"),
      ];
      for (const candidate of candidates) {
        if (exists(candidate)) return { path: candidate, origin: `puppeteer cache (${cache})` };
      }
    }
  }

  const platform = process.platform;
  const system = [];
  if (platform === "win32") {
    const programFiles = process.env["PROGRAMFILES"] || "C:\\Program Files";
    const programFilesX86 = process.env["PROGRAMFILES(X86)"] || "C:\\Program Files (x86)";
    const localAppData = process.env.LOCALAPPDATA || "";
    system.push(
      path.join(programFiles, "Google", "Chrome", "Application", "chrome.exe"),
      path.join(programFilesX86, "Google", "Chrome", "Application", "chrome.exe"),
      path.join(localAppData, "Google", "Chrome", "Application", "chrome.exe"),
      path.join(programFiles, "Microsoft", "Edge", "Application", "msedge.exe"),
      path.join(programFilesX86, "Microsoft", "Edge", "Application", "msedge.exe"),
    );
  } else if (platform === "darwin") {
    system.push(
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
      "/Applications/Chromium.app/Contents/MacOS/Chromium",
      "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    );
  } else {
    system.push(
      "/usr/bin/google-chrome",
      "/usr/bin/google-chrome-stable",
      "/usr/bin/chromium",
      "/usr/bin/chromium-browser",
      "/usr/bin/microsoft-edge",
    );
  }
  for (const candidate of system) {
    if (exists(candidate)) return { path: candidate, origin: "system install" };
  }

  throw new Error(
    "No Chromium found. Install Chrome/Edge, set CHROME_PATH, or pass --browser <path>.\nChecked:\n  " +
      checked.join("\n  "),
  );
}

/** Wait until the stage has rendered its charts and left the loading skeletons. */
async function settle(page, minCanvases = 1) {
  await page
    .waitForFunction((n) => document.querySelectorAll(".panel canvas").length >= n, { timeout: 25000 }, minCanvases)
    .catch(() => {});
  await page
    .waitForFunction(() => !document.querySelector(".animate-pulse"), { timeout: 25000 })
    .catch(() => {});
  await sleep(700);
}

/** Set a React-controlled input/select through the native setter, then notify React. */
async function setValue(page, selector, value) {
  const ok = await page.$eval(
    selector,
    (element, next) => {
      const proto = element instanceof HTMLSelectElement ? HTMLSelectElement.prototype : HTMLInputElement.prototype;
      const setter = Object.getOwnPropertyDescriptor(proto, "value").set;
      setter.call(element, String(next));
      element.dispatchEvent(new Event("input", { bubbles: true }));
      element.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    },
    value,
  );
  if (!ok) throw new Error(`could not set ${selector}`);
  await sleep(120);
}

/** Click the first element matching `selector` whose text contains `text`. */
async function clickText(page, selector, text) {
  const ok = await page.evaluate(
    (sel, needle) => {
      const element = [...document.querySelectorAll(sel)].find((candidate) =>
        (candidate.innerText || candidate.textContent || "").trim().toLowerCase().includes(needle.toLowerCase()),
      );
      if (!element) return false;
      element.click();
      return true;
    },
    selector,
    text,
  );
  if (!ok) throw new Error(`click target not found: ${selector} :: ${text}`);
  await sleep(200);
}

/** Read the visible stage: header, rail, KPIs, panels, table, filters and layout. */
async function snapshot(page) {
  return page.evaluate(() => {
    const tidy = (value) =>
      (value || "")
        .replace(/\s+\n/g, "\n")
        .replace(/\n{3,}/g, "\n\n")
        .trim();
    const stage = document.querySelector(".stage");
    const railText = tidy(document.querySelector(".rail")?.innerText);
    return {
      url: location.pathname + location.search,
      title: document.title,
      header: tidy(document.querySelector(".stage-header")?.innerText),
      rail: railText,
      kpis: [...document.querySelectorAll(".kpi-strip .stat")].map((element) => ({
        label: tidy(element.querySelector(".stat-label")?.innerText),
        value: tidy(element.querySelector(".stat-value")?.innerText),
        delta: tidy(element.querySelector(".stat-delta")?.innerText),
        tone: element.querySelector(".stat-delta")?.className || "",
      })),
      panels: [...document.querySelectorAll(".panel")].map((panel) => ({
        title: tidy(panel.querySelector(".panel-title")?.innerText),
        subtitle: tidy(panel.querySelector(".panel-sub")?.innerText),
        body: tidy(panel.querySelector(".panel-body")?.innerText).slice(0, 2500),
        footer: tidy(panel.querySelector(".panel-footer")?.innerText),
      })),
      table: [...document.querySelectorAll(".data-table tbody tr")].map((row) =>
        [...row.querySelectorAll("td")].map((cell) => tidy(cell.innerText)),
      ),
      shortlisted: (railText.match(/(\d+)\s+shortlisted/) || [])[1] ?? null,
      filters: Object.fromEntries(
        [...document.querySelectorAll(".stage-actions select")].map((select) => [
          select.getAttribute("aria-label"),
          select.value,
        ]),
      ),
      layout: {
        stageScrollHeight: stage?.scrollHeight,
        stageClientHeight: stage?.clientHeight,
        docScrollHeight: document.documentElement.scrollHeight,
        innerHeight: window.innerHeight,
        scrollWidth: document.documentElement.scrollWidth,
        innerWidth: window.innerWidth,
        canvases: document.querySelectorAll(".panel canvas").length,
      },
    };
  });
}

function validatePersona(persona, index) {
  if (!persona.id) throw new Error(`persona ${index}: missing "id"`);
  if (persona.tenure !== "buy" && persona.tenure !== "rent") {
    throw new Error(`persona ${persona.id}: tenure must be "buy" or "rent"`);
  }
  if (!Number.isFinite(persona.income) || !Number.isFinite(persona.size)) {
    throw new Error(`persona ${persona.id}: "income" and "size" must be numbers`);
  }
}

async function runPersona(browser, persona, run) {
  validatePersona(persona, run.index);
  const outDir = run.outDir;
  const page = await browser.newPage();
  const errors = [];
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(`console: ${message.text()}`);
  });
  page.on("pageerror", (error) => errors.push(`pageerror: ${error.message}`));
  page.on("requestfailed", (request) =>
    errors.push(`requestfailed: ${request.url()} ${request.failure()?.errorText}`),
  );

  const viewport = persona.viewport || run.scenario.viewport || { w: 1440, h: 900 };
  await page.setViewport({
    width: viewport.w,
    height: viewport.h,
    deviceScaleFactor: persona.scale || run.scenario.scale || 1.5,
  });

  const shots = [];
  const shot = async (name) => {
    const file = path.join(outDir, `${persona.id}-${name}.png`);
    await page.screenshot({ path: file });
    shots.push(file);
    return file;
  };

  const record = {
    id: persona.id,
    persona: {
      name: persona.name,
      profile: persona.profile,
      tenure: persona.tenure,
      income: persona.income,
      size: persona.size,
      district: persona.district ?? null,
    },
    applied: null,
    stages: {},
    errors,
    shots,
  };

  try {
    // Welcome
    await page.goto(`${run.base}/`, { waitUntil: "networkidle2" });
    await page.waitForSelector(".welcome", { timeout: 20000 });
    await sleep(500);
    record.stages.home = await snapshot(page);
    await shot("01-home");

    // Stage 1: fill the rail, then make the choice in the decision panel.
    await page.click(".welcome-actions a");
    await page.waitForFunction(() => location.pathname === "/market", { timeout: 15000 });
    await settle(page, 3);

    await setValue(page, "#rail-income", persona.income);
    await setValue(page, "#rail-size", persona.size);
    await clickText(page, ".choice", persona.tenure === "rent" ? "I'll rent" : "I'll buy");
    await settle(page, 3);

    if (persona.tenure === "rent") {
      if (persona.rti !== undefined) {
        await clickText(page, '[aria-label="Rent-to-income cap"] button', `${persona.rti}%`);
      }
    } else {
      if (persona.deposit !== undefined) {
        await setValue(page, "#rail-deposit", persona.deposit);
        await setValue(page, '[aria-label="Deposit percentage"]', persona.deposit);
      }
      if (persona.rate !== undefined) await setValue(page, "#rail-rate", persona.rate);
      if (persona.years !== undefined) await setValue(page, "#rail-years", persona.years);
      if (persona.dsr !== undefined) {
        await clickText(page, '[aria-label="Debt servicing ratio cap"] button', `${persona.dsr}%`);
      }
    }
    await settle(page, 3);

    record.applied = await page.evaluate(() => ({
      income: document.querySelector("#rail-income")?.value,
      size: document.querySelector("#rail-size")?.value,
      rate: document.querySelector("#rail-rate")?.value,
      rail: document.querySelector(".rail")?.innerText,
    }));
    if (persona.income > 0 && String(persona.income) !== record.applied.income) {
      throw new Error(`income did not apply: wanted ${persona.income}, input shows ${record.applied.income}`);
    }
    record.stages.market = await snapshot(page);
    await shot("02-market");

    // Stage 2: select the district and comparison, optionally filter the map.
    await page.click(".next-cta");
    await page.waitForFunction(() => location.pathname === "/explore", { timeout: 15000 });
    await settle(page, 4);

    if (persona.district) {
      await setValue(page, "#rail-district", persona.district);
      await sleep(400);
    }
    if (persona.compare) {
      await page.select('[aria-label="Comparison district"]', persona.compare);
      await sleep(300);
    }
    await settle(page, 4);
    record.stages.explore = await snapshot(page);
    await shot("03-explore");

    if (persona.inBudgetOnly) {
      await clickText(page, ".stage-actions button", "In budget");
      await settle(page, 4);
      record.stages.exploreBudget = await snapshot(page);
      await shot("03b-explore-in-budget");
    }

    // Stage 3: filter, open profiles and star the visit list.
    await page.click(".next-cta");
    await page.waitForFunction(() => location.pathname === "/shortlist", { timeout: 15000 });
    await settle(page, 2);

    const setFilter = async (label, value) => {
      await page.select(`[aria-label="${label}"]`, String(value));
      await sleep(400);
    };
    if (persona.ageBand) await setFilter("Age band", persona.ageBand);
    if (persona.mtrBand) await setFilter("MTR walk band", persona.mtrBand);
    if (persona.minVolume) await setFilter("Minimum transactions", persona.minVolume);
    if (persona.sort) await setFilter("Sort estates", persona.sort);
    if (persona.capChoice) await setFilter("Budget cap", persona.capChoice);
    await settle(page, 2);

    const visitRows = persona.visitRows ?? [0];
    const visited = [];
    for (const index of visitRows) {
      const row = (await page.$$(".data-table tbody tr"))[index];
      if (!row) continue;
      await row.click();
      await sleep(350);
      const star = await row.$("button");
      if (star) {
        await star.click();
        await sleep(250);
      }
      const name = await row.evaluate((element) => element.querySelector("td")?.innerText);
      if (name) visited.push(name);
    }
    await settle(page, 2);

    record.stages.shortlist = await snapshot(page);
    record.stages.shortlist.visited = visited;
    record.stages.shortlist.requestedFilters = {
      ageBand: persona.ageBand ?? "any",
      mtrBand: persona.mtrBand ?? "any",
      minVolume: persona.minVolume ?? 3,
      sort: persona.sort ?? "volume",
      capChoice: persona.capChoice ?? "auto",
    };
    await shot("04-shortlist");

    const profile = await page.$(".shortlist-profile");
    if (profile) {
      const file = path.join(outDir, `${persona.id}-05-profile.png`);
      await profile.screenshot({ path: file });
      shots.push(file);
    }
  } catch (error) {
    record.error = error.message;
    record.stack = error.stack;
    try {
      await shot("99-error");
    } catch {
      // The page may already be gone; the recorded error is enough.
    }
  } finally {
    await page.close();
  }

  return record;
}

function loadScenario(file) {
  const scenarioPath = path.resolve(process.cwd(), file);
  if (!fs.existsSync(scenarioPath)) throw new Error(`scenario not found: ${scenarioPath}`);
  const scenario = JSON.parse(fs.readFileSync(scenarioPath, "utf8"));
  if (!Array.isArray(scenario.personas) || scenario.personas.length === 0) {
    throw new Error(`scenario ${scenarioPath}: "personas" must be a non-empty array`);
  }
  const outName =
    scenario.outName || path.basename(scenarioPath, path.extname(scenarioPath)).replace(/[^\w.-]+/g, "-");
  return { scenario, scenarioPath, outName };
}

(async () => {
  const options = parseArgs(process.argv.slice(2));
  const { scenario, scenarioPath, outName } = loadScenario(options.scenario);
  const outDir = path.resolve(options.out || path.join(RUNS_ROOT, outName));
  fs.mkdirSync(outDir, { recursive: true });

  const browserInfo = findBrowser(options.browser);
  if (!options.quiet) {
    console.log(`scenario: ${scenarioPath}`);
    console.log(`app:      ${options.base}`);
    console.log(`browser:  ${browserInfo.path} (${browserInfo.origin})`);
    console.log(`output:   ${outDir}\n`);
  }

  const browser = await puppeteer.launch({
    executablePath: browserInfo.path,
    headless: !options.headed,
    args: ["--no-sandbox", "--disable-dev-shm-usage", "--lang=en-HK"],
  });

  const startedAt = new Date().toISOString();
  const results = [];
  try {
    for (let index = 0; index < scenario.personas.length; index += 1) {
      const persona = scenario.personas[index];
      if (!options.quiet) console.log(`[${index + 1}/${scenario.personas.length}] ${persona.id}`);
      let record;
      try {
        record = await runPersona(browser, persona, { scenario, outDir, base: options.base, index });
      } catch (error) {
        record = {
          id: persona.id || `persona-${index + 1}`,
          persona: { name: persona.name, profile: persona.profile, tenure: persona.tenure },
          stages: {},
          errors: [],
          shots: [],
          error: error.message,
          stack: error.stack,
        };
      }
      results.push(record);
      const shortlist = record.stages.shortlist;
      if (!options.quiet) {
        console.log(
          `    errors: ${record.errors.length}` +
            (shortlist
              ? ` | estates: ${shortlist.kpis?.[0]?.value ?? "—"}` +
                ` | starred: ${shortlist.visited?.length ?? 0}` +
                ` | filters: ${JSON.stringify(shortlist.requestedFilters)}`
              : ""),
        );
      }
    }
  } finally {
    await browser.close();
  }

  const report = {
    scenario: scenarioPath,
    base: options.base,
    startedAt,
    finishedAt: new Date().toISOString(),
    personas: results,
  };
  const reportFile = path.join(outDir, "report.json");
  fs.writeFileSync(reportFile, JSON.stringify(report, null, 2));

  const failed = results.filter((record) => record.error);
  console.log(`\nwrote ${reportFile}`);
  if (failed.length) {
    console.error(`${failed.length} persona(s) failed: ${failed.map((record) => record.id).join(", ")}`);
    process.exitCode = 1;
  }
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
