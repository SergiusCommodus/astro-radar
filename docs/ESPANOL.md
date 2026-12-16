# The Spanish site (/es/)

Every page of the English build has a Spanish twin under `/es/`, written by `es_site.py` at the end of the build from the English pages.
The words are in `data/es/*.json` (one file per part of the site); the same table translates the static pages at build time and,
through `dist/es.js`, the text the page scripts write in the browser (the countdown, Look Up, the rows, Launch night mode, the log).

## How it works

- **Whole texts, never word by word.** Each text node (and the `title`, `alt`, `aria-label`, `placeholder` attributes and the page
  metadata) is looked up whole: first `exact`, then `patterns` (a regular expression over the whole text with named parts; a part
  named after a `words` table goes through it, `t` is translated again whole, `time` turns AM and PM into a. m. and p. m.). Anything
  with a number, a name or a time is a pattern, because the feed changes every 30 minutes.
- **Names stay as they are**: rockets, missions, pads, providers, places, parks, roads, brands. Text the site shows as its source
  wrote it in English (Launch Library's mission descriptions, the news headlines and their first lines, NASA photo titles, EONET event
  names) carries `lang="en"`, so screen readers read it in English and the translator leaves it alone; the Spanish page says the
  description is in English.
- **Dates and numbers**: `es.js` makes the page's own `toLocale*` calls and `Intl.DateTimeFormat` use `es-US` (the 12 hour clock
  with a. m. and p. m., as Spanish speakers in the United States read it); the build writes dates as `mié 2 dic` and
  `2 de diciembre de 2026`. Miles and kilometers stay as the English page has them.
- **Links**: every link inside the site goes to its Spanish twin. The main page's assets are shared (`data-root="../"`), so nothing
  is copied. The quiet EN/ES switch is the last item in More (top bar and bottom bar) and in the footer.
- **hreflang**: each page lists `en`, `es` and `x-default` (English) in its head, both ways, and `sitemap.xml` lists both URLs with
  `xhtml:link` alternates. A moved page's twin moves to the Spanish twin of the new place.
- **Offline**: the service worker keeps `/es/` and `es.js` with the shell.
- **Tests**: `tests/test_espanol.py` (after a build with a feed) checks that every page has its twin, the hreflang links both ways,
  the sitemap, that links stay in Spanish, and fails on any visible text left in English (an English word that is not also Spanish,
  outside a name or a `lang="en"` block). `tests/espanol.cjs` opens the Spanish pages in a browser at 390 and 1440 and checks the
  text the scripts write too, and that the longer Spanish words do not break the layout. `python es_site.py dist --check
  [--pages launch/,home]` lists the texts still missing without writing anything; `python es_site.py --tr "text"` tries one.

## Research

- Google: localized versions are told apart with `<link rel="alternate" hreflang>` in each page's head (or the sitemap), every
  version listing every other and itself; `x-default` names the page for anyone whose language is not listed. Translated pages are
  not duplicates as long as the main content is translated. Google advises against redirecting by the browser's language, since
  its crawler and many visitors would never see the other version; a visible switch lets people choose.
  ([localized versions](https://developers.google.com/search/docs/specialty/international/localized-versions),
  [x-default](https://developers.google.com/search/blog/2023/05/x-default))
- Bilingual United States sites (USA.gov and USAGov en Español, the IRS, the CDC, county governments in Miami-Dade) use a language
  prefix or a parallel tree, a plain "Español" / "English" link in the header or footer written in the target language, and
  Latin American Spanish with `tú` or `usted` chosen by tone. We use `tú` for a friendly hobby site.
- Who reads it: in Miami-Dade County three in four residents five and older speak a language other than English at home, most of
  them Spanish ([Census QuickFacts](https://www.census.gov/quickfacts/fact/table/miamidadecountyflorida/POP815222)); Florida as a
  whole is 31 percent, against 23 nationally ([USAFacts](https://usafacts.org/answers/how-many-people-speak-a-language-other-than-english-at-home/state/florida/)).
  Orange County (Orlando) has one of the state's largest Spanish speaking communities, Puerto Rican above all
  ([LEP.gov county tables](https://www.lep.gov/sites/lep/files/resources/FL_cnty_LEP.ACS_5yr.2015.pdf)). Brevard (the Space Coast)
  itself is mostly English speaking; its Spanish speaking visitors come from Orlando and Miami.

## Defaults chosen (no one could be asked)

- URLs keep the English paths under `/es/` (`/es/launch/<id>/`, `/es/guide/`): launch ids and pad slugs are names, one rule is
  simpler to keep right than translated slugs, and hreflang tells search engines the pages are twins.
- No automatic redirect by language; the switch is quiet and remembered by nothing (no new storage key).
- `tú`, short sentences, the same honest wording as the English (an estimate, never a promise).
- Share cards, calendar files and the Year in Launches picture stay in English (a picture or a calendar entry cannot know its
  reader); `404.html`, `offline.html` and the artifact stay English.
- Words still to decide with George: the name of Go watch ("Ir a verlo") and Space now ("El espacio ahora").

## Phase 17 E3: review pass (16 December 2026)
Scanned every Spanish string in `data/es` for vosotros, usted and voseo forms (none), mixed English (only proper names and source titles, kept on purpose) and buttons too long for a 390 px screen (the longest, "Mejor reemplazar mi registro con ese archivo", wraps onto two lines; buttons wrap and never overflow since the Phase 17 A fix, `tests/espanol.cjs`). Date driven lines are tested (`tests/test_dated_lines.py`). Needs a native speaker: grammatical gender of loan words in the Academy (for example "el glosario" versus "la lista de términos"), whether "Despegues" and "Espacio" are the best tab words, and the names of Go watch and Space now (still open above).
