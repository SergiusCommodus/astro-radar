// Share what I can see + Subscribe to calendar (Phase 16 A4): node tests/mycard.cjs. On the Next tab with a saved ZIP, Share what I can see makes a 1080 by
// 1350 picture of up to three launches the sky may show (or says nothing in the next 7 days does), its alt text and file name carry no ZIP or place, nothing
// is sent; with no ZIP the button is not shown; Subscribe to calendar is folded under What's launching with the iPhone and Google steps; 44 px; Spanish too.
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const Z = { zip: '33196', lat: 25.6, lon: -80.4, city: 'Miami' };
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
async function run(b, w, url, zip) {
  const c = await b.newContext({ viewport: { width: w, height: 900 }, serviceWorkers: 'block' }), sent = [];
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => { sent.push(r.request().url()); r.abort(); });
  if (zip) await c.addInitScript((Z) => { try { localStorage.setItem('radar.zip', '"' + Z.zip + '"'); localStorage.setItem('radar.zipinfo', JSON.stringify(Z)); } catch (e) {} }, Z);
  const p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(BASE + url, { waitUntil: 'load' }); await require('./port.cjs').until(p, () => window.__ok === true || !!document.querySelector('#heroNextL li'));
  const out = { errs, sent };
  out.btn = await p.evaluate(() => { const b = document.querySelector('#mcShare'); if (!b) return null; const r = b.getBoundingClientRect(); return { shown: r.width > 0 && r.height > 0, h: r.height }; });
  out.cal = await p.evaluate(() => { const d = document.querySelector('.hn-cal'); if (!d) return null; const s = d.querySelector('summary').getBoundingClientRect(); return { h: s.height, text: d.textContent, wc: !!d.querySelector('a[href^="webcal:"]'), open: d.open }; });
  if (zip && out.btn && out.btn.shown) {
    await p.click('#mcShare'); await p.waitForSelector('#mcBox canvas, #mcBox .mc-none', { timeout: 10000 }).catch(() => {}); await p.waitForTimeout(500);
    out.box = await p.evaluate(() => ({ cv: [...document.querySelectorAll('#mcBox canvas')].map((c) => [c.width, c.height, c.getAttribute('aria-label')]), none: !!document.querySelector('#mcBox .mc-none'), dl: [...document.querySelectorAll('#mcBox a[download]')].map((a) => a.download),
      text: (() => { const c = document.querySelector('#mcBox canvas'); if (!c) return 0; const d = c.getContext('2d').getImageData(0, 150, 1080, 700).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i + 1] > 200) n++; return n; })(),
      w: document.documentElement.scrollWidth, cw: innerWidth, hs: [...document.querySelectorAll('#mcBox button, #mcBox a')].map((e) => e.getBoundingClientRect().height) }));
  }
  await c.close(); return out;
}
(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const w of [390, 1440]) {
      const t = '@' + w, a = await run(b, w, '', true);
      ok(a.btn && a.btn.shown && a.btn.h >= 44, t + ' the button shows with a ZIP and is 44 px ' + JSON.stringify(a.btn));
      ok(a.box && (a.box.cv.length === 1 || a.box.none), t + ' a picture or the plain none line ' + JSON.stringify(a.box));
      if (a.box && a.box.cv.length) {
        ok(a.box.cv[0][0] === 1080 && a.box.cv[0][1] === 1350, t + ' size ' + a.box.cv[0]);
        ok(!/33196|miami/i.test(a.box.cv[0][2]) && a.box.dl.every((n) => /\.png$/.test(n) && !/33196|miami/i.test(n)), t + ' no ZIP or place in the alt or file name');
        ok(a.box.text > 1500, t + ' the picture has text ' + a.box.text);
      }
      if (a.box) { ok(a.box.w <= a.box.cw, t + ' no sideways scroll'); ok(a.box.hs.every((h) => h >= 44), t + ' controls 44 px ' + a.box.hs); }
      ok(a.cal && !a.cal.open && a.cal.h >= 44 && a.cal.wc && /iPhone or iPad/.test(a.cal.text) && /Google Calendar/.test(a.cal.text), t + ' Subscribe to calendar folded with both steps ' + JSON.stringify(a.cal));
      ok(!a.sent.some((u) => /33196/.test(u)), t + ' ZIP never sent'); ok(!a.errs.length, t + ' no errors ' + a.errs);
      const n = await run(b, w, '', false);
      ok(n.btn && !n.btn.shown, t + ' no ZIP: the button is not shown ' + JSON.stringify(n.btn));
    }
    const es = await run(b, 390, 'es/', true);
    ok(es.btn && es.btn.shown, 'Spanish: the button shows'); ok(es.cal && /iPhone o iPad/.test(es.cal.text), 'Spanish: the steps are in Spanish ' + (es.cal && es.cal.text.slice(0, 80)));
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
