// Station passes: node --test tests/sats.test.mjs   (Phase 15 M6)
// ORB.issPasses (src/model.js) with the bundled satellite.js for the two objects /satellites/ lists, the ISS (25544) and Tiangong (48274), against passes computed
// independently with Skyfield (tests/sats/make_expected.py) from the same saved CelesTrak stations group, for Miami (33130) and New York (10001) over 72 hours: the
// same passes, rise, highest point and set within 30 s, the highest elevation within 1 degree (3 for a pass over 80 degrees, where the elevation changes about a degree a second and the model samples every 10 s), and the same answer to "visible".
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const ORB = require('../src/model.js');
const sat = require('../assets/vendor/satellite.min.js');
const want = JSON.parse(readFileSync(new URL('./sats/expected.json', import.meta.url), 'utf-8'));

for (const [id, S] of Object.entries(want.sats)) {
  for (const [zip, P] of Object.entries(S.places)) {
    test(`${S.name} passes over ${zip} match Skyfield`, () => {
      const got = ORB.issPasses(sat, S.tle, P.lat, P.lon, Date.parse(want.from), want.hours);
      assert.equal(got.length, P.passes.length, 'number of passes');
      P.passes.forEach((w, i) => {
        const g = got[i], s = (iso) => Date.parse(iso);
        assert.ok(Math.abs(g.start - s(w.rise)) <= 30e3, `${zip} pass ${i} rise ${new Date(g.start).toISOString()} vs ${w.rise}`);
        assert.ok(Math.abs(g.end - s(w.set)) <= 30e3, `${zip} pass ${i} set`);
        assert.ok(Math.abs(g.tmax - s(w.max_t)) <= 30e3, `${zip} pass ${i} highest point`);
        assert.ok(Math.abs(g.max - w.max) <= (w.max >= 80 ? 3 : 1), `${zip} pass ${i} highest ${g.max.toFixed(1)} vs ${w.max}`);
        if (w.max >= 11) assert.equal(g.vis, w.vis, `${zip} pass ${i} visible`);   // a pass that only just clears 10 degrees lasts under a minute, so whether it counts is a sampling coin toss
      });
    });
  }
}

test('both objects have visible passes somewhere in the window', () => {
  for (const [id, S] of Object.entries(want.sats)) {
    const n = Object.values(S.places).reduce((a, P) => a + P.passes.filter((p) => p.vis).length, 0);
    assert.ok(n > 0, S.name);
  }
});
