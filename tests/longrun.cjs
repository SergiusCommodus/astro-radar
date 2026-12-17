// Long run (Phase 18 A5): node tests/longrun.cjs (serves dist/ itself; Playwright as in smoke.cjs; every outside host refused).
// The main page stays open for 48 simulated hours on a fake clock (page.clock) while the feed it polls changes the way a real one does:
// launches lift off and drop out, one slips later, one is scrubbed back to a time to be confirmed, new launches appear. Every simulated
// 10 minutes it checks, and fails on:
//   a duplicate row (two rows for one launch) or a row for a launch the feed no longer lists after it left (30 minutes past liftoff)
//   a stuck countdown: the hero's countdown text the same 20 simulated minutes apart for a launch that is not to be confirmed
//   a hero on a launch that is gone, or not on the soonest launch still listed (the page drops one 30 minutes after liftoff)
//   a toast that says undefined, null or NaN, or a slip with no toast
//   growth: the page's DOM nodes more than 1.5 times, or its JS heap (after a forced garbage collection) more than 2 times, the first hour's
//   any page error
// LONGRUN_HOURS sets a shorter run.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up } = require('./port.cjs');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const HOURS = +(process.env.LONGRUN_HOURS || 48);
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const iso = (ms) => new Date(ms).toISOString().replace(/\.\d+Z$/, 'Z');
const H = 3600e3, M = 60e3;

const built = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf-8'));
const T = built.launches.find((l) => l.st === 'go' && l.pad && l.pad.lat) || built.launches[0];
const mk = (id, ms, over) => ({ ...JSON.parse(JSON.stringify(T)), id, utc: iso(ms), st: 'go', mis: 'Long Run ' + id, vid: null, ...over });

// the world: a list of launches whose times change at set moments of simulated time
function world(t0) {
  const L = [];
  for (let i = 0; i < 12; i++) L.push({ id: 'lr' + String(i).padStart(2, '0'), at: t0 + (2 + i * 4.5) * H });
  const events = [
    { t: t0 + 1 * H, f: () => { L.find((l) => l.id === 'lr01').at += 3 * H; }, slip: 'lr01' },                 // slips 3 hours later, before liftoff
    { t: t0 + 7 * H, f: () => { L.find((l) => l.id === 'lr02').tbd = true; } },                                  // scrubbed back to a time to be confirmed
    { t: t0 + 12 * H, f: () => { L.push({ id: 'lr90', at: t0 + 20 * H }); } },                                    // a new launch appears
    { t: t0 + 20 * H, f: () => { const l = L.find((x) => x.id === 'lr02'); l.tbd = false; l.at = t0 + 26 * H; } }, // back with a time
    { t: t0 + 30 * H, f: () => { L.push({ id: 'lr91', at: t0 + 31 * H }); } },                                   // a new launch, soon
  ];
  return { L, events };
}

(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const browser = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined });
  const t0 = Date.now();
  const W = world(t0);
  let simNow = t0;
  const feedAt = (now) => {
    const launches = W.L.filter((l) => l.tbd || now < l.at + 30 * M).sort((a, b) => a.at - b.at)
      .map((l) => mk(l.id, l.at, l.tbd ? { st: 'tbd', tbc: true } : now >= l.at ? { st: 'flight' } : {}));
    return { ...built, generated: iso(now - 2 * M), launches, recent: [] };
  };
  try {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, serviceWorkers: 'block' });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
    await ctx.route(/\/launches\.json/, (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(feedAt(simNow)) }));
    await ctx.route((u) => u.origin + u.pathname === BASE, async (r) => {
      const res = await r.fetch(), body = (await res.text()).replace(/(<script type="application\/json" id="feeddata">)[\s\S]*?(<\/script>)/,
        (m, a, c) => a + JSON.stringify(feedAt(simNow)).replace(/</g, '\\u003c') + c);
      await r.fulfill({ response: res, body });
    });
    const p = await ctx.newPage();
    const errs = [], toasts = [];
    p.on('pageerror', (e) => errs.push(e.message.slice(0, 200)));
    await p.clock.install({ time: t0 });
    await p.goto(BASE + '?test', { waitUntil: 'load' });
    await p.exposeFunction('__toast', (t) => toasts.push({ t: simNow, text: t }));
    await p.evaluate(() => { const t = document.querySelector('#toast'); new MutationObserver(() => { if (t.textContent) window.__toast(t.textContent); }).observe(t, { childList: true, characterData: true, subtree: true }); });
    const cdp = await ctx.newCDPSession(p);
    const measure = async () => { await cdp.send('HeapProfiler.collectGarbage'); const m = await p.evaluate(() => ({ nodes: document.getElementsByTagName('*').length })); const h = await cdp.send('Runtime.getHeapUsage').catch(() => null); m.heap = h ? h.usedSize : 0; return m; };  // performance.memory is not there in a headless Chrome
    let base = null, lastCd = null, lastCdAt = 0, lastTitle = '', ei = 0;
    const steps = HOURS * 6;
    for (let s = 1; s <= steps; s++) {
      while (ei < W.events.length && W.events[ei].t <= simNow + 10 * M) { W.events[ei].f(); ei++; }
      await p.clock.runFor(10 * M);
      simNow += 10 * M;
      await p.waitForTimeout(30);
      const st = await p.evaluate(() => {
        const rows = [...document.querySelectorAll('#rows .row:not(.skel)')];
        const keys = rows.map((r) => (r.getAttribute('href') || r.querySelector('a[href*="/launch/"]')?.getAttribute('href') || r.textContent.replace(/\d/g, '').trim()));
        return { keys, title: (document.querySelector('#heroTitle') || {}).textContent || '', cd: (document.querySelector('.hero .count.up') ? 'T+ ' : 'T- ') + ((document.querySelector('.hero .count') || {}).textContent || '').replace(/\s+/g, ' ').trim() };  // which way it counts: 10 minutes before and 10 after read the same
      });
      const dup = st.keys.filter((k, i) => st.keys.indexOf(k) !== i);
      ok(!dup.length, `t+${(s / 6).toFixed(1)}h no duplicate rows (${dup.join(', ')})`);
      const live = feedAt(simNow).launches;
      const gone = W.L.filter((l) => !l.tbd && simNow > l.at + 31 * M).map((l) => l.id);
      ok(!st.keys.some((k) => gone.some((g) => k.includes('/launch/' + g + '/'))), `t+${(s / 6).toFixed(1)}h no row for a launch that left`);
      // the soonest in the feed's own order (Launch Library sorts a launch to be confirmed by its last time too, and the page keeps that order),
      // leaving out what the page drops: any launch 30 minutes past its listed time, a time to be confirmed included (listFrom)
      const soon = live.find((l) => Date.parse(l.utc) > simNow - 30 * M);
      if (soon) ok(st.title.includes(soon.mis.replace(/^Long Run /, '')) || st.title.includes(soon.mis), `t+${(s / 6).toFixed(1)}h the hero shows the soonest launch "${soon.mis}" (shows "${st.title}")`);
      if (soon && soon.st !== 'tbd') {
        if (s % 2 === 0) {
          if (lastCd !== null && simNow - lastCdAt <= 20 * M && st.title.includes(lastTitle)) ok(st.cd !== lastCd || !st.cd, `t+${(s / 6).toFixed(1)}h the countdown moves (${st.cd})`);
          lastCd = st.cd; lastCdAt = simNow; lastTitle = st.title;
        }
      }
      if (s === 6) base = await measure();
      if (base && s % 36 === 0) {
        const m = await measure();
        ok(m.nodes <= base.nodes * 1.5, `t+${(s / 6).toFixed(1)}h DOM nodes ${m.nodes} vs ${base.nodes} after the first hour`);
        if (base.heap) ok(m.heap <= base.heap * 2, `t+${(s / 6).toFixed(1)}h JS heap ${(m.heap / 1e6).toFixed(1)} MB vs ${(base.heap / 1e6).toFixed(1)} MB`);
        console.log(`  t+${(s / 6).toFixed(0)}h nodes ${m.nodes} heap ${(m.heap / 1e6).toFixed(1)} MB rows ${st.keys.length} toasts ${toasts.length}`);
      }
      if (errs.length) { ok(false, `t+${(s / 6).toFixed(1)}h page errors: ${errs.join(' | ')}`); errs.length = 0; }
    }
    ok(toasts.every((x) => !/undefined|null|NaN/.test(x.text)), 'no toast says undefined, null or NaN: ' + toasts.map((x) => x.text).join(' | '));
    ok(toasts.some((x) => /later|moved|slip/i.test(x.text)), 'the slip of lr01 got a toast (' + toasts.map((x) => x.text).join(' | ') + ')');
    await ctx.close();
  } finally {
    await browser.close();
    server.kill();
  }
  console.log(`longrun: ${checks - fails}/${checks} checks passed over ${HOURS} simulated hours`);
  process.exit(fails ? 1 : 0);
})();
