# Mercantiworld 2027 — production site notes

The redesigned website is live at https://mercantiworld.com/. The repository contains the production static pages and their shared assets, as well as the archived original site.

## Preservation

Keep `CNAME`, `.nojekyll`, Google verification files, legal PDFs and legacy asset directories unless their removal has been separately approved. Keep `old.html` crawlable but excluded from indexing. Design assets and analytics/consent functionality are not part of the v1.1 search release.

See [README.md](README.md) for page structure and local development.

## IndexNow

The IndexNow ownership key is a public verification text file at the domain root. It is not a private credential.

The `IndexNow` Actions workflow has independent validation and submission jobs. Submission is restricted to a successful `github-pages` deployment from main, or an explicit manual run on main. The workflow verifies that the deployed sitemap, key and selected URL content match the checked-out commit before posting to IndexNow. If a previous successful deployment can be identified, it submits only added, changed or removed URLs; otherwise it submits the current canonical pages and publicly linked legal PDFs. No archived page is submitted.

After the release is merged and published, confirm the Pages environment and that a deployment-status event triggers the workflow in Actions. If the built-in Pages publisher does not emit a usable event, run IndexNow manually from Actions on main after deployment. Manual runs submit the full current set (use once for release or recovery, not for repeated polling). A failed live verification prevents notification; retry after Pages finishes publishing.

The response codes 200 (received) and 202 (verification pending) are logged; other responses fail the submission job. Receipt is not a promise of indexing. Monitor Bing Webmaster Tools and use Google Search Console independently.

No hosting configuration migration is required. The existing Lighthouse workflow remains separate.
