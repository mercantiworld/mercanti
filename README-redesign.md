# Mercantiworld 2027 — Site redesign review build

This archive is a **partial overlay**, not a full repository clone. It contains only new and replacement files. Apply the contents to the `site-redesign` branch of `mercantiworld/mercanti`, preserving all other existing files.

## Pages

- `index.html` — Home (replaces the old homepage on the redesign branch)
- `engineering.html` — Engineering
- `products.html` — Products
- `work.html` — Our work
- `about.html` — About
- `get-started.html` — Enquiry prototype
- `assets/redesign/` — Shared CSS, JavaScript, vector mark and favicon

## Important preservation requirements

**Do not delete or replace** `old.html`, legacy `/assets/`, `/bootstrap/`, `/fontawesome/`, `/src/`, `/swiper/` or `/public/` directories. They are retained as dependencies for the original design. Also retain `CNAME`, `.nojekyll`, the Google verification file, `terms.pdf`, `privacy.pdf`, `robots.txt`, `sitemap.xml`, `llms.txt` and `README.md` until reviewed individually.

## Review notes

- Architecture images are still inline SVG illustrations pending approved sunrise photography, notably **Emerging Light** on About.
- Google Fonts serves Manrope over the network.
- The enquiry form opens the visitor's email application. No server submission is configured.
- No analytics or production QA is included.
- `assets/redesign/` is deliberately isolated from the legacy assets.
- The inline connection-mark SVGs use the full viewBox so the sage dot is not clipped.

Run a local server from the site root (`python3 -m http.server 8000`) and open `http://localhost:8000/` to review navigation.