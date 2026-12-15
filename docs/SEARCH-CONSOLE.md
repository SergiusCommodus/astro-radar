# Search Console: what George does (and what to look at)

Written 15 December 2026 (Phase 16 A5). Astro Radar cannot do any of this itself: it needs George's Google and Bing accounts. Menu names in
Search Console change now and then; if one below is missing, search Google's own help for its name. What the site already does for search is
in `docs/PAGE_AUDIT.md` (which pages are indexable and why) and `docs/GROWTH-RESEARCH-DEC2026.md` (the research, with its gaps).

## Once (about 15 minutes)

1. Open search.google.com/search-console and **Add property**. Choose **Domain** (`astroradar.io`), not URL prefix: it covers `www`, `http` and
   both languages in one view.
2. Google gives a TXT record. Add it at the domain's DNS host (the registrar, or Cloudflare if the DNS is there). Wait a few minutes, press Verify.
   Do not put the code in the repository.
3. **Sitemaps**: add `https://astroradar.io/sitemap.xml`. The build writes it with every deploy; after the Phase 16 prune it lists about 780
   addresses (English and Spanish, with `hreflang` pairs) instead of about 1,540.
4. **URL inspection**: paste `https://astroradar.io/`, one launch page (open Launches, then a row) and one city page (`/see/miami/`). Each should say
   "URL is on Google" or, for a new page, offer **Request indexing**. Press it for those three only; do not request indexing in bulk.
5. Bing: open bing.com/webmasters and **Import** the property from Google Search Console (one click). This also feeds DuckDuckGo and others.

## What to expect (do not panic about these)

- The 13 pad pages, 35 rocket pages, 293 archive launch pages and the flashcards page now carry `noindex,follow`. Search Console's **Pages** report will list
  them under **Excluded by noindex tag**. That is intended. Do **not** use the Removals tool for them: it is for emergencies, and these fall out on their own
  in weeks.
- A launch page that has left the feed is no longer built; its old address answers with the site's 404 page, which sends people to the radar. Search
  Console may report **Not found (404)** for a few old launch addresses. A few is normal.
- New pages take days to weeks to be crawled. Nothing here can speed that up except links from other sites.

## What to look at, and when

Two weeks after the first deploy of Phase 16, then monthly:

1. **Pages** report: the number of **Indexed** pages against about 780 in the sitemap. A large gap after a month (for example under half) means Google is
   judging many pages as not worth indexing: look at the examples under **Crawled, currently not indexed** and **Discovered, currently not indexed**, and
   tell the planner which page kinds they are.
2. **Performance**: queries and pages with impressions. The questions to answer are: does anyone find the city pages (`/see/...`) by "can you see a rocket
   launch from <city>"? Do launch pages get impressions in the days before a launch? Save a screenshot of the top 10 queries into
   `docs/design/search-console-<month>.png` so the numbers are not lost.
3. **Experience, Core Web Vitals**: the field data from real visitors. It appears only when enough people visit; "not enough data" is normal for a small
   site. `python3 scripts/cwv_check.py` shows the lab numbers any time.
4. **Enhancements**: Search Console shows one report per structured data type it knows (for example **Events**). Errors there mean a property is missing;
   copy the error text to the planner. `tests/test_structured_data.py` checks the same properties before every deploy, so errors should be rare.
5. **Manual actions** and **Security issues**: both should say none. Any message here is urgent: send it to the planner the same day.

## Rich Results Test (once, by hand)

Open search.google.com/test/rich-results, test `https://astroradar.io/launch/<id>/` for one upcoming launch, and press **Test URL**. It should find an **Event**
with no errors. Warnings about optional fields (for example `performer`) are fine: Launch Library does not give us performers and the site does not invent them.

## Gaps

- No search data exists yet (the site was never verified): every statement about what people search for is a plan, not a measurement.
- Whether Google indexes the Spanish twins separately from the English pages is unknown until the **Pages** report shows it.
