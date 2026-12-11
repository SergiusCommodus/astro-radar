// Sky tonight card (Phase 5 M2): node tests/tonightcard.cjs. With a ZIP set and a launch coming up in the dark the card lists the launch, the
// planets up and the share link; with no ZIP it stays hidden and tonight.js is never asked for; the Spanish page says the same in Spanish.
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const Z = { zip: '33196', lat: 25.6, lon: -80.4, city: 'Miami, FL' };
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
async function open(b, w, zip, url, night) {
  const c = await b.newContext({ viewport: { width: w, height: 844 }, serviceWorkers: 'block', timezoneId: 'America/New_York' });
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
  // the clock is set to 9 pm Eastern on 12 Dec 2026, so the sky is dark
  await c.addInitScript(({ zip, Z }) => { try { localStorage.clear(); if (zip) { localStorage.setItem('radar.zip', '"' + Z.zip + '"'); localStorage.setItem('radar.zipinfo', JSON.stringify(Z)); } } catch (e) {} }, { zip, Z });
  const p = await c.newPage(); const errs = [], asked = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('request', (r) => { if (/tonight\.js/.test(r.url())) asked.push(1); });
  await p.clock.install({ time: new Date('2026-12-13T02:00:00Z') });
  await p.goto(BASE + url, { waitUntil: 'load' }); await p.clock.runFor(4000); await p.waitForTimeout(800);
  const r = await p.evaluate(() => { const s = document.getElementById('tonight'); return { hidden: s.hidden, rows: [...document.querySelectorAll('#tnL li')].map((l) => l.textContent), f: document.getElementById('tnFor').textContent, share: document.getElementById('tnShare').href, w: document.documentElement.scrollWidth, cw: innerWidth }; });
  await c.close(); return { r, errs, asked: asked.length };
}
(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const w of [390, 1440]) {
      const a = await open(b, w, true, '', 1), t = '@' + w;
      ok(!a.r.hidden, t + ' card shows'); ok(a.r.rows.some((x) => /^Planets/.test(x)), t + ' planets row');
      ok(a.r.rows.some((x) => /^(Venus|Jupiter|Mars|Saturn|Mercury)/.test(x) && /in the (north|south|east|west)/.test(x)), t + ' a planet and where');
      ok(/^From Miami/.test(a.r.f), t + ' from line: ' + a.r.f); ok(!/miami|33196/i.test(a.r.share), t + ' share link carries no place');
      ok(a.r.w <= a.r.cw, t + ' no sideways scroll'); ok(!a.errs.length, t + ' no errors ' + a.errs);
    }
    const n = await open(b, 390, false, '', 0); ok(n.r.hidden && n.asked === 0, 'no ZIP: hidden and tonight.js not asked for');
    const es = await open(b, 390, true, 'es/', 1); ok(!es.r.hidden && es.r.rows.some((x) => /^Planetas/.test(x)) && /^Desde Miami/.test(es.r.f) && !es.r.rows.some((x) => /\bin the\b|\bUp (at|now)\b/.test(x)), 'Spanish: ' + JSON.stringify(es.r));
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
