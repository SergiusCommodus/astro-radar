// Opt in sightings (Phase 3 M5, docs/SIGHTINGS-SETUP.md): POST /sightings from the I saw it form, only when the visitor ticked
// "Send this sighting to Astro Radar to improve Look Up". One row per launch, ZIP and set of things seen in a D1 database (binding SIGHTINGS).
// What is kept: the launch id, the five digit ZIP, what was seen (plume, trail, dot, jellyfish) and the day it arrived. Nothing else: no note,
// no address, no headers, no account. The caller's address is used for one thing, a short in memory rate limit in this isolate, and is never
// written anywhere. A global cap on rows per hour stops a flood. Everything the platform provides (D1, clock) comes in through arguments.
const WHAT = ['plume', 'trail', 'dot', 'jellyfish'];
const ID = /^[A-Za-z0-9_-]{1,64}$/;
const ZIP = /^\d{5}$/;
export const MAX_BODY = 512;
export const PER_CALLER = 5, WINDOW_MS = 10 * 60 * 1000;
export const PER_HOUR = 300;
const seenCallers = new Map(); // caller address -> [count, window start]; memory only, never stored

export function check(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) return null;
  const { launch, zip, seen } = body;
  if (typeof launch !== 'string' || !ID.test(launch) || typeof zip !== 'string' || !ZIP.test(zip)) return null;
  if (!Array.isArray(seen) || seen.length < 1 || seen.length > WHAT.length) return null;
  if (!seen.every((s) => typeof s === 'string' && WHAT.includes(s)) || new Set(seen).size !== seen.length) return null;
  return { launch, zip, seen: [...seen].sort().join(',') };
}

function limited(caller, now) {
  if (!caller) return false;
  const e = seenCallers.get(caller);
  if (!e || now - e[1] > WINDOW_MS) { seenCallers.set(caller, [1, now]); if (seenCallers.size > 5000) seenCallers.clear(); return false; }
  e[0] += 1;
  return e[0] > PER_CALLER;
}

const J = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' };

export async function sightings(request, env, cors, now = Date.now) {
  const origin = cors['Access-Control-Allow-Origin'];
  if (request.method === 'OPTIONS') {
    return new Response(null, { status: 204, headers: { ...cors, 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400' } });
  }
  if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { ...cors, Allow: 'POST, OPTIONS' } });
  if (!origin) return new Response('{"error":"origin not allowed"}', { status: 403, headers: { ...cors, ...J } });
  if (!env || !env.SIGHTINGS) return new Response('{"error":"sightings are not set up"}', { status: 503, headers: { ...cors, ...J } });
  const t = now();
  if (limited(request.headers.get('CF-Connecting-IP'), t)) return new Response('{"error":"too many"}', { status: 429, headers: { ...cors, ...J, 'Retry-After': '600' } });
  const text = await request.text();
  if (text.length > MAX_BODY) return new Response('{"error":"too big"}', { status: 413, headers: { ...cors, ...J } });
  let body = null;
  try { body = JSON.parse(text); } catch { /* checked below */ }
  const s = check(body);
  if (!s) return new Response('{"error":"not a sighting"}', { status: 400, headers: { ...cors, ...J } });
  const day = new Date(t).toISOString().slice(0, 10);
  const hour = await env.SIGHTINGS.prepare('SELECT COUNT(*) AS n FROM sightings WHERE ts > ?').bind(t - 3600000).first();
  if (hour && hour.n >= PER_HOUR) return new Response('{"error":"busy"}', { status: 429, headers: { ...cors, ...J, 'Retry-After': '3600' } });
  await env.SIGHTINGS.prepare('INSERT OR IGNORE INTO sightings (launch, zip, seen, day, ts) VALUES (?, ?, ?, ?, ?)').bind(s.launch, s.zip, s.seen, day, t).run();
  return new Response('{"ok":true}', { status: 200, headers: { ...cors, ...J } });
}

export function _reset() { seenCallers.clear(); }
