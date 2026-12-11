# Big rockets: Falcon Heavy, New Glenn, Vulcan (Phase 3 M3 research)

Checked 11 December 2026. Pages marked READ were opened and read; SUMMARY means only a search snippet was seen. Blocked pages (firstcoastnews.com, nasaspaceflight.com, space.com, blueorigin.com mission pages, spacex.com launch pages) were not worked around. No ula.com flight timeline was found.

## A. Sightings not yet in docs/VISIBILITY.md

| Launch | Date and sky | Where | Distance | What was seen | Source | Status |
|---|---|---|---|---|---|---|
| New Glenn NG-1 | 16 Jan 2025, 02:03 EST, night | Cocoa Beach shore | not stated (about 25 km by our estimate, LC-36) | sky lit up, rocket vanished into cloud | nss.org, "Witnessing history: the first flight of Blue Origin's New Glenn" | READ |
| Falcon Heavy USSF-67 | 15 Jan 2023, near 18:00 local, sunset to twilight | "as far as North Carolina", no town | not stated, likely over 600 km | exhaust plume display (jellyfish), side boosters, sonic booms | fox4news.com, "Space jellyfish, sonic booms: SpaceX Falcon Heavy USSF-67" | READ; date inferred from publication date |
| Falcon Heavy GOES-U | 25 Jun 2024, 17:26 EDT, day | KSC Visitor Complex | not stated, likely under 15 km | side boosters as dots in a contrail near T+3 min; descent flames about 4 min later | Yahoo News, "SpaceX Falcon Heavy booster landings" | READ |
| Vulcan USSF-87 | 12 Feb 2026, 04:22 EST, night | Space Coast photographers | not stated | sparks near the boosters after liftoff; four small lights falling away near T+2:30 | Yahoo News, "Sparks seen on rocket: ULA Vulcan" | READ |
| a Falcon Heavy, unidentified | date not given, twilight | Jacksonville | 160 mi (257 km) | "clearly" visible | firstcoastnews.com | SUMMARY only; launch unidentified, not usable |

None of these gives an observer distance as well as a time and a place, so none can be added to `tests/visibility.test.mjs` yet. Official forecast maps (a forecast, not a sighting): ULA's graphic for Vulcan USSF-87 (T+60 s Orlando, Daytona, Vero Beach, St. Augustine; T+120 s Sarasota, Fort Myers, West Palm Beach; T+150 s Jacksonville, Tampa, St. Petersburg) and Blue Origin's for NG-2 (T+30 s Orlando, Daytona; T+120 s Tampa, Jacksonville; T+180 s Savannah, Augusta; T+210 s Charleston, Myrtle Beach, Wilmington), both read through Yahoo and Florida Today.

## B. Published timelines (T+ seconds)

- New Glenn NG-2, 13 Nov 2025 (NASA ESCAPADE blog, READ): Max Q 95, main engine cutoff 185, stage separation 189, upper stage ignition 197, fairing 230, booster landing 549, first upper stage cutoff 773 (an escape trajectory).
- Falcon Heavy, Europa Clipper, 14 Oct 2024 (NASA blog, READ, "approximate"): Max Q 67, side booster cutoff 183, side booster separation 187, core cutoff 242, stage separation 246, upper stage start 253, fairing 271, first upper stage cutoff 473.
- Vulcan Cert-1, 8 Jan 2024 (ULA blog, READ): "five minutes of powered flight", no exact times. Search summaries only: solid booster jettison 110, stage separation 304. Vulcan USSF-87 (press account, READ): solid booster separation about 150.

## C. Our profiles against them (differences over 10 s)

- Falcon Heavy: Max Q 80 s (published 67), side booster cutoff 150 (183), core cutoff 180 (242), fairing 215 (271), upper stage cutoff 570 (473). One mission with an expended core is not enough to change a profile: other Falcon Heavy flights differ. One more published timeline is needed first.
- New Glenn: events within about 10 s; the upper stage cutoff differs because NG-2 was an escape trajectory.
- Vulcan: solid booster jettison 100 s (published 110 and about 150). Centaur cutoff 560 s against a first burn of "more than 10 minutes" on Cert-1.

## What this means

No range or scale changes are justified: there is no usable sighting with a distance for any of the three. Only the timelines (not ranges) could be corrected, and only Falcon Heavy's mismatch is large and it rests on one mission. Options are in the GEORGE item in ops/QUEUE.md.
