// Launch alerts (src/alerts.js, src/alertstate.js, src/push.js) with a fake clock, fake storage, a fake push service that decrypts what
// it gets as a browser would, a fake NWS and a fake Resend:
//   a scrub, a slip, a move earlier, a hold and a liftoff are sent in the same minute the Worker sees them (the cron's tick)
//   a reminder is never sent after liftoff, not even when the push service fails until then, and its TTL ends at liftoff
//   Go outside fires only for Yes or Likely with under 50% cloud: Bandwagon 5 (Falcon 9, twilight) from 33196 yes; cloudy, daytime,
//   no ZIP or no forecast, no
//   unsubscribe: the mail client's one click POST deletes the record; a GET (a link scanner) changes nothing; push DELETE and 410 too
// Run: cd worker && npm test
import { test, beforeEach } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { handle, tick } from '../src/handler.js';
import { AlertState, MAX_SENDS } from '../src/alertstate.js';
import { encrypt, decrypt, b64u, unb64u, vapidHeader } from '../src/push.js';
import { changes, snapshot, due } from '../src/alerts.js';

const root = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const FIELD = JSON.parse(readFileSync(join(root, 'tests/field/miami_launches.json'), 'utf-8')).launches;
const MIAMI = { zip: '33196', lat: 25.6615, lon: -80.441 };
const realNow = Date.now, realFetch = globalThis.fetch;
const MIN = 60000, HOUR = 3600000;

let clock, env, alertObj, feedNow, sent, mails, nwsCloud, pushStatus, alarms, browsers;

function storage() {
  const m = new Map();
  return {
    async get(k) { return m.has(k) ? structuredClone(m.get(k)) : undefined; },
    async put(k, v) { m.set(k, structuredClone(v)); },
    async delete(k) { return m.delete(k); },
    async list({ prefix = '', limit } = {}) {
      const keys = [...m.keys()].filter((k) => k.startsWith(prefix)).sort().slice(0, limit || Infinity);
      return new Map(keys.map((k) => [k, structuredClone(m.get(k))]));
    },
    async setAlarm(t) { alarms.push(t); },
    keys: () => [...m.keys()],
  };
}

// a browser: its own push keys, so the test reads each message the way the browser would
async function browser(name) {
  const keys = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const auth = crypto.getRandomValues(new Uint8Array(16));
  const b = { name, keys, auth, endpoint: 'https://push.test/' + name, got: [],
    sub: { endpoint: 'https://push.test/' + name, keys: { p256dh: b64u(new Uint8Array(await crypto.subtle.exportKey('raw', keys.publicKey))), auth: b64u(auth) } } };
  browsers[b.endpoint] = b;
  return b;
}

async function vapid() {
  const k = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
  const jwk = await crypto.subtle.exportKey('jwk', k.privateKey);
  return { VAPID_PUBLIC: b64u(new Uint8Array(await crypto.subtle.exportKey('raw', k.publicKey))), VAPID_PRIVATE: jwk.d, pub: k.publicKey };
}
const KEYS = await vapid();

function installFetch() {
  globalThis.fetch = async (url, init = {}) => {
    const u = new URL(String(url));
    if (u.host === 'push.test') {
      const b = browsers[u.origin + u.pathname];
      const st = typeof pushStatus === 'function' ? pushStatus(b) : pushStatus;
      const rec = { at: clock, headers: init.headers, status: st };
      if (st >= 200 && st < 300) rec.msg = JSON.parse(await decrypt(new Uint8Array(init.body), b.keys, b.auth));
      b.got.push(rec);
      sent.push({ to: b.name, ...rec });
      return new Response(null, { status: st });
    }
    if (u.host === 'api.weather.gov') {
      if (nwsCloud === 'down') return new Response('', { status: 500 });
      if (u.pathname.startsWith('/points/')) return Response.json({ properties: { forecastGridData: 'https://api.weather.gov/gridpoints/MFL/1,1' } });
      const t = new Date(Math.floor(clock / HOUR) * HOUR - 6 * HOUR).toISOString();
      return Response.json({ properties: { skyCover: { values: [{ validTime: t + '/PT24H', value: nwsCloud }] } } });
    }
    if (u.host === 'api.resend.com') {
      mails.push({ at: clock, body: JSON.parse(init.body), auth: init.headers.Authorization });
      return Response.json({ id: 'm' + mails.length });
    }
    throw new Error('unexpected fetch ' + url);
  };
}

function makeEnv(extra = {}) {
  const st = storage();
  const e = { VAPID_PUBLIC: KEYS.VAPID_PUBLIC, VAPID_PRIVATE: KEYS.VAPID_PRIVATE, PUSH_TEST_HOSTS: 'push.test',
    RESEND_KEY: 're_test', MAIL_FROM: 'Astro Radar <alerts@example.com>', MAIL_POSTAL: '1 Test Way, Miami FL 33196',
    ALERTS_ORIGIN: 'https://alerts.example', ...extra };
  alertObj = new AlertState({ storage: st }, e);
  e.ALERT_STATE = { idFromName: () => 'alerts', get: () => ({ fetch: (url, init) => alertObj.fetch(url instanceof Request ? url : new Request(url, init)) }) };
  e.FEED_STATE = { idFromName: () => 'feed', get: () => ({ fetch: async () => Response.json({ feed: feedNow(), source: 'upstream', status: 'fresh' }) }) };
  e.store = st;
  return e;
}

async function call(path, { method = 'GET', body, headers = {}, origin = 'https://astroradar.io', form } = {}) {
  const h = { ...(origin ? { Origin: origin } : {}), ...headers };
  let b;
  if (form) { b = new URLSearchParams(form).toString(); h['Content-Type'] = 'application/x-www-form-urlencoded'; }
  else if (body !== undefined) { b = JSON.stringify(body); h['Content-Type'] = 'application/json'; }
  return handle(new Request('https://alerts.example' + path, { method, headers: h, body: b }), env, { waitUntil() {} }, { now: () => clock, cache: { match: async () => undefined, put: async () => {} } });
}

// a launch in the feed format
function L(o = {}) {
  return { id: 'aaa111', prov: 'spacex', v: 'F9', veh: 'Falcon 9', mis: 'Transporter 99', site: 'pad80', az: 45, st: 'go', tz: 'America/New_York',
    pad: { n: 'Space Launch Complex 40', full: 'Space Launch Complex 40, Cape Canaveral SFS, FL, USA', lat: 28.5619, lon: -80.5774, st: 'FL' },
    utc: new Date(clock + 3 * HOUR).toISOString().replace(/\.\d+Z$/, 'Z'), ...o };
}
const feed = (launches, recent = []) => ({ generated: new Date(clock).toISOString(), launches, recent });
const iso = (t) => new Date(t).toISOString().replace(/\.\d+Z$/, 'Z');

// the tests below were written when every kind was on and every launch counted: they ask for that explicitly (the new defaults have their own tests)
const OLD = { d1: true, h1: true, m10: false, move: true, lift: true, go: true };
async function follow(b, prefs) {
  const res = await call('/alerts/push', { method: 'POST', body: { sub: b.sub, tz: 'America/New_York', scope: 'all', ...prefs, types: { ...OLD, ...(prefs.types || {}) } } });
  assert.equal(res.status, 200, await res.clone().text());
  return (await res.json()).token;
}

beforeEach(() => {
  clock = Date.parse('2026-12-02T15:00:00Z');
  Date.now = () => clock;
  sent = []; mails = []; alarms = []; browsers = {};
  nwsCloud = 10; pushStatus = 201;
  installFetch();
  env = makeEnv();
});
test.after(() => { Date.now = realNow; globalThis.fetch = realFetch; });

test('push encryption: what the Worker sends, a browser decrypts (RFC 8291), and the VAPID JWT verifies with the public key', async () => {
  const b = await browser('x');
  const msg = await encrypt({ hello: 'world' }, b.sub.keys.p256dh, b.sub.keys.auth);
  assert.equal(msg[20], 65, 'the server key is in the header');
  assert.equal(new DataView(msg.buffer).getUint32(16), 4096);
  assert.deepEqual(JSON.parse(await decrypt(msg, b.keys, b.auth)), { hello: 'world' });
  const h = await vapidHeader('https://web.push.apple.com/abc', KEYS, clock);
  const [, jwt, k] = /^vapid t=([^,]+), k=(.+)$/.exec(h);
  assert.equal(k, KEYS.VAPID_PUBLIC);
  const [hd, cl, sig] = jwt.split('.');
  const claims = JSON.parse(new TextDecoder().decode(unb64u(cl)));
  assert.equal(claims.aud, 'https://web.push.apple.com');
  assert.ok(claims.exp - clock / 1000 <= 86400, 'Apple refuses an exp more than a day ahead');
  assert.match(claims.sub, /^(mailto:|https:\/\/)/);
  assert.ok(await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, KEYS.pub, unb64u(sig), new TextEncoder().encode(hd + '.' + cl)));
});

test('subscribing: only from the site, only to a real push service, only with something to follow; config says what is on', async () => {
  const b = await browser('a');
  assert.equal((await call('/alerts/push', { method: 'POST', body: { sub: b.sub, follows: { l: ['aaa111'] } }, origin: 'https://evil.example' })).status, 403);
  assert.equal((await call('/alerts/push', { method: 'POST', body: { sub: { ...b.sub, endpoint: 'https://169.254.169.254/x' }, follows: { l: ['aaa111'] } } })).status, 400);
  assert.equal((await call('/alerts/push', { method: 'POST', body: { sub: b.sub, follows: {} } })).status, 400);
  // Phase 17 C1: keys that are not a 65 byte point and a 16 byte secret are refused (they could never be encrypted to and would stay as junk)
  for (const keys of [{ p256dh: 'x', auth: 'y' }, { p256dh: b.sub.keys.p256dh, auth: 'AAAA' }, { p256dh: 'A'.repeat(5000), auth: b.sub.keys.auth }, { p256dh: b.sub.keys.p256dh }])
    assert.equal((await call('/alerts/push', { method: 'POST', body: { sub: { ...b.sub, keys }, follows: { l: ['aaa111'] } } })).status, 400, JSON.stringify(keys).slice(0, 40));
  assert.equal((await call('/alerts/feed', { method: 'POST', body: { feed: feed([]) } })).status, 404, 'the cron path is not public');
  const cfg = await (await call('/alerts/config')).json();
  assert.deepEqual(cfg, { push: true, key: KEYS.VAPID_PUBLIC, email: true });
  const tok = await follow(b, { follows: { l: ['aaa111', '<bad>'], p: ['pad80'], v: ['spacex'] }, types: { go: true }, zip: { zip: '33196', lat: 25.66151, lon: -80.44 } });
  const me = await (await call('/alerts/me', { headers: { Authorization: 'Bearer ' + tok } })).json();
  assert.deepEqual(me.follows, { l: ['aaa111'], p: ['pad80'], v: ['spacex'], r: [] });
  assert.equal(me.zip, '33196');
  assert.equal((await call('/alerts/me', { headers: { Authorization: 'Bearer ' + tok.replace(/.$/, 'x') } })).status, 404);
  // the same browser again replaces its record rather than adding one
  await follow(b, { follows: { l: ['aaa111'] } });
  assert.equal(env.store.keys().filter((k) => k.startsWith('sub:')).length, 1);
});

test('the weekly count: two numbers behind STATS_KEY, a 404 without it, nothing about anyone', async () => {
  const b = await browser('a');
  await follow(b, { follows: { l: ['aaa111'] }, zip: { zip: '33196', lat: 25.66151, lon: -80.44 } });
  assert.equal((await call('/alerts/count', { headers: { Authorization: 'Bearer s3cret' } })).status, 404, 'no key set: the path does not exist');
  env = Object.assign(env, { STATS_KEY: 's3cret' });
  for (const h of [{}, { Authorization: 'Bearer s3cre' }, { Authorization: 'Bearer s3cret!' }, { Authorization: 'Bearer S3CRET' }, { Authorization: 's3cret' },
    { Authorization: 'Bearer ' }, { Authorization: 'Basic s3cret' }])
    assert.equal((await call('/alerts/count', { headers: h })).status, 404, JSON.stringify(h));
  assert.equal((await call('/alerts/count', { method: 'POST', headers: { Authorization: 'Bearer s3cret' }, body: {} })).status, 404);
  const r = await call('/alerts/count', { headers: { Authorization: 'Bearer s3cret' } });
  assert.equal(r.status, 200);
  assert.equal(r.headers.get('Cache-Control'), 'no-store');
  const j = await r.json();
  assert.deepEqual(Object.keys(j).sort(), ['at', 'email', 'push']);
  assert.equal(j.push, 1);
  assert.equal(j.email, 0);
  assert.equal((await call('/alerts/status')).status, 404, 'the full status stays private');
  assert.equal((await call('/alerts/count', { headers: { Authorization: 'bearer  s3cret ' } })).status, 200, 'the scheme in any case, spaces allowed');
  assert.equal(r.headers.get('Access-Control-Allow-Origin'), null, 'no browser on another site can read it');
  const broken = Object.assign({}, env, { ALERT_STATE: { idFromName: () => 'x', get: () => ({ fetch: async () => new Response('{"error":"bad request"}', { status: 400 }) }) } });
  const save = env; env = broken;
  const f = await call('/alerts/count', { headers: { Authorization: 'Bearer s3cret' } });
  env = save;
  assert.equal(f.status, 503, 'a failure is never a count of zero');
});

test('a scrub, a slip later, a move earlier, a hold and a liftoff are each sent in the same minute the Worker sees them', async () => {
  const b = await browser('fan');
  await follow(b, { follows: { l: ['aaa111'] } });
  let list = [L()];
  feedNow = () => feed(list);
  await tick(env); // first copy: nothing to compare
  assert.equal(sent.length, 0);
  const steps = [
    ['later', (x) => ({ ...x, utc: iso(Date.parse(x.utc) + 12 * MIN) }), /moved later/, /12 min later/],
    ['earlier', (x) => ({ ...x, utc: iso(Date.parse(x.utc) - 30 * MIN) }), /moved earlier/, /30 min earlier/],
    ['hold', (x) => ({ ...x, st: 'hold' }), /on hold/, /holding/],
    ['scrub', (x) => ({ ...x, utc: iso(Date.parse(x.utc) + 24 * HOUR) }), /scrubbed/, /New target: Thu, Dec 3/],
  ];
  for (const [k, change, title, body] of steps) {
    clock += 11 * MIN; // past the 10 minute window in which a second change replaces the first message (it has its own test)
    list = [change(list[0])];
    const seen = clock;
    await tick(env);
    const got = sent.filter((s) => s.at >= seen);
    assert.equal(got.length, 1, k);
    assert.ok(got[0].at - seen < 2 * MIN, k + ' sent within 2 minutes of the Worker seeing it');
    assert.match(got[0].msg.notification.title, title, k);
    assert.match(got[0].msg.notification.body, body, k);
    assert.equal(got[0].msg.web_push, 8030, 'Declarative Web Push');
    assert.equal(got[0].msg.notification.navigate, 'https://astroradar.io/launch/aaa111/');
    assert.equal(got[0].headers.Urgency, 'high');
    assert.equal(got[0].headers.Topic, 'launch-aaa111');
    await tick(env); // the same copy again: nothing new
    assert.equal(sent.filter((s) => s.at >= seen).length, 1, k + ' once');
  }
  // liftoff: the status turns to in flight at the launch time
  clock = Date.parse(list[0].utc) + 30 * 1000;
  list = [{ ...list[0], st: 'flight' }];
  const seen = clock;
  await tick(env);
  const lift = sent.filter((s) => s.at >= seen);
  assert.equal(lift.length, 1);
  assert.match(lift[0].msg.notification.title, /lifted off/);
});

test('liftoff seen as the launch leaving the list for the flown ones, with its result; a pad follow finds it', async () => {
  const b = await browser('pad');
  await follow(b, { follows: { p: ['pad80'] }, types: { res: true } });
  const one = L();
  feedNow = () => feed([one]);
  await tick(env);
  clock = Date.parse(one.utc) + 8 * MIN;
  feedNow = () => feed([], [{ id: one.id, prov: 'spacex', veh: 'Falcon 9', mis: one.mis, pad: { n: one.pad.n }, utc: one.utc, res: 'success' }]);
  await tick(env);
  assert.equal(sent.length, 2, 'liftoff and the result are two messages');
  assert.match(sent[0].msg.notification.title, /lifted off/);
  assert.doesNotMatch(sent[0].msg.notification.body, /success/, 'the liftoff message does not carry the result');
  assert.match(sent[1].msg.notification.title, /a success/);
  assert.match(sent[1].msg.notification.body, /success/);
  // a liftoff first seen hours later is old news: not sent
  const c = changes(snapshot(feed([one])), feed([], [{ id: one.id, utc: one.utc, res: 'success' }]), Date.parse(one.utc) + 3 * HOUR);
  assert.equal(c.length, 0);
});

test('reminders: a day before and an hour before, once each, never after liftoff, and the push TTL ends at liftoff', async () => {
  const b = await browser('rem');
  await follow(b, { follows: { v: ['spacex'] } });
  const t = clock + 24 * HOUR - 5 * MIN;
  const one = L({ utc: iso(t) });
  feedNow = () => feed([one]);
  await tick(env);
  assert.equal(sent.length, 1);
  assert.match(sent[0].msg.notification.title, /: liftoff tomorrow/);
  await tick(env);
  assert.equal(sent.length, 1, 'once');
  clock = t - 55 * MIN;
  await tick(env);
  assert.equal(sent.length, 2);
  assert.match(sent[1].msg.notification.title, /liftoff in 1 hour/);
  assert.ok(Number(sent[1].headers.TTL) <= 55 * 60, 'TTL ends at liftoff');
  // a launch added to the feed with 10 minutes left gets no "in 1 hour"; one already past gets nothing
  assert.deepEqual(due(L({ utc: iso(clock + 4 * MIN) }), {}, clock), ['m5'], 'under 5 minutes it is the 5 minute reminder, not the 10');
  assert.deepEqual(due(L({ utc: iso(clock + 90 * 1000) }), {}, clock), [], 'under 2 minutes: nothing');
  assert.deepEqual(due(L({ utc: iso(clock + 27 * MIN) }), {}, clock), ['m30']);
  assert.deepEqual(due(L({ utc: iso(clock + 8 * MIN) }), {}, clock), ['m10']);
  assert.deepEqual(due(L({ utc: iso(clock - MIN) }), {}, clock), []);
  assert.deepEqual(due(L({ utc: iso(clock + 50 * MIN), st: 'tbd' }), {}, clock), [], 'no hour reminder for a time to be confirmed');
});

test('a reminder the push service keeps refusing is retried only until liftoff, then dropped', async () => {
  const b = await browser('late');
  await follow(b, { follows: { l: ['aaa111'] } });
  const t = clock + 50 * MIN;
  feedNow = () => feed([L({ utc: iso(t) })]);
  pushStatus = 503;
  await tick(env);
  for (let i = 0; i < 120; i++) { clock += MIN; if (alarms.length) await alertObj.alarm(); await tick(env); if (clock > t + 10 * MIN) break; }
  const tries = b.got.length;
  assert.ok(tries >= 2 && tries <= 4, 'retried ' + tries + ' times');
  assert.ok(b.got.every((g) => g.at < t), 'never tried after liftoff');
  pushStatus = 201;
  clock = t + MIN;
  await tick(env);
  await alertObj.alarm();
  assert.equal(b.got.filter((g) => g.status === 201).length, 0, 'nothing delivered after liftoff');
});

test('a slip after the reminder was queued: the queued reminder for the old time is dropped if liftoff passed', async () => {
  const b = await browser('q');
  await follow(b, { follows: { l: ['aaa111'] } });
  const t = clock + 50 * MIN;
  feedNow = () => feed([L({ utc: iso(t), st: 'flight' })]);
  await alertObj.onFeed(feed([L({ utc: iso(t) })]), 'upstream', clock); // snapshot: go
  // queue an hour reminder by hand, then the launch goes in flight before it is sent
  await alertObj.enqueue({ id: [...(await env.store.list({ prefix: 'sub:' })).keys()][0].slice(4), kind: 'h1', launch: 'aaa111', m: { title: 'x', body: 'y', url: 'z' }, exp: t }, clock + 5 * MIN);
  sent.length = 0;
  await alertObj.onFeed(feed([L({ utc: iso(t), st: 'flight' })]), 'upstream', clock + 5 * MIN);
  assert.equal(sent.filter((s) => s.msg && s.msg.notification.title === 'x').length, 0);
});

test('Go outside: Bandwagon 5 (Falcon 9, twilight) from 33196 with clear sky fires once, 35 to 10 minutes before liftoff', async () => {
  const f = FIELD.find((x) => x.mis.startsWith('Bandwagon 5'));
  const b = await browser('go');
  const t = Date.parse(f.utc);
  clock = t - 3 * HOUR;
  await follow(b, { follows: { l: [f.id] }, types: { d1: false, h1: false }, zip: MIAMI });
  const one = { ...f, st: 'go', tz: 'America/New_York' };
  feedNow = () => feed([one]);
  await tick(env);
  clock = t - 40 * MIN; await tick(env);
  assert.equal(sent.length, 0, 'not before 35 minutes');
  clock = t - 30 * MIN; await tick(env);
  assert.equal(sent.length, 1);
  const n = sent[0].msg.notification;
  assert.match(n.title, /^Go outside: Bandwagon 5/);
  assert.match(n.body, /From 33196: look north northeast, about \d+ degrees up, from 7:0\d AM EDT\. Forecast 10% cloud\. A modeled estimate\./);
  clock += MIN; await tick(env);
  assert.equal(sent.length, 1, 'once');
});

test('Go outside stays quiet: 50% cloud or more, no forecast, NWS down, a daytime launch, no ZIP, a time to be confirmed', async () => {
  const bw = FIELD.find((x) => x.mis.startsWith('Bandwagon 5')), crew = FIELD.find((x) => x.mis.startsWith('Crew-13'));
  const cases = [['cloudy', bw, 50, MIAMI, 'go'], ['very cloudy', bw, 90, MIAMI, 'go'], ['no forecast', bw, null, MIAMI, 'go'], ['NWS down', bw, 'down', MIAMI, 'go'],
    ['daytime (Crew-13)', crew, 0, MIAMI, 'go'], ['no ZIP', bw, 0, null, 'go'], ['time to be confirmed', bw, 0, MIAMI, 'tbd']];
  for (const [label, f, cloud, zip, stt] of cases) {
    env = makeEnv(); sent = []; browsers = {};
    nwsCloud = cloud;
    const b = await browser('q' + label.length);
    const t = Date.parse(f.utc);
    clock = t - 3 * HOUR;
    await follow(b, { follows: { l: [f.id] }, types: { d1: false, h1: false, move: false }, zip });
    feedNow = () => feed([{ ...f, st: stt }]);
    await tick(env);
    for (clock = t - 35 * MIN; clock < t - 9 * MIN; clock += MIN) await tick(env);
    assert.equal(sent.length, 0, label);
  }
});

test('mute Starlink: a provider follow skips Starlink, a launch followed by itself does not', async () => {
  const a = await browser('mute'), c = await browser('own');
  await follow(a, { follows: { v: ['spacex'] }, mute: true });
  await follow(c, { follows: { l: ['sl1'], v: ['spacex'] }, mute: true });
  const sl = L({ id: 'sl1', mis: 'Starlink Group 10-12', utc: iso(clock + 24 * HOUR - MIN) });
  feedNow = () => feed([sl]);
  await tick(env);
  assert.deepEqual(sent.map((s) => s.to), ['own']);
});

test('push unsubscribe: DELETE removes the record; a 410 from the push service removes it too', async () => {
  const a = await browser('del'), b2 = await browser('gone');
  const tok = await follow(a, { follows: { v: ['spacex'] } });
  await follow(b2, { follows: { v: ['spacex'] } });
  assert.equal((await call('/alerts/me', { method: 'DELETE', headers: { Authorization: 'Bearer ' + tok } })).status, 200);
  assert.equal(env.store.keys().filter((k) => k.startsWith('sub:') || k.startsWith('ep:')).length, 2, 'only the other one is left');
  pushStatus = (b) => (b.name === 'gone' ? 410 : 201);
  feedNow = () => feed([L({ utc: iso(clock + 24 * HOUR - MIN) })]);
  await tick(env);
  assert.deepEqual(env.store.keys().filter((k) => /^(sub|ep|em):/.test(k)), []);
});

test('email: double opt in, a scanner GET changes nothing, every alert carries one click unsubscribe, and that POST deletes the record', async () => {
  const r = await call('/alerts/email', { method: 'POST', body: { email: 'Fan@Example.com', follows: { l: ['aaa111'] }, types: { d1: true }, scope: 'all', tz: 'America/Chicago' } });
  assert.equal(r.status, 200);
  assert.equal(mails.length, 1);
  assert.match(mails[0].body.subject, /Confirm/);
  assert.match(mails[0].body.text, /1 Test Way, Miami FL 33196/, 'the postal address');
  const link = /https:\/\/alerts\.example\/alerts\/confirm\?i=([\w-]+)&t=([\w-]+)/.exec(mails[0].body.text);
  assert.ok(link);
  assert.equal(env.store.keys().filter((k) => k.startsWith('sub:')).length, 0, 'nothing followed before the confirmation');
  const get = await call('/alerts/confirm?i=' + link[1] + '&t=' + link[2], { origin: null });
  assert.match(await get.text(), /<button>Confirm<\/button>/);
  assert.equal(env.store.keys().filter((k) => k.startsWith('sub:')).length, 0, 'a GET (a mail scanner) confirms nothing');
  const post = await call('/alerts/confirm', { method: 'POST', origin: null, form: { i: link[1], t: link[2] } });
  assert.match(await post.text(), /You are in/);
  assert.equal(env.store.keys().filter((k) => k.startsWith('sub:')).length, 1);
  assert.equal(env.store.keys().filter((k) => k.startsWith('pend:')).length, 0);
  // an alert by email
  feedNow = () => feed([L({ utc: iso(clock + 24 * HOUR - MIN) })]);
  await tick(env);
  assert.equal(mails.length, 2);
  const m = mails[1].body;
  assert.match(m.subject, /: liftoff tomorrow/);
  assert.match(m.text, /CST/, 'in the zone of the browser that signed up');
  assert.equal(m.headers['List-Unsubscribe-Post'], 'List-Unsubscribe=One-Click');
  const off = /^<(https:\/\/alerts\.example\/alerts\/off\?i=[\w-]+&t=[\w-]+)>$/.exec(m.headers['List-Unsubscribe']);
  assert.ok(off, 'one https unsubscribe address');
  assert.ok(m.text.includes(off[1]), 'and the same link in the text');
  const path = off[1].replace('https://alerts.example', '');
  const scan = await call(path, { origin: null });
  assert.match(await scan.text(), /<button>Unsubscribe<\/button>/);
  assert.equal(env.store.keys().filter((k) => k.startsWith('sub:')).length, 1, 'a GET unsubscribes nobody');
  // the mail client's one click: a POST with List-Unsubscribe=One-Click, no cookies, no Origin
  const one = await call(path, { method: 'POST', origin: null, form: { 'List-Unsubscribe': 'One-Click' } });
  assert.equal(one.status, 200);
  assert.deepEqual(env.store.keys().filter((k) => /^(sub|em|ep|pend):/.test(k)), [], 'the address and its settings are deleted');
});

test('email limits: a bad address, the per address and per IP limits, and the daily cap', async () => {
  assert.equal((await call('/alerts/email', { method: 'POST', body: { email: 'not an address', follows: { l: ['a'] } } })).status, 400);
  for (let i = 0; i < 5; i++) await call('/alerts/email', { method: 'POST', body: { email: 'same@example.com', follows: { l: ['a'] } }, headers: { 'CF-Connecting-IP': '1.1.1.' + i } });
  assert.equal(mails.length, 3, 'three confirmations a day to one address');
  for (let i = 0; i < 5; i++) await call('/alerts/email', { method: 'POST', body: { email: 'x' + i + '@example.com', follows: { l: ['a'] } }, headers: { 'CF-Connecting-IP': '9.9.9.9' } });
  const r = await call('/alerts/email', { method: 'POST', body: { email: 'y@example.com', follows: { l: ['a'] } }, headers: { 'CF-Connecting-IP': '9.9.9.9' } });
  assert.equal(r.status, 429);
  env = makeEnv({ EMAIL_DAY_MAX: '2' }); mails = [];
  for (let i = 0; i < 4; i++) await call('/alerts/email', { method: 'POST', body: { email: 'z' + i + '@example.com', follows: { l: ['a'] } }, headers: { 'CF-Connecting-IP': '2.2.2.' + i } });
  assert.equal(mails.length, 2, 'the daily cap holds');
  const off = makeEnv({ RESEND_KEY: '' });
  env = off;
  assert.equal((await call('/alerts/email', { method: 'POST', body: { email: 'a@example.com', follows: { l: ['a'] } } })).status, 503);
});

test('fan out: more than 40 followers are sent in runs of 40, chained by the alarm, all inside the minute', async () => {
  for (let i = 0; i < 95; i++) await follow(await browser('f' + i), { follows: { v: ['spacex'] } });
  feedNow = () => feed([L({ utc: iso(clock + 24 * HOUR - MIN) })]);
  const seen = clock;
  await tick(env);
  assert.equal(sent.length, MAX_SENDS);
  assert.ok(alarms.length >= 1);
  while (sent.length < 95) { clock += 1000; await alertObj.alarm(); }
  assert.ok(clock - seen < 2 * MIN, 'all 95 inside 2 minutes');
  assert.equal(new Set(sent.map((s) => s.to)).size, 95);
});

// ---- Phase 6 M1: defaults, scope, scrubs only for launches the person was alerted about
async function plain(b, prefs) { // no types, no scope: what a new subscription gets
  const res = await call('/alerts/push', { method: 'POST', body: { sub: b.sub, tz: 'America/New_York', ...prefs } });
  assert.equal(res.status, 200, await res.clone().text());
  return (await res.json()).token;
}

test('defaults: an hour before, ten minutes before, scrub or slip or hold; a day before, liftoff and Go outside are off; scope is the sky', async () => {
  const b = await browser('def');
  const tok = await plain(b, { follows: { l: ['aaa111'] }, zip: MIAMI });
  const me = await (await call('/alerts/me', { headers: { Authorization: 'Bearer ' + tok } })).json();
  assert.deepEqual(me.types, { d1: false, h1: true, m30: false, m10: true, m5: false, move: true, lift: false, res: false, go: false });
  assert.equal(me.scope, 'sky');
  // an explicit choice always wins
  const tok2 = await plain(b, { follows: { l: ['aaa111'] }, types: { d1: true, h1: false }, scope: 'all' });
  const me2 = await (await call('/alerts/me', { headers: { Authorization: 'Bearer ' + tok2 } })).json();
  assert.deepEqual(me2.types, { d1: true, h1: false, m30: false, m10: true, m5: false, move: true, lift: false, res: false, go: false });
  assert.equal(me2.scope, 'all');
});

test('default reminders: one hour and ten minutes before, once each, for a launch the ZIP can see; not after liftoff', async () => {
  const f = FIELD.find((x) => x.mis.startsWith('Bandwagon 5'));
  const b = await browser('def2');
  const t = Date.parse(f.utc);
  clock = t - 3 * HOUR;
  await plain(b, { follows: { l: [f.id] }, zip: MIAMI });
  feedNow = () => feed([{ ...f, st: 'go', tz: 'America/New_York' }]);
  await tick(env);
  clock = t - 50 * MIN; await tick(env);
  assert.equal(sent.length, 1);
  assert.match(sent[0].msg.notification.title, /liftoff in 1 hour/);
  clock = t - 30 * MIN; await tick(env);
  assert.equal(sent.length, 1, 'nothing between');
  clock = t - 8 * MIN; await tick(env);
  assert.equal(sent.length, 2);
  assert.match(sent[1].msg.notification.title, /liftoff in 10 minutes/);
  clock = t - 7 * MIN; await tick(env);
  assert.equal(sent.length, 2, 'once');
});

test('scope: a launch the ZIP rates Below horizon gets no reminder by default; "every launch" gets it; no ZIP means every launch', async () => {
  const crew = FIELD.find((x) => x.mis.startsWith('Crew-13')); // daylight from Miami: let the model decide; use a far pad instead
  const far = { ...crew, pad: { ...crew.pad, lat: -45, lon: 170 }, site: 'padfar' }; // New Zealand: below Miami's horizon
  for (const [label, prefs, want] of [['sky', { zip: MIAMI }, 0], ['all', { zip: MIAMI, scope: 'all' }, 1], ['nozip', {}, 1]]) {
    env = makeEnv(); sent = []; browsers = {};
    const b = await browser('sc' + label), t = Date.parse(far.utc);
    clock = t - 3 * HOUR;
    await plain(b, { follows: { l: [far.id] }, ...prefs });
    feedNow = () => feed([{ ...far, st: 'go', tz: 'America/New_York' }]);
    await tick(env);
    clock = t - 50 * MIN; await tick(env);
    assert.equal(sent.length, want, label);
  }
});

test('scrubs and slips: only within 24 hours of liftoff, and only for a launch the person was alerted about or follows by itself', async () => {
  const f = FIELD.find((x) => x.mis.startsWith('Bandwagon 5'));
  const t = Date.parse(f.utc);
  // followed through its pad: never alerted before, so a slip says nothing; the same follow after the hour reminder does
  const b = await browser('mv');
  clock = t - 3 * HOUR;
  await plain(b, { follows: { p: [f.site] }, zip: MIAMI });
  let one = { ...f, st: 'go', tz: 'America/New_York' };
  feedNow = () => feed([one]);
  await tick(env);
  clock = t - 2 * HOUR; one = { ...one, utc: iso(t + 12 * MIN) }; feedNow = () => feed([one]); await tick(env);
  assert.equal(sent.length, 0, 'not alerted about it yet: a slip is not news to this person');
  clock = t + 12 * MIN - 50 * MIN; await tick(env); // the hour reminder goes
  assert.equal(sent.length, 1);
  one = { ...one, utc: iso(t + 42 * MIN) }; feedNow = () => feed([one]); clock += MIN; await tick(env);
  assert.equal(sent.length, 2, 'alerted, within 24 hours: the slip is told');
  assert.match(sent[1].msg.notification.title, /scrubbed|moved later/);
  // a slip of a launch days away is not told, even when followed by itself
  env = makeEnv(); sent = []; browsers = {};
  const b2 = await browser('mv2');
  clock = t - 5 * 86400000;
  await plain(b2, { follows: { l: [f.id] }, zip: MIAMI });
  let far = { ...f, st: 'go', tz: 'America/New_York' };
  feedNow = () => feed([far]); await tick(env);
  clock += HOUR; far = { ...far, utc: iso(t + 30 * MIN) }; feedNow = () => feed([far]); await tick(env);
  assert.equal(sent.length, 0, 'five days out');
});


// ---- Phase 16 A3: regions, crewed only, quiet hours, the extra reminders, the result, one message per change, tests, manage page, limits

test('regions: a Florida follow gets Florida launches only; California and the rest are their own; with several regions every one counts', async () => {
  const fl = await browser('fl'), ca = await browser('ca'), rest = await browser('rest');
  await follow(fl, { follows: { r: ['fl'] } });
  await follow(ca, { follows: { r: ['ca', 'tx'] } });
  await follow(rest, { follows: { r: ['rest', 'nowhere'] } });
  const t = clock + 24 * HOUR - MIN;
  const mk = (id, st) => L({ id, utc: iso(t), pad: { n: 'P ' + id, full: 'P, ' + st, lat: 28.5, lon: -80.5, st } });
  feedNow = () => feed([mk('f1', 'FL'), mk('c1', 'CA'), mk('t1', 'TX'), mk('k1', 'NZ')]);
  await tick(env);
  const by = (n) => sent.filter((x) => x.to === n).map((x) => x.msg.notification.navigate.split('/')[4]).sort();
  assert.deepEqual(by('fl'), ['f1']);
  assert.deepEqual(by('ca'), ['c1', 't1']);
  assert.deepEqual(by('rest'), ['k1']);
  const me = await (await call('/alerts/me', { headers: { Authorization: 'Bearer ' + await follow(await browser('x'), { follows: { r: ['fl', 'zz', 'ca'] } }) } })).json();
  assert.deepEqual(me.follows.r, ['fl', 'ca'], 'a region the Worker does not know is dropped');
});

test('crewed only: a provider or region follow is held to crewed launches; a launch followed by itself still comes', async () => {
  const a = await browser('crewonly'), c = await browser('own2');
  await follow(a, { follows: { v: ['spacex'] }, crew: true });
  await follow(c, { follows: { l: ['n1'] }, crew: true });
  const t = clock + 24 * HOUR - MIN;
  feedNow = () => feed([L({ id: 'n1', mis: 'Transporter 99', utc: iso(t) }), L({ id: 'c1', mis: 'Crew-13', mt: 'Human Exploration', utc: iso(t) })]);
  await tick(env);
  assert.deepEqual(sent.filter((x) => x.to === 'crewonly').map((x) => x.msg.notification.navigate.split('/')[4]), ['c1']);
  assert.deepEqual(sent.filter((x) => x.to === 'own2').map((x) => x.msg.notification.navigate.split('/')[4]), ['n1']);
});

test('quiet hours: reminders and liftoff inside them are dropped, a scrub and a result come without a sound; outside them nothing changes', async () => {
  const b = await browser('quiet');
  // 15:00 UTC is 10:00 in New York: quiet from 9 to 12 there
  await follow(b, { follows: { l: ['aaa111'] }, qh: { from: 9, to: 12 }, types: { res: true, h1: true } });
  const t = clock + 50 * MIN; // the hour reminder is due now, inside the quiet hours
  let one = L({ utc: iso(t) });
  feedNow = () => feed([one]);
  await tick(env);
  assert.equal(sent.length, 0, 'the hour reminder falls in the quiet hours: dropped, never sent late');
  clock += 11 * MIN;
  one = { ...one, utc: iso(t + 2 * HOUR) };
  await tick(env);
  assert.equal(sent.length, 1, 'a slip comes');
  assert.equal(sent[0].msg.notification.silent, true, 'without a sound');
  clock = Date.parse('2026-12-02T18:00:00Z'); // 13:00 in New York: not quiet
  one = L({ id: 'aaa111', utc: iso(clock + 50 * MIN) });
  await tick(env);
  assert.equal(sent.length >= 2, true);
  assert.equal(sent[sent.length - 1].msg.notification.silent, false);
  // a window that wraps midnight, and a bad one
  const { inQuiet } = await import('../src/alerts.js');
  assert.equal(inQuiet({ tz: 'America/New_York', qh: { from: 22, to: 7 } }, Date.parse('2026-12-03T04:30:00Z')), true, '23:30 in New York');
  assert.equal(inQuiet({ tz: 'America/New_York', qh: { from: 22, to: 7 } }, Date.parse('2026-12-03T14:00:00Z')), false, '09:00');
  assert.equal(inQuiet({ tz: 'America/New_York', qh: { from: 5, to: 5 } }, clock), false);
  assert.equal(inQuiet({ tz: 'Mars/Base', qh: { from: 1, to: 2 } }, clock), false);
  const me = await (await call('/alerts/me', { headers: { Authorization: 'Bearer ' + await follow(await browser('q2'), { follows: { l: ['a'] }, qh: { from: 25, to: 3 } }) } })).json();
  assert.equal(me.qh, null, 'hours outside 0 to 23 are refused');
});

test('thirty and five minutes before: once each, only for a launch that is go, never after liftoff', async () => {
  const b = await browser('m30');
  await follow(b, { follows: { l: ['aaa111'] }, types: { m30: true, m5: true, h1: false, m10: false } });
  const t = clock + 40 * MIN;
  feedNow = () => feed([L({ utc: iso(t) })]);
  await tick(env);
  assert.equal(sent.length, 0);
  clock = t - 28 * MIN;
  await tick(env); await tick(env);
  assert.equal(sent.length, 1);
  assert.match(sent[0].msg.notification.title, /in 30 minutes/);
  clock = t - 4 * MIN;
  await tick(env); await tick(env);
  assert.equal(sent.length, 2);
  assert.match(sent[1].msg.notification.title, /in 5 minutes/);
  assert.ok(Number(sent[1].headers.TTL) <= 4 * 60);
  clock = t + MIN;
  await tick(env);
  assert.equal(sent.length, 2);
});

test('the result is its own message, sent when Launch Library has it, and only once', async () => {
  const b = await browser('res');
  await follow(b, { follows: { l: ['aaa111'] }, types: { res: true, lift: true } });
  const one = L();
  feedNow = () => feed([one]);
  await tick(env);
  clock = Date.parse(one.utc) + 2 * MIN;
  feedNow = () => feed([{ ...one, st: 'flight' }]);
  await tick(env);
  assert.equal(sent.length, 1);
  assert.match(sent[0].msg.notification.title, /lifted off/);
  clock += 20 * MIN;
  feedNow = () => feed([], [{ id: one.id, prov: 'spacex', veh: 'Falcon 9', mis: one.mis, pad: { n: one.pad.n }, utc: one.utc }]);
  await tick(env);
  assert.equal(sent.length, 1, 'no result yet');
  clock += 10 * MIN;
  feedNow = () => feed([], [{ id: one.id, prov: 'spacex', veh: 'Falcon 9', mis: one.mis, pad: { n: one.pad.n }, utc: one.utc, res: 'failure' }]);
  await tick(env); await tick(env);
  assert.equal(sent.length, 2);
  assert.match(sent[1].msg.notification.title, /failed/);
});

test('one message per change: a second move within ten minutes replaces the one waiting, at most four per launch', async () => {
  const b = await browser('burst');
  await follow(b, { follows: { l: ['aaa111'] } });
  let one = L({ utc: iso(clock + 3 * HOUR) });
  feedNow = () => feed([one]);
  await tick(env);
  clock += MIN; one = { ...one, utc: iso(Date.parse(one.utc) + 12 * MIN) };
  await tick(env);
  assert.equal(sent.length, 1, 'the first move is sent at once');
  assert.match(sent[0].msg.notification.body, /12 min later/);
  clock += MIN; one = { ...one, utc: iso(Date.parse(one.utc) + 11 * MIN) };
  await tick(env);
  clock += MIN; one = { ...one, utc: iso(Date.parse(one.utc) + 13 * MIN) };
  await tick(env);
  assert.equal(sent.length, 1, 'two more moves inside the window wait');
  assert.equal(env.store.keys().filter((k) => k.startsWith('q:')).length, 1, 'and are one message, not two');
  clock += 10 * MIN;
  await tick(env); await alertObj.alarm();
  assert.equal(sent.length, 2);
  assert.match(sent[1].msg.notification.body, /13 min later/, 'the newest move is what is told');
});

test('Send a test: one push message to this browser, three an hour, and the Worker says it is a test', async () => {
  const b = await browser('tst');
  const tok = await follow(b, { follows: { l: ['aaa111'] } });
  assert.equal((await call('/alerts/test', { method: 'POST', headers: { Authorization: 'Bearer nope' } })).status, 404);
  for (let i = 0; i < 3; i++) assert.equal((await call('/alerts/test', { method: 'POST', headers: { Authorization: 'Bearer ' + tok } })).status, 200);
  assert.equal(sent.length, 3);
  assert.match(sent[0].msg.notification.title, /test/i);
  assert.equal(sent[0].msg.notification.navigate, 'https://astroradar.io/');
  assert.equal((await call('/alerts/test', { method: 'POST', headers: { Authorization: 'Bearer ' + tok } })).status, 429);
  assert.equal(sent.length, 3);
  clock += 61 * MIN;
  assert.equal((await call('/alerts/test', { method: 'POST', headers: { Authorization: 'Bearer ' + tok } })).status, 200);
});

test('the email page: see, change and send a test; a GET changes nothing; a wrong token shows nothing', async () => {
  const er = await call('/alerts/email', { method: 'POST', body: { email: 'pat@example.com', follows: { l: ['aaa111'], r: ['fl'] }, types: { d1: true }, scope: 'all' } });
  assert.equal(er.status, 200, await er.clone().text());
  const link = /confirm\?i=([\w-]+)&t=([\w-]+)/.exec(mails[0].body.text);
  await call('/alerts/confirm', { method: 'POST', origin: null, form: { i: link[1], t: link[2] } });
  feedNow = () => feed([L({ utc: iso(clock + 24 * HOUR - MIN) })]);
  await tick(env);
  const m = mails[1].body;
  const mg = /(https:\/\/alerts\.example\/alerts\/manage\?i=([\w-]+)&t=([\w-]+))/.exec(m.text);
  assert.ok(mg, 'every alert email links its own page');
  const path = mg[1].replace('https://alerts.example', '');
  const get = await (await call(path, { origin: null })).text();
  assert.match(get, /p\*\*\*@example\.com/);
  assert.match(get, /1 launch, Florida/);
  assert.match(get, /name="t_m30"/);
  assert.equal((await (await call('/alerts/manage?i=' + mg[2] + '&t=wrong', { origin: null })).text()).includes('example.com'), false);
  // change it
  const post = await call('/alerts/manage', { method: 'POST', origin: null, form: { i: mg[2], t: mg[3], act: 'save', t_m30: 'on', t_move: 'on', qf: '22', qt: '7', crew: 'on' } });
  assert.match(await post.text(), /Saved/);
  const rec = [...(await env.store.list({ prefix: 'sub:' })).values()][0];
  assert.deepEqual(rec.types, { d1: false, h1: false, m30: true, m10: false, m5: false, move: true, lift: false, res: false, go: false });
  assert.deepEqual(rec.qh, { from: 22, to: 7 });
  assert.equal(rec.crew, true);
  // a test email
  const before = mails.length;
  const t1 = await call('/alerts/manage', { method: 'POST', origin: null, form: { i: mg[2], t: mg[3], act: 'test' } });
  assert.match(await t1.text(), /test email is on its way/);
  assert.equal(mails.length, before + 1);
  assert.match(mails[before].body.subject, /test/i);
  // unsubscribe from it
  const off = await call('/alerts/manage', { method: 'POST', origin: null, form: { i: mg[2], t: mg[3], act: 'off' } });
  assert.match(await off.text(), /unsubscribed/);
  assert.deepEqual(env.store.keys().filter((k) => /^(sub|em):/.test(k)), []);
});

test('push sign ups are limited per IP address a day', async () => {
  const b = await browser('rl');
  let last = 0;
  for (let i = 0; i < 22; i++) {
    const res = await call('/alerts/push', { method: 'POST', headers: { 'CF-Connecting-IP': '203.0.113.9' }, body: { sub: { ...b.sub, endpoint: 'https://push.test/rl' + i }, follows: { l: ['aaa111'] } } });
    last = res.status;
    if (res.status === 429) { assert.ok(i >= 20, 'only after 20'); break; }
  }
  assert.equal(last, 429);
});

// ---- F2 (the load test, test/load.test.mjs) found these; each has its own small test here

test('a storm of moves: every message counts toward the four, and none goes within ten minutes of the last', async () => {
  const b = await browser('storm');
  await follow(b, { follows: { l: ['aaa111'] } });
  let one = L({ utc: iso(clock + 4 * HOUR) });
  feedNow = () => feed([one]);
  await tick(env);
  const start = clock, moves = new Set([0, 3, 12, 15, 24, 27, 36, 39]);
  for (let m = 0; m <= 60; m++) {
    clock = start + m * MIN;
    if (moves.has(m)) one = { ...one, utc: iso(Date.parse(one.utc) + 12 * MIN) };
    await tick(env);
    if (alarms.length) { alarms.length = 0; await alertObj.alarm(); }
  }
  // before the fix a message that waited did not count and the next change could go a minute after it: eight messages here
  assert.equal(sent.length, 4, 'at most four');
  for (let i = 1; i < sent.length; i++) assert.ok(sent[i].at - sent[i - 1].at >= 10 * MIN, 'ten minutes apart: ' + (sent[i].at - sent[i - 1].at) / MIN);
  assert.match(sent[3].msg.notification.body, /later/, 'the waiting message carries the newest change');
});

test('one run makes at most MAX_SENDS outgoing requests, weather included (the Free plan allows 50)', async () => {
  const f = FIELD.find((x) => x.mis.startsWith('Bandwagon 5'));
  const t = Date.parse(f.utc);
  clock = t - 3 * HOUR;
  for (let i = 0; i < 20; i++) await follow(await browser('g' + i), { follows: { l: [f.id] }, types: { d1: false, h1: false, go: true }, zip: { zip: '33196', lat: 25.4 + i * 0.03, lon: -80.44 } });
  for (let i = 0; i < 60; i++) await follow(await browser('m' + i), { follows: { l: [f.id] }, types: { d1: false, h1: false, m30: true } });
  feedNow = () => feed([{ ...f, st: 'go', tz: 'America/New_York' }]);
  await tick(env);
  clock = t - 30 * MIN; // the 30 minute reminder for 60 and Go outside for 20 points, in the same minute
  const f0 = globalThis.fetch;
  let n = 0, nws = 0;
  globalThis.fetch = (url, init) => { n++; if (String(url).includes('weather.gov')) nws++; return f0(url, init); };
  try { await tick(env); } finally { globalThis.fetch = f0; }
  assert.ok(nws > 0, 'the forecast was asked for');
  assert.ok(n <= MAX_SENDS, n + ' requests in one run (' + nws + ' to the weather service)');
  while (sent.filter((s) => /30 minutes/.test(s.msg.notification.title)).length < 60) { clock += 1000; await alertObj.alarm(); }
  assert.ok(clock - (t - 30 * MIN) < MIN, 'the rest within the minute');
});
