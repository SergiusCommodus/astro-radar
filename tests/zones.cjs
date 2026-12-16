// The main page's day words (Today, Tomorrow) in the visitor's own zone (Phase 17 A2): node tests/zones.cjs
// For eight zones (two US coasts, UTC, Auckland, Kolkata, Adelaide with its half hour, Kathmandu with 45 minutes, London) and the days the
// clocks change (US March 8 and November 1 2026, Europe March 29 and October 25, New Zealand April 5 and September 27, Adelaide April 5
// and October 4), at every second hour around each change, a launch 30 minutes to 7 days away gets the day word a calendar says:
// Today for the same calendar day, Tomorrow for the next one (a day is 23 or 25 hours when the clocks change, so "now plus 24 hours" is
// the wrong rule; rowDay once used it), and never Today or Tomorrow for a later day. The expected word is worked out here from the calendar
// with Intl, not with the page's own code. Also: the minute either side of midnight.
'use strict';
const { spawn } = require('child_process');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up, ready } = require('./port.cjs');
const ROOT = path.join(__dirname, '..');
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const PORT = Number(process.env.PORT) || free(), BASE = 'http://127.0.0.1:' + PORT;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; if (fails < 40) console.log('  FAIL', m); } };

const ymd = (zone, ms) => new Intl.DateTimeFormat('en-CA', { timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(ms));   // 2026-03-08
const nextDay = (key) => { const [y, m, d] = key.split('-').map(Number); return new Date(Date.UTC(y, m - 1, d + 1)).toISOString().slice(0, 10); };
const want = (zone, now, t) => { const a = ymd(zone, now), b = ymd(zone, t); return b === a ? 'Today' : b === nextDay(a) ? 'Tomorrow' : 'later'; };

const ZONES = ['America/Los_Angeles', 'America/New_York', 'UTC', 'Pacific/Auckland', 'Asia/Kolkata', 'Australia/Adelaide', 'Asia/Kathmandu', 'Europe/London'];
const CHANGES = ['2026-03-08T09:00:00Z', '2026-11-01T06:00:00Z', '2026-03-29T01:00:00Z', '2026-10-25T01:00:00Z', '2026-04-04T14:00:00Z', '2026-09-26T14:00:00Z', '2026-10-03T16:30:00Z', '2026-06-21T12:00:00Z'];
const AHEAD = [0.5, 1, 5, 12, 22, 23, 24, 25, 26, 36, 47, 48, 49, 72, 100, 150, 168].map((h) => h * 3600000);

(async () => {
  const srv = spawn(PY, [path.join(ROOT, 'tests/serve.py'), path.join(ROOT, 'dist'), String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const browser = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined });
  try {
    for (const zone of ZONES) {
      const ctx = await browser.newContext({ timezoneId: zone, viewport: { width: 390, height: 844 }, serviceWorkers: 'block' });
      const p = await ctx.newPage();
      await p.goto(BASE + '/?test', { waitUntil: 'load' });
      await ready(p);
      ok(await p.evaluate(() => !!(window.__radar && window.__radar.rowDay)), zone + ': window.__radar.rowDay');
      const got = [];
      for (const c of CHANGES) {
        const base = Date.parse(c);
        for (let step = -24; step <= 24; step += 2) {                 // every second hour, two days either side of the change
          const now = base + step * 3600000;
          const times = AHEAD.map((a) => now + a).concat([now - 30 * 60000]);
          const words = await p.evaluate(({ now, times }) => {
            const RealDate = Date, fixed = now;
            // the page reads the clock with new Date() and Date.now(): freeze both for this call
            window.Date = class extends RealDate { constructor(...a) { if (a.length) super(...a); else super(fixed); } static now() { return fixed; } };
            try { return times.map((t) => window.__radar.rowDay({ utc: new RealDate(t).toISOString() })); } finally { window.Date = RealDate; }
          }, { now, times });
          times.forEach((t, i) => {
            const w = want(zone, now, t), g = /^(Today|Tomorrow)$/.test(words[i]) ? words[i] : 'later';
            if (w !== g) got.push(`${new Date(now).toISOString()} + ${((t - now) / 3600000).toFixed(1)} h: ${words[i]} (expected ${w})`);
            checks++;
          });
        }
      }
      ok(!got.length, `${zone}: ${got.length} wrong day words, first: ${got.slice(0, 3).join(' | ')}`);
      // the minute either side of midnight, local
      const mid = await p.evaluate(() => 0);
      await ctx.close();
    }
    // midnight: 23:59:30 local, a launch at 00:00:30 the next day is Tomorrow; one minute on, it is Today (New York, an ordinary night)
    const ctx = await browser.newContext({ timezoneId: 'America/New_York', serviceWorkers: 'block' });
    const p = await ctx.newPage();
    await p.goto(BASE + '/?test', { waitUntil: 'load' });
    await ready(p);
    const night = Date.parse('2026-06-10T03:59:30Z');                   // 23:59:30 on June 9, New York
    const launch = Date.parse('2026-06-10T04:00:30Z');                  // 00:00:30 on June 10
    for (const [now, expect] of [[night, 'Tomorrow'], [night + 60000, 'Today']]) {
      const w = await p.evaluate(({ now, launch }) => {
        const R = Date; window.Date = class extends R { constructor(...a) { if (a.length) super(...a); else super(now); } static now() { return now; } };
        try { return window.__radar.rowDay({ utc: new R(launch).toISOString() }); } finally { window.Date = R; }
      }, { now, launch });
      ok(w === expect, `midnight: at ${new Date(now).toISOString()} the 00:00:30 launch says ${w}, expected ${expect}`);
    }
    await ctx.close();
  } finally {
    await browser.close();
    srv.kill();
  }
  console.log(`zones: ${checks - fails}/${checks} checks passed`);
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.log('zones crashed', e); process.exit(1); });
