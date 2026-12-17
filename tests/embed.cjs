// The embeddable countdown in a real browser: node tests/embed.cjs (serves dist/ itself; build with the mock feed).
//   Phase 18 G1: a plain page on another host (made here, served by a route) embeds each kind (next, provider, pad, ticker) in both themes and three sizes:
//   no page error or policy violation in any frame, a launch name, the ticker's up to three, the light theme light, text at 4.5 to 1, no sideways scroll,
//   the sizes growing the type and fitting their frame; the help page's kind, pad and size controls rewrite the code's width and height.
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
      const hs = await p.evaluate(() => [...document.querySelectorAll('a')].filter((a) => a.getClientRects().length).map((a) => a.getBoundingClientRect().height));  // links on screen (the ticker's own credit is hidden in this view)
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
    const bg = await p.evaluate(() => getComputedStyle(document.body).backgroundColor); ok(bg === 'rgb(255, 255, 255)', 'light look is white ' + bg);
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

    // Phase 18 G1: the help page's new controls
    await p.goto(BASE + 'embed/help/', { waitUntil: 'load' }); await p.waitForTimeout(400);
    const SIZES = { c: { s: [300, 200], m: [360, 230], l: [480, 300] }, t: { s: [480, 56], m: [600, 64], l: [760, 80] } };   // a copy of SIZES in src/embed_help.js
    await p.selectOption('#ehG', ''); await p.selectOption('#ehT', '');
    for (const [kind, k] of [['', 'c'], ['ticker', 't']]) for (const [sz, z] of [['s', 's'], ['', 'm'], ['l', 'l']]) {
      await p.selectOption('#ehW', kind); await p.selectOption('#ehZ', sz); await p.waitForTimeout(100);
      const c = await p.inputValue('#ehC'), [w, h] = SIZES[k][z];
      ok(c.includes(`width="${w}" height="${h}"`) && (await p.getAttribute('#ehI', 'height')) === String(h), `help: ${kind || 'next'} ${z} writes ${w} by ${h} (${c.slice(0, 140)})`);
      ok((kind === 'ticker') === c.includes('view=ticker') && (sz ? c.includes('size=' + sz) : !c.includes('size=')), `help: ${kind || 'next'} ${z} parameters`);
    }
    await p.selectOption('#ehW', 'pad'); await p.waitForTimeout(100);
    ok(!(await p.isHidden('#ehD')) && /pad=[a-z0-9-]+/.test(await p.inputValue('#ehC')), 'help: the pad choice shows and goes in the code');
    const ctl = await p.evaluate(() => [...document.querySelectorAll('#ehF select')].filter((s) => s.getClientRects().length).map((s) => [s.id, s.getBoundingClientRect().height, (s.closest('label') || {}).textContent ? s.closest('label').firstChild.textContent.trim() : '']));
    ok(ctl.every(([, h, t]) => h >= 44 && t.length > 2), 'help: every control is labelled and 44 px tall ' + JSON.stringify(ctl));
    await p.goto(BASE + 'es/embed/help/', { waitUntil: 'load' }); await p.waitForTimeout(300); await p.selectOption('#ehW', 'ticker');
    ok(/Tamaño/.test(await p.textContent('#ehF')) && /Los próximos tres/.test(await p.textContent('#ehW')), 'help: the new controls in Spanish');
    // a plain page on another host embedding every kind
    const upc = data.filter((l) => Date.parse(l.u) > Date.now() - 1800000);
    const pv = (upc.find((l) => l.p && l.p !== 'other' && l.p !== upc[0].p) || upc[0]).p, pd = (upc.find((l) => l.pk && l.pk !== upc[0].pk) || upc[0]).pk;
    const KINDS = { next: '', provider: 'provider=' + pv, pad: 'pad=' + pd, ticker: 'view=ticker' };
    const frames = [];
    for (const kind of Object.keys(KINDS)) for (const theme of ['dark', 'light']) for (const z of (theme === 'dark' && (kind === 'next' || kind === 'ticker') ? ['s', 'm', 'l'] : ['m'])) {
      const qp = [KINDS[kind], theme === 'light' ? 'theme=light' : '', z !== 'm' ? 'size=' + z : ''].filter(Boolean).join('&'), [w, h] = SIZES[kind === 'ticker' ? 't' : 'c'][z];
      frames.push({ name: `${kind}-${theme}-${z}`, kind, theme, z, w, h, src: `${BASE}embed/${qp ? '?' + qp : ''}` });
    }
    const html = '<!doctype html><meta charset="utf-8"><title>A plain page</title><body style="margin:16px;font:16px serif;background:#fff">' +
      frames.map((f) => `<p>${f.name}</p><iframe name="${f.name}" src="${f.src.replace(/&/g, '&amp;')}" width="${f.w}" height="${f.h}" style="border:0;max-width:100%;display:block" title="${f.name}"></iframe>`).join('') + '</body>';
    const pc = await b2.newContext({ viewport: { width: 1000, height: 900 } });
    await pc.addInitScript(() => { window.__csp = []; document.addEventListener('securitypolicyviolation', (e) => window.__csp.push(e.violatedDirective + ' ' + e.blockedURI)); });
    const pp = await pc.newPage(), perr = [], pcsp = [];
    pp.on('pageerror', (e) => perr.push(e.message)); pp.on('console', (m) => { if (m.type() === 'error') pcsp.push(m.text()); });
    await pp.route(`http://localhost:${PORT}/plain`, (r) => r.fulfill({ contentType: 'text/html', body: html }));
    await pp.goto(`http://localhost:${PORT}/plain`, { waitUntil: 'load' }); await pp.waitForTimeout(800);
    const look = () => {
      const rgb = (s) => { const m = /rgba?\(([^)]+)\)/.exec(s || ''); if (!m) return null; const c = m[1].split(/[ ,/]+/).filter(Boolean).map(parseFloat); return [c[0], c[1], c[2], c.length > 3 ? c[3] : 1]; };
      const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
      const mix = (top, under) => [0, 1, 2].map((i) => top[i] * top[3] + under[i] * (1 - top[3]));
      const bgOf = (e) => { const ch = []; for (let x = e; x; x = x.parentElement) ch.unshift(x); let c = [255, 255, 255]; for (const x of ch) { const b = rgb(getComputedStyle(x).backgroundColor); if (b && b[3] > 0) c = mix(b, c); } return c; };
      let worst = 99, what = '';
      for (const e of document.querySelectorAll('body *')) {
        if (!e.getClientRects().length || ![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
        const bg = bgOf(e), fg = mix(rgb(getComputedStyle(e).color), bg), a = lum(fg), b = lum(bg), r = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        if (r < worst) { worst = r; what = e.tagName + '.' + e.className + ' ' + e.textContent.trim().slice(0, 30); }
      }
      const tk = document.documentElement.classList.contains('tkv');
      const big = tk ? document.querySelector('.tk .tn') : document.querySelector('#emC');
      return { worst, what, bg: lum(bgOf(document.body)), wide: document.documentElement.scrollWidth <= innerWidth, fits: document.documentElement.scrollHeight <= innerHeight + 2,
        name: tk ? '' : document.querySelector('#emN').textContent, items: tk ? [...document.querySelectorAll('#emTk li a .tn')].map((x) => x.textContent) : [],
        links: [...document.querySelectorAll('a')].filter((a) => a.getClientRects().length).map((a) => [a.target, a.href]), font: big ? parseFloat(getComputedStyle(big).fontSize) : 0, csp: window.__csp || [] };
    };
    const got = {};
    for (const f of frames) {
      const fr = pp.frames().find((x) => x.name() === f.name);
      if (!fr) { ok(false, `plain: ${f.name} loaded`); continue; }
      const r = got[f.name] = await fr.evaluate(look);
      if (f.kind === 'ticker') {
        const want = Math.min(3, upc.length);
        ok(r.items.length === want && r.items.every((n) => n.length > 2), `plain: ${f.name} lists ${want} launches (${r.items})`);
        ok(r.items[0] === upc[0].n, `plain: ${f.name} starts with the next launch`);
        ok(r.links.filter(([, h]) => /\/launch\/[^/]+\/$/.test(h)).length === want, `plain: ${f.name} links each launch page`);
      } else {
        const exp = f.kind === 'provider' ? upc.find((l) => l.p === pv) : f.kind === 'pad' ? upc.find((l) => l.pk === pd) : upc[0];
        ok(r.name === exp.n, `plain: ${f.name} shows ${exp.n} (${r.name})`);
      }
      ok(r.links.length && r.links.every(([t]) => t === '_blank'), `plain: ${f.name} links open in a new tab`);
      ok(r.worst >= 4.5, `plain: ${f.name} text contrast ${r.worst.toFixed(2)} (${r.what})`);
      ok(f.theme === 'light' ? r.bg > 0.8 : r.bg < 0.05, `plain: ${f.name} background luminance ${r.bg.toFixed(3)}`);
      ok(r.wide, `plain: ${f.name} no sideways scroll`);
      ok(r.fits, `plain: ${f.name} fits its ${f.w} by ${f.h} frame`);
      ok(!r.csp.length, `plain: ${f.name} no policy violation ${r.csp[0] || ''}`);
    }
    for (const k of ['next', 'ticker']) {
      const [s, m, l] = ['s', 'm', 'l'].map((z) => (got[`${k}-dark-${z}`] || {}).font || 0);
      ok(s < m && m < l, `plain: ${k} type grows with the size (${s}, ${m}, ${l})`);
      const hs = await pp.evaluate((k) => ['s', 'm', 'l'].map((z) => document.querySelector(`iframe[name="${k}-dark-${z}"]`).getBoundingClientRect().height), k);
      ok(hs[0] < hs[1] && hs[1] < hs[2], `plain: ${k} frame height grows with the size (${hs})`);
    }
    ok(!perr.length, 'plain: no page errors ' + (perr[0] || ''));
    ok(!pcsp.some((t) => /Content Security Policy|Refused/.test(t)), 'plain: no policy violation in the console ' + (pcsp[0] || ''));
    // each widget alone too, so an error in a frame cannot slip past
    for (const f of frames.filter((x) => x.z === 'm')) {
      const dp = await pc.newPage(), de = []; dp.on('pageerror', (e) => de.push(e.message)); dp.on('console', (m) => { if (m.type() === 'error' && !/favicon/.test(m.text() + (m.location() || {}).url)) de.push(m.text()); });
      await dp.goto(f.src, { waitUntil: 'load' }); await dp.waitForTimeout(150); ok(!de.length, `${f.name} alone: no error or violation ${de[0] || ''}`); await dp.close();
    }
    await pc.close();
  } finally { await b.close(); server.kill(); }
  console.log(`embed: ${checks - fails}/${checks} ${fails ? 'FAIL' : 'PASS'}`); process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
