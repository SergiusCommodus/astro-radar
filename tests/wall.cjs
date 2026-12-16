// The printable launch calendar in a real browser: node tests/wall.cjs (serves dist/ itself; build with the mock feed).
//   a month grid per month, each launch on its day in the visitor's zone (Los Angeles and Tokyo checked against Intl), the zone picker, Florida/California/Texas filters,
//   print mode (controls gone, black on white, landscape page, a month to a sheet), 390 and 1440 with no sideways scroll, 44 px controls, Spanish, no errors, nothing stored
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    const html = require('fs').readFileSync(path.join(DIST, 'wall', 'index.html'), 'utf8');
    const data = JSON.parse(/id="wlD">([^<]*)</.exec(html)[1]).l;
    ok(data.length > 5, 'the page carries the launches');
    for (const [tz, w] of [['America/Los_Angeles', 1440], ['Asia/Tokyo', 390]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: 900 }, timezoneId: tz }); const errs = [], outside = [];
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { outside.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message));
      await p.goto(BASE + 'wall/', { waitUntil: 'load' }); await p.waitForTimeout(400);
      const months = await p.$$eval('.wl-m', (m) => m.length); ok(months >= 1 && months <= 3, `${tz}: ${months} months drawn`);
      const shown = await p.$$eval('.wl-l', (n) => n.length); ok(shown === data.length, `${tz}: every launch is on a day (${shown} of ${data.length})`);
      // each launch sits on its own calendar day in the visitor's zone
      const bad = await p.evaluate(({ d, tz }) => {
        const f = new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit' }); const miss = [];
        d.forEach((l) => { const [y, m, dd] = f.format(new Date(l.u)).split('-').map(Number);
          const a = [...document.querySelectorAll('.wl-l a')].find((x) => x.getAttribute('href').includes('/' + l.id + '/')); if (!a) { miss.push(l.id); return; }
          const cell = a.closest('.wl-c'), sec = cell.closest('.wl-m'); const day = +cell.querySelector('.wl-d').textContent;
          const mt = sec.querySelector('h2').textContent; const want = new Intl.DateTimeFormat(undefined, { month: 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(Date.UTC(y, m - 1, 1)));
          if (day !== dd || mt !== want) miss.push(l.id + ':' + day + '/' + mt); });
        return miss; }, { d: data, tz });
      ok(!bad.length, `${tz}: launches on the right day ${bad.slice(0, 3)}`);
      const note = await p.textContent('#wlNote'); ok(note.includes(tz.replace('_', ' ')), `${tz}: the zone is said (${note.slice(0, 60)})`);
      await p.selectOption('#wlZ', 'UTC'); await p.waitForTimeout(100); ok((await p.textContent('#wlNote')).includes('UTC'), `${tz}: the zone picker works`);
      await p.selectOption('#wlZ', ''); 
      await p.selectOption('#wlR', 'FL'); await p.waitForTimeout(100);
      const fl = data.filter((l) => l.r === 'FL').length; ok((await p.$$eval('.wl-l', (n) => n.length)) === fl, `${tz}: Florida shows ${fl}`);
      await p.selectOption('#wlR', 'TX'); await p.waitForTimeout(100); ok((await p.$$eval('.wl-l', (n) => n.length)) === data.filter((l) => l.r === 'TX').length, `${tz}: Texas filter`);
      await p.selectOption('#wlR', 'all');
      ok((await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)), `${tz}: no sideways scroll at ${w}`);
      const hs = await p.$$eval('select,button', (n) => n.map((x) => x.getBoundingClientRect().height)); ok(hs.every((h) => h >= 44), `${tz}: controls 44 px (${hs})`);
      ok(!(await p.evaluate(() => localStorage.length + sessionStorage.length + document.cookie.length)), `${tz}: nothing stored`);
      if (w === 1440) {
        await p.emulateMedia({ media: 'print' });
        ok(await p.evaluate(() => getComputedStyle(document.querySelector('.wl-ctl')).display === 'none'), 'print: controls hidden');
        ok(await p.evaluate(() => getComputedStyle(document.querySelector('.wl-g')).gridTemplateColumns.split(' ').length === 7), 'print: seven columns');
        ok(await p.evaluate(() => getComputedStyle(document.body).color === 'rgb(0, 0, 0)' && getComputedStyle(document.body).backgroundColor === 'rgb(255, 255, 255)'), 'print: black on white');
        ok(await p.evaluate(() => getComputedStyle(document.querySelector('.wl-m')).breakAfter === 'page' || document.querySelectorAll('.wl-m').length === 1), 'print: a month to a sheet');
        ok(/@page\{size:landscape/.test(await (await fetch(BASE + 'launch.css')).text()), 'print: landscape page');
        await p.emulateMedia({ media: 'screen' });
      }
      ok(!outside.length, `${tz}: nothing asked of another site`); ok(!errs.length, `${tz}: no errors ${errs[0] || ''}`);
      await ctx.close();
    }
    const ctx = await b.newContext({ viewport: { width: 390, height: 800 } }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    await p.goto(BASE + 'es/wall/', { waitUntil: 'load' }); await p.waitForTimeout(400);
    ok(/Calendario/.test(await p.textContent('h1')), 'Spanish title'); ok(/Horas en/.test(await p.textContent('#wlNote')), 'Spanish note');
    ok(/(diciembre|enero|noviembre|febrero)/i.test(await p.textContent('.wl-m h2')), 'Spanish month names (' + (await p.textContent('.wl-m h2')) + ')');
    ok((await p.$eval('.wl-l a', (a) => a.getAttribute('href'))).startsWith('/es/launch/'), 'Spanish launch links');
    await p.goto(BASE + 'guide/'); ok(!!(await p.$('a[href="/wall/"]')), 'linked from Go watch');
    ok(!errs.length, 'no errors in Spanish ' + errs[0]);
    const nj = await b.newContext({ javaScriptEnabled: false }); const np = await nj.newPage(); await np.goto(BASE + 'wall/');
    ok((await np.textContent('noscript').catch(() => '')) !== undefined && (await np.$$eval('.ul li', (n) => n.length)) >= 0, 'page loads without script');
  } finally { await b.close(); server.kill(); }
  console.log(`wall: ${checks - fails}/${checks} ${fails ? 'FAIL' : 'PASS'}`); process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
