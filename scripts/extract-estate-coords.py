"""Recover estate coordinates from the cached Squarefoot HTML.

The estate pages carry JSON-LD ``GeoCoordinates`` that the crawler's parser did
not capture — it only looks for the ``initNearbyMap(lat, lon)`` call that listing
pages have — so ``districts.json`` ships ``lat``/``lon`` as null. This walks the
gzipped page cache, extracts one coordinate pair per estate id, validates it
against the land-only district polygons and writes ``estate-coords.json``.

    .\\.venv\\Scripts\\python.exe scripts\\extract-estate-coords.py

No network access: it only reads ``data/raw/squarefoot/html``. The output is
committed, because the cache itself is git-ignored.
"""

from __future__ import annotations

import gzip
import json
import re
from collections import Counter
from pathlib import Path

from shapely.geometry import Point, shape
from shapely.prepared import prep

ROOT = Path(__file__).resolve().parents[1]
HTML_DIR = ROOT / "data" / "raw" / "squarefoot" / "html"
ESTATES = ROOT / "data" / "raw" / "squarefoot" / "estates.jsonl"
GEOJSON = ROOT / "data" / "processed" / "latest" / "districts.geojson"
PANEL_DATA = ROOT / "app" / "public" / "data" / "latest" / "districts.json"
OUTPUTS = [
    ROOT / "data" / "processed" / "latest" / "estate-coords.json",
    ROOT / "app" / "public" / "data" / "latest" / "estate-coords.json",
]

LAT_RE = re.compile(r'"latitude"\s*:\s*"?\s*(-?\d+(?:\.\d+)?)"?')
LON_RE = re.compile(r'"longitude"\s*:\s*"?\s*(-?\d+(?:\.\d+)?)"?')
ID_RE = re.compile(r"/estate/detail/[^/]*?-(\d+)(?:/|$)")

# Hong Kong's bounding box; anything outside is a parse artefact, not an estate.
LAT_RANGE = (22.05, 22.60)
LON_RANGE = (113.80, 114.50)


def load_district_codes() -> dict[str, str]:
    codes: dict[str, str] = {}
    with ESTATES.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            estate_id = record.get("estate_id")
            code = record.get("district_code")
            if estate_id and code and len(str(code)) == 1:
                codes[str(estate_id)] = str(code)
    return codes


def load_polygons() -> dict[str, object]:
    payload = json.loads(GEOJSON.read_text(encoding="utf-8"))
    polygons: dict[str, object] = {}
    for feature in payload["features"]:
        code = feature["properties"].get("district_code")
        if code:
            polygons[str(code)] = shape(feature["geometry"])
    return polygons


def read_coords(path: Path) -> tuple[float, float] | None:
    try:
        html = gzip.decompress(path.read_bytes()).decode("utf-8", "replace")
    except OSError:
        return None
    lat = LAT_RE.search(html)
    lon = LON_RE.search(html)
    if not lat or not lon:
        return None
    latitude = float(lat.group(1))
    longitude = float(lon.group(1))
    if not (LAT_RANGE[0] <= latitude <= LAT_RANGE[1]):
        return None
    if not (LON_RANGE[0] <= longitude <= LON_RANGE[1]):
        return None
    return latitude, longitude


def main() -> None:
    if not HTML_DIR.exists():
        raise SystemExit(f"No HTML cache at {HTML_DIR}")
    district_codes = load_district_codes()
    polygons = {code: prep(geom) for code, geom in load_polygons().items()}
    panel_ids = {
        str(estate["estate_id"])
        for estate in json.loads(PANEL_DATA.read_text(encoding="utf-8"))["estates"]
    }

    coords: dict[str, list[float]] = {}
    conflicts: Counter[str] = Counter()
    pages = 0
    pages_with_geo = 0
    for meta_path in sorted(HTML_DIR.glob("*.meta.json")):
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        match = ID_RE.search(meta.get("url", ""))
        if not match:
            continue
        pages += 1
        html_path = meta_path.with_name(meta_path.name.replace(".meta.json", ".html.gz"))
        pair = read_coords(html_path)
        if pair is None:
            continue
        pages_with_geo += 1
        estate_id = match.group(1)
        if estate_id in coords:
            if coords[estate_id] != [round(pair[0], 6), round(pair[1], 6)]:
                conflicts[estate_id] += 1
            continue
        coords[estate_id] = [round(pair[0], 6), round(pair[1], 6)]

    inside_own = 0
    inside_other: Counter[str] = Counter()
    in_sea: list[str] = []
    undeclared = 0
    for estate_id, (latitude, longitude) in coords.items():
        code = district_codes.get(estate_id)
        point = Point(longitude, latitude)
        if not code or code not in polygons:
            undeclared += 1
            continue
        if polygons[code].contains(point):
            inside_own += 1
            continue
        containing = [other for other, poly in polygons.items() if poly.contains(point)]
        if containing:
            inside_other[f"{code}->{containing[0]}"] += 1
        else:
            in_sea.append(estate_id)

    panel_hits = sum(1 for estate_id in panel_ids if estate_id in coords)
    print(f"estate pages scanned : {pages}")
    print(f"pages with geo       : {pages_with_geo}")
    print(f"estates with coords  : {len(coords)}")
    print(f"panel estates        : {len(panel_ids)} ({panel_hits} mapped, {100 * panel_hits / max(1, len(panel_ids)):.0f}%)")
    print(f"inside own district  : {inside_own}")
    print(f"inside another       : {sum(inside_other.values())} {dict(inside_other.most_common(5))}")
    print(f"outside every polygon: {len(in_sea)} (kept; usually waterfront or reclamation)")
    print(f"no district code     : {undeclared}")
    if conflicts:
        print(f"conflicting duplicates: {len(conflicts)}")

    payload = json.dumps(dict(sorted(coords.items(), key=lambda item: int(item[0]))), separators=(",", ":"))
    for output in OUTPUTS:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(payload + "\n", encoding="utf-8")
        print(f"wrote {output.relative_to(ROOT)} ({output.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
