// ORB.flightMap (the flight path map, Phase 3 M1): an SVG string of the modeled ground track over NASA's Blue Marble with the pad, the part the
// visitor can see and their spot. Shapes only (no text, no inline style, no literal colors), the same track and visibility the verdict uses.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const ORB = createRequire(import.meta.url)('../src/model.js');

const L = { id: 'x', v: 'F9', az: 95, utc: '2026-12-20T03:00:00Z', st: 'go', site: Object.keys(ORB.SITES)[0] };
const pad = ORB.SITES[L.site];
const trk = ORB.track(L, 2);
const obs = { lat: pad.lat + 0.4, lon: pad.lon - 1.5 };

test('shapes only: no text, style, script or literal color', () => {
  const v = ORB.visibility(L, trk, obs.lat, obs.lon), svg = ORB.flightMap(L, trk, v, obs);
  assert.match(svg, /^<svg class="fmap" viewBox="0 0 320 180"/);
  assert.doesNotMatch(svg, /<text|style=|<script|#[0-9a-f]{3,6}\b|onload|href="http/i);
  assert.match(svg, /<image href="\/live\/world-960\.webp"/);
});

test('the pad ring and the visitor dot are inside the picture, and the visible part is drawn only when the model sees it', () => {
  const v = ORB.visibility(L, trk, obs.lat, obs.lon), svg = ORB.flightMap(L, trk, v, obs);
  for (const m of svg.matchAll(/<circle cx="(-?[\d.]+)" cy="(-?[\d.]+)"/g)) { assert.ok(+m[1] >= 0 && +m[1] <= 320 && +m[2] >= 0 && +m[2] <= 180, m[0]); }
  assert.ok(svg.includes('class="fm-o"'), 'the visitor dot');
  assert.equal(/class="fm-v"|class="fm-d"/.test(svg), !!v.best, 'the bright part only where the verdict has a view');
  const far = { lat: -60, lon: 100 }, v2 = ORB.visibility(L, trk, far.lat, far.lon);
  assert.equal(v2.best, null);
  assert.doesNotMatch(ORB.flightMap(L, trk, v2, far), /class="fm-v"|class="fm-d"/);
});

test('with no visitor the map still shows the path and the pad; and the same input gives the same picture', () => {
  const v = ORB.visibility(L, trk, obs.lat, obs.lon);
  const a = ORB.flightMap(L, trk, v, null);
  assert.doesNotMatch(a, /fm-o/);
  assert.match(a, /<polyline/);
  assert.equal(a, ORB.flightMap(L, trk, v, null));
});

test('the bright part follows the visible seconds: every bright point is a sample the model marks visible', () => {
  const v = ORB.visibility(L, trk, obs.lat, obs.lon);
  const n = v.samples.filter((s) => s.vis).length, svg = ORB.flightMap(L, trk, v, obs);
  const m = /<polyline points="([^"]+)" class="fm-v"/.exec(svg);
  if (n > 1) { assert.ok(m); assert.ok(m[1].split(' ').length <= n); } else assert.ok(!m || m[1].split(' ').length <= 1 + n);
});
