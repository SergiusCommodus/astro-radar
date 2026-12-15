# Astro rooms: what the astro-app route must do (for the Astro lane)

Phase 16 D1, 15 December 2026. Paste this to the Astro session. Radar's side is done and live: one quiet link, **Talk about it on Astro**, on every upcoming launch page and in the hero beside Launch details, and **Discuss on Astro** under each Space news headline. Radar hosts no posts, no counts, no avatars and nothing that looks like Astro activity (Astro has no public API, counts or embeds by design). Until Astro reads `room`, the links behave exactly like Share to Astro, so nothing breaks.

## The link

Launch (the same link as Share to Astro, plus `room=1`):

```
https://astrosocial.io/app/share?launch=<id>&title=<mission · vehicle>&utc=<ISO UTC>&url=https://astroradar.io/?launch=<id>&room=1
```

News headline (no launch id, no time):

```
https://astrosocial.io/app/share?title=<headline, at most 100 characters>&url=<the publisher's own link>&room=1
```

Radar's code: `astro_link(f, when, ctx, room=True)` in `launch_pages.py`, `astroShare(L, 1)` in `src/app.js` (a pair, change them together; `tests/test_astro_page.py` checks both and every link), `discuss()` in `src/news.js` for news (written in the browser from the headline on the page, so the news page stays small).

## What the route should do with `room=1`

1. **No `room`**: exactly what `/app/share` does today (send the link to a chat, or open a new plan called Watch and the title). Do not change it.
2. **`room=1` with `launch`** (a launch id, up to 64 letters, digits, `_` or `-`): open the room for that launch, creating it on the first visit. The room's name is `title`, its time is `utc` shown in the reader's zone, with a countdown. If the launch has no room rule yet, fall back to step 1 (share), so the link never dead ends.
3. **`room=1` without `launch`** (a news headline): either open a small room keyed by a hash of `url`, or fall back to step 1. Radar does not care which; it only promises the visitor "Discuss on Astro".
4. **Signed out**: ask the visitor to sign in and come back to the same room, as Share to Astro does. Astro is for people **18 and older**: the age confirmation is Astro's, before anyone can read or post. Radar never checks age and never says anything different.
5. **`url`** stays restricted as today (kept only on `https://astroradar.io/`). For a news link the publisher's address is not on that host: show it as plain text with its host name, never fetch it, never embed it.
6. **Open and close**: a launch room opens when the launch is within 24 hours of liftoff and goes read only 2 hours after liftoff or after a scrub; a slip moves its time. This is the proposal in `docs/LAUNCH-ROOMS.md`; the Astro lane decides.
7. **Safety defaults for a room with people who are not friends**: slow mode, a link limit, report and block, and Astro's own moderation tools (the requirements are in `docs/LAUNCH-ROOMS.md`, "Safety kit"). No photos in a first version.
8. **Never send anything back to Radar**: no webhook, no count, no "people are watching".

## What Radar sends, and what it does not

Only what is in the link: the launch id, the title, the time, Radar's own link, and `room=1`; for news the headline and its link. Never the ZIP, the place, the log, the notes or the browser's identity. The Privacy page says it, and Radar sends it only when the visitor presses the link.

## How Radar shows it

Live launch data only, as Share to Astro does (never for the sample manifest). Spanish: "Habla de esto en Astro", "Comenta en Astro". If Astro is down the link still opens Astro, which says so.

## Open for the Astro lane

Which of 2 or 3 above Astro prefers; whether a launch room is open or friends only (`docs/LAUNCH-ROOMS.md`, open decisions); who moderates it.
