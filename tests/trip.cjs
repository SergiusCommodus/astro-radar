// Leave by (Phase 16 B1): node tests/trip.cjs. On an upcoming launch page with Plan your trip: no number typed, no leave by time; type minutes and the page
// says arrive by minus those minutes in the visitor's zone; the number is kept only as radar.trip and the next page has it; clearing removes it; nothing is
// sent and no location is read; 44 px; no sideways scroll; Spanish.
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free());
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const BASE = `http://127.0.0.1:${PORT}/`;
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    const feed = await (await fetch(BASE + 'launches.json')).json();
    const withTrip = [];
    for (const L of feed.launches) { const h = await (await fetch(BASE + 'launch/' + L.id + '/')).text(); if (/id="leaveBy"/.test(h)) withTrip.push(L.id); }
    ok(withTrip.length >= 2, 'some launch pages have Leave by ' + withTrip.length);
    for (const w of [390, 1440]) {
      const c = await b.newContext({ viewport: { width: w, height: 900 }, serviceWorkers: 'block', timezoneId: 'America/New_York', locale: 'en-US' }), sent = [];
      await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => { sent.push(r.request().url()); r.abort(); });
      const p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
      await p.goto(BASE + 'launch/' + withTrip[0] + '/', { waitUntil: 'load' }); await p.waitForSelector('#lbMin');
      const t = '@' + w;
      ok(await p.evaluate(() => document.getElementById('lbOut').textContent === ''), t + ' no number typed: no leave by time');
      const arrive = await p.evaluate(() => document.getElementById('leaveBy').getAttribute('data-arrive'));
      const hs = await p.evaluate(() => document.getElementById('lbMin').getBoundingClientRect().height); ok(hs >= 44, t + ' the box is 44 px ' + hs);
      await p.fill('#lbMin', '90'); await p.waitForTimeout(100);
      const want = (d) => new Date(d).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', timeZone: 'America/New_York' });
      const a = new Date(arrive), l = new Date(a.getTime() - 90 * 60000);
      const out = await p.textContent('#lbOut');
      ok(out === `Leave by ${want(l)} to arrive by ${want(a)}.`, t + ' the sum: ' + out + ' vs ' + want(l));
      ok(await p.evaluate(() => localStorage.getItem('radar.trip')) === '90', t + ' kept as radar.trip');
      await p.goto(BASE + 'launch/' + withTrip[1] + '/', { waitUntil: 'load' }); await p.waitForSelector('#lbMin');
      ok(await p.inputValue('#lbMin') === '90' && /^Leave by /.test(await p.textContent('#lbOut')), t + ' the next page has the number');
      await p.fill('#lbMin', ''); await p.waitForTimeout(100);
      ok(await p.textContent('#lbOut') === '' && await p.evaluate(() => localStorage.getItem('radar.trip')) === null, t + ' cleared: no time, nothing kept');
      await p.fill('#lbMin', '0'); ok(await p.textContent('#lbOut') === '', t + ' zero is not a drive time');
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), t + ' no sideways scroll');
      ok(!sent.length && !errs.length, t + ' nothing sent, no errors ' + sent + errs);
      await c.close();
    }
    { // Going to a launch: the sound explainer uses the visitor's own distance (343 m/s), 44 px, nothing sent
      const c2 = await b.newContext({ viewport: { width: 390, height: 900 }, serviceWorkers: 'block' }), p2 = await c2.newPage(), e2 = []; p2.on('pageerror', (e) => e2.push(e.message));
      await p2.goto(BASE + 'going/', { waitUntil: 'load' });
      ok(await p2.textContent('#gdOut') === '', 'going: no distance typed, no answer');
      await p2.fill('#gdMi', '10'); ok(await p2.textContent('#gdOut') === 'From 10 miles, the sound arrives about 47 seconds after you see liftoff.', 'going: 10 miles ' + await p2.textContent('#gdOut'));
      await p2.fill('#gdMi', '1'); ok(/From 1 mile, .* about 5 seconds/.test(await p2.textContent('#gdOut')), 'going: 1 mile');
      await p2.fill('#gdMi', '-3'); ok(await p2.textContent('#gdOut') === '', 'going: a negative distance gives nothing');
      ok(await p2.evaluate(() => document.getElementById('gdMi').getBoundingClientRect().height) >= 44 && await p2.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'going: 44 px, no sideways scroll');
      ok(!e2.length, 'going: no errors'); await c2.close();
    }
    const c = await b.newContext({ viewport: { width: 390, height: 900 }, serviceWorkers: 'block', timezoneId: 'America/New_York' });
    const p = await c.newPage(); await p.goto(BASE + 'es/launch/' + withTrip[0] + '/', { waitUntil: 'load' }); await p.waitForSelector('#lbMin');
    await p.fill('#lbMin', '45'); await p.waitForTimeout(400);
    const lab = await p.textContent('label[for=lbMin]'), out = await p.textContent('#lbOut');
    ok(/minutos/.test(lab), 'Spanish label ' + lab); ok(/^Sal a más tardar a las /.test(out), 'Spanish result ' + out);
    await c.close();
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
