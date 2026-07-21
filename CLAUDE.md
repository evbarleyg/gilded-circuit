# The Gilded Circuit — engagement shoot guide

Single-page scouting site for an evening engagement shoot in Pioneer Square, Seattle, anchored on Smith Tower. Audience: the couple and their photographer. Live at https://evbarleyg.github.io/gilded-circuit/ (GitHub Pages, deployed by `.github/workflows/pages.yml` on every push to `main`).

## State

- The plan is an evening, not a full day: a 3:30–4:00 PM start, the square in late-afternoon light, the Arctic Club interior, then Smith Tower for golden hour into blue hour. Weekday office lobbies (Seattle Tower, Exchange Building), King Street Station, and Union Station are "held in reserve" with reasons. Stop order was set by two clocks: Waterfall Garden Park's ~5:45 PM gate (so it comes second) and sunset (the tower gets the last hour).
- `data/locations.json` is the source of truth: locations with verification objects (status, sources, checked_on), the `sequence`, the `map` config (stops, route), the sun table, permit notes, and per-location `images` with credits. The HTML is hand-authored to match it; there is no build step beyond the map script.
- Map: `scripts/fetch_geodata.py` (Overpass + Nominatim) writes `data/streets.json`; `scripts/build_map.py` renders `assets/map.svg` and injects the same SVG between `<!-- MAP:BEGIN/END -->` in `index.html` and `shot-list.html`. Run it after any coordinate/route change. No tile services or API keys at page load; OSM attribution is on the map.
- Photos in `assets/` are all clearly licensed (Wikimedia Commons / Flickr CC) with a credit under each figure and records in `assets/CREDITS.md` + `data/locations.json`. Do not rehost venue or photographer imagery — link to it in the "See it" strips instead.

## Constraints

- Static only. No trackers, analytics, cookies, or client-side JS beyond the print button. Keep `noindex, nofollow`.
- Facts over adjectives; American English; call the shooter "the photographer". Costs and permits are treated as routine footnotes (the couple will pay them), not decision points — but every fee/hour/policy stays sourced or is plainly marked unverified with a "confirm by phone" flag.
- Prices only from official sources, dated. Verification records carry `checked_on`; update the date when you re-check.
- Test at a phone width and print `shot-list.html` before shipping copy changes. No console errors.

## Design tokens (do not change)

- Colors: onyx `#0a0e0c` (page), emerald `#0f3d33` / `#0b2b24` (panels), brass `#c8a45c` (rules and ornament), pale gold `#ead9a8` (highlights), ivory `#f1e9d6` (text), sage `#93a196` (secondary), lacquer `#7a1f24` (single accent).
- Type: Bodoni Moda 500 (display; never hairline), EB Garamond (body), Josefin Sans 400–600 (labels, small caps, meta), from Google Fonts. No thin faces.
- Signature: gold sunburst behind the hero title, double-rule gold borders, chamfered card corners, brass diamond bullets, roman numerals for the six stops. Photo "plates": thin faint-brass border, uppercase credit line beneath.

## Open

- Confirm-by-phone flags (also listed at the bottom of the page): Smith Tower Sales booking specifics for the date; Arctic Club photo policy / Dome Room availability; Waterfall Garden's posted gate hours; the $32 Seattle Parks photography permit once the date is fixed; a dusk scouting walk (canopy lights, fountain, fencing).
- Deferred by choice: rendering the page from `locations.json` via a build script (kept hand-authored to stay a plain static file).
