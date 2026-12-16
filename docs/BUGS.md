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
