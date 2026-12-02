# Harsh review 5 (Part E, 2 December 2026)

How it was done: `tests/walk.cjs` opened one page of every kind in English and Spanish (42 pages), at 390, 1440 and 2560: 126 loads.
On each it opened every fold (540) and pressed the buttons that do not delete anything (37). It recorded errors, sideways scroll, layout
shift before any click, the largest paint on a phone with the CPU slowed 4x, small targets, text cut off or spilling, broken images,
"undefined" or "NaN", and English left on Spanish controls. Then I looked at the screenshots myself (`tests/walk-shots/`, not committed).
The data is the mock feed (`tests/make_mock_ll2.py`), so names like "Left twenty minutes ago" are the mock's own.

## What the numbers say

- No page errors and no console errors on any of the 126 loads, and none from any button pressed.
- No sideways scroll anywhere. No "undefined" or "NaN" on screen.
- Layout shift 0 on 125 loads. One load shifted 0.047 (`/es/provider/arianespace/` at 2560) and three more loads of it gave 0: a one-off
  on a busy machine, under the 0.05 the site allows.
- Largest paint on a phone (390, CPU slowed 4x): at most 1.53 s (the home page), then 1.44 s (`/es/`); every other page under 1.2 s,
  inside the 2.5 s goal. A real phone on a slow network is slower; that needs a device.

## Fixed in this PR, most visible first

1. **Launch page on a phone: a black void under the main button.** The first block is held to the first screen's height, but its content
   was stacked at the top. With no ZIP saved, about 270 px of empty space sat under Set reminder, and the page looked as if it had ended.
   The button now sits at the foot of that block, where the design note said it should be (near the thumb, 106 px above the tab bar on a
   390 by 844 screen).
2. **`/es/stats/` on a phone: the yearly table slid sideways.** "Lanzamientos" made it 22 px wider than the screen, so it scrolled inside
   its box. The column is now "Total" in both languages, and the table fits at 390.
3. **A share card could say "May be seen from Los Angeles" after liftoff.** For up to 30 minutes after liftoff a launch is still in the
   feed's upcoming list, and the card line (Part C) went by the list. It now goes by the clock: after liftoff only the result can show.
4. (In Part D) Without a feed, the tonight page said "Updated the last update."

## Still clumsy, not fixed (ranked)

1. **The launch page's main button before liftoff is Set reminder, not Watch.** The Watch link is one of the quiet links under it, until
   15 minutes before liftoff. CLAUDE.md says a launch page's one button is Watch; the code makes the reminder the main button while the
   stream is only a "Watch page". One of the two is out of date. **George's decision.**
2. **The phone launch page still has empty space on its first screen when no ZIP is saved**, now between the ZIP box and the button. It is
   the simple2 design (the details start on the second screen). The other way is to drop the reserved height and let the links follow the
   button. **George's decision.**
3. **"From nearby cities" (Part C) sits at the bottom of a launch page**, after Earlier and Next. It belongs near Look Up, but putting it
   there would push the first screen down. A later pass could fold it into Look Up's details.
4. **Share cards are in English on the Spanish pages.** A picture has one text, so both languages share one card. Spanish cards would
   double the cards (about 40 KB each) and the build time.
5. **The footer and the lower sections fade in as they scroll into view.** A visitor never notices, but full page screenshots and link
   preview tools show those parts empty. I did not check what happens in a browser where the reveal never fires.
6. **Place names stay in English on the Spanish Go watch guides** ("A. Max Brewer Bridge and Parrish Park"). That is on purpose (proper
   names), but a Spanish reader meets English headings there.

## The walker's false alarms (for whoever runs it next)

- "Cut off": screen reader only text (`.sr`), which is clipped on purpose.
- "Small" on Your launches: the hidden file input behind Import, 1 px on purpose.
- "Broken image": SVG logos read while still loading (they show in the screenshots; the smoke test checks every logo).
- "English" on `/es/spacecoast/`: place names.

## What only a real device or a person can check

- iPhone: the compass in Launch night mode (`webkitCompassHeading` and the permission tap), wake lock, Safari clearing Your launches
  after a week, Low Power Mode, touch scrolling.
- A native Spanish speaker from Miami reading the main page, one launch page and one guide.
- A real launch: Launch night mode's Look now and the arrow, against the sky.
