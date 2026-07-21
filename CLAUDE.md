# The Gilded Circuit — engagement shoot guide

Single-page scouting site for an engagement photo shoot in Pioneer Square, Seattle, anchored on Smith Tower. Aesthetic: art deco interiors, gilded rooms, observatory views, plus the brick square below.

Audience: the couple and their photographer. The photographer needs verified addresses, access rules, contacts, best-light timing, and a shot list they can work from on the day.

## What exists

- `index.html` — self-contained draft (inline CSS, Google Fonts, no framework, no build step). Design language is final; content is a first draft.
- `data/locations.json` — source of truth for every location. Many fields are marked `to_verify`. Coordinates are filled where known and `null` where they need geocoding.
- `data/shot-list.md` — draft shot list, organized by sequence stop, with priorities.
- `assets/` — empty; photos go here.

## Tasks, in order

1. **Verify every location.** For each entry in `data/locations.json`, confirm against the venue's own website or an official page: street address, cross streets, hours, whether professional or engagement photography needs coordination or a permit, and the right contact. Write findings into the `verification` object (`status`, `sources` as URLs, `checked_on` as ISO date, `notes`). Do not guess. Anything you cannot confirm stays `to_verify` and is flagged in a summary at the end of the run.
2. **Geocode the nulls.** Fill `latitude` / `longitude` for the street locations. Sanity-check that every point is inside Pioneer Square or the surrounding blocks.
3. **Make the data drive the page.** Refactor `index.html` so the interior cards, the street list, and the booking checklist render from `data/locations.json` (a small inline script that fetches the JSON is fine; a build script that inlines it is also fine). Keep the existing tokens, fonts, and markup patterns exactly. Do not introduce Tailwind or a component framework.
4. **Add real photographs.** Two or three per interior, one per street location. Source only from the venue's own gallery or press pages or clearly licensed sources; save to `assets/` with sensible filenames; add a one-line credit under each image; record the source URL and license in the location's `images` array. If licensing is unclear, leave the card typographic rather than pulling a random photo.
5. **Build out the shot list.** Expand `data/shot-list.md` per location: establishing, medium, tight, detail, candid. Note the light window, lens or framing intent, and gear constraints (handheld only in private lobbies). Keep the must-get and nice-to-have tiers. Then add a print-friendly page or section (`shot-list.html` or a `@media print` view) the photographer can save as a PDF one-pager.
6. **Add a small map.** A static image or a light client-side map with the pins from `data/locations.json`, plus the walking sequence. No API keys committed to the repo.
7. **Deploy** to a public link — GitHub Pages under Evan's personal GitHub account (never an Anthropic org), or Netlify. Return the live URL and confirm it loads over HTTPS.

## Constraints

- Static site only. No trackers, no analytics, no cookies. Keep `noindex, nofollow`.
- No prices or fees unless verified from an official source on the day of the run.
- Keep the Smith Tower events line (206.624.0795) unless the site now lists a different one.
- Copy voice: plain, sentence case, specific, no filler or marketing tone. Location facts over adjectives.
- American English. Use "photographer," not "vendor."
- Test on a phone-width viewport before deploying. No console errors.

## Design tokens (do not change)

- Colors: onyx `#0a0e0c` (page), emerald `#0f3d33` / `#0b2b24` (panels), brass `#c8a45c` (rules and ornament), pale gold `#ead9a8` (highlights), ivory `#f1e9d6` (text), sage `#93a196` (secondary), lacquer `#7a1f24` (single accent).
- Type: Bodoni Moda 500 (display; didone, deco-era, never hairline), EB Garamond (body), Josefin Sans 400-600 (labels, small caps, meta). Loaded from Google Fonts. Do not reintroduce thin faces such as Poiret One or 300-weight Josefin.
- Signature: the gold sunburst behind the hero title, double-rule gold borders, chamfered card corners, roman numerals only on the timeline (a real sequence).

## Definition of done

- Every interior card shows a verified badge (address, hours, access, contact) with sources logged in `data/locations.json`.
- Real photos on at least the five must-shoot interiors, credited.
- Shot list complete and printable.
- Live public URL returned; mobile check passed; a short list of anything still unverified.
