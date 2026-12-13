// Countdown wallpaper (Phase 5 M3): node tests/wallpaper.cjs. On an upcoming launch page with a ZIP, Make a wallpaper draws a 1170 by 2532 picture and a
// 1080 by 1080 card, each with Save the picture; the ZIP and its place are never in the pictures' alt text or file names; nothing is sent; Spanish too.
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const Z = { zip: '33196', lat: 25.6, lon: -80.4, city: 'Miami' };
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const pages = fs.readdirSync(path.join(DIST, 'launch')).filter((d) => { try { return /id="wpGo"/.test(fs.readFileSync(path.join(DIST, 'launch', d, 'index.html'), 'utf8')); } catch (e) { return false; } });
async function run(b, w, url) {
  const c = await b.newContext({ viewport: { width: w, height: 844 }, serviceWorkers: 'block' }), sent = [];
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => { sent.push(r.request().url()); r.abort(); });
  await c.addInitScript((Z) => { try { localStorage.setItem('radar.zip', '"' + Z.zip + '"'); localStorage.setItem('radar.zipinfo', JSON.stringify(Z)); } catch (e) {} }, Z);
  const p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(BASE + url, { waitUntil: 'load' }); await p.waitForFunction(() => window.LU && window.LU.last, null, { timeout: 15000 }).catch(() => {});
  await p.click('#wpGo'); await p.waitForSelector('#wpBox canvas.wp-square', { timeout: 10000 }).catch(() => {}); await p.waitForTimeout(600);
  const r = await p.evaluate(() => ({ cv: [...document.querySelectorAll('#wpBox canvas')].map((c) => [c.width, c.height, c.getAttribute('aria-label')]), dl: [...document.querySelectorAll('#wpBox a[download]')].map((a) => a.download), last: window.LU && window.LU.last, w: document.documentElement.scrollWidth, cw: innerWidth }));
  const small = await p.evaluate(() => { const c = document.querySelector('#wpBox canvas.wp-phone'), g = c.getContext('2d'); let n = 0; const d = g.getImageData(0, 700, 1170, 700).data; for (let i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i + 1] > 200) n++; return n; });
  await c.close(); return { r, errs, small, sent };
}
(async () => {
  ok(pages.length > 0, 'a launch page with the button');
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const w of [390, 1440]) {
      const a = await run(b, w, 'launch/' + pages[0] + '/'), t = '@' + w;
      ok(a.r.cv.length === 2 && a.r.cv[0][0] === 1170 && a.r.cv[0][1] === 2532 && a.r.cv[1][0] === 1080 && a.r.cv[1][1] === 1080, t + ' sizes ' + JSON.stringify(a.r.cv));
      ok(a.r.dl.length === 2 && a.r.dl.every((n) => /\.png$/.test(n) && !/33196|miami/i.test(n)), t + ' downloads ' + a.r.dl);
      ok(a.r.cv.every((c) => !/33196|miami/i.test(c[2])), t + ' alt has no ZIP or place'); ok(a.small > 2000, t + ' the picture has text ' + a.small);
      ok(a.r.last && a.r.last.level, t + ' verdict known'); ok(a.r.w <= a.r.cw, t + ' no sideways scroll'); ok(!a.errs.length, t + ' no errors ' + a.errs);
      ok(!a.sent.some((u) => /33196/.test(u)), t + ' ZIP never sent');
    }
    const es = await run(b, 390, 'es/launch/' + pages[0] + '/'); ok(es.r.cv.length === 2 && /Fondo|Tarjeta/.test(es.r.cv[0][2] + es.r.cv[1][2]), 'Spanish labels ' + JSON.stringify(es.r.cv));
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
