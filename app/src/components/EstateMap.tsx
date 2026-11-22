import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

type Props = {
  latitude: number;
  longitude: number;
  /** Estate name, used for the pin tooltip and the map's accessible label. */
  name: string;
};

const PIN_ICON = L.divIcon({
  className: "estate-pin",
  html: `<svg width="22" height="28" viewBox="0 0 22 28" aria-hidden="true">
      <path d="M11 27C11 27 20 17.4 20 10.8 20 5.4 16 1 11 1S2 5.4 2 10.8C2 17.4 11 27 11 27Z"
            fill="#034638" stroke="#ffffff" stroke-width="2"/>
      <circle cx="11" cy="10.6" r="3.4" fill="#e1b74b"/>
    </svg>`,
  iconSize: [22, 28],
  iconAnchor: [11, 27],
});

/**
 * Location preview for one estate: a single pin on the same desaturated OSM
 * basemap as the stage-2 choropleth. Interaction is deliberately minimal —
 * dragging and the "open in maps" link only, so the small map never traps the
 * page's scroll or zoom gestures.
 */
export default function EstateMap({ latitude, longitude, name }: Props) {
  const container = useRef<HTMLDivElement>(null);
  const map = useRef<L.Map | null>(null);
  const pin = useRef<L.Marker | null>(null);

  useEffect(() => {
    const node = container.current;
    if (!node || map.current) return;
    const instance = L.map(node, {
      zoomControl: false,
      attributionControl: true,
      scrollWheelZoom: false,
      doubleClickZoom: false,
      boxZoom: false,
      keyboard: false,
      minZoom: 12,
      maxZoom: 18,
    }).setView([latitude, longitude], 16);
    map.current = instance;

    // Full-colour OSM tiles: this map has no data overlay, so the desaturated
    // basemap used behind the stage-2 choropleth would only cost legibility.
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap contributors",
      maxZoom: 19,
    }).addTo(instance);

    pin.current = L.marker([latitude, longitude], { icon: PIN_ICON, keyboard: false }).addTo(
      instance,
    );

    // The tile pane can settle after mount (flex sizing, rail collapse), so keep
    // a frame and a ResizeObserver on hand rather than trusting the first size.
    const observer = new ResizeObserver(() => instance.invalidateSize({ animate: false }));
    observer.observe(node);
    const frame = window.requestAnimationFrame(() => instance.invalidateSize({ animate: false }));
    return () => {
      window.cancelAnimationFrame(frame);
      observer.disconnect();
      instance.remove();
      map.current = null;
      pin.current = null;
    };
    // The map is created once; later selections move the pin in the effect below.
  }, []);

  useEffect(() => {
    if (!map.current || !pin.current) return;
    map.current.setView([latitude, longitude], 16);
    pin.current.setLatLng([latitude, longitude]);
  }, [latitude, longitude]);

  useEffect(() => {
    pin.current?.unbindTooltip();
    pin.current?.bindTooltip(name, { direction: "top", offset: [0, -30], opacity: 0.9 });
  }, [name]);

  const href = `https://www.openstreetmap.org/?mlat=${latitude}&mlon=${longitude}#map=17/${latitude}/${longitude}`;

  return (
    <div className="estate-map">
      <div
        ref={container}
        className="estate-map-canvas"
        role="img"
        aria-label={`Map showing the location of ${name}`}
      />
      <a className="estate-map-link" href={href} target="_blank" rel="noreferrer">
        Open in maps ↗
      </a>
    </div>
  );
}