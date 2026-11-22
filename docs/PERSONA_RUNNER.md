# Persona runner

`scripts/persona-run/drive.cjs` drives the real HK Housing Atlas UI in Chromium
for a list of personas. It does not stub data or call the stores directly: it
opens the app, types into the brief rail, clicks **I'll buy** / **I'll rent**,
selects a district, applies the shortlist filters, opens estate profiles and
stars estates — then records what each stage showed and saves screenshots.

Use it to:

- walk the three-stage journey as a specific kind of buyer or tenant;
- capture evidence for a UX review or a change to the journey;
- check that both tenure variants still render and that the one-screen layout
  holds at a given viewport;
- reproduce an empty shortlist or a filter combination that returns no rows.

It is not a replacement for the Vitest unit tests or the production build; it is
an end-to-end, data-dependent walkthrough. It needs the app running and it has
no assertions of its own — you read `report.json` (or diff two runs).

## Requirements

- Node.js 18+ (tested on 24).
- The app's dependencies and data are built (`scripts/setup.ps1`,
  `scripts/build-data.ps1`) and the app runs at `http://127.0.0.1:5173`.
- A Chromium browser: Chrome, Edge, or a Puppeteer browser cache. `drive.cjs`
  looks in `CHROME_PATH` / `PUPPETEER_EXECUTABLE_PATH`, the Puppeteer cache,
  then the usual Chrome/Edge install locations.

## Install

One dependency, `puppeteer-core` (no browser download):

```powershell
cd visualProject
npm install --prefix scripts/persona-run
```

## Run

Start the app in one terminal:

```powershell
cd visualProject
powershell -File scripts\dev.ps1     # http://127.0.0.1:5173
```

Then run a scenario from another:

```powershell
cd visualProject
node scripts\persona-run\drive.cjs scripts\persona-run\scenarios\two-personas.json
```

or from inside the runner folder:

```powershell
cd visualProject\scripts\persona-run
node drive.cjs scenarios\two-personas.json
```

The default output is `<repo>/scripts/persona-run/runs/<outName>/` regardless of
the working directory. `--out` is resolved from the current directory, so from
the repo root:

```powershell
node scripts\persona-run\drive.cjs scripts\persona-run\scenarios\edge-cases.json --out scripts\persona-run\runs\2026-11-20-edge
```

Run against a production preview or a deployed build with `--base`:

```powershell
npm --prefix app run build
npm --prefix app run preview -- --port 4173
node scripts\persona-run\drive.cjs scripts\persona-run\scenarios\two-personas.json --base http://127.0.0.1:4173
```

### Options

| Option | Meaning |
|---|---|
| `<scenario.json>` | Required. Scenario file, resolved from the current directory. |
| `--out <dir>` | Output directory, resolved from the current directory. Default `<repo>/scripts/persona-run/runs/<outName>`. |
| `--base <url>` | App URL. Default `http://127.0.0.1:5173`. |
| `--browser <path>` | Explicit Chromium executable. |
| `--headed` | Show the browser instead of headless. |
| `--quiet` | Suppress per-persona progress; still writes the report and a final line. |

Exit code is `1` if any persona failed (the failure is recorded and the run
continues with the next persona), `0` otherwise.

## What a run does

For each persona, in order:

1. Opens `/`, waits for the welcome page, screenshots it.
2. Clicks **Start exploring** → `/market`, waits for the charts and KPI strip.
3. Sets **household income** and **flat size** through the rail inputs.
4. Clicks the stage-1 choice card (**I'll buy** / **I'll rent**).
5. Sets the path terms: deposit / rate / loan term / DSR for buyers, the
   rent-to-income cap for tenants.
6. Verifies the income actually reached the rail (guards against a React
   controlled-input miss) and screenshots stage 1.
7. Clicks the stage-1 CTA → `/explore`, selects the district in the rail, sets
   the comparison district, optionally toggles **In budget**, screenshots.
8. Clicks the stage-2 CTA → `/shortlist`, applies Age / MTR / transactions /
   sort / cap filters in that order, then for each index in `visitRows` clicks
   the row, clicks its star and records the estate name.
9. Screenshots the full shortlist and the estate profile panel, then closes the
   page and moves to the next persona.

Every persona gets a fresh page, so the brief starts at defaults; the theme is
the only thing that can carry over (`localStorage`). The app's shortlist is
session-only, so stars are not expected to survive a reload (see
[Limitations](#limitations)).

## Scenario file

A scenario is a JSON object with a shared viewport and a non-empty `personas`
array:

```json
{
  "outName": "two-personas",
  "viewport": { "w": 1440, "h": 900 },
  "scale": 1.5,
  "personas": [
    {
      "id": "kwok-buyer",
      "name": "Kwok family",
      "profile": "First-time buyers, one child, HK$58k/mo, 520 ft², 35% deposit, 30 years, DSR 40%",
      "tenure": "buy",
      "income": 58000,
      "size": 520,
      "deposit": 35,
      "rate": 3.875,
      "years": 30,
      "dsr": 40,
      "district": "J",
      "compare": "G",
      "visitRows": [0, 1, 2]
    },
    {
      "id": "fernandes-renter",
      "name": "Fernandes family",
      "profile": "Renters, two children, HK$60k/mo, 600 ft², RTI 40%",
      "tenure": "rent",
      "income": 60000,
      "size": 600,
      "rti": 40,
      "district": "R",
      "compare": "P",
      "ageBand": "20-39",
      "mtrBand": "<=10",
      "minVolume": 5,
      "sort": "value",
      "visitRows": [0, 1]
    }
  ]
}
```

### Scenario fields

| Field | Default | Notes |
|---|---|---|
| `outName` | scenario filename | Folder under `runs/` unless `--out` is passed. |
| `viewport` | `{ "w": 1440, "h": 900 }` | CSS pixels. `1360 × 735` is the one-screen reference size. |
| `scale` | `1.5` | `deviceScaleFactor`; 2 gives crisper screenshots. |
| `personas` | — | Required, non-empty array. |

### Persona fields

| Field | Required | Notes |
|---|---|---|
| `id` | yes | Used in screenshot filenames; keep it filename-safe. |
| `name`, `profile` | no | Copied into the report for context. |
| `tenure` | yes | `"buy"` or `"rent"`. |
| `income` | yes | Monthly household income, HK$. |
| `size` | yes | Flat size in ft². |
| `deposit` | buy | Deposit %, 0–95. |
| `rate` | buy | Mortgage rate %, e.g. `3.875` or `4.125`. |
| `years` | buy | Loan term; the UI options are 10/15/20/25/30/35/40. |
| `dsr` | buy | `40`, `50` or `60`. |
| `rti` | rent | `30`, `40` or `50`. |
| `district` | no | District code for stages 2 and 3; see below. |
| `compare` | no | Comparison district code for stage 2. |
| `inBudgetOnly` | no | Toggles the stage-2 **In budget** filter after the first screenshot. |
| `ageBand` | no | `any` (default), `<10`, `10-19`, `20-39`, `40+`. |
| `mtrBand` | no | `any` (default), `<=5`, `<=10`, `>10`. |
| `minVolume` | no | `1`, `3` (default), `5`, `10`. |
| `sort` | no | `value` (default), `yield`, `age`, `volume`. |
| `capChoice` | no | `auto` (default) or a preset; see below. |
| `visitRows` | no | `[0]` by default. Zero-based indexes into the visible top-15 table after filtering. Each is clicked (opens the profile) and starred. |
| `viewport`, `scale` | no | Per-persona overrides of the scenario values. |

Buy-only fields are ignored for `rent` personas and vice versa. Numbers are
clamped by the app, so an out-of-range value quietly becomes the nearest valid
one; the report's `applied` block shows what the rail actually held.

### District codes

| Code | District | Code | District |
|---|---|---|---|
| `A` | Central and Western | `K` | Tsuen Wan |
| `B` | Wan Chai | `L` | Tuen Mun |
| `C` | Eastern | `M` | Yuen Long |
| `D` | Southern | `N` | North |
| `E` | Yau Tsim Mong | `P` | Tai Po |
| `F` | Sham Shui Po | `Q` | Sai Kung |
| `G` | Kowloon City | `R` | Sha Tin |
| `H` | Wong Tai Sin | `S` | Kwai Tsing |
| `J` | Kwun Tong | `T` | Islands |

Use a code from the table; the rail select rejects anything else.

### Cap presets

- Buy: `auto`, `4000000`, `6000000`, `8000000`, `12000000`, `0` (none).
- Rent: `auto`, `10000`, `15000`, `20000`, `0` (none).

## Output

```
scripts/persona-run/runs/two-personas/
  kwok-buyer-01-home.png
  kwok-buyer-02-market.png
  kwok-buyer-03-explore.png
  kwok-buyer-04-shortlist.png
  kwok-buyer-05-profile.png
  fernandes-renter-01-home.png
  ...
  report.json
```

`03b-explore-in-budget.png` appears when `inBudgetOnly` is set. `99-error.png`
is written when a persona throws.

`report.json` is the captured evidence:

```json
{
  "scenario": "...\\scenarios\\two-personas.json",
  "base": "http://127.0.0.1:5173",
  "startedAt": "2026-11-20T...",
  "finishedAt": "2026-11-20T...",
  "personas": [
    {
      "id": "kwok-buyer",
      "persona": { "name": "...", "tenure": "buy", "income": 58000, "size": 520, "district": "J" },
      "applied": { "income": "58000", "size": "520", "rate": "3.88", "rail": "..." },
      "stages": {
        "home": { "url": "/", "kpis": [], "panels": [], "layout": { "docScrollHeight": 900, "innerHeight": 900 } },
        "market": { "url": "/market?tenure=buy&income=58000...", "header": "...", "rail": "...", "kpis": [], "panels": [] },
        "explore": { "url": "/explore?...", "kpis": [], "panels": [] },
        "exploreBudget": { "...": "only with inBudgetOnly" },
        "shortlist": {
          "url": "/shortlist?...",
          "kpis": [],
          "panels": [],
          "table": [["Laguna City", "Kwun Tong", "HK$12,332", "3.50%", "36", "4", "37", "★"]],
          "filters": { "Age band": "any", "MTR walk band": "any", "Budget cap": "auto", "Sort estates": "volume" },
          "visited": ["Laguna City", "Amoy Gardens", "Telford Gardens"],
          "requestedFilters": { "ageBand": "any", "mtrBand": "any", "minVolume": 3, "sort": "volume", "capChoice": "auto" }
        }
      },
      "errors": [],
      "shots": ["..."]
    }
  ]
}
```

Useful fields:

- `stages.<stage>.kpis` — the six KPI cells as `{ label, value, delta, tone }`.
- `stages.<stage>.panels` — each panel's title, subtitle, first 2,500 characters
  of body text and footer. Chart pixels are not in the report; use the
  screenshots.
- `stages.shortlist.table` — the visible top-15 rows, cell by cell.
- `stages.shortlist.visited` — the estates that were clicked and starred.
- `stages.shortlist.filters` — what the controls held after the run;
  `requestedFilters` records what the scenario asked for, so you can spot a
  value that was clamped or ignored.
- `stages.<stage>.layout` — `stageScrollHeight`, `stageClientHeight`,
  `docScrollHeight`, `innerWidth/Height`, `scrollWidth`. For the one-screen
  guarantee, `stageScrollHeight === stageClientHeight` and
  `docScrollHeight === innerHeight` (the stage is the viewport minus the 48 px
  top bar).
- `errors` — console errors, page errors and failed requests for that persona.
  A clean run is `[]`.

## Writing a persona

1. Start from the household, not the district: income, flat size, deposit or
   rent-to-income cap, then let the budget ceiling fall out.
2. Pick a district the person would actually consider, and a comparison they
   would weigh (e.g. Kwun Tong vs Kowloon City).
3. Keep `visitRows` within the number of rows you expect. Extra indexes are
   ignored; if filters remove everything, no rows open and `visited` is empty —
   which is a valid result for a dead-end persona.
4. Two or three personas per scenario keep a run under a couple of minutes
   (roughly 25–40 s each, depending on chart loading).
5. Copy `scenarios/two-personas.json` as the starting point.

### Recipes

**Empty state.** Use a constrained renter (e.g. HK$32k, 350 ft², RTI 40% in
Eastern) and check `stages.shortlist.kpis[0].value === "0"`, an empty `table`
and a non-empty `stages.shortlist.panels[1].body` reading "No matching
estates."

**Tenure parity.** Run the same income and size once with `tenure: "buy"` and
once with `"rent"`; compare column headers in `table` and the KPI labels.

**Filter stress.** Run the same persona with `mtrBand` alone, `ageBand` alone,
and both; compare the "Estates matching" KPI. This is how null MTR values
silently reduce the set.

**Layout.** Set `viewport` to `1360 × 735` and assert the `layout` fields. The
Methods page scrolls inside its main column and the welcome page is allowed to
scroll at short viewports; the three stages should not.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `No Chromium found` | Install Chrome/Edge, set `CHROME_PATH`, or pass `--browser`. The error lists every path it checked. |
| Timeout waiting for `.welcome` | The app is not running, or `--base` points at the wrong port. Start `scripts\dev.ps1`. |
| Timeout waiting for charts | Data is missing (`app/public/data/latest/`) or the app is stuck loading. Build data first; check the page manually. |
| `income did not apply` | The rail input changed (id/selector drift) or React did not receive the event. Inspect `#rail-income` and `setValue`. |
| `click target not found: .choice` | Stage 1 did not finish loading, or the choice card copy changed. |
| Screenshots look empty | Increase the settle timeout, or check `errors` and the `--headed` run. |
| `visited` is empty | The filters returned no rows, or `visitRows` indexes are beyond the table. Expected for dead-end personas. |
| Fonts/labels in Chinese on the map | The OpenStreetMap tiles follow the browser locale/OSM data; this is the app's basemap, not the runner. |
| `ERR_CONNECTION_REFUSED` | App/server not up, or `--base` missing the scheme. |

## Limitations

- **No assertions.** The runner records; you compare. If you need CI checks,
  read `report.json` and assert on stable fields (URL shape, KPI labels, error
  count), not on data-dependent counts.
- **Rail-driven district selection.** The map and ranking are rendered charts
  (ECharts canvas, Leaflet SVG); clicking a specific polygon or bar is
  coordinate-dependent and not scripted. The rail select sets the same state.
- **Shortlist filters only.** There is no free-text entry for the budget cap;
  only the presets are scripted.
- **Stars are session-only.** The app documents the shortlist as session-only,
  so stars disappear on reload; the runner stars them for the screenshot only.
- **One browser, sequential personas.** No parallelism; each persona gets a new
  page, so state does not leak between personas (theme aside).
- **Light theme, desktop viewport.** Mobile layouts are not scripted, though
  `viewport` and `scale` can be changed per persona.
- **Data-dependent.** Rebuilding `data/processed/latest/` changes counts and
  canvases. Don't pin absolute estate counts in CI without freezing the data.

## Extending

`drive.cjs` is deliberately plain: `setValue(selector, value)` sets a
React-controlled input, `clickText(selector, text)` clicks by visible label,
and `snapshot(page)` reads the stage. To add a step, insert it into
`runPersona`:

```js
// after the shortlist filters, before the visit rows
await clickText(page, ".stage-actions button", "In budget");
```

To capture one panel at 2× rather than the full stage:

```js
const panel = await page.$(".shortlist-profile");
await panel.screenshot({ path: path.join(outDir, `${persona.id}-06-profile-2x.png`) });
```

To add an assertion pass, read the report after the run and inspect the fields:

```js
const report = JSON.parse(fs.readFileSync("runs/two-personas/report.json", "utf8"));
for (const record of report.personas) {
  if (record.stages.shortlist?.kpis?.[0]?.value === "0") {
    // expected for a dead-end persona; log or fail explicitly
  }
}
```

## Files

```
scripts/persona-run/
  drive.cjs                  the runner
  package.json               puppeteer-core (23.11.1)
  scenarios/
    two-personas.json        buyer + renter, default run
    edge-cases.json          empty shortlist, filter zero, 18/18 affordable
    report-personas.json     Stephen + Fernandes, used by docs/DASHBOARD_REPORT.md
  runs/                      output (gitignored)
docs/PERSONA_RUNNER.md       this guide
```

The runner is intentionally not part of `scripts/test.ps1`: it needs a running
server and real data, so it is a manual/UX tool rather than a unit gate.
