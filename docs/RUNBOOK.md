# Astro Radar runbook

Plain language notes for running astroradar.io: how it gets built, where its data comes from, what it costs, how to undo a bad change and what to do when a source goes down.

## How the site is built and published

- **The site is static.** GitHub Pages serves it, and it is built from the `main` branch by the "Build and deploy site" workflow (`.github/workflows/pages.yml`).
- **When it runs:** on every push to `main`, every 30 minutes on a timer, and by hand from the Actions tab ("Run workflow").
- **Each run does three things:**
  1. Fetches the launch list from Launch Library 2 (`scripts/fetch_launches.py`), along with the ISS orbital elements from CelesTrak.
  2. Builds the page (`python3 build.py`).
  3. Publishes `dist/`.
- **If the launch fetch fails,** the run reuses the last published `launches.json`, so the site keeps working with slightly older data.
- **Pull requests** run the checks workflow (`.github/workflows/checks.yml`): the tests, the page smoke test, the contrast, palette and performance budget tests, and the provider link check. A red check means do not merge yet.
- **Every Monday** the link check workflow (`links.yml`) opens an issue if a provider link breaks.

## Where the data comes from

| Data | Source | Key | Limits | Cost |
|---|---|---|---|---|
| Launches | Launch Library 2, The Space Devs (ll.thespacedevs.com) | none | 15 requests an hour without a key. The deploy uses 1 or 2 a run; the Worker caps itself at 10 an hour | free |
| Live launch updates while the page is open | the Cloudflare Worker in `worker/` (the same data, cached 5 minutes) | none | Cloudflare's free plan is enough (worker/README.md) | free |
| Weather at launch time | National Weather Service (api.weather.gov), asked by each visitor's browser | none | generous; no key | free |
| ISS orbital elements | CelesTrak (celestrak.org), with the launches | none | one small request a run | free |
| Space today (Earth, Sun, picture of the day, asteroids) | NASA APIs through `scripts/fetch_nasa.py` | `NASA_API_KEY` secret, else DEMO_KEY | DEMO_KEY: 30 an hour and 50 a day per address; a free personal key: 1,000 an hour | free |
| Mission photos on NASA launch pages | NASA Image and Video Library | none | none stated | free |
| Earth textures, logos, fonts | files in the repository (`assets/`) | none | none | free |
| The launch pages' launch areas (NASA GIBS); the share cards' NASA ISS photograph ISS030E055569, used at build time only | files in the repository (`assets/earth/`, public domain, see SOURCES.md there): one launch area (19 to 274 KB) on a launch page; the main page has no photo (one design, mission control) | none | GitHub Pages bandwidth (100 GB a month soft limit) | free |

The deploy (`pages.yml`) runs the NASA fetch before every build. A source that fails keeps the copy last committed in `data/nasa.json`, marked stale on the page; `docs/live-data-workflow.md` has the details.

Hosting costs nothing: GitHub Pages, and Cloudflare's free plan for the Worker. The domain registration is the only bill.

## Once a month: the iPhone check

The things only a real iPhone shows (Home Screen install, the compass, push, offline, Low Power Mode) are in `docs/IPHONE-CHECK.md`: ten minutes, with a log table at its end.
## Speed

`python3 scripts/speed_check.py` runs Lighthouse as a phone on the live main page and one launch page (needs Node and Chrome) and adds a row to `docs/SPEED-LOG.md`. It fails only when a page's score is 15 points under, or its LCP 50 percent and a second over, the median of its last three rows. `.github/workflows/speed.yml` runs it on the 3rd of each month (`--no-log`: it puts the row in the run's summary and opens an issue labelled `speed` on a big drop); add that month's row to the log in a pull request. A drop usually means a new script, font, image or layout shift: check `tests/test_budget.py` first, then the main page's size and the phone LCP in `tests/hero.cjs`.

## Is the live site healthy?

**One command:** `python3 scripts/health_check.py` checks the page, the feed's age (120 minutes at most), a launch page, the sitemap and robots.txt, and the key files, and exits nonzero with one line per problem. `.github/workflows/health.yml` runs it every 3 hours (feed age limit 480 minutes, because the scheduled deploy runs late), opens one issue labelled `health` when it fails (or comments on the open one) and closes it when a later run passes. The steps below are the same checks by hand.

Run these checks, quickest first:

1. **Open https://astroradar.io.** The hero should show a launch with a countdown. A small grey tag reading "Sample" or "Offline" near the title means the live data did not load.
2. **Open https://astroradar.io/launches.json.** It shows `"generated"`, the time of the last refresh, which should be within the last hour or so. If it is hours old, the deploy workflow is failing.
3. **Look at the Actions tab on GitHub.** Under "Build and deploy site", each run should be green, one every 30 minutes. A red run shows its log; the fetch step names the source that failed.
4. **Check the Worker, if `FEED_URL` is set.** Open the Worker's address with `/feed`. The `X-Feed-Source` response header says whether it is serving fresh Launch Library data or the fallback copy.
5. **Use the diagnostics on a phone.** Add `?fps` to the address for an overlay showing the frame rate and the tier.

## Undo a bad merge

Use the safe way, which keeps history:

1. Open the merged pull request on GitHub and press **Revert**. GitHub opens a new pull request that undoes it.
2. Merge that revert pull request. The deploy runs on its own and the site is back within a few minutes.

If the GitHub button is not offered, do it from a terminal:

```bash
git checkout main
```

```bash
git pull
```

```bash
git revert -m 1 <merge commit id>
```

```bash
git push
```

Never force push `main`. To put the site back in a hurry while you investigate, open Actions, choose "Build and deploy site", press "Run workflow", and pick an older commit or tag if the workflow offers it.

## When a source goes down

| Source down | What visitors see | What to do |
|---|---|---|
| Launch Library 2 | The last good launch list keeps showing. The deploy reuses the last published `launches.json`, and the Worker serves its last good copy, marked stale | Usually nothing; it recovers by itself. If it lasts more than a day, check thespacedevs.com for news. An HTTP 429 means the hourly limit was hit: wait an hour |
| The Cloudflare Worker | The page falls back to `launches.json` on its own (`fetchFeed`) | Nothing urgent. Redeploy from `worker/` (README there) when convenient, or clear the `FEED_URL` variable to stop using the Worker |
| National Weather Service | The visibility rating says clouds are not counted (it never uses sample weather) | Nothing; it is per visitor and recovers by itself |
| CelesTrak | The ISS card keeps the last good elements, marked stale, and shows nothing once they are ten days old | Nothing urgent |
| NASA APIs | Each Space today card keeps its last good data, marked with its age. A source that never answered shows no card | Nothing urgent. If DEMO_KEY is the problem (HTTP 429), add a free key from https://api.nasa.gov/ as the repository secret `NASA_API_KEY` |
| GitHub Pages or Actions | The site may be stale or unreachable | Check https://www.githubstatus.com. Nothing in this repository can fix it |
| A provider's website or stream link | One Watch or website link fails | The Monday link check opens an issue. Fix the link in `data/providers.json`, run `sh scripts/check_providers.sh`, and use only official links |

## Launch alerts (push is on, email is off)

Alerts run on the Cloudflare Worker (`worker/`), not on GitHub Pages. The site only shows the bell when `data/config.json` has `"alerts": {"on": true, "url": <the Worker>}`.

- **Switch off at once (nothing more is sent):** `cd worker`, then `npx wrangler secret delete VAPID_PRIVATE` (and `RESEND_KEY` if email is ever on). Stored subscriptions stay under their own deletion rules.
- **Switch off on the site:** set `"on": false` in `data/config.json` and merge. The bell, the script and the Privacy section go with the next deploy.
- **Rotate the push keys:** `cd worker && node setkeys.mjs`. It makes a new key pair, uploads `VAPID_PUBLIC`, `VAPID_PRIVATE` and `VAPID_SUBJECT` as Worker secrets and shows none of them. Old subscriptions were made with the old public key, so each browser sends its subscription again within a day (the page does this by itself) and alerts to a browser that has not yet done so fail quietly until it does.
- **Read the Worker's logs:** `cd worker && npx wrangler tail` (live), or the Cloudflare dashboard, Workers, astro-radar-feed, Logs. Look for push send failures (a 404 or 410 from a push service means that subscription is gone and is dropped) and for `429` from Launch Library.
- **Redeploy the Worker** after any change in `worker/src/` (`cd worker && npm test && npx wrangler deploy`). A merged pull request does not deploy it.
- **If alerts look late or missing:** check the Worker cron is running (dashboard, Triggers), that the feed is fresh (`python3 scripts/health_check.py`), and that Launch Library has not throttled the Worker (`X-Feed-Source: fallback` on the feed means it has).
- Go live and switch off steps in full: `docs/ALERTS-GO-LIVE.md`, `docs/ALERTS-SETUP.md`.

## The feed, deploys and rolling back

- **A stale feed:** the scheduled deploy can run hours late. The page asks the Worker every minute and asks Launch Library itself when `launches.json` is over 40 minutes old, so a late deploy rarely shows. To refresh by hand: Actions, Build and deploy site, Run workflow.
- **A failed deploy:** the deploy step retries once. If it still fails, read `docs/DEPLOY-HEALTH.md`; the live site keeps the last good deploy.
- **Roll back a bad merge:** see Undo a bad merge above. Revert the merge commit on a branch and open a pull request; never push to `main`.
- **CI takes about 27 minutes of a 30 minute limit:** a run can be cancelled in the smoke step. Re-run only the failed job (`gh run rerun <id> --failed`). The fix is `docs/ci-speedup.diff` (a workflow edit that only George applies, `docs/CI-SPEEDUP.md`).

## Regenerating media

These files are made by scripts and committed:

- **The share cards' photo** (`assets/earth/hero-wide-2560.webp`, the NASA ISS night photograph; the main page has no photo since design A was chosen): `python3 scripts/make_earth_stills.py [--cache DIR] [names]`. It fetches the original over https (about 2 MB) and needs Pillow 11.3 or later (AVIF) and numpy. The crops and grading are in `STILLS` there (the limb glow field is `None`: the airglow is the photo's own; the last field cleans the grain in the black of space). After it, run `python3 scripts/make_og_image.py` so the site's link preview matches; every source and its rights are in `assets/earth/SOURCES.md`. Use only NASA authored photographs with no copyright notice (no ESA, JAXA or private photographer) and no station hardware in the crop, and record them there first.
- **The launch areas** (`assets/earth/areas/`, each site from space, shown still on its launch pages): `python3 scripts/make_areas.py [--end YYYY-MM-DD] [keys]`. It reads NASA GIBS's cached tiles (no key), scores 120 small copies per site and keeps the clearest single day; a full run takes about 10 minutes. Run it again now and then; add a site to `AREAS` there with its centre from Launch Library's pad coordinates.
- **The Worker, after a feed change** (a new field in `scripts/fetch_launches.py` and `worker/src/feed.js`, such as `desc` and `lu` in November 2026): `cd worker && npm test && npx wrangler deploy`. Until then the live feed lacks the field; the page copes, since every field it reads is optional.
- **Logo PNGs for share cards:** `node scripts/render_logo_pngs.cjs`, after adding or changing a logo.
- **The QR code** on /ksc: `python3 scripts/make_qr.py`.

After any of these, run the performance budget test (`python3 -m unittest tests.test_budget`). It fails if a file grew past its limit.
