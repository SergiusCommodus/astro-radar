// Launch night mode's rules (src/night.js, NM): the compass heading from iOS and Android events, the arrow's turn, Look now at the model's
// first visible second, the arrow following the rocket, a Starship case and a late liftoff. Real launches seen from Miami (ZIP 33196)
// from tests/field/miami_launches.json (the same as tests/field_miami.test.mjs). Run: node --test tests/night.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url), ORB = req('../src/model.js'), NM = req('../src/night.js'), F = req('./field/miami_launches.json').launches;
const MIAMI = { lat: 25.66, lon: -80.44 };
function launch(mis) {
  const f = F.find((x) => x.mis.startsWith(mis)); assert.ok(f, mis);
  ORB.SITES.nm = { lat: f.pad.lat, lon: f.pad.lon };
  return { f, LL: { id: f.id, v: f.v, az: f.az, utc: f.utc, site: 'nm' } };
}
const near = (a, b) => Math.abs(((a - b) % 360 + 540) % 360 - 180);

test('compass heading: iOS gives it directly, Android absolute alpha runs the other way, the screen turns it', () => {
  for (const h of [0, 90, 180, 270]) {
    assert.equal(NM.heading({ webkitCompassHeading: h }, 0), h, 'iOS ' + h);
    assert.equal(NM.heading({ absolute: true, alpha: (360 - h) % 360, beta: 5, gamma: 0 }, 0), h, 'Android flat ' + h);
  }
  assert.equal(NM.heading({ absolute: true, alpha: 0, beta: 0, gamma: 0 }, 90), 90, 'landscape: the top edge points 90 degrees round');
  assert.equal(NM.heading({ absolute: false, alpha: 30 }, 0), null, 'a relative alpha is not a compass');
  assert.equal(NM.heading({ webkitCompassHeading: -1 }, 0), null, 'iOS says -1 before the compass is calibrated');
  assert.equal(NM.heading(null, 0), null);
  // held up (beta near 90): the back of the phone faces north when alpha is 0
  assert.ok(near(NM.heading({ absolute: true, alpha: 0, beta: 90, gamma: 0 }, 0), 0) < 0.5);
  assert.ok(near(NM.heading({ absolute: true, alpha: 270, beta: 90, gamma: 0 }, 0), 90) < 0.5);
});

test('the arrow turns by the target less the heading, the short way, and points at north up with no compass', () => {
  assert.equal(NM.turn(67.5, null), 67.5);
  assert.equal(NM.turn(67.5, 0), 67.5);
  assert.equal(NM.turn(67.5, 90), -22.5);
  assert.equal(NM.turn(67.5, 180), -112.5);
  assert.equal(NM.turn(67.5, 270), 157.5);
  assert.equal(NM.turn(10, 350), 20);
  assert.equal(NM.turn(350, 10), -20);
});

test('Bandwagon 5 (Falcon 9, twilight) from 33196: Look now at the model\'s first visible second, the arrow within 2 degrees', () => {
  const { f, LL } = launch('Bandwagon 5');
  const p = NM.plan(LL, MIAMI.lat, MIAMI.lon, null, f.pad.lat, f.pad.lon);
  assert.ok(['Yes', 'Likely'].includes(p.r.level), p.r.level);
  // the model at one second steps, as night mode uses it, agrees with the Look Up verdict's own first second (two second steps) to 2 s
  const v2 = ORB.visibility(LL, ORB.track(LL, 2), MIAMI.lat, MIAMI.lon);
  assert.ok(p.v.first != null && Math.abs(p.v.first - v2.first) <= 2, p.v.first + ' vs ' + v2.first);
  const t0 = Date.parse(f.utc), first = p.v.first;
  assert.equal(NM.phase(p, t0 - 60000), 'before');
  assert.equal(NM.phase(p, t0 + (first - 1) * 1000), 'rising');
  assert.equal(NM.phase(p, t0 + first * 1000), 'look');
  assert.equal(NM.phase(p, t0 + (p.v.last + 1) * 1000), 'gone');
  // second by second, and between seconds, against the flight worked out at half second steps
  const fine = ORB.visibility(LL, ORB.track(LL, 0.5), MIAMI.lat, MIAMI.lon).samples;
  let worst = 0, n = 0;
  for (const x of fine) {
    if (x.t < first || x.t > p.v.last) continue;
    const a = NM.at(p.v, x.t);
    worst = Math.max(worst, near(a.az, x.az), Math.abs(a.el - x.el)); n++;
  }
  assert.ok(n > 60, n + ' half seconds in view');
  assert.ok(worst <= 2, 'worst ' + worst.toFixed(2) + ' degrees');
});

test('Starship Flight 15 from 33196: in view, the arrow to the west', () => {
  const { f, LL } = launch('Starlink Group 31-2');
  const p = NM.plan(LL, MIAMI.lat, MIAMI.lon, null, f.pad.lat, f.pad.lon);
  assert.ok(NM.OPEN_LEVELS.includes(p.r.level), p.r.level);
  const a = NM.at(p.v, p.v.first);
  assert.ok(a.az > 225 && a.az < 315, 'Starbase is west of Miami: ' + a.az.toFixed(1));
  assert.equal(p.r.sound, null, 'over 1,000 miles: no sound line');
});

test('a late liftoff retimes: Look now moves with the real liftoff, the flight relative to it unchanged', () => {
  const { f, LL } = launch('Starlink Group 31-2');
  const planned = { ...LL, utc: '2026-11-13T22:45:00Z' };
  const a = NM.plan(planned, MIAMI.lat, MIAMI.lon, null, f.pad.lat, f.pad.lon), b = NM.plan(LL, MIAMI.lat, MIAMI.lon, null, f.pad.lat, f.pad.lon);
  assert.equal(b.t0 - a.t0, 156000);
  // at the planned first visible second, the late rocket is still 156 seconds short of that point: not yet in view
  assert.ok(['before', 'rising'].includes(NM.phase(b, a.t0 + a.v.first * 1000)));
  assert.equal(NM.phase(b, b.t0 - 1000), 'before');
  assert.equal(NM.phase(b, b.t0 + b.v.first * 1000), 'look');
});

test('the countdown and the window', () => {
  assert.equal(NM.clock(724), '12:04');
  assert.equal(NM.clock(3725), '1:02:05');
  assert.equal(NM.clock(-42), 'T+ 0:42');
  assert.equal(NM.clock(0), 'T+ 0:00');
  const t0 = Date.parse('2026-12-01T12:00:00Z');
  assert.ok(NM.inWindow(t0, t0 - 30 * 60000));
  assert.ok(!NM.inWindow(t0, t0 - 31 * 60000));
  assert.ok(NM.inWindow(t0, t0 + 15 * 60000));
  assert.ok(!NM.inWindow(t0, t0 + 16 * 60000));
});

test('the sound delay is said only within 60 km', () => {
  const { f, LL } = launch('Bandwagon 5');
  const cocoa = NM.plan(LL, 28.39, -80.75, null, f.pad.lat, f.pad.lon);
  assert.ok(cocoa.padKm < 60 && cocoa.r.sound > 0, 'Cocoa: ' + cocoa.padKm.toFixed(1) + ' km');
  assert.equal(NM.plan(LL, MIAMI.lat, MIAMI.lon, null, f.pad.lat, f.pad.lon).r.sound, null);
});
