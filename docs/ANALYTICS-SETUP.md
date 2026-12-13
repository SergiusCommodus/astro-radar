# Page counts: setup

Astro Radar can count page views with Cloudflare Web Analytics, which says it sets no cookies, keeps nothing in the browser's storage and does not fingerprint or follow visitors. It is **off** until you turn it on, and off the site is exactly what it was.

1. In the Cloudflare dashboard open Web Analytics, Add a site, enter `astroradar.io`, and choose the JavaScript snippet option (not the automatic setup, which only works for sites proxied by Cloudflare; the site is on GitHub Pages).
2. Cloudflare shows a snippet with `data-cf-beacon='{"token": "..."}'`. The token is 32 characters, letters a to f and digits. It is a public site token that sits in every page's source, not a secret, so it can be in the repository.
3. Put it in `data/config.json`: `"analytics": {"on": true, "token": "<the token>"}`. Or build with `ANALYTICS=on ANALYTICS_TOKEN=<the token>`. A token that is not 32 hex characters stops the build.
4. Merge. Every page, English and Spanish (not `dist/artifact.html`), gets the beacon, every page's content security policy allows `https://static.cloudflareinsights.com` for scripts and `https://cloudflareinsights.com` for the beacon's report, and the Privacy page gains its Page counts section and changes its "no analytics scripts" wording.
5. To turn it off again set `"on": false`; the next build writes none of it.

What to check after turning it on: open the site with the browser's network tab, see `beacon.min.js` load and no cookie set, and wait a few minutes for the first counts in Cloudflare. Tests: `tests/test_analytics.py`.
