// POST /sightings (src/sightings.js): the opt in sighting from the I saw it form, with a fake D1 and a fake clock.
import { test, beforeEach } from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/handler.js';
import { check, _reset, PER_CALLER, PER_HOUR, MAX_BODY } from '../src/sightings.js';

function fakeD1() {
  const rows = [];
  return {
    rows,
    prepare(sql) {
      return {
        bind(...a) {
          return {
            first: async () => ({ n: rows.filter((r) => r.ts > a[0]).length }),
            run: async () => { if (!rows.some((r) => r.launch === a[0] && r.zip === a[1] && r.seen === a[2])) rows.push({ launch: a[0], zip: a[1], seen: a[2], day: a[3], ts: a[4] }); return {}; },
          };
        },
      };
    },
  };
}
const NOW = Date.parse('2026-12-11T12:00:00Z');
const post = (body, { origin = 'https://astroradar.io', ip = '1.2.3.4', raw } = {}, env) =>
  handle(new Request('https://w.example/sightings', { method: 'POST', headers: { Origin: origin, 'Content-Type': 'application/json', 'CF-Connecting-IP': ip }, body: raw ?? JSON.stringify(body) }), env, {}, { cache: {}, now: () => NOW });
const good = { launch: 'abc-123', zip: '33196', seen: ['plume', 'dot'] };
beforeEach(() => _reset());

test('a good sighting is stored with only the launch, ZIP, what was seen and the day', async () => {
  const db = fakeD1(), r = await post(good, {}, { SIGHTINGS: db });
  assert.equal(r.status, 200);
  assert.deepEqual(db.rows, [{ launch: 'abc-123', zip: '33196', seen: 'dot,plume', day: '2026-12-11', ts: NOW }]);
  assert.equal(r.headers.get('Access-Control-Allow-Origin'), 'https://astroradar.io');
});

test('nothing else rides along: extra fields (a note, a name) are never stored', async () => {
  const db = fakeD1();
  await post({ ...good, note: 'my secret', name: 'x', ip: '9.9.9.9' }, {}, { SIGHTINGS: db });
  assert.deepEqual(Object.keys(db.rows[0]).sort(), ['day', 'launch', 'seen', 'ts', 'zip']);
  assert.doesNotMatch(JSON.stringify(db.rows), /secret|1\.2\.3\.4|9\.9\.9\.9/);
});

test('the same sighting twice is one row', async () => {
  const db = fakeD1();
  await post(good, {}, { SIGHTINGS: db }); await post({ ...good, seen: ['dot', 'plume'] }, {}, { SIGHTINGS: db });
  assert.equal(db.rows.length, 1);
});

test('validation: bad launch id, ZIP, things seen, a town, an empty list, a duplicate, a non object', async () => {
  for (const b of [{ ...good, launch: 'a b' }, { ...good, launch: '' }, { ...good, zip: 'Miami' }, { ...good, zip: '3319' }, { ...good, seen: [] }, { ...good, seen: ['plume', 'plume'] },
    { ...good, seen: ['ufo'] }, { ...good, seen: 'plume' }, { launch: 'x' }, [1], 'text']) {
    _reset(); const db = fakeD1(), r = await post(b, {}, { SIGHTINGS: db });
    assert.equal(r.status, 400, JSON.stringify(b)); assert.equal(db.rows.length, 0);
  }
  assert.equal((await post(null, { raw: '{not json' }, { SIGHTINGS: fakeD1() })).status, 400);
  assert.equal((await post(null, { raw: JSON.stringify({ ...good, launch: 'a'.repeat(600) }) }, { SIGHTINGS: fakeD1() })).status, 413);
  assert.ok(MAX_BODY <= 1024);
});

test('only the site and localhost may send; no D1 binding is a 503; other methods are refused', async () => {
  assert.equal((await post(good, { origin: 'https://evil.example' }, { SIGHTINGS: fakeD1() })).status, 403);
  assert.equal((await post(good, { origin: 'http://127.0.0.1:8000' }, { SIGHTINGS: fakeD1() })).status, 200);
  assert.equal((await post(good, {}, {})).status, 503);
  const g = await handle(new Request('https://w.example/sightings', { method: 'GET', headers: { Origin: 'https://astroradar.io' } }), { SIGHTINGS: fakeD1() }, {}, { cache: {}, now: () => NOW });
  assert.equal(g.status, 405);
  const o = await handle(new Request('https://w.example/sightings', { method: 'OPTIONS', headers: { Origin: 'https://astroradar.io' } }), {}, {}, { cache: {}, now: () => NOW });
  assert.equal(o.status, 204); assert.match(o.headers.get('Access-Control-Allow-Methods'), /POST/);
});

test('one caller is limited, another is not; the hourly cap stops a flood', async () => {
  const db = fakeD1();
  for (let i = 0; i < PER_CALLER; i++) assert.equal((await post({ ...good, zip: String(10000 + i) }, { ip: '5.5.5.5' }, { SIGHTINGS: db })).status, 200);
  assert.equal((await post({ ...good, zip: '20000' }, { ip: '5.5.5.5' }, { SIGHTINGS: db })).status, 429);
  assert.equal((await post({ ...good, zip: '20001' }, { ip: '6.6.6.6' }, { SIGHTINGS: db })).status, 200);
  _reset();
  const full = fakeD1(); for (let i = 0; i < PER_HOUR; i++) full.rows.push({ launch: 'x', zip: '00000', seen: 'dot', day: 'd', ts: NOW - 1000 });
  assert.equal((await post(good, {}, { SIGHTINGS: full })).status, 429);
});

test('check() is exact', () => {
  assert.deepEqual(check(good), { launch: 'abc-123', zip: '33196', seen: 'dot,plume' });
  assert.equal(check({ ...good, zip: 33196 }), null);
});
