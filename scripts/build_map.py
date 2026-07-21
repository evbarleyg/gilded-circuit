#!/usr/bin/env python3
"""Render the walking-circuit map as static SVG.

Reads data/streets.json (OSM geometry, fetched by scripts/fetch_geodata.py)
and data/locations.json (stops, route, coordinates). Writes:

  assets/map.svg        - standalone, colors baked in (dark)
  index.html            - map markup injected between <!-- MAP:BEGIN/END -->
  shot-list.html        - same markup injected (that page restyles it for print)

The geography is baked in at build time: no API keys, no tile requests, no
scripts on the page. Streets (c) OpenStreetMap contributors, ODbL.

Usage: python3 scripts/build_map.py
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STREETS = json.loads((ROOT / "data" / "streets.json").read_text())
LOCS = json.loads((ROOT / "data" / "locations.json").read_text())

W = 780.0
MARGIN = 26.0
# Render window: tighter than the fetch box - the walking circuit plus a block of context.
BB = {"south": 47.5977, "north": 47.6053, "west": -122.3366, "east": -122.3270}
LAT0 = (BB["north"] + BB["south"]) / 2
COS = math.cos(math.radians(LAT0))
K = (W - 2 * MARGIN) / ((BB["east"] - BB["west"]) * COS)  # px per degree (lat units)
H = round((BB["north"] - BB["south"]) * K + 2 * MARGIN)
PAD = 60  # px: how far outside the canvas we still draw geometry

# Curated street labels: OSM name -> display text
STREET_LABELS = {
    "Yesler Way": "Yesler Way",
    "1st Avenue": "1st Ave",
    "2nd Avenue": "2nd Ave",
    "2nd Avenue Extension South": "2nd Ave Ext",
    "3rd Avenue": "3rd Ave",
    "4th Avenue": "4th Ave",
    "1st Avenue South": "1st Ave S",
    "2nd Avenue South": "2nd Ave S",
    "3rd Avenue South": "3rd Ave S",
    "4th Avenue South": "4th Ave S",
    "Occidental Avenue South": "Occidental",
    "South Washington Street": "S Washington St",
    "South Main Street": "S Main St",
    "South Jackson Street": "S Jackson St",
    "South King Street": "S King St",
    "Cherry Street": "Cherry St",
    "James Street": "James St",
    "Columbia Street": "Columbia St",
    "Marion Street": "Marion St",
    "Alaskan Way": "Alaskan Way",
}


def proj(lat, lon):
    x = MARGIN + (lon - BB["west"]) * COS * K
    y = MARGIN + (BB["north"] - lat) * K
    return round(x, 1), round(y, 1)


def path_d(coords):
    pts = [proj(lat, lon) for lat, lon in coords]
    return "M" + " L".join(f"{x} {y}" for x, y in pts)


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def visible(pts):
    return any(-PAD <= x <= W + PAD and -PAD <= y <= H + PAD for x, y in pts)


def street_layers():
    groups = {"coast": [], "rail": [], "alley": [], "ped": [], "street": [], "arterial": []}
    for w in STREETS["ways"]:
        kind = {"pedestrian": "ped"}.get(w["kind"], w["kind"])
        if kind not in groups or len(w["coords"]) < 2:
            continue
        if kind == "rail" and "streetcar" not in (w.get("name") or "").lower():
            continue  # keep the First Hill Streetcar; drop heavy-rail yards
        pts = [proj(lat, lon) for lat, lon in w["coords"]]
        if not visible(pts):
            continue
        groups[kind].append("M" + " L".join(f"{x} {y}" for x, y in pts))
    out = []
    cls = {"coast": "m-coast", "rail": "m-rail", "alley": "m-alley", "ped": "m-ped",
           "street": "m-street", "arterial": "m-arterial"}
    for kind in ("coast", "rail", "alley", "ped", "street", "arterial"):
        if groups[kind]:
            out.append(f'<path class="{cls[kind]}" d="{" ".join(groups[kind])}"/>')
    return "\n  ".join(out)


def street_names():
    """Label each curated street once, at the arc-midpoint of its longest
    on-canvas way, preferring geometry near the centre of the canvas."""
    cx, cy = W / 2, H / 2
    best = {}
    for w in STREETS["ways"]:
        name = w.get("name")
        if name not in STREET_LABELS:
            continue
        pts = [proj(lat, lon) for lat, lon in w["coords"]]
        pts = [p for p in pts if 40 <= p[0] <= W - 40 and 40 <= p[1] <= H - 40]
        if len(pts) < 2:
            continue
        length = sum(math.hypot(x2 - x1, y2 - y1) for (x1, y1), (x2, y2) in zip(pts, pts[1:]))
        if length < 45:
            continue
        gx = sum(p[0] for p in pts) / len(pts)
        gy = sum(p[1] for p in pts) / len(pts)
        score = length - 0.6 * math.hypot(gx - cx, gy - cy)
        if score > best.get(name, (-1e9,))[0]:
            best[name] = (score, pts)
    out = []
    for name, (score, pts) in best.items():
        # walk to the arc midpoint
        total = sum(math.hypot(x2 - x1, y2 - y1) for (x1, y1), (x2, y2) in zip(pts, pts[1:]))
        if total < 45:
            continue
        half, acc = total / 2, 0.0
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            seg = math.hypot(x2 - x1, y2 - y1)
            if acc + seg >= half and seg > 0:
                t = (half - acc) / seg
                mx, my = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
                ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
                break
            acc += seg
        else:
            continue
        if ang > 90:
            ang -= 180
        elif ang < -90:
            ang += 180
        out.append(
            f'<text class="m-streetname" x="{mx:.1f}" y="{my - 5:.1f}" '
            f'transform="rotate({ang:.1f} {mx:.1f} {my:.1f})">{esc(STREET_LABELS[name])}</text>')
    return "\n  ".join(out)


def loc_point(loc_id):
    for loc in LOCS["locations"]:
        if loc["id"] == loc_id:
            return proj(loc["latitude"], loc["longitude"])
    raise KeyError(loc_id)


def diamond(x, y, r):
    return f"M{x} {y - r} L{x + r} {y} L{x} {y + r} L{x - r} {y} Z"


def stops_layer():
    m = LOCS["map"]
    out = ['<path class="m-route" d="' + path_d(m["route"]) + '"/>']
    for ref in m.get("reference", []):
        x, y = loc_point(ref["location"])
        out.append(f'<circle class="m-ref" cx="{x}" cy="{y}" r="3.2"/>')
        anchor = ref.get("anchor", "start")
        out.append(f'<text class="m-reflabel" text-anchor="{anchor}" x="{x + ref.get("dx", 7):.1f}" '
                   f'y="{y + ref.get("dy", 3):.1f}">{esc(ref["label"])}</text>')
    for alt in m.get("alternates", []):
        x, y = loc_point(alt["location"])
        out.append(f'<path class="m-alt" d="{diamond(x, y, 9)}"/>')
        anchor = alt.get("anchor", "start")
        out.append(f'<text class="m-label" text-anchor="{anchor}" x="{x + alt.get("dx", 12):.1f}" '
                   f'y="{y + alt.get("dy", 4):.1f}">{esc(alt["label"])}</text>')
    for stop in m["stops"]:
        x, y = loc_point(stop["location"])
        out.append(f'<path class="m-stop" d="{diamond(x, y, 9)}"/>')
        anchor = stop.get("anchor", "start")
        tx, ty = x + stop.get("dx", 14), y + stop.get("dy", 4)
        first = f'<tspan class="m-numeral">{esc(stop["numeral"])}</tspan>'
        second = f'<tspan class="m-label" dx="7">{esc(stop["label"])}</tspan>'
        out.append(f'<text text-anchor="{anchor}" x="{tx:.1f}" y="{ty:.1f}">{first}{second}</text>')
    return "\n  ".join(out)


def furniture():
    # north arrow, scale bar, bay label, attribution
    px_per_m = K / 111320.0  # metres per degree of latitude
    bar_m = 152.4  # 500 ft
    bx, by = MARGIN + 8, H - MARGIN - 10
    bl = bar_m * px_per_m
    nx, ny = W - MARGIN - 12, MARGIN + 14
    return "\n  ".join([
        f'<g class="m-north"><path d="M{nx} {ny + 22} L{nx} {ny - 2} M{nx - 5} {ny + 8} L{nx} {ny - 2} L{nx + 5} {ny + 8}"/>'
        f'<text x="{nx}" y="{ny + 36}" text-anchor="middle">N</text></g>',
        f'<g class="m-scale"><path d="M{bx} {by} L{bx + bl:.1f} {by} M{bx} {by - 4} L{bx} {by + 4} '
        f'M{bx + bl:.1f} {by - 4} L{bx + bl:.1f} {by + 4}"/>'
        f'<text x="{bx}" y="{by - 8}">500 ft</text></g>',
        f'<text class="m-water" x="{MARGIN + 4}" y="{MARGIN + 16}">&#8598; waterfront overlook, 12 min west of the pergola</text>',
        f'<text class="m-attr" x="{W - MARGIN - 6}" y="{H - MARGIN - 4}" text-anchor="end">'
        f'Streets &#169; OpenStreetMap contributors, ODbL</text>',
    ])


def svg_markup(role_note=True):
    title = "Walking map: the evening circuit through Pioneer Square, Seattle"
    return (
        f'<svg class="circuit-map" viewBox="0 0 {int(W)} {H}" role="img" '
        f'xmlns="http://www.w3.org/2000/svg">\n'
        f'  <title>{title}</title>\n'
        f'  <desc>Streets of Pioneer Square with the six numbered stops of the shoot in walking order, '
        f'from the pergola at 1st and Yesler to Smith Tower. Map data from OpenStreetMap.</desc>\n'
        f'  <rect class="m-bg" x="0" y="0" width="{int(W)}" height="{H}"/>\n'
        f'  {street_layers()}\n'
        f'  {street_names()}\n'
        f'  {stops_layer()}\n'
        f'  {furniture()}\n'
        f'</svg>'
    )


STANDALONE_STYLE = """
  .m-bg{fill:#0a0e0c}
  .m-coast{fill:none;stroke:#93a196;stroke-width:1.6;opacity:.7}
  .m-rail{fill:none;stroke:#93a196;stroke-width:1.1;stroke-dasharray:2 4;opacity:.55}
  .m-alley{fill:none;stroke:#c8a45c;stroke-width:.9;opacity:.32}
  .m-ped{fill:none;stroke:#c8a45c;stroke-width:1.4;stroke-dasharray:3 3;opacity:.55}
  .m-street{fill:none;stroke:#c8a45c;stroke-width:1.3;opacity:.34}
  .m-arterial{fill:none;stroke:#c8a45c;stroke-width:2.2;opacity:.5}
  .m-streetname{font:500 10px 'Josefin Sans','Gill Sans',sans-serif;letter-spacing:.14em;text-transform:uppercase;fill:#ead9a8;opacity:.72;text-anchor:middle;paint-order:stroke fill;stroke:#0a0e0c;stroke-width:4;stroke-linejoin:round}
  .m-route{fill:none;stroke:#ead9a8;stroke-width:2.2;stroke-dasharray:6 5;stroke-linecap:round;opacity:.9}
  .m-stop{fill:#c8a45c;stroke:#0a0e0c;stroke-width:2}
  .m-alt{fill:#0a0e0c;stroke:#c8a45c;stroke-width:1.6}
  .m-ref{fill:#93a196;opacity:.8}
  .m-reflabel{font:italic 12px 'EB Garamond',Georgia,serif;fill:#93a196}
  .m-numeral{font:500 20px 'Bodoni Moda',Didot,Georgia,serif;fill:#c8a45c;paint-order:stroke fill;stroke:#0a0e0c;stroke-width:4;stroke-linejoin:round}
  .m-label{font:500 11px 'Josefin Sans','Gill Sans',sans-serif;letter-spacing:.16em;text-transform:uppercase;fill:#f1e9d6;paint-order:stroke fill;stroke:#0a0e0c;stroke-width:4;stroke-linejoin:round}
  .m-north path,.m-scale path{fill:none;stroke:#c8a45c;stroke-width:1.2}
  .m-north text,.m-scale text{font:500 11px 'Josefin Sans','Gill Sans',sans-serif;letter-spacing:.2em;fill:#c8a45c}
  .m-water{font:italic 14px 'EB Garamond',Georgia,serif;fill:#93a196;opacity:.8}
  .m-attr{font:400 11px 'Josefin Sans','Gill Sans',sans-serif;letter-spacing:.06em;fill:#93a196;opacity:.9}
"""


def standalone_svg():
    body = svg_markup()
    style = f'<style>{STANDALONE_STYLE}</style>\n  '
    return re.sub(r"(<title>)", style + r"\1", body, count=1) + "\n"


def inject(html_path):
    p = ROOT / html_path
    if not p.exists():
        return False
    text = p.read_text()
    if "<!-- MAP:BEGIN -->" not in text:
        return False
    svg = svg_markup()
    new = re.sub(r"<!-- MAP:BEGIN -->.*?<!-- MAP:END -->",
                 lambda m: "<!-- MAP:BEGIN -->\n" + svg + "\n<!-- MAP:END -->",
                 text, flags=re.S)
    p.write_text(new)
    return True


def main():
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "map.svg").write_text(standalone_svg())
    print("wrote assets/map.svg", (ROOT / "assets" / "map.svg").stat().st_size // 1024, "KB")
    for page in ("index.html", "shot-list.html"):
        print(f"injected into {page}:", inject(page))


if __name__ == "__main__":
    main()
