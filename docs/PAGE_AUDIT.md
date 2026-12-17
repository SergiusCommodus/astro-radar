# Page audit (Phase 16 A1, 15 December 2026)

Why: Google's guidance says pages made mainly to rank break its scaled content policy, and its own staff warn that programmatic sites often read as
low quality (docs/GROWTH-RESEARCH-DEC2026.md, an inference from policy text, not evidence of a penalty). Astro Radar writes pages from data, so each kind
was checked for text or numbers that no other page holds. Nothing is deleted: a page someone shared keeps working, a thin one is only asked not to be
indexed and leaves the sitemap and the hreflang pairs. `prune_pages.py` does it at the end of every build; `scripts/page_audit.py` prints this table
from a build; `tests/test_prune.py` checks it.

Counts below are from a build on the live feed of 15 December (English pages; every one has a Spanish twin on top of these numbers).
Before: the sitemap listed **1,541** addresses (English and Spanish, with 35 calendar files). After: **777**.

| Page kind | Pages | Its own content | Decision |
| --- | --- | --- | --- |
| Launch `/launch/<id>/` | 38 | verdict, local time, change log, trip plan | keep |
| What was that in the sky `/sky/<id>/` | 2 | per city verdicts for a flown launch | keep |
| City `/see/<city>/` | 26 | the next 30 days with that city's own verdict, direction and window from the site's model | keep (see below) |
| Pad `/pad/<slug>/` | 20 | launches, places to watch, scrub odds | keep 7 (two launches or more, or places to watch); noindex 13 |
| Provider `/provider/<key>/` | 15 | the provider's official links and launches | keep |
| Rocket `/rocket/<slug>/` | 153 | specs and record from Launch Library, plus flights in the feed, a description, lessons | keep 118; noindex 35 with no flight in the feed and no description (a spec table alone) |
| Archive month `/archive/<month>/` | 12 | every flown launch of the month with its result | keep |
| Archive launch `/archive/<date>-<name>/` | 293 | six facts, all listed on the month page | noindex all 293 (still linked) |
| Course and lesson `/academy/...` | 27 and 119 | steps, quiz, sources, each lesson its own | keep |
| Glossary | 1 | 100 plus words, each linked to its lesson | keep |
| Flashcards | 1 | a script; its words are hidden | noindex |
| Calendar files (`calendar/*.ics`) | 35 | not pages | out of the sitemap, still served |
| Spanish twins | one per page | the page's own text translated whole | indexable when their English page is and no more than 40 percent of their text is English a source wrote (`lang="en"`); 3 more twins noindex |
| Hubs, guides, Stats, Week, Map, Compare, Satellites, Live, News and the rest | 1 each | data no other page holds | keep |

Rules (in `prune_pages.py`, so the same on every build):

1. A page is thin when everything it says is on another page. An archive launch says its result, rocket, provider, pad and place, and the month page lists all
   of them. A rocket with no flight in the feed and no description is a table of specs that Launch Library holds. A pad with one launch and no places to
   watch is the launch page again.
2. A thin page gets `<meta name="robots" content="noindex,follow">`, is dropped from `sitemap.xml`, and is in no hreflang pair: its own `link rel=alternate`
   lines go, its twin's go, and its English page's go when only the Spanish twin is thin (a noindex page must not be named by a pair). It keeps its canonical,
   its links and its place in the site's own search (`data-thin`), so nothing breaks and nothing shared dies.
3. A Spanish twin is kept for indexing only when it is a translation: more than 40 percent of its text sitting in English a source wrote (Launch Library
   descriptions, news lines) means it is mostly English, so it is not indexed. Names that stay as they are do not count.
4. Calendar files are subscriptions, not pages; they leave the sitemap.
5. No page is merged into another with a redirect: a redirect page would add a page, and every old link already works.

Kept on purpose: the 26 city pages. Each shows its own verdicts, directions and windows, so none is a copy; their text changes with the feed, so a
rule that flips them in and out of the index each day would do more harm than leaving them. Watch them in Search Console (docs/SEARCH-CONSOLE.md): if
the cities that cannot see any launch are reported as "crawled, not indexed", noindex those.

Gaps: no keyword volumes for "can I see it from [city]" exist in the research, and no Search Console data has been read. The decisions above are from
page content and Google's written policy, not from measured traffic. `scripts/page_audit.py` should be run again after each phase that adds a page kind.

## Phase 18 rerun (17 December 2026)

`python scripts/page_audit.py dist` on a build with the mock feed, after Parts C, D and E added their pages. English pages **897** (390 noindex, 507 in the sitemap); with the Spanish twins **1,793** (785 noindex, **1,008** sitemap addresses). Mock feed numbers differ from the live feed's in the launch, pad and rocket rows only.

| New page kind (Phase 18) | Pages | Its own content | Decision |
| --- | --- | --- | --- |
| Sky events `/sky-events/` and one per eclipse and major shower | 17 | dates, rates and where it is seen from the IMO, NASA and the Naval Observatory, the Moon from the visitor's ZIP, NASA's eye safety rules | keep all |
| Year in launches `/year/2026/` | 1 | every flight of the year by month from Launch Library's record | keep |
| Replays `/replays/` | 1 | the official webcasts of the last 7 days | keep |
| Learning paths `/academy/paths/` | 1 | three guided orders through the courses | keep |
| Course pages and lessons (eight new topics) | 41 and 200 in all | each lesson its own steps, quiz and sources; each course its final check | keep |
| Teacher sheets `/teachers/<course>/` | 41 | printable copies of lessons | noindex (as Phase 16) |

Titles and descriptions: `tests/test_links.py` passes on this build (no two indexable pages share a title or a description). Two duplicates were found and fixed on the way: the 2026 and 2027 pages of the same shower had one description (it now names the year), and none other. Nothing new was made noindex.
