// Compare rockets in a real browser: node tests/compare.cjs (serves dist/ itself; build with the mock feed).
//   keyboard selects, ?r= in and out, three columns at 390 with no sideways scroll, Not listed, 44 px controls, Spanish, no errors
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
    for (const w of [1440, 390]) {
      const ctx = await b.newContext({ viewport: { width: w, height: 844 } }); const errs = [], outside = [];
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { outside.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message));
      await p.goto(BASE + 'compare/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      const cols = () => p.evaluate(() => { const h = document.querySelectorAll('#cmpT thead th a').length, b = document.querySelectorAll('#cmpT tbody tr:first-child td').length; return h === b ? h : -1; });   // the body must follow the header   // the rocket columns (the first header is the screen reader corner, Phase 18 A)
      ok(await cols() === 3, `${w}: three columns by default`);
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: no sideways scroll`);
      const hs = await p.evaluate(() => [...document.querySelectorAll('.cmp-s,#cmpCopy,#cmpT thead a')].map((e) => e.getBoundingClientRect().height));
      ok(hs.length >= 7 && hs.every((h) => h >= 43.9), `${w}: controls are 44 px`);
      const slugs = await p.evaluate(() => [...document.querySelectorAll('.cmp-s')[0].options].map((o) => o.value).filter(Boolean));
      await p.selectOption('#cmpS2', ''); await p.waitForTimeout(100);
      ok(await cols() === 2, `${w}: None drops a column`);
      ok(/[?&]r=[^,&]+,[^,&]+$/.test(await p.evaluate(() => location.search)), `${w}: the address keeps the choice`);
      await p.goto(BASE + 'compare/?r=' + slugs[1] + ',' + slugs[0], { waitUntil: 'load' }); await p.waitForTimeout(200);
      ok(await cols() === 2 && await p.inputValue('#cmpS0') === slugs[1], `${w}: ?r= sets the picks`);
      await p.goto(BASE + 'compare/?r=nonsense,<b>', { waitUntil: 'load' }); await p.waitForTimeout(200);
      ok(await cols() === 3, `${w}: a bad ?r= falls back to the default`);
      await p.goto(BASE + 'compare/?r=%E0%A4%A', { waitUntil: 'load' }); await p.waitForTimeout(200);   // Phase 17 C1: a link that is not valid UTF-8 threw in decodeURIComponent and left the table empty
      ok(await cols() === 3 && !errs.length, `${w}: a malformed ?r= (%E0%A4%A) falls back to the default, no error ${errs[0] || ''}`);
      await p.focus('#cmpS0'); await p.keyboard.press('ArrowDown'); await p.waitForTimeout(100);
      ok(await p.evaluate(() => document.querySelector('.cmp-s').value) !== '', `${w}: keyboard changes a pick`);
      const cells = await p.locator('#cmpT tbody td').allTextContents();
      ok(cells.every((c) => c.trim().length > 0), `${w}: every cell has text`);
      await p.goto(BASE + 'es/compare/', { waitUntil: 'load' }); await p.waitForTimeout(400);
      ok((await p.locator('h1').textContent()).includes('Comparar'), `${w}: Spanish title`);
      ok(!(await p.locator('#cmpT').textContent()).includes('Not listed'), `${w}: Spanish has no Not listed`);
      ok(errs.length === 0, `${w}: no page errors ${errs[0] || ''}`); ok(outside.length === 0, `${w}: nothing from outside ${outside[0] || ''}`);
      await ctx.close();
    }
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `compare: ${fails} FAIL of ${checks}` : `compare: ${checks}/${checks} PASS`);
  process.exit(fails ? 1 : 0);
})();
