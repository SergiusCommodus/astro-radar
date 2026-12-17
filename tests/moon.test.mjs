// The Moon now (Phase 18 D3): src/moon.js against the US Naval Observatory's own rise, set and phase for 40 days (tests/moon/usno_ref.json,
// 20 dates of 2027 at Miami and Denver, fetched from its rstt/oneday service with tz=0 on 16 December 2026). node --test tests/moon.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const MOON = require('../src/moon.js');
const ref = JSON.parse(readFileSync(new URL('./moon/usno_ref.json', import.meta.url), 'utf8'));
const TOL = 5;   // minutes: a few arcminutes of Moon position move a rise by two or three minutes

const ms = (date, hhmm) => Date.parse(`${date}T${hhmm}:00Z`);
const PHASES = { 'New Moon': ['New Moon'], 'Full Moon': ['Full Moon'], 'First Quarter': ['First quarter'], 'Last Quarter': ['Last quarter'],
  'Waxing Crescent': ['Waxing crescent', 'New Moon', 'First quarter'], 'Waxing Gibbous': ['Waxing gibbous', 'First quarter', 'Full Moon'],
  'Waning Gibbous': ['Waning gibbous', 'Full Moon', 'Last quarter'], 'Waning Crescent': ['Waning crescent', 'Last quarter', 'New Moon'] };

test('rise and set agree with the Naval Observatory within ' + TOL + ' minutes, and a day it lists none has none', () => {
  let n = 0, worst = 0;
  for (const d of ref.days) {
    const [lat, lon] = ref.places[d.place];
    const got = MOON.riseSet(Date.parse(d.date + 'T12:00:00Z'), lat, lon);
    for (const k of ['rise', 'set']) {
      const want = d.moon[k];
      if (want === null || want === undefined) { assert.equal(got[k], null, `${d.place} ${d.date}: the Naval Observatory lists no moon${k}, we gave one`); continue; }
      assert.ok(got[k] !== null, `${d.place} ${d.date}: no moon${k} found, wanted ${want}`);
      const diff = Math.abs(got[k] - ms(d.date, want)) / 6e4;
      worst = Math.max(worst, diff); n++;
      assert.ok(diff <= TOL, `${d.place} ${d.date} moon${k}: ${new Date(got[k]).toISOString().slice(11, 16)} against ${want} (${diff.toFixed(1)} min)`);
    }
  }
  console.log(`  ${n} rise and set times, worst ${worst.toFixed(1)} minutes`);
  assert.ok(n >= 60);
});

test('the share lit and the phase name agree with the Naval Observatory', () => {
  for (const d of ref.days) {
    // its fraction is for noon of the day asked (tz=0: 12 UT; 0 UT misses by up to 6 points, noon by under 1)
    const p = MOON.phase(Date.parse(d.date + 'T12:00:00Z'));
    const want = parseInt(d.fracillum, 10) / 100;
    assert.ok(Math.abs(p.lit - want) <= 0.03, `${d.place} ${d.date}: ${Math.round(p.lit * 100)}% lit against ${d.fracillum}`);
    const ok = PHASES[d.curphase] || [];
    assert.ok(ok.includes(p.name), `${d.place} ${d.date}: ${p.name} against ${d.curphase}`);
  }
});
