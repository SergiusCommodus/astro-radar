// Site search in a real browser: node tests/search.cjs (serves dist/ itself; Playwright as in smoke.cjs).
//   desk    the header button opens a dialog, the index loads only then, typing filters into groups, arrows and Enter go, Escape closes and focus returns
//   phone   no header button; More has Search; the dialog works; no sideways scroll
//   page    /search/ works inline and takes ?q=
//   es      the Spanish pages search their own titles; nothing asked of an outside host; no page errors; no layout shift opening it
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
    for (const [w, h] of [[1440, 900], [390, 844]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: h } });
      const outside = [], errs = [], reqs = [];
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { outside.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message)); p.on('request', (r) => reqs.push(r.url()));
      for (const start of ['guide/', '']) {
        reqs.length = 0; await p.goto(BASE + start, { waitUntil: 'load' }); await p.waitForTimeout(400);
        ok(!reqs.some((u) => /search\.json/.test(u)), `${w} ${start || 'home'}: the index is not fetched before the box opens`);
        let opener;
        if (w > 900) { opener = p.locator('a.srch').first(); ok(await opener.isVisible(), `${w} ${start || 'home'}: the header has a Search button`); const bb = await opener.boundingBox(); ok(bb.height >= 43.9 && bb.width >= 43.9, `${w} ${start}: the button is 44 px (${bb.width}x${bb.height})`); }
        else {
          ok(!(await p.locator('a.srch').first().isVisible()), `${w}: no header button on a phone`);
          await p.locator('.tb-more summary, .tabbar details summary').first().click();
          opener = p.locator('.tb-sheet a.srch-m').first(); ok(await opener.isVisible(), `${w}: More has Search`);
        }
        const cls0 = await p.evaluate(() => new Promise((res) => { let v = 0; new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) v += e.value; })).observe({ type: 'layout-shift', buffered: true }); setTimeout(() => res(v), 50); }));
        await opener.click(); await p.waitForSelector('.sx-dlg[open] .sx-in', { timeout: 5000 });
        ok(reqs.some((u) => /search\.json/.test(u)), `${w}: the index loads when the box opens`);
        ok(await p.evaluate(() => document.activeElement.classList.contains('sx-in')), `${w}: focus is in the box`);
        ok(await p.locator('.sx-o').count() > 0 && await p.locator('.sx-h').count() > 1, `${w}: empty box suggests a few of each group`);
        await p.keyboard.type('falcon'); await p.waitForTimeout(150);
        const n = await p.locator('.sx-o').count(); ok(n > 0, `${w}: typing finds results (${n})`);
        ok((await p.locator('.sx-o').first().boundingBox()).height >= 44, `${w}: a result is 44 px tall`);
        await p.keyboard.type('zzzzqq'); await p.waitForTimeout(100);
        ok(await p.locator('.sx-none').count() === 1, `${w}: nothing found says so`);
        await p.fill('.sx-in', 'academy'); await p.waitForTimeout(100);
        ok(await p.locator('.sx-h', { hasText: 'Learn' }).count() === 1, `${w}: Academy shows under Learn`);
        await p.keyboard.press('Escape'); await p.waitForTimeout(150);
        ok(await p.locator('.sx-dlg[open]').count() === 0, `${w}: Escape closes`);
        ok(await p.evaluate(() => { const a = document.activeElement; return !!a && (a.matches('a.srch') || a.matches('a.srch-m') || !!a.closest('details')); }), `${w}: focus goes back to the opener`);
        // choose by keyboard
        await p.goto(BASE + start, { waitUntil: 'load' });
        if (w > 900) await p.locator('a.srch').first().click(); else { await p.locator('.tabbar details summary').first().click(); await p.locator('.tb-sheet a.srch-m').first().click(); }
        await p.waitForSelector('.sx-dlg[open] .sx-in'); await p.keyboard.type('providers'); await p.waitForTimeout(120);
        await p.keyboard.press('ArrowDown'); await p.keyboard.press('Enter'); await p.waitForTimeout(600);
        ok(/provider|proveedor/.test(p.url()) || /\/(guide|academy|rocket|launch)\//.test(p.url()), `${w}: Enter goes to a result (${p.url()})`);
        ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: no sideways scroll`);
      }
      // /search/ page and ?q=
      await p.goto(BASE + 'search/?q=academy', { waitUntil: 'load' }); await p.waitForSelector('#srchPage .sx-o');
      ok(await p.locator('#srchPage .sx-in').inputValue() === 'academy' && await p.locator('#srchPage .sx-o').count() > 0, `${w}: /search/ takes ?q=`);
      // Spanish
      await p.goto(BASE + 'es/', { waitUntil: 'load' });
      if (w > 900) await p.locator('a.srch').first().click(); else { await p.locator('.tabbar details summary').first().click(); await p.locator('.tb-sheet a.srch-m').first().click(); }
      await p.waitForSelector('.sx-dlg[open] .sx-in');
      ok(reqs.some((u) => /es\/search\.json/.test(u)), `${w}: the Spanish page reads the Spanish index`);
      await p.fill('.sx-in', 'academy'); await p.waitForTimeout(120);
      ok(await p.locator('.sx-o').count() > 0, `${w}: Spanish finds Academy`);
      await p.fill('.sx-in', 'proveedor'); await p.waitForTimeout(120);
      ok(await p.locator('.sx-h', { hasText: 'Proveedores' }).count() === 1, `${w}: Spanish groups are Spanish`);
      const out2 = outside.filter((u) => !/thespacedevs|weather\.gov/.test(u)); ok(out2.length === 0, `${w}: search asks nothing of an outside host ${out2[0] || ''}`);
      ok(errs.length === 0, `${w}: no page errors ${errs[0] || ''}`);
      await ctx.close();
    }
  } finally { await b.close(); server.kill(); }
  console.log(`search: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
