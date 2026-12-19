// Astro Academy lessons in a real browser: node tests/lessons.cjs (serves dist/ itself; Playwright as in smoke.cjs).
//   diagram    nothing shows at first; scrolling to a step shows the elements from that step on; reduced motion shows the finished picture
//   forces     Max Q: the button toggles the forces (aria-pressed)
//   quiz       a wrong answer says try again and keeps no badge; all right keeps radar.lessons and shows the badge; reload keeps it
//   academy    the home shows Done beside a finished lesson
//   certificate every lesson finished makes the button, which downloads a 1080 by 1350 picture
//   layout     no sideways scroll at 390 and 1440, no page errors, nothing asked of an outside host
//   offline    a lesson opened once reads offline
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const SL = ['countdown', 'max-q', 'staging', 'landing', 'orbit'], RK = ['rocket-thrust', 'rocket-engines', 'rocket-fuels', 'rocket-stages', 'rocket-steering', 'rocket-building'], HI = ['history-early', 'history-v2', 'history-sputnik', 'history-saturn', 'history-shuttle', 'history-reuse', 'history-scale'], SX = ['spacex-reuse', 'spacex-cost', 'spacex-cadence', 'spacex-starship'], MR = ['mars-rovers', 'mars-landing', 'mars-people', 'mars-outer'], TS = ['telescope-hubble', 'telescope-webb', 'telescope-time', 'telescope-early', 'telescope-kinds'], CR = ['career-astronaut', 'career-engineer', 'career-control', 'career-start'], WT = ['watch-bring', 'watch-photo', 'watch-numbers', 'watch-sound'], AP = ['before-apollo', 'apollo-8', 'apollo-11', 'apollo-13-17', 'artemis'];

(async () => {
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    for (const w of [390, 1440]) {
      const ctx = await b.newContext({ viewport: { width: w, height: 844 }, acceptDownloads: true });
      const outside = [], errs = [];
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { outside.push(r.request().url()); r.abort(); });
      const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message));
      await p.goto(BASE + 'academy/max-q/', { waitUntil: 'load' }); await p.waitForTimeout(500);
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: no sideways scroll`);
      ok((await p.locator('.ac-step').count()) === 5, `${w}: five steps`);
      ok((await p.locator('#acFig [data-from].on').count()) === 0, `${w}: the diagram starts bare`);
      await p.locator('.ac-step[data-step="3"]').scrollIntoViewIfNeeded(); await p.evaluate(() => window.scrollBy(0, 120)); await p.waitForTimeout(700);
      ok((await p.locator('#acFig [data-from].on').count()) > 0, `${w}: scrolling to a step shows its part`);
      ok(await p.locator('.ac-step.cur').count() === 1, `${w}: one current step`);
      await p.click('#acForces'); ok((await p.getAttribute('#acForces', 'aria-pressed')) === 'true' && await p.evaluate(() => document.getElementById('acFig').classList.contains('q-on')), `${w}: the forces button works`);
      // quiz
      await p.locator('#acQuiz').scrollIntoViewIfNeeded();
      const qs = p.locator('.ac-q');
      for (let i = 0; i < 3; i++) await qs.nth(i).locator('input').nth(2).check();   // all wrong or at least not all right
      await p.click('#acQuiz button[type=submit]');
      ok(await p.locator('#acDone').isHidden(), `${w}: a wrong answer gives no badge`);
      ok(/Try again/.test(await qs.first().locator('.ac-fb').textContent()), `${w}: it says to try again`);
      ok(!(await p.evaluate(() => localStorage.getItem('radar.lessons'))), `${w}: nothing kept yet`);
      for (let i = 0; i < 3; i++) { const r = +(await qs.nth(i).getAttribute('data-right')); await qs.nth(i).locator(`input[value="${r}"]`).check(); }
      await p.click('#acQuiz button[type=submit]');
      ok(await p.locator('#acDone').isVisible(), `${w}: all right shows the badge`);
      const kept = JSON.parse(await p.evaluate(() => localStorage.getItem('radar.lessons')));
      ok(kept && /^\d{4}-\d\d-\d\d$/.test(kept['max-q']) && Object.keys(kept).length === 1, `${w}: only the lesson and the day are kept`);
      await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acDone').isVisible(), `${w}: the badge survives a reload`);
      ok((await p.locator('.ls-dots a.done').count()) === 1 && (await p.locator('.ls-dots a[aria-current]').count()) === 1 && /AA 101/.test(await p.textContent('.ls-code')) && /min read/.test(await p.textContent('.ls-meta')), `${w}: the lesson header shows the course, reading time and one finished lesson in the course dots`);
      await p.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight)); await p.waitForTimeout(400);
      ok(/scaleX\((0\.9|1)/.test(await p.getAttribute('#acBar', 'style') || ''), `${w}: the reading bar fills as the page is read`);
      await p.evaluate(() => window.scrollTo(0, 0));
      // home
      await p.goto(BASE + 'academy/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      await p.evaluate(() => document.querySelectorAll('.ac-c-d').forEach((d) => { d.open = true; })); ok(await p.locator('.ac-ok[data-slug="max-q"]').waitFor({ state: 'visible', timeout: 3000 }).then(() => true, () => false) && await p.locator('.ac-ok[data-slug="orbit"]').isHidden(), `${w}: the Academy home marks the finished lesson`);   // waits: an opened fold grows (F3)
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the Academy home has no sideways scroll`);
      ok(await p.locator('#acCont').isVisible() && /AA 101/.test(await p.textContent('#acCont strong')) && /\/academy\/[a-z-]+\/$/.test(await p.getAttribute('#acCont a', 'href')), `${w}: the Continue card names the course in progress and links its next lesson`);
      ok(await p.locator('#acLearn').isVisible() && /Your learning: \d+ of \d+ lessons done/.test(await p.textContent('#acLearn')), `${w}: Your learning line says how many lessons are done`);
      ok(+(await p.getAttribute('#c-launch .rf', 'stroke-dashoffset')) < 94 && +(await p.getAttribute('#c-basics .rf', 'stroke-dashoffset')) === 94.25, `${w}: the progress ring fills only for the course in progress`);
      await p.click('#acF [data-f="prog"]');
      ok((await p.locator('#acGrid .ac-c:visible').count()) === 1, `${w}: the In progress filter shows one course`);
      await p.click('#acF [data-f="Intermediate"]');
      ok((await p.locator('#acGrid .ac-c:visible').count()) === 31, `${w}: the Intermediate filter shows the 31 intermediate courses`);
      // a course page
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.slice(0, 2).map((x) => [x, '2026-12-12'])))), SL);
      await p.goto(BASE + 'academy/course/launch/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(/Continue/.test(await p.textContent('#cpGo')) && (await p.getAttribute('#cpGo', 'href')) === `/academy/${SL[2]}/`, `${w}: the course page says Continue and links the next lesson`);
      ok((await p.locator('.cp-syl li').count()) === SL.length && (await p.locator('.cp-syl .ac-ok:visible').count()) === 2, `${w}: the syllabus lists every lesson and checks the two finished`);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: no certificate button before every lesson is done`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-12'])))), SL);
      await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(300);
      // Phase 18 C2: every lesson done is not yet a certificate; it waits for the course's final check
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: every lesson done but no final check: no certificate yet`);
      await p.evaluate(() => { const k = ['agencies', 'apollo', 'astronaut', 'basics', 'blackholes', 'careers', 'comets', 'countdown', 'debris', 'eclipses', 'engines', 'exoworlds', 'eyes', 'fuels', 'history', 'howrockets', 'iss', 'issparts', 'jwst', 'landings', 'launch', 'lifesupport', 'mars', 'marsmissions', 'moon', 'orbits', 'pioneers', 'rovers', 'sats', 'scopes', 'sites', 'skywatch', 'spacewalks', 'spacex', 'stars', 'stations', 'sun', 'today', 'transfer', 'watch', 'weather']; const o = JSON.parse(localStorage.getItem('radar.learn') || '{}'); o.final = Object.fromEntries(k.map((x) => [x, '2026-12-12'])); localStorage.setItem('radar.learn', JSON.stringify(o)); });
      await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(300);
      const [cd] = await Promise.all([p.waitForEvent('download', { timeout: 8000 }).catch(() => null), p.click('#acCert')]);
      ok(!!cd && /certificate\.png$/.test(cd.suggestedFilename()), `${w}: the course page makes the certificate when every lesson is done`);
      ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the course page has no sideways scroll`);
      // certificate
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), SL);
      await p.goto(BASE + 'academy/orbit/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the certificate button shows when all five are done`);
      const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 8000 }).catch(() => null), p.click('#acCert')]);
      ok(!!dl && /certificate\.png$/.test(dl.suggestedFilename()), `${w}: the certificate downloads`);
      if (dl) { const f = await dl.path(); const buf = require('fs').readFileSync(f); ok(buf.readUInt32BE(16) === 1080 && buf.readUInt32BE(20) === 1350, `${w}: 1080 by 1350`); }
      // the Apollo topic: its own certificate (five lessons of its own, not the launch topic's)
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), AP.slice(0, 4));
      await p.goto(BASE + 'academy/artemis/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: four of five Apollo lessons give no certificate yet`);
      ok(/^Artemis/.test(await p.textContent('h1')) && (await p.locator('.ac-step').count()) === 5 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the Artemis lesson reads and fits`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), AP);
      await p.goto(BASE + 'academy/artemis/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the Apollo certificate shows when its five are done`);
      const [d2] = await Promise.all([p.waitForEvent('download', { timeout: 8000 }).catch(() => null), p.click('#acCert')]);
      ok(!!d2, `${w}: the Apollo certificate downloads`);
      await p.goto(BASE + 'academy/spacex-rockets/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(/Falcon 9/.test(await p.textContent('h1')) && (await p.locator('.ac-step').count()) === 4 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the rockets lesson reads and fits`);
      await p.goto(BASE + 'academy/planets-to-scale/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok((await p.locator('.ac-step').count()) === 5 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the planets lesson reads and fits`);
      await p.goto(BASE + 'academy/moon-phases/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok((await p.locator('.ac-step').count()) === 5 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the Moon phases lesson reads and fits`);
      // the rockets topic: six lessons, its own certificate
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), RK.slice(0, 5));
      await p.goto(BASE + 'academy/rocket-building/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: five of six rocket lessons give no certificate yet`);
      ok((await p.locator('.ac-step').count()) === 5 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the building lesson reads and fits`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), RK);
      await p.goto(BASE + 'academy/rocket-building/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the rockets certificate shows when its six are done`);
      // the history topic: seven lessons, its own certificate
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), HI.slice(0, 6));
      await p.goto(BASE + 'academy/history-scale/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: six of seven history lessons give no certificate yet`);
      ok((await p.locator('.ac-step').count()) === 5 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the scale lesson reads and fits`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), HI);
      await p.goto(BASE + 'academy/history-scale/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the history certificate shows when its seven are done`);
      // the SpaceX topic: four lessons, its own certificate
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), SX.slice(0, 3));
      await p.goto(BASE + 'academy/spacex-starship/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: three of four SpaceX lessons give no certificate yet`);
      ok((await p.locator('.ac-step').count()) === 5 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the Starship lesson reads and fits`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), SX);
      await p.goto(BASE + 'academy/spacex-starship/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the SpaceX certificate shows when its four are done`);
      // the Mars topic: four lessons, its own certificate
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), MR.slice(0, 3));
      await p.goto(BASE + 'academy/mars-outer/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: three of four Mars lessons give no certificate yet`);
      ok((await p.locator('.ac-step').count()) === 5 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the outer planets lesson reads and fits`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), MR);
      await p.goto(BASE + 'academy/mars-outer/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the Mars certificate shows when its four are done`);
      // the Telescopes topic: five lessons, its own certificate
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), TS.slice(0, 4));
      await p.goto(BASE + 'academy/telescope-kinds/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: four of five telescope lessons give no certificate yet`);
      ok((await p.locator('.ac-step').count()) === 4 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the kinds lesson reads and fits`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), TS);
      await p.goto(BASE + 'academy/telescope-kinds/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the telescopes certificate shows when its five are done`);
      // the Space careers topic: four lessons, its own certificate
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), CR.slice(0, 3));
      await p.goto(BASE + 'academy/career-start/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: three of four careers lessons give no certificate yet`);
      ok((await p.locator('.ac-step').count()) === 4 && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w}: the start lesson reads and fits`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), CR);
      await p.goto(BASE + 'academy/career-start/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the careers certificate shows when its four are done`);
      // Watch a launch like a pro: four lessons, its own certificate, and the Go watch link
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), WT.slice(0, 3));
      await p.goto(BASE + 'academy/watch-sound/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').count() === 0 || await p.locator('#acCert').isHidden(), `${w}: three of four watch lessons give no certificate yet`);
      ok((await p.locator('.ac-step').count()) === 4 && await p.locator('a[href="/guide/"]').count() > 0, `${w}: the sound lesson reads and links Go watch`);
      await p.evaluate((s) => localStorage.setItem('radar.lessons', JSON.stringify(Object.fromEntries(s.map((x) => [x, '2026-12-11'])))), WT);
      await p.goto(BASE + 'academy/watch-sound/', { waitUntil: 'load' }); await p.waitForTimeout(300);
      ok(await p.locator('#acCert').isVisible(), `${w}: the watch certificate shows when its four are done`);
      ok(errs.length === 0, `${w}: no page errors ${errs.join('; ')}`);
      ok(outside.length === 0, `${w}: nothing asked of an outside host ${outside.join(' ')}`);
      await ctx.close();
    }
    // reduced motion: the finished picture
    const rc = await b.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
    const rp = await rc.newPage(); await rp.goto(BASE + 'academy/landing/', { waitUntil: 'load' }); await rp.waitForTimeout(400);
    ok((await rp.locator('#acFig [data-from]').count()) === (await rp.locator('#acFig [data-from].on').count()), 'reduced motion: every part of the diagram shows');
    await rc.close();
    // offline
    const oc = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'allow' });
    const q = await oc.newPage(); await q.goto(BASE, { waitUntil: 'load' });
    for (let i = 0; i < 80 && !(await q.evaluate(() => !!(navigator.serviceWorker && navigator.serviceWorker.controller))); i++) await q.waitForTimeout(250);
    await q.waitForTimeout(1000);
    await q.goto(BASE + 'academy/staging/', { waitUntil: 'load' }); await q.waitForTimeout(800);
    await oc.setOffline(true); await q.reload({ waitUntil: 'load' }).catch(() => {}); await q.waitForTimeout(800);
    ok(/MECO and staging/.test(await q.textContent('h1').catch(() => '')) && (await q.locator('.ac-step').count()) === 5, 'offline: a lesson opened before reads offline');
    await oc.close();
  } catch (e) { fails++; console.log('  FAIL', e.stack || e); }
  await b.close(); server.kill();
  console.log(`lessons: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
