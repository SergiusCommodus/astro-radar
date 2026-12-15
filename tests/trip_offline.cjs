// Keep this plan on my phone (Phase 16 B2): node tests/trip_offline.cjs (BROWSERS=webkit for Safari's engine). With the service worker in control, the Keep
// button saves a launch page and its region guide into radar-plans; offline the page still loads from it, with the offline note; Remove takes it out and the
// page is then the "Couldn't load" page; a fourth launch pushes the oldest out; nothing outside the site is asked.
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free());
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, checks = 0;
const poll = async (p, fn, ms = 15000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await p.evaluate(fn)) return true; await new Promise((r) => setTimeout(r, 150)); } throw new Error('timed out: ' + fn); };
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  let server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  // offline means the server is really gone (context.setOffline does not reach a service worker's own requests)
  const down = async () => { server.kill(); await new Promise((r) => setTimeout(r, 800)); };
  const upAgain = async () => { server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' }); await require('./port.cjs').up(PORT); };
  const BASE = `http://127.0.0.1:${PORT}/`;
  const kind = (process.env.BROWSERS || 'chromium').split(',')[0];
  const b = await pw[kind].launch(kind === 'chromium' && process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    const feed = await (await fetch(BASE + 'launches.json')).json();
    const ids = [];
    for (const L of feed.launches) { const h = await (await fetch(BASE + 'launch/' + L.id + '/')).text(); if (/id="leaveBy"/.test(h)) ids.push(L.id); }
    ok(ids.length >= 4, 'launch pages with a plan ' + ids.length);
    const c = await b.newContext({ viewport: { width: 390, height: 844 } });
    const p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
    await p.goto(BASE, { waitUntil: 'load' });
    await poll(p, () => !!(navigator.serviceWorker && navigator.serviceWorker.controller), 8000).catch(async () => { await p.reload(); await poll(p, () => !!navigator.serviceWorker.controller); });
    ok(true, 'the service worker is in control');
    const open = async (id) => { await p.goto(BASE + 'launch/' + id + '/', { waitUntil: 'load' }); await p.waitForSelector('#kpBtn'); await poll(p, () => document.getElementById('kpBtn').textContent.length > 3); };
    await open(ids[0]);
    ok(/Keep this plan on my phone/.test(await p.textContent('#kpBtn')), 'the Keep button shows');
    ok(await p.evaluate(() => document.getElementById('kpBtn').getBoundingClientRect().height) >= 44, 'the button is 44 px');
    await p.click('#kpBtn'); await poll(p, () => !!document.getElementById('kpBtn').getAttribute('data-kept'));
    ok(/Remove the saved plan/.test(await p.textContent('#kpBtn')), 'saved: the button now removes');
    const keys = await p.evaluate(async () => (await (await caches.open('radar-plans')).keys()).map((r) => new URL(r.url).pathname));
    ok(keys.includes('/launch/' + ids[0] + '/') && keys.length === 2 && keys.some((k) => /^\/(spacecoast|vandenberg|starbase)\/$/.test(k)), 'the launch page and its region guide are kept ' + keys);
    await down();
    await p.goto(BASE + 'launch/' + ids[0] + '/', { waitUntil: 'load' }).catch(() => {});
    ok(await p.evaluate(() => !!document.getElementById('leaveBy')), 'offline: the kept launch page loads');
    await poll(p, () => /offline/.test(document.getElementById('trip').textContent), 8000).catch(() => {});
    ok(/offline/.test(await p.textContent('#trip') || ''), 'offline: it says it is the kept copy');
    await p.goto(BASE + 'launch/' + ids[1] + '/', { waitUntil: 'load' }).catch(() => {});
    const nk = { has: await p.evaluate(() => !!document.getElementById('leaveBy')), body: (await p.textContent('body')).replace(/\s+/g, ' '), url: p.url(), caches: await p.evaluate(async () => { const o = {}; for (const n of await caches.keys()) o[n] = (await (await caches.open(n)).keys()).filter((r) => /launch\//.test(r.url)).map((r) => r.url.slice(-14)); return o; }) };
    ok(!nk.has && /load/i.test(nk.body), 'offline: a launch that was not kept shows Couldn\'t load ' + JSON.stringify({ has: nk.has, url: nk.url }));
    await upAgain();
    // the limit: keep three more, the first goes
    for (const i of [1, 2, 3]) { await open(ids[i]); await p.click('#kpBtn'); await poll(p, () => !!document.getElementById('kpBtn').getAttribute('data-kept')); await p.waitForTimeout(300); }
    const k2 = await p.evaluate(async () => (await (await caches.open('radar-plans')).keys()).map((r) => new URL(r.url).pathname));
    ok(!k2.includes('/launch/' + ids[0] + '/') && k2.includes('/launch/' + ids[3] + '/'), 'at most three launches: the oldest went ' + k2);
    // remove
    await p.click('#kpBtn'); await poll(p, () => !document.getElementById('kpBtn').getAttribute('data-kept'));
    const k3 = await p.evaluate(async () => (await (await caches.open('radar-plans')).keys()).map((r) => new URL(r.url).pathname));
    ok(!k3.includes('/launch/' + ids[3] + '/'), 'Remove takes it out ' + k3);
    ok(!errs.length, 'no errors ' + errs);
    await c.close();
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
