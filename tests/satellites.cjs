// Satellites tonight in a real browser: node tests/satellites.cjs (serves dist/ itself; build with the mock feed and --sats-file tests/sats/stations.txt).
//   no ZIP: the box and nothing assumed; a typed ZIP gives visible passes (the clock is fixed inside the saved elements' ten days); the ZIP is remembered;
//   old elements show no passes; Spanish; nothing leaves the browser (no request but the site's own, no POST); 44 px; no errors
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const { until } = require('./port.cjs');
  try {
    for (const w of [1440, 390]) {
      for (const [when, pre] of [['2026-12-14T12:30:00Z', ''], ['2026-12-14T12:30:00Z', 'es/'], ['2026-12-30T12:00:00Z', '']]) {
        const ctx = await b.newContext({ viewport: { width: w, height: 844 }, timezoneId: 'America/New_York' }); const errs = [], outside = [], posts = [], reqs = [];
        await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { outside.push(r.request().url()); r.abort(); });
        const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message)); p.on('request', (r) => { reqs.push(r.url()); if (r.method() !== 'GET') posts.push(r.url()); });
        await p.clock.install({ time: new Date(when) });
        const old = when.startsWith('2026-12-30'), tag = `${w} ${pre || 'en'} ${old ? 'old' : 'fresh'}`;
        await p.goto(BASE + pre + 'satellites/', { waitUntil: 'load' });
        ok(await p.locator('#stOut').textContent() !== '' && (await p.inputValue('#stZip')) === '', `${tag}: no ZIP, the box, nothing assumed`);
        ok(await p.locator('#stOut li').count() === 0, `${tag}: no passes before a ZIP`);
        await p.fill('#stZip', '10001'); await p.click('#stForm button');
        await until(p, () => !!document.querySelector('#stOut li, #stOut p:not(:only-child)') || /\d/.test(document.getElementById('stOut').textContent) && !/Working|Calculando|Looking|Buscando/.test(document.getElementById('stOut').textContent), 15000);
        await p.waitForTimeout(300);
        const n = await p.locator('#stOut li').count(), txt = await p.locator('#stOut').textContent();
        if (old) ok(n === 0 && /ten days|diez días/.test(txt), `${tag}: old elements show no passes (${txt.slice(0, 60)})`);
        else {
          ok(n >= 1 && n <= 8, `${tag}: visible passes listed (${n})`);
          const first = await p.locator('#stOut li').first().innerText();
          ok(/ISS|International|Tiangong|Estación/.test(first) && /°/.test(first), `${tag}: a pass names the object and how high (${first.replace(/\n/g, ' | ').slice(0, 90)})`);
          if (pre) ok(/Sale por/.test(first), `${tag}: Spanish pass line`);
          ok(await p.evaluate(() => JSON.parse(localStorage.getItem('radar.zipinfo')).zip) === '10001', `${tag}: the ZIP is remembered`);
          await p.reload({ waitUntil: 'load' }); await until(p, () => document.querySelectorAll('#stOut li').length > 0, 15000);
          ok(await p.inputValue('#stZip') === '10001', `${tag}: after a reload the saved ZIP fills the box and the passes return`);
        }
        const hs = await p.evaluate(() => [...document.querySelectorAll('#stZip,#stForm button')].map((e) => e.getBoundingClientRect().height));
        ok(hs.every((h) => h >= 43.9), `${tag}: controls are 44 px`);
        ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${tag}: no sideways scroll`);
        ok(posts.length === 0 && reqs.filter((u) => /zips\.json|satellite|model\.js|satellites\.js|\.css|\.html|\/$|fonts|\.png|\.svg|\.js/.test(u) || true).every((u) => u.startsWith(BASE)), `${tag}: nothing but the site's own files was asked for, nothing sent`);
        ok(errs.length === 0, `${tag}: no page errors ${errs[0] || ''}`); ok(outside.length === 0, `${tag}: nothing from outside ${outside[0] || ''}`);
        await ctx.close();
      }
    }
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `satellites: ${fails} FAIL of ${checks}` : `satellites: ${checks}/${checks} PASS`);
  process.exit(fails ? 1 : 0);
})();
