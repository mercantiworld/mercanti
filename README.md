# Mercantiworld

Technology with purpose.

Mercantiworld is an independent technology company specialising in bespoke software engineering and purpose-built digital products.

Production website: https://mercantiworld.com/

## Website

The 2027 website is a static HTML site published on GitHub Pages. Its shared styling, scripts, brand assets and self-hosted fonts are in `assets/redesign/`.

- `index.html`: Homepage
- `engineering.html`: Bespoke software engineering
- `products.html`: Specialist digital products
- `work.html`: Selected work
- `about.html`: Company philosophy
- `get-started.html`: Project enquiries
- `mercanti-one.html`, `mercanti-shop.html`, `ballyclare-medical.html`: Dedicated product and project pages

Ballyclare Medical is a software engineering project, not a live clinical service. The dedicated B2B website is https://ballyclare-practice.com/.

## Development and quality checks

Run a local static server from the repository root:

```sh
python3 -m http.server 8000
```

Open http://localhost:8000/. For automated browser and Lighthouse checks, see [qa/README.md](qa/README.md). Run the search checks with:

```sh
python3 -m unittest discover -s qa -p 'test_seo.py'
```

The existing enquiry integration, consent preferences and analytics remain unchanged.

## Search discovery

- `robots.txt` defines crawler permissions.
- `sitemap.xml` lists canonical public marketing pages. Update the affected `lastmod` dates when substantive page content, links or structured data change; do not reset dates for unrelated commits.
- `llms.txt` provides an optional summary for AI agents.
- `old.html` is an archived design with `noindex, follow`. Do not add it to the sitemap or block crawlers from reading its noindex directive.
- `terms.pdf` and `privacy.pdf` remain publicly linked legal documents; do not rewrite them as part of SEO work.

See [README-redesign.md](README-redesign.md) for deployment and IndexNow notes.

Mercantiworld is the trading name of Mercanti Digital Ltd (company number 16496079).
