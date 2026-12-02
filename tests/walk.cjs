// The harsh review's walker (Part E): node tests/walk.cjs [out.json]. Opens one page of every kind, in English and Spanish, at 390, 1440
// and 2560, clicks every button, summary and details on it, and records what a visitor would notice: errors, sideways scroll, layout
// shift, a slow largest paint (phone, CPU slowed 4x), text cut off or spilling out of its box, targets under 44 px on a phone (24 on a
// desktop), broken images, "undefined" or "NaN" on screen, English left on a Spanish page's controls. It never fails: it reports, and
// docs/REVIEW5.md ranks what it found with what a person saw on the screenshots (written to tests/walk-shots/).
'use strict';
const fs = require('fs'), path = require('path');
const { spawn } = require('child_process');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const port = require('./port.cjs');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), SHOTS = path.join(__dirname, 'walk-shots');
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const PORT = +(process.env.PORT || port.free()), BASE = `http://127.0.0.1:${PORT}/`;

function kinds() {
  const one = (dir) => { const p = path.join(DIST, dir); if (!fs.existsSync(p)) return []; const d = fs.readdirSync(p).find((x) => fs.existsSync(path.join(p, x, 'index.html'))); return d ? [dir + '/' + d + '/'] : []; };
  const flat = ['', 'guide/', 'spacecoast/', 'vandenberg/', 'starbase/', 'tonight/', 'live/', 'news/', 'stats/', 'astro/', 'about/', 'privacy/', 'data/',
    'logbook/', 'provider/', 'see/'].filter((u) => fs.existsSync(path.join(DIST, u, 'index.html')));
  const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
  const soon = (feed.launches || []).filter((l) => Date.parse(l.utc) > Date.now() + 3600e3 && fs.existsSync(path.join(DIST, 'launch', l.id, 'index.html')))[0];
  const pages = [...flat, ...(soon ? ['launch/' + soon.id + '/'] : []), ...one('pad'), ...one('provider'), ...one('see'), ...one('sky')];
  return [...pages, ...pages.map((u) => 'es/' + u).filter((u) => fs.existsSync(path.join(DIST, u, 'index.html')))];
}

async function audit(p, phone, es) {
  return p.evaluate(({ phone, es }) => {
    const vis = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const out = { small: [], clip: [], spill: [], img: [], en: [] };
    const min = phone ? 44 : 24;
    for (const a of document.querySelectorAll('a[href],button,summary,input,select,[role=button]')) {
      if (!vis(a) || a.closest('[hidden],[aria-hidden=true]')) continue;
      const r = a.getBoundingClientRect(), af = getComputedStyle(a, '::after');
      const hit = af.content !== 'none' && af.position === 'absolute' && Math.max(parseFloat(af.height) || 0, r.height) >= min;
      const blk = a.closest('p,li,dd,td'); const inline = a.tagName === 'A' && blk && blk.textContent.trim().length > a.textContent.trim().length + 15;
      if (r.height < min - 0.5 && !hit && !inline) out.small.push((a.textContent.trim() || a.getAttribute('aria-label') || a.tagName).slice(0, 30) + ' ' + Math.round(r.height));
    }
    for (const e of document.querySelectorAll('main *, header *, nav *, footer *')) {
      if (!vis(e) || e.children.length > 3) continue;
      const s = getComputedStyle(e);
      if (e.scrollWidth > e.clientWidth + 2 && /hidden|clip/.test(s.overflowX) && s.textOverflow !== 'ellipsis' && e.clientWidth > 0 && (e.textContent || '').trim()) out.clip.push(e.tagName + '.' + e.className + ': ' + e.textContent.trim().slice(0, 40));
      const r = e.getBoundingClientRect();
      if (r.right > innerWidth + 1 && s.position !== 'fixed' && !e.closest('[class*=scroll],[class*=rc-],.rc,ol.rc-list,[data-scroll]')) out.spill.push(e.tagName + '.' + String(e.className).slice(0, 20) + ' ' + Math.round(r.right));
    }
    for (const i of document.images) if (i.complete && i.naturalWidth === 0 && vis(i)) out.img.push(i.getAttribute('src'));
    if (es) for (const b of document.querySelectorAll('button,summary,label,th,h1,h2,h3,nav a')) {
      if (!vis(b) || b.closest('[lang=en]')) continue;
      const t = b.textContent.trim();
      if (/\b(the|and|with|your|launch|launches|show|more|less|from|watch|next|open|close|set|share|copy)\b/i.test(t) && !/Astro|Falcon|Starlink|Electron|Launch Library|Space Coast|New Shepard|Launch Complex/.test(t)) out.en.push(t.slice(0, 40));
    }
    const txt = document.body.innerText;
    out.undef = /\bundefined\b|\bNaN\b|\[object /.test(txt);
    out.wide = document.documentElement.scrollWidth > innerWidth + 1;
    out.h = document.documentElement.scrollHeight;
    for (const k of ['small', 'clip', 'spill', 'img', 'en']) out[k] = [...new Set(out[k])].slice(0, 8);
    return out;
  }, { phone, es });
}

(async () => {
  fs.mkdirSync(SHOTS, { recursive: true });
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await port.up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const rows = [];
  try {
    for (const [w, h] of [[390, 844], [1440, 900], [2560, 1440]]) {
      const phone = w < 500;
      const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: phone ? 3 : 1, isMobile: phone, hasTouch: phone, serviceWorkers: 'block', timezoneId: 'America/New_York' });
      await ctx.route(/^https?:\/\/(?!127\.0\.0\.1[:/]|localhost[:/])/, (r) => r.abort());
      for (const u of kinds()) {
        const p = await ctx.newPage(), errs = [];
        p.on('pageerror', (e) => errs.push('pageerror ' + e.message.slice(0, 120)));
        p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|net::ERR/.test(m.text())) errs.push(m.text().slice(0, 120)); });
        await p.addInitScript(() => {
          window.__cls = 0; window.__lcp = 0;
          new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
          new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
        });
        let cdp = null;
        if (phone) { cdp = await ctx.newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 }); }
        const t0 = Date.now();
        await p.goto(BASE + u, { waitUntil: 'load' });
        if (!u.replace(/^es\//, '')) await port.ready(p); else await p.waitForTimeout(300);
        const load = Date.now() - t0;
        const lcp = await p.evaluate(() => Math.round(window.__lcp));
        if (cdp) await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
        await p.waitForTimeout(700);  // fonts and late layout
        const cls = await p.evaluate(() => +window.__cls.toFixed(4));  // before any click: a fold opened by script is not user input
        const before = await audit(p, phone, u.startsWith('es/'));
        // click everything that opens something: summaries, More menus, buttons that are not links out or forms
        const clicked = await p.evaluate(() => {
          let n = 0;
          for (const s of document.querySelectorAll('details:not([open]) > summary')) { if (s.getBoundingClientRect().width) { s.click(); n++; } }
          return n;
        });
        const btns = await p.$$('main button:not([disabled]):not([type=submit])');
        let pressed = 0, broke = [];
        for (const bt of btns.slice(0, 25)) {
          if (!(await bt.isVisible().catch(() => false))) continue;
          const label = ((await bt.textContent().catch(() => '')) || '').trim().slice(0, 30);
          if (/forget|remove|replace|clear|delete|borrar|olvidar|quitar|reemplazar/i.test(label)) continue;
          const n0 = errs.length;
          await bt.click({ timeout: 1500, trial: false }).catch(() => {});
          await p.waitForTimeout(60);
          pressed++;
          if (errs.length > n0) broke.push(label);
          if (!p.url().startsWith(BASE + u.split('#')[0])) { await p.goto(BASE + u, { waitUntil: 'load' }); }
        }
        const after = await audit(p, phone, u.startsWith('es/'));
        const shot = path.join(SHOTS, `${w}-${(u || 'home/').replace(/\//g, '_')}.png`);
        await p.screenshot({ path: shot, fullPage: w < 2000 }).catch(() => {});
        rows.push({ w, u: u || '/', load, lcp, cls, errs: [...new Set(errs)].slice(0, 5), clicked, pressed, broke, before, after });
        const bad = [errs.length && 'errors', before.wide && 'sideways', cls > 0.05 && 'cls ' + cls, phone && lcp > 2500 && 'lcp ' + lcp,
          (after.small.length || before.small.length) && 'small', (after.clip.length) && 'clip', after.spill.length && 'spill', after.img.length && 'img',
          (before.undef || after.undef) && 'undefined', after.en.length && 'english'].filter(Boolean);
        console.log(`${bad.length ? '!!' : 'ok'} ${w} ${u || '/'} lcp ${lcp} cls ${cls} ${bad.join(', ')}`);
        await p.close();
      }
      await ctx.close();
    }
  } finally {
    await b.close(); server.kill();
    fs.writeFileSync(process.argv[2] || path.join(__dirname, 'walk.json'), JSON.stringify(rows, null, 1));
  }
})();
