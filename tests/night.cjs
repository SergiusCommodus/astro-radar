// Launch night mode in a real browser: node tests/night.cjs (serves dist/ itself on a free port; Playwright as in smoke.cjs). Chromium as
// an Android phone, and with BROWSERS=webkit (or chromium,webkit) WebKit as an iPhone 13. A real launch page of the build is opened with
// its Look Up data swapped for a real flight (tests/field/miami_launches.json) and the clock set (Playwright's page.clock), so the model's
// times are known:
//   opens by itself   30 minutes before liftoff for a ZIP that rates Yes, Likely or Maybe (33196, Miami); not for one that does not
//   direction         Look toward ..., the arrow pointing at the first visible point on a fixed diagram (north up) with no compass
//   compass           mocked headings 0, 90, 180 and 270 (iOS webkitCompassHeading after requestPermission; Android's absolute event)
//                     turn the arrow to the target less the heading; denied or silent, it says so and keeps the diagram
//   Look now          at the model's first visible second (Falcon 9 Bandwagon 5, twilight), the arrow following the rocket within 2
//                     degrees of the flight worked out at half second steps; then Did you see it?, I saw it and the share card
//   Starship          Flight 15 from Miami: the arrow to the west
//   late liftoff      launches.json says the launch left 156 s late: the view retimes
//   no ZIP            it asks, and a typed ZIP gives the direction
//   offline           once open it keeps working with the network gone; red mode keeps AA contrast; 44 px targets; reduced motion
const { spawn } = require('child_process');
const fs = require('fs');
const net = require('net');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ORB = require('../src/model.js'), NM = require('../src/night.js');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist');
const F = JSON.parse(fs.readFileSync(path.join(__dirname, 'field', 'miami_launches.json'), 'utf8')).launches;
const MIAMI = { zip: '33196', lat: 25.66, lon: -80.44, city: 'Miami' };
let fails = 0, checks = 0, BASE = '';
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const near = (a, b) => Math.abs(((a - b) % 360 + 540) % 360 - 180);
const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
// any upcoming launch page with Look Up (a pad with coordinates): its markup is the frame; the data is swapped per case
const host = (feed.launches || []).find((l) => l.st !== 'flight' && l.pad && typeof l.pad.lat === 'number' && fs.existsSync(path.join(DIST, 'launch', l.id, 'index.html'))
  && /id="nmGo"/.test(fs.readFileSync(path.join(DIST, 'launch', l.id, 'index.html'), 'utf8')));
const freePort = () => new Promise((r) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); });

function flight(mis, utc) {
  const f = F.find((x) => x.mis.startsWith(mis));
  const L = { id: host.id, v: f.v, az: f.az, utc: utc || f.utc, st: 'go', lat: f.pad.lat, lon: f.pad.lon, n: f.pad.n };
  ORB.SITES.t = { lat: f.pad.lat, lon: f.pad.lon };
  const LL = { id: L.id, v: L.v, az: L.az, utc: L.utc, site: 't' };
  return { f, L, p: NM.plan(LL, MIAMI.lat, MIAMI.lon, null, f.pad.lat, f.pad.lon), fine: ORB.visibility(LL, ORB.track(LL, 0.5), MIAMI.lat, MIAMI.lon).samples };
}

async function open(b, opts, { L, at, zip = true, feedUtc, perm = 'granted', reduce = false }) {
  const ctx = await b.newContext({ ...opts, reducedMotion: reduce ? 'reduce' : 'no-preference' });
  await ctx.route(/^https:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
  await ctx.route('**/launch/' + host.id + '/', async (r) => {
    const res = await r.fetch(); let h = await res.text();
    h = h.replace(/<script type="application\/json" id="luData">[^<]*<\/script>/, '<script type="application/json" id="luData">' + JSON.stringify(L) + '</script>');
    h = h.replace(/("utc":")[^"]+(")/, '$1' + L.utc + '$2');   // sawData: the same liftoff
    r.fulfill({ response: res, body: h, headers: { ...res.headers(), 'content-type': 'text/html; charset=utf-8' } });
  });
  // the site's feed, as night mode asks it each minute: the launch at the swapped time (or the late one)
  await ctx.route('**/launches.json', (r) => r.fulfill({ contentType: 'application/json', body: JSON.stringify({ launches: [{ id: host.id, utc: feedUtc || L.utc, st: 'go' }], recent: [] }) }));
  await ctx.addInitScript(({ zip, perm, Z }) => {
    try { localStorage.clear(); if (zip) { localStorage.setItem('radar.zip', '"' + Z.zip + '"'); localStorage.setItem('radar.zipinfo', JSON.stringify(Z)); } } catch (e) {}
    // iOS asks once (and Chrome now has requestPermission too, granted on Android without a prompt): the mock answers as the phone would
    if (window.DeviceOrientationEvent && perm) window.DeviceOrientationEvent.requestPermission = () => perm === 'error' ? Promise.reject(new Error('no')) : Promise.resolve(perm);
  }, { zip, perm, Z: MIAMI });
  const page = await ctx.newPage(), errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|ERR_FAILED|net::/.test(m.text())) errs.push(m.text()); });
  await page.clock.install({ time: at });
  await page.goto(BASE + 'launch/' + host.id + '/', { waitUntil: 'load' });
  return { ctx, page, errs };
}
const state = (p) => p.evaluate(() => window.NM ? Object.assign(NM.state(), { now: Date.now(), turn: (document.getElementById('nmArr') || { getAttribute: () => '' }).getAttribute('transform'), az: +((document.getElementById('nmArr') || { getAttribute: () => NaN }).getAttribute('data-az')) }) : null);
const rot = (t) => +(/rotate\((-?[\d.]+)/.exec(t || '') || [0, NaN])[1];
async function until(p, fn, ms = 6000) { for (let i = 0; i < ms / 100; i++) { if (await fn()) return true; await p.clock.runFor(100); await p.waitForTimeout(20); } return false; }

async function run(name, launch, opts, ios) {
  console.log('== ' + name);
  const b = await launch;
  // ---------------------------------------------------------------- Bandwagon 5, twilight, from Miami
  const B5 = flight('Bandwagon 5'), t0 = Date.parse(B5.L.utc), first = B5.p.v.first, last = B5.p.v.last;
  ok(['Yes', 'Likely'].includes(B5.p.r.level) && first != null, `${name}: Bandwagon 5 rates ${B5.p.r.level} from 33196, first visible at ${first} s`);
  let { ctx, page, errs } = await open(b, opts, { L: B5.L, at: t0 - 10 * 60000, perm: 'granted' });
  ok(await until(page, async () => page.isVisible('#nm')), `${name}: night mode opens by itself 10 minutes before liftoff for a ZIP that rates ${B5.p.r.level}`);
  let s = await state(page);
  ok(s && s.phase === 'before', `${name}: before liftoff: ${s && s.phase}`);
  ok(/^\d+:\d\d$/.test(await page.textContent('#nmCd')), `${name}: the countdown: ${await page.textContent('#nmCd')}`);
  const fx = NM.at(B5.p.v, first), d16 = ORB.dir16(fx.az);
  ok(new RegExp('^Look toward ' + d16 + ', \\d+ degrees up$').test(await page.textContent('#nmDir')), `${name}: ${await page.textContent('#nmDir')} (expected ${d16})`);
  ok(near(rot(s.turn), fx.az) < 0.6, `${name}: no compass: the diagram (north up) points at the first visible point, ${rot(s.turn)} vs ${fx.az.toFixed(1)}`);
  ok(/estimate/.test(await page.textContent('.nm-est')), `${name}: one line says it is an estimate`);
  // the compass: one tap, then mocked headings
  await page.click('#nmComp');
  for (const h of [0, 90, 180, 270]) {
    await page.evaluate(({ h, ios }) => {
      let e;
      if (ios) { e = new Event('deviceorientation'); Object.defineProperty(e, 'webkitCompassHeading', { value: h }); }
      else e = new DeviceOrientationEvent('deviceorientationabsolute', { alpha: (360 - h) % 360, beta: 5, gamma: 0, absolute: true });
      window.dispatchEvent(e);
    }, { h, ios });
    s = await state(page);
    ok(Math.abs(rot(s.turn) - NM.turn(fx.az, h)) < 0.6 && s.heading === h, `${name}: heading ${h}: the arrow turns ${rot(s.turn)}, expected ${NM.turn(fx.az, h)}`);
  }
  // 44 px targets, and the red mode
  const small = await page.evaluate(() => [...document.querySelectorAll('#nm button,#nm a,#nm input')].filter((x) => x.offsetParent && x.getBoundingClientRect().height < 44).map((x) => x.id || x.textContent));
  ok(!small.length, `${name}: every control in night mode is 44 px or taller: ${small.join(', ')}`);
  const contrast = () => page.evaluate(() => {
    const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
    const bg = lum(getComputedStyle(document.getElementById('nm')).backgroundColor);
    return Math.min(...[...document.querySelectorAll('#nm p,#nm button,#nm label')].filter((x) => x.offsetParent && x.textContent.trim()).map((x) => { const l = lum(getComputedStyle(x).color); return (Math.max(l, bg) + 0.05) / (Math.min(l, bg) + 0.05); }));
  });
  const c1 = await contrast();
  await page.click('#nmRed');
  const c2 = await contrast();
  ok(c1 >= 4.5 && c2 >= 4.5 && (await page.getAttribute('#nm', 'class')).includes('nm-red'), `${name}: AA contrast in night mode ${c1.toFixed(1)} and red mode ${c2.toFixed(1)}`);
  await page.click('#nmComp');   // stop the compass: the diagram again
  // liftoff, then Look now at the model's first visible second
  await page.clock.fastForward(t0 + (first - 1) * 1000 - (await page.evaluate(() => Date.now())));
  await until(page, async () => (await state(page)).phase === 'rising', 3000);
  s = await state(page);
  ok(s.phase === 'rising' && /^Liftoff\. It rises into view/.test(await page.textContent('#nmSt')), `${name}: one second before the first visible second: ${s.phase}, ${await page.textContent('#nmSt')}`);
  await until(page, async () => (await state(page)).phase === 'look', 3000);
  s = await state(page);
  const sec = (s.now - t0) / 1000;
  ok(s.phase === 'look' && Math.abs(sec - first) <= 1.2 && /Look now/.test(await page.textContent('#nmSt')), `${name}: Look now at ${sec.toFixed(1)} s, the model's first visible second is ${first}`);
  // the arrow follows the rocket: each second through the view, against the flight at half second steps
  let worst = 0, n = 0;
  for (let k = 0; k < 40 && (await state(page)).phase === 'look'; k++) {
    await page.clock.runFor(1000); await page.waitForTimeout(10);
    const q = await state(page), t = (q.now - t0) / 1000;
    const ref = B5.fine.reduce((a, x) => Math.abs(x.t - t) < Math.abs(a.t - t) ? x : a);
    if (Math.abs(ref.t - t) <= 0.26 && q.phase === 'look') { worst = Math.max(worst, near(q.az, ref.az), near(rot(q.turn), ref.az)); n++; }
  }
  if (process.env.SHOT) { await page.click('#nmRed'); await page.waitForTimeout(50); await page.screenshot({ path: process.env.SHOT + '-look-red-' + name + '.png' }).catch(() => {}); await page.click('#nmRed'); }
  ok(n >= 10 && worst <= 2, `${name}: the arrow tracks the rocket second by second: ${n} seconds checked, worst ${worst.toFixed(2)} degrees`);
  // the view ends: Did you see it?, the share card, I saw it
  await page.clock.fastForward(t0 + (last + 3) * 1000 - (await page.evaluate(() => Date.now())));
  await until(page, async () => (await state(page)).phase === 'gone', 3000);
  ok(await page.isVisible('#nmAfter') && /Did you see it\?/.test(await page.textContent('#nmAfter')), `${name}: after the view: Did you see it?`);
  await page.click('#nmCard'); await page.waitForTimeout(300);
  const card = await page.evaluate(() => { const c = document.querySelector('#nmCardBox canvas'); if (!c) return null; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let lit = 0;
    for (let k = 0; k < d.length; k += 4 * 101) if (d[k] + d[k + 1] + d[k + 2] > 300) lit++; return { w: c.width, h: c.height, lit, label: c.getAttribute('aria-label'), save: !!document.querySelector('#nmCardBox a[download]') }; });
  ok(card && card.w === 1080 && card.h === 1350 && card.lit > 100 && !/33196|Miami/.test(card.label) && card.save, `${name}: the share card: ${JSON.stringify(card)}`);
  await page.click('#nmSaw'); await page.waitForTimeout(300);
  ok(!(await page.isVisible('#nm')) && await page.isVisible('#sawForm'), `${name}: I saw it closes night mode and opens the log form on the page`);
  ok(!errs.length, `${name}: page errors: ${errs.slice(0, 3).join(' | ')}`);
  await ctx.close();

  // ---------------------------------------------------------------- Starship Flight 15, from Miami
  const SS = flight('Starlink Group 31-2'), ts = Date.parse(SS.L.utc);
  ({ ctx, page, errs } = await open(b, opts, { L: SS.L, at: ts - 5 * 60000 }));
  ok(await until(page, async () => page.isVisible('#nm')), `${name}: Starship Flight 15 (${SS.p.r.level}) opens night mode`);
  s = await state(page);
  ok(s.target && s.target.az > 225 && s.target.az < 315, `${name}: Starship: the arrow to the west (${s.target && s.target.az.toFixed(1)})`);
  // the network goes: night mode keeps going (the model is in the page)
  await ctx.setOffline(true);
  await page.clock.fastForward(ts + (SS.p.v.first + 2) * 1000 - (await page.evaluate(() => Date.now())));
  await until(page, async () => (await state(page)).phase === 'look', 3000);
  ok((await state(page)).phase === 'look', `${name}: offline once loaded: Look now still comes`);
  ok(!errs.length, `${name}: page errors: ${errs.slice(0, 3).join(' | ')}`);
  await ctx.close();

  // ---------------------------------------------------------------- the late liftoff: launches.json has the real time
  const late = new Date(Date.parse('2026-11-13T22:45:00Z') + 156000).toISOString().replace('.000', '');
  const SP = flight('Starlink Group 31-2', '2026-11-13T22:45:00Z');
  ({ ctx, page, errs } = await open(b, opts, { L: SP.L, at: Date.parse(SP.L.utc) - 3 * 60000, feedUtc: late }));
  await until(page, async () => page.isVisible('#nm'));
  ok(await until(page, async () => { const q = await state(page); return q && q.plan && q.plan.t0 === Date.parse(late); }), `${name}: a late liftoff retimes the view to ${late}`);
  await ctx.close();

  // ---------------------------------------------------------------- not for a ZIP that cannot see it; the button still opens it
  const far = { ...B5.L, lat: 64.8, lon: -147.7 };   // a pad far from Miami (an invented one for the test): Below horizon
  ({ ctx, page, errs } = await open(b, opts, { L: far, at: t0 - 10 * 60000 }));
  await page.clock.runFor(2000); await page.waitForTimeout(300);
  ok(!(await page.isVisible('#nm')), `${name}: no night mode by itself for a ZIP that cannot see the launch`);
  await page.click('#nmGo');
  ok(await until(page, async () => page.isVisible('#nm')), `${name}: the Launch night mode button opens it anyway`);
  ok(/Below horizon|stays below/.test((await page.textContent('#nmSt')) + (await page.textContent('#nmSub'))), `${name}: it says why: ${await page.textContent('#nmSt')} ${await page.textContent('#nmSub')}`);
  await page.click('#nmX');
  ok(!(await page.isVisible('#nm')), `${name}: Close`);
  await ctx.close();

  // ---------------------------------------------------------------- the compass denied; reduced motion
  ({ ctx, page, errs } = await open(b, opts, { L: B5.L, at: t0 - 20 * 60000, perm: ios ? 'denied' : 'granted', reduce: true }));
  await until(page, async () => page.isVisible('#nm'));
  await page.click('#nmComp'); await page.clock.runFor(3500); await page.waitForTimeout(200);
  const cm = await page.textContent('#nmCompM'); s = await state(page);
  ok(/not allowed|No compass reading|no compass/i.test(cm) && s.heading == null && near(rot(s.turn), fx.az) < 0.6, `${name}: compass ${ios ? 'denied' : 'silent'}: "${cm}", the diagram stays`);
  ok(await page.evaluate(() => [...document.querySelectorAll('#nm *')].every((x) => { const c = getComputedStyle(x); return c.animationName === 'none' && (c.transitionDuration === '0s' || c.transitionDuration === ''); })), `${name}: reduced motion: nothing animates`);
  await ctx.close();

  // ---------------------------------------------------------------- no ZIP: it asks
  ({ ctx, page, errs } = await open(b, opts, { L: B5.L, at: t0 - 10 * 60000, zip: false }));
  await page.clock.runFor(1000);
  ok(!(await page.isVisible('#nm')), `${name}: no ZIP: it does not open by itself`);
  await page.click('#nmGo');
  await until(page, async () => page.isVisible('#nmZip'));
  ok(await page.isVisible('#nmZip') && /ZIP/.test(await page.textContent('#nmSt')), `${name}: no ZIP: night mode asks for one`);
  await page.fill('#nmZipI', '33196'); await page.click('#nmZip button[type=submit]');
  ok(await until(page, async () => /^Look toward /.test((await page.textContent('#nmDir').catch(() => '')) || ''), 8000), `${name}: a typed ZIP gives the direction: ${await page.textContent('#nmDir').catch(() => '')}`);
  const side = await page.evaluate(() => document.getElementById('nm').scrollWidth - innerWidth);
  ok(side <= 0, `${name}: no sideways scroll in night mode`);
  ok(!errs.length, `${name}: page errors: ${errs.slice(0, 3).join(' | ')}`);
  // after the error check: WebKit's screenshot adds a style of its own that the page's policy refuses
  if (process.env.SHOT) await page.screenshot({ path: process.env.SHOT + '-' + name + '.png' });
  await ctx.close();
  await b.close();
}

(async () => {
  if (!host) { console.log('night: the build has no upcoming launch page with Look Up (run it with a feed)'); process.exit(1); }
  const port = await freePort(); BASE = `http://127.0.0.1:${port}/`;
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(port)], { stdio: 'ignore' });
  for (let i = 0; i < 50; i++) { const up = await new Promise((r) => { const s = net.connect(port, '127.0.0.1', () => { s.end(); r(true); }); s.on('error', () => r(false)); }); if (up) break; await new Promise((r) => setTimeout(r, 100)); }
  const want = (process.env.BROWSERS || 'chromium').split(',');
  try {
    if (want.includes('chromium')) await run('chromium', pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), { ...pw.devices['Pixel 7'] }, false);
    if (want.includes('webkit')) await run('webkit', pw.webkit.launch(), { ...pw.devices['iPhone 13'] }, true);
  } catch (e) { fails++; console.log('  FAIL', e.stack || e); }
  server.kill();
  console.log(`night: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
