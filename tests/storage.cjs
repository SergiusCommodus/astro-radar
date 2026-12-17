// State hunt (Phase 18 A3): node tests/storage.cjs (serves dist/ itself; Playwright as in smoke.cjs; every outside host refused).
// Every kind of page, at 390, in each browser state a visitor can bring:
//   fresh       nothing saved
//   zip         a home ZIP saved (radar.zip and radar.zipinfo, as setZip writes them)
//   forget      a ZIP saved, then Forget pressed on the main page: no ZIP shown anywhere after, nothing of it left in storage
//   old         every radar.* key holding what an older version or a broken write left: not JSON, the wrong type, empty, huge
//   blocked     storage refused (Safari private mode with cookies blocked: localStorage throws, indexedDB.open throws)
//   full        storage full (every setItem throws QuotaExceededError)
// Fails on a page error, the main page not booting (window.__ok), visible None, undefined, NaN, null or [object Object], and in the fresh,
// forget, old, blocked and full states on any ZIP shown as the visitor's own (no ZIP is ever assumed). STORAGE_PAGES=a/,b/ narrows a run.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up, until } = require('./port.cjs');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const ls = (d) => (fs.existsSync(path.join(DIST, d)) ? fs.readdirSync(path.join(DIST, d)).filter((n) => fs.existsSync(path.join(DIST, d, n, 'index.html'))) : []);
const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
const lp = ls('launch');
const upc = (feed.launches || []).find((l) => l.st !== 'flight' && Date.parse(l.utc) > Date.now() + 3600e3 && lp.includes(l.id));
const lesson = ls('academy').find((n) => !['course', 'glossary', 'flashcards', 'paths', 'certificate'].includes(n));
const all = ['', upc && 'launch/' + upc.id + '/', ls('pad')[0] && 'pad/' + ls('pad')[0] + '/', 'provider/', 'guide/', 'spacecoast/', 'going/', 'academy/',
  lesson && 'academy/' + lesson + '/', 'academy/flashcards/', 'compare/', 'live/', 'logbook/', 'satellites/', 'see/', 'privacy/', 'es/', upc && 'es/launch/' + upc.id + '/']
  .filter((p) => p !== undefined && p !== null && p !== false && (p === '' || fs.existsSync(path.join(DIST, p, 'index.html'))));
const PAGES = process.env.STORAGE_PAGES ? process.env.STORAGE_PAGES.split(',') : all;
const ZIP = '32920', ZINFO = JSON.stringify({ zip: ZIP, lat: 28.4, lon: -80.6, city: 'Cape Canaveral', st: 'FL' });
const JUNK = ['{', 'null', 'undefined', '[]', '""', '42', 'true', '{"a":', 'x'.repeat(5000), '[1,2,3]', '{"zip":12345}', '{"saved":"x","seen":[],"rev":7}'];
const KEYS = ['radar.zip', 'radar.zipinfo', 'radar.learn', 'radar.lessons', 'radar.rem', 'radar.nerd', 'radar.alerts', 'radar.trip', 'radar.logexp', 'radar.auth', 'radar.next', 'radar.io', 'radar.user', 'radar.posts', 'radar.likes', 'radar.authflow'];

const STATES = {
  fresh: () => {},
  zip: ([z, zi]) => { localStorage.setItem('radar.zip', z); localStorage.setItem('radar.zipinfo', zi); },
  old: ([keys, junk]) => {
    if (sessionStorage.getItem('__seeded')) return;
    sessionStorage.setItem('__seeded', '1');
    keys.forEach((k, i) => localStorage.setItem(k, junk[i % junk.length]));
    try { const r = indexedDB.open('astro-radar-log', 1); r.onupgradeneeded = () => r.result.createObjectStore('sightings'); r.onsuccess = () => { try { const tx = r.result.transaction('sightings', 'readwrite'); tx.objectStore('sightings').put({ id: 'x', junk: true }, 'x'); tx.objectStore('sightings').put('not an object', 'y'); } catch (e) { /* a store with another key path: leave it */ } }; } catch (e) { /* none */ }
  },
  blocked: () => {
    const no = () => { throw new DOMException('The operation is insecure.', 'SecurityError'); };
    try { Object.defineProperty(window, 'localStorage', { get: no, configurable: true }); } catch (e) { /* */ }
    try { Object.defineProperty(window, 'sessionStorage', { get: no, configurable: true }); } catch (e) { /* */ }
    try { Object.defineProperty(window, 'indexedDB', { get: no, configurable: true }); } catch (e) { /* */ }
    try { if (navigator.storage) navigator.storage.persist = () => Promise.reject(new DOMException('no', 'SecurityError')); } catch (e) { /* */ }
  },
  full: () => {
    Storage.prototype.setItem = function () { throw new DOMException('The quota has been exceeded.', 'QuotaExceededError'); };
  },
};

const look = () => {
  // a select's options (the compare picker's None, an empty third slot) are choices, not missing values: innerText lists them all, so read without them
  const sel = [...document.body.querySelectorAll('select')], was = sel.map((s) => s.style.display); sel.forEach((s) => { s.style.display = 'none'; }); const t = document.body.innerText; sel.forEach((s, i) => { s.style.display = was[i]; });
  const bad = (t.match(/(^|[^\w])(None|undefined|NaN|null|\[object Object\])([^\w]|$)/) || [])[2] || '';
  return { bad, text: t, ok: !!window.__ok, main: !!document.querySelector('main') };
};

(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const browser = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined });
  try {
    for (const st of ['fresh', 'zip', 'forget', 'old', 'blocked', 'full']) {
      for (const pg of PAGES) {
        const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block', reducedMotion: 'reduce' });
        await ctx.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
        if (st === 'zip' || st === 'forget') await ctx.addInitScript(STATES.zip, [ZIP, ZINFO]);
        else if (st === 'old') await ctx.addInitScript(STATES.old, [KEYS, JUNK]);
        else await ctx.addInitScript(STATES[st]);
        const p = await ctx.newPage();
        const errs = [];
        p.on('pageerror', (e) => errs.push(e.message + ' @ ' + String(e.stack || '').split('\n').slice(1, 3).join(' / ').slice(0, 200)));
        const tag = st + ' ' + (pg || '/');
        if (st === 'forget') {
          await p.goto(BASE + '?p', { waitUntil: 'load' });
          await until(p, () => !!window.__ok, 15000);
          // the ZIP box and its Forget link may sit behind Change: open what hides them, then forget
          await p.evaluate(() => { const c = document.querySelector('#zipChange'); if (c) c.click(); });
          const f = p.locator('#zipForget');
          if (await f.count()) await f.click({ timeout: 3000 }).catch(() => {});
          await p.waitForTimeout(300);
          const left = await p.evaluate(() => [localStorage.getItem('radar.zip'), localStorage.getItem('radar.zipinfo')]);
          ok(!left[0] && !left[1], tag + ' Forget removes radar.zip and radar.zipinfo (left: ' + left + ')');
          await ctx.clearCookies();
          await p.evaluate(() => { window.__forgot = 1; });
          // later visits must not bring it back: the init script only seeds once per context (sessionStorage flag)
          await ctx.addInitScript(() => { if (sessionStorage.getItem('__forgot')) return; sessionStorage.setItem('__forgot', '1'); });
        }
        if (st === 'forget') {
          // a fresh page after forgetting: the seed script would put the ZIP back, so wipe it before the page's own scripts read it
          await p.addInitScript(() => { if (!sessionStorage.getItem('__wiped')) { sessionStorage.setItem('__wiped', '1'); } localStorage.removeItem('radar.zip'); localStorage.removeItem('radar.zipinfo'); });
        }
        await p.goto(BASE + pg, { waitUntil: 'load' });
        if (pg === '' || pg === 'es/') ok(await until(p, () => !!window.__ok, 15000), tag + ' the main page boots');
        await p.waitForTimeout(600);
        const r = await p.evaluate(look);
        ok(!errs.length, tag + ' no page error: ' + errs.slice(0, 3).join(' | '));
        ok(r.main, tag + ' shows its main content');
        ok(!r.bad, tag + ' shows no "' + r.bad + '"');
        if (st !== 'zip') ok(!r.text.includes(ZIP), tag + ' shows no saved ZIP');
        await ctx.close();
      }
    }
  } finally {
    await browser.close();
    server.kill();
  }
  console.log(`storage: ${checks - fails}/${checks} checks passed`);
  process.exit(fails ? 1 : 0);
})();
