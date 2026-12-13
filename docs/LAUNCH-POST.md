# The public post (Phase 6 M4)

Drafts for one Reddit post and one X post, written 11 December 2026. **Post only after alerts work** (George's setup in `docs/ALERTS-SETUP.md` done, a real alert received on a phone). Both drafts are plain on purpose: what it is, what it does, what it does not claim, one link.

## Before posting: the r/spacex rules are not checked

I could not read r/spacex's rules from here (Reddit, old.reddit.com and its JSON are blocked for automated fetching, and mirrors failed). So **nothing below has been checked against the current rules**. Only mirrored snippets were seen, and they only suggest that promotion can be removed as a conduct violation and that mods run a recurring discussion thread; no ratio, karma or pre approval rule was found, and none was ruled out. Before posting, George, signed in to Reddit:

1. Read https://www.reddit.com/r/spacex/wiki/rules and the sidebar, and look for self promotion, link posts, flair and any projects or tools thread.
2. Message the mods through modmail (https://www.reddit.com/message/compose?to=/r/spacex): say you built it, that it is free with no ads and no account, and ask where it belongs.
3. Say you built it in the post itself. Do not post from a brand new account that has only this link.
4. Post once. Do not repost, and answer comments yourself.

## Reddit post

**Where:** where the mods say (their discussion thread or a flaired self post). Not cross posted to other subreddits on the same day.

**Title:** I built a free launch tracker that tells you whether you can actually see the launch from your ZIP code

**Body:**

I built Astro Radar (https://astroradar.io), a rocket launch tracker for people who go outside to watch.

For each launch it gives the countdown and the official webcast, and if you type your ZIP code it says whether you can see the launch from where you are, which way to look and how high, and how it expects the clouds to matter. The answer is a modeled estimate, not a promise: it works out the sunlight on the rocket and on you for every second of the flight, and it says when it is guessing (clouds are not counted when there is no forecast yet). A sunlit plume at twilight can be seen a long way off; a daytime launch from far away often cannot.

- Free, no ads, no account needed. Your ZIP code stays in your browser.
- Every launch in the next 30 days from every provider, with each provider's own stream, never a fan restream.
- Data from Launch Library 2 (The Space Devs), and the NWS forecast for clouds.
- It is independent: not affiliated with SpaceX or any provider.

I would like to know where the estimate is wrong. If you saw a launch and it said you could not, or the other way round, the launch page says what it assumed, and I will look at every report.

(Built by me; I make it under Astro, a group chat app. The site works without it.)

## X post

> A free rocket launch tracker that answers one question: can I see it from my ZIP code?
>
> Countdown, official stream, and which way to look. Modeled estimate, no ads, no account, your ZIP stays in your browser.
>
> https://astroradar.io

Attach the two screenshots. A reply under it: "Saw a launch it got wrong? Tell me. The estimate improves from real sightings."

## Screenshots

Two drafts are in `docs/launch-post/` (the live site, 11 December 2026, ZIP 33196): `next-1440.png` and `next-390.png`. They show a launch below the horizon and "Updated 4 h ago", so **retake them on a launch day when the verdict is Yes or Likely** and the data is fresh: the Next tab at 390 wide with the ZIP set (the countdown, the verdict and the Watch button on one screen), and the same at 1440. No personal data is on them (the ZIP is a generic Miami one).

## What it must not say

- No "guaranteed", "always", "accurate": it is an estimate, and the model's evidence is in `docs/VISIBILITY.md`.
- No numbers about users, launches seen or alerts sent: none are kept.
- Nothing that looks like Astro activity (counts of people watching): Astro is private by design.
- Alerts are only mentioned if they work that day: push on a phone added to the Home Screen, and email, one tap unsubscribe.
