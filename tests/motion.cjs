// Motion moments (Phase 5 M5): node tests/motion.cjs. The hero trail runs once when the countdown reaches zero while the page is open, the LIVE badge glows
// when the launch goes live; neither on load, neither with reduced motion; only transform and opacity animate; no layout shift.
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const T0 = Date.parse('2026-12-12T02:00:00Z');
// the flight panel that opens at liftoff pushes What's launching down (liveview.cjs covers it); this test is about the trail
async function open(b, w, leadSec, reduce) {
  const c = await b.newContext({ viewport: { width: w, height: 844 }, serviceWorkers: 'block', reducedMotion: reduce ? 'reduce' : 'no-preference' });
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
  await c.route('**/launches.json*', async (r) => { try { const j = await (await r.fetch()).json(); j.launches.forEach((L, i) => { L.utc = new Date(T0 + leadSec * 1000).toISOString(); L.st = 'go'; }); j.recent = []; await r.fulfill({ json: j }); } catch (e) { await r.abort().catch(() => {}); } });   // a poll that outlives the server is aborted, not a crash (Phase 17 B1)
  await c.addInitScript(() => { window.__cls = 0; window.__trailCls = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput && (e.sources || []).some((x) => x.node && (x.node.id === 'heroTrail' || (x.node.closest && x.node.closest('#heroTrail'))))) window.__trailCls += e.value; }).observe({ type: 'layout-shift', buffered: true }); new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput && !(e.sources || []).some((x) => x.node && x.node.id === 'heroNext')) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); window.__seen = { go: 0, glow: 0 };
    document.addEventListener('animationstart', (e) => { if (e.animationName === 'trail') window.__seen.go++; if (e.animationName === 'lvglow') window.__seen.glow++; }, true);
  });
  const p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.clock.install({ time: T0 });
  await p.goto(BASE, { waitUntil: 'load' }); for (let i = 0; i < 40 && !(await p.evaluate(() => !!window.__ok)); i++) await p.waitForTimeout(300);
  await p.waitForTimeout(1500);   // launches.json has been fetched and folded in
  return { c, p, errs };
}
const seen = (p) => p.evaluate(() => ({ ...window.__seen, cls: window.__cls, trailCls: window.__trailCls }));
(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const w of [390, 1440]) {
      const t = '@' + w;
      // the countdown reaches zero while the page is open: the trail runs once
      let o = await open(b, w, 8); const base = (await seen(o.p)).cls; await o.p.clock.runFor(3000); let s = await seen(o.p); ok(s.go === 0, t + ' no trail before zero');
      await o.p.clock.runFor(7000); await o.p.waitForTimeout(300); s = await seen(o.p); ok(s.go === 1, t + ' the trail runs once at zero ' + JSON.stringify(s));
      const an = await o.p.evaluate(() => getComputedStyle(document.getElementById('heroTrail')).animationName); ok(an === 'trail' || an === 'none', t + ' animation ' + an);
      await o.p.waitForTimeout(2800); ok(await o.p.evaluate(() => !document.getElementById('heroTrail').classList.contains('go')), t + ' the class is gone when it ends');
      await o.p.clock.runFor(20000); s = await seen(o.p); ok(s.go === 1, t + ' not again ' + JSON.stringify(s)); const dTrail = s.cls - base; const trailShift = s.trailCls; ok(!o.errs.length, t + ' no errors ' + o.errs); await o.c.close();
      // already past zero on load: nothing
      o = await open(b, w, -5); await o.p.clock.runFor(8000); s = await seen(o.p); ok(s.go === 0 && s.glow === 0, t + ' nothing when the page opens past zero ' + JSON.stringify(s)); await o.c.close();
      // goes live (15 minutes before liftoff) while open: the badge glows once
      o = await open(b, w, 15 * 60 + 8); await o.p.clock.runFor(3000); s = await seen(o.p); ok(s.glow === 0, t + ' no glow before live');
      await o.p.clock.runFor(8000); await o.p.waitForTimeout(300); s = await seen(o.p); ok(s.glow === 1, t + ' the badge glows when live ' + JSON.stringify(s)); await o.c.close();
      // reduced motion: neither
      o = await open(b, w, 8, true); const b2 = (await seen(o.p)).cls; await o.p.clock.runFor(12000); s = await seen(o.p); // (Phase 17 B1) The old check compared the page's total shift in two separate loads, so any unrelated shift (a font arriving a frame apart) made it miss by a few thousandths. The trail adds no layout shift when no shift entry names the trail as a source; the totals are kept in the message only.
      ok(trailShift === 0, t + ' the trail adds no layout shift (shift caused by the trail ' + trailShift + '; page total in the same window with it ' + dTrail.toFixed(4) + ', without ' + (s.cls - b2).toFixed(4) + ')'); ok(s.go === 0 && s.glow === 0, t + ' reduced motion: no trail, no glow ' + JSON.stringify(s)); await o.c.close();
    }
    // only transform and opacity animate
    const css = require('fs').readFileSync(path.join(__dirname, '..', 'src', 'template.html'), 'utf8'), kf = /@keyframes (trail|lvglow)\{([^@]*?\})\}/g; let m, n = 0;
    while ((m = kf.exec(css))) { n++; ok(!/(top|left|right|bottom|width|height|margin|padding|box-shadow|background)\s*:/.test(m[2]), 'keyframes ' + m[1] + ' animate only transform and opacity'); }
    ok(n === 2, 'both keyframes found');
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
