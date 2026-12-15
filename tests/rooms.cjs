// Talk about it on Astro and Discuss on Astro (Phase 16 D1, D2): node tests/rooms.cjs (serves dist/ itself; build first)
//   a launch page has Share to Astro and, beside it, Talk about it on Astro with the same link plus room=1, 44 px (the hero has none: a third link there moved its first screen);
//   every news headline gets Discuss on Astro with only its title and its own link and room=1; Radar shows nothing that looks like Astro activity; Spanish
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
    for (const [w, h] of [[390, 844], [1440, 900]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: h }, serviceWorkers: 'block' });
      const out = []; await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { if (!/ll\.thespacedevs\.com|api\.spaceflightnewsapi\.net/.test(r.request().url())) out.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(), errs = []; p.on('pageerror', (e) => errs.push(e.message));
      await p.goto(BASE, { waitUntil: 'load' }); await P.until(p, () => window.__ok);
      ok(await p.locator('#heroTalk').count() === 0, `${w}: the hero is left as it was (a third link there moved its first screen)`);
      const id = (await p.getAttribute('#heroPage', 'href')).split('/')[1];
      // a launch page
      await p.goto(BASE + 'launch/' + id + '/', { waitUntil: 'load' });
      const share = await p.getAttribute('a:text-is("Share to Astro")', 'href'), talk = await p.getAttribute('a:text-is("Talk about it on Astro")', 'href');
      ok(share && talk === share + '&room=1', `${w}: the launch page link is Share to Astro plus room=1`);
      ok(!/\d+ (people|watching|online)/i.test(await p.textContent('main')), `${w}: nothing that looks like Astro activity`);
      // news
      await p.goto(BASE + 'news/', { waitUntil: 'load' }); await P.until(p, () => document.querySelectorAll('#news .ndisc').length > 0);
      const rows = await p.evaluate(() => [...document.querySelectorAll('#news li[data-id], #news article.ntop')].map((li) => ({ t: li.querySelector('a:not(.ndisc)').textContent, h: li.querySelector('a:not(.ndisc)').href, d: li.querySelector('.ndisc') && li.querySelector('.ndisc').href })));
      ok(rows.length >= 5 && rows.every((r) => r.d), `${w}: every headline has Discuss on Astro (${rows.length})`);
      ok(rows.every((r) => { const q = new URL(r.d); return q.origin === 'https://astrosocial.io' && q.searchParams.get('title') === r.t.slice(0, 100) && q.searchParams.get('url') === r.h && q.searchParams.get('room') === '1' && ![...q.searchParams.keys()].some((k) => !['title', 'url', 'room'].includes(k)); }), `${w}: only the headline, its own link and room`);
      ok((await p.locator('.ndisc').first().boundingBox()).height >= 44, `${w}: Discuss on Astro is 44 px`);
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: news, no sideways scroll`);
      ok(out.length === 0 && errs.length === 0, `${w}: nothing else asked for, no errors ${errs[0] || ''} ${out[0] || ''}`);
      await ctx.close();
    }
    const c = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' }), p = await c.newPage();
    await p.goto(BASE + 'es/news/', { waitUntil: 'load' }); await P.until(p, () => document.querySelectorAll('#news .ndisc').length > 0);
    ok(/Comenta en Astro/.test(await p.textContent('.ndisc')), 'Spanish: Comenta en Astro');
    await p.goto(BASE + 'es/launch/' + (await b.newContext().then(async (x) => { const q = await x.newPage(); await q.goto(BASE); const h = await q.getAttribute('#heroPage', 'href'); await x.close(); return h.split('/')[1]; })) + '/', { waitUntil: 'load' });
    ok(/Habla de esto en Astro/.test(await p.textContent('main')), 'Spanish: Habla de esto en Astro');
    await c.close();
  } finally { await b.close(); server.kill(); }
  console.log(`rooms: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
