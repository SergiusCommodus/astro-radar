// Lab speed run (Phase 17 B3): node tests/speedlab.cjs [pages...]. A phone (390 by 844, 3x, touch), the CPU slowed 4x, a fast 4G connection, a cold load:
// first contentful paint, largest contentful paint, layout shift, total blocking time from the long tasks (Lighthouse's measure), requests and bytes by kind
// (served as the test server does, so bytes are raw, not gzipped; the ratio is in the budget test). It prints the biggest costs; it fails nothing.
'use strict';
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up } = require('./port.cjs');
const ROOT = path.join(__dirname, '..'), PY = process.env.PYTHON || 'python3';
const PAGES = process.argv.slice(2).length ? process.argv.slice(2) : ['/', '/launch/mock29/', '/guide/', '/academy/', '/live/'];
(async () => {
  const PORT = free(), BASE = 'http://127.0.0.1:' + PORT;
  const srv = spawn(PY, [path.join(ROOT, 'tests/serve.py'), path.join(ROOT, 'dist'), String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const b = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined });
  for (const u of PAGES) {
    const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
    await c.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
    const p = await c.newPage();
    const cdp = await c.newCDPSession(p);
    await cdp.send('Network.enable'); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 40, downloadThroughput: 1.6e6 / 8 * 4, uploadThroughput: 750e3 / 8 * 4 });
    const res = [];
    cdp.on('Network.responseReceived', (e) => res.push({ id: e.requestId, url: e.response.url, type: e.type, status: e.response.status }));
    const size = {}; cdp.on('Network.loadingFinished', (e) => { size[e.requestId] = e.encodedDataLength; });
    await p.addInitScript(() => {
      window.__m = { lcp: 0, cls: 0, tasks: [], fcp: 0 };
      new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__m.lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__m.cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
      new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.name === 'first-contentful-paint') window.__m.fcp = e.startTime; }).observe({ type: 'paint', buffered: true });
      new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__m.tasks.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true });
    });
    await p.goto(BASE + u, { waitUntil: 'load' }); await p.waitForTimeout(3500);
    const m = await p.evaluate(() => window.__m);
    const tbt = m.tasks.filter((t) => t[0] > m.fcp).reduce((a, t) => a + Math.max(0, t[1] - 50), 0);
    const by = {}; let total = 0;
    for (const r of res) { const k = r.type; const s = size[r.id] || 0; by[k] = by[k] || [0, 0]; by[k][0]++; by[k][1] += s; total += s; }
    const big = res.map((r) => [size[r.id] || 0, r.url.replace(BASE, '')]).sort((x, y) => y[0] - x[0]).slice(0, 4);
    console.log(`${u.padEnd(18)} FCP ${Math.round(m.fcp)} LCP ${Math.round(m.lcp)} CLS ${m.cls.toFixed(3)} TBT ${Math.round(tbt)} ms | ${res.length} requests ${(total / 1024).toFixed(0)} KB | ` + Object.entries(by).map(([k, v]) => `${k} ${v[0]}/${(v[1] / 1024).toFixed(0)}K`).join(' '));
    console.log('   biggest: ' + big.map((x) => `${(x[0] / 1024).toFixed(0)}K ${x[1]}`).join(', '));
    await c.close();
  }
  await b.close(); srv.kill();
})().catch((e) => { console.log('speedlab crashed', e); process.exit(1); });
