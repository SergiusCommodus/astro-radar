# Interaction effects (Phase 20, split in Phase 21)

Thirteen interaction effects George asked for on December 17, 2026. Phase 20 built them all behind one switch; Phase 21 (R3) turned the five
small ones that are safe on a phone, F1 to F5, on for every visitor, and kept F6 to F13 behind the switch.

## Who sees what

- Every visitor: F1 to F5, from `src/fxb.css` (every rule under `html.fxb`) and `src/fxb.js` (`window.FX`). `src/search.js`, which every page
  loads, sets `html.fxb` and fetches the two files after the load event, once the fonts are in and the page is idle, so they never compete with
  the first paint. Measured at 4x CPU on a phone: fetched right at load, fxb.js's first layout reads held the hero title's repaint back (largest
  paint 1,404 ms against 588 ms); fetched when idle the two are level (`tests/fx.cjs`, the steady step).
- In one browser: `?fx=1` adds the preview, F6 to F13 (`src/fx.css` under `html.fx`, `src/fx.js` as `window.FXP`), remembered as `radar.fx`;
  `?fx=0` turns every effect off, F1 to F5 included, and fetches nothing (`tests/fx.cjs` compares that with screenshots of a build of `main`,
  `FX_BASE`).
- For everyone: `"fx": {"on": true}` in `data/config.json` (or `FX=on`) writes `data-fxon` on every page and turns F6 to F13 on unless a browser
  chose `?fx=0`. That line is a switch, so it is George's pull request to merge.

Where it runs: the pointer effects (the hover parts of F1, F6, F7, F8, F9) only on `(hover:hover) and (pointer:fine)`; the rest also on phones.
Under `prefers-reduced-motion` nothing moves (toasts still show, without the spring). The About page's short FAQ (F3) is plain content since
Phase 21: shown only once the effects arrived, it moved the page (layout shift 0.075). The rules are in `docs/rules/design.md` (Interaction effects). Like `search.js`, the effect files are not in the service worker's shell list, so a page opened offline has no effects and its messages fall back to the plain `#toast`.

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
| F13 | Stacking steps (George's call) | On /guide/ (desktops), the six first launch steps stick under the header and stack as the page scrolls. It stays: see the cost. | [the steps](design/fx/f13-stack.png) (the stacking shows only while scrolling) |

F10 to F13 reverse calls George made in November (calm motion, no idle glows, no pulsing), so they are his to keep, change or drop.

## What they cost

`node tests/fx_cost.cjs` (by hand, never in CI) at 1440 by 900 with the CPU slowed 4x, the switch off against on, median of three. The
numbers move with the machine: these runs shared it with other busy programs, so compare off and on within a line, not across lines.

| What | Switch off | Switch on |
|---|---|---|
| fx.js and fx.css as sent | nothing fetched | 16,151 and 9,751 bytes; 5,695 and 3,144 gzipped (8.8 KB), fetched after the page's load |
| Pointer sweep over the Academy grid (F7, F8) | 558 to 1,419 ms | 2,875 to 5,255 ms |
| Pointer sweep over the hero's main button (F6 and F1) | 1,104 to 3,110 ms | 3,675 to 5,432 ms (5,677 to 6,205 before the fix below; 2,574 with the magnet off) |
| Touch fling down the home page (F9) | 647 to 779 ms, 95 to 100% of frames | 745 to 1,440 ms, 64 to 99% of frames |
| Touch fling down /guide/ (F13) | 403 to 616 ms, 86 to 100% of frames | 492 to 752 ms, 88 to 100% of frames |

Main thread busy time in a 3 s sweep or one 2,400 px fling, at 4x CPU; the share of 16.7 ms slots that got a new frame. Ranges are the
medians of three to five runs on December 17, 2026. On the phone (390 by 844, 4x CPU) the largest paint was off 1,392 ms and on 1,436 ms in
the final run of `tests/fx.cjs`; across the day both sides swung between about 150 ms and 3 s together, with no difference that held.

What the numbers say:

- Bytes: the two files are only fetched with the switch on, after the page has loaded. The budget test holds them under 9 KB gzipped.
- The pill, folds and toasts cost nothing measurable.
- The magnet (F6) first wrote the button's style attribute on every move, and the hero's `:has()` rules then restyled the whole hero each
  time (an earlier run had measured it on the hidden Watch button and seen nothing). It now moves with the Web Animations API, which changes
  no attribute: about half the cost, still roughly twice the switch off.
- The frosted header (F9): a fling down the home page costs more main thread, and in one of four runs it kept only 64 percent of frames (the
  others 91 to 99). It is desktops only; worth George looking at on his own machine before turning it on.
- The stacked steps (F13) stay: the fling keeps every frame. With a shadow under each step it cost a third more, so the shadow went.
- The spotlight and tilt (F7, F8) are the one real cost. The first version wrote a light position to all 41 Academy cards on every move and
  repainted their gradients: 11 s of main thread in a 3 s sweep. Now one listener per grid writes only the cards within 200 px and moves
  pre-drawn light discs with a transform; the glare and the lifted title were dropped. It still costs about three times the switch off on
  the Academy grid; most of it is painting the masked edges, not script. If George keeps it, the next step is the spotlight without the tilt,
  or the tilt without the spotlight.

## Checks

`node tests/fx.cjs` (first in `tests/run_all.sh`): off at 390 and 1440 (no `fx` class, no effect file fetched, the FAQ hidden, layout shift
under 0.01), `?fx=0` and `?fx=1`; on at 1440 every effect above; on at 390 the phone set (pill, folds, toasts above the tab bar, no magnet,
spotlight or stacking, a solid header); reduced motion (nothing moves); the phone's largest paint off against on; and with `FX_BASE` set to a
build of `main` on the same `launches.json`, the main pages with the switch off against that build, picture by picture.
`FX=1 node tests/hero.cjs` runs the hero suite with the switch on.
