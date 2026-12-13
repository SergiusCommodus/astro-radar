// Live launch view (Phase 5 M1): node tests/liveview.cjs. A launch two minutes into flight shows modeled altitude, speed, downrange and stage with
// the line "Modeled, not telemetry"; a launch not yet off shows none; a late liftoff moves the numbers with the liftoff time.
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
async function run(b, w, ago) {
  const c = await b.newContext({ viewport: { width: w, height: 844 }, serviceWorkers: 'block' });
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
  await c.route('**/launches.json*', async (r) => {
    const j = await (await r.fetch()).json(), L = j.launches[0];
    L.utc = new Date(Date.now() - ago * 1000).toISOString(); L.st = ago > 0 ? 'flight' : 'go'; L.v = 'F9';
    await r.fulfill({ json: j });
  });
  const p = await c.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(BASE, { waitUntil: 'load' }); await p.waitForFunction(() => window.__ok, null, { timeout: 15000 }).catch(() => {});
  await p.waitForTimeout(2500);
  const r = await p.evaluate(() => { const f = document.getElementById('fly'); const t = (i) => document.getElementById(i).textContent;
    return { hidden: f.hidden, h: t('flyH'), v: t('flyV'), d: t('flyD'), s: t('flyS'), n: f.textContent, w: document.documentElement.scrollWidth, cw: innerWidth }; });
  await c.close(); return { r, errs };
}
(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const w of [390, 1440]) {
      const a = await run(b, w, 120), tag = '@' + w;
      ok(!a.r.hidden, tag + ' panel shows in flight'); ok(/mi \(.* km\)$/.test(a.r.h) && /mph/.test(a.r.v) && /mi \(/.test(a.r.d), tag + ' units ' + JSON.stringify(a.r));
      ok(a.r.s === 'First stage', tag + ' first stage at 120 s: ' + a.r.s); ok(/Modeled, not telemetry/.test(a.r.n), tag + ' label');
      ok(a.r.w <= a.r.cw, tag + ' no sideways scroll'); ok(!a.errs.length, tag + ' no errors ' + a.errs);
      const late = await run(b, w, 300); ok(late.r.s === 'Second stage', tag + ' stage follows the (late) liftoff: ' + late.r.s);
      ok(late.r.h !== a.r.h, tag + ' altitude differs at 300 s');
      const pre = await run(b, w, -3600); ok(pre.r.hidden, tag + ' hidden before liftoff');
    }
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
