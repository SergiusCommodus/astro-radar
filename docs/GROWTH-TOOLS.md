# Growth tools (Phase 17 Part D)

Three small things other people can use, all free, all without an account, none of them tracking anyone.

| Tool | Where | Built by | Tests |
|---|---|---|---|
| Embeddable countdown | `/embed/` (the framed page), `/embed/help/` (choose and copy) | `embed_page.py`, `src/embed.js`, `src/embed.css`, `src/embed_help.js`, Spanish `data/es/87-embed.json` | `tests/embed.cjs`, `tests/test_embed.py` |
| Feeds | `/feed/` page, `/feed/launches.xml`, `/feed/results.xml`, `/feed/launches.json` and the same with `.es` | `feeds_page.py`, Spanish `data/es/86-feeds.json` | `tests/test_feeds.py` |
| Printable wall calendar | `/wall/` (`?r=FL`, `CA`, `TX`, `all`) | `wall_page.py`, `src/wall.js`, Spanish `data/es/88-wall.json` | `tests/wall.cjs`, `tests/test_wall_page.py` |

Rules that matter
- **Embed**: its own meta policy is `default-src 'none'` with only this site's script and style, no connection, no form. It sets no cookie and keeps nothing; the launch list is written into the page at build time (next 40), so a page left open counts from the clock and says Launched when the time comes, but does not learn about a slip until it is refreshed (said on the help page). GitHub Pages cannot send `X-Frame-Options` or `frame-ancestors`, so there is no way to let only `/embed/` be framed: every page can be framed. That is the limit and it is in `docs/SECURITY_REVIEW.md`; no page needs a click that could do harm. If the site ever moves to a host that sends headers, add `frame-ancestors *` for `/embed/` and `frame-ancestors 'self'` for the rest.
- **Feeds**: entries come from the launch feed only (upcoming and the last 7 days). The time in an entry is the pad's own, with its zone for a US pad (a feed cannot know its reader). Entry ids are stable, so a reader shows a changed launch once, with its new `updated`. Replay links are https only.
- **Wall calendar**: day cells are drawn in the visitor's zone, or the one chosen; without script a plain list in the pad's zone shows. Print is landscape, one month to a sheet, black on white. Every word the script writes is read from the page's own `<template id="wlT">`, so Spanish is translated once, in the build.
