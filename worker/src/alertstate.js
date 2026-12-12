// Launch alerts: one Durable Object (AlertState) keeps the subscriptions and sends the alerts. Every minute the cron in index.js hands it the
// feed the FeedState object holds; it compares that copy with the last one it saw (alerts.js: changes), adds the reminders that are due
// and Go outside, and sends at once. Nothing is scheduled ahead from an old time, so a slip or scrub can never leave an alert firing at the
// old time. Sends go through a queue in storage: at most MAX_SENDS per run (the Free plan allows 50 outgoing requests), the rest by the
// object's alarm a second later; a failed send waits and tries again while the alert is still true.
//
// What is stored, and nothing else (the Privacy page says the same; tests/test_info_pages.py checks it):
//   sub:<id>   a subscription: push (the browser's endpoint and its two keys) or email (the address, confirmed), what it follows
//              (launch ids, pads, providers), which kinds of alert, Starlink muted or not, the ZIP code with its latitude and longitude
//              (only for Go outside), the time zone the times are written in, and when it was made. Deleted on unsubscribe, when the
//              push service says it is gone (404 or 410), or when nothing it follows is left for 30 days.
//   pend:<id>  an email sign up waiting for its confirmation, deleted when confirmed or after 48 hours
//   ep:, em:   an index from a hash of the endpoint or address to the subscription, so a second sign up updates the first
//   rl:        counts per hashed IP address and day for the email form, deleted the next day
//   snap, sent, q:, mailday   the last copy of the launches, what was already sent per launch, the send queue and today's email count
import { KINDS, DEFAULT_ON, PRE, snapshot, wants, changes, due, goOutside, goWindow, mayBeSeen, moveOk, message, pushPayload } from './alerts.js';
import { sendPush, pushEndpointOk, b64u } from './push.js';

export const MAX_SENDS = 40;
export const RETRY_MS = 30 * 1000;
export const MAX_TRIES = 4;
export const PEND_MS = 48 * 3600 * 1000;
export const IDLE_MS = 30 * 86400 * 1000;
export const NWS_EVERY_MS = 30 * 60 * 1000;
export const EMAIL_DAY_MAX = 100; // Resend's free plan
export const SIGNUPS_PER_IP = 5; // email sign ups per IP address a day
export const CONFIRMS_PER_ADDRESS = 3; // confirmation emails per address a day
const DAY = 86400000;
const UA = 'astro-radar-alerts (github.com/SergiusCommodus/astro-radar)';

const te = new TextEncoder();
async function sha(s) { return b64u(new Uint8Array(await crypto.subtle.digest('SHA-256', te.encode(String(s))))).slice(0, 32); }
function rand(n = 16) { return b64u(crypto.getRandomValues(new Uint8Array(n))); }
const json = (body, status = 200, headers = {}) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...headers } });

// what the page may send, checked field by field
const ID = /^[A-Za-z0-9_-]{1,64}$/, PAD = /^pad[A-Za-z0-9]{1,20}$/, PROV = /^[a-z0-9-]{1,32}$/;
export function cleanPrefs(b) {
  const list = (a, re) => (Array.isArray(a) ? [...new Set(a.filter((x) => typeof x === 'string' && re.test(x)))].slice(0, 100) : []);
  const f = (b && b.follows) || {};
  const follows = { l: list(f.l, ID), p: list(f.p, PAD), v: list(f.v, PROV) };
  const t = (b && b.types) || {};
  const types = {};
  for (const k of KINDS) types[k] = typeof t[k] === 'boolean' ? t[k] : DEFAULT_ON[k];
  let zip = null;
  const z = b && b.zip;
  if (z && /^\d{5}$/.test(String(z.zip)) && Math.abs(z.lat) <= 90 && Math.abs(z.lon) <= 180 && typeof z.lat === 'number' && typeof z.lon === 'number') {
    zip = { zip: String(z.zip), lat: Math.round(z.lat * 1e4) / 1e4, lon: Math.round(z.lon * 1e4) / 1e4 };
  }
  if (!zip) types.go = false; // Go outside needs a ZIP
  let tz = typeof (b && b.tz) === 'string' && b.tz.length <= 64 ? b.tz : 'America/New_York';
  try { new Intl.DateTimeFormat('en-US', { timeZone: tz }); } catch { tz = 'America/New_York'; }
  const scope = b && b.scope === 'all' ? 'all' : 'sky';
  return { follows, types, mute: !!(b && b.mute), zip, tz, scope };
}
const nothing = (f) => !f.l.length && !f.p.length && !f.v.length;
const EMAIL = /^[^\s@<>()",;:]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}$/;

function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
// the small pages a link in an email opens: a GET only shows a button (mail scanners open links), the change is the POST
function page(title, text, form) {
  return new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>${esc(title)} · Astro Radar</title><style>body{margin:0;background:#04050C;color:#E8ECF8;font:17px/1.5 system-ui,sans-serif}
main{max-width:34rem;margin:0 auto;padding:48px 16px}h1{font-size:28px;margin:0 0 12px}p{color:#B8C0D8}button{font:inherit;font-weight:600;min-height:48px;padding:0 22px;border:0;border-radius:24px;background:#5B8DEF;color:#fff;cursor:pointer}a{color:#9EC1FF}</style></head>
<body><main><h1>${esc(title)}</h1><p>${text}</p>${form || ''}<p><a href="https://astroradar.io/">Astro Radar</a></p></main></body></html>`,
  { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer',
    'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'" } });
}
const mask = (e) => String(e).replace(/^(.)[^@]*(@.*)$/, '$1***$2');

export class AlertState {
  constructor(ctx, env) {
    this.ctx = ctx;
    this.env = env;
    this.nws = new Map();
    this.vis = new Map();
  }

  get pushOn() { return !!(this.env.VAPID_PUBLIC && this.env.VAPID_PRIVATE); }
  get emailOn() { return !!(this.env.RESEND_KEY && this.env.MAIL_FROM && this.env.MAIL_POSTAL); }
  base(url) { return (this.env.ALERTS_ORIGIN || (url && url.origin) || '').replace(/\/$/, '') + '/alerts'; }
  get site() { return this.env.SITE_URL || 'https://astroradar.io/'; }

  async fetch(request) {
    const url = new URL(request.url), path = url.pathname.replace(/^\/alerts/, '') || '/', m = request.method;
    try {
      if (path === '/config' && m === 'GET') return json({ push: this.pushOn, key: this.pushOn ? this.env.VAPID_PUBLIC : null, email: this.emailOn });
      if (path === '/feed' && m === 'POST') { const b = await request.json(); return json(await this.onFeed(b.feed, b.source, Date.now())); }
      if (path === '/push' && m === 'POST') return await this.subscribePush(await request.json());
      if (path === '/me') return await this.me(request, m);
      if (path === '/email' && m === 'POST') return await this.subscribeEmail(await request.json(), request.headers.get('CF-Connecting-IP') || '', url);
      if (path === '/confirm') return await this.confirm(request, url, m);
      if (path === '/off') return await this.off(request, url, m);
      if (path === '/status' && m === 'GET') return json(await this.status());
    } catch (err) {
      return json({ error: 'bad request' }, 400);
    }
    return json({ error: 'not found' }, 404);
  }

  async alarm() { await this.drain(Date.now()); }

  // ---- subscriptions

  async subscribePush(b) {
    if (!this.pushOn) return json({ error: 'push is off' }, 503);
    const s = b && b.sub;
    if (!s || typeof s.endpoint !== 'string' || s.endpoint.length > 1024 || !s.keys || typeof s.keys.p256dh !== 'string' || typeof s.keys.auth !== 'string'
      || !pushEndpointOk(s.endpoint, String(this.env.PUSH_TEST_HOSTS || '').split(',').filter(Boolean))) return json({ error: 'bad subscription' }, 400);
    const prefs = cleanPrefs(b);
    if (nothing(prefs.follows)) return json({ error: 'nothing to follow' }, 400);
    const st = this.ctx.storage, epKey = 'ep:' + await sha(s.endpoint);
    const old = await st.get(epKey);
    const id = rand(12), token = rand(24);
    if (old) { // the same browser again: a new token, the old record gone; what it was alerted about moves to the new one
      for (const [k, v] of await st.list({ prefix: 'al:' + old + ':' })) await st.put('al:' + id + k.slice(3 + old.length), v);
      await this.drop(old);
    }
    const rec = { via: 'push', push: { endpoint: s.endpoint, keys: { p256dh: s.keys.p256dh, auth: s.keys.auth } }, ep: epKey, th: await sha(token), ...prefs, made: Date.now(), seen: Date.now() };
    await st.put('sub:' + id, rec);
    await st.put(epKey, id);
    return json({ token: id + '.' + token, prefs: this.view(rec) });
  }

  async auth(request) {
    const h = request.headers.get('Authorization') || '';
    const mm = /^Bearer ([A-Za-z0-9_-]{1,40})\.([A-Za-z0-9_-]{1,64})$/.exec(h);
    if (!mm) return null;
    const rec = await this.ctx.storage.get('sub:' + mm[1]);
    if (!rec || !rec.th || rec.th !== await sha(mm[2])) return null;
    return { id: mm[1], rec };
  }

  view(rec) { return { via: rec.via, follows: rec.follows, types: rec.types, mute: rec.mute, scope: rec.scope || 'sky', zip: rec.zip ? rec.zip.zip : null }; }

  // the browser's own subscription: read it, change what it follows (and send its current endpoint, which can change), or delete it
  async me(request, m) {
    const a = await this.auth(request);
    if (!a) return json({ error: 'unknown' }, 404); // the page then forgets it and offers the bell again
    if (m === 'GET') return json(this.view(a.rec));
    if (m === 'DELETE') { await this.drop(a.id); return json({ ok: true }); }
    if (m === 'PUT') {
      const b = await request.json(), prefs = cleanPrefs(b), rec = { ...a.rec, ...prefs, seen: Date.now(), idle: null };
      if (nothing(prefs.follows)) { await this.drop(a.id); return json({ ok: true, deleted: true }); }
      const s = b.sub;
      if (s && typeof s.endpoint === 'string' && s.endpoint !== rec.push.endpoint && s.keys && pushEndpointOk(s.endpoint, String(this.env.PUSH_TEST_HOSTS || '').split(',').filter(Boolean))) {
        await this.ctx.storage.delete(rec.ep);
        rec.push = { endpoint: s.endpoint, keys: { p256dh: String(s.keys.p256dh), auth: String(s.keys.auth) } };
        rec.ep = 'ep:' + await sha(s.endpoint);
        await this.ctx.storage.put(rec.ep, a.id);
      }
      await this.ctx.storage.put('sub:' + a.id, rec);
      return json({ ok: true, prefs: this.view(rec) });
    }
    return json({ error: 'method' }, 405);
  }

  async drop(id) {
    const st = this.ctx.storage, rec = await st.get('sub:' + id);
    if (rec && rec.ep) await st.delete(rec.ep);
    if (rec && rec.em) await st.delete(rec.em);
    for (const k of (await st.list({ prefix: 'al:' + id + ':' })).keys()) await st.delete(k);
    await st.delete('sub:' + id);
  }

  // email: a sign up only sends a confirmation; nothing is followed until the person presses Confirm in it. The answer is the same
  // whether or not the address is known, so the form cannot be used to find out who has signed up.
  async subscribeEmail(b, ip, url) {
    if (!this.emailOn) return json({ error: 'email is off' }, 503);
    const email = String((b && b.email) || '').trim().toLowerCase();
    if (email.length > 254 || !EMAIL.test(email)) return json({ error: 'bad address' }, 400);
    const prefs = cleanPrefs(b);
    if (nothing(prefs.follows)) return json({ error: 'nothing to follow' }, 400);
    const st = this.ctx.storage, day = new Date().toISOString().slice(0, 10);
    const ipKey = 'rl:' + await sha('ip|' + ip + '|' + day), emKey = 'rl:' + await sha('em|' + email + '|' + day);
    const ipN = (await st.get(ipKey)) || { d: day, n: 0 }, emN = (await st.get(emKey)) || { d: day, n: 0 };
    if (ipN.n >= SIGNUPS_PER_IP) return json({ error: 'too many' }, 429, { 'Retry-After': '3600' });
    ipN.n++;
    await st.put(ipKey, ipN);
    if (emN.n >= CONFIRMS_PER_ADDRESS) return json({ ok: true }); // quietly: no more mail to this address today
    emN.n++;
    await st.put(emKey, emN);
    const pid = rand(12), ct = rand(24);
    await st.put('pend:' + pid, { email, ...prefs, th: await sha(ct), exp: Date.now() + PEND_MS });
    const link = this.base(url) + '/confirm?i=' + pid + '&t=' + ct;
    await this.mail(email, 'Confirm your Astro Radar launch alerts',
      'Someone, we hope you, asked Astro Radar to email launch alerts to this address.\n\nConfirm here: ' + link
      + '\n\nIf it was not you, ignore this email: nothing is sent and the request is deleted in 48 hours.',
      null);
    return json({ ok: true });
  }

  async confirm(request, url, m) {
    const form = m === 'POST' ? Object.fromEntries(await request.formData()) : {};
    const pid = form.i || url.searchParams.get('i') || '', ct = form.t || url.searchParams.get('t') || '';
    const st = this.ctx.storage, p = /^[A-Za-z0-9_-]{1,40}$/.test(pid) ? await st.get('pend:' + pid) : null;
    if (!p || p.th !== await sha(ct) || p.exp < Date.now()) return page('This link has expired', 'Sign up again from the bell on astroradar.io.');
    if (m !== 'POST') {
      return page('Confirm launch alerts', 'Send launch alerts to ' + esc(mask(p.email)) + '?',
        `<form method="post"><input type="hidden" name="i" value="${esc(pid)}"><input type="hidden" name="t" value="${esc(ct)}"><button>Confirm</button></form>`);
    }
    await st.delete('pend:' + pid);
    const emKey = 'em:' + await sha(p.email), have = await st.get(emKey);
    let rec = have ? await st.get('sub:' + have) : null, id = have;
    const prefs = { follows: p.follows, types: p.types, mute: p.mute, zip: p.zip, tz: p.tz, scope: p.scope };
    if (rec) { // a second sign up adds to what the address follows
      const u = (a, b2) => [...new Set([...(a || []), ...(b2 || [])])].slice(0, 100);
      rec.follows = { l: u(rec.follows.l, prefs.follows.l), p: u(rec.follows.p, prefs.follows.p), v: u(rec.follows.v, prefs.follows.v) };
      Object.assign(rec, { types: prefs.types, mute: prefs.mute, zip: prefs.zip || rec.zip, tz: prefs.tz, scope: prefs.scope, seen: Date.now() });
    } else {
      id = rand(12);
      rec = { via: 'email', email: p.email, em: emKey, off: rand(24), ...prefs, made: Date.now(), seen: Date.now() };
      await st.put(emKey, id);
    }
    await st.put('sub:' + id, rec);
    return page('You are in', 'Launch alerts will come to ' + esc(mask(p.email)) + '. Every email has an unsubscribe link that deletes the address.');
  }

  // unsubscribe: the mail client's one click POST (RFC 8058) or the button on the page a link opens. Deletes the record.
  async off(request, url, m) {
    let form = {};
    if (m === 'POST') { try { form = Object.fromEntries(await request.formData()); } catch { form = {}; } }
    const id = form.i || url.searchParams.get('i') || '', t = form.t || url.searchParams.get('t') || '';
    const st = this.ctx.storage, rec = /^[A-Za-z0-9_-]{1,40}$/.test(id) ? await st.get('sub:' + id) : null;
    const okTok = rec && rec.off && rec.off === t;
    if (m === 'POST') {
      if (okTok) await this.drop(id);
      return page('You are unsubscribed', 'Your address and your alert settings are deleted. No more launch alerts will come.');
    }
    if (!okTok) return page('You are unsubscribed', 'There are no launch alerts for this link any more.');
    return page('Stop launch alerts?', 'Stop launch alerts to ' + esc(mask(rec.email)) + ' and delete the address.',
      `<form method="post"><input type="hidden" name="i" value="${esc(id)}"><input type="hidden" name="t" value="${esc(t)}"><button>Unsubscribe</button></form>`);
  }

  // ---- the feed, every minute

  async onFeed(feed, source, now) {
    if (!feed || !Array.isArray(feed.launches)) return { ok: false };
    const st = this.ctx.storage;
    const prev = await st.get('snap'), snap = snapshot(feed);
    const sent = (await st.get('sent')) || {};
    const subs = await st.list({ prefix: 'sub:' });
    const out = [];
    const alerted = new Set([...(await st.list({ prefix: 'al:' })).keys()].map((k) => k.slice(3)));
    const marks = [];
    const add = (kind, L, m, exp, from) => {
      const isMove = kind === 'scrub' || kind === 'later' || kind === 'earlier' || kind === 'hold';
      for (const [key, rec] of subs) {
        if (!rec.types || !rec.types[isMove ? 'move' : kind]) continue;
        if (!wants(rec, L)) continue;
        const id = key.slice(4);
        if (PRE.has(kind) && !mayBeSeen(rec, L)) continue;
        if (isMove && !moveOk(rec, L, from, alerted.has(id + ':' + L.id), now)) continue;
        if (PRE.has(kind)) marks.push([id, L]);
        out.push({ id, kind, launch: L.id, m: m(rec), exp, tag: 'launch-' + L.id });
      }
    };
    const base = this.site;
    // what changed since the last copy (not against the GitHub copy, which can be half an hour older than the one before it)
    if (prev && source !== 'fallback') {
      for (const c of changes(prev, feed, now)) {
        const s = (sent[c.L.id] = sent[c.L.id] || {}), ev = (s.ev = s.ev || {}), k = c.k + '|' + c.L.utc + '|' + (c.from || '');
        if (ev[k]) continue;
        ev[k] = now;
        add(c.k, c.L, (rec) => message(c.k, c.L, rec, { by: c.by, res: c.res, base }), null, c.from);
      }
    }
    // the reminders that are due, and Go outside
    for (const L of feed.launches) {
      const s = (sent[L.id] = sent[L.id] || {});
      for (const kind of due(L, s, now)) { s[kind] = L.utc; add(kind, L, (rec) => message(kind, L, rec, { base }), Date.parse(L.utc)); }
      if (goWindow(L, now)) {
        const done = (s.go = s.go || {});
        for (const [key, rec] of subs) {
          const id = key.slice(4);
          if (done[id] === L.utc || !rec.types || !rec.types.go || !rec.zip || !wants(rec, L)) continue;
          const clouds = await this.clouds(rec.zip, L.utc, now);
          if (clouds === undefined) continue; // no answer yet: try again next minute, while the window lasts
          const g = this.goFor(L, rec.zip, clouds);
          done[id] = L.utc; // decided for this time: yes or no, once
          if (g.ok) out.push({ id, kind: 'go', launch: L.id, m: message('go', L, rec, { k: g.k, clouds, base }), exp: Date.parse(L.utc), tag: 'launch-' + L.id });
        }
      }
    }
    // keep sent only for launches still listed
    for (const id of Object.keys(sent)) if (!snap.l[id] && !snap.r[id]) delete sent[id];
    await st.put('snap', snap);
    await st.put('sent', sent);
    for (const [id, L] of marks) await st.put('al:' + id + ':' + L.id, L.utc);
    for (const it of out) await this.enqueue(it, now);
    if (!(await st.get('cleanAt')) || now - (await st.get('cleanAt')) > 3600000) await this.clean(snap, now);
    const r = await this.drain(now);
    return { ok: true, queued: out.length, ...r };
  }

  // the model's answer for one launch, ZIP and cloud cover (kept for the run: Go outside is asked once a minute in its window)
  goFor(L, zip, clouds) {
    const k = L.id + '|' + L.utc + '|' + zip.zip + '|' + clouds;
    if (!this.vis.has(k)) { if (this.vis.size > 500) this.vis.clear(); this.vis.set(k, goOutside(L, zip, clouds)); }
    return this.vis.get(k);
  }

  // the NWS sky cover forecast at the launch time for a ZIP's point: a number, null when the NWS has none (outside the US, or no
  // forecast that far), undefined when it could not be asked this time. One forecast per point every 30 minutes.
  async clouds(zip, utc, now) {
    const k = zip.lat.toFixed(2) + ',' + zip.lon.toFixed(2);
    let c = this.nws.get(k);
    if (!c || now - c.at > NWS_EVERY_MS) {
      try {
        const opt = { headers: { 'User-Agent': UA, Accept: 'application/geo+json' }, signal: AbortSignal.timeout(6000) };
        const p = await fetch('https://api.weather.gov/points/' + zip.lat.toFixed(4) + ',' + zip.lon.toFixed(4), opt);
        if (p.status === 404) c = { at: now, v: [] };
        else {
          if (!p.ok) throw new Error('nws');
          const g = await fetch((await p.json()).properties.forecastGridData, opt);
          if (!g.ok) throw new Error('nws');
          c = { at: now, v: (((await g.json()).properties.skyCover || {}).values) || [] };
        }
        this.nws.set(k, c);
      } catch { return undefined; }
    }
    const t = Date.parse(utc);
    for (const x of c.v) {
      const [s, d] = String(x.validTime).split('/'), a = Date.parse(s);
      const mm = /^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?$/.exec(d || ''), len = mm ? ((+mm[1] || 0) * 86400 + (+mm[2] || 0) * 3600 + (+mm[3] || 0) * 60) * 1000 : 3600000;
      if (t >= a && t < a + len && typeof x.value === 'number') return Math.round(x.value);
    }
    return null;
  }

  // ---- the queue

  async enqueue(it, at) {
    this.seq = ((this.seq || 0) + 1) % 1e6; // in the order queued, within the same millisecond
    const key = 'q:' + String(at).padStart(15, '0') + ':' + String(this.seq).padStart(6, '0') + rand(4);
    await this.ctx.storage.put(key, { ...it, at, tries: it.tries || 0 });
  }

  // still true? A reminder or Go outside stops being true at liftoff; the newest copy of the launches decides
  async stillTrue(it, now) {
    if (!PRE.has(it.kind)) return true;
    if (it.exp && now >= it.exp) return false;
    const snap = await this.ctx.storage.get('snap');
    const L = snap && snap.l[it.launch];
    if (!L) return false;
    return L.st !== 'flight' && Date.parse(L.utc) > now;
  }

  async drain(now) {
    const st = this.ctx.storage;
    const q = await st.list({ prefix: 'q:', limit: 400 });
    let sent = 0, dropped = 0, failed = 0, next = null;
    for (const [key, it] of q) {
      if (it.at > now) { next = next == null ? it.at : Math.min(next, it.at); continue; }
      if (sent + failed >= MAX_SENDS) { next = now + 1000; break; }
      await st.delete(key);
      const rec = await st.get('sub:' + it.id);
      if (!rec || !(await this.stillTrue(it, now))) { dropped++; continue; }
      let status = 0;
      try {
        if (rec.via === 'push') {
          const ttl = PRE.has(it.kind) ? Math.max(0, (it.exp - now) / 1000) : 6 * 3600;
          status = await sendPush(rec.push, pushPayload(it.m, it.tag), this.env, { ttl, topic: (it.tag || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 32) });
        } else {
          status = await this.alertMail(rec, it.id, it.m);
        }
      } catch { status = 0; }
      if (status >= 200 && status < 300) { sent++; continue; }
      if (rec.via === 'push' && (status === 404 || status === 410)) { await this.drop(it.id); dropped++; continue; }
      if (status === 'cap') { dropped++; continue; }
      failed++;
      if (status >= 400 && status < 500 && status !== 429) continue; // a message the service will never take
      const tries = it.tries + 1, at = now + RETRY_MS * 2 ** (tries - 1);
      if (tries < MAX_TRIES && (!PRE.has(it.kind) || at < it.exp)) await this.enqueue({ ...it, tries }, at);
    }
    const log = (await st.get('log')) || [];
    if (sent || dropped || failed) { log.push({ at: now, sent, dropped, failed }); await st.put('log', log.slice(-50)); }
    if (next != null && this.ctx.storage.setAlarm) await this.ctx.storage.setAlarm(Math.max(next, now + 1000));
    return { sent, dropped, failed };
  }

  // ---- email through Resend

  async mail(to, subject, text, unsub) {
    const st = this.ctx.storage, day = new Date().toISOString().slice(0, 10);
    const md = (await st.get('mailday')) || { d: day, n: 0 };
    if (md.d !== day) { md.d = day; md.n = 0; }
    const cap = Number(this.env.EMAIL_DAY_MAX) || EMAIL_DAY_MAX;
    if (md.n >= cap) return 'cap';
    md.n++;
    await st.put('mailday', md);
    const foot = '\n\n--\nAstro Radar, ' + this.env.MAIL_POSTAL + (unsub ? '\nYou get this because you asked for launch alerts at astroradar.io. Unsubscribe: ' + unsub : '');
    const body = { from: this.env.MAIL_FROM, to: [to], subject, text: text + foot };
    if (unsub) body.headers = { 'List-Unsubscribe': '<' + unsub + '>', 'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click' };
    const res = await fetch(this.env.RESEND_URL || 'https://api.resend.com/emails', { method: 'POST', signal: AbortSignal.timeout(8000),
      headers: { Authorization: 'Bearer ' + this.env.RESEND_KEY, 'Content-Type': 'application/json', 'User-Agent': UA }, body: JSON.stringify(body) });
    return res.status;
  }

  alertMail(rec, id, m) {
    const unsub = this.base(null) + '/off?i=' + id + '&t=' + rec.off;
    return this.mail(rec.email, m.title, m.body + '\n\n' + m.url, unsub);
  }

  // ---- housekeeping, once an hour

  async clean(snap, now) {
    const st = this.ctx.storage, live = new Set([...Object.keys(snap.l), ...Object.keys(snap.r)]);
    const any = live.size > 0;
    for (const [key, rec] of await st.list({ prefix: 'sub:' })) {
      if (any && rec.follows.l.some((id) => !live.has(id))) { // a launch that left the list: nothing more to say about it
        rec.follows.l = rec.follows.l.filter((id) => live.has(id));
        if (nothing(rec.follows)) rec.idle = rec.idle || now;
        await st.put(key, rec);
      }
      if (nothing(rec.follows) && now - (rec.idle || rec.seen || rec.made) > IDLE_MS) await this.drop(key.slice(4));
    }
    for (const key of (await st.list({ prefix: 'al:' })).keys()) if (!live.has(key.split(':').slice(2).join(':'))) await st.delete(key);
    for (const [key, p] of await st.list({ prefix: 'pend:' })) if (p.exp < now) await st.delete(key);
    const day = new Date(now).toISOString().slice(0, 10);
    for (const [key, r] of await st.list({ prefix: 'rl:' })) if (r.d !== day) await st.delete(key);
    await st.put('cleanAt', now);
  }

  async status() {
    const st = this.ctx.storage, subs = await st.list({ prefix: 'sub:' }), q = await st.list({ prefix: 'q:' });
    let push = 0, email = 0;
    for (const [, r] of subs) { if (r.via === 'push') push++; else email++; }
    return { push, email, queued: q.size, log: ((await st.get('log')) || []).slice(-10), mail: (await st.get('mailday')) || null };
  }
}
