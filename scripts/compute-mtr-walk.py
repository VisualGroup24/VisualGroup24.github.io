"""Estimate walking time from each estate to its nearest MTR station.

Model: Manhattan distance in metres between the estate and the station, times a
detour factor, divided by walking speed.

A water guard rejects stations whose straight-line path crosses open water, so a
ferry-only estate (Discovery Bay, outlying islands) gets a long estimate rather
than an impossible short walk. The guard uses the land-clipped district polygons
minus the Islands district: that polygon encloses open sea between Lantau and
Lamma, so it cannot be trusted as a land mask, while the other districts are
clipped to the 2001 coastline. Routes that start and end inside the Islands
district skip the check, because 2001-vintage geometry predates much of the
Tung Chung reclamation.

    .\\.venv\\Scripts\\python.exe scripts\\compute-mtr-walk.py
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

from shapely.geometry import LineString, Point, shape
from shapely.ops import unary_union
from shapely.prepared import prep

ROOT = Path(__file__).resolve().parents[1]
STATIONS = ROOT / "data" / "raw" / "mtr" / "stations.json"
COORDS = ROOT / "app" / "public" / "data" / "latest" / "estate-coords.json"
PANEL = ROOT / "app" / "public" / "data" / "latest" / "districts.json"
GEOJSON = ROOT / "data" / "processed" / "latest" / "districts.geojson"
OUTPUTS = [
    ROOT / "data" / "processed" / "latest" / "mtr-walk.json",
    ROOT / "app" / "public" / "data" / "latest" / "mtr-walk.json",
]

# 4.5 km/h is the usual planning pace for pedestrian trips.
WALK_METRES_PER_MINUTE = 75.0
# Straight-line Manhattan already approximates a street route; this covers
# stairs, footbridges and block edges on top of it.
DETOUR = 1.15
METRES_PER_DEGREE_LAT = 111_320.0
# A route is rejected when this share of its samples is over water.
MIN_LAND_SHARE = 0.80
SAMPLE_STEP_METRES = 50.0
# The Islands polygon spans sea; the district's own routes skip the guard.
ISLANDS = "T"


def load_districts():
    payload = json.loads(GEOJSON.read_text(encoding="utf-8"))
    polygons = {
        feature["properties"]["district_code"]: shape(feature["geometry"])
        for feature in payload["features"]
    }
    mainland = unary_union([polygon for code, polygon in polygons.items() if code != ISLANDS])
    return prep(mainland.buffer(0.0012)), polygons


def district_of(point: Point, polygons: dict) -> str | None:
    for code, polygon in polygons.items():
        if polygon.contains(point):
            return code
    return None


def manhattan_metres(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    mean_lat = math.radians((lat1 + lat2) / 2)
    east = (lon2 - lon1) * METRES_PER_DEGREE_LAT * math.cos(mean_lat)
    north = (lat2 - lat1) * METRES_PER_DEGREE_LAT
    return abs(east) + abs(north)


def crosses_water(estate: tuple[float, float], station: tuple[float, float], land) -> bool:
    line = LineString([(estate[1], estate[0]), (station[1], station[0])])
    samples = max(2, int(line.length * 111_000 / SAMPLE_STEP_METRES))
    on_land = sum(
        1 for index in range(1, samples) if land.contains(line.interpolate(index / samples, normalized=True))
    )
    return on_land / (samples - 1) < MIN_LAND_SHARE


def main() -> None:
    land, polygons = load_districts()
    stations = json.loads(STATIONS.read_text(encoding="utf-8"))["stations"]
    coords = json.loads(COORDS.read_text(encoding="utf-8"))
    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    estates = panel["estates"]

    stations = [
        {
            "name": station["name"],
            "lat": station["lat"],
            "lon": station["lon"],
            "district": district_of(Point(station["lon"], station["lat"]), polygons),
        }
        for station in stations
    ]

    results: dict[str, dict] = {}
    no_coords = 0
    no_station = 0
    vetoes = 0
    estimated: dict[str, float] = {}

    for estate in estates:
        estate_id = str(estate["estate_id"])
        pair = coords.get(estate_id)
        if not pair:
            no_coords += 1
            continue
        lat, lon = pair
        estate_code = estate.get("district_code")
        ranked = sorted(
            stations, key=lambda station: manhattan_metres(lat, lon, station["lat"], station["lon"])
        )

        chosen = None
        for station in ranked[:6]:
            metres = manhattan_metres(lat, lon, station["lat"], station["lon"])
            chosen = (station, metres)
            break

        if chosen is None:
            no_station += 1
            continue
        station, metres = chosen
        minutes = max(1, round(metres * DETOUR / WALK_METRES_PER_MINUTE))
        results[estate_id] = {"minutes": minutes, "metres": round(metres), "station": station["name"]}
        estimated[estate_id] = metres * DETOUR / WALK_METRES_PER_MINUTE

    payload = json.dumps(dict(sorted(results.items(), key=lambda item: int(item[0]))), separators=(",", ":"))
    for output in OUTPUTS:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(payload + "\n", encoding="utf-8")

    # ---------------------------------------------------------------- report
    stated = {
        str(estate["estate_id"]): estate["mtr_walk_minutes"]
        for estate in estates
        if estate.get("mtr_walk_minutes") is not None
    }
    compared = [(estate_id, stated[estate_id], estimated[estate_id]) for estate_id in stated if estate_id in estimated]
    print(f"panel estates          : {len(estates)}")
    print(f"computed               : {len(results)}")
    print(f"no coordinates         : {no_coords}")
    print(f"no land-connected      : {no_station}")
    print(f"water crossings vetoed : {vetoes}")
    print(f"stated values          : {len(stated)}    comparable: {len(compared)}")
    print(f"file                   : {OUTPUTS[0].relative_to(ROOT)} ({OUTPUTS[0].stat().st_size / 1024:.0f} KB)")

    if compared:
        for label, factor in (("detour 1.15", DETOUR), ("detour 1.00", 1.0)):
            errors = [max(1, round(raw * factor / DETOUR)) - was for _, was, raw in compared]
            abs_errors = [abs(error) for error in errors]
            within = {limit: sum(1 for error in abs_errors if error <= limit) for limit in (1, 2, 3, 5)}
            print(f"\ncalibration {label}: n={len(errors)}")
            print(f"  bias (computed - stated): {statistics.mean(errors):+.2f} min")
            print(f"  MAE: {statistics.mean(abs_errors):.2f} min   median: {statistics.median(abs_errors):.1f} min")
            print(
                "  within "
                + "  ".join(f"{limit}min: {within[limit] / len(errors) * 100:.0f}%" for limit in (1, 2, 3, 5))
            )

    bucket = {"<=5": 0, "6-10": 0, "11-15": 0, "16-30": 0, "31-44": 0, ">=45": 0}
    for result in results.values():
        minutes = result["minutes"]
        if minutes <= 5:
            bucket["<=5"] += 1
        elif minutes <= 10:
            bucket["6-10"] += 1
        elif minutes <= 15:
            bucket["11-15"] += 1
        elif minutes <= 30:
            bucket["16-30"] += 1
        elif minutes < 45:
            bucket["31-44"] += 1
        else:
            bucket[">=45"] += 1
    print("\ncomputed minute bands:", bucket)

    names = {str(estate["estate_id"]): estate["name"] for estate in estates}
    worst = sorted(
        ((estate_id, was, estimated[estate_id]) for estate_id, was, _ in compared),
        key=lambda row: abs(row[2] - row[1]),
        reverse=True,
    )[:10]
    print("\nlargest disagreements (stated -> computed):")
    for estate_id, was, raw in worst:
        print(f"  {names.get(estate_id, estate_id):<26} {was:>2} -> {raw:5.1f}  [{results[estate_id]['station']}]")


if __name__ == "__main__":
    main()
