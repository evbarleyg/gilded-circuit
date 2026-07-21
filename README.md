# The Gilded Circuit

An engagement-shoot scouting guide for Pioneer Square, Seattle: an evening circuit (3:30-4 PM start) anchored on Smith Tower. Static, single-page, no build step, no trackers.

Live (GitHub Pages, from `main`): **https://evbarleyg.github.io/gilded-circuit/**

- `index.html` — the guide (self-contained; inline CSS; the map SVG is injected between the `MAP:BEGIN/END` markers)
- `shot-list.html` — the photographer's printable one-pager (Print / Save as PDF button)
- `data/locations.json` — source of truth: every location, the evening sequence, map config, verification status and sources, image credits
- `data/shot-list.md` — the shot list in markdown
- `data/streets.json` — OpenStreetMap geometry for the map (regenerate, don't hand-edit)
- `assets/` — location photos (each credited on the page; full records in `assets/CREDITS.md`), the standalone `map.svg`, `og-cover.jpg`
- `scripts/fetch_geodata.py` — refetches street geometry and geocodes named places (Overpass + Nominatim; be gentle, they are free services)
- `scripts/build_map.py` — renders the map from the two data files and re-injects it into both HTML pages

## Updating

- Copy or hours change: edit `index.html` / `shot-list.html` and keep `data/locations.json` in step (it is the record of what was verified, when, and against which source).
- Move a stop, change the route, or re-pin a coordinate: edit `data/locations.json` (`sequence`, `map`, per-location `latitude`/`longitude`), then run `python3 scripts/build_map.py` and commit the regenerated pages.
- Photos: files in `assets/`, credit line under each figure, a record in the location's `images` array and in `assets/CREDITS.md`. Only clearly licensed sources are hosted here; the "See it" links on the page point outward to the strongest imagery instead of rehosting it.
- Deploy: push to `main`; the `pages.yml` workflow publishes. `noindex, nofollow` stays on both pages — this is for one couple and one photographer.

## Still open

Listed on the page under "Confirm by phone the week you book" and in `data/locations.json` (`verification.status` other than `verified`): the tower's photoshoot booking details for the specific date, the Arctic Club's unpublished photo policy and Dome Room availability, Waterfall Garden's real gate hours (posted sign only), the Parks photography permit once the date is fixed, and one dusk scouting walk (Occidental's canopy lights, the Prefontaine fountain running, any construction fencing on the plaza).
