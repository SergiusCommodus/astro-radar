# Speed log

Lighthouse as a phone (simulated slow 4G, 4x slower CPU), run by `scripts/speed_check.py`, newest at the bottom. Compare month to month, not with a real phone.

| Date | Page | Score | LCP | TBT | CLS | Transfer | Note |
|---|---|---|---|---|---|---|---|
| 2026-12-12 | Main page | 96 | 2.1 s | 188 ms | 0.000 | 526 KB | first baseline, laptop |
| 2026-12-12 | A launch page | 100 | 1.7 s | 0 ms | 0.000 | 184 KB | first baseline, laptop |
| 2026-12-13 | Main page | 95 | 2.1 s | 209 ms | 0.009 | 529 KB | after Phase 11 M10, laptop |
| 2026-12-13 | A launch page | 100 | 1.7 s | 0 ms | 0.000 | 179 KB | after Phase 11 M10, laptop |
| 2026-12-15 | Main page | 91 | 2.2 s | 331 ms | 0.011 | 537 KB | after Phases 12 to 15 merged, laptop |
| 2026-12-15 | A launch page | 100 | 1.7 s | 0 ms | 0.000 | 155 KB | after Phases 12 to 15 merged, laptop |
| 2026-12-17 | Main page | 81 | 3.1 s | 506 ms | 0.010 | 546 KB | after Phase 18 A to F merged, laptop under load (see note) |
| 2026-12-17 | A launch page | 98 | 2.3 s | 0 ms | 0.000 | 383 KB | after Phase 18 A to F merged, laptop under load (see note) |

Note, 17 December 2026: the main page scored 76, 79 and 81 in three runs (LCP 3.1 to 3.9 s, blocking time 377 to 738 ms) against 91 on 15 December. app.js changed by about 50 lines in between (screen reader lines, the data credit, the hero keeping its launch), and the launch page, which barely changed, slowed by the same share (LCP 1.7 to 2.3 s), so the drop is read as this laptop being busy (its local test server also refused connections that day), not the code. No check failed (the rule is 15 points under the median). Look at the monthly run on the GitHub runner before acting on it.
| 2026-12-17 | Main page | 88 | 2.4 s | 391 ms | 0.009 | 546 KB | laptop, idle, after Phase 19 |
| 2026-12-17 | A launch page | 100 | 1.7 s | 0 ms | 0.000 | 169 KB | laptop, idle, after Phase 19 |
