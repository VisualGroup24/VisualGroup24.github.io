import { useEffect, useRef } from "react";
import * as echarts from "echarts/core";
import {
  BarChart,
  BoxplotChart,
  HeatmapChart,
  LineChart,
  ScatterChart,
} from "echarts/charts";
import {
  DataZoomComponent,
  GridComponent,
  LegendComponent,
  MarkAreaComponent,
  MarkLineComponent,
  MarkPointComponent,
  TitleComponent,
  TooltipComponent,
  VisualMapComponent,
} from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import { CHART_FONT } from "../lib/chartOptions";

echarts.use([
  BarChart,
  BoxplotChart,
  HeatmapChart,
  LineChart,
  ScatterChart,
  DataZoomComponent,
  GridComponent,
  LegendComponent,
  MarkAreaComponent,
  MarkLineComponent,
  MarkPointComponent,
  TitleComponent,
  TooltipComponent,
  VisualMapComponent,
  CanvasRenderer,
]);

/**
 * Registered theme gives every chart the same axis, legend and tooltip chrome
 * without repeating it in each option builder. The app is light-only.
 */
const LIGHT_THEME = {
  color: ["#034638", "#8a6a1f", "#027e4a", "#69726e", "#be123c", "#c3d2cb"],
  backgroundColor: "transparent",
  textStyle: { fontFamily: CHART_FONT, fontSize: 10, color: "#121b17" },
  legend: {
    textStyle: { color: "#69726e", fontSize: 9, fontFamily: CHART_FONT },
    itemWidth: 10,
    itemHeight: 7,
    itemGap: 8,
  },
  tooltip: {
    backgroundColor: "#121b17",
    borderWidth: 0,
    textStyle: { color: "#ffffff", fontSize: 10, fontFamily: CHART_FONT },
  },
  categoryAxis: {
    axisLabel: { color: "#69726e", fontSize: 8.5 },
    axisLine: { lineStyle: { color: "rgba(105,114,110,0.35)" } },
    axisTick: { show: false },
    splitLine: { show: false },
  },
  valueAxis: {
    axisLabel: { color: "#69726e", fontSize: 8.5 },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: "rgba(105,114,110,0.16)" } },
  },
};

echarts.registerTheme("hka-light", LIGHT_THEME);

type ChartProps = {
  option: Record<string, unknown>;
  /** Use "100%" (the default) inside a panel body; numbers for fixed blocks. */
  height?: number | string;
  className?: string;
  ariaLabel?: string;
  onEvents?: Record<string, (params: unknown) => void>;
};

export default function Chart({
  option,
  height = "100%",
  className,
  ariaLabel,
  onEvents,
}: ChartProps) {
  const container = useRef<HTMLDivElement>(null);
  const instance = useRef<echarts.ECharts | null>(null);

  useEffect(() => {
    if (!container.current) return;
    const chart = echarts.init(container.current, "hka-light", {
      renderer: "canvas",
    });
    instance.current = chart;
    chart.setOption(option);
    const observer = new ResizeObserver(() => chart.resize());
    observer.observe(container.current);
    return () => {
      observer.disconnect();
      chart.dispose();
      instance.current = null;
    };
    // The option is applied by the effect below.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    instance.current?.setOption(option, { notMerge: true });
  }, [option]);

  useEffect(() => {
    const chart = instance.current;
    if (!chart || !onEvents) return;
    const entries = Object.entries(onEvents);
    entries.forEach(([event, handler]) => chart.on(event, handler));
    return () => {
      entries.forEach(([event, handler]) => chart.off(event, handler));
    };
  }, [onEvents]);

  return (
    <div
      ref={container}
      className={["chart-fill", className].filter(Boolean).join(" ")}
      role="img"
      aria-label={ariaLabel ?? "Chart"}
      style={{ width: "100%", height: typeof height === "number" ? `${height}px` : height }}
    />
  );
}
