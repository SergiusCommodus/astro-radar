// The alert Worker for the browser test (tests/alerts.cjs): the real worker/src code (handler.js, alertstate.js, push.js) in Node, with
// storage in memory, a fake push service (push.test, whose messages are kept encrypted, as a push service would keep them) and a fake
// Resend. node tests/alerts_worker.mjs <port>
// Test only paths: POST /__test/feed {feed} hands the alert object a feed as the cron would; GET /__test/state lists what it holds;
// GET /__test/out lists what it sent (pushes base64, mails as JSON).
import http from 'node:http';
import { handle } from '../worker/src/handler.js';
import { AlertState } from '../worker/src/alertstate.js';
import { b64u } from '../worker/src/push.js';

const port = Number(process.argv[2] || 8303);
const m = new Map();
const storage = {
  async get(k) { return m.has(k) ? structuredClone(m.get(k)) : undefined; },
  async put(k, v) { m.set(k, structuredClone(v)); },
  async delete(k) { return m.delete(k); },
  async list({ prefix = '', limit } = {}) { const ks = [...m.keys()].filter((k) => k.startsWith(prefix)).sort().slice(0, limit || Infinity); return new Map(ks.map((k) => [k, structuredClone(m.get(k))])); },
  async setAlarm(t) { setTimeout(() => obj.alarm(), Math.max(0, t - Date.now())); },
};
const k = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
const env = {
  VAPID_PUBLIC: b64u(new Uint8Array(await crypto.subtle.exportKey('raw', k.publicKey))), VAPID_PRIVATE: (await crypto.subtle.exportKey('jwk', k.privateKey)).d,
  PUSH_TEST_HOSTS: 'push.test', RESEND_KEY: 're_test', MAIL_FROM: 'Astro Radar <alerts@example.com>', MAIL_POSTAL: '1 Test Way, Miami FL 33196',
  ALERTS_ORIGIN: 'http://127.0.0.1:' + port, SITE_URL: 'https://astroradar.io/',
};
const obj = new AlertState({ storage }, env);
env.ALERT_STATE = { idFromName: () => 'a', get: () => ({ fetch: (u, i) => obj.fetch(u instanceof Request ? u : new Request(u, i)) }) };
const out = { pushes: [], mails: [] };
const realFetch = globalThis.fetch;
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(String(url));
  if (u.host === 'push.test') { out.pushes.push({ at: Date.now(), endpoint: String(url), headers: init.headers, body: Buffer.from(init.body).toString('base64') }); return new Response(null, { status: 201 }); }
  if (u.host === 'api.resend.com') { out.mails.push({ at: Date.now(), ...JSON.parse(init.body) }); return Response.json({ id: 'x' }); }
  if (u.host === 'api.weather.gov') {
    if (u.pathname.startsWith('/points/')) return Response.json({ properties: { forecastGridData: 'https://api.weather.gov/gridpoints/X/1,1' } });
    return Response.json({ properties: { skyCover: { values: [{ validTime: new Date(Date.now() - 3600000).toISOString() + '/P2D', value: 10 }] } } });
  }
  return realFetch(url, init);
};

http.createServer(async (req, res) => {
  const chunks = [];
  for await (const c of req) chunks.push(c);
  const body = Buffer.concat(chunks);
  const url = 'http://127.0.0.1:' + port + req.url;
  const send = (r) => r.arrayBuffer().then((b) => { const h = {}; r.headers.forEach((v, n) => { h[n] = v; }); res.writeHead(r.status, h); res.end(Buffer.from(b)); });
  try {
    if (req.url === '/__test/feed') { const j = JSON.parse(body.toString()); return send(Response.json(await obj.onFeed(j.feed, 'upstream', Date.now()))); }
    if (req.url === '/__test/state') return send(Response.json({ keys: [...m.keys()], subs: [...m.entries()].filter(([x]) => x.startsWith('sub:')).map(([, v]) => v) }));
    if (req.url === '/__test/out') return send(Response.json(out));
    const r = await handle(new Request(url, { method: req.method, headers: req.headers, body: ['GET', 'HEAD'].includes(req.method) ? undefined : body }), env, { waitUntil() {} },
      { cache: { match: async () => undefined, put: async () => {} } });
    return send(r);
  } catch (e) { res.writeHead(500); res.end(String(e && e.stack)); }
}).listen(port, '127.0.0.1');
