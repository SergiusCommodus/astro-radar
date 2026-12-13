// Sound on liftoff (Phase 5 M4): node --test tests/liftoffsound.test.mjs. The plan is the rumble when the sound would reach you (pad distance over
// 343 m/s after liftoff) only within 60 km, otherwise one soft tone at liftoff; it plays once, at most 4 s late.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
globalThis.ORB = require('../src/model.js');
const NM = require('../src/night.js');
const t0 = Date.parse('2026-12-12T03:00:00Z');
test('within 60 km: a rumble after the sound travel time', () => {
  const p = NM.soundPlan({ t0, padKm: 34.3 });
  assert.equal(p.kind, 'rumble'); assert.equal(p.at, t0 + 100000);
  assert.equal(NM.soundPlan({ t0, padKm: 60 }).kind, 'rumble');
});
test('farther than 60 km: a soft tone at liftoff, no rumble', () => {
  const p = NM.soundPlan({ t0, padKm: 60.1 }); assert.equal(p.kind, 'tone'); assert.equal(p.at, t0);
  assert.equal(NM.soundPlan({ t0, padKm: 900 }).kind, 'tone');
});
test('no plan without a place', () => { assert.equal(NM.soundPlan(null), null); assert.equal(NM.soundPlan({ t0 }), null); });
test('due once, only from its time to 4 s after', () => {
  const p = NM.soundPlan({ t0, padKm: 10 });
  assert.equal(NM.soundDue(p, p.at - 1, false), false);
  assert.equal(NM.soundDue(p, p.at, false), true);
  assert.equal(NM.soundDue(p, p.at + 4000, false), true);
  assert.equal(NM.soundDue(p, p.at + 4001, false), false, 'a late tap never plays a stale sound');
  assert.equal(NM.soundDue(p, p.at + 100, true), false, 'only once');
  assert.equal(NM.soundDue(null, p.at, false), false);
});
