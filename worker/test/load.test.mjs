// Load test for launch alerts (Task F2): the real AlertState code, driven through the cron's own path (handler.js tick, then the object's
// alarm between ticks), with push subscriptions (3,000 by default, LOAD_SUBS=10000 for the full run) and 300 email ones, 50 launches a day for two simulated days, a tick every simulated
// minute, and a scrub storm (20 launches each moved or scrubbed three times in an hour, then back to a time to be confirmed and back).
// It checks: no subscription gets the same alert twice; no pre launch alert after liftoff; at most MAX_SENDS outgoing requests in any one
// run (the Worker's invocation: the minute's feed or an alarm, weather included); the daily email cap; MOVES_MAX and MOVE_GAP_MS; the queue
// drains (every queued alert is sent or dropped); and storage shrinks back once the launches leave. It prints a summary table.
//
// What is faked, and why: the clock (Date), the storage (a Map, kept sorted per key prefix so 10,000 records list fast; list hands out the
// stored objects, get a copy), the network (push service, Resend, NWS), and WebCrypto's subtle (this machine's WebCrypto takes 80 ms or more
// per push; the fake keeps the same calls and sizes and leaves the payload readable, so the push service fake reads what was sent).
// Size: 10,000 push subscriptions pass every check but take about 140 s on a laptop (240,000 messages), so npm test runs 3,000 (under a
// minute); LOAD_SUBS=10000 node --test test/load.test.mjs runs the full one. docs/RUNBOOK.md has the numbers of both.
// Run: cd worker && npm test (or node --test test/load.test.mjs)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { tick } from '../src/handler.js';
import { AlertState, MAX_SENDS, EMAIL_DAY_MAX, MOVE_GAP_MS, PEND_MS, cleanPrefs } from '../src/alertstate.js';
import { MOVES_MAX, PRE } from '../src/alerts.js';
import { b64u } from '../src/push.js';

const MIN = 60000, HOUR = 3600000, DAY = 86400000;
const N_PUSH = Number(process.env.LOAD_SUBS) || 3000, N_EMAIL = 300;
const S = Date.parse('2026-12-10T00:00:00Z');
const iso = (t) => new Date(t).toISOString().replace(/\.\d+Z$/, 'Z');
const MOVES = new Set(['scrub', 'later', 'earlier', 'hold']);

// ---- a seeded random, so every run is the same run
let seed = 20261216;
function rnd() { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
const pick = (a) => a[Math.floor(rnd() * a.length)];
function weighted(pairs) { let r = rnd(), s = 0; for (const [v, w] of pairs) { s += w; if (r < s) return v; } return pairs[pairs.length - 1][0]; }

// ---- the clock: Date.now and new Date() both follow it (mail() counts its day with new Date())
let clock = S;
const RealDate = Date;
class SimDate extends RealDate { constructor(...a) { if (a.length) super(...a); else super(clock); } static now() { return clock; } }

// ---- fast stand ins for WebCrypto's subtle: the same calls push.js and alertstate.js make, the same sizes, no real cryptography
const realSubtle = globalThis.crypto.subtle;
const buf = (n) => new Uint8Array(n).buffer;
const fakeSubtle = {
  async digest(alg, data) { const h = createHash('sha256').update(new Uint8Array(data.buffer ? data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength) : data)).digest(); return h.buffer.slice(h.byteOffset, h.byteOffset + h.byteLength); },
  async generateKey() { return { publicKey: { t: 'pub' }, privateKey: { t: 'priv' } }; },
  async exportKey() { const b = new Uint8Array(65); b[0] = 4; return b.buffer; },
  async importKey() { return { t: 'key' }; },
  async deriveBits(alg, key, bits) { return buf(bits / 8); },
  async encrypt(alg, key, data) { const d = new Uint8Array(data); const o = new Uint8Array(d.length + 16); o.set(d); return o.buffer; }, // the plaintext and a 16 byte tag
  async sign() { return buf(64); },
};
const shaId = (s) => b64u(createHash('sha256').update(String(s)).digest()).slice(0, 32); // alertstate.js's sha()

// ---- storage: a Durable Object's, kept sorted per prefix group (the part before the first colon)
let alarmAt = null;
function storage(hooks) {
  const m = new Map(), groups = new Map(), lists = new Map(); // lists: the last answer per prefix, while its group is unchanged
  const g = (k) => { const i = k.indexOf(':'); return i < 0 ? '' : k.slice(0, i); };
  const arr = (k) => { const n = g(k); if (!groups.has(n)) groups.set(n, []); return groups.get(n); };
  const lb = (a, k) => { let lo = 0, hi = a.length; while (lo < hi) { const mid = (lo + hi) >> 1; if (a[mid] < k) lo = mid + 1; else hi = mid; } return lo; };
  return {
    // values are kept as given, not copied (copying the sent record every minute was most of the run): the code puts back what it changes,
    // and alerts.test.mjs, whose storage copies, would catch a change that is never put
    async get(k) { return m.get(k); },
    async put(k, v) { if (!m.has(k)) { const a = arr(k); a.splice(lb(a, k), 0, k); } m.set(k, v); lists.delete(g(k)); },
    async delete(k) {
      if (!m.has(k)) return false;
      hooks.del(k, m.get(k));
      const a = arr(k); a.splice(lb(a, k), 1); m.delete(k); lists.delete(g(k)); return true;
    },
    async list({ prefix = '', limit } = {}) {
      const ck = prefix + '|' + (limit || ''), c = lists.get(g(prefix));
      if (c && c.has(ck)) return c.get(ck);
      const out = new Map(), max = limit || Infinity;
      const names = prefix.includes(':') ? [g(prefix)] : [...groups.keys()].filter((n) => (n + ':').startsWith(prefix) || n.startsWith(prefix) || prefix === '').sort();
      for (const n of names) {
        const a = groups.get(n) || [];
        for (let i = lb(a, prefix); i < a.length && out.size < max; i++) { if (!a[i].startsWith(prefix)) break; out.set(a[i], m.get(a[i])); }
      }
      if (prefix.includes(':')) { if (!lists.has(g(prefix))) lists.set(g(prefix), new Map()); lists.get(g(prefix)).set(ck, out); }
      return out;
    },
    async setAlarm(t) { alarmAt = t; }, // a Durable Object has one alarm: a new time replaces the old
    raw: (k) => m.get(k),
    size: () => m.size,
    count: (p) => [...m.keys()].filter((k) => k.startsWith(p)).length,
  };
}

// ---- the launches: 50 a day for two days, 20 of the second day's in a scrub storm
const PADS = {
  pad80: { n: 'Space Launch Complex 40', full: 'SLC 40, Cape Canaveral SFS, FL, USA', lat: 28.5619, lon: -80.5774, st: 'FL' },
  pad87: { n: 'Launch Complex 39A', full: 'LC 39A, Kennedy Space Center, FL, USA', lat: 28.6082, lon: -80.6041, st: 'FL' },
  pad41: { n: 'Space Launch Complex 41', full: 'SLC 41, Cape Canaveral SFS, FL, USA', lat: 28.5833, lon: -80.5830, st: 'FL' },
  pad36: { n: 'Launch Complex 36', full: 'LC 36, Cape Canaveral SFS, FL, USA', lat: 28.4700, lon: -80.5400, st: 'FL' },
  pad16: { n: 'Space Launch Complex 4E', full: 'SLC 4E, Vandenberg SFB, CA, USA', lat: 34.6320, lon: -120.6110, st: 'CA' },
  padST: { n: 'Orbital Launch Pad A', full: 'Starbase, TX, USA', lat: 25.9970, lon: -97.1550, st: 'TX' },
  padMahia: { n: 'Rocket Lab LC 1A', full: 'Mahia Peninsula, New Zealand', lat: -39.2600, lon: 177.8600, st: null },
  padKourou: { n: 'ELA 4', full: 'Guiana Space Centre, French Guiana', lat: 5.2400, lon: -52.7700, st: null },
  padBaik: { n: 'Site 31/6', full: 'Baikonur Cosmodrome, Kazakhstan', lat: 45.9200, lon: 63.3400, st: null },
  padJiu: { n: 'LC 43/94', full: 'Jiuquan, China', lat: 40.9600, lon: 100.2900, st: null },
};
const PROVS = [['spacex', 0.45], ['rocketlab', 0.1], ['ula', 0.08], ['blue-origin', 0.05], ['casc', 0.2], ['roscosmos', 0.07], ['arianespace', 0.05]];
const SITE_OF = { spacex: () => weighted([['pad80', 0.4], ['pad87', 0.3], ['pad16', 0.25], ['padST', 0.05]]), rocketlab: () => 'padMahia', ula: () => pick(['pad41', 'pad16']),
   'blue-origin': () => 'pad36', casc: () => 'padJiu', roscosmos: () => 'padBaik', arianespace: () => 'padKourou' };
const VEH = { spacex: 'Falcon 9', rocketlab: 'Electron', ula: 'Vulcan', 'blue-origin': 'New Glenn', casc: 'Long March 2D', roscosmos: 'Soyuz 2.1b', arianespace: 'Ariane 6' };

const LAUNCHES = [];
for (let i = 0; i < 100; i++) {
  const day = i < 50 ? 0 : 1, prov = weighted(PROVS), site = SITE_OF[prov]();
  const t0 = S + day * DAY + 2 * HOUR + Math.floor(rnd() * 22 * 60) * MIN;
  let mis = 'Mission ' + (i + 1), mt = 'Communications';
  if (prov === 'spacex' && rnd() < 0.6) mis = 'Starlink Group 10-' + (i + 1);
  if (i === 30) { mis = 'Crew-14'; mt = 'Human Exploration'; }
  if (i === 77) { mis = 'Axiom Mission 5'; mt = 'Human Exploration'; }
  const L0 = { id: 'L' + String(i).padStart(3, '0'), prov, v: prov === 'spacex' ? 'F9' : 'GEN', veh: VEH[prov], mis, mt, site, az: PADS[site].st === 'CA' ? 180 : 45,
    st: rnd() < 0.1 ? 'tbd' : 'go', tz: 'America/New_York', t0, pad: PADS[site], ev: [], fly: rnd() < 0.7, res: rnd() < 0.93 ? 'success' : 'failure' };
  if (L0.st === 'tbd') L0.ev.push({ at: t0 - 3 * HOUR, st: 'go', d: 0 });
  LAUNCHES.push(L0);
}
// the storm: 20 of the second day's launches, four hours before liftoff (inside the day in which a move is told). Three kinds of hour:
//   spread  moved 15 minutes three times, 20 minutes apart (each a scrub), then to be confirmed, then go again 20 minutes later
//   burst   moved 12 minutes three times, 3 minutes apart, then to be confirmed and back, all inside 12 minutes
//   pairs   moves at 0 and 3 minutes, again at 12, to be confirmed at 15, back at 24 (pairs inside the 10 minute gap, each pair past it)
const STORM = LAUNCHES.filter((x) => x.t0 >= S + DAY + 6 * HOUR && x.st === 'go').slice(0, 20);
const PATTERN = { spread: [[0, 15], [20, 15], [40, 15], [50, 'tbd'], [60, 20]], burst: [[0, 12], [3, 12], [6, 12], [9, 'tbd'], [12, 20]],
  pairs: [[0, 12], [3, 12], [12, 12], [15, 'tbd'], [24, 20]] };
STORM.forEach((x, i) => {
  x.storm = ['spread', 'burst', 'pairs'][i % 3];
  const s = x.t0 - 4 * HOUR;
  for (const [m, d] of PATTERN[x.storm]) x.ev.push(d === 'tbd' ? { at: s + m * MIN, st: 'tbd', d: 0 } : { at: s + m * MIN, st: 'go', d: d * MIN });
});

// a launch as the feed has it at a time
function stateAt(x, now) {
  let t = x.t0, st = x.st;
  for (const e of x.ev) if (e.at <= now) { t += e.d; if (e.st) st = e.st; }
  return { t, st };
}
const CUR = {}; // what the latest feed said about each launch: the truth the checks compare with
function feedAt(now, only = null) {
  const launches = [], recent = [];
  for (const x of only || LAUNCHES) {
    const { t, st } = stateAt(x, now);
    const pub = { id: x.id, prov: x.prov, v: x.v, veh: x.veh, mis: x.mis, mt: x.mt, site: x.site, az: x.az, tz: x.tz, utc: iso(t), pad: x.pad };
    if (now < t) { launches.push({ ...pub, st }); CUR[x.id] = { utc: pub.utc, st, gone: false }; continue; }
    CUR[x.id] = { utc: pub.utc, st: 'flight', gone: now >= t + 6 * HOUR };
    if (x.fly && now < t + 10 * MIN) { launches.push({ ...pub, st: 'flight' }); continue; }
    if (now < t + 6 * HOUR) recent.push({ id: x.id, prov: x.prov, veh: x.veh, mis: x.mis, pad: { n: x.pad.n, st: x.pad.st }, utc: pub.utc, res: now >= t + 15 * MIN ? x.res : null });
  }
  return { generated: new RealDate(now).toISOString(), launches, recent };
}

// ---- the people: ZIP codes where people cluster, and their zones
const ZIPS = [['33196', 25.6615, -80.4410], ['32801', 28.5421, -81.3790], ['32780', 28.6122, -80.8076], ['33602', 27.9506, -82.4572], ['32202', 30.3322, -81.6557],
  ['32931', 28.3200, -80.6076], ['30303', 33.7490, -84.3880], ['28202', 35.2271, -80.8431], ['29401', 32.7765, -79.9311], ['90012', 34.0522, -118.2437],
  ['94103', 37.7749, -122.4194], ['93436', 34.6391, -120.4579], ['92101', 32.7157, -117.1611], ['78520', 25.9017, -97.4975], ['77002', 29.7604, -95.3698],
  ['78701', 30.2672, -97.7431], ['85004', 33.4484, -112.0740], ['10001', 40.7506, -73.9972], ['20001', 38.9072, -77.0369], ['60601', 41.8853, -87.6229]]
  .map(([zip, lat, lon]) => ({ zip, lat, lon }));
const TZS = [['America/New_York', 0.55], ['America/Chicago', 0.15], ['America/Denver', 0.05], ['America/Los_Angeles', 0.15], ['America/Phoenix', 0.05], ['Europe/London', 0.05]];
const KINDS9 = ['d1', 'h1', 'm30', 'm10', 'm5', 'move', 'lift', 'res', 'go'];

function prefs() {
  const kind = rnd(), f = { l: [], p: [], v: [], r: [] };
  if (kind < 0.3) { f.l.push(rnd() < 0.5 ? pick(STORM).id : pick(LAUNCHES).id); if (rnd() < 0.3) f.l.push(pick(LAUNCHES).id); }
  else if (kind < 0.5) f.v.push(weighted([['spacex', 0.6], ['rocketlab', 0.1], ['ula', 0.1], ['blue-origin', 0.1], ['casc', 0.1]]));
  else if (kind < 0.65) f.p.push(pick(Object.keys(PADS)));
  else if (kind < 0.9) f.r.push(weighted([['fl', 0.6], ['ca', 0.2], ['tx', 0.1], ['rest', 0.1]]));
  else { f.v.push('spacex'); f.r.push(pick(['fl', 'ca'])); }
  const p = { follows: f, tz: weighted(TZS), scope: rnd() < 0.6 ? 'sky' : 'all', mute: rnd() < 0.3, crew: rnd() < 0.05 };
  if (rnd() < 0.8) p.zip = pick(ZIPS);
  if (rnd() < 0.15) p.qh = pick([{ from: 22, to: 7 }, { from: 23, to: 6 }, { from: 9, to: 17 }]);
  if (rnd() < 0.4) { p.types = {}; for (const k of KINDS9) p.types[k] = rnd() < 0.35; }
  return p;
}

test(`load: ${N_PUSH} push and ${N_EMAIL} email subscriptions, 100 launches over two days, a scrub storm: every limit holds and the queue drains`, { timeout: 600000 }, async () => {
  const t0 = performance.now();
  globalThis.Date = SimDate;
  Object.defineProperty(globalThis.crypto, 'subtle', { value: fakeSubtle, configurable: true });
  const realFetch = globalThis.fetch;
  try {
    // what the test watches
    let inDrain = false, runs = 0, lastDeq = null, outNow = 0, maxOut = 0, maxOutWhere = '', enqueued = 0, drainDeq = 0, replaced = 0, peakQ = 0, qLen = 0;
    let streak = 0, longest = 0, maxWait = 0, maxMs = 0, failed503 = 0, peakKeys = 0, invocations = 0, peakSent = 0, peakSnap = 0;
    const problems = [], sends = [], perKind = {}, mailsPerDay = {}, seenKey = new Set(), moveSends = new Map();
    const note = (s) => { if (problems.length < 40) problems.push(s); };
    const hooks = { del(k, v) { if (!k.startsWith('q:')) return; qLen--; if (inDrain) { drainDeq++; lastDeq = v; } else replaced++; } };
    const st = storage(hooks);
    const env = { VAPID_PUBLIC: b64u(Uint8Array.from({ length: 65 }, (_, i) => (i ? i : 4))), VAPID_PRIVATE: 'A'.repeat(43), PUSH_TEST_HOSTS: 'push.test',
      RESEND_KEY: 're_test', MAIL_FROM: 'Astro Radar <alerts@example.com>', MAIL_POSTAL: '1 Test Way, Miami FL 33196', ALERTS_ORIGIN: 'https://alerts.example' };
    const obj = new AlertState({ storage: st }, env);
    env.ALERT_STATE = { idFromName: () => 'alerts', get: () => ({ fetch: (url, init) => obj.fetch(url instanceof Request ? url : new Request(url, init)) }) };
    let feedNow = () => feedAt(clock);
    env.FEED_STATE = { idFromName: () => 'feed', get: () => ({ fetch: async () => Response.json({ feed: feedNow(), source: 'upstream', status: 'fresh' }) }) };

    // the code's own calls, watched: every drain run, every item queued (with the time it is about, so the checks know its target)
    const drain0 = obj.drain.bind(obj), enqueue0 = obj.enqueue.bind(obj);
    obj.drain = async (now) => {
      runs++; inDrain = true;
      const room = Math.max(0, MAX_SENDS - (obj.out || 0));
      try {
        const r = await drain0(now);
        if (room > 0 && r.sent + r.failed >= room) streak++; // it stopped at the limit with more due: the next run goes on with it
        else { longest = Math.max(longest, streak + 1); streak = 0; }
        return r;
      } finally { inDrain = false; }
    };
    obj.enqueue = async (it, at) => {
      enqueued++; qLen++; peakQ = Math.max(peakQ, qLen);
      const c = CUR[it.launch] || {};
      return enqueue0({ ...it, tu: it.tu || (c.st === 'tbd' ? 'tbd' : c.utc), du: it.du ?? at }, at);
    };

    globalThis.fetch = async (url, init = {}) => {
      const u = new URL(String(url));
      outNow++;
      if (u.host === 'api.weather.gov') {
        if (u.pathname.startsWith('/points/')) return Response.json({ properties: { forecastGridData: 'https://api.weather.gov/gridpoints/X' + u.pathname.slice(8) } });
        const lat = Number(u.pathname.split('X')[1].split(',')[0]);
        return Response.json({ properties: { skyCover: { values: [{ validTime: iso(clock - 6 * HOUR) + '/P2D', value: lat > 33 ? 70 : 20 }] } } });
      }
      const it = lastDeq; lastDeq = null;
      if (!it) { note('a send with no queued alert behind it: ' + url); return new Response(null, { status: 500 }); }
      const rec = st.raw('sub:' + it.id);
      if (u.host === 'push.test') {
        if (!rec || rec.push.endpoint !== String(url)) note('push to the wrong endpoint ' + url);
        if (it.tries === 0 && rnd() < 0.01) { failed503++; return new Response(null, { status: 503 }); } // one in a hundred first tries fails
        const body = new Uint8Array(init.body), pay = JSON.parse(new TextDecoder().decode(body.slice(86, body.length - 17)));
        record(it, { ttl: Number(init.headers.TTL), silent: pay.notification.silent, title: pay.notification.title, via: 'push' });
        return new Response(null, { status: 201 });
      }
      if (u.host === 'api.resend.com') {
        const day = new RealDate(clock).toISOString().slice(0, 10);
        mailsPerDay[day] = (mailsPerDay[day] || 0) + 1;
        record(it, { via: 'email' });
        return Response.json({ id: 'm' + enqueued });
      }
      note('unexpected fetch ' + url);
      return new Response(null, { status: 500 });
    };

    function record(it, extra) {
      perKind[it.kind] = (perKind[it.kind] || 0) + 1;
      sends.push(1);
      maxWait = Math.max(maxWait, clock - it.du);
      const c = CUR[it.launch] || {};
      // the same alert twice: the same subscription, launch, kind and target time
      const target = PRE.has(it.kind) ? it.exp : (it.kind === 'lift' || it.kind === 'res') ? '' : it.tu;
      const key = it.id + '|' + it.launch + '|' + it.kind + '|' + target;
      if (seenKey.has(key)) note('sent twice: ' + key);
      seenKey.add(key);
      if (PRE.has(it.kind)) {
        if (!(clock < Date.parse(c.utc)) || c.st === 'flight') note('a ' + it.kind + ' after liftoff: ' + it.launch + ' at ' + iso(clock) + ', liftoff ' + c.utc);
        if (extra.ttl != null && extra.ttl * 1000 > Date.parse(c.utc) - clock + 1000) note('a TTL past liftoff: ' + it.kind + ' ' + it.launch);
      }
      if (it.move) {
        const mk = it.id + '|' + it.launch, list = moveSends.get(mk) || [];
        list.push([it.du, clock]); // when it was first due (a retry goes later), and when it went
        moveSends.set(mk, list);
      }
    }

    // ---- the subscriptions, through the Worker's own sign up code
    for (let i = 0; i < N_PUSH; i++) {
      const p = prefs(), p256dh = b64u(Uint8Array.from({ length: 65 }, (_, j) => (j ? (i * 7 + j) & 255 : 4))), auth = b64u(Uint8Array.from({ length: 16 }, (_, j) => (i + j) & 255));
      const res = await obj.subscribePush({ sub: { endpoint: 'https://push.test/s' + i, keys: { p256dh, auth } }, ...p }, '');
      if (res.status !== 200) assert.fail('sign up ' + i + ': ' + res.status + ' ' + await res.text() + ' ' + JSON.stringify(p.follows));
    }
    for (let i = 0; i < N_EMAIL; i++) { // email: a pending sign up, confirmed by its POST, as a person pressing Confirm (no confirmation email is counted)
      const p = { follows: { l: [], p: [], v: rnd() < 0.5 ? ['spacex'] : [], r: ['fl'] }, scope: 'all', tz: weighted(TZS), types: { d1: true, h1: true, m10: true, move: true, lift: rnd() < 0.5, res: rnd() < 0.5 } };
      await st.put('pend:p' + i, { email: 'fan' + i + '@example.com', ...cleanPrefs(p), th: shaId('ct' + i), exp: clock + PEND_MS });
      const res = await obj.confirm(new Request('https://alerts.example/alerts/confirm', { method: 'POST', body: new URLSearchParams({ i: 'p' + i, t: 'ct' + i }) }), new URL('https://alerts.example/alerts/confirm'), 'POST');
      assert.match(await res.text(), /You are in/);
    }
    const subs0 = st.count('sub:');
    assert.equal(subs0, N_PUSH + N_EMAIL);

    // ---- the run: a tick every minute, the object's alarm between ticks when it set one
    async function invoke(where, fn) {
      outNow = 0; invocations++;
      const a = performance.now();
      await fn();
      maxMs = Math.max(maxMs, performance.now() - a);
      if (outNow > maxOut) { maxOut = outNow; maxOutWhere = where + ' at ' + iso(clock); }
      peakKeys = Math.max(peakKeys, st.size());
      if (invocations % 30 === 0) { // the largest single values: a SQLite backed Durable Object takes 2 MB a value
        peakSent = Math.max(peakSent, JSON.stringify(st.raw('sent') || {}).length);
        peakSnap = Math.max(peakSnap, JSON.stringify(st.raw('snap') || {}).length);
      }
    }
    async function minute() {
      const t = clock;
      await invoke('tick', () => tick(env));
      while (alarmAt != null && alarmAt < t + MIN) { clock = Math.max(alarmAt, clock); alarmAt = null; await invoke('alarm', () => obj.alarm()); }
      clock = t + MIN;
    }
    const END = S + 2 * DAY + 8 * HOUR; // the last launch (storm moves included) has flown and its six hours in the recent list are over
    for (clock = S; clock < END;) await minute();
    const peakSubs = st.count('sub:'), keysAfterRun = st.size();

    // ---- after the launches leave: two later launches stay listed; an hour on the housekeeping prunes, a month on the idle records go
    const LATER = [{ ...LAUNCHES[0], id: 'Z001', t0: END + 40 * DAY, ev: [], st: 'go' }, { ...LAUNCHES[1], id: 'Z002', t0: END + 41 * DAY, ev: [], st: 'go' }];
    feedNow = () => feedAt(clock, LATER);
    for (let i = 0; i < 70; i++) await minute();
    const afterHour = { keys: st.size(), al: st.count('al:'), q: st.count('q:') };
    clock += 31 * DAY;
    for (let i = 0; i < 65; i++) await minute();
    const end = { keys: st.size(), subs: st.count('sub:'), al: st.count('al:'), q: st.count('q:'), ep: st.count('ep:'), em: st.count('em:') };
    const sentObj = st.raw('sent') || {}, log = st.raw('log') || [];

    // ---- the checks
    assert.deepEqual(problems, [], problems.join('\n'));
    assert.ok(maxOut <= MAX_SENDS, 'at most ' + MAX_SENDS + ' outgoing requests in one run; saw ' + maxOut + ' (' + maxOutWhere + ')');
    for (const [day, n] of Object.entries(mailsPerDay)) assert.ok(n <= EMAIL_DAY_MAX, 'emails on ' + day + ': ' + n);
    assert.ok(Object.values(mailsPerDay).some((n) => n === EMAIL_DAY_MAX), 'the email cap was reached on some day, so it was tested: ' + JSON.stringify(mailsPerDay));
    let maxMoves = 0, minGap = Infinity, minSentGap = Infinity;
    for (const list of moveSends.values()) {
      maxMoves = Math.max(maxMoves, list.length);
      for (let i = 1; i < list.length; i++) { minGap = Math.min(minGap, list[i][0] - list[i - 1][0]); minSentGap = Math.min(minSentGap, list[i][1] - list[i - 1][1]); }
    }
    assert.ok(maxMoves <= MOVES_MAX, 'at most ' + MOVES_MAX + ' scrub, slip or hold messages per subscription per launch; saw ' + maxMoves);
    assert.ok(minGap >= MOVE_GAP_MS, 'move messages to one subscription about one launch due at least ' + MOVE_GAP_MS / MIN + ' minutes apart; saw ' + minGap / 1000 + ' s');
    assert.ok(moveSends.size > 0 && (perKind.scrub || 0) > 0, 'the storm sent scrubs');
    // a burst (five changes in 12 minutes) is one message now and one per ten minutes after: at most three to one person, each with the newest change
    const burstIds = new Set(STORM.filter((x) => x.storm === 'burst').map((x) => x.id));
    for (const [mk, list] of moveSends) if (burstIds.has(mk.split('|')[1])) assert.ok(list.length <= 3, 'a burst of five changes in 12 minutes: ' + list.length + ' messages to ' + mk);
    // the queue drains: every alert queued was sent, dropped or replaced by a newer one, and nothing is left
    assert.equal(end.q, 0, 'the queue is empty');
    assert.equal(enqueued, drainDeq + replaced, 'every queued alert left the queue through a send, a drop or a newer message');
    // storage stays bounded
    assert.equal(afterHour.al, 0, 'no record of who was alerted about launches that left');
    assert.ok(Object.keys(sentObj).every((id) => id === 'Z001' || id === 'Z002'), 'sent keeps only listed launches: ' + Object.keys(sentObj).slice(0, 5));
    assert.ok(log.length <= 50, 'the run log is kept to 50');
    assert.ok(end.subs < subs0, 'subscriptions left with nothing to follow were deleted after 30 days idle');
    assert.equal(end.ep + end.em, end.subs, 'one index key per subscription, none orphaned');
    assert.ok(end.keys <= 2 * end.subs + 10, 'storage is the subscriptions and their index, plus a few keys: ' + end.keys + ' keys for ' + end.subs + ' subscriptions');
    assert.ok(peakSent < 2e6 && peakSnap < 2e6, 'each stored value under 2 MB: sent ' + peakSent + ', snap ' + peakSnap);
    const total = sends.length, secs = (performance.now() - t0) / 1000;

    // ---- the summary
    const rows = [
      ['subscriptions', `${N_PUSH} push, ${N_EMAIL} email`],
      ['launches', `${LAUNCHES.length} over 2 days, ${STORM.length} in the storm`],
      ['simulated time', `${Math.round((END - S) / HOUR)} h, then 2 h and a month on`],
      ['runs', `${invocations} invocations, ${runs} drain runs`],
      ['messages sent', `${total} (${Object.entries(perKind).sort().map(([k, v]) => k + ' ' + v).join(', ')})`],
      ['push 503s retried', String(failed503)],
      ['emails per day', Object.entries(mailsPerDay).map(([d, n]) => d + ' ' + n).join(', ') + ` (cap ${EMAIL_DAY_MAX})`],
      ['peak queue', String(peakQ)],
      ['longest drain', `${longest} runs in a row, ${Math.round(maxWait / 1000)} s at most from due to sent`],
      ['most requests in one run', `${maxOut} (cap ${MAX_SENDS})`],
      ['slowest run', `${Math.round(maxMs)} ms on this machine`],
      ['move messages', `${moveSends.size} subscriptions and launches, at most ${maxMoves} each (cap ${MOVES_MAX}), due at least ${Math.round(minGap / MIN)} min apart (sent at least ${(minSentGap / MIN).toFixed(1)} min apart: the first waited in the queue)`],
      ['largest stored values', `sent ${Math.round(peakSent / 1024)} KB, snap ${Math.round(peakSnap / 1024)} KB (limit 2 MB a value)`],
      ['storage keys', `peak ${peakKeys}, after the run ${keysAfterRun}, a month later ${end.keys} (${end.subs} subscriptions of ${peakSubs})`],
      ['test time', secs.toFixed(1) + ' s'],
    ];
    console.log('\nAlert Worker load test\n' + rows.map(([a, b]) => '  ' + a.padEnd(26) + b).join('\n') + '\n');
  } finally {
    globalThis.Date = RealDate;
    delete globalThis.crypto.subtle;
    assert.equal(globalThis.crypto.subtle, realSubtle);
    globalThis.fetch = realFetch;
  }
});
