// This day in space in a browser: node tests/thisday.cjs (needs a build). A day with an entry shows one line with its NASA link, in English and Spanish;
// a day with none shows nothing; the hero does not shift.
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
let fails = 0, n = 0; const ok = (c, m) => { n++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const run = async (url, iso, width) => {
    const ctx = await b.newContext({ viewport: { width, height: 900 } });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    await p.addInitScript(() => { window.__cls = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); });
    await p.clock.install({ time: new Date(iso) }); await p.goto(BASE + url, { waitUntil: 'load' }); await p.waitForTimeout(1800);
    const r = { vis: await p.isVisible('#thisDay'), txt: (await p.textContent('#thisDay')).trim(), href: await p.getAttribute('#thisDay a', 'href').catch(() => null), errs, cls: await p.evaluate(() => window.__cls) };
    await ctx.close(); return r;
  };
  let r = await run('academy/', '2026-07-20T15:00:00', 390);
  ok(r.vis && /Eagle|Viking/.test(r.txt) && /^This day in space, 19/.test(r.txt), 'Academy home on 20 July: ' + r.txt);
  ok(/^https:\/\/[a-z.]*nasa\.gov\//.test(r.href || ''), 'NASA link');
  ok(r.cls === 0, 'the Academy home does not move when the line fills in (layout shift ' + r.cls.toFixed(4) + ')');   // Phase 17 B3: it was 0.035 on a phone while the line sat above the courses
  r = await run('academy/', '2026-09-01T15:00:00', 390); ok(!r.vis && r.txt === '', 'a day with no entry shows nothing');
  r = await run('es/academy/', '2026-07-20T15:00:00', 390); ok(r.vis && /^Hoy en el espacio, 19/.test(r.txt) && /aterriz/.test(r.txt), 'Spanish: ' + r.txt);
  r = await run('', '2026-07-20T15:00:00', 1440); ok(r.vis && /This day in space/.test(r.txt), 'Next tab on desktop: ' + r.txt);
  ok(r.errs.length === 0, 'no page errors ' + r.errs);
  await b.close(); server.kill(); console.log(`thisday: ${n - fails}/${n} checks passed`); process.exit(fails ? 1 : 0);
})();
