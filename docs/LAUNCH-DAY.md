# Public launch day: the checklist (George)

One page for the day Astro Radar is told to the public. About an hour in the morning, then a few minutes at a time for two days.
Pick the day from `docs/LAUNCH-CANDIDATES.md` (a Florida launch the model rates Yes or Likely from Miami at night or in twilight, so the
first visitors can see one); run `python scripts/launch_candidates.py` again the week before, since launches move. Written 17 December 2026 (Phase 19 C1).

## The morning, before telling anyone

- [ ] **Health:** `python scripts/health_check.py` says healthy (the page, the feed's age, a launch page, the sitemap, the key files).
- [ ] **Speed:** `python scripts/speed_check.py --no-log` (or the last row in `docs/SPEED-LOG.md` from the runner): the main page and a launch
      page as a phone. A drop of 15 points or more is a reason to wait a day and ask the builder.
- [ ] **The feed is fresh:** the home page shows "Live data" or "Updated N ago" under an hour; https://astroradar.io/launches.json has a
      `generated` time within the last hour. If not: GitHub, Actions, Build and deploy site, Run workflow.
- [ ] **The chosen launch:** its page opens, the countdown runs, Look Up answers for 33196, Watch or Set reminder is there.
- [ ] **Alerts:** on your own phone (the Home Screen app on an iPhone) tap Get alerts on the chosen launch, then **Send a test** in the
      sheet; it arrives within a minute. If not, do not mention alerts today (`docs/ALERTS-GO-LIVE.md`).
- [ ] **Page counts and search**, if you set them up (`docs/ANALYTICS-GO-LIVE.md`, `docs/SEARCH-CONSOLE.md`): Cloudflare shows your own
      visit; Search Console has the sitemap.
- [ ] **Your own walk** of the five friend test tasks (`docs/FRIEND_TEST.md`) on your phone, two minutes.

## Telling people, in this order (`docs/OUTREACH.md`)

Open the page each draft points at first and check it still says the same. Never ask for votes or shares.

1. **Teachers and astronomy clubs** (drafts 6 and 7): one email each, the morning of the day. They plan ahead and forward.
2. **Space Coast tourism** (drafts 1 and 2): the business listing, and the event form for the chosen launch.
3. **Space Coast hotels** (draft 8): one email to each front desk you know.
4. **Local launch guides and bloggers** (draft 3).
5. **The disclosed community post** (drafts 4 and 9), last, a few hours before the launch, when there is something to look at that night.
   Say plainly that you made it. Answer comments the same day.

## The first 48 hours: what to watch

- **Every 3 hours:** the health check workflow (`.github/workflows/health.yml`) opens an issue labelled `health` if the site is down or the
  feed is old; GitHub emails you. Nothing to do if no issue appears.
- **New issues** on GitHub (the footer's "Tell us what broke" and the Corrections page lead there): answer each within a day; a broken page
  first, wording last.
- **The launch itself:** if it scrubs, the site moves the time on its own within minutes; say so in the community post's comments.
- **Page counts** (if on): visitors and top pages, morning and evening (`docs/WEEKLY.md`). A spike with no errors is good news; nothing to do.
- **The Worker:** if alerts are on, Cloudflare, Workers, astro-radar-feed, Logs: one cron run per minute, no errors.

## If something goes wrong

- **A page is broken after a merge:** revert that merge on a branch and open a pull request (`docs/RUNBOOK.md`, Undo a bad merge). Never push
  straight to main. The site redeploys within 30 minutes of the merge.
- **The feed is stale or empty:** the site shows its last good copy and says how old it is; it never shows old data as live. Run the deploy
  workflow by hand; if Launch Library is down, wait (`docs/RUNBOOK.md`, When a source goes down).
- **Alerts misbehave:** turn them off first (`docs/RUNBOOK.md`, Launch alerts), then read the Worker logs.
- **A wrong visibility verdict** someone reports: thank them, add it to `docs/CORRECTIONS.md` through the builder; the verdict is a modeled
  estimate and the site says so.
