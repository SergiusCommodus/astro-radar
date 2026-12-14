// Flashcards and Save for later (Phase 14 M6): node tests/flashcards.cjs (serves dist/ itself; build first)
const { spawn } = require('child_process');
const path = require('path');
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
    for (const w of [390, 1440]) {
      const ctx = await b.newContext({ viewport: { width: w, height: w === 390 ? 844 : 900 } });
      const out = []; await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { out.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
      let reqs = 0; p.on('request', (r) => { if (/flashcards|glossary/.test(r.url()) && r.resourceType() === 'fetch') reqs++; });
      await p.goto(BASE + 'academy/flashcards/', { waitUntil: 'load' }); await P.until(p, () => !document.getElementById('fcApp').hidden);
      ok(await p.locator('.fc-card').count() === 1, `${w}: a card shows`);
      ok(/Card 1 of 10/.test(await p.textContent('.fc-n')), `${w}: a round is 10 cards`);
      const t = await p.textContent('.fc-card b'); await p.click('.fc-card');
      ok((await p.locator('.fc-card span').count()) === 1 && (await p.locator('.fc-act button').count()) === 2, `${w}: a tap flips it and offers Got it and Again`);
      for (const sel of ['.fc-act .btn', '.fc-card', '.fc-learn']) { const bx = await p.locator(sel).first().boundingBox(); ok(bx && bx.height >= 44, `${w}: ${sel} is at least 44 px tall (${bx && bx.height})`); }
      await p.click('.fc-act .btn:nth-child(2)');   // Again: the card comes back at the end
      let n = 1; for (let g = 0; g < 14; g++) { if (!(await p.locator('.fc-card').count())) break; await p.click('.fc-card'); await p.click('.fc-act .btn:first-child'); n++; }
      ok(/Round done/.test(await p.textContent('#fcApp')) && n === 11, `${w}: the round ends after 10 cards plus the one asked again (${n})`);
      await p.click('text=Another round'); ok(await p.locator('.fc-card').count() === 1, `${w}: Another round starts again`);
      await p.click('#fcBar [data-m="seen"]'); ok(/not opened a lesson/.test(await p.textContent('#fcApp')), `${w}: only opened lessons, none opened yet, says so`);
      // open a lesson, save it for later, and the Academy home lists it
      await p.goto(BASE + 'academy/rocket-thrust/', { waitUntil: 'load' }); await p.waitForTimeout(500);
      ok(await p.locator('#acSave').isVisible(), `${w}: Save for later is on a lesson`);
      await p.click('#acSave'); ok((await p.textContent('#acSave')) === 'Saved for later' && (await p.getAttribute('#acSave', 'aria-pressed')) === 'true', `${w}: it says Saved for later`);
      const raw = await p.evaluate(() => localStorage.getItem('radar.learn'));
      ok(raw && JSON.parse(raw).saved[0] === 'rocket-thrust' && JSON.parse(raw).seen['rocket-thrust'], `${w}: only radar.learn keeps it (${raw})`);
      await p.goto(BASE + 'academy/', { waitUntil: 'load' }); await p.waitForTimeout(600);
      ok(await p.locator('#acSaved:not([hidden]) li a').count() === 1, `${w}: the Academy home lists it`);
      await p.goto(BASE + 'academy/flashcards/', { waitUntil: 'load' }); await P.until(p, () => !document.getElementById('fcApp').hidden);
      await p.click('#fcBar [data-m="seen"]');
      ok(await p.locator('.fc-card').count() === 1 && (await p.textContent('.fc-n')).includes('of'), `${w}: Only lessons I opened now has cards`);
      ok(reqs === 0 && out.length === 0, `${w}: nothing is fetched (${reqs} requests, ${out.length} outside)`);
      ok(errs.length === 0, `${w}: no page errors ${errs[0] || ''}`);
      await ctx.close();
    }
    // Spanish
    const c = await b.newContext({ viewport: { width: 390, height: 844 } }); const p = await c.newPage();
    await p.goto(BASE + 'es/academy/flashcards/', { waitUntil: 'load' }); await P.until(p, () => !document.getElementById('fcApp').hidden);
    ok(/Tarjeta 1 de 10/.test(await p.textContent('.fc-n')) && /Toca para voltear/.test(await p.textContent('.fc-card')), 'Spanish: the card speaks Spanish');
    await c.close();
  } finally { await b.close(); server.kill(); }
  console.log(`flashcards: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
