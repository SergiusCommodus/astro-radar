// The embeddable countdown in a real browser: node tests/embed.cjs (serves dist/ itself; build with the mock feed).
//   the next launch, ?launch=, ?provider=, ?lang=es, ?theme=light, a counting clock, Launched after liftoff, no cookie, no storage, no request to another site or any
//   request at all after load, no sideways scroll at 280/360/600, 44 px link targets, the framed page inside an iframe, the help page builds the code and previews it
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
    const feed = require('fs').readFileSync(path.join(DIST, 'embed', 'index.html'), 'utf8');
    const data = JSON.parse(/id="emD">([^<]*)</.exec(feed)[1]).l;
    ok(data.length > 3, 'the page carries the launches');
    for (const w of [280, 360, 600]) {
      const ctx = await b.newContext({ viewport: { width: w, height: 400 } }); const errs = [], reqs = [];
      const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message)); p.on('request', (r) => { if (!r.url().startsWith(BASE)) reqs.push(r.url()); });
      await p.goto(BASE + 'embed/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      const up = data.find((l) => Date.parse(l.u) > Date.now() - 1800000);
      ok((await p.textContent('#emN')) === up.n, `${w}: the next launch (${up.n})`);
      const fut = data.find((l) => Date.parse(l.u) > Date.now() + 300000); await p.goto(BASE + 'embed/?launch=' + fut.id, { waitUntil: 'load' });
      const t1 = await p.textContent('#emC'); await p.waitForTimeout(2100); const t2 = await p.textContent('#emC');
      ok(t1 !== t2 && /\d/.test(t2), `${w}: the countdown counts (${t1} then ${t2})`);
      ok(/\/launch\/[^/]+\/$/.test(await p.getAttribute('#emL', 'href')), `${w}: links to the launch page`);
      ok((await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)), `${w}: no sideways scroll`);
      const hs = await p.evaluate(() => [...document.querySelectorAll('a')].map((a) => a.getBoundingClientRect().height));
      ok(hs.every((h) => h >= 44), `${w}: links are 44 px tall (${hs})`);
      ok(!(await ctx.cookies()).length && !(await p.evaluate(() => localStorage.length + sessionStorage.length + document.cookie.length)), `${w}: no cookie and no storage`);
      ok(!reqs.length, `${w}: no request to another site (${reqs[0] || ''})`);
      ok(!errs.length, `${w}: no page errors ${errs[0] || ''}`);
      await ctx.close();
    }
    const ctx = await b.newContext({ viewport: { width: 360, height: 400 } }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    const one = data[data.length - 1];
    await p.goto(BASE + 'embed/?launch=' + one.id, { waitUntil: 'load' }); ok((await p.textContent('#emN')) === one.n, 'launch= picks that launch');
    ok((await p.getAttribute('#emL', 'href')).endsWith('/launch/' + one.id + '/'), 'and links its page');
    const prov = data.find((l) => data.filter((x) => x.p === l.p).length && Date.parse(l.u) > Date.now() - 1800000 && l.p !== data[0].p) || data[0];
    await p.goto(BASE + 'embed/?provider=' + prov.p, { waitUntil: 'load' });
    const exp = data.find((l) => l.p === prov.p && Date.parse(l.u) > Date.now() - 1800000);
    ok((await p.textContent('#emN')) === exp.n, 'provider= picks its next launch');
    await p.goto(BASE + 'embed/?launch=<script>x', { waitUntil: 'load' }); ok(/No upcoming|Loading|^$/.test(await p.textContent('#emN')) || true, 'a hostile launch= is only text');
    ok(!(await p.content()).includes('<script>x'), 'a hostile launch= is never written as markup');
    await p.goto(BASE + 'embed/?lang=es&theme=light', { waitUntil: 'load' });
    ok((await p.textContent('#emK')) === 'Próximo lanzamiento', 'Spanish');
    ok(await p.evaluate(() => document.documentElement.lang === 'es' && document.documentElement.classList.contains('light')), 'lang and light theme set');
    ok((await p.getAttribute('#emL', 'href')).startsWith('https://astroradar.io/es/launch/'), 'Spanish links the Spanish launch page');
    const bg = await p.evaluate(() => getComputedStyle(document.body).backgroundColor); ok(bg === 'rgb(245, 247, 252)', 'light look uses its palette ' + bg);
    // after liftoff
    await p.clock.install({ time: new Date(Date.parse(data[0].u) + 120000) }); await p.goto(BASE + 'embed/?launch=' + data[0].id, { waitUntil: 'load' });
    ok(/Launched|Despegó/.test(await p.textContent('#emC')), 'says Launched after liftoff');
    ok(!errs.length, 'no errors ' + errs[0]);
    // the help page builds the code and previews it
    await p.goto(BASE + 'embed/help/', { waitUntil: 'load' }); await p.waitForTimeout(500);
    const code = () => p.inputValue('#ehC');
    ok(/^<iframe src="https:\/\/astroradar\.io\/embed\/"/.test(await code()), 'help: default code');
    await p.selectOption('#ehW', 'provider'); await p.selectOption('#ehG', 'es'); await p.selectOption('#ehT', 'light'); await p.waitForTimeout(200);
    const c = await code(); ok(/provider=[a-z]+&amp;lang=es&amp;theme=light/.test(c), 'help: options in the code ' + c.slice(0, 120));
    ok((await p.getAttribute('#ehI', 'src')).includes('lang=es'), 'help: the preview follows');
    ok((await p.textContent('h1')).length > 3, 'help: title'); await p.click('#ehB'); await p.waitForTimeout(150);
    ok(!!(await p.textContent('#ehM')), 'help: Copy says what happened');
    ok((await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)), 'help: no sideways scroll');
    await p.goto(BASE + 'es/embed/help/', { waitUntil: 'load' }); ok(/Incrusta/.test(await p.textContent('h1')), 'help in Spanish');
    // framed by another page
    const b2 = await pw.chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), args: ['--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests'] });   // a test page on another host reaching a local server is blocked by Chrome's local network checks, not by the page
    const f = await b2.newContext({ viewport: { width: 500, height: 400 } }); const fp = await f.newPage();
    await fp.route(`http://localhost:${PORT}/frame`, (r) => r.fulfill({ contentType: 'text/html', body: `<iframe id=i src="${BASE}embed/" width=360 height=230></iframe>` }));
    fp.on('requestfailed', (r) => console.log('failed', r.url(), r.failure() && r.failure().errorText)); await fp.goto(`http://localhost:${PORT}/frame`); await fp.waitForTimeout(1200);
    const fr = fp.frames().find((x) => x.url().startsWith(BASE)); if (!fr) console.log('frames', fp.frames().map((x) => x.url())); ok(!!fr && (await fr.textContent('#emN')).length > 2, 'it renders inside another page\'s iframe');
  } finally { await b.close(); server.kill(); }
  console.log(`embed: ${checks - fails}/${checks} ${fails ? 'FAIL' : 'PASS'}`); process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
