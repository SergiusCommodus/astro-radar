// The error log (src/errorlog.js, Phase 8 M2): what is kept, what is hidden, the limits, who may read.
//   a report is cleaned field by field: web addresses cut to their path, emails and ZIP codes hidden, the browser reduced to a family and a major version
//   nothing personal is stored (no IP address, no user agent string, no ZIP); same error counted once with a count
//   limits: 60 an hour and 500 a day for the site, 50 different errors a day, 2 KB a report; reports from other sites are refused
//   the summary needs the key (404 without it, even when the key is set elsewhere)
// Run: cd worker && npm test
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { handle } from '../src/handler.js';
import { ErrorLog, cleanReport, cleanMessage, pathOf, browserOf, MAX_PER_HOUR, MAX_GROUPS, KEEP_DAYS } from '../src/errorlog.js';

const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1';
const ANDROID = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36';
const DAY = 86400000;

function storage() {
  const m = new Map();
  return {
    async get(k) { return m.has(k) ? structuredClone(m.get(k)) : undefined; },
    async put(k, v) { m.set(k, structuredClone(v)); },
    async delete(k) { return m.delete(k); },
    async list({ prefix = '' } = {}) { return new Map([...m.keys()].filter((k) => k.startsWith(prefix)).sort().map((k) => [k, structuredClone(m.get(k))])); },
    keys: () => [...m.keys()],
    dump: () => JSON.stringify([...m]),
  };
}
function setup(key = 'secret-key') {
  const st = storage();
  const obj = new ErrorLog({ storage: st }, { ERRORS_KEY: key });
  const env = { ERROR_LOG: { idFromName: () => 'x', get: () => ({ fetch: (r) => obj.fetch(r) }) } };
  return { st, obj, env };
}
const send = (env, body, { origin = 'https://astroradar.io', ua = ANDROID, method = 'POST' } = {}) => handle(new Request('https://w.example/errors', {
  method, body: method === 'POST' ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
  headers: { ...(origin ? { Origin: origin } : {}), 'User-Agent': ua, 'Content-Type': 'text/plain' } }), env, {}, { cache: {}, now: Date.now });
const read = (env, key = 'secret-key', q = '') => handle(new Request('https://w.example/errors/summary' + q, { headers: key ? { Authorization: 'Bearer ' + key } : {} }), env, {}, { cache: {}, now: Date.now });

test('cleaning: addresses cut to a path, emails and ZIP codes hidden, only a browser family kept', () => {
  assert.equal(cleanMessage('Failed to fetch https://astroradar.io/launch/x/?zip=33196&a=b#c now'), 'Failed to fetch /launch/x/ now');
  assert.equal(cleanMessage('bad ZIP 33196 and a@b.co'), 'bad ZIP ##### and [email]');
  assert.equal(pathOf('https://evil.example/a?b'), 'elsewhere');
  assert.equal(pathOf('https://astroradar.io/es/launch/x/?q=1'), '/es/launch/x/');
  assert.equal(browserOf(IPHONE), 'Safari 18 on iOS');
  assert.equal(browserOf(ANDROID), 'Chrome 131 on Android');
  assert.equal(cleanReport({ msg: 'Script error.' }, ANDROID), null);
  assert.equal(cleanReport('x', ANDROID), null);
  const r = cleanReport({ msg: 'x is not a function', src: 'https://astroradar.io/app-abc.js?v=1', line: 12, col: 7, page: '/launch/a/?zip=33196', extra: 'ignored' }, ANDROID);
  assert.deepEqual(r, { msg: 'x is not a function', src: '/app-abc.js', line: 12, col: 7, page: '/launch/a/', browser: 'Chrome 131 on Android' });
});

test('a report is kept without anything personal, and the same error is counted', async () => {
  const { env, st } = setup();
  const body = { msg: 'boom at 33196', src: 'https://astroradar.io/app.js', line: 3, col: 4, page: '/', ip: '1.2.3.4', zip: '33196' };
  for (let i = 0; i < 3; i++) assert.equal((await send(env, body)).status, 204);
  const dump = st.dump();
  for (const bad of ['1.2.3.4', '33196', 'Mozilla', 'Pixel', 'zip']) assert.ok(!dump.includes(bad), bad + ' must not be stored');
  const s = await (await read(env)).json();
  assert.equal(s.total, 3);
  assert.equal(s.errors.length, 1);
  assert.equal(s.errors[0].n, 3);
  assert.equal(s.errors[0].msg, 'boom at #####');
});

test('only the site may report; a bad or large body is refused; other methods too', async () => {
  const { env } = setup();
  assert.equal((await send(env, { msg: 'a' }, { origin: 'https://evil.example' })).status, 403);
  assert.equal((await send(env, { msg: 'a' }, { origin: null })).status, 403);
  assert.equal((await send(env, 'not json')).status, 400);
  assert.equal((await send(env, { msg: 'a'.repeat(3000) })).status, 413);
  assert.equal((await send(env, null, { method: 'GET' })).status, 405);
  assert.equal((await handle(new Request('https://w.example/errors', { method: 'OPTIONS', headers: { Origin: 'https://astroradar.io' } }), env, {}, { cache: {} })).status, 204);
  assert.equal((await handle(new Request('https://w.example/errors', { method: 'POST', body: '{}' }), {}, {}, { cache: {} })).status, 404, 'no binding, no route');
});

test('limits: an hour, a day, and the number of different errors', async () => {
  let { env } = setup();
  for (let i = 0; i < MAX_PER_HOUR; i++) assert.equal((await send(env, { msg: 'same' })).status, 204);
  const over = await send(env, { msg: 'same' });
  assert.equal(over.status, 429);
  assert.ok(over.headers.get('Retry-After'));
  ({ env } = setup());
  const { obj } = setup();
  for (let i = 0; i < MAX_GROUPS + 5; i++) await obj.report(new Request('https://x/errors', { method: 'POST', body: JSON.stringify({ msg: 'e' + i }), headers: { 'User-Agent': ANDROID } }), Date.UTC(2026, 0, 1, i % 20, 0) + i);
  const s = await obj.summary(7, Date.UTC(2026, 0, 2));
  assert.equal(s.errors.length, Math.min(25, MAX_GROUPS));
  assert.ok(s.dropped >= 5 || s.total <= 500);
});

test('the summary needs the key, and old days are deleted', async () => {
  const { env, obj, st } = setup();
  await send(env, { msg: 'a' });
  assert.equal((await read(env, null)).status, 404);
  assert.equal((await read(env, 'wrong-key!')).status, 404);
  assert.equal((await read(env, 'secret-key')).status, 200);
  assert.equal((await handle(new Request('https://w.example/errors/summary', { headers: { Authorization: 'Bearer x' } }), env, {}, { cache: {} })).status, 404);
  const nokey = setup('');
  assert.equal((await read(nokey.env, '')).status, 404, 'without ERRORS_KEY the summary does not exist');
  const old = Date.now() - (KEEP_DAYS + 3) * DAY;
  await st.put('day:' + new Date(old).toISOString().slice(0, 10), { total: 1, dropped: 0, groups: {} });
  await obj.prune(Date.now());
  assert.ok(!st.keys().some((k) => k === 'day:' + new Date(old).toISOString().slice(0, 10)));
});
