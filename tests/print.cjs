// Print styles (Phase 13 M6): node tests/print.cjs (serves dist/ itself; build with the mock feed).
//   a launch page, a Go watch guide, a lesson and the glossary in print media: white page, black text, no header, tab bar, footer, buttons or quiz,
//   folded sections open, external links show their address, nothing wider than the page; the Share button on a lesson and the glossary shares or copies the link
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
const SHOT = process.env.SHOTS || '';
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
(async () => {
  const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
  const lid = feed.launches.find((l) => fs.existsSync(path.join(DIST, 'launch', l.id, 'index.html'))).id;
  const pages = [`launch/${lid}/`, 'spacecoast/', 'academy/max-q/', 'academy/glossary/'];
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    const ctx = await b.newContext({ viewport: { width: 816, height: 1056 } });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    for (const pg of pages) {
      await p.emulateMedia({ media: 'print' });
      await p.goto(BASE + pg, { waitUntil: 'load' }); await p.waitForTimeout(500);
      // Phase 17 B1: on a loaded machine the first page was read before the print media emulation had reached it (header and buttons still showing); wait until the page itself says it is in print, which is the proven timing cause, never a longer sleep
      for (let i = 0; i < 40 && !(await p.evaluate(() => matchMedia('print').matches && (!document.querySelector('header.top') || getComputedStyle(document.querySelector('header.top')).display === 'none'))); i++) await p.waitForTimeout(100);
      const r = await p.evaluate(() => {
        const vis = (sel) => [...document.querySelectorAll(sel)].filter((e) => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0).length;
        const bg = getComputedStyle(document.body).backgroundColor, fg = getComputedStyle(document.querySelector('main h1') || document.body).color;
        const closed = [...document.querySelectorAll('details:not([open])')].filter((d) => d.closest('main') && !d.classList.contains('tmore')).map((d) => d.querySelector('summary') && d.querySelector('summary').nextElementSibling).filter(Boolean);
        const hiddenInside = closed.filter((e) => getComputedStyle(e).display === 'none').length;
        return { bg, fg, chrome: vis('header.top, .tabbar, footer'), buttons: vis('main button, main .btn'), quiz: vis('.ac-quiz'), over: document.documentElement.scrollWidth - innerWidth, hiddenInside, ext: [...document.querySelectorAll('main a[href^="http"]')].slice(0, 1).map((a) => getComputedStyle(a, '::after').content) };
      });
      ok(r.bg === 'rgb(255, 255, 255)' || r.bg === 'rgba(0, 0, 0, 0)', `${pg}: white page (${r.bg})`);
      ok(r.fg === 'rgb(0, 0, 0)', `${pg}: black text (${r.fg})`);
      ok(r.chrome === 0, `${pg}: no header, tab bar or footer (${r.chrome})`);
      ok(r.buttons === 0 && r.quiz === 0, `${pg}: no buttons or quiz (${r.buttons}, ${r.quiz})`);
      ok(r.over <= 1, `${pg}: nothing wider than the page (${r.over})`);
      ok(r.hiddenInside === 0, `${pg}: folded sections print open`);
      if (r.ext.length) ok(/http/.test(r.ext[0]), `${pg}: an outside link prints its address`);
      if (SHOT) await p.screenshot({ path: path.join(SHOT, 'print-' + pg.replace(/\W+/g, '-') + '.png'), fullPage: false });
      await p.emulateMedia({ media: 'screen' });
      ok(await p.evaluate(() => getComputedStyle(document.querySelector('header.top')).display !== 'none'), `${pg}: screen media is unchanged`);
    }
    // Share: no share sheet in this browser, so the link is copied; with one, it is shared
    for (const pg of ['academy/max-q/', 'academy/glossary/']) {
      const p = await ctx.newPage();
      await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: BASE.slice(0, -1) });
      // Phase 17 B1: Chromium on Windows and macOS has a share sheet of its own, so this check failed on those machines and passed on Linux CI. The check is about a browser with none, so make that true everywhere.
      await p.addInitScript(() => { try { Object.defineProperty(Navigator.prototype, 'share', { value: undefined, configurable: true }); Object.defineProperty(Navigator.prototype, 'canShare', { value: undefined, configurable: true }); } catch (e) {} });
      await p.goto(BASE + pg, { waitUntil: 'load' }); await p.waitForTimeout(300);
      const btn = p.locator('[data-sharebtn]').first();
      ok(await btn.isVisible() && /Copy link/.test(await btn.textContent()), `${pg}: Copy link shows with no share sheet`);
      ok((await btn.boundingBox()).height >= 43.9, `${pg}: Share is 44 px`);
      await btn.click(); await p.waitForTimeout(200);
      ok(/Link copied/.test(await btn.textContent()) && (await p.evaluate(() => navigator.clipboard.readText())) === BASE + pg, `${pg}: the page's own address is copied`);
      await p.addInitScript(() => { window.__shared = null; navigator.share = (d) => { window.__shared = d; return Promise.resolve(); }; });
      await p.goto(BASE + pg, { waitUntil: 'load' }); await p.waitForTimeout(300);
      const b2 = p.locator('[data-sharebtn]').first(); ok(/^Share$/.test((await b2.textContent()).trim()), `${pg}: Share shows with a share sheet`);
      await b2.click(); await p.waitForTimeout(100);
      const sh = await p.evaluate(() => window.__shared); ok(sh && sh.url === BASE + pg && sh.title, `${pg}: the share sheet gets the title and address only`);
    }
    ok(errs.length === 0, 'no page errors ' + (errs[0] || ''));
    const card = fs.statSync(path.join(DIST, 'academy/max-q/share.jpg')); ok(card.size > 5000 && card.size < 60000, `lesson card size ${card.size}`);
    const t = fs.readFileSync(path.join(DIST, 'academy/max-q/index.html'), 'utf8'); ok(t.includes('og:image" content="https://astroradar.io/academy/max-q/share.jpg"'), 'lesson og:image is its own card');
  } finally { await b.close(); server.kill(); }
  console.log(`print: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
