# Page counts: go live (George)

Page counts (Cloudflare Web Analytics) are built, tested and **off**. This is the one list to turn them on, in order, about 10 minutes
on a phone or a computer. Older detail: `docs/ANALYTICS-SETUP.md`. The code: `analytics.py`; the Privacy text: `info_pages.COUNTS`.

What it is: one small script from Cloudflare on every page that counts page views, where a visit came from, country, device, browser and
how fast the page loaded. Cloudflare says it sets no cookies, keeps nothing in the browser's storage and does not fingerprint or follow
anyone. Nothing a visitor types (the ZIP code) is sent to it.

## The list

1. **Open Cloudflare**, the same account as the feed Worker: dashboard, **Analytics & Logs**, **Web Analytics**, **Add a site**.
2. **Enter `astroradar.io`** and choose the **JavaScript snippet** (not the automatic setup: that needs the site behind Cloudflare's proxy,
   and Astro Radar is on GitHub Pages).
3. **Copy the token.** The snippet has `data-cf-beacon='{"token": "..."}'`. The token is 32 characters, only `0` to `9` and `a` to `f`.
   It is a public site token that every page shows in its source, not a secret; it is the only part of this that goes in the repository.
4. **Make the one change**, a pull request on GitHub (the website's pencil works on a phone): in `data/config.json` set
   `"analytics": {"on": true, "token": "<the 32 characters>"}`. Ask the planner or the builder to open it if you prefer; it is one line.
5. **Merge it when the checks are green.** A token that is not 32 hex characters stops the build, so a typo cannot ship.
   The next deploy (within 30 minutes) puts the script on every page, English and Spanish, lets each page's policy load it
   (`static.cloudflareinsights.com` for the script, `cloudflareinsights.com` for its report), and changes the Privacy page:
   - its opening says "no tracking scripts beyond one page counter" in place of "no analytics or tracking scripts";
   - it gains a **Page counts** section (`/privacy/#counts`), in Spanish too. The text is `info_pages.COUNTS`; read it once before you merge.
6. **Check it worked:** open https://astroradar.io/privacy/ and find Page counts. In Cloudflare's Web Analytics the first visits show
   within a few minutes. (On a computer, the browser's network tab shows `beacon.min.js` loading and no cookie set.)

## Turning it off

Set `"on": false` in `data/config.json` in a pull request and merge it. The next build writes none of it: no script, no policy host, and the
Privacy page goes back to "no analytics or tracking scripts". The token can stay in the file; with `on` false it is not used.

## Tested both ways (Phase 19 B1, 17 December 2026)

A local build with `ANALYTICS=on ANALYTICS_TOKEN=0123456789abcdef0123456789abcdef` (a made up token; nothing was turned on) and the usual build
with it off, each checked by `tests/test_analytics.py` (the Privacy page follows the switch, every page carries the script only when on),
`tests/test_info_pages.py` and `tests/test_espanol.py`.

Once it is on, the numbers to read each week are in `docs/WEEKLY.md`.
