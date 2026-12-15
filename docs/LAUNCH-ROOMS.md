# Launch rooms: live chat around each launch, inside Astro

Status: design, with Radar's one link built (Phase 16 D1 and D2, 15 December 2026: Talk about it on Astro on launch pages and the hero, Discuss on Astro under each news headline; the spec for the Astro lane is `docs/ASTRO-ROOMS-SPEC.md`). Nothing else is built, and Radar hosts no content. George decides whether any of the rest is worth doing, and the Astro lane owns the Astro side.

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

## Safety kit (Phase 16 D3): what any room with strangers needs

This is a design, not a build. Radar must not host content. The kit is what **Astro** needs before an open room, and what **Radar** would need before it ever hosts a post, a photo or a chat of its own. Every duty below is cited in `docs/GROWTH-RESEARCH-DEC2026.md`; where that research says it could not check something, it is listed under Gaps, not filled in.

| Duty | What it asks | Source in the research |
|---|---|---|
| Age gate | Astro is 18 and over; the room inherits it. Under 13 operators and mixed audiences fall under the amended COPPA rule (most compliance due 22 April 2026), so a mixed audience page needs counsel | Davis Wright Tremaine summary of the FTC rule |
| Reporting | In app report with timely responses, contact information published | Apple Guideline 1.2 |
| Blocking | Users can block abusers | Apple Guideline 1.2, Google Play user generated content policy |
| Moderation | Ongoing moderation, terms accepted before posting, objectionable material filtered | Apple Guideline 1.2, Google Play |
| Automated screening | OpenAI's moderation endpoint is free and takes text and images; image support is limited to sexual, violence and self harm categories, so it is a first filter, not a safety system | OpenAI moderation guide |
| Child safety reporting | The REPORT Act widened the duty to report child sexual abuse material, with one year of data preservation and fines up to 1 million dollars by provider size | Thorn's explainer |
| Photos | The highest risk surface: text first, structured "I saw it" at ZIP or town level second, photos last with EXIF stripped and a hold on new accounts. This order is the research's inference, not a cited result | GROWTH-RESEARCH-DEC2026.md |
| Store rules | A native app with user content must meet Apple 1.2 and Google Play rules above; a web page with a link out does not add a duty to Radar | Apple, Google Play |

Gaps the research names and this design does not fill: Section 230, whether the EU's Digital Services Act applies to a US site, the cost of paid moderation, CSAM hash matching services, whether a push endpoint is personal data, and how Discord, Twitch, YouTube chat and other products run per event communities.

## One page decision sheet: what Radar would need before it hosts content

Answer these first. Until all are yes, Radar stays a reader that hands people to Astro (today's state).

1. **Does Radar ever host user content?** If no (recommended and the current rule), nothing below applies and the Astro link is the whole feature.
2. **Sign in on.** Content needs accounts: turn on sign in (`docs/SIGNIN-SETUP.md`, the Supabase session limit in step 4) and rewrite the Privacy page.
3. **A monitored contact address** for reports, named on the site, read daily.
4. **Who moderates**, with a written rule for how fast a report is answered, and a way to hide a post at once.
5. **Report and block** built into every surface that shows another person's words.
6. **An age gate** at the door (18 and over as Astro, or a written plan for under 18 with counsel on COPPA).
7. **Counsel review** of the REPORT Act duty (report, preserve one year), Section 230 and the DSA. Not researched; do not ship before this.
8. **Cost and limits**: a launch room with a thousand people at once costs single or low double digit dollars on the vendors read (Supabase Realtime, Cloudflare Durable Objects, Ably; the arithmetic is the researcher's, not a quote). Check the plan before launch day.
9. **Spoilers and false claims**: the room's header shows only the feed's own status. A rule for "it exploded" claims.
10. **Photos last**: not in the first version, and only with EXIF stripping and a new account hold.

Recommendation: keep Radar a reader. A launch room that begins as "your friends watching this launch" on Astro avoids an empty public room and most moderation load (design reasoning, not a cited result).
