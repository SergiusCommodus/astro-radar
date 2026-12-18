# Astro Radar

Rocket launch tracker under the Astro brand. Live at https://astroradar.io (GitHub Pages, deployed from `main`).

This file is the map. Every rule lives, word for word, in one of the files under `docs/rules/` below (moved there on 17 December 2026,
Phase 19 E1; `python scripts/check_claude_map.py --ref <commit>` shows no sentence was lost, its output in `docs/rules/CHECK.md`).
**Before you change an area, read its file.** A rule there wins over a memory of it. Add a new rule to the area's file, not here; add a
line here only for a new area.

## Where the rules are

| Area | File | Read it before you touch |
|---|---|---|
| Build, deploy, offline, Spanish | [docs/rules/build.md](docs/rules/build.md) | `build.py`, `src/template.html`, the service worker, fonts, the policy, `es_site.py`, `data/es/`; also `event_status` and `pad_when` (the Overnight 18 November rules) |
| Look, motion and speed | [docs/rules/design.md](docs/rules/design.md) | any CSS, the hero's look, the palette, stars, motion, layout shift, performance; the preview effects behind `?fx=1` (`src/fx.js`, `docs/FX.md`) |
| The main page | [docs/rules/home.md](docs/rules/home.md) | `src/app.js`: Next, What's launching, the Launches list, Watch buttons, Share to Astro, Recent |
| Data and sources | [docs/rules/data.md](docs/rules/data.md) | `scripts/fetch_launches.py`, `worker/` (the feed), `data/providers.json`, logos, Space today |
| Where to look | [docs/rules/visibility.md](docs/rules/visibility.md) | `src/model.js`, Look Up, the rating, the flight path map, any distance shown; its Look Up list also holds the `ds` design system, the trust strip and change log, the sonic boom note, the feed fields `np`, `ws`, `we`, `land`, `tl` and the per pad and provider calendars |
| Launch pages | [docs/rules/launch-pages.md](docs/rules/launch-pages.md) | `launch_pages.py`, share cards, calendars, the government and undisclosed payload rules |
| Other pages and navigation | [docs/rules/pages.md](docs/rules/pages.md) | providers, rockets, archive, stats, week, year, About, Privacy, Astro, search, map, the nav and footer |
| Space now | [docs/rules/space.md](docs/rules/space.md) | `/live/`, `/news/`, sky events, missions, people, satellites, This day in space |
| Astro Academy | [docs/rules/academy.md](docs/rules/academy.md) | any `academy_*.py`, lessons, the glossary, flashcards, a new topic |
| Go watch and launch night | [docs/rules/gowatch.md](docs/rules/gowatch.md) | `gowatch.py`, places, odds, the logbook, night mode, the city pages, Plan your trip |
| Off switches | [docs/rules/switches.md](docs/rules/switches.md) | alerts, sign in, sightings, page counts, the error log, support (all **off** until George turns them on) |
| Testing | [docs/rules/testing.md](docs/rules/testing.md) | any test, a local run, CI; also the accessibility rules (no live region on a countdown, the Skip link, Escape closes every sheet) |

## The ten things to remember

1. `python3 build.py` builds `dist/`; never commit `dist/`. Build with a fresh mock feed before the browser tests (`docs/rules/testing.md`).
2. Unit tests: `python3 -m unittest discover -s tests -p "test_*.py"` after a build; the browser suites one at a time with `sh tests/run_all.sh`.
3. Pairs marked **change the two together** (Python and JavaScript ports, the feed and the Worker): change both in the same pull request; the area files say which.
4. Every visible English string needs its Spanish in `data/es/` (`python es_site.py dist --check`).
5. Colors only from the palette tokens (`tests/palette.cjs`); motion only with transform and opacity; every control at least 44 px.
6. Facts only from a source the code or a doc names, with the day it was read; a gap is said, never filled.
7. Nothing is turned on that is off (alerts, sign in, analytics, the error log, support, sightings) without George.
8. The visibility model's numbers change only with their evidence (`docs/VISIBILITY.md`) and its test.
9. A launch page stays under its budget (`tests/test_budget.py`); raise a limit only with the reason.
10. The builder's own working rules are in `ops/README.md` (`ops/` is kept out of git, so it exists only in George's checkout).

## Rules of thumb

- Brand: Astro Brand Kit colors (page #04050C, accent #B9A8FF, violet #7C5CFF, cyan #3FD0F0); the page itself now runs on the space look's navy, cool blue and warm tokens, with violet kept to the mark. The mark in `assets/astro-mark.svg` is the official file from astro-app. `build.py` generates both the nav icon (`i-astro` symbol, at the `__MARK__` marker in `src/template.html`) and the favicon from it (the favicon sits on a dark tile, so the white A shows on a light browser tab), so replace only that file. It is the mark in the nav, the footer, the favicon, the apple touch icon and the share image.
- Text stays readable: WCAG AA (4.5 to 1, 3 to 1 for large text) on a dark surface, never on a picture; body text at least 16 px on phones and 15 px on desktops.
- Visibility results are a modeled estimate, never a promise. Keep that wording honest in the UI: say what is assumed (the flight heading is guessed from the orbit), say when clouds are not counted, and lean cautious.
- Radar has no accounts of its own and no posts. Launch alerts (off until set up) keep, on the alert Worker, only what sending needs: a push subscription or a confirmed email address, what it follows and, for Go outside only, the saved ZIP. The only account is the visitor's real Astro account, through the optional sign in (off until `data/config.json` turns it on, docs/SIGNIN-SETUP.md), and it must never be required for anything that works today. The only things it keeps are in this browser's storage: the home ZIP (`radar.zip`, `radar.zipinfo`), set reminders (`radar.rem`), Nerd mode (`radar.nerd`), when the log was last exported (`radar.logexp`) and, in IndexedDB, Your launches; and, when signed in, the session (`radar.auth`, plus `radar.next` during sign in). Do not add a demo login or invented users, posts or counts; anything that looks live must be live.
- No hyphens in copy shown to the user.
