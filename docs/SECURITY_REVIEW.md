# Security and privacy review (Phase 17 C, 16 December 2026)

Method: a read only audit of the page scripts, the Python page builders, the Worker and the service worker (a separate reviewer read each place feed, Launch Library, news or stored data reaches a page; the findings below were checked against the code), then the fixes with tests. No high severity finding. Alerts are on (push only); sign in, analytics, the error log, sightings and support are off, and were reviewed as if on.

## Fixed (each with a test that fails without it)
| # | Where | Finding | Fix | Test |
|---|---|---|---|---|
| M1 | Worker `alertstate.js` Go outside | A client chooses its own latitude and longitude, so many sign ups with different points could use up the 50 outgoing requests a run and starve other subscribers | at most 15 new forecast points a minute; the rest wait for the next minute | worker suite (cap path), reviewed |
| M2 | Worker push sign up and update | key fields had no length or format check, so junk subscriptions stayed forever | p256dh must decode to 65 bytes and auth to 16, and be short | `worker/test/alerts.test.mjs` (four junk key shapes get 400) |
| L3 | Worker manage and unsubscribe pages | could be framed (clickjacking) | `frame-ancestors 'none'` and `X-Frame-Options: DENY` | `tests/test_hostile_input.py` |
| L4 | `src/compare.js` | `/compare/?r=%E0%A4%A` threw a URI error and left the table empty | safe decode | `tests/compare.cjs` (fails without the fix) |
| L5 | `src/app.js`, `lookup.js` | a corrupt saved place (city not text) or reminders (not an object) broke boot into the "Couldn't load" screen on every visit | type checks | `tests/test_hostile_input.py` |
| L6 | `archive_pages.py`, `week_pages.py` | replay link written without the https check the other pages use (no exploit today: the feed script already filters) | same check | `tests/test_hostile_input.py` |
| L7 | `src/logcore.js` | an imported site name like `constructor` passed as known | own property check | `tests/test_hostile_input.py` |
| C2 | Privacy page, push only text | the push form counts sign ups per day by a hashed IP address, the page said so only for email | sentence added (and Spanish) | `tests/test_alerts.py` |

## Left, and why
- L1 sightings and L2 error log (both off): the origin check is not authentication, so a script could fill the hourly cap or the day's error groups. A real fix needs a Turnstile or signed token, which is a product decision for the day either is turned on. Written into the go live notes; the review script treats rows as untrusted. Also then: escape `@` and `#` in `scripts/errors_summary.py` before it writes the issue table.
- Launch pages' policy has no `form-action 'self'` (info): launch pages have no form that posts anywhere but the page's own script; add it with the next change to `csp_for`.
- The site can be framed (info): GitHub Pages cannot send headers and a meta policy cannot carry `frame-ancestors`. The embed (Part D) is built to be framed, so this is the intended state for `/embed/` only; nothing sensitive is on any page that needs a click to harm.
- Dev dependencies: `npm audit` for the Worker reports 4 issues (1 moderate, 3 high) all in `wrangler`'s local development stack (`ws`, `semver`, miniflare), none in what the Worker runs (`npm audit --omit=dev`: 0). Not updated: a wrangler major bump changes the deploy tool and needs George's deploy. CI's `pillow==11.0.0` is older than the fixes in 11.3; it only opens our own generated images, and the deploy uses 11.3 from a wheel.

## Clean
Every `innerHTML` use in `src/*.js` escapes feed text or uses constants; URLs from the feed go through an https only check; URL parameters are matched against whitelists or validated (`?launch`, `?next`, the ZIP boxes `^\d{5}$`); CSP on the main page has script hashes and no `unsafe-eval`; the service worker caches only same origin successful answers; the Worker's CORS echoes exact origins, error bodies are generic, internal routes are not public, push endpoints are limited to the four push services (no request forgery), tokens are random and stored hashed.

## Privacy audit (C2)
Outside hosts the page scripts talk to: api.weather.gov, services.swpc.noaa.gov, epic.gsfc.nasa.gov, eonet.gsfc.nasa.gov, celestrak.org, api.spaceflightnewsapi.net, ll.thespacedevs.com (only when the deploy is late), the feed Worker; images from NASA. Browser keys: `radar.alerts, learn, lessons, logexp, nerd, rem, trip, zip, zipinfo` (and the sign in keys, off); old `radar.user`, `radar.posts`, `radar.likes` are deleted on load. Cookies: none set by any script (`document.cookie` appears nowhere). The Worker logs nothing (no `console` calls); it keeps what the Privacy page lists. `tests/test_info_pages.py` already fails when a new key, host or cookie appears without the Privacy page saying so.

## Data quality (C3)
Checked against the pages a reader could open on 16 December 2026: providers' sites and YouTube channels (ULA, Arianespace, Firefly, Relativity, Northrop Grumman, JAXA, CNSA, NASA+, Blue Origin, Rocket Lab, ISRO), ten viewing places in `data/viewing_spots.json` (fees, hours, addresses all match the entries made 15 November), twelve Starlink shells (all match the Wikipedia list of launches). No discrepancy found. Fixed: the crewed rule missed `Shenzhou-24` and `Ax-5` with a hyphen (Launch Library writes a space today); both rules (`src/logcore.js`, `logbook_pages.py`) now take a space or hyphen, tested in `tests/logbook.test.mjs`. Could not read: spacex.com and blueorigin.com (refused), rocketlabcorp.com (403), the Vandenberg notice (403), so those links were not re-confirmed. Not verified from a page: whether Launch Library marks Starliner, Haven-1 or Gaganyaan G1 as Human Exploration (the rule counts them only by that type).
