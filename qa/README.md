# Mercantiworld website QA

Run from the repository root: `npm install --prefix qa`, `npx --prefix qa playwright install`, then `npm --prefix qa test` or `npm --prefix qa run lighthouse` (requires Python 3 and Chrome for Lighthouse).

GitHub Actions runs browser checks and Lighthouse on pushes and pull requests. Reports are retained as workflow artifacts. Lighthouse targets 90+ as warnings initially; browser failures fail the job. WebKit is a Safari-engine approximation, not a substitute for real Safari or iOS testing. Axe checks are not proof of WCAG compliance. Enquiry tests mock Formspree; no actual email is sent. No deployment is performed.
