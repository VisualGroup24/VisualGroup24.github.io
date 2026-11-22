import { Suspense, useEffect, useState } from "react";
import { Link, Outlet, useLocation } from "react-router-dom";
import BriefRail from "./BriefRail";
import GuideDrawer from "./GuideDrawer";
import StageNav from "./StageNav";
import { StageSkeleton } from "./EmptyState";
import { buildFilterSearch, parseFilterSearch } from "../lib/filterUrl";
import { fmtMonth } from "../lib/format";
import { useMarket } from "../data/useMarket";
import { useJourney } from "../state/journey";

const VISITED_KEY = "hka-visited";

function loadVisited(): string[] {
  try {
    const raw = window.sessionStorage.getItem(VISITED_KEY);
    const parsed = raw ? (JSON.parse(raw) as unknown) : [];
    return Array.isArray(parsed) ? parsed.filter((value): value is string => typeof value === "string") : [];
  } catch {
    return [];
  }
}

export default function AppShell() {
  const location = useLocation();
  const brief = useJourney();
  const { data: market } = useMarket();

  const [visited, setVisited] = useState<string[]>(loadVisited);
  const [guideOpen, setGuideOpen] = useState(false);
  const [hydrated, setHydrated] = useState(false);

  // One-time rehydration from a shared link. The defaults render first, then
  // the brief snaps to the URL values before the first write-back.
  useEffect(() => {
    const parsed = parseFilterSearch(window.location.search);
    if (Object.keys(parsed).length) useJourney.setState(parsed);
    setHydrated(true);
  }, []);

  // Keep the URL in step with the brief without adding history entries.
  useEffect(() => {
    if (!hydrated) return;
    const search = buildFilterSearch(brief);
    const next = `${window.location.pathname}${search}${window.location.hash}`;
    const current = `${window.location.pathname}${window.location.search}${window.location.hash}`;
    if (next !== current) window.history.replaceState(null, "", next);
  }, [
    hydrated,
    brief.tenure,
    brief.selectedDistrict,
    brief.compareDistrict,
    brief.propertyClass,
    brief.monthlyIncome,
    brief.depositPct,
    brief.mortgageRate,
    brief.flatSize,
    brief.loanYears,
    brief.dsrCap,
    brief.rtiCap,
  ]);

  // Each route starts at the top. On a phone the brief sits above the stage, and
  // a next-step link at the bottom of one page would otherwise carry the scroll
  // position into the next one.
  useEffect(() => {
    window.scrollTo(0, 0);
    document.querySelector(".stage")?.scrollTo(0, 0);
  }, [location.pathname]);

  useEffect(() => {
    const path = location.pathname;
    const isHome = path === "/";
    const isReference = path === "/methods";
    if (isHome || isReference) return;
    setVisited((previous) => {
      if (previous.includes(path)) return previous;
      const next = [...previous, path];
      try {
        window.sessionStorage.setItem(VISITED_KEY, JSON.stringify(next));
      } catch {
        // Ignore storage failures; visited markers are cosmetic.
      }
      return next;
    });
  }, [location.pathname]);

  const search = buildFilterSearch(brief);
  const isHome = location.pathname === "/";
  const isReference = location.pathname === "/methods";
  const showJourney = !isHome && !isReference;
  const asOf = market?.as_of ? `Last updated ${fmtMonth(market.as_of)}` : "Loading data…";

  return (
    <div className="shell">
      <header className="topbar">
        <Link to={{ pathname: "/", search }} className="brand" aria-label="Hong Kong Private Housing Guide home">
          <img
            className="brand-mark"
            src={`${import.meta.env.BASE_URL}logo-mark.svg`}
            alt=""
            width={28}
            height={28}
          />
          <span>
            <span className="brand-name">Hong Kong</span>
            <span className="brand-sub">Private housing guide</span>
          </span>
        </Link>

        {showJourney ? <StageNav visited={visited} /> : <span className="topbar-home-hint">Nail it in just 3 steps!!</span>}

        <div className="topbar-right">
          <span className="asof">{asOf}</span>
          <button type="button" className="btn btn-ghost" onClick={() => setGuideOpen(true)}>
            How to use
          </button>
        </div>
      </header>

      <div className={isReference || isHome ? "shell-body no-rail" : "shell-body"}>
        {isReference || isHome ? null : <BriefRail />}
        <main className={isReference ? "stage reference" : isHome ? "stage welcome" : "stage"}>
          <Suspense fallback={<StageSkeleton />}>
            <Outlet />
          </Suspense>
        </main>
      </div>

      <GuideDrawer open={guideOpen} onClose={() => setGuideOpen(false)} />
    </div>
  );
}
