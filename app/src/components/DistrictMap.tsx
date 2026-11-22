import { useEffect, useMemo, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import type { DistrictCollection } from "../data/types";
import { divergingColor, divergingLegend } from "../lib/colorScale";

type MetricFormat = (value: number | null) => string;

const NO_DATA = "#363636";
const OUTLINE = "#121b17";
const BORDER = "#ffffff";
const DIVERGING_BORDER = "#c3d2cb";
const HOVER = "#034638";

type Props = {
  geojson: DistrictCollection;
  values: Record<string, number | null>;
  selected: string | null;
  onSelect: (code: string) => void;
  diverging?: boolean;
  formatValue?: MetricFormat;
  metricLabel?: string;
  /** "100%" fills a panel body; a number renders a fixed map block. */
  height?: number | string;
};

function scale(values: Record<string, number | null>, diverging: boolean) {
  const numeric = Object.values(values).filter(
    (value): value is number => value !== null && Number.isFinite(value),
  );

  if (diverging) {
    if (!numeric.length) {
      return {
        min: 0,
        max: 0,
        colorFor: () => NO_DATA,
        gradient: NO_DATA,
        zeroPct: 50,
      };
    }
    const min = Math.min(0, ...numeric);
    const max = Math.max(0, ...numeric);
    const { gradient, zeroPct } = divergingLegend(min, max);
    return {
      min,
      max,
      colorFor: (value: number | null | undefined) =>
        value === null || value === undefined || Number.isNaN(value)
          ? NO_DATA
          : divergingColor(value, min, max),
      gradient,
      zeroPct,
    };
  }

  const min = numeric.length ? Math.min(...numeric) : 0;
  const max = numeric.length ? Math.max(...numeric) : 1;
  const palette = ["#f2faf6", "#cee0d8", "#7fd1ad", "#027e4a", "#034638"];

  // Quantile breaks spread the 18 districts across the palette instead of
  // letting one expensive outlier flatten the rest of the map.
  const sorted = [...numeric].sort((a, b) => a - b);
  const breaks = [0.2, 0.4, 0.6, 0.8].map(
    (q) => sorted[Math.floor((sorted.length - 1) * q)],
  );
  const colorFor = (value: number | null | undefined) => {
    if (value === null || value === undefined || Number.isNaN(value)) return NO_DATA;
    const index = breaks.filter((edge) => value > edge).length;
    return palette[Math.min(index, palette.length - 1)];
  };
  return {
    min,
    max,
    colorFor,
    gradient: `linear-gradient(90deg, ${palette.join(",")})`,
    zeroPct: 50,
  };
}

export default function DistrictMap({
  geojson,
  values,
  selected,
  onSelect,
  diverging = false,
  formatValue = (value) => (value === null ? "—" : String(value)),
  metricLabel = "Value",
  height = "100%",
}: Props) {
  const container = useRef<HTMLDivElement>(null);
  const map = useRef<L.Map | null>(null);
  const layer = useRef<L.GeoJSON | null>(null);
  const valuesRef = useRef(values);
  const selectedRef = useRef(selected);
  const divergingRef = useRef(diverging);
  const onSelectRef = useRef(onSelect);
  const formatRef = useRef(formatValue);
  const labelRef = useRef(metricLabel);

  valuesRef.current = values;
  selectedRef.current = selected;
  divergingRef.current = diverging;
  onSelectRef.current = onSelect;
  formatRef.current = formatValue;
  labelRef.current = metricLabel;

  const { min, max, colorFor, gradient, zeroPct } = useMemo(
    () => scale(values, diverging),
    [values, diverging],
  );

  useEffect(() => {
    if (!container.current || map.current) return;
    const instance = L.map(container.current, {
      zoomControl: true,
      attributionControl: true,
      scrollWheelZoom: false,
      minZoom: 9,
      maxZoom: 15,
    });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap contributors",
      className: "hka-basemap",
      opacity: 0.7,
      maxZoom: 19,
    }).addTo(instance);

    const outline = () => OUTLINE;

    const geoLayer = L.geoJSON(geojson as unknown as GeoJSON.GeoJsonObject, {
      style: (feature) => {
        const code = feature?.properties?.district_code as string | undefined;
        const value = code ? valuesRef.current[code] : null;
        return {
          fillColor: colorFor(value),
          fillOpacity: 0.8,
          color: code === selectedRef.current ? outline() : divergingRef.current ? DIVERGING_BORDER : BORDER,
          weight: code === selectedRef.current ? 3 : 1,
        };
      },
      onEachFeature: (feature, featureLayer) => {
        const code = feature.properties?.district_code as string;
        const path = featureLayer as L.Path;
        path.on({
          click: () => onSelectRef.current(code),
          mouseover: () => {
            path.setStyle({ weight: 2.5, color: HOVER });
            path.bringToFront();
          },
          mouseout: () => {
            path.setStyle({
              weight: code === selectedRef.current ? 3 : 1,
              color:
                code === selectedRef.current
                  ? outline()
                  : divergingRef.current
                    ? DIVERGING_BORDER
                    : BORDER,
            });
          },
        });
      },
    }).addTo(instance);

    layer.current = geoLayer;
    const bounds = geoLayer.getBounds();
    if (bounds.isValid()) instance.fitBounds(bounds, { padding: [8, 8], maxZoom: 10 });
    map.current = instance;

    // Panels resize when the rail collapses or the window moves.
    const observer = new ResizeObserver(() => {
      instance.invalidateSize({ animate: false });
    });
    observer.observe(container.current);
    const frame = window.requestAnimationFrame(() => instance.invalidateSize({ animate: false }));

    return () => {
      window.cancelAnimationFrame(frame);
      observer.disconnect();
      instance.remove();
      map.current = null;
      layer.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [geojson]);

  useEffect(() => {
    const geoLayer = layer.current;
    if (!geoLayer) return;
    geoLayer.setStyle((feature) => {
      const code = feature?.properties?.district_code as string | undefined;
      const value = code ? values[code] : null;
      return {
        fillColor: colorFor(value),
        fillOpacity: 0.8,
        color: code === selected ? OUTLINE : diverging ? DIVERGING_BORDER : BORDER,
        weight: code === selected ? 3 : 1,
      };
    });
    geoLayer.eachLayer((featureLayer) => {
      const feature = (featureLayer as L.Path & { feature?: GeoJSON.Feature }).feature;
      if (!feature) return;
      const code = feature.properties?.district_code as string;
      const name = feature.properties?.name_en as string;
      const value = values[code];
      (featureLayer as L.Path)
        .unbindTooltip()
        .bindTooltip(
          `<div style="font-family:Outfit,'Noto Sans HK',sans-serif;font-size:12px"><strong>${name}</strong><br/>${metricLabel}: ${formatValue(value ?? null)}</div>`,
          { sticky: true, direction: "top", className: "hka-map-tooltip", opacity: 1 },
        );
    });
  }, [values, selected, colorFor, diverging, formatValue, metricLabel]);

  const fill = height === "100%";

  return (
    <div className="map-wrap" style={fill ? { height: "100%" } : undefined}>
      <div
        ref={container}
        className="map-canvas"
        style={fill ? undefined : { height }}
        role="img"
        aria-label="Choropleth map of Hong Kong's 18 districts"
      />
      <div className="map-legend">
        <div className="flex items-center gap-1.5">
          <span className="tabular-nums">{formatValue(min)}</span>
          <div className="relative w-24">
            <span className="block h-1.5 w-full rounded-full" style={{ background: gradient }} />
            {diverging && min < 0 && max > 0 ? (
              <span
                className="absolute -top-0.5 h-2.5 w-px -translate-x-1/2 bg-slate-500/70"
                style={{ left: `${zeroPct}%` }}
              />
            ) : null}
          </div>
          <span className="tabular-nums">{formatValue(max)}</span>
        </div>
        <span className="map-hint">Click to select · grey = no data</span>
      </div>
    </div>
  );
}
