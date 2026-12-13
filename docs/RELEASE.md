# Release checklist

One page: what is live on astroradar.io, what is off and why, the known flakes, and the decisions only George can make. Checked on
December 11, 2026 (the release check PR); `docs/RUNBOOK.md` has the how to for each part.

## Live

- **The radar** (`/`): Next (the next launch, Can you see it? from a saved ZIP, the countdown, Watch or Set reminder, What's launching)
  and Launches (the list, filter, Nerd mode, Recent, About this data, Space today).
- **Look Up**: the visibility model's verdict (Yes, Likely, Maybe, Unlikely, Below horizon) on the home page, every row and every
  upcoming launch page, with NWS clouds in the browser. A modeled estimate, never a promise (`docs/VISIBILITY.md`).
- **Launch pages** (`/launch/<id>/`), provider pages, pad pages, Go watch (`/guide/`, Space Coast, Vandenberg, Starbase, Plan your
  trip), What was that in the sky?, city pages (`/see/`), Live from space and News, Stats, Your launches (the logbook, only in this
  browser), Launch night mode, the Astro page and Share to Astro, About, Privacy, Data sources.
- **Spanish**: every page has a twin under `/es/`. A native speaker's review is open (`docs/ES-REVIEW.md`).
- **Calendars**: `launches.ics`, one per launch, pad and provider.
- **Installable and offline**: the manifest and service worker; saved data is never shown as live.

## Data, and how fresh it is

- The feed is `launches.json`, fetched from Launch Library 2 by the scheduled Pages deploy (`.github/workflows/pages.yml`, every 30
  minutes on paper; GitHub often runs it only a few times a day). When the copy is over 40 minutes old the page asks Launch Library itself
  (`ll2.js`, built from `worker/src/feed.js` at every build), at most every 10 minutes.
- `feedUrl` in `data/config.json` is empty: the page does not use the Cloudflare Worker. A change to `worker/src/feed.js` reaches the page
  through `ll2.js` on the next Pages deploy; the Worker itself needs a redeploy only if it is deployed and used elsewhere.
- Health: `python scripts/health_check.py` (the page, its script, the feed's age, a launch page, the sitemap, the key files).

## Off, and why

| Part | Switch | Why it is off | To turn it on |
|---|---|---|---|
| Launch alerts (web push, email) | `data/config.json` `alerts` (PR #76) | needs push keys, an email service, a verified sending domain and Worker secrets | `docs/ALERTS-SETUP.md`, then George |
| Sign in with an Astro account | `data/config.json` `auth.on` false | step 4 of `docs/SIGNIN-SETUP.md` (a Supabase session time limit) must be done first | `docs/SIGNIN-SETUP.md`, then George |
| The feed Worker | `feedUrl` empty | the page works without it (launches.json plus `ll2.js`) | `worker/README.md` |
| Scheduled health check | `.github/workflows/health.yml` | on (every 3 hours) | `docs/RUNBOOK.md` |
| Pages deploy retry | `docs/pages-retry.diff` | proposed, not applied | George |

## Known flakes

- **cnsa.gov.cn gives GitHub's machines no answer (000).** The PR check (#75) and the weekly `links.yml` (this PR) list it as a warning,
  not a broken link.
- **The Pages deploy loses its artifact** ("No artifacts named github-pages were found", Dec 6 and Dec 11). The site keeps the last good
  copy until the next run; a rerun fixes it. `docs/pages-retry.diff` would retry it by itself.
- **Contrast on the phone hero** (`tests/contrast.cjs`): once failed on PR #76 (3.5 behind the ZIP box) and passed on the rerun; not
  reproduced locally across six launches.
- **Local Windows runs**: browser suites run at the same time interfere (run one at a time); Node cannot start the `python3` shim, so a
  `python3.exe` must be on PATH; Playwright's headless shell reports notifications as denied, so `tests/alerts.cjs` uses full Chromium.

## George's open decisions

1. Merge PR #76 (alerts, off until set up), then the alerts setup with the planner.
2. Merge PR #77 (SLS daylight reach, its own profile).
3. Merge this PR (release check fixes, the weekly link rule, this checklist and the Spanish review sheet).
4. Who reads `docs/ES-REVIEW.md`: someone you know (recommended), skip for now, or a paid reviewer.
5. Apply `docs/pages-retry.diff` to `pages.yml`: yes (recommended) or no.
6. Test Launch night mode outdoors on an iPhone at the next night or twilight launch visible from 33196, and report what the compass did.

## Release check results

Run on December 11, 2026 on a fresh build of main (6044bdf) with a mock feed, one suite at a time: 23 of 23 steps passed, so this PR fixes
no failure. The steps: the real feed sample, the Node tests (visibility, lookup, field cases), the Python tests (which include the links
crawl, the sitemap and titles, SEO, the logos and the budget), the Worker tests, smoke, hero, wide, live, logbook, night, espanol, flow,
issues, audit, contrast, palette, states, sign in (built on with its mock), and the build with no feed.

The live site (`python scripts/health_check.py`): the main page, sitemap (236 addresses), a launch page and 7 key files load. At the
start of the check the feed was 1063 minutes old, because the 04:40 UTC scheduled deploy lost its artifact (the flake above); a rerun
fixed it and the feed was 1 minute old. The weekly `links.yml` counted a 000 as broken, which would have opened issue #69 again; this PR
fixes it.

Not run here: Firefox and WebKit (the CI browsers job runs them), and everything that needs a real iPhone (Launch night mode's compass,
push on the Home Screen).
