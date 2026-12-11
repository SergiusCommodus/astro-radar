// Daylight field cases (December 4, 2026; docs/VISIBILITY.md): a very large rocket in daylight against the Falcon 9 rule.
//  - George saw Artemis II (SLS, LC 39B, Apr 1 2026, liftoff 22:35:12 UTC, the sun about 15 degrees up) from Tampa, about 195 km away, in
//    broad daylight. News reports name Tampa, Gainesville, Jupiter, Cedar Key and Boca Raton too (tests/visibility.test.mjs, SRC3). SLS gets a
//    daylight reach of its own (ORB.VDAY), and Look Up says Maybe from Tampa: never more in daylight, because the evidence is one launch.
//  - CHORUS (Falcon 9, SLC 40, Dec 4 2026, 12:55 UTC, the sun about 11 degrees up in Miami) stays Unlikely from Miami 33196, for daylight:
//    no Falcon 9 or other heavy rocket has a documented daytime sighting past 150 km, so their daylight reach is unchanged.
// The launches are real, from Launch Library 2 through scripts/fetch_launches.py (tests/field/daylight_launches.json).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url), ORB = req('../src/model.js'), F = req('./field/daylight_launches.json').launches;
const TAMPA = { lat: 27.9475, lon: -82.4584 };   // downtown Tampa, ZIP 33602
const MIAMI = { lat: 25.66, lon: -80.44 };       // ZIP 33196 in the site's own table, as in tests/field_miami.test.mjs
function at(mis, o, over = {}) {
  const f = F.find((x) => x.mis.startsWith(mis)); assert.ok(f, mis);
  ORB.SITES[f.site] = { lat: f.pad.lat, lon: f.pad.lon };
  const L = { id: f.id, v: f.v, az: f.az, utc: f.utc, site: f.site, ...over }, v = ORB.visibility(L, ORB.track(L, 2), o.lat, o.lon);
  return { f, v, r: ORB.lookUp(v, null, ORB.dist(o.lat, o.lon, f.pad.lat, f.pad.lon)) };
}

test('the feed names SLS, so it flies its own profile', () => {
  const f = F.find((x) => x.mis === 'Artemis II');
  assert.equal(f.v, 'SLS');
  assert.ok(ORB.PROF.SLS && ORB.EVENTS.SLS, 'an SLS profile and timeline');
  const st = ORB.staging('SLS');
  assert.equal(st.srb, 129, 'solid boosters off at T+2:09 (NASA)');
  assert.equal(st.meco, 482, 'core stage cutoff at T+8:02 (NASA)');
});

test('Artemis II from Tampa (George, in broad daylight): Maybe, for daylight, never more', () => {
  const { f, v, r } = at('Artemis II', TAMPA);
  const km = ORB.dist(TAMPA.lat, TAMPA.lon, f.pad.lat, f.pad.lon), sun = ORB.sunEl(TAMPA.lat, TAMPA.lon, new Date(f.utc));
  assert.ok(km > 185 && km < 205, 'about 195 km from LC 39B (' + km.toFixed(0) + ')');
  assert.ok(sun > 10, 'broad daylight in Tampa (sun ' + sun.toFixed(1) + ' degrees)');
  assert.equal(r.level, 'Maybe', r.reason);
  assert.equal(r.limit, 'daylight');
  assert.match(r.reason, /^Daylight/);
  assert.match(r.reason, /faint and easy to miss/);
  assert.ok(v.visSec >= 30 && v.best.el >= 4, 'in view at least half a minute and 4 degrees up');
  assert.ok(v.best.range <= 260, 'inside the 260 km daylight reach');
});

test('with the generic profile and reach Artemis II from Tampa was Unlikely (what this change fixes)', () => {
  const save = ORB.VDAY.SLS;
  try {
    delete ORB.VDAY.SLS;
    const { r } = at('Artemis II', TAMPA, { v: 'GEN' });
    assert.equal(r.level, 'Unlikely');
  } finally { ORB.VDAY.SLS = save; }
});

test('CHORUS (Falcon 9, this morning) from Miami 33196 stays Unlikely, for daylight', () => {
  const { f, r } = at('CHORUS', MIAMI);
  assert.equal(f.v, 'F9');
  assert.ok(ORB.sunEl(MIAMI.lat, MIAMI.lon, new Date(f.utc)) > 5, 'daylight in Miami');
  assert.equal(r.level, 'Unlikely');
  assert.equal(r.limit, 'daylight');
  assert.match(r.reason, /^Daylight/);
  assert.equal(at('CHORUS', TAMPA).r.level, 'Unlikely', 'and from Tampa');
});

test('only SLS has a daylight reach past RANGE.day: Falcon 9, Falcon Heavy, Starship, New Glenn and the rest have no daytime evidence', () => {
  assert.deepEqual(Object.keys(ORB.VDAY), ['SLS']);
  assert.ok(ORB.RANGE.day * ORB.VDAY.SLS <= 260, 'no farther than the farthest reported sighting (Boca Raton, 256 km)');
});

test('SLS in daylight is never more than Maybe, from anywhere in Florida and Georgia, at any daytime liftoff', () => {
  const f = F.find((x) => x.mis === 'Artemis II');
  ORB.SITES[f.site] = { lat: f.pad.lat, lon: f.pad.lon };
  let day = 0;
  for (const hr of [13, 15, 17, 19, 21]) {
    const utc = '2026-04-01T' + String(hr).padStart(2, '0') + ':00:00Z';
    const L = { id: f.id, v: 'SLS', az: 90, utc, site: f.site }, trk = ORB.track(L, 2);
    for (let la = 24.6; la <= 31.6; la += 0.5) for (let lo = -85; lo <= -80; lo += 0.5) {
      const v = ORB.visibility(L, trk, la, lo);
      if (!v.best || v.best.sky !== 'day') continue;
      day++;
      const r = ORB.lookUp(v, null, ORB.dist(la, lo, f.pad.lat, f.pad.lon));
      assert.ok(['Below horizon', 'Unlikely', 'Maybe'].includes(r.level), `${utc} ${la},${lo}: ${r.level}`);
    }
  }
  assert.ok(day > 100, 'the sweep covered daylight views (' + day + ')');
});
