# The weekly numbers (George, Monday, about 10 minutes)

Five numbers, once measurement is on (`docs/ANALYTICS-GO-LIVE.md` for page counts, `docs/SEARCH-CONSOLE.md` for search). Write them in the
table at the bottom (or send them to the planner) every Monday, for the 7 days before. A number that does not exist yet is left blank,
never guessed. Written 17 December 2026 (Phase 19 B3).

| # | Number | Where to read it | Needs |
|---|---|---|---|
| 1 | **Visitors** (visits, 7 days) | Cloudflare dashboard, Web Analytics, astroradar.io: **Visits** for the last 7 days | page counts on |
| 2 | **Top 5 pages** | the same screen, **Top paths** (an embed shows as `/embed/`, so this also says whether other sites show the countdown) | page counts on |
| 3 | **Top 5 search queries**, with clicks and impressions | Search Console, **Performance**, last 7 days, **Queries** | Search Console set up |
| 4 | **Alert sign ups**: push and email subscriptions, two totals | the Worker's count (below); this week's sign ups are this total minus last week's | the Worker redeployed, `STATS_KEY` set |
| 5 | **Where visits came from** (top 3 referrers) | Cloudflare Web Analytics, **Referers** | page counts on |

## Number 4: the Worker's count

The alert Worker keeps the subscriptions; `GET /alerts/count` answers two numbers and nothing about anyone (no follows, ZIP codes or
addresses), and only with a key you choose. Added in Phase 19 B3: **redeploy the Worker once** (`cd D:\Astro-Radar`, `git pull`,
`cd worker`, `npx wrangler deploy`), then:

1. Choose a long random key (32 characters or more: the address does not limit guesses, so a short key could be found) and keep it in your password manager. Set it on the Worker: `npx wrangler secret put STATS_KEY` (paste it when asked;
   never in a chat, commit or issue).
2. Each Monday: `curl -s -H "Authorization: Bearer <the key>" https://<the worker>/alerts/count`
   answers `{"push":12,"email":0,"at":"..."}`. Without the key, or with a wrong one, the address answers 404 as if it did not exist. A 503 means the count could not be read this time (never a zero); try again later.

## What cannot be counted (and why)

- **Calendar subscriptions and feed readers** (`launches.ics`, `/feed/*.xml`, `*.json`): GitHub Pages serves them and gives no request logs,
  and Cloudflare's counter only runs inside web pages. Not counted until the site moves behind a host that logs requests; do not estimate it.
- **People who saw a launch**: sightings stay off by order; the logbook lives in each visitor's own browser.

## The log

| Week ending | Visitors | Top pages | Top queries | Alert subs (push / email) | Top referrers |
|---|---|---|---|---|---|
| | | | | | |
