# Search Console: George's six steps

Checked and shortened 17 December 2026 (Phase 19 B2; first written in Phase 16 A5). Astro Radar cannot do this itself: it needs your
Google account. About 15 minutes once, then 5 minutes a week. Menu names change now and then; if one is missing, search Google's help for it.

## Once

1. **Add the site.** Open https://search.google.com/search-console, **Add property**, choose **Domain** and type `astroradar.io`
   (not URL prefix: Domain covers both languages and every address in one view).
2. **Prove it is yours.** Google shows a TXT record. Add it at the domain's DNS host (the registrar, or Cloudflare if the DNS is there),
   wait a few minutes, press **Verify**. The code never goes in the repository.
3. **Give it the sitemap.** **Sitemaps**, add exactly `https://astroradar.io/sitemap.xml`, press Submit. It lists about 1,000 addresses
   (English and Spanish; the deploy rewrites it every 30 minutes). "Success" is the answer to wait for.
4. **Ask for the three front doors.** **URL inspection**, paste `https://astroradar.io/`, then one upcoming launch page (Launches, then a row)
   and `https://astroradar.io/see/miami/`, and press **Request indexing** for each. Only these three: never in bulk.
5. **Bing too.** Open https://www.bing.com/webmasters and **Import** from Google Search Console (one click). It also feeds DuckDuckGo.
   Once, while you are there: https://search.google.com/test/rich-results with one upcoming launch page should find an **Event** with no errors
   (warnings about optional fields such as `performer` are fine; `tests/test_structured_data.py` checks the rest before every deploy).

## Each week (Monday, 5 minutes)

6. **Send the planner four lines**, copied from Search Console (and a screenshot of the top 10 queries now and then):
   - **Pages**: Indexed, and Not indexed, the two numbers (Indexing, Pages).
   - **Performance**, last 7 days: total clicks and total impressions.
   - The **top 5 queries** by impressions.
   - Anything under **Manual actions** or **Security issues** (both should say none; anything there, send the same day).

## What is normal (do not act on these)

- Hundreds of pages under **Excluded by noindex tag**: the archive launches, thin pad and rocket pages, the flashcards and teacher sheets
  are noindex on purpose (`docs/PAGE_AUDIT.md`). Never use the Removals tool for them.
- A few **Not found (404)**: launch pages leave the feed after a week and the site's 404 sends people to the radar.
- **Core Web Vitals: not enough data** until enough people visit. `python3 scripts/cwv_check.py` gives the lab numbers any time.
- New pages take days to weeks to show up; links from other sites are what speeds that.

The weekly numbers from every source, together: `docs/WEEKLY.md`.
