// Sky tonight: node --test tests/tonight.test.mjs
// TONIGHT.planets (src/tonight.js, Schlyter's low precision elements) against Skyfield with the JPL DE421 ephemeris (tests/tonight/make_expected.py):
// 160 positions (five planets, four places, eight times from 2023 to 2027, among them the Jupiter opposition of 3 Nov 2023 and the Saturn
// opposition of 8 Sep 2024), altitude and azimuth within half a degree (Saturn's small pulls from Jupiter are left out; the worst is 0.15).
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
globalThis.ORB = require('../src/model.js');
const T = require('../src/tonight.js');
const want = JSON.parse(readFileSync(new URL('./tonight/expected.json', import.meta.url), 'utf-8'));
const dAz = (a, b) => Math.abs(((a - b + 540) % 360) - 180);
let worst = {};
test('planet positions match Skyfield', () => {
  for (const r of want.rows) {
    const g = T.planets(new Date(r.t), r.lat, r.lon).find((p) => p.name === r.planet), tol = 0.5;
    const e = Math.abs(g.el - r.el), a = dAz(g.az, r.az) * Math.max(0.2, Math.cos(r.el * Math.PI / 180));
    worst[r.planet] = Math.max(worst[r.planet] || 0, e, a);
    assert.ok(e < tol, `${r.planet} ${r.place} ${r.t} elevation ${g.el.toFixed(2)} vs ${r.el}`);
    assert.ok(a < tol, `${r.planet} ${r.place} ${r.t} azimuth ${g.az.toFixed(2)} vs ${r.az}`);
  }
  console.log('worst error in degrees', JSON.stringify(worst, (k, v) => typeof v === 'number' ? +v.toFixed(2) : v));
});
test('tonight lists only planets 10 degrees up, at dusk or later, and nothing at midday polar day', () => {
  const t = T.tonight(new Date('2026-12-12T01:00:00Z'), 25.77, -80.19);
  assert.ok(t.at && t.list.every((p) => p.el >= 10));
  const day = T.tonight(new Date('2026-12-12T17:00:00Z'), 25.77, -80.19);
  assert.ok(day.at && day.at > new Date('2026-12-12T17:00:00Z'), 'looks to this evening');
  const sol = T.tonight(new Date('2026-06-21T12:00:00Z'), 78, 15);
  assert.equal(sol.at, null);
});
