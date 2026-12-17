// The Worker's request handling: CORS, the 5 minute edge cache with stale while revalidate, and the call to the FeedState Durable Object
// (state.js) that owns the upstream budget. Everything the platform provides (cache, clock) is passed in so the tests can fake it.

import { sightings } from './sightings.js';

export const FRESH_MS = 5 * 60 * 1000; // served straight from the edge cache this long
export const STALE_MAX_MS = 60 * 60 * 1000; // up to here a stale copy is served at once while a refresh runs behind it
const RECHECK_MS = 30 * 1000; // a stale copy is not revalidated more often than this
const FEED_PATHS = new Set(['/', '/feed', '/feed.json', '/launches.json']);
const ORIGINS = ['https://astroradar.io', 'https://www.astroradar.io'];
const LOCAL = /^https?:\/\/(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/;

function allowedOrigin(origin, env) {
  if (!origin) return null;
  if (ORIGINS.includes(origin) || LOCAL.test(origin)) return origin;
  const extra = String((env && env.ALLOWED_ORIGINS) || '').split(',').map((s) => s.trim()).filter(Boolean);
  return extra.includes(origin) ? origin : null;
}

function corsHeaders(request, env) {
  const origin = allowedOrigin(request.headers.get('Origin'), env);
  const h = { Vary: 'Origin' };
  if (origin) h['Access-Control-Allow-Origin'] = origin;
  return h;
}

function reply(request, status, body, headers) {
  return new Response(request.method === 'HEAD' ? null : body, { status, headers });
}

export async function handle(request, env, ctx, deps = {}) {
  const cache = deps.cache || caches.default;
  const now = deps.now || Date.now;
  const url = new URL(request.url);
  const cors = corsHeaders(request, env);
  if (url.pathname === '/sightings') return sightings(request, env, cors, now); // opt in sightings (sightings.js)

  // launch alerts (alertstate.js): the bell's calls, and the confirm and unsubscribe pages an email links to
  if (url.pathname === '/alerts' || url.pathname.startsWith('/alerts/')) return alerts(request, env, cors, url);
  // the error log (errorlog.js): the page's script errors in, a summary out for the weekly check
  if (url.pathname === '/errors' || url.pathname === '/errors/summary') return errors(request, env, cors, url);

  if (request.method === 'OPTIONS') {
    return new Response(null, { status: 204, headers: { ...cors, 'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400' } });
  }
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    return reply(request, 405, 'Method not allowed', { ...cors, Allow: 'GET, HEAD, OPTIONS' });
  }
  if (url.pathname === '/healthz') return reply(request, 200, '{"ok":true}', { ...cors, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  if (!FEED_PATHS.has(url.pathname)) return reply(request, 404, 'Not found', cors);

  const key = new Request(new URL('/__feed', url.origin).toString());
  const stub = () => env.FEED_STATE.get(env.FEED_STATE.idFromName('feed'));

  // The feed as the browser gets it: the body, and how old the data is. A copy in the cache carries when it was fetched upstream
  // (X-Feed-Fetched) and when it was last checked (X-Feed-Checked).
  const out = (text, fetchedAt, status, source = 'upstream', extra = {}) => reply(request, 200, text, {
    ...cors, ...extra,
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'public, max-age=30, stale-while-revalidate=300',
    'X-Feed-Status': status, 'X-Feed-Source': source, 'X-Feed-Generated': new Date(fetchedAt).toISOString(),
  });

  // ask the Durable Object for a refresh and keep what comes back in the edge cache
  async function refresh() {
    let r;
    try {
      const res = await stub().fetch('https://feed-state/refresh', { method: 'POST' });
      r = await res.json();
    } catch {
      return null;
    }
    if (!r || !r.feed) return null;
    const stale = r.status === 'stale';
    const text = JSON.stringify(stale ? { ...r.feed, stale: true } : r.feed);
    const stored = new Response(text, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=86400',
      'X-Feed-Fetched': String(r.fetchedAt), 'X-Feed-Checked': String(now()), 'X-Feed-Status': stale ? 'stale' : 'ok',
      'X-Feed-Source': r.source || 'upstream' } });
    const put = cache.put(key, stored);
    if (ctx && ctx.waitUntil) ctx.waitUntil(put); else await put;
    return { text, fetchedAt: r.fetchedAt, status: stale ? 'stale' : r.status, source: r.source || 'upstream' };
  }

  const hit = await cache.match(key);
  if (hit) {
    const fetchedAt = Number(hit.headers.get('X-Feed-Fetched'));
    const checkedAt = Number(hit.headers.get('X-Feed-Checked')) || fetchedAt;
    const age = now() - fetchedAt;
    const text = await hit.text();
    const hitStale = hit.headers.get('X-Feed-Status') === 'stale';
    const source = hit.headers.get('X-Feed-Source') || 'upstream';
    if (age <= FRESH_MS && !hitStale) return out(text, fetchedAt, 'hit', source);
    if (age <= STALE_MAX_MS) {
      // stale while revalidate: answer now, refresh behind it (not more than every 30 seconds)
      if (now() - checkedAt > RECHECK_MS) {
        const work = refresh();
        if (ctx && ctx.waitUntil) ctx.waitUntil(work); else await work;
      }
      return out(text, fetchedAt, 'stale-while-revalidate', source);
    }
    const fresh = await refresh();
    if (fresh) return out(fresh.text, fresh.fetchedAt, fresh.status, fresh.source);
    return out(text, fetchedAt, 'stale', source); // the last good data, even this old
  }

  const fresh = await refresh();
  if (fresh) return out(fresh.text, fresh.fetchedAt, fresh.status, fresh.source);
  return reply(request, 503, '{"error":"no launch data yet"}', { ...cors, 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'Retry-After': '120' });
}

async function errors(request, env, cors, url) {
  if (!env.ERROR_LOG) return new Response('Not found', { status: 404, headers: cors });
  if (request.method === 'OPTIONS') {
    return new Response(null, { status: 204, headers: { ...cors, 'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '86400' } });
  }
  // reports come from the site only; the summary needs the key (checked in the object, which answers 404 without it)
  if (url.pathname === '/errors' && (request.method !== 'POST' || !cors['Access-Control-Allow-Origin'])) {
    return new Response('Forbidden', { status: request.method === 'POST' ? 403 : 405, headers: cors });
  }
  const res = await env.ERROR_LOG.get(env.ERROR_LOG.idFromName('errors')).fetch(request);
  const h = new Headers(res.headers);
  for (const [k, v] of Object.entries(cors)) h.set(k, v);
  return new Response(res.body, { status: res.status, headers: h });
}

// the weekly count for George (Phase 19 B3, docs/WEEKLY.md): how many push and email subscriptions exist, two numbers and nothing about
// anyone (no follows, ZIPs, addresses or log). Only a GET with STATS_KEY as a bearer token gets it; without the key set, or with a wrong one,
// the path answers 404 as if it did not exist. The key is a Worker secret George sets (npx wrangler secret put STATS_KEY).
async function alertCount(request, env) {
  const key = (env.STATS_KEY || '').trim(), m = /^bearer\s+(\S+)\s*$/i.exec(request.headers.get('Authorization') || ''), got = m ? m[1] : '';
  const nope = () => new Response('Not found', { status: 404, headers: { 'Cache-Control': 'no-store' } });
  if (!env.ALERT_STATE || !key || !got || request.method !== 'GET') return nope();
  let diff = got.length ^ key.length;   // compare every character, so the time taken says nothing about how much matched
  for (let i = 0; i < key.length; i++) diff |= key.charCodeAt(i) ^ (got.charCodeAt(i) || 0);
  if (diff) return nope();
  const stub = env.ALERT_STATE.get(env.ALERT_STATE.idFromName('alerts'));
  let s;
  try {
    const r = await stub.fetch(new Request('https://alerts.internal/alerts/status'));
    s = r.ok ? await r.json() : null;
  } catch { s = null; }
  // a failure is said as one, never as a count of zero
  if (!s || !Number.isFinite(s.push) || !Number.isFinite(s.email)) return new Response('Count unavailable', { status: 503, headers: { 'Cache-Control': 'no-store' } });
  return new Response(JSON.stringify({ push: s.push | 0, email: s.email | 0, at: new Date().toISOString() }),
    { status: 200, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
}

const ALERT_PUBLIC = new Set(['/alerts/config', '/alerts/push', '/alerts/me', '/alerts/email', '/alerts/confirm', '/alerts/off', '/alerts/test', '/alerts/manage']);

async function alerts(request, env, cors, url) {
  if (url.pathname === '/alerts/count') return alertCount(request, env);
  if (!env.ALERT_STATE || !ALERT_PUBLIC.has(url.pathname)) return new Response('Not found', { status: 404, headers: cors });
  if (request.method === 'OPTIONS') {
    return new Response(null, { status: 204, headers: { ...cors, 'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '86400' } });
  }
  // the bell's calls come from the site only; the confirm and unsubscribe pages are opened from an email and posted to themselves, and a
  // mail client's one click unsubscribe sends no Origin at all
  const page = url.pathname === '/alerts/confirm' || url.pathname === '/alerts/off' || url.pathname === '/alerts/manage';
  if (!page && request.method !== 'GET' && !cors['Access-Control-Allow-Origin']) return new Response('Forbidden', { status: 403, headers: cors });
  const stub = env.ALERT_STATE.get(env.ALERT_STATE.idFromName('alerts'));
  const res = await stub.fetch(request);
  const h = new Headers(res.headers);
  for (const [k, v] of Object.entries(cors)) h.set(k, v);
  return new Response(res.body, { status: res.status, headers: h });
}

// every minute (the cron in wrangler.toml): the feed object refreshes when its budget allows and hands its copy to the alert object,
// which compares it with the last one and sends what is due. A change the Worker sees is therefore sent within a minute of it.
export async function tick(env) {
  if (!env.ALERT_STATE) return null;
  const feedState = env.FEED_STATE.get(env.FEED_STATE.idFromName('feed'));
  let r;
  try { r = await (await feedState.fetch('https://feed-state/refresh', { method: 'POST' })).json(); } catch { return null; }
  if (!r || !r.feed) return null;
  const stub = env.ALERT_STATE.get(env.ALERT_STATE.idFromName('alerts'));
  const res = await stub.fetch('https://alert-state/alerts/feed', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ feed: r.feed, source: r.source || 'upstream' }) });
  return res.json();
}
