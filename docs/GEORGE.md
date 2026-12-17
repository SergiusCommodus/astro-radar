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

## Your launch steps (Phase 19, each under 10 minutes on a phone)

Do them in this order. Each link is one page; nothing needs a computer except the Worker redeploy.

1. **Review what was built** (10 min): open https://astroradar.io/review/ (private, not linked or indexed) and write keep, change or redo
   beside each item in `docs/REVIEW.md` on GitHub, or tell the planner.
2. **Friend test** (10 min a friend): `docs/FRIEND_TEST.md`: five tasks, what to watch, a table.
3. **Search Console** (10 min once, 5 a week): `docs/SEARCH-CONSOLE.md`, six steps.
4. **Page counts** (10 min, when you want them): `docs/ANALYTICS-GO-LIVE.md`, six steps; one line in `data/config.json`.
5. **Alert count** (5 min, at the computer): redeploy the Worker and set its `STATS_KEY` secret (`docs/WEEKLY.md`).
6. **Pick the day** (2 min): `docs/LAUNCH-CANDIDATES.md` lists Florida launches you could see from Miami; ask for it to be made again
   the week before.
7. **Launch day** (an hour that morning): `docs/LAUNCH-DAY.md`, then each Monday `docs/WEEKLY.md`.

Something broken on the site: the footer of every page has **Tell us what broke** (/broke/), which opens a GitHub issue ready to fill in.

## New in Phase 19 (December 2026)

- No new features: launch readiness. The review list and page, the first visit test with two small removals (`docs/FIRST_VISIT.md`),
  the go live lists above, the launch day candidates script, the Tell us what broke link and page.
- CLAUDE.md is now a short map; the rules are word for word in `docs/rules/`. The builder's rules are rewritten in `ops/README.md` with
  their reasons, decisions are logged in `ops/DECISIONS.md`, and `docs/hooks-proposal.md` is a settings change only you can apply.
- A launch page may now be 23 KB (the footer link).

## New in Phase 18 (December 2026)

- **Academy**: eight more topics, a five question final check per course before a certificate says "passed", and three learning paths at /academy/paths/.
- **Sky**: /sky-events/ for a year, a page per eclipse and meteor shower (with NASA's eye safety rules), and a Moon now card on Live.
- **Launches**: /year/2026/, /replays/ with a provider filter, a short official brief on the big missions' launch pages, richer provider pages.
- **Alerts**: plainer sheet, messages in the visitor's language, a load test of 10,000 subscriptions (limits in the RUNBOOK).
- **Sharing**: embeds for a provider or a pad, a one line ticker, light and dark, three sizes (/embed/help/); Atom and JSON feeds per provider and region.
- **Quality**: a skip link and Escape everywhere, quieter screen reader updates, a bug hunt with odd feeds, 48 simulated hours and every storage state.

## Off on purpose

Email alerts (needs a sending domain and a postal address), sign in, analytics, the error log, support and sightings. Each is built and tested and does nothing until you turn it on. Radar keeps no accounts or posts of its own and shows nothing that looks like Astro activity.

## When something breaks

1. **The site looks old or empty:** open https://astroradar.io/ and check the "Updated N ago" tag. Run `python3 scripts/health_check.py` (it names each problem). Then Actions, Build and deploy site, Run workflow.
2. **A launch time is wrong:** the data is Launch Library 2's. Radar shows it as given; a provider that moves a launch shows up within a few minutes. Corrections: the /corrections/ page opens a GitHub issue.
3. **Alerts misbehave:** turn them off first (RUNBOOK, Launch alerts: delete the push key secret, or set `alerts.on` false). Then read the Worker logs.
4. **A merged change broke something:** revert the merge on a branch and open a pull request (RUNBOOK, Undo a bad merge). Never push straight to `main`.
5. **CI is red or cancelled:** re-run the failed job once; the browser suites run in three parallel jobs (ui-a, ui-b, ui-c), the longest about 10 minutes. A contrast or timing check can fail once on a busy runner and pass on the re-run; a second failure is real.
6. **A GitHub issue titled health or speed appears:** the scheduled checks found a problem; the issue says what.

## Things only you can do

- Redeploy the Worker after changes in `worker/src/` (Phase 18 changed it: alert messages in Spanish and the load limits; Phase 19 added the weekly alert count, which also needs `npx wrangler secret put STATS_KEY`): `cd D:\Astro-Radar`, `git pull`, `cd worker`, `npx wrangler deploy`.
- Turn on any switch above, and decide email alerts, a support link and the Astro sign in.
- Apply `docs/hooks-proposal.md` if you want the builder's hard rules enforced by the machine (copy two blocks; delete them to undo).
- Native speaker review of the Spanish (`docs/ESPANOL.md`).
- The ten minute iPhone check once a month (`docs/IPHONE-CHECK.md`).
