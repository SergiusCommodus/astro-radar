# First visit test (Phase 19 A3, 17 December 2026)

The live home page, https://astroradar.io/, opened as a stranger: a phone 390 by 844 at 2x, touch, no ZIP, nothing saved in the browser.
Screenshots at once, after 3 seconds and one and two screens down were looked at; the first paint and the 3 second view were the same
(the build writes the hero into the page, so nothing moved).

## What a new person sees in the first 10 seconds

1. The Astro mark alone at the top (no name beside it on a phone).
2. A provider chip (Arianespace), the launch name large (METOP-SG B1), then "Ariane 62 · Thu, Dec 17 · 7:36 PM EST".
3. A big countdown: 13 19 13 with Hours, Minutes, Seconds.
4. "Can you see it?", a ZIP box with Check, and "Kept only in this browser."
5. One blue button, Set reminder, with Launch details and Get alerts as quiet links beside it.
6. What's launching starts at the bottom of the first screen: the next launches, each a small logo, a name and a day and time.
7. The bottom bar: Next, Launches, Go watch, Space now, Academy, Astro, More.

It is calm and the main action is clear. What a stranger cannot tell:

## What is unclear

- **What the site is.** Nothing on the first screen says "rocket launches" or "can you see it from where you live". The name Astro Radar shows
  only in the footer, two screens down, beside its one line ("Every rocket launch, checked against your sky").
- **What the countdown counts to.** Hours, Minutes, Seconds, but not "until liftoff". With a name like METOP-SG B1 a stranger may not know
  this is a rocket at all.
- **The ZIP box reads "Y o u r  Z I P  c o d e".** The wide letter spacing meant for the typed digits also spreads the placeholder words.
- **The footer repeats the bottom bar.** Two screens down, the footer's first row is the same six links as the bar right under it.
- (Small) "Subscribe to calendar" under What's launching is also in the Launches tab and the footer.

## The three smallest changes

1. **The ZIP placeholder reads as words**: no letter spacing on the placeholder; typed digits keep theirs (`.zipform input::placeholder`
   in `src/template.html`). Removes a style: **made**.
2. **The footer does not repeat the bar on a phone**: at 900 px and under, where the bottom bar shows, the footer's Astro Radar row is hidden
   (the More row stays; the links are still in the markup for wider screens). In `FLOW_CSS`, so the main page and every page on launch.css.
   Removes six links from the phone footer: **made**.
3. **Say what it is and what the countdown counts to**: a few words under the mark or the name ("Rocket launches you can see") and
   "until liftoff" with the countdown. This adds words, which this test was told not to do, so it is **not made**: for George
   (docs/REVIEW.md, the Launches group). The calendar line in item 5 above was added on purpose in Phase 16 (A4) and has its own test,
   so it stays until George says otherwise.

Checked after the change at 390 by 844 on a local build (screenshots looked at before the commit): the placeholder reads "Your ZIP code" and the
footer on a phone starts with More.
