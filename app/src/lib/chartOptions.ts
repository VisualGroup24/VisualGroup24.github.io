export const CHART_FONT = '"Outfit", "Noto Sans HK", system-ui, -apple-system, "Segoe UI", sans-serif';

export type ChartTheme = {
  text: string;
  muted: string;
  axisLabel: string;
  axisLine: string;
  borderLine: string;
  splitLine: string;
  tooltipBg: string;
  tooltipFg: string;
  /** Panel surface, used for marker borders that sit on the chart. */
  surface: string;
  /** Low-contrast series for points that are outside the budget. */
  faint: string;
  teal: string;
  tealFill: string;
  amber: string;
  amberFill: string;
  rose: string;
  roseFill: string;
  slate: string;
  /** Rent-to-income bands: below the person's cap, between cap and 100%, over 100%. */
  rtiOk: string;
  rtiWarn: string;
  rtiOver: string;
  island: string;
  kowloon: string;
  nt: string;
};

/**
 * The app is light-only. The palette is the University of Hong Kong brand
 * palette: deep green, gold, mint and warm greys, with amber and clay kept as
 * functional colours for warning and negative states.
 */
export const CHART_THEME: ChartTheme = {
  text: "#121b17",
  muted: "#69726e",
  axisLabel: "#69726e",
  axisLine: "rgba(105,114,110,0.35)",
  borderLine: "rgba(105,114,110,0.4)",
  splitLine: "rgba(105,114,110,0.16)",
  tooltipBg: "#121b17",
  tooltipFg: "#ffffff",
  surface: "#ffffff",
  faint: "#c3d2cb",
  teal: "#034638",
  tealFill: "rgba(3,70,56,0.16)",
  amber: "#8a6a1f",
  amberFill: "rgba(225,183,75,0.22)",
  rose: "#be123c",
  roseFill: "rgba(190,18,60,0.12)",
  slate: "#69726e",
  rtiOk: "#027e4a",
  rtiWarn: "#b45309",
  rtiOver: "#be123c",
  island: "#4775d1",
  kowloon: "#c95c54",
  nt: "#68b45b",
};

export function makeChartTheme(): ChartTheme {
  return CHART_THEME;
}

export function useChartTheme(): ChartTheme {
  return CHART_THEME;
}

/** Shared option defaults: tooltip chrome, legend type and text styling. */
export function baseOption(theme: ChartTheme): Record<string, unknown> {
  return {
    animationDuration: 320,
    textStyle: { fontFamily: CHART_FONT, color: theme.text },
    tooltip: {
      backgroundColor: theme.tooltipBg,
      borderWidth: 0,
      padding: [6, 8],
      textStyle: { color: theme.tooltipFg, fontSize: 10, fontFamily: CHART_FONT },
    },
    legend: {
      type: "scroll",
      top: 0,
      left: 0,
      itemWidth: 10,
      itemHeight: 7,
      itemGap: 8,
      textStyle: { color: theme.muted, fontSize: 9, fontFamily: CHART_FONT },
      pageTextStyle: { color: theme.muted },
    },
  };
}

export function gridOf(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return { left: 4, right: 8, top: 20, bottom: 4, containLabel: true, ...overrides };
}

export function axisLabelStyle(theme: ChartTheme, overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return { color: theme.axisLabel, fontSize: 8.5, fontFamily: CHART_FONT, ...overrides };
}

export function splitLineStyle(theme: ChartTheme): Record<string, unknown> {
  return { lineStyle: { color: theme.splitLine } };
}

/** "2026-08" → "Aug 26"; "2026-Q4" → "26Q4". */
export function shortMonth(value: string): string {
  const [year, month] = value.split("-");
  const date = new Date(Number(year), Number(month) - 1, 1);
  return date.toLocaleDateString("en-GB", { month: "short", year: "2-digit" });
}

export function shortQuarter(value: string): string {
  const [year, quarter] = value.split("-Q");
  return `${year.slice(2)}Q${quarter}`;
}

/** Year-only tick labels keep a 400-point monthly axis readable. */
export function yearTick(value: string): string {
  return value.slice(0, 4);
}

export function quarterTick(value: string): string {
  return shortQuarter(value);
}
