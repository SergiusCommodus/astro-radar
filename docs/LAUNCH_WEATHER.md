# Launch weather from the 45th Weather Squadron (Phase 3 M2 research)

Checked 11 December 2026. Result: **no source we are allowed to read by machine was confirmed, so nothing is built.**

## What is known

- The 45th Weather Squadron (45 WS) publishes one PDF per launch per lead time (L-1, L-2 and so on) at `45thweathersquadron.nebula.spaceforce.mil/assets/LaunchForecasts/<name>.pdf`. The file names are free text ("Falcon 9 Starlink 6-78 L-1 Forecast - 20 Nov Launch.pdf") and follow no fixed id, so a launch cannot be matched to its PDF by name without scraping an index page. This comes from search results only.
- Search summaries say a PDF holds the probability of violating weather constraints (POV) for launch day and for 24 and 48 hour delays, and the primary concerns (cumulus cloud, lightning). They also say the POV leaves out some constraints (upper level wind shear, solar activity, recovery conditions), so it must be called "45th Weather Squadron forecast", never launch odds.
- NASA's own blogs (for NASA missions only) quote the squadron's percent in prose, for example the 30 September 2026 Crew-13 post ("55% favorable"). They are prose, not a feed, and credit "U.S. Space Force".
- Spaceflight Now's launch schedule showed no percentages. Launch Library 2 has a `weather_concerns` text field; nothing found says it holds a 45 WS percent (its API answered 429, so no live record was read).

## What could not be checked

Every 45 WS and patrick.spaceforce.mil page answered HTTP 403 to our fetch (the Weather page, the squadron site, its robots.txt, a forecast PDF, the Launch FAQ). We did not work around that. So we have not read the squadron's robots.txt, any terms of use or distribution statement, any update schedule, or any feed. There is no official machine readable feed we know of.

## Why nothing is built

Reading those PDFs on a schedule from our build or the Worker means automated requests to a site that refused our first request, matched to launches by hand typed file names, with no terms read. The plan says never to scrape a page against its terms and never to invent a number. A wrong match would put a false "go" next to a launch.

## Options (see the GEORGE item in ops/QUEUE.md)

1. Do not build it; link to the squadron's forecast page from Florida launch pages ("45th Weather Squadron forecast") with no number. Safe, small.
2. George opens the 45 WS site in a normal browser, reads its terms and robots.txt, and tells us what they say; if automated reading is allowed, build a fetch that matches by launch name and date and shows the number only when the match is certain.
3. Show a percent only when a NASA blog quotes it for a NASA launch (a few launches a year, hand fed, dated). Not worth the upkeep.
