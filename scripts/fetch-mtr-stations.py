"""Snapshot MTR station coordinates from Wikipedia / Wikidata.

One-off, network-bound; the result is committed so the walk-time model runs
offline and reproducibly.

    .\\.venv\\Scripts\\python.exe scripts\\fetch-mtr-stations.py

The station list comes from Wikipedia's "List of MTR stations" (98 heavy-rail
stations plus the Airport Express and Disneyland Resort termini); coordinates
come from each article's Wikidata item (P625), falling back to the article's own
coordinates. Station centroids only — OSM entrance nodes were not retrievable
reliably, so large interchanges carry a centroid offset that the calibration
against Squarefoot's stated walk times exposes.
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "mtr" / "stations.json"

WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_DATA_API = "https://www.wikidata.org/w/api.php"
UA = {"User-Agent": "hk-housing-atlas/1.0 (private research; contact via repo)"}

# Hong Kong bounding box, used only as a sanity filter.
LAT_RANGE = (22.14, 22.57)
LON_RANGE = (113.80, 114.52)

# Listed on Wikipedia but not open: the Northern Link's Kwu Tung is unbuilt.
CLOSED = {"Kwu Tung"}


def get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def station_titles() -> list[str]:
    url = f"{WIKI_API}?action=parse&page=List_of_MTR_stations&prop=links&format=json"
    payload = get_json(url)
    titles = [link["*"] for link in payload["parse"]["links"]]
    # Every MTR station article is "<Name> station" (some disambiguated by "(MTR)").
    return sorted({title for title in titles if " station" in f"{title} "})


def coordinates_from_wikidata(titles: list[str]) -> dict[str, tuple[float, float]]:
    found: dict[str, tuple[float, float]] = {}
    for start in range(0, len(titles), 35):
        batch = titles[start : start + 35]
        query = "|".join(batch)
        url = (
            f"{WIKI_DATA_API}?action=wbgetentities&sites=enwiki"
            f"&titles={urllib.parse.quote(query)}&props=claims|sitelinks&format=json"
        )
        payload = get_json(url)
        for entity in payload.get("entities", {}).values():
            if "claims" not in entity:
                continue
            link = (entity.get("sitelinks") or {}).get("enwiki") or {}
            title = link.get("title")
            claim = (entity.get("claims", {}).get("P625") or [None])[0]
            value = (claim or {}).get("mainsnak", {}).get("datavalue", {}).get("value")
            if title and value:
                found[title] = (value["latitude"], value["longitude"])
        time.sleep(0.3)
    return found


def coordinates_from_wikipedia(titles: list[str]) -> dict[str, tuple[float, float]]:
    found: dict[str, tuple[float, float]] = {}
    for start in range(0, len(titles), 40):
        batch = titles[start : start + 40]
        url = (
            f"{WIKI_API}?action=query&prop=coordinates&format=json&redirects=1&titles="
            f"{urllib.parse.quote('|'.join(batch))}"
        )
        payload = get_json(url)
        for page in payload.get("query", {}).get("pages", {}).values():
            coords = page.get("coordinates") or []
            if coords:
                found[page["title"]] = (coords[0]["lat"], coords[0]["lon"])
    return found


def main() -> None:
    titles = station_titles()
    print(f"station articles: {len(titles)}")
    coords = coordinates_from_wikidata(titles)
    missing = [title for title in titles if title not in coords]
    if missing:
        print(f"no Wikidata coordinates for {len(missing)}, trying article coordinates…")
        coords.update(coordinates_from_wikipedia(missing))

    stations: list[dict] = []
    for title in titles:
        pair = coords.get(title)
        if not pair:
            print(f"  missing coordinates: {title}")
            continue
        lat, lon = pair
        if not (LAT_RANGE[0] <= lat <= LAT_RANGE[1] and LON_RANGE[0] <= lon <= LON_RANGE[1]):
            print(f"  outside Hong Kong box: {title} ({lat:.4f},{lon:.4f})")
            continue
        name = title
        if name.split(" station")[0] in CLOSED:
            print(f"  skipping unopened station: {name}")
            continue
        for suffix in (" station (MTR)", " station"):
            if name.endswith(suffix):
                name = name[: -len(suffix)]
                break
        stations.append({"name": name, "article": title, "lat": round(lat, 6), "lon": round(lon, 6)})

    stations.sort(key=lambda station: station["name"])
    payload = {
        "source": "Wikipedia 'List of MTR stations' + Wikidata P625 (CC0)",
        "attribution": "Wikipedia contributors, Wikidata (CC0); station names from the MTR system",
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stations": stations,
        "entrances": [],
        "note": "Station centroids only; OSM entrance nodes were not retrievable.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"stations: {len(stations)} -> {OUT.relative_to(ROOT)}")
    for station in stations:
        print(f"  {station['name']:<26} {station['lat']:.5f},{station['lon']:.5f}")


if __name__ == "__main__":
    main()
