#!/usr/bin/env python3
"""Fetch OpenStreetMap street geometry for the map and geocode named places.

Writes data/streets.json (simplified street polylines + named intersections)
and prints geocoding results for review. Data is (c) OpenStreetMap
contributors, ODbL - credited on the rendered map.

Usage: python3 scripts/fetch_geodata.py
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = "gilded-circuit-scout/1.0 (engagement shoot scouting; personal project)"

# Map extent: Pioneer Square + the waterfront edge + Columbia Center.
SOUTH, WEST, NORTH, EAST = 47.5966, -122.3428, 47.6084, -122.3262

HIGHWAYS = ("primary", "secondary", "tertiary", "unclassified", "residential",
            "living_street", "pedestrian", "primary_link", "secondary_link",
            "tertiary_link")


def http_json(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


def overpass(query):
    body = urllib.parse.urlencode({"data": query}).encode()
    for attempt in range(3):
        try:
            return http_json("https://overpass-api.de/api/interpreter", data=body)
        except Exception as exc:  # noqa: BLE001 - retry any transport error
            print(f"  overpass attempt {attempt + 1} failed: {exc}")
            time.sleep(5 * (attempt + 1))
    raise SystemExit("Overpass unavailable")


def fetch_streets():
    bbox = f"{SOUTH},{WEST},{NORTH},{EAST}"
    hw = "|".join(HIGHWAYS)
    query = f"""
    [out:json][timeout:90];
    (
      way["highway"~"^({hw})$"]({bbox});
      way["highway"="service"]["name"]({bbox});
      way["railway"~"^(tram|rail)$"]["tunnel"!="yes"]({bbox});
      way["natural"="coastline"]({bbox});
    );
    out body geom;
    """
    print("Fetching streets from Overpass...")
    result = overpass(query)
    ways = []
    for el in result.get("elements", []):
        if el.get("type") != "way" or "geometry" not in el:
            continue
        tags = el.get("tags", {})
        if tags.get("highway"):
            kind = "pedestrian" if tags["highway"] in ("pedestrian", "living_street") else "street"
            if tags["highway"] in ("primary", "secondary"):
                kind = "arterial"
            if tags["highway"] == "service":
                kind = "alley"
        elif tags.get("railway"):
            kind = "rail"
        else:
            kind = "coast"
        ways.append({
            "name": tags.get("name", ""),
            "kind": kind,
            "nodes": el.get("nodes", []),
            "coords": [[round(p["lat"], 6), round(p["lon"], 6)] for p in el["geometry"]],
        })
    print(f"  {len(ways)} ways")
    return ways


def intersections(ways, pairs):
    """Find the shared node between two named streets for each pair."""
    by_name = {}
    for w in ways:
        if w["name"]:
            by_name.setdefault(w["name"], []).append(w)
    found = {}
    for label, a, b in pairs:
        node_pos = {}
        for w in by_name.get(a, []):
            for nid, coord in zip(w["nodes"], w["coords"]):
                node_pos[nid] = coord
        hit = None
        for w in by_name.get(b, []):
            for nid, coord in zip(w["nodes"], w["coords"]):
                if nid in node_pos:
                    hit = coord
                    break
            if hit:
                break
        found[label] = hit
    return found


def geocode(query):
    url = ("https://nominatim.openstreetmap.org/search?"
           + urllib.parse.urlencode({"q": query, "format": "jsonv2", "limit": 1,
                                     "viewbox": f"{WEST},{NORTH},{EAST},{SOUTH}",
                                     "bounded": 1}))
    try:
        rows = http_json(url)
    except Exception as exc:  # noqa: BLE001
        print(f"  geocode failed for {query!r}: {exc}")
        return None
    if not rows:
        return None
    r = rows[0]
    return [round(float(r["lat"]), 6), round(float(r["lon"]), 6), r.get("display_name", "")]


def main():
    ways = fetch_streets()

    # Intersections used to place street frames precisely (label, way A, way B)
    pairs = [
        ("1st Ave & Yesler Way", "1st Avenue", "Yesler Way"),
        ("2nd Ave & Yesler Way", "2nd Avenue", "Yesler Way"),
        ("3rd Ave & Yesler Way", "3rd Avenue", "Yesler Way"),
        ("2nd Ave & Marion St", "2nd Avenue", "Marion Street"),
        ("3rd Ave & Cherry St", "3rd Avenue", "Cherry Street"),
        ("1st Ave S & S Jackson St", "1st Avenue South", "South Jackson Street"),
        ("1st Ave S & S Main St", "1st Avenue South", "South Main Street"),
        ("2nd Ave S & S Main St", "2nd Avenue South", "South Main Street"),
        ("3rd Ave S & S Jackson St", "3rd Avenue South", "South Jackson Street"),
        ("4th Ave S & S Jackson St", "4th Avenue South", "South Jackson Street"),
        ("Occidental Ave S & S Main St", "Occidental Avenue South", "South Main Street"),
        ("2nd Ave S & S Washington St", "2nd Avenue South", "South Washington Street"),
        ("1st Ave S & S Washington St", "1st Avenue South", "South Washington Street"),
        ("Occidental Ave S & S Washington St", "Occidental Avenue South", "South Washington Street"),
        ("Occidental Ave S & S Jackson St", "Occidental Avenue South", "South Jackson Street"),
        ("2nd Ave S & S Jackson St", "2nd Avenue South", "South Jackson Street"),
        ("3rd Ave & James St", "3rd Avenue", "James Street"),
        ("2nd Ave & James St", "2nd Avenue", "James Street"),
        ("2nd Ave & Cherry St", "2nd Avenue", "Cherry Street"),
        ("2nd Ave & Columbia St", "2nd Avenue", "Columbia Street"),
        ("4th Ave & Columbia St", "4th Avenue", "Columbia Street"),
        ("Alaskan Way & Union St", "Alaskan Way", "Union Street"),
    ]
    xs = intersections(ways, pairs)
    print("Intersections:")
    for k, v in xs.items():
        print(f"  {k}: {v}")

    named = {
        "union-station": "Union Station, 401 South Jackson Street, Seattle",
        "occidental-square": "Occidental Square, Seattle",
        "nord-alley": "Nord Alley, Seattle",
        "waterfall-garden-park": "Waterfall Garden Park, Seattle",
        "prefontaine-place": "Prefontaine Place, Seattle",
        "overlook-walk": "Overlook Walk, Seattle",
    }
    geo = {}
    print("Geocoding named places (Nominatim)...")
    for key, q in named.items():
        geo[key] = geocode(q)
        print(f"  {key}: {geo[key]}")
        time.sleep(1.2)  # Nominatim usage policy: 1 req/sec max

    # Persist for the renderer
    out = {
        "bbox": {"south": SOUTH, "west": WEST, "north": NORTH, "east": EAST},
        "attribution": "Map data (c) OpenStreetMap contributors, ODbL",
        "ways": [{k: v for k, v in w.items() if k != "nodes"} for w in ways],
        "intersections": xs,
        "geocoded": geo,
    }
    DATA.mkdir(exist_ok=True)
    (DATA / "streets.json").write_text(json.dumps(out, separators=(",", ":")))
    print(f"Wrote data/streets.json ({(DATA / 'streets.json').stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
