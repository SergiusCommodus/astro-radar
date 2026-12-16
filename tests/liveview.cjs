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
  let hits = 0;
  await c.route('**/launches.json*', async (r) => {
    hits++;
    // Phase 17 B1: the page polls the feed each minute; a poll that was in flight when the run ended reached a server that had just been stopped and
    // the rejected r.fetch() killed Node (the "different failure each run"). Answer a poll that cannot be served with an abort, as a closed tab would.
    try {
      const j = await (await r.fetch()).json(); mod(j);
      await r.fulfill({ json: j });
    } catch (e) { await r.abort().catch(() => {}); }
  });
  // Phase 17 B1, the real cause of "different failures each run": the build's mock launch left 20 minutes before it was made and the page drops a launch 30
  // minutes after liftoff, so a build more than about 8 minutes old (CI reaches this step about that late) opened on a different launch than the one turned
  // into "in flight" here. The inlined feed (#feeddata) is rewritten the same way as launches.json, so the test no longer depends on the build's age.
  const mod = (j) => { const L = j.launches[0]; L.utc = new Date(Date.now() - ago * 1000).toISOString(); L.st = ago > 0 ? 'flight' : 'go'; L.v = 'F9'; };
  await c.route((u) => u.origin + u.pathname === BASE, async (r) => {
    try {
      const res = await r.fetch();
      const body = (await res.text()).replace(/(<script type="application\/json" id="feeddata">)([\s\S]*?)(<\/script>)/, (m, x, js, z) => { const j = JSON.parse(js.replace(/\\u003c/g, '<')); mod(j); return x + JSON.stringify(j).replace(/</g, '\\u003c') + z; });
      await r.fulfill({ response: res, body });
    } catch (e) { await r.abort().catch(() => {}); }
  });
  const p = await c.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(BASE, { waitUntil: 'load' }); await require('./port.cjs').ready(p);
  await p.waitForTimeout(2500);
  // Phase 17 B1: the panel is filled by the one second flyTick after the feed's launch is folded in; on a busy machine that came after the fixed wait.
  // For a launch in flight, wait for the panel itself (up to 10 s) instead of sleeping longer; for one not yet launched there is nothing to wait for.
  if (ago > 0) for (let i = 0; i < 100 && !(await p.evaluate(() => { const f = document.getElementById('fly'); return !f.hidden && document.getElementById('flyS').textContent.trim() !== ''; })); i++) await p.waitForTimeout(100);
  const r = await p.evaluate(() => { const f = document.getElementById('fly'); const t = (i) => document.getElementById(i).textContent;
    return { hits: 0, hidden: f.hidden, h: t('flyH'), v: t('flyV'), d: t('flyD'), s: t('flyS'), n: f.textContent, w: document.documentElement.scrollWidth, cw: innerWidth }; });
  r.hits = hits; await c.close(); return { r, errs };
}
(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    // Phase 17 B1: the first page of a fresh browser (cold start) made no feed request for 12 s in one run in six (seen with a route counter: no hit at all),
    // so the launch this test turns into "in flight" never arrived. A throwaway first page warms the browser; every measured page then behaves the same.
    { const c0 = await b.newContext({ serviceWorkers: 'block' }); const p0 = await c0.newPage(); await p0.goto(BASE, { waitUntil: 'load' }); await require('./port.cjs').ready(p0); await p0.waitForTimeout(1500); await c0.close(); }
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
