# Find and share (Part C)

What was built, the research behind it, and the defaults chosen while George could not be asked.

## Pages

- **`/see/`** lists the six cities. **`/see/<city>/`** (Miami, Orlando, Tampa, Jacksonville, Los Angeles and San Diego, from `data/cities.json`) shows every launch in the next 30 days with its Look Up verdict from that city. Launches the city can see are listed first. The ones below its horizon are named in a closed fold, so the page shows the launches worth going out for. Markup: an ItemList of Events, the same Events as the launch pages (`launch_pages.event_status`, so a slipped launch is `EventRescheduled` there too).
- **`/sky/<id>/`**, "What was that in the sky?", is a page for each launch that flew in the last 8 days, **only when at least one city could see it**. A New Zealand launch no US city could see gets no page, so the site makes no thin pages. Each page shows the liftoff time, then the verdict from each city with the way to look and the window in the visitor's own time, the launch's share card, and links to its launch page, the logbook (I saw it) and the tonight page. Markup: the Event (with the card as its image) and an ItemList of the cities.
- **Links:** a launch page links its sky page once the launch has flown. Before liftoff it shows the verdicts from the nearby cities ("From nearby cities"). The tonight page links the sky page of the launch it names and lists the week's other sky pages. The Go watch hub links `/see/`. Every city page links the other cities and its region's guide. The 404 page sends a gone `/sky/<id>/` to the radar, as it does a gone launch page.
- **Share cards** (`card_note` in `launch_pages.py`) get one more line. A flown launch says "Launched · Success" (or the result Launch Library gives). An upcoming one names the city that may see it best, with the way to look ("May be seen from Orlando, look east"), only when the model says Yes or Likely: a picture cannot carry the caveat, so a Maybe never goes on a card. The card is in English on both languages (a picture has one text).
- **Spanish:** every new page has its twin under `/es/`, with the words in `data/es/50-growth.json`.

## How the verdicts are made

- `cities.py` runs the site's own model (`src/model.js`, `ORB.lookUp`) in node at build time, through `scripts/city_view.cjs`. Each city's point is the centre of its ZIP code in `data/zipdata.json`, so a city page gives the same answer the radar gives for that ZIP.
- Clouds are not counted, because a build cannot know the sky at launch time. Every page says so, and calls the result a modeled estimate.
- The feed's `recent` list does not carry the flight profile, heading or pad position the model needs, and the Worker's contract stays unchanged. So the build keeps them in `views.json` (published next to the page) while a launch is upcoming. The next build reads `views.json` back from the output folder, else from the live site (`VIEWS_FETCH=0` turns the fetch off for tests), and keeps 8 days of it.
- One consequence: a launch the site never saw as upcoming gets no sky page. In practice that is only the first deploy.

## Research (December 2026)

- **Google, Event structured data:** use one leaf page per event with its own URL, and mark a slipped launch `EventRescheduled` with `previousStartDate`; a page listing several events uses an ItemList (Google, "Event structured data", developers.google.com/search/docs/appearance/structured-data/event). The city pages and sky pages follow this. Each Event points at the launch page, which stays the leaf page for that launch.
- **Discover:** pages need a large image (at least 1200 px wide, with `max-image-preview:large`). The share cards are 1200 by 630 and the pages already allow large previews. Discover favours timely pages that answer a question people are asking.
- **Pages that change often:** Google recrawls pages that change. The sitemap lists every new page, and each page carries its "as of" time.
- **What people search after a launch:** news reports after twilight launches (the Falcon 9 "jellyfish" over Florida and the Southwest, Vandenberg launches over Los Angeles and San Diego) show people searching "what was that in the sky" with their city, and local news running pieces under that name. Hence one page per launch, named that way, with each city's answer on it.
- **Localised versions:** each language version lists every version, itself included, with `hreflang` (Google, "Localized versions of your pages"). Done for the new pages as for every other.

## Defaults chosen (George could not be asked)

- Six cities: the biggest metro areas near the two busiest US launch coasts. Texas (Starbase) is left out: no large city near it sees its launches.
- A sky page lasts 8 days after liftoff, one more than the feed's 7 days of recent launches, so a link shared late still works for a day.
- A share card names a city only for a Yes or a Likely.

## Tests

`tests/test_growth.py` checks the sitemap and the Spanish twins, the Event and ItemList markup (every URL it points to was written), each city page's verdicts against the model run again, the ZIP points, that sky pages are only for flown launches with their card, the links between the pages, the share card line and "an Electron". `tests/test_links.py`, `tests/test_seo.py` and `tests/test_espanol.py` cover the new pages too.
