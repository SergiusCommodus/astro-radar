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
      // review on fixed gaps (Phase 16 C1): Got it sets the word 1 day on, Again sets it to tomorrow, Due offers words due, no streak or score kept
      const day = (n) => { const d = new Date(); d.setDate(d.getDate() + n); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
      await p.evaluate(() => { const o = JSON.parse(localStorage.getItem('radar.learn') || '{}'); delete o.rev; localStorage.setItem('radar.learn', JSON.stringify(o)); });
      await p.goto(BASE + 'academy/flashcards/', { waitUntil: 'load' }); await P.until(p, () => !document.getElementById('fcApp').hidden);
      ok(/Due for review \(0\)/.test(await p.textContent('#fcBar [data-m="due"]')), `${w}: nothing due at first`);
      const t1 = await p.textContent('.fc-card b'); await p.click('.fc-card'); await p.click('.fc-act .btn:first-child');
      let rv = await p.evaluate(() => JSON.parse(localStorage.getItem('radar.learn')).rev);
      ok(rv[t1] && rv[t1].n === 1 && rv[t1].d === day(1), `${w}: Got it on a new word is due in 1 day (${JSON.stringify(rv[t1])})`);
      const t2 = await p.textContent('.fc-card b'); await p.click('.fc-card'); await p.click('.fc-act .btn:nth-child(2)');
      rv = await p.evaluate(() => JSON.parse(localStorage.getItem('radar.learn')).rev);
      ok(rv[t2] && rv[t2].n === 0 && rv[t2].d === day(1), `${w}: Again sets it to tomorrow`);
      ok(JSON.parse(await p.evaluate(() => localStorage.getItem('radar.learn'))).saved[0] === 'rocket-thrust', `${w}: saving a review keeps Save for later`);
      // seed words that are due: steps 1 to 4 give 3, 7, 21 and 21 days
      const gaps = await p.evaluate((d) => { const o = JSON.parse(localStorage.getItem('radar.learn')); o.rev = {}; const t = [...document.querySelectorAll('#fcData li')].slice(0, 5).map((l) => l.getAttribute('data-t')); t.forEach((x, i) => { o.rev[x] = { n: i, d: d[0] }; }); o.rev['zzz bad'] = { n: 9, d: 'x' }; localStorage.setItem('radar.learn', JSON.stringify(o)); return t; }, [day(-1)]);
      await p.goto(BASE + 'academy/flashcards/', { waitUntil: 'load' }); await P.until(p, () => !document.getElementById('fcApp').hidden);
      ok(/Due for review \(5\)/.test(await p.textContent('#fcBar [data-m="due"]')), `${w}: five words due, the invalid entry ignored`);
      await p.click('#fcBar [data-m="due"]'); ok(/Card 1 of 5/.test(await p.textContent('.fc-n')), `${w}: the Due round has the five words`);
      const first = await p.textContent('.fc-card b'), n0 = await p.evaluate((t) => JSON.parse(localStorage.getItem('radar.learn')).rev[t].n, first);
      await p.click('.fc-card'); await p.click('.fc-act .btn:first-child');
      const after = await p.evaluate((t) => JSON.parse(localStorage.getItem('radar.learn')).rev[t], first), want = [1, 3, 7, 21][Math.min(n0, 3)];
      ok(after.n === Math.min(n0 + 1, 4) && after.d === day(want), `${w}: Got it on step ${n0} moves it to ${want} days (${JSON.stringify(after)})`);
      ok(!/streak|\d+ points|your points|points earned|level up/i.test(await p.evaluate(() => document.querySelector('main').textContent)), `${w}: no streak or points on the page`);
      ok(await p.locator('#fcBar [data-m="due"]').evaluate((e) => e.getBoundingClientRect().height) >= 44, `${w}: the Due button is 44 px`);
      await p.goto(BASE + 'academy/rocket-thrust/', { waitUntil: 'load' }); await p.waitForTimeout(400);
      ok(Object.keys(JSON.parse(await p.evaluate(() => localStorage.getItem('radar.learn'))).rev || {}).length >= 5, `${w}: opening a lesson keeps the review`);
      ok(reqs === 0 && out.length === 0, `${w}: nothing is fetched (${reqs} requests, ${out.length} outside)`);
      ok(errs.length === 0, `${w}: no page errors ${errs[0] || ''}`);
      // Phase 17 E2: a word due tomorrow is not due at 23:59 and is due at 00:00:30 (the day changes while the page is closed), and one due yesterday still counts; its own context, so the rest keeps real time
      { const c2 = await b.newContext({ viewport: { width: w, height: 844 } }); const q = await c2.newPage();
        const day2 = (n) => { const d = new Date(); d.setDate(d.getDate() + n); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
        const at = (addDays, h, m, sec) => { const d = new Date(); d.setDate(d.getDate() + addDays); d.setHours(h, m, sec, 0); return d; };
        await q.goto(BASE + 'academy/flashcards/', { waitUntil: 'load' }); await P.until(q, () => !document.getElementById('fcApp').hidden);
        await q.evaluate((d) => { const t = [...document.querySelectorAll('#fcData li')].slice(0, 2).map((l) => l.getAttribute('data-t')); const o = { rev: {} }; o.rev[t[0]] = { n: 1, d: d.tomorrow }; o.rev[t[1]] = { n: 1, d: d.yesterday }; localStorage.setItem('radar.learn', JSON.stringify(o)); }, { tomorrow: day2(1), yesterday: day2(-1) });
        await q.clock.setFixedTime(at(0, 23, 59, 0)); await q.goto(BASE + 'academy/flashcards/', { waitUntil: 'load' }); await P.until(q, () => !document.getElementById('fcApp').hidden);
        ok(/Due for review \(1\)/.test(await q.textContent('#fcBar [data-m="due"]')), `${w}: at 23:59 only the word due yesterday is due`);
        await q.clock.setFixedTime(at(1, 0, 0, 30)); await q.goto(BASE + 'academy/flashcards/', { waitUntil: 'load' }); await P.until(q, () => !document.getElementById('fcApp').hidden);
        ok(/Due for review \(2\)/.test(await q.textContent('#fcBar [data-m="due"]')), `${w}: at 00:00:30 the next day both are due`);
        await c2.close(); }
      await ctx.close();
    }
    // Spanish
    const c = await b.newContext({ viewport: { width: 390, height: 844 } }); const p = await c.newPage();
    await p.goto(BASE + 'es/academy/flashcards/', { waitUntil: 'load' }); await P.until(p, () => !document.getElementById('fcApp').hidden);
    ok(/Por repasar \(0\)/.test(await p.textContent('#fcBar [data-m="due"]')), 'Spanish: Due for review');
    ok(/Tarjeta 1 de 10/.test(await p.textContent('.fc-n')) && /Toca para voltear/.test(await p.textContent('.fc-card')), 'Spanish: the card speaks Spanish');
    await c.close();
  } finally { await b.close(); server.kill(); }
  console.log(`flashcards: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
