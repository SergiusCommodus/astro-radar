# Preview effects (Phase 20)

Thirteen interaction effects George asked for on December 17, 2026, built behind one switch so he can compare before anything changes for
visitors. With no switch the site is exactly as before: the effect files are not even fetched, and `tests/fx.cjs` compares screenshots of the
main pages against a build of `main` (`FX_BASE`).

## How to turn it on

- In one browser: add `?fx=1` to any address (it is remembered in this browser as `radar.fx`); `?fx=0` turns it off again.
- For everyone: set `"fx": {"on": true}` in `data/config.json` (or build with `FX=on`). The build then writes `data-fxon` on every page and the
  effects are on unless a browser chose `?fx=0`. That line is a switch, so it is George's pull request to merge.

Where it runs: the pointer effects (the hover parts of F1, F6, F7, F8, F9) only on `(hover:hover) and (pointer:fine)`; the rest also on phones.
Under `prefers-reduced-motion` nothing moves (toasts still show, without the spring). The files: `src/fx.css` and `src/fx.js`, fetched after
the page's load event (`src/search.js` on every page holds the switch; the main page's head script sets `html.fx` before the first paint), so
they never delay the first paint. The rules are in `docs/rules/design.md` (Preview effects).

## The effects

Pictures are at 1440 by 900 unless named phone, from `FX_SHOTS=1 node tests/fx.cjs` (in `docs/design/fx/`).

| | Effect | What it does | Picture |
|---|---|---|---|
| F1 | Press and hover | Every button and link presses to 0.97; text links draw their underline; solid buttons lift 3 px with a glow in the cool token; other buttons get a fill wiping in from the left (a layer moved by transform). | [wipe](design/fx/f01-wipe.png) |
| F2 | Sliding pill | One pill slides and resizes to the chosen item: the top links, the Space now switch, the phone tab bar and the provider filter (450 ms, a small overshoot). | [nav](design/fx/f02-pill-nav.png), [filter](design/fx/f02-pill-filter.png) |
| F3 | Folds | Every fold opens with its height (`interpolate-size` and `::details-content`; at once where unsupported) and its plus turns to an x. About gains a short FAQ (one open at a time), its answers sentences About already says. | [fold](design/fx/f03-fold.png), [FAQ](design/fx/f03-faq.png) |
| F4 | Toasts | One stack at the bottom centre (above the phone tab bar), `aria-live="polite"`, a short spring in, 2.6 s (longer when the message asks); Forget ZIP and removing a logbook entry offer Undo for 5 s. | [desktop](design/fx/f04-toast.png), [phone](design/fx/f04-toast-phone.png) |
| F5 | Ripple | A circle grows from the press point and fades in 650 ms, drawn as a fixed layer over the control (a clipped control would cut its 44 px hit area). | [ripple](design/fx/f05-ripple.png) |
| F6 | Magnetic main button | The hero's main button drifts 35 percent toward the pointer and its label 18 percent, springing back in 400 ms. | [magnet](design/fx/f06-magnetic.png) |
| F7 | Spotlight borders | On the Academy catalog, Go watch places, Live cards and providers: a cool 1 px edge and a faint glow light near the pointer, on grid hover only. | [spotlight](design/fx/f07-f08-spotlight-tilt.png) |
| F8 | Tilt | Academy cards tilt up to 11 degrees toward the pointer (perspective 800 px, scale 1.03) and ease back. The glare and lifted title were left out for their cost (below). | same picture |
| F9 | Frosted header | Desktops only: the header blurs what scrolls under it (16 px, saturate 1.6, 12 percent hairline); phones, browsers without the filter and reduced transparency keep the solid bar. | [header](design/fx/f09-header.png) |
| F10 | Intro (George's call) | First visit in a session: the name, the line under it, then the countdown and buttons rise in (0.9 s at most), skipped by any click or key, never during a live window. The text is in place from the first paint; only its opacity and place animate. | [midway](design/fx/f10-intro-midway.png) |
| F11 | Shimmer (George's call) | The LIVE word gets a 2.8 s sweep while a launch is live; still otherwise. | [shine](design/fx/f11-shine.png) |
| F12 | Breathing glow (George's call) | The main button breathes (2.4 s) while a launch is live, stopping on hover. | [breathe](design/fx/f12-breathe.png) |
| F13 | Stacking steps (George's call) | On /guide/ (desktops), the six first launch steps stick under the header and stack as the page scrolls. It stays: see the cost. | [stack](design/fx/f13-stack.png) |

F10 to F13 reverse calls George made in November (calm motion, no idle glows, no pulsing), so they are his to keep, change or drop.

## What they cost

`node tests/fx_cost.cjs` (by hand, never in CI) at 1440 by 900 with the CPU slowed 4x, the switch off against on, median of three. The
numbers move with the machine: these runs shared it with other busy programs, so compare off and on within a line, not across lines.

COSTS

What the numbers say:

- Bytes: the two files are only fetched with the switch on, after the page has loaded. The budget test holds them under 9 KB gzipped.
- The magnet (F6) and the pill, folds and toasts cost nothing measurable.
- The frosted header (F9): a fling down the home page costs a little more main thread and keeps nearly every frame.
- The stacked steps (F13) stay: the fling keeps every frame. With a shadow under each step it cost a third more, so the shadow went.
- The spotlight and tilt (F7, F8) are the one real cost. The first version wrote a light position to all 41 Academy cards on every move and
  repainted their gradients: 11 s of main thread in a 3 s sweep. Now one listener per grid writes only the cards within 200 px and moves
  pre-drawn light discs with a transform; the glare and the lifted title were dropped. It still costs about three times the switch off on
  the Academy grid (roughly a quarter of the main thread on an ordinary desktop). If George keeps it, the next step is the spotlight without
  the tilt, or the tilt without the spotlight.

## Checks

`node tests/fx.cjs` (first in `tests/run_all.sh`): off at 390 and 1440 (no `fx` class, no effect file fetched, the FAQ hidden, layout shift
under 0.01), `?fx=0` and `?fx=1`; on at 1440 every effect above; on at 390 the phone set (pill, folds, toasts above the tab bar, no magnet,
spotlight or stacking, a solid header); reduced motion (nothing moves); the phone's largest paint off against on; and with `FX_BASE` set to a
build of `main` on the same `launches.json`, the main pages with the switch off against that build, picture by picture.
`FX=1 node tests/hero.cjs` runs the hero suite with the switch on.
