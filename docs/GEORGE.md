# Astro Radar in plain words

For George. One page. What the site does, every switch and where it is, what is off on purpose, and what to do when something breaks.

## What the site does

Astro Radar (astroradar.io) is the launch tracker for people who go outside to watch. It shows the next rocket launches with a countdown, tells you from your ZIP code whether you could see one and where to look, and has guides for watching, a space Academy with lessons, live space data and news, a logbook of launches you saw, and links to Astro for watching with friends. It is a static site: GitHub Pages serves it, and a build every 30 minutes pulls fresh launch data. Nothing needs a login. Your ZIP, reminders and logbook stay in the visitor's own browser.

## Where things live

- The site's code and pages: this repository, built from `main`. Nothing reaches the live site except a merged pull request.
- The live launch feed and the alerts: a Cloudflare Worker (`worker/`). A merge does **not** deploy it; you do: `cd worker && npm test && npx wrangler deploy`.
- Everything the team works from: `docs/RUNBOOK.md` (how to run it), `CLAUDE.md` (the rules the code follows), `ops/` (orders and status, not in git).

## The switches (all in `data/config.json`)

| Switch | State | What it does when on | Setup page |
|---|---|---|---|
| alerts | **ON** (push only) | A Get alerts bell; push notifications to browsers and Home Screen apps. Email is off | `docs/ALERTS-GO-LIVE.md` |
| auth (sign in) | off | Optional sign in with an Astro account | `docs/SIGNIN-SETUP.md`, `docs/SIGNIN-ASTRO.md` |
| analytics | off | Cloudflare page counts, no cookies | `docs/ANALYTICS-SETUP.md` |
| errors | off | The page reports its own script errors to the Worker | `docs/ERRORS-SETUP.md` |
| support | off | A Keep the radar running page with your support link | `support_page.py` (set `support.url`) |
| sightings | off | An unticked box on I saw it to send a sighting | `docs/SIGHTINGS-SETUP.md` |
| feedUrl | empty | The Worker's feed address; empty means the file launches.json only | `worker/README.md` |

To turn one on or off: change `on` in `data/config.json` in a pull request and merge it. A switch that touches money, accounts or privacy is yours to approve, never the team's.

## Off on purpose

Email alerts (needs a sending domain and a postal address), sign in, analytics, the error log, support and sightings. Each is built and tested and does nothing until you turn it on. Radar keeps no accounts or posts of its own and shows nothing that looks like Astro activity.

## When something breaks

1. **The site looks old or empty:** open https://astroradar.io/ and check the "Updated N ago" tag. Run `python3 scripts/health_check.py` (it names each problem). Then Actions, Build and deploy site, Run workflow.
2. **A launch time is wrong:** the data is Launch Library 2's. Radar shows it as given; a provider that moves a launch shows up within a few minutes. Corrections: the /corrections/ page opens a GitHub issue.
3. **Alerts misbehave:** turn them off first (RUNBOOK, Launch alerts: delete the push key secret, or set `alerts.on` false). Then read the Worker logs.
4. **A merged change broke something:** revert the merge on a branch and open a pull request (RUNBOOK, Undo a bad merge). Never push straight to `main`.
5. **CI is red or cancelled:** a cancel in the smoke step is the 30 minute limit; re-run the failed job. `docs/ci-speedup.diff` fixes the cause and needs your say so because it edits a workflow.
6. **A GitHub issue titled health or speed appears:** the scheduled checks found a problem; the issue says what.

## Things only you can do

- Apply `docs/ci-speedup.diff` (it edits `.github/workflows/checks.yml`).
- Redeploy the Worker after changes in `worker/src/`.
- Turn on any switch above, and decide email alerts, a support link and the Astro sign in.
- Native speaker review of the Spanish (`docs/ESPANOL.md`).
- The ten minute iPhone check once a month (`docs/IPHONE-CHECK.md`).
