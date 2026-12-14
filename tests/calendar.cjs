// Launch calendar in a real browser: node tests/calendar.cjs (serves dist/ itself; Playwright as in smoke.cjs; build with the mock feed).
//   switch   List is the default; Calendar loads calendar.js only when chosen; List brings the rows back
//   grid     from 768 px a month grid, days with launches are buttons with a count, today is marked, a tap shows that day's launches with their pages
//   agenda   on a phone the same days as an agenda, each launch linking its page
//   months   previous and next stay inside the feed's window plus 7 days
//   zip      with a ZIP saved a Look Up dot shows on a day
//   es       Spanish month and weekday names
//   quiet    a feed redraw with nothing changed does not touch the DOM; no sideways scroll; no page errors; nothing from outside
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
    for (const [w, h, zip] of [[1440, 900, false], [390, 844, false], [1440, 900, true]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: h }, timezoneId: 'America/New_York', locale: 'en-US' });
      const outside = [], errs = [], reqs = [];
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { outside.push(r.request().url()); r.abort(); });
      if (zip) await ctx.addInitScript(() => { try { localStorage.setItem('radar.zip', '33196'); } catch (e) {} });
      const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message)); p.on('request', (r) => reqs.push(r.url()));
      await p.goto(BASE + '?test#launches', { waitUntil: 'load' }); await p.waitForFunction(() => window.__ok, null, { timeout: 15000 }).catch(() => {}); await p.waitForTimeout(800);
      const tag = `${w}${zip ? ' zip' : ''}`;
      ok(await p.locator('#viewList').getAttribute('aria-pressed') === 'true' && await p.locator('#calView').isHidden(), `${tag}: List is the default`);
      ok(!reqs.some((u) => /calendar\.js/.test(u)), `${tag}: calendar.js is not loaded before Calendar is chosen`);
      ok((await p.locator('#viewCal').boundingBox()).height >= 43.9, `${tag}: the switch is 44 px`);
      await p.click('#viewCal'); await p.waitForSelector('#calView .cv-m', { timeout: 5000 }).catch(async () => { console.log('  no calendar at', tag, errs.join(';'), await p.evaluate(() => [document.getElementById('calView').hidden, document.getElementById('calView').innerHTML.length, typeof window.RC, document.documentElement.className].join(' '))); throw new Error('stop'); });
      ok(reqs.some((u) => /calendar\.js/.test(u)), `${tag}: Calendar loads calendar.js`);
      ok(await p.locator('#rows').isHidden() && await p.locator('#viewCal').getAttribute('aria-pressed') === 'true', `${tag}: the rows are replaced by the calendar`);
      if (w >= 768) {
        ok(await p.locator('.cv-grid .cv-c').count() >= 28, `${tag}: a month of cells`);
        const has = p.locator('.cv-grid button.cv-has'); const n = await has.count();
        ok(n > 0, `${tag}: days with launches are buttons (${n})`);
        ok(await p.locator('.cv-cnt').first().isVisible(), `${tag}: a count on a day`);
        ok(await p.locator('.cv-today').count() === 1, `${tag}: today is marked once`);
        await has.last().click(); await p.waitForTimeout(150);
        ok(await p.locator('#cvDay .cv-row').count() > 0, `${tag}: a tap on a day lists its launches`);
        ok(await p.locator('#cvDay a.cv-row[href^="launch/"]').count() > 0, `${tag}: each launch links its page`);
        ok((await p.locator('#cvDay .cv-row').first().boundingBox()).height >= 43.9, `${tag}: a day's row is 44 px`);
        if (zip) ok(await p.locator('.cv-dot').count() > 0 && await p.locator('#cvDay .cv-v').count() > 0, `${tag}: a ZIP gives Look Up dots and words`);
        else ok(await p.locator('.cv-dot').count() === 0, `${tag}: no dots without a ZIP`);
      } else {
        ok(await p.locator('.cv-ag').count() > 0 && await p.locator('.cv-grid').count() === 0, `${tag}: an agenda by day on a phone`);
        ok(await p.locator('.cv-ag a.cv-row[href^="launch/"]').count() > 0, `${tag}: each launch links its page`);
      }
      // months stay in the window
      let steps = 0; while (!(await p.locator('#cvNext').isDisabled()) && steps < 14) { await p.click('#cvNext'); steps++; }
      ok(steps <= 3 && await p.locator('#cvNext').isDisabled(), `${tag}: next stops at the feed's last month (${steps} steps)`);
      let back = 0; while (!(await p.locator('#cvPrev').isDisabled()) && back < 14) { await p.click('#cvPrev'); back++; }
      ok(back <= steps + 1 && await p.locator('#cvPrev').isDisabled(), `${tag}: previous stops a week before today (${back})`);
      // quiet: a redraw with nothing changed leaves the nodes
      await p.evaluate(() => { document.getElementById('calView').firstChild.__m = 1; });
      await p.evaluate(() => { window.RC.redraw(); });
      ok(await p.evaluate(() => !!document.getElementById('calView').firstChild.__m), `${tag}: a redraw with nothing new touches nothing`);
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${tag}: no sideways scroll`);
      await p.click('#viewList'); await p.waitForTimeout(100);
      ok(await p.locator('#calView').isHidden() && await p.locator('#rows .row').count() > 0, `${tag}: List brings the rows back`);
      ok(errs.length === 0, `${tag}: no page errors ${errs[0] || ''}`);
      const out2 = outside.filter((u) => !/thespacedevs|weather\.gov/.test(u)); ok(out2.length === 0, `${tag}: nothing from outside ${out2[0] || ''}`);
      await ctx.close();
    }
    // Spanish
    const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, timezoneId: 'America/New_York' });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    await p.goto(BASE + 'es/#launches', { waitUntil: 'load' }); await p.waitForTimeout(1200);
    await p.click('#viewCal'); await p.waitForSelector('#calView .cv-m', { timeout: 5000 }).catch(async () => { console.log('  no calendar at es', errs.join(';'), await p.evaluate(() => [document.getElementById('calView').hidden, document.getElementById('calView').innerHTML.length, typeof window.RC, document.documentElement.className].join(' '))); throw new Error('stop'); }); await p.waitForTimeout(300);
    const m = await p.textContent('#calView .cv-m'), wd = await p.textContent('.cv-wd');
    ok(/enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre/i.test(m), `es: Spanish month name (${m})`);
    ok(/^(dom|lun|mar|mié|jue|vie|sáb)/i.test(wd.trim()), `es: Spanish weekday names (${wd})`);
    ok(/Calendario/.test(await p.textContent('#viewCal')), 'es: the switch is Spanish');
    ok(errs.length === 0, `es: no page errors ${errs[0] || ''}`);
    await ctx.close();
  } finally { await b.close(); server.kill(); }
  console.log(`calendar: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
