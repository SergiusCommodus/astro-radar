# Phase 11 design brief (M0)

George, 13 Dec 2026: Academy as a course catalog; every tab keeps the same bones (fonts, spacing, card style) but gets its own accent color, header art and layout idea; Academy first, then Next and Launches, then the rest. Mission control stays: no hero photo, no planet, calm motion.

## What was read, and what was not

Read as text through a fetch tool (structure and wording only; type sizes, spacing and colors could not be seen there):

- **NASA Science** (science.nasa.gov): header with search and chips; a hero with one tagline and three short labels; card rows. A card is an image, one small meta line ("5 min read"), a bold headline, at most one line. Buttons start with a verb. Each section changes its picture, label and button wording; the card shape stays.
- **Coursera** (a course page): hero with title, one Enroll button and start facts; level, time and a shareable certificate callout; sticky section anchors; "What you will learn" bullets; skills as chips; the syllabus as modules, each one line with hours and an expandable "what is included".
- **edX** (a course page): a row of icon labeled facts (level, pace, weeks, hours); a certificate preview with the exact rule that earns it; outcomes as a checklist.
- **Stripe docs**: one H1, numbered steps with verb headings, one callout per risk with a bold title and one or two sentences.
- **Next Spaceflight**: five tabs, each with one job; round filter chips with "All" first; launch cards of identical shape (thumbnail, countdown, relative time, name, one line).

Not readable by the fetch tool (client challenge, script rendered or refused): Khan Academy, Brilliant, Apple Developer, Flightradar24. Nothing is claimed about them. Their patterns that matter (progress rings, mastery, side outlines) are taken from the brief George gave and checked by eye on our own mock instead.

## What makes them look official

1. One card shape everywhere, with a small meta line (type and time) over the headline.
2. Few words per block. Detail sits behind a tap.
3. One main button per page, verb first.
4. Facts as a fixed row (level, length, pace) before any prose.
5. The reward is stated plainly (what earns the certificate) with a preview.
6. Identity changes only in color, a small picture and wording; layout bones stay.

## Patterns we copy (never their logos, art or words)

- A course card: cover art, course code, title, one line, level chip, lessons and minutes, a progress ring.
- A course page: facts row, three line "what you learn", syllabus with checkmarks, certificate preview, one Start or Continue button.
- A lesson page: reading time, progress bar, sticky outline on desktop, a Key idea callout, quiz as a card, Next lesson card, Sources folded.
- Tabs with one job each, a header band with the tab's accent and simple line art, filter chips with the chosen one filled.

## Accent tokens (the one palette block, `tests/palette.cjs`)

Used only as text, lines, rings and low opacity tints, never as a new surface color.

| Token | Color | Tab |
| --- | --- | --- |
| `--ac-next` | #8DB4FF cool blue | Next |
| `--ac-launches` | #FF9E7D coral | Launches |
| `--ac-watch` | #5FD6A4 green | Go watch |
| `--ac-space` | #3FD0F0 cyan | Space now |
| `--ac-academy` | #F0C96B gold (official, school) | Academy |
| `--ac-astro` | #B9A8FF brand violet | Astro |
| `--ac-more` | #9AA8CC slate | More pages, launch pages keep Next's blue |

All pass 4.5 to 1 as text on `--bg`.

## Every tab

| Tab | One job | Accent | Header art idea | Layout idea | Text kept |
| --- | --- | --- | --- | --- | --- |
| Next (milestone M5) | The next launch and can you see it | `--ac-next` | none (the hero is unchanged) | Hero, then What's launching and Sky tonight as cards on one grid | One line per card |
| Launches (M6) | The schedule | `--ac-launches` | A thin rising arc | Rows grouped under day headers, filter chips, Recent as cards | Status as quiet words |
| Go watch (M7) | Where to stand and what to bring | `--ac-watch` | Contour lines like a map | Region and pad cards with a map style header, places as cards | One line per place |
| Space now with Live, News, Missions, Sky events, Who is in space (M8) | What is happening up there now | `--ac-space` | An orbit ring | One header band, a switch row, dashboard cards | The number or picture first, one line |
| Academy (M1 to M4) | Learn | `--ac-academy` | Orbit ellipses | Course catalog | Titles and one line |
| Astro (M9) | Watch with friends | `--ac-astro` | A small constellation | One main button, three short blocks | One line intros |
| Providers, Statistics, Your launches, About, Privacy, Data sources, Support (M9) | Reference | `--ac-more` | None, a quiet rule | Cards, folds kept | One line intros |
| Launch pages (M10) | One launch | `--ac-next` | None | The Look Up verdict as the hero of the page, key facts as cards | Unchanged |

## Academy mock

`docs/design/academy-home-mock-390.png` and `-1440.png` (source `docs/design/mock/academy-home.html`, made again with `docs/design/mock/shot.cjs`). Masthead with orbit art and three counts, a Continue card, three paths, level filter chips, and the course grid. Cover art here is placeholder line icons; M1 makes one real SVG cover per topic. Progress rings come from this browser and the page says so.

## Rules that stay

CLAUDE.md wins: 44 px controls, text at least 14 px on a desktop and 13 on a phone, body 16, WCAG AA, no hyphens in copy, motion with transform and opacity only, Spanish for every string, no invented facts, budgets raised only with a reason.
