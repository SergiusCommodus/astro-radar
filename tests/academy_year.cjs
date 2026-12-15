// Your year in the Academy (Phase 16 C2): node tests/academy_year.cjs (serves dist/ itself; build first)
//   no lessons this year: no button; some: a button that makes a 1080 by 1350 PNG; the card holds no name, place or day (checked in the code that draws it); Spanish
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const P = require('./port.cjs');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || P.free()), BASE = `http://127.0.0.1:${PORT}/`;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await P.up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const [lang, w] of [['', 390], ['es/', 1440]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: 900 }, acceptDownloads: true, serviceWorkers: 'block' });
      const out = []; await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { out.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
      await p.goto(BASE + lang + 'academy/', { waitUntil: 'load' }); await p.waitForTimeout(500);
      ok(await p.locator('#acYear').count() === 0, `${lang || 'en'} ${w}: no lessons, no year button`);
      const yr = await p.evaluate(() => new Date().getFullYear());
      const slugs = await p.evaluate(() => [...document.querySelectorAll('#acGrid .ac-c')].map((c) => c.getAttribute('data-slugs').split(' ')));
      // two lessons this year, one last year: only this year's count
      await p.evaluate(([a, y]) => localStorage.setItem('radar.lessons', JSON.stringify({ [a[0]]: y + '-03-05', [a[1]]: y + '-04-09', [a[2]]: (y - 1) + '-06-01' })), [slugs[0], yr]);
      await p.goto(BASE + lang + 'academy/', { waitUntil: 'load' }); await p.waitForTimeout(600);
      ok(await p.locator('#acYear').count() === 1, `${lang || 'en'} ${w}: a button once a lesson is done this year`);
      ok((await p.locator('#acYear').boundingBox()).height >= 44, `${lang || 'en'} ${w}: 44 px`);
      ok(lang ? /año/.test(await p.textContent('#acYear')) : /year card/.test(await p.textContent('#acYear')), `${lang || 'en'}: label`);
      const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#acYear')]);
      const f = await dl.path(), buf = fs.readFileSync(f);
      ok(dl.suggestedFilename() === 'astro-academy-year.png' && buf.slice(1, 4).toString() === 'PNG', `${lang || 'en'}: a PNG is saved`);
      ok(buf.readUInt32BE(16) === 1080 && buf.readUInt32BE(20) === 1350, `${lang || 'en'}: 1080 by 1350`);
      ok(!out.length && !errs.length, `${lang || 'en'}: nothing sent, no errors ${errs[0] || ''}`);
      await ctx.close();
    }
    // what the card draws: no name, place or date in the drawing code
    const js = fs.readFileSync(path.join(DIST, 'academy.js'), 'utf8'), i = js.indexOf("id = 'acYear'"), blk = js.slice(i, i + 3200);
    ok(!/zip|radar\.zip|display_name|getDate|toLocaleDate/i.test(blk), 'the year card code reads no ZIP, name or day of the month');
  } finally { await b.close(); server.kill(); }
  console.log(`academy_year: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
