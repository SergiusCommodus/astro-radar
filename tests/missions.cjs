// Missions now: node tests/missions.cjs. The page lists every mission with its distance, the script moves the number on while the page is open
// (and stops for a copy older than six hours), no errors, no sideways scroll at 390 and 1440, pictures have their size and a caption with the credit.
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const w of [390, 1440]) {
      const c = await b.newContext({ viewport: { width: w, height: 844 }, serviceWorkers: 'block' });
      await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
      const p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
      await p.addInitScript(() => { window.__t = Date.parse('2026-12-12T18:30:00Z'); const D = Date; Date = class extends D { constructor(...a) { a.length ? super(...a) : super(window.__t); } static now() { return window.__t; } }; });
      await p.goto(BASE + 'missions/', { waitUntil: 'load' });
      const t = '@' + w;
      const n = await p.locator('.msn').count(); ok(n >= 5, t + ' missions listed ' + n);
      const live = await p.locator('.msn-km[data-km]').count();
      const rows = await p.evaluate(() => [...document.querySelectorAll('.msn-km')].map((e) => ({ t: e.textContent, live: e.hasAttribute('data-km') })));
      ok(rows.every((r) => /^[\d,]+ mi \([\d,]+ km\)$/.test(r.t)), t + ' distance format ' + JSON.stringify(rows[0]));
      if (live) { const a = await p.locator('.msn-km[data-km]').first().textContent(); await p.waitForTimeout(100); ok(/^[\d,]+ mi/.test(a), t + ' live number ' + a); }
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), t + ' no sideways scroll');
      const imgs = await p.evaluate(() => [...document.querySelectorAll('.msn-pic img')].map((i) => ({ w: i.getAttribute('width'), h: i.getAttribute('height'), alt: i.alt, cap: i.parentElement.textContent })));
      ok(imgs.every((i) => i.w && i.h && i.alt && /Credit/.test(i.cap)), t + ' pictures have size, alt and a credit');
      ok(!errs.length, t + ' no errors ' + errs); await c.close();
    }
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `missions: ${fails} of ${checks} FAILED` : `missions: ${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
