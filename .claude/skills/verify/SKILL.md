---
name: verify
description: Verify the static site end to end - serve it, drive both pages in headless Chromium, and check console, images, requests, phone widths, tables, and print mode
---

# Verify (this repo)

Static site, no build. Serve the repo root and drive `index.html` and `shot-list.html` in a real browser.

## Handle

```bash
cd /workspace/gilded-circuit && python3 -m http.server 8734 --bind 127.0.0.1 &   # then http://127.0.0.1:8734/index.html
```

Headless Chromium lives at `/opt/pw-browsers/chromium-1194/chrome-linux/chrome` (Playwright: `p.chromium.launch(executable_path=...)`). It cannot reach github.io through the sandbox proxy; use `curl` for the live URL.

## Checks worth driving

- Load both pages: console must be clean (a missing favicon shows up as a 404), every `img` has `naturalWidth > 0`, and no request goes to a third-party host (fonts are self-hosted under `assets/fonts/`).
- Click the hero's "Shot list & print sheet" link and confirm navigation to `shot-list.html`.
- Phone widths 320 / 360 / 390 px: `document.documentElement.scrollWidth === window.innerWidth` on both pages (no horizontal scroll).
- `table.reserve` on shot-list.html: `scrollWidth <= .table-wrap.clientWidth` at 1180 px (the frames-table column CSS must not leak into it).
- Tab from the top of shot-list.html and confirm focus reaches a `.table-wrap` (`role=region`, `tabindex=0`) with a visible outline.
- `emulate_media("print")` on shot-list.html: body background white, `.print-btn` hidden (paper mode is deliberate; the dark PDFs we hand out are rendered from screen media with break rules injected).
- Meta: `og:image` must be an absolute URL; `noindex, nofollow` present on both pages.
- Map: after coordinate/route edits run `python3 scripts/build_map.py`, then screenshot `assets/map.svg` and eyeball label collisions around Yesler Way / S Main St.
- After a push, confirm the Pages deploy: latest run of `pages.yml` is `success` and `curl -sS https://evbarleyg.github.io/gilded-circuit/ | grep <a string you just changed>`.
