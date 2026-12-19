// What the preview effects cost (Phase 20, docs/FX.md): node tests/fx_cost.cjs, by hand, never in CI (numbers depend on the machine).
// At 1440 by 900 with the CPU slowed 4x, switch off against on, median of three runs each:
//   bytes      fxb.js and fxb.css (F1 to F5, for everyone) and fx.js and fx.css (the preview) as sent and gzipped
//   pointer    the main thread's busy time while the pointer sweeps the Academy grid (spotlight, tilt) and the hero's main button (magnet), 3 s
//   scroll     a touch fling down the home page (the frosted header) and /guide/ (the stacked steps): main thread busy time and the share of
//              16.7 ms slots that got a new frame
'use strict';
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs'), zlib = require('zlib');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up, ready } = require('./port.cjs');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const med = (a) => a.slice().sort((x, y) => x - y)[Math.floor(a.length / 2)];

async function page(b, on) {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 }, serviceWorkers: 'block' });
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
  await c.addInitScript((on) => { try { localStorage.setItem('radar.fx', on ? '1' : '0'); sessionStorage.setItem('radar.fxi', '1'); } catch (e) {} }, on);
  const p = await c.newPage(), cdp = await c.newCDPSession(p);
  await cdp.send('Performance.enable');
  return { c, p, cdp };
}
const busy = async (cdp) => (await cdp.send('Performance.getMetrics')).metrics.find((m) => m.name === 'TaskDuration').value * 1000;

async function pointer(b, on, url, sel) {
  const { c, p, cdp } = await page(b, on);
  await p.goto(BASE + url, { waitUntil: 'load' }); if (!url) await ready(p); await wait(1500);
  await p.evaluate((s) => document.querySelector(s).scrollIntoView({ block: 'center' }), sel); await wait(400);
  const r = await p.evaluate((s) => { const e = document.querySelector(s).getBoundingClientRect(); return { x: e.left, y: e.top, w: e.width, h: e.height }; }, sel);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  const t0 = await busy(cdp);
  for (let i = 0; i < 180; i++) { const k = i / 180; await p.mouse.move(r.x + r.w * k, r.y + r.h * (0.5 + 0.4 * Math.sin(k * 12))); await wait(16); }
  const t = (await busy(cdp)) - t0; await c.close(); return t;
}
async function scroll(b, on, url) {
  const { c, p, cdp } = await page(b, on);
  await p.goto(BASE + url, { waitUntil: 'load' }); if (!url) await ready(p); await wait(1500);
  await p.mouse.move(700, 500);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await p.evaluate(() => { window.__f = []; const f = (t) => { window.__f.push(t); if (window.__f.length < 2000) requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const t0 = await busy(cdp);
  await cdp.send('Input.synthesizeScrollGesture', { x: 700, y: 500, yDistance: -2400, speed: 1600, gestureSourceType: 'touch' });
  const t = (await busy(cdp)) - t0;
  const fr = await p.evaluate(() => { const f = window.__f; if (f.length < 2) return 0; const span = f[f.length - 1] - f[0], slots = new Set(f.map((x) => Math.floor((x - f[0]) / 16.7))); return slots.size / Math.max(1, Math.ceil(span / 16.7)); });
  await c.close(); return { t, fr };
}

(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const f of ['fxb.js', 'fxb.css', 'fx.js', 'fx.css']) { const d = fs.readFileSync(path.join(DIST, f)); console.log(`bytes  ${f}: ${d.length} bytes, ${zlib.gzipSync(d, { level: 9 }).length} gzipped`); }
    const ONLY = process.env.FX_COST || '';   // e.g. FX_COST=grid,guide measures only those
    const want = (k) => !ONLY || ONLY.split(',').includes(k);
    for (const [name, url, sel, k] of [['Academy grid', 'academy/', '.ac-c-grid', 'grid'], ['hero main button', '', '.hero-actions .btn-solid:not([hidden])', 'button']]) {
      if (!want(k)) continue;
      const o = { false: [], true: [] };
      for (let i = 0; i < 3; i++) for (const on of [false, true]) o[on].push(await pointer(b, on, url, sel));
      console.log(`pointer  ${name}: main thread ${Math.round(med(o.false))} ms off, ${Math.round(med(o.true))} ms on, in a 3 s sweep at 4x CPU`);
    }
    for (const [name, url, k] of [['home page (frosted header)', '', 'header'], ['/guide/ (stacked steps)', 'guide/', 'guide']]) {
      if (!want(k)) continue;
      const o = { false: [], true: [] };
      for (let i = 0; i < 3; i++) for (const on of [false, true]) o[on].push(await scroll(b, on, url));
      const s = (a) => `${Math.round(med(a.map((x) => x.t)))} ms busy, ${Math.round(100 * med(a.map((x) => x.fr)))}% of frames`;
      console.log(`scroll  ${name}: off ${s(o.false)}; on ${s(o.true)} (a 2,400 px touch fling at 4x CPU)`);
    }
  } finally { await b.close(); server.kill(); }
})();
