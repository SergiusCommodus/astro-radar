// Sound on liftoff (Phase 5 M4): node tests/liftoffsound.cjs. In Launch night mode the Sound button is off by default; no audio is made until it is tapped;
// once on, exactly one sound plays at its time (a tone at liftoff from far away) and not again; a launch page with sound left off makes none.
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const Z = { zip: '33196', lat: 25.6, lon: -80.4, city: 'Miami' };
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const pages = fs.readdirSync(path.join(DIST, 'launch')).map((d) => { try { const h = fs.readFileSync(path.join(DIST, 'launch', d, 'index.html'), 'utf8'); const m = /id="luData">([^<]*)</.exec(h); return m && /id="nmGo"/.test(h) ? { d, L: JSON.parse(m[1]) } : null; } catch (e) { return null; } }).filter(Boolean);
async function open(b, host, afterToggle) {
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' });
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
  await c.addInitScript((Z) => {
    try { localStorage.setItem('radar.zip', '"' + Z.zip + '"'); localStorage.setItem('radar.zipinfo', JSON.stringify(Z)); } catch (e) {}
    window.__au = { ctor: 0, start: 0, kinds: [] };
    const mk = (kind) => () => ({ connect() {}, start() { window.__au.start++; window.__au.kinds.push(kind); }, stop() {}, frequency: { value: 0 }, buffer: null, type: '' });
    window.AudioContext = function () { window.__au.ctor++; return { currentTime: 0, sampleRate: 8000, destination: {}, resume() {}, close() {}, createGain: () => ({ connect() {}, gain: { setValueAtTime() {}, exponentialRampToValueAtTime() {} } }),
      createBuffer: (c, n) => ({ getChannelData: () => new Float32Array(n) }), createBufferSource: mk('rumble'), createBiquadFilter: () => ({ connect() {}, frequency: { value: 0 }, type: '' }), createOscillator: mk('tone') }; };
  }, Z);
  const p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
  const t0 = Date.parse(host.L.utc);
  await p.clock.install({ time: t0 - 90000 });
  await p.goto(BASE + 'launch/' + host.d + '/', { waitUntil: 'load' });
  // polled with evaluate, not waitForFunction: with the fake clock the latter compiles its predicate with eval, which the page's policy refuses on CI
  for (let i = 0; i < 40 && !(await p.evaluate(() => !!(window.LU && window.LU.last))); i++) await p.waitForTimeout(300);
  await p.waitForTimeout(500); if (!(await p.isVisible('#nm'))) await p.click('#nmGo');
  await p.waitForSelector('#nm', { timeout: 8000 });
  return { c, p, errs, t0 };
}
(async () => {
  ok(pages.length > 0, 'a launch page with night mode');
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    // sound left off: nothing is ever made
    let o = await open(b, pages[0]);
    ok(await o.p.getAttribute('#nmSnd', 'aria-pressed') === 'false' && /off/i.test(await o.p.textContent('#nmSnd')), 'off by default');
    await o.p.clock.runFor(120000);
    let au = await o.p.evaluate(() => window.__au); ok(au.ctor === 0 && au.start === 0, 'sound off: no audio context, no sound ' + JSON.stringify(au)); ok(!o.errs.length, 'no errors ' + o.errs); await o.c.close();
    // sound on before liftoff: one sound at the time, once
    o = await open(b, pages[0]);
    au = await o.p.evaluate(() => window.__au); ok(au.ctor === 0, 'opening night mode makes no audio context');
    await o.p.click('#nmSnd'); au = await o.p.evaluate(() => window.__au); ok(au.ctor === 1 && au.start === 0, 'the tap makes the audio, nothing plays yet ' + JSON.stringify(au));
    ok(await o.p.getAttribute('#nmSnd', 'aria-pressed') === 'true', 'pressed');
    await o.p.clock.runFor(60000); au = await o.p.evaluate(() => window.__au); ok(au.start === 0, 'nothing before liftoff');
    await o.p.clock.runFor(45000); au = await o.p.evaluate(() => window.__au); ok(au.start === 1 && au.kinds[0] === 'tone', 'one tone at liftoff from far away ' + JSON.stringify(au));
    await o.p.clock.runFor(60000); au = await o.p.evaluate(() => window.__au); ok(au.start === 1, 'and not again ' + JSON.stringify(au));
    await o.p.click('#nmSnd'); ok(/off/i.test(await o.p.textContent('#nmSnd')), 'tap again turns it off'); ok(!o.errs.length, 'no errors ' + o.errs); await o.c.close();
    // a tap long after liftoff plays nothing
    o = await open(b, pages[0]); await o.p.clock.runFor(150000); await o.p.click('#nmSnd'); await o.p.clock.runFor(5000);
    au = await o.p.evaluate(() => window.__au); ok(au.start === 0, 'a tap after liftoff plays no stale sound ' + JSON.stringify(au)); await o.c.close();
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `FAILED ${fails} of ${checks}` : `ok ${checks} checks`); process.exit(fails ? 1 : 0);
})();
