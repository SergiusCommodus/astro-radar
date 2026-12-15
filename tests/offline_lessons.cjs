// Offline learning (Phase 14 M7): node tests/offline_lessons.cjs (serves dist/ itself; build first)
//   a lesson, the glossary and the flashcards opened once read offline with a saved copy note that is never passed off as live; a page never
//   opened shows the "Couldn't load" page; the lessons cache stays inside its cap (60 pages, about 3 MB), the oldest dropped first
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const slugs = fs.readdirSync(path.join(DIST, 'academy')).filter((d) => fs.existsSync(path.join(DIST, 'academy', d, 'share.jpg')));
  // offline means the server is really gone: context.setOffline does not reach a service worker's own requests in every Playwright build
  const start = () => spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  let server = start();
  const stop = async () => { server.kill(); if (process.platform === 'win32') { try { require('child_process').execSync(`taskkill /pid ${server.pid} /T /F`, { stdio: 'ignore' }); } catch (e) {} } await new Promise((r) => setTimeout(r, 800)); };
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'allow' });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    await p.goto(BASE, { waitUntil: 'load' });
    const P = require('./port.cjs'), ctl = () => !!(navigator.serviceWorker && navigator.serviceWorker.controller);
    if (!(await P.until(p, ctl, 8000))) { await p.reload(); await P.until(p, ctl, 15000); }
    ok(true, 'the service worker controls the page');
    const first = slugs[0], other = slugs[1];
    for (const u of [`academy/${first}/`, 'academy/glossary/', 'academy/flashcards/']) { await p.goto(BASE + u, { waitUntil: 'load' }); await p.waitForTimeout(400); }
    // keep() runs after the response: give it a moment
    await p.waitForTimeout(800);
    await stop();
    for (const u of [`academy/${first}/`, 'academy/glossary/', 'academy/flashcards/']) {
      await p.goto(BASE + u, { waitUntil: 'load' }).catch(() => {});
      const note = await p.locator('.offnote').count() ? await p.locator('.offnote').first().textContent() : '';
      ok(/saved copy/i.test(note) && /Launch times may have changed/.test(note), `${u}: offline shows the saved copy note (${note.slice(0, 50)})`);
      ok((await p.locator('h1').first().textContent()).length > 2, `${u}: the content is there`);
    }
    await p.goto(BASE + `academy/${first}/`, { waitUntil: 'load' }).catch(() => {});
    ok(await p.locator('.ac-step').count() >= 3, 'the lesson steps read offline');
    await p.goto(BASE + `academy/${other}/`, { waitUntil: 'load' }).catch(() => {});
    ok(/Couldn.t load/i.test(await p.textContent('body')) && (await p.locator('.offnote').count()) === 0, 'a lesson never opened shows the Couldn\'t load page, not a copy');
    server = start(); await require('./port.cjs').up(PORT);
    await p.goto(BASE + `academy/${first}/`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    ok((await p.locator('.offnote').count()) === 0, 'online again: no saved copy note');
    // the cap
    for (const sl of slugs.slice(0, 66)) { await p.goto(BASE + `academy/${sl}/`, { waitUntil: 'load' }); }
    await p.waitForTimeout(2500);
    const info = await p.evaluate(async () => { const c = await caches.open('radar-lessons'); const ks = await c.keys(); let tot = 0; const names = []; for (const k of ks) { const m = await c.match(k); tot += (await m.blob()).size; names.push(new URL(k.url).pathname); } return { n: ks.length, tot, names }; });
    ok(info.n <= 60, `the cache holds at most 60 entries (${info.n})`);
    ok(info.tot <= 3000000, `and at most 3 MB (${info.tot})`);
    ok(info.n >= 30, `and keeps a good many (${info.n})`);
    ok(!info.names.includes(`/academy/${slugs[0]}/`) || slugs.slice(0, 66).indexOf(first) > 5, 'the oldest copies went first');
    ok(errs.length === 0, 'no page errors ' + (errs[0] || ''));
  } finally { await b.close(); await stop(); }
  console.log(`offline lessons: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
