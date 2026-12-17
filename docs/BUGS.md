# Bugs found and left (Phase 17)

A list of what was tried, what broke, what was fixed with a test that fails without the fix, and what was left and why.

## Phase 17 A, the bug hunt (16 December 2026)

Tried: `tests/crawl.cjs` over the live site and a local build (every page at 390 and 1440, then 256 to 2560 on a sample: console and page errors, failed requests, broken images, sideways scroll, empty headings, link status and anchors, English left on Spanish pages); `tests/zones.cjs` (8 zones, the days clocks change, launches 0.5 to 168 hours ahead, 28,818 checks); `tests/zipcases.cjs` (how people type a ZIP, 10 far or odd places over every launch page); a slow 3G load and offline visits; `tests/test_share_previews.py` over every indexable page.

Fixed, each with a test that fails without it:
- Spanish launch pages linked their calendar and share card files under /es/, which do not exist (about 23 pages, and the press page files): `tests/espanol.cjs` "file links sent to /es/".
- "Tomorrow" in the Launches list was now plus 24 hours, wrong on the 4 days a year clocks change in London, Los Angeles, New York and Adelaide: `tests/zones.cjs`.
- /compare/ had an inline onsubmit that the page's policy blocks (a console error on every load): `tests/test_visitor_bugs.py`.
- Rocket pages linked pad pages that were never written (404): `tests/test_visitor_bugs.py`.
- A ZIP+4 (33196-1234) or a ZIP with a space was refused by the main box: `tests/zipcases.cjs`.
- Link previews: most pages had a picture with no alt text: `tests/test_share_previews.py`.
- Narrow screens (256 px, a 400 percent zoom): the sky page's card, the launch page's main button and two grids stuck out; headings ended on one word.

Left, and why:
- `/#sky` on the Live page looks like a broken anchor to the crawler. It is a tab address the main page's script opens (CLAUDE.md), not a bug.
- English names (manufacturers, vehicle names) on /es/rocket/ pages are the record's own words and are left as written.
- Hero layout test (`tests/hero.cjs`) failed once on a loaded machine (layout shift 0.0227 and the What's launching heading at 929 against 779) and passed on the next two runs on the same build; treated as the known flake from font timing, not changed.

## Phase 17 E2 and E3 (Academy and Spanish checks, 16 December 2026)
Fixed (each with a test that fails without it):
- **A quiz could be passed by always taking the first option.** The lesson data lists the right answer first in 282 of 357 questions (79 percent) and the page showed the options as written. Options are now shown in a mixed order that is the same on every build (`academy_lessons.shown_order`, seeded by lesson and question; each option keeps its own value, so scoring and the Spanish twin are unchanged). `tests/test_academy_quality.py` (the right answer is first in under half the questions), `tests/lessons.cjs` picks by value.
- **Dated lines with no Spanish.** The Next tab's sky events line (a shower or eclipse within a week) had Spanish for one shower only (Ursids); the others would have shown in English on their day. Two patterns now cover every shower and eclipse line, and `tests/test_dated_lines.py` writes the line for every event in `data/skyevents.json` and fails when one has no Spanish (it failed with 17 before).
- Flashcards across a day change: `tests/flashcards.cjs` now checks a word due tomorrow is not due at 23:59 and is due at 00:00:30, and one due yesterday still counts (it passed, so nothing to fix; it keeps the rule).
Checked and fine: every lesson has three questions, distinct options and a valid right answer; 3 to 6 steps, no step over 90 words, no lesson over 300; reading level averages grade 7.6 (Flesch Kincaid), highest `watch-bring` at 13.1 (it names equipment; left); every glossary link a step uses exists; the year card with none, some; the offline lessons cache cap.
Left:
- FIXED (Phase 17, last pass): the right answer was the strict longest in 62 percent of the questions whose options differ in length (281 of 450). Wrong answers were lengthened (or the right one shortened) in 180 questions so it is now 26 percent, near chance; `tests/test_academy_quality.py` keeps it between 15 and 40 percent. The Spanish for each changed option is in the lesson's module (inline pairs) or `data/es/98-quizfix.json`.
- FIXED (Phase 17, last pass): `watch-bring` (13.1 to 6.9) and `astronaut-train` (12.2 to 7.3) were rewritten in shorter sentences with every fact kept (Spanish in `data/es/98-readfix.json`). The highest now is `eye-weather` at 12.2; the test ceiling is 13.

## Phase 18 A, bug hunt round 2 (16 and 17 December 2026)

Tried: `tests/crawl.cjs` on the live site, every sitemap page and its Spanish twin, at 360, 390, 768, 1440 and 2560 (in two runs, logs kept locally); `tests/interact.cjs`, `tests/storage.cjs`, `tests/longrun.cjs` (48 simulated hours) and `tests/odd_feeds.py` on local builds.

Fixed, each with a test that fails without it:
- A feed entry with no rocket, no time or an unsafe id broke the build; duplicate ids made two pages: `tests/test_odd_feeds.py`.
- The hero jumped to a sooner launch the feed added while it showed the next one, and the nav said a time for a launch whose time is to be confirmed: `tests/longrun.cjs`.
- /es/ showed the main page's data credit in English (a sentence built from pieces, which es.js could not carry): `tests/test_es_runtime.py`.
- /es/rocket/<slug>/ read a manufacturer's English name as Spanish when the name links its provider page: `tests/test_rocket_pages.ManufacturerLang`.

Left, and why:
- The crawl's occasional "answers 0", 503 or goto timeout (for example /rocket/soyuz-2-1b/ once): the page answered 200 when opened again; the host, not the site.
- `ERR_ABORTED` on embed.js and embed.css: the crawler leaving the page while the frame loads, not a failed file.
- Local only: on a busy Windows laptop `tests/serve.py` sometimes refuses a connection partway through a suite, so smoke, flow and search fail at a different check each run; the same suites pass in CI. Steps: run `sh tests/run_all.sh smoke flow search` while a build runs beside it, then look for "ERR_CONNECTION_REFUSED" in `tests/.run/*.log`.
