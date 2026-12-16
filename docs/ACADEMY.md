
## Topic 2: Apollo and the Moon (Phase 4 M1)

Five lessons (`academy_apollo.py`; Spanish made by `python3 academy_apollo.py --es` into `data/es/72-apollo.json`, whose `static` part is translated by the build but kept out of es.js). Every fact was read on the NASA page listed under each lesson's Sources, 11 December 2026 (Mercury, Gemini, Gemini VIII, Apollo 8, Apollo 11 and its overview, Apollo 13, Apollo 17 and its details, Artemis I, II and III). Left out because no NASA page read said it: Apollo 13's cause, who stayed in orbit on Apollo 11, and a date for Artemis III (NASA was revising it). Diagrams are plain SVG (`academy_apollo_diagrams.py`); the pixel art (Apollo lander, Saturn V) is a GEORGE item, so none is used yet.


## Phase 9 topic 3: How rockets work and are built (Phase 9 M1)

Six lessons (`academy_howrockets.py`; Spanish made by `python3 academy_howrockets.py --es` into `data/es/64-howrockets.json`): thrust, engines (chamber, nozzle, gas generator, staged combustion, expander), fuels (kerosene, hydrogen, methane, solids), stages, steering (thrust vector control) and building and testing (SLS core stage, Green Run, rollout, wet dress rehearsal). Facts checked 12 December 2026 on NASA, ESA and Northrop Grumman pages; the research notes are in `docs/research_rockets_how.json`. Gaps, said plainly: SpaceX and Blue Origin pages could not be read (script rendered or 429), so Falcon 9 figures are from NASA's 2015 CRS 6 press kit and are labelled as 2015, there is no Raptor or BE 4 fact (the methane step uses ESA's Prometheus), and solid propellant chemistry and inertial guidance are not covered because no page was read. The diagrams carry no words; no pixel art yet (a GEORGE item). Engine names are written without hyphens (RS 25, RP 1) to keep the copy rule.

## Phase 9 topic 4: History of rockets and famous rockets (Phase 9 M2)

Seven lessons (`academy_history.py`; Spanish by `python3 academy_history.py --es` into `data/es/64-history.json`): fire arrows to Goddard, the V 2, Sputnik and Gagarin and Soyuz, Saturn V, the Space Shuttle, Falcon 9 and Starship, and a lesson with five rockets drawn to the same scale (V 2, Soyuz FG, Shuttle, Falcon 9, Saturn V, at 2.7 pixels to the metre). Facts checked 12 December 2026 on NASA, ESA, Smithsonian and SpaceX pages (`docs/research_rockets_history.json`). Gaps, said plainly: no readable page gives Starship's height, so it is not drawn and the scale lesson says why; Falcon 9's first flight date (June 2010) has no readable source and is left out; the Shuttle's 184 feet is its length as NASA lists it; the Chinese origin is said to be uncertain, as the Smithsonian says. The scale line art is simple outlines, not pixel art: pixel art of each rocket needs George's approval of each sprite (a GEORGE item).

## Phase 9 topic 5: How SpaceX changed the game (Phase 9 M3)

Four lessons (`academy_spacex.py`; Spanish by `python3 academy_spacex.py --es` into `data/es/64-spacex.json`): landing and flying boosters again, what a seat and a kilogram cost, how often rockets fly and Starlink, and Starship. Facts checked 12 December 2026 (`docs/research_spacex.json`). Every number says whose it is: NASA's inspector general (seat prices, Flight 4 and 5, the lander contract), a 2018 paper hosted by NASA (cost for each kilogram, the author's figures), NASA's picture of the day and graphic (the first landing and how it works) and SpaceX's own two documents (reflight counts, 165 Falcon launches in 2025, Starlink), each marked as SpaceX's claim. Gaps, said plainly: the spacex.com launch pages render by script and could not be read, so the exact December 21, 2015 landing date and the March 30, 2017 reflight date are not stated; there is no single booster flight record, no Shuttle cost per flight, and no NASA count of Starlink launches. No pixel art or cost chart from numbers not on a page.

## Phase 9 topic 6: Mars and beyond (Phase 9 M4)

Four lessons (`academy_mars.py`; Spanish by `python3 academy_mars.py --es` into `data/es/64-mars.json`): the Mars rovers, how a landing works, getting people to Mars and the outer planets and their moons. Facts checked 12 December 2026 on NASA and JPL pages (`docs/research_mars.json`). Gaps, said plainly: no readable page gives the general Earth to Mars signal delay, so only Perseverance's 11 minutes 22 seconds on landing day is used; the list of challenges is only radiation (about 1 sievert on a full trip), since NASA's Moon to Mars PDFs would not load; the sky crane is described from the Perseverance press kit, not Curiosity's page; Cassini's arrival date and the Huygens landing are not covered; no ESA page was read; Voyager 2's interstellar entry is given only as 2018 because the page disagrees with itself. No pixel art yet.

## Phase 9 topic 7: Telescopes (Phase 9 M5)

Five lessons (`academy_scopes.py`; Spanish by `python3 academy_scopes.py --es` into `data/es/64-scopes.json`): Hubble, the James Webb Space Telescope, looking far is looking back, seeing the early universe, and different light, different telescopes (Chandra, Euclid). Facts checked 12 December 2026 on NASA and ESA pages (`docs/research_telescopes.json`). Gaps, said plainly: no NASA images are embedded (the queue asked for credited public domain images; they need to be downloaded and approved, so the lessons carry line art and link the NASA pages under Sources); Hubble's orbit is given as the Hubble overview page states it (about 300 miles, 483 km) although the Webb page says about 560 km; Chandra's reason for being in space and Euclid's mirror size had no readable page; Gaia and Rubin are not covered.

## Phase 9 topic 8: Space careers (Phase 9 M6)

Four lessons (`academy_careers.py`; Spanish by `python3 academy_careers.py --es` into `data/es/64-careers.json`): becoming an astronaut, engineers, flight controllers and Mission Control, and technicians and how a student can start. Requirements checked 12 December 2026 on NASA and ESA pages (`docs/research_careers.json`), each step says whose rule it is, and the lesson tells the reader to check NASA's page because the rules change (the experience rule moved from two years or 1,000 hours in January 2024 to three years or 750 hours now). Gaps, said plainly: the 2021 astronaut class numbers were not verified and are left out (the 2025 class, 10 of more than 8,000, is on a NASA page); nothing on Kennedy launch pad technicians or apprenticeships beyond the Pathways technician listing; FIDO is not described on any page read; no SpaceX or Rocket Lab careers pages were read; NASA's engineering page states no required degree.

## Phase 9 topic 9: Watch a launch like a pro (Phase 9 M7)

Four lessons (`academy_watch.py`; Spanish by `python3 academy_watch.py --es` into `data/es/64-watch.json`): what to bring, photographing a launch, reading the countdown and the callouts, and sound and staying safe. Each ends on the next real launch and a link to the Go watch guides (`/guide/`). Facts checked 12 December 2026 on NASA, NOAA and CDC pages and the Kennedy Space Center Visitor Complex's own page (`docs/research_watching.json`). Gaps, said plainly: no NASA page on photographing a launch with a phone was found, so the photo lesson uses NASA's night sky guide and says so (no long exposure app advice, because no source states any); SpaceX's webcast start time and its altitude and velocity telemetry were not readable, so the numbers lesson covers NASA's callouts only; the booster landing sonic boom note had no allowed source and is left out; the sound delay is NOAA's thunder rule of 5 seconds per mile.

## Phase 11 M4 topic: Orbits and gravity in depth

Four lessons (`academy_orbits.py`, registered in `NEWTOPICS` in `academy_lessons.py`; Spanish by `python3 academy_orbits.py --es` into `data/es/64-orbits.json`): what keeps a satellite up, Kepler's laws, changing orbits and transfers, Lagrange points. Every fact is from a NASA page read on 13 December 2026 (`docs/research_orbits.json`). Gaps, said plainly: no station speed or altitude beyond NASA's "five miles per second", no ESA page could be read, no delta v numbers, and burn rules are NASA's planetary ones.

## Phase 11 M4 topic: Space weather and the aurora

Four lessons (`academy_weather.py`, `data/es/64-weather.json`): the Sun and the solar wind, flares and coronal mass ejections, the aurora, what space weather does to us. Every fact is from NOAA's Space Weather Prediction Center (spaceweather.gov) read on 13 December 2026 (`docs/research_weather.json`). Gaps: no NASA or ESA page was read, no flare light travel minutes, no aurora colors or seasons, no current solar cycle dates.

## Phase 11 M4 topic: Life on the International Space Station

Four lessons (`academy_iss.py`, `data/es/64-iss.json`): meet the station, a day on board, water air and waste, spacewalks and the body. Every fact is from NASA or the Canadian Space Agency, read on 13 December 2026 (`docs/research_iss.json`). NASA pages disagree on visitor and spacewalk counts, so the lessons use "more than 260" and give no visitor count or volume. Gaps: Zarya's launch day, food and waste handling today, average sleep, spacewalk preparation.

## Phase 11 M4 topic: Satellites and GPS

Four lessons (`academy_sats.py`, `data/es/64-sats.json`): what satellites do and their orbits, how GPS finds you, weather and Earth watching satellites, space junk. Facts from NASA, NOAA and GPS.gov pages read on 13 December 2026 (`docs/research_sats.json`). Gaps: no total satellite count, no communications satellite specifics, no GPS accuracy beyond the 10 nanosecond timing, no debris mitigation rules.

## Phase 12 M5 topic: Launch sites around the world (AA 209)

Four lessons (`academy_sites.py`, `data/es/64-sites.json`, research `docs/research_sites.json`): why sites sit near the equator and the sea, the United States, the world, and which orbit each site reaches. Facts from NASA, ESA, ISRO and one CNSA article, read on 13 December 2026. **Gaps, not written:** Space Force, Rocket Lab, JAXA and FAA pages refused our reader, so nothing on Starbase, why Rocket Lab chose Mahia, Tanegashima's reasons, the dogleg, or a rule that inclination must be at least the site's latitude. Chinese coverage is one CNSA article. Vandenberg's southward launches over water are from NASA Earth Observatory only. Arianespace's role is not stated, only ESA and CNES run Kourou.

## Phase 12 M6 topic: Reading a launch countdown (AA 106)

Four lessons (`academy_countdown.py`, `data/es/64-countdown.json`, research `docs/research_countdown.json`): what T minus means, holds and scrubs, the go or no go poll, launch windows. Facts from NASA pages and one NASA hosted press kit. **Gaps, not written:** no official page uses the words T plus (the lessons say elapsed time since liftoff); the weather rules are a 2008 shuttle era PDF, so no thresholds are taught, only the cloud rules NASA named on Artemis II day; no page lists who is polled console by console; no general scrub turnaround is stated; no ULA, Rocket Lab, Blue Origin, ESA, JAXA, ISRO or Arianespace countdown page was read; the Visitor Complex's scrub definition is left out because it is not a NASA page.

## Phase 14 M1 to M5 topics (AA 304 to 308)

Five topics, four lessons each, written from official pages read by research agents (every fact with its page and the day read in `docs/research_<topic>.json`; a fact with no official page is left out and listed under `gaps`):

- Artemis and the Moon today (AA 304): `academy_moon.py`, `data/es/64-moon.json` (`python academy_moon.py --es`), research `docs/research_moon.json`.
- Space stations (AA 305): `academy_stations.py`, `data/es/64-stations.json` (`python academy_stations.py --es`), research `docs/research_stations.json`.
- Life as an astronaut (AA 306): `academy_astronaut.py`, `data/es/64-astronaut.json` (`python academy_astronaut.py --es`), research `docs/research_astronaut.json`.
- Comets and asteroids (AA 307): `academy_comets.py`, `data/es/64-comets.json` (`python academy_comets.py --es`), research `docs/research_comets.json`.
- Worlds around other stars (AA 308): `academy_exoworlds.py`, `data/es/64-exoworlds.json` (`python academy_exoworlds.py --es`), research `docs/research_exoworlds.json`.

Known gaps the lessons respect: Roman's launch date (NASA's pages disagree), Hayabusa2 (no readable page), Artemis III lander details (NASA's page is stale), sleep and exercise on the station (iss-day covers them). The Artemis lesson `artemis` in the Apollo topic still says the plan had no date; `moon-why` carries the February 2026 plan. Each topic has a picture in `academy_art.py` (`moon`, `stations`, `astronaut`, `comets`, `exoworlds`), glossary terms (`academy_glossary.TEACH`), a course code in `academy_pages.META` and a place in the learning paths.

## Phase 15 M1 to M4 topics (AA 107, 108, 109 and 309)

Four topics written from official pages read by research agents (every fact with its page and the day read in `docs/research_<topic>.json`; a fact with no readable official page is left out and listed under `gaps`):

- Space agencies of the world (AA 107, Beginner): `academy_agencies.py`, `data/es/64-agencies.json` (`python academy_agencies.py --es`), research `docs/research_agencies.json`. Four lessons. **Gaps, not written:** no readable official page for JAXA, CNSA, Roscosmos, SpaceX, Blue Origin or Rocket Lab (403, 404, 429 or empty answers), so they appear only as providers Radar has a page for; no founding year for ISRO, CSA, ULA or Arianespace.
- Watching the sky: the ISS and bright satellites (AA 108, Beginner): `academy_skywatch.py`, `data/es/64-skywatch.json`, research `docs/research_skywatch.json`. Four lessons of five steps. **Gaps, not written:** Starlink trains, pass length in minutes, magnitudes and satellite counts (no official page read gave them). The last lesson points at Radar's Your sky card and Satellites tonight.
- Moon phases and eclipses (AA 109, Beginner): `academy_eclipses.py`, `data/es/64-eclipses.json`, research `docs/research_eclipses.json`. Four lessons; the safety lesson uses only NASA's eclipse safety page. **Gaps, not written:** why lunar eclipses are not monthly, the detail of the three lunar types, what to expect, pinhole projectors, and any eclipse date (a date would go stale).
- Spacewalks and working in space (AA 309, Intermediate): `academy_spacewalks.py`, `data/es/64-spacewalks.json`, research `docs/research_spacewalks.json`. Five lessons. **Gaps, not written:** the date of the longest walk (NASA's pages disagree), the 1 to 1 training idea (only NASA's 7 pool hours per hour outside is used), battery hours, the pistol grip tool, JAXA and CSA pages.

Each has a picture in `academy_art.py` (keys `agencies`, `skywatch`, `eclipses`, `spacewalks`), 5 or 6 glossary terms (`academy_glossary.TEACH`), a place in `academy_pages.TOPICS`, `META` and `PATHS` and `NEWTOPICS` in `academy_lessons.py`, its entry in `data/es/72-catalog.json` and `tests/test_lessons.py`, and the Intermediate count in `tests/lessons.cjs` (now 18).

## Phase 17 E1 topic: Rocket engines in plain words (AA 210)

`academy_engines.py`, `data/es/64-engines.json` (`python academy_engines.py --es`), research `docs/research_engines.json` (28 facts, each with its NASA page, read 16 December 2026). Five lessons (`eng-solid`, `eng-liquid`, `eng-steer`, `eng-rs25`, `eng-ion`), 5 glossary terms, a picture (`engines` in `academy_art.py`), a place in `academy_pages.TOPICS`, `META` (Intermediate), the Space nerd path, `NEWTOPICS`, `academy_fresh.RESEARCH`, `data/es/72-catalog.json` and the Intermediate count in `tests/lessons.cjs` (now 19). **Gaps, not written:** no provider or JAXA or ESA engine page could be read (so no Merlin, Raptor, BE 4 or Rutherford numbers and no engine cycles beyond what the older rocket topics already say); the ion engine's grids and neutralizer (only a search summary, the NASA page answered 404); no specific impulse figure; the RS 25 weight (NASA's sheets differ); Dawn's 979 days is NASA's plan, not a final total.
## Phase 17 E1 topic: Space debris and keeping orbits clean (AA 310, Intermediate)

`academy_debris.py` (slug prefix `deb-`, six lessons: `deb-what`, `deb-speed`, `deb-track`, `deb-dodge`, `deb-rules`, `deb-remove`), `data/es/64-debris.json` (`python academy_debris.py --es`), research `docs/research_debris.json` (28 facts, each with its NASA or ESA page, read 16 December 2026). Six glossary terms (Fragmentation, Conjunction, Collision avoidance maneuver, Passivation, Graveyard orbit, Kessler syndrome), a picture (`debris` in `academy_art.py`), a place in the Life in orbit path. **Gaps, not written:** ESA's "Space debris by the numbers" page had no figures, so counts are named by page and year (NASA's 34,000 cataloged is "as of August 2026", ESA's counts are 2017 and 2019); NASA's FAQ has wrong miles an hour for impact speeds, so only kilometers a second are used; no NASA page read gave the 25 year rule or passivation; ClearSpace-1's launch date (sources disagree) and the cost of removal were not read. The older lesson `sats-debris` (Satellites and GPS) covers debris in one lesson; this topic goes deeper.
