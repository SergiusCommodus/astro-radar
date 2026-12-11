// scripts/sightings_review.mjs: the sightings set against Look Up, with the site's own model.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { rowsOf, review, table } from '../scripts/sightings_review.mjs';

const feed = { launches: [{ id: 'a1', mis: 'Starlink 6-1', v: 'F9', az: 90, utc: '2026-12-20T03:00:00Z', st: 'go', pad: { lat: 28.56, lon: -80.58 } }, { id: 'a2', mis: 'No inputs', utc: '2026-12-21T03:00:00Z' }] };
const zips = new Map([['32801', { lat: 28.54, lon: -81.38, city: 'Orlando, FL' }], ['90001', { lat: 33.97, lon: -118.25, city: 'Los Angeles, CA' }]]);

test('rows come from plain rows or wrangler json, and junk is dropped', () => {
  const r = { launch: 'a1', zip: '32801', seen: 'dot,plume', day: '2026-12-21' };
  assert.deepEqual(rowsOf([r]), [r]);
  assert.deepEqual(rowsOf([{ results: [r] }]), [r]);
  assert.deepEqual(rowsOf([{ launch: 'a1', zip: 'Miami', seen: 'dot' }, null, 5]), []);
  assert.deepEqual(rowsOf({}), []);
});

test('each sighting gets the model\'s verdict; a launch with no inputs is said so, not guessed', () => {
  const res = review([{ launch: 'a1', zip: '32801', seen: 'plume', day: 'd' }, { launch: 'a1', zip: '90001', seen: 'dot', day: 'd' }, { launch: 'a2', zip: '32801', seen: 'dot', day: 'd' }, { launch: 'zz', zip: '32801', seen: 'dot', day: 'd' }, { launch: 'a1', zip: '99999', seen: 'dot', day: 'd' }], feed, zips);
  assert.ok(res[0].level && res[1].level);
  assert.equal(res[1].level, 'Below horizon', 'Los Angeles cannot see a Florida launch');
  assert.match(res[2].why, /no inputs/); assert.match(res[3].why, /not in the feed/); assert.match(res[4].why, /ZIP/);
  const t = table(res);
  assert.match(t, /5 sightings, 2 checked against the model, 1 where the person saw it and Look Up said Unlikely or Below horizon/);
});
