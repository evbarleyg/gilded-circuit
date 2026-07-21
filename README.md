# The Gilded Circuit

Engagement shoot scouting guide for Pioneer Square, Seattle. Static single-page site plus data.

- `index.html` — the site (self-contained; open it in a browser to preview)
- `data/locations.json` — every location, with verification status
- `data/shot-list.md` — shot list draft
- `assets/` — photos go here
- `CLAUDE.md` — the task brief for Claude Code

## Preview locally

Open `index.html` in a browser. No build step, no dependencies.

## Deploy — pick one

**Netlify Drop (fastest, no CLI):** drag this folder onto app.netlify.com/drop. Rename the site slug afterward. Use a personal account.

**GitHub Pages via Claude Code:** create a public repo under a personal GitHub account (never an Anthropic org), commit the folder contents at the repo root, enable Pages from `main` / root, and share the resulting URL.

## Not in scope

No accounts, forms, analytics, cookies, or trackers. `noindex, nofollow` stays on. The page is for one photographer and one couple.
