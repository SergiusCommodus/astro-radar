// Tap to review (Phase 21 R2, review_page.py, src/review.js): node tests/review.cjs (serves dist/ itself).
//   at 390 and 1440: every Keep, Change and Redo button presses, a second tap clears, a note on one item, Copy my answers puts every item in the
//   text (the clipboard and the box under the button), 44 px controls, nothing stored or sent, no errors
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
    for (const w of [390, 1440]) {
      const ctx = await b.newContext({ viewport: { width: w, height: 844 }, permissions: ['clipboard-read', 'clipboard-write'] });
      const errs = [], sent = [];
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { sent.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message));
      await p.goto(BASE + 'review/', { waitUntil: 'load' });
      const after = [];
      p.on('request', (r) => { if (!/\/(favicon|icon|apple-touch)[^/]*$/.test(r.url())) after.push(r.url()); });   // the browser's own tab icon is not the page
      const n = await p.locator('.rv-i').count();
      ok(n >= 30, `${w}: ${n} items`);
      const titles = await p.$$eval('.rv-i', (els) => els.map((e) => e.getAttribute('data-t')));
      const want = ['keep', 'change', 'redo'];
      for (let i = 0; i < n; i++) {
        const li = p.locator('.rv-i').nth(i);
        for (const a of want) {   // every button presses, and only one is pressed at a time
          await li.locator(`.rv-b[data-a="${a}"]`).click();
          const pressed = await li.locator('.rv-b[aria-pressed="true"]').evaluateAll((bs) => bs.map((x) => x.getAttribute('data-a')));
          ok(pressed.length === 1 && pressed[0] === a, `${w}: item ${i + 1} ${a} pressed alone (${pressed})`);
        }
        if (want[i % 3] !== 'redo') await li.locator(`.rv-b[data-a="${want[i % 3]}"]`).click();   // leave each item on one answer, in turn (Redo is already on)
      }
      // a second tap clears the answer of the last item
      const last = p.locator('.rv-i').nth(n - 1), la = want[(n - 1) % 3];
      ok(await last.locator(`.rv-b[data-a="${la}"]`).getAttribute('aria-pressed') === 'true', `${w}: last item answered`);
      await last.locator(`.rv-b[data-a="${la}"]`).click();
      ok(await last.locator('.rv-b[aria-pressed="true"]').count() === 0, `${w}: a second tap clears it`);
      await p.locator('.rv-i').nth(0).locator('input').fill('shorter title please');
      const sizes = await p.$$eval('.rv-b,.rv-n input,#rvCopy', (els) => els.map((e) => e.getBoundingClientRect().height));
      ok(sizes.every((h) => h >= 43.9), `${w}: every control at least 44 px (${Math.min(...sizes)})`);
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: no sideways scroll`);
      ok(await p.locator('#rvOut').isHidden(), `${w}: the answers box waits for the button`);
      await p.click('#rvCopy');
      await p.waitForTimeout(200);
      const box = await p.inputValue('#rvOut'), clip = await p.evaluate(() => navigator.clipboard.readText().catch((e) => 'ERR ' + e.message)).catch((e) => 'ERR ' + e.message);
      ok(box === clip.replace(/\r\n/g, '\n'), `${w}: the clipboard holds the same text as the box (${clip.slice(0, 80)})`);
      const lines = box.split('\n');
      ok(lines[0] === `Radar review, ${n - 1} of ${n} answered`, `${w}: header line (${lines[0]})`);
      ok(lines.length === n + 1, `${w}: one line per item (${lines.length - 1} of ${n})`);
      titles.forEach((t, i) => {
        const a = i === n - 1 ? 'no answer' : want[i % 3];
        ok(lines[i + 1] === `${i + 1}. ${t}: ${a}` + (i === 0 ? ' (shorter title please)' : ''), `${w}: line ${i + 1}: ${lines[i + 1]}`);
      });
      ok(/Copied/.test(await p.textContent('#rvMsg')), `${w}: says it copied`);
      const kept = await p.evaluate(() => ({ ls: localStorage.length, ss: sessionStorage.length, ck: document.cookie }));
      ok(kept.ls === 0 && kept.ss === 0 && !kept.ck, `${w}: nothing stored (${JSON.stringify(kept)})`);
      ok(after.length === 0, `${w}: nothing requested after load (${after[0] || ''})`);
      ok(sent.length === 0, `${w}: nothing from outside (${sent[0] || ''})`);
      ok(errs.length === 0, `${w}: no page errors (${errs[0] || ''})`);
      // the titles match the data file word for word (an escaping slip would show here)
      const data = require(path.join(ROOT, 'data', 'review.json')), want_t = [].concat(...data.groups.map((g) => g.items.map((it) => it.t)));
      ok(JSON.stringify(titles) === JSON.stringify(want_t), `${w}: the titles are the data file's`);
      ok((await p.$$eval('.rv-n input', (els) => els.filter((e) => /^Note on .+ \(optional\)$/.test(e.getAttribute('aria-label') || '')).length)) === n, `${w}: every note names its item`);
      if (process.env.SHOTS) await p.screenshot({ path: path.join(process.env.SHOTS, `review-${w}.png`), fullPage: false });
      await ctx.close();
    }
    // a browser that refuses the clipboard: the text is in the box, selected, with a line saying to copy it by hand
    {
      const ctx = await b.newContext({ viewport: { width: 390, height: 844 } }), p = await ctx.newPage(), errs = [];
      p.on('pageerror', (e) => errs.push(e.message));
      await p.addInitScript(() => { Object.defineProperty(navigator, 'clipboard', { value: { writeText: () => Promise.reject(new Error('denied')) } }); });
      await p.goto(BASE + 'review/', { waitUntil: 'load' });
      await p.locator('.rv-i').first().locator('.rv-b[data-a="keep"]').click();
      await p.click('#rvCopy'); await p.waitForTimeout(300);
      const s = await p.evaluate(() => { const o = document.getElementById('rvOut'); return { vis: !o.hidden, sel: o.selectionEnd - o.selectionStart, len: o.value.length, focus: document.activeElement === o, msg: document.getElementById('rvMsg').textContent }; });
      ok(s.vis && s.focus && s.sel === s.len && s.len > 100 && /Select the text/.test(s.msg), `denied: the text is shown and selected (${JSON.stringify(s)})`);
      ok(errs.length === 0, `denied: no page errors (${errs[0] || ''})`);
      await ctx.close();
    }
  } finally { await b.close(); server.kill(); }
  console.log(fails ? `review: ${fails} FAIL of ${checks}` : `review: ${checks}/${checks} checks passed`);
  process.exit(fails ? 1 : 0);
})();
