// Error log (Phase 8 M2): the page sends the script errors it hits to this Worker, so a bug a visitor sees on a phone is not invisible.
// One Durable Object (ErrorLog) keeps counts of the last 30 days. What is stored, and nothing else (the Privacy page says the same):
//   day:<YYYY-MM-DD>  for that day (UTC): the number of reports, and up to MAX_GROUPS groups of the same error, each with the message
//                     (200 characters, web addresses cut to their path, anything like an email address or a ZIP code hidden), the script's
//                     file path on this site, line and column, the page's path, the browser and its major version, how many times, first
//                     and last time. No IP address, no cookie, no identifier of the person, no user agent string.
//   hr:<YYYY-MM-DDTHH> the number of reports accepted in that hour (the rate limit), deleted with the day.
// Limits: MAX_PER_HOUR reports an hour and MAX_PER_DAY a day for the whole site, MAX_GROUPS different errors a day; the rest are dropped,
// counted in `dropped`. Reports older than KEEP_DAYS are deleted whenever a new day starts. Reading the summary needs ERRORS_KEY.
export const MAX_PER_HOUR = 60;
export const MAX_PER_DAY = 500;
export const MAX_GROUPS = 50;
export const KEEP_DAYS = 30;
export const MAX_BODY = 2048;
const DAY = 86400000;

const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const day = (t) => new Date(t).toISOString().slice(0, 10);
const hour = (t) => new Date(t).toISOString().slice(0, 13);

// the browser family and major version, from the User-Agent header: Chrome 131 on Android, never the whole string
export function browserOf(ua) {
  ua = String(ua || '');
  const os = /iPhone|iPad|iPod/.test(ua) ? 'iOS' : /Android/.test(ua) ? 'Android' : /Windows/.test(ua) ? 'Windows' : /Mac OS X/.test(ua) ? 'macOS' : /Linux/.test(ua) ? 'Linux' : 'other';
  let m;
  if ((m = ua.match(/(?:EdgA?|Edg)\/(\d+)/))) return `Edge ${m[1]} on ${os}`;
  if ((m = ua.match(/(?:Firefox|FxiOS)\/(\d+)/))) return `Firefox ${m[1]} on ${os}`;
  if ((m = ua.match(/(?:Chrome|CriOS)\/(\d+)/))) return `Chrome ${m[1]} on ${os}`;
  if ((m = ua.match(/Version\/(\d+)[\d.]* .*Safari/))) return `Safari ${m[1]} on ${os}`;
  return `other on ${os}`;
}

// a path on this site: "/launch/x/?a=1#b" becomes "/launch/x/"; a web address elsewhere becomes "elsewhere"
export function pathOf(v, max = 120) {
  const s = String(v || '').trim();
  if (!s) return '';
  let p = s;
  if (/^[a-z][a-z0-9+.-]*:/i.test(s)) {
    try {
      const u = new URL(s);
      if (!/^https?:$/.test(u.protocol) || !/(^|\.)astroradar\.io$|^(localhost|127\.0\.0\.1)$/.test(u.hostname)) return 'elsewhere';
      p = u.pathname;
    } catch { return 'elsewhere'; }
  }
  p = p.split(/[?#]/)[0];
  return (p.startsWith('/') ? p : '/' + p).slice(0, max);
}

export function cleanMessage(v) {
  let s = String(v == null ? '' : v).replace(/\s+/g, ' ').trim();
  s = s.replace(/https?:\/\/[^\s"')]+/gi, (u) => pathOf(u));
  s = s.replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[email]');
  s = s.replace(/\b\d{5}(-\d{4})?\b/g, '#####');
  return s.slice(0, 200);
}

// what the page may send, checked field by field; null when it is not a report
export function cleanReport(b, ua) {
  if (!b || typeof b !== 'object') return null;
  const msg = cleanMessage(b.msg);
  if (!msg || /^script error\.?$/i.test(msg)) return null; // no filename and no detail: nothing to act on
  const n = (x) => (Number.isInteger(x) && x >= 0 && x < 1e7 ? x : 0);
  return { msg, src: pathOf(b.src), line: n(b.line), col: n(b.col), page: pathOf(b.page) || '/', browser: browserOf(ua) };
}

async function sha(s) {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(d)].slice(0, 8).map((x) => x.toString(16).padStart(2, '0')).join('');
}

export class ErrorLog {
  constructor(ctx, env) {
    this.ctx = ctx;
    this.env = env;
  }

  async fetch(request) {
    const url = new URL(request.url);
    const now = Date.now();
    if (url.pathname === '/errors' && request.method === 'POST') return this.report(request, now);
    if (url.pathname === '/errors/summary' && request.method === 'GET') {
      const key = this.env && this.env.ERRORS_KEY;
      if (!key) return new Response('Not found', { status: 404 });
      const got = (request.headers.get('Authorization') || '').replace(/^Bearer /, '');
      if (got.length !== key.length || ![...got].every((c, i) => c === key[i])) return new Response('Not found', { status: 404 });
      return json(await this.summary(Math.min(30, Math.max(1, parseInt(url.searchParams.get('days'), 10) || 7)), now));
    }
    return new Response('Not found', { status: 404 });
  }

  async report(request, now) {
    const text = await request.text();
    if (text.length > MAX_BODY) return new Response('Too large', { status: 413 });
    let b;
    try { b = JSON.parse(text); } catch { return new Response('Bad request', { status: 400 }); }
    const r = cleanReport(b, request.headers.get('User-Agent'));
    if (!r) return new Response(null, { status: 204 }); // not worth keeping, and nothing to tell the page
    const st = this.ctx.storage;
    const hk = 'hr:' + hour(now), dk = 'day:' + day(now);
    const hrN = (await st.get(hk)) || 0;
    const d = (await st.get(dk)) || { total: 0, dropped: 0, groups: {} };
    if (hrN >= MAX_PER_HOUR || d.total >= MAX_PER_DAY) {
      d.dropped += 1;
      await st.put(dk, d);
      return new Response(null, { status: 429, headers: { 'Retry-After': '3600' } });
    }
    const id = await sha([r.msg, r.src, r.line, r.col, r.page, r.browser].join('|'));
    const g = d.groups[id];
    if (g) { g.n += 1; g.last = now; } else if (Object.keys(d.groups).length < MAX_GROUPS) d.groups[id] = { ...r, n: 1, first: now, last: now };
    else d.dropped += 1;
    d.total += 1;
    await st.put(dk, d);
    await st.put(hk, hrN + 1);
    if (d.total === 1) await this.prune(now); // the first report of a day clears the old ones
    return new Response(null, { status: 204 });
  }

  async prune(now) {
    const st = this.ctx.storage;
    const oldest = day(now - KEEP_DAYS * DAY);
    for (const [k] of await st.list({ prefix: 'day:' })) if (k.slice(4) < oldest) await st.delete(k);
    const oldHr = hour(now - 2 * DAY);
    for (const [k] of await st.list({ prefix: 'hr:' })) if (k.slice(3) < oldHr) await st.delete(k);
  }

  // the last `days` days: totals, and every error grouped across days, most often first
  async summary(days, now) {
    const since = day(now - (days - 1) * DAY);
    const all = new Map();
    let total = 0, dropped = 0;
    for (const [k, d] of await this.ctx.storage.list({ prefix: 'day:' })) {
      if (k.slice(4) < since) continue;
      total += d.total; dropped += d.dropped || 0;
      for (const g of Object.values(d.groups || {})) {
        const key = [g.msg, g.src, g.line, g.col, g.page, g.browser].join('|');
        const x = all.get(key) || { ...g, n: 0 };
        x.n += g.n; x.first = Math.min(x.first || g.first, g.first); x.last = Math.max(x.last || g.last, g.last);
        all.set(key, x);
      }
    }
    const errors = [...all.values()].sort((a, b) => b.n - a.n).slice(0, 25);
    return { days, since, total, dropped, errors };
  }
}
