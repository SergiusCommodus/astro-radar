# Launch rooms: live chat around each launch, inside Astro

Status: design only (Phase 13 M9, 14 December 2026). No code, nothing built, nothing to switch on. George decides whether any of it is worth doing, and the Astro lane owns the Astro side.

## The idea in one line

Every launch gets one room inside Astro that people can step into to watch together: a group chat opened for that launch, with a countdown on top, that closes a while after liftoff. Radar stays what it is, the place that says when and where to look; the room lives in Astro, which is where chat already lives.

## Why it fits, and the lines it must not cross

- Astro is "the group chat that actually makes plans". A launch is a plan people already make; Share to Astro already sends a launch there. A room is the same hand off with the room made for them.
- Radar has no accounts, no posts and no chat (CLAUDE.md, Rules of thumb). A room must never be built into Radar. Radar's part is one link.
- Astro is private by design: no public API, no counts, no embeds. So Radar must never show "37 people are in this room", a message preview, avatars or anything that looks like Astro activity (CLAUDE.md, Share to Astro). The only thing Radar may say is that the room exists, as a link.
- Astro is for people 18 and over. The room inherits that: signing in, age confirmation and Astro's terms are Astro's, not Radar's.

## What a visitor would see

On Radar (the only change there):
1. On an upcoming launch page and in the hero's quiet links, next to Share to Astro, one more quiet link: **Watch together on Astro**. It is the same link family as today's share link, with the launch id, so it works with no account on Radar.
2. Nothing else. No badge, no count, no "live" dot, no preview. If Astro is down or the room does not exist yet, the link still opens Astro, which says so.

In Astro (for the Astro lane to design):
1. The link opens `astrosocial.io/app/launch/<id>` (a route to be agreed). A signed out visitor is asked to sign in and comes back, as Share to Astro does today.
2. The room has the launch's name, its liftoff time in the reader's zone and a countdown, then the chat. People who are not friends can read and post in a launch room only if Astro's own rules for open rooms allow it (see open decisions).
3. The room opens when the launch is within 24 hours of liftoff and closes (read only) 2 hours after liftoff or after a scrub.
4. When the time slips, the room's time follows the feed; a scrub posts one line from Astro, nothing from Radar.

## The data contract (smallest possible)

Radar to Astro, in the link only, never a request: `launch` (up to 64 letters, digits, `_`, `-`), `title` (at most 100 characters), `utc` (full ISO with a zone), `url` (`https://astroradar.io/...` only). These are the fields the Share to Astro route already reads (`astroShare` in `app.js`, `astro_link` in `launch_pages.py`, `tests/test_astro_page.py`). The room key is the `launch` id, which is Launch Library's own id, so both sides agree on it without Radar ever sending anything but a link.

Astro to Radar: nothing. No webhook, no API, no counts. This keeps the privacy page true (it says Radar sends Astro only the link's name, time and Radar link) and keeps Radar working when Astro is not.

## What Astro would have to build (not Radar)

- A room per launch id, created on first visit, with a read only state after the launch.
- Slow mode and link limits by default for rooms with strangers; report and block; the existing moderation tools.
- A rule for who may post: signed in and 18 and over. Guests can read, as plan guests can RSVP from a link today.
- A way for a room to be found from a plan: "Make it a plan" stays; a plan made from a launch can link to its room.

## Safety and privacy

- A launch chat will attract strangers. This is why it is Astro's to design: Astro has an age gate, accounts and moderation; Radar has none of them and must not grow them.
- No location. A launch room must not ask where people are watching from. Radar's ZIP stays in the browser and is never put in the link. (Look Up already never sends it.)
- Spoilers and misinformation: launch rooms invite "it exploded" claims. The room's header shows the feed's own status (Go, Hold, Scrub, Launched) only if Astro reads it from the same public feed; it should not become a source of truth.
- Children: the 18 and over line is the whole answer; nothing on Radar should suggest otherwise.

## What would be measured, and what would not

Only Astro can count room joins. Radar would learn nothing and say nothing. If George wants a signal that the link is worth having, the page counts (Cloudflare Web Analytics, off until switched on) already count visits to a launch page, and the link carries no tracking parameter.

## Rough plan, if George says yes

1. Astro lane: agree the route and the room rules (open decision 1 and 2 below). About a week on their side.
2. Radar: one quiet link on the launch page, the hero and the Astro page, behind a switch in `data/config.json` that stays off until the Astro route is live (like auth and alerts). Spanish for the link text. About half a day, with `tests/test_astro_page.py` checking the link against what Astro reads.
3. Watch it for a month before anything else.

## Open decisions (George and the Astro lane)

1. Open rooms or friends only? Open rooms mean strangers chat about a launch; friends only means a room is just a plan with a chat, which exists today.
2. Who moderates a room with strangers in it? Astro's team, volunteer hosts, or nobody (read only after the first report)?
3. One room per launch, or one per provider and a thread per launch? One per launch is simplest and matches the id.
4. Does Radar show the link only to signed in Astro members, or to everyone? Everyone, with Astro handling sign in, matches Share to Astro.
5. Is this wanted at all? Share to Astro plus a plan with a chat may already be enough.

## What this does not change

Mission control stays. The hero has no chat, no feed, no counts. Radar keeps working with Astro off. No new storage key and no new third party host appear on Radar.
