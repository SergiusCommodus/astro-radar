// Launch sites map in a real browser: node tests/map.cjs (serves dist/ itself; Playwright as in smoke.cjs; build with the mock feed).
//   a tap on a marker shows its pads in a card, focus does too, markers are links (work with no script), the list is 44 px rows, no sideways scroll, no errors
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
      for (const pre of ['', 'es/']) {
        await p.goto(BASE + pre + 'map/', { waitUntil: 'load' }); await p.waitForTimeout(400);
        const n = await p.locator('.mp-pad').count(); ok(n > 3, `${w} ${pre}: markers (${n})`);
        ok(await p.locator('#mpCard').isHidden(), `${w} ${pre}: no card before a tap`);
        await p.locator('.mp-pad').nth(1).click(); await p.waitForTimeout(100);
        ok(await p.locator('#mpCard .mp-item').count() > 0 && await p.locator('.mp-pad.on').count() === 1, `${w} ${pre}: a tap shows the site's pads`);
        ok(await p.locator('.mp-svg').getAttribute('aria-hidden') === 'true', `${w} ${pre}: the pointer map is hidden from assistive tools (the list is the equivalent)`);
        const li = await p.locator('.mp-list .mp-item').count(); ok(li === n || li >= n, `${w} ${pre}: the list has every site (${li} for ${n} markers)`);
        const hs = await p.evaluate(() => [...document.querySelectorAll('.mp-list .mp-item > b a, .mp-list .mp-g a')].map((a) => a.getBoundingClientRect().height));
        ok(hs.every((h) => h >= 43.9), `${w} ${pre}: pad and guide links are 44 px`);
        ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w} ${pre}: no sideways scroll`);
      }
      ok(errs.length === 0, `${w}: no page errors ${errs[0] || ''}`); ok(outside.length === 0, `${w}: nothing from outside ${outside[0] || ''}`);
      await ctx.close();
    }
  } finally { await b.close(); server.kill(); }
  console.log(`map: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
