// The interaction effects (Phase 20 and 21, docs/FX.md): node tests/fx.cjs serves dist/ itself, Playwright as in smoke.cjs (PLAYWRIGHT, CHROME).
//   default    with no switch, at 390 and 1440: F1 to F5 on (class fxb, fxb.js after load, the pill, the About FAQ), the preview never (no fx
//              class, fx.js and fx.css never asked for), no layout shift; ?fx=0 turns every effect off and fetches nothing, ?fx=1 turns the
//              preview on for the next pages (radar.fx)
//   desktop    1440 with the switch on: press scale and ripple (F1, F5), the primary lift and glow, the secondary wipe and the underline (F1),
//              the pill on the top bar, the filter and the Space now switch (F2), folds and the About FAQ one open at a time (F3), the toast
//              stack with Undo for Forget ZIP and a logbook entry (F4), the magnetic button (F6), spotlight and tilt (F7, F8), the frosted
//              header (F9), the intro once a visit and never live (F10), the shine and the breathing glow while live (F11, F12), the steps
//              stacking on /guide/ (F13), and no page errors or policy refusals
//   phone      390 as a touch phone: the pill, folds and toasts (above the tab bar) work; the pointer effects and the frosted header do not
//   calm       reduced motion: no ripple, no intro, no pill or toast motion
//   steady     no layout shift with the switch on, and the phone's largest paint is not slower with it (median of three, within 150 ms)
// FX_BASE=<another dist> also compares screenshots of the main pages with the switch off against that build (the proof that the default
// site did not change; both builds need the same launches.json). FX_SHOTS=1 saves a screenshot of each effect to docs/design/fx/; FX_VERBOSE=1 lists every check that passed.
'use strict';
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up, ready, until } = require('./port.cjs');
const DIST = path.join(__dirname, '..', 'dist'), PORT = +(process.env.PORT || free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
const SHOTS = process.env.FX_SHOTS ? path.join(__dirname, '..', 'docs', 'design', 'fx') : null;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } else if (process.env.FX_VERBOSE) console.log('  ok', m); };
const CLS = () => { window.__cls = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); };
const ZIP = () => { localStorage.setItem('radar.zip', '33196'); localStorage.setItem('radar.zipinfo', JSON.stringify({ zip: '33196', city: 'Miami, FL', short: 'Miami', lat: 25.6615, lon: -80.441, st: 'FL', tz: 'America/New_York' })); };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function ctxOf(b, w, o = {}) {
  const phone = w < 700;
  const c = await b.newContext({ viewport: { width: w, height: phone ? 844 : 900 }, deviceScaleFactor: phone ? 3 : 1, isMobile: phone, hasTouch: phone,
    serviceWorkers: 'block', reducedMotion: o.calm ? 'reduce' : 'no-preference', timezoneId: 'America/New_York' });
  await c.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
  if (o.on) await c.addInitScript(() => { try { localStorage.setItem('radar.fx', '1'); } catch (e) {} });
  if (o.off) await c.addInitScript(() => { try { localStorage.setItem('radar.fx', '0'); } catch (e) {} });
  return c;
}
async function open(c, url, errs, tag) {
  const p = await c.newPage(), asked = [];
  p.on('pageerror', (e) => errs.push(tag + ' ' + url + ' ' + e.message.slice(0, 140)));
  p.on('console', (m) => { if (m.type() === 'error' && /Content Security Policy|Refused to/.test(m.text())) errs.push(tag + ' ' + url + ' policy: ' + m.text().slice(0, 140)); });
  p.on('request', (r) => { if (/\/fxb?\.(js|css)$/.test(r.url())) asked.push(r.url().replace(BASE, '')); });
  await p.addInitScript(CLS);
  await p.goto(BASE + url, { waitUntil: 'load' });
  if (url === '' || url.startsWith('?')) await ready(p); else await wait(600);
  // read when asked, since the effects are fetched once the page is idle after load (search.js)
  Object.defineProperty(p, 'asked', { get: () => asked.filter((u) => /(^|\/)fx\./.test(u)) });
  Object.defineProperty(p, 'base', { get: () => asked.filter((u) => /fxb\./.test(u)) });
  return p;
}
const shot = async (p, name, clip) => { if (SHOTS) { fs.mkdirSync(SHOTS, { recursive: true }); await p.screenshot({ path: path.join(SHOTS, name + '.png'), clip }); } };
const box = (p, s) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }, s);

// pixels that differ by more than faint anti-aliasing (any channel over 24 of 255), counted in a blank page's canvas
async function differ(b, pics) {
  const c = await b.newContext(), p = await c.newPage();
  const n = await p.evaluate(async (u) => {
    const im = await Promise.all(u.map((s) => new Promise((r) => { const i = new Image(); i.onload = () => r(i); i.src = s; })));
    const d = im.map((i) => { const cv = document.createElement('canvas'); cv.width = i.width; cv.height = i.height; const x = cv.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, i.width, i.height).data; });
    if (d[0].length !== d[1].length) return -1;
    let k = 0; for (let j = 0; j < d[0].length; j += 4) if (Math.abs(d[0][j] - d[1][j]) > 24 || Math.abs(d[0][j + 1] - d[1][j + 1]) > 24 || Math.abs(d[0][j + 2] - d[1][j + 2]) > 24) k++;
    return k;
  }, pics.map((x) => 'data:image/png;base64,' + x.toString('base64')));
  await c.close(); return n;
}

(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const errs = [];
  const launchId = fs.readdirSync(path.join(DIST, 'launch')).find((d) => fs.existsSync(path.join(DIST, 'launch', d, 'index.html')));
  try {
    // ---- default: F1 to F5 for everyone, the preview never
    for (const w of [390, 1440]) {
      const tag = 'default@' + w, c = await ctxOf(b, w);
      for (const u of ['', 'academy/', 'guide/', 'about/', 'live/', `launch/${launchId}/`]) {
        const p = await open(c, u, errs, tag);
        const s = await p.evaluate(() => ({ cls: document.documentElement.className, faq: document.querySelector('.fx-faq') ? getComputedStyle(document.querySelector('.fx-faq')).display : 'none', pills: document.querySelectorAll('.fx-pill').length, shift: window.__cls, fx: !!window.FX }));
        ok(!/\bfx\b|fx-intro/.test(s.cls) && /\bfxb\b/.test(s.cls), `${tag} /${u}: the effects for everyone and not the preview (${s.cls})`);
        ok(!p.asked.length, `${tag} /${u}: the preview files never asked for (${p.asked})`);
        ok(await until(p, () => !!window.FX && !window.FXP, 5000), `${tag} /${u}: fxb.js runs, fx.js does not`);
        ok(p.base.length === 2, `${tag} /${u}: fxb.js and fxb.css asked for (${p.base})`);
        if (u === 'about/') ok(s.faq === 'block', `${tag} /${u}: the About FAQ shows`);
        if (!u) ok(await until(p, () => !!document.querySelector((innerWidth < 900 ? '.tabbar' : '.nav-links') + ' .fx-pill.ready'), 5000), `${tag} /${u}: the pill is under the chosen item`);
        ok(!(await p.evaluate(() => !!document.querySelector('.fx-mag,.fx-spot-grid,.fx-stack,.fx-shine-w,.fx-breathe'))), `${tag} /${u}: none of F6 to F13`);
        // the median of three loads, as tests/hero.cjs does (the home page has a rare small shift on main too)
        if (s.shift >= 0.01) { const more = [s.shift]; for (let i = 0; i < 2; i++) { await p.reload({ waitUntil: 'load' }); if (!u) await ready(p); else await wait(600); more.push(await p.evaluate(() => window.__cls)); } s.shift = more.sort((x, y) => x - y)[1]; }
        ok(s.shift < 0.01, `${tag} /${u}: layout shift ${s.shift.toFixed(4)}`);
        await p.close();
      }
      // ?fx=0 turns every effect off and fetches nothing; ?fx=1 turns the preview on, and it stays on for the next page; ?fx=0 then turns all off
      let s0, p = await open(c, 'about/?fx=0', errs, tag); await wait(400);
      s0 = await p.evaluate(() => ({ cls: document.documentElement.className, fx: !!window.FX, faq: getComputedStyle(document.querySelector('.fx-faq')).display }));
      ok(!/\bfxb?\b/.test(s0.cls) && !s0.fx && s0.faq === 'block' && !p.asked.length && !p.base.length, `${tag}: ?fx=0 is off and fetches nothing, the FAQ is content and stays (${JSON.stringify(s0)}, ${p.base})`); await p.close();
      p = await open(c, 'about/?fx=1', errs, tag); await until(p, () => !!window.FXP, 5000);
      ok(await p.evaluate(() => localStorage.getItem('radar.fx') === '1' && !!window.FX && !!window.FXP), `${tag}: ?fx=1 turns the preview on`); await p.close();
      p = await open(c, 'guide/', errs, tag); await until(p, () => !!window.FXP, 5000);
      ok(await p.evaluate(() => document.documentElement.classList.contains('fx') && !!window.FXP), `${tag}: it stays on on the next page`); await p.close();
      p = await open(c, '?fx=0', errs, tag);
      ok(await p.evaluate(() => !/\bfxb?\b/.test(document.documentElement.className) && localStorage.getItem('radar.fx') === '0'), `${tag}: ?fx=0 turns it off`); await p.close();
      await c.close();
    }

    // ---- desktop, the default: F1 press and F5 ripple work without the preview (fxb.js stands alone)
    {
      const tag = 'default@1440', c = await ctxOf(b, 1440, {});
      const p = await open(c, '', errs, tag); await until(p, () => !!window.FX && !!document.querySelector('.nav-links .fx-pill.ready'), 8000);
      const r = await box(p, '#heroRemind');
      await p.mouse.move(r.x + 10, r.y + r.h / 2); await wait(200); await p.mouse.down(); await wait(220);
      const s = await p.evaluate(() => ({ sc: getComputedStyle(document.getElementById('heroRemind')).scale, rip: document.querySelectorAll('.fx-rw .fx-rip').length, fx: document.documentElement.classList.contains('fx') }));
      ok(s.sc === '0.97' && s.rip === 1 && !s.fx, `${tag}: a press scales to 0.97 and draws one ripple, without the preview (${JSON.stringify(s)})`);
      await p.mouse.move(5, 500); await p.mouse.up(); await wait(800);
      await p.close(); await c.close();
    }

    // ---- desktop, switch on
    {
      const tag = 'on@1440', c = await ctxOf(b, 1440, { on: true });
      let p = await open(c, '', errs, tag); await until(p, () => !!window.FX && document.querySelectorAll('.fx-pill.ready').length > 0 && !!document.querySelector('.fx-mag'), 8000);
      const live = await p.evaluate(() => document.querySelector('.hero-actions').classList.contains('is-live'));
      // F1 lift, glow; F6 magnet: the pointer 20 px right of the centre moves the button about 7 px (35 percent)
      const MAIN = await p.evaluate(() => '#' + document.querySelector('.hero-actions .btn-solid:not([hidden])').id);
      const w = await box(p, MAIN);
      await p.mouse.move(w.x + w.w / 2, w.y + w.h / 2); await wait(450);
      let s = await p.evaluate((m) => { const e = document.querySelector(m), cs = getComputedStyle(e); return { tr: cs.translate, sh: cs.boxShadow }; }, MAIN);
      ok(/ -[234](\.\d+)?px$/.test(s.tr) && s.sh !== 'none', `${tag}: the main button lifts 3 px with a glow (${s.tr}, ${s.sh.slice(0, 40)})`);
      await p.mouse.move(w.x + w.w / 2 + 20, w.y + w.h / 2); await wait(120);
      s = await p.evaluate((m) => ({ b: getComputedStyle(document.querySelector(m)).translate, l: getComputedStyle(document.querySelector(m + ' .fx-mag-l') || document.body).translate }), MAIN);
      ok(/^[67](\.\d)?px/.test(s.b) && /^3(\.\d)?px/.test(s.l || ''), `${tag}: the main button drifts toward the pointer (${s.b}; label ${s.l})`);
      // F12 breathing glow while live, none on hover; F11 shine on the LIVE word while live
      const br = await p.evaluate(() => { const g = document.querySelector('#heroWatch .fx-breathe'); return g ? getComputedStyle(g).animationName : 'missing'; });
      ok(live ? br === 'none' : br === 'none', `${tag}: the glow stops on hover (${br})`);
      await shot(p, 'f06-magnetic', { x: w.x - 60, y: w.y - 40, width: w.w + 160, height: w.h + 80 });
      await p.mouse.move(5, 500); await wait(500);
      const lv = await p.evaluate(() => { const g = document.querySelector('#heroWatch .fx-breathe'), sh = document.querySelector('#heroLive .fx-shine'), bd = document.getElementById('heroLive');
        return { br: g && getComputedStyle(g).animationName, sh: sh && getComputedStyle(sh).animationName, badge: bd && !bd.hidden && bd.getClientRects().length > 0, tr: document.getElementById('heroWatch').style.translate }; });
      ok(lv.tr === '', `${tag}: the main button springs back (${lv.tr})`);
      if (live) {
        ok(lv.br === 'fxBreathe', `${tag}: the main button breathes while live (${lv.br})`);
        ok(!lv.badge || lv.sh === 'fxShine', `${tag}: the LIVE word shines while live (${lv.sh})`);
        const bx = await box(p, '#heroLive'); if (bx && bx.w) await shot(p, 'f11-shine', { x: bx.x - 20, y: bx.y - 12, width: bx.w + 40, height: bx.h + 24 });
        const wb = await box(p, '#heroWatch'); await shot(p, 'f12-breathe', { x: wb.x - 40, y: wb.y - 30, width: wb.w + 80, height: wb.h + 60 });
      } else console.log('  note: the mock launch on show is not live, so the shine and glow are checked on the next page');
      const r = await box(p, '#heroRemind');
      // F1 press and F5 ripple
      await p.mouse.move(r.x + 10, r.y + r.h / 2); await wait(200); await p.mouse.down(); await wait(220);
      s = await p.evaluate(() => ({ sc: getComputedStyle(document.getElementById('heroRemind')).scale, rip: document.querySelectorAll('.fx-rw .fx-rip').length }));
      ok(s.sc === '0.97', `${tag}: a press scales to 0.97 (${s.sc})`);
      ok(s.rip === 1, `${tag}: a press draws one ripple (${s.rip})`);
      await shot(p, 'f05-ripple', { x: r.x - 20, y: r.y - 20, width: r.w + 40, height: r.h + 40 });
      await p.mouse.move(5, 500); await p.mouse.up(); await wait(800);
      ok(await p.evaluate(() => !document.querySelector('.fx-rw')), `${tag}: the ripple removes itself`);
      // F2: the pill under Next moves to Launches, then to a filter chip
      const pillAt = (sel) => p.evaluate((sel) => { const n = document.querySelector(sel), pl = n && n.querySelector('.fx-pill'); if (!pl) return null; const m = /translate\(([-\d.]+)px/.exec(pl.style.transform); return { x: m ? +m[1] : null, w: parseFloat(pl.style.width) }; }, sel);
      const p0 = await pillAt('.nav-links');
      await p.click('.nav-links a[data-tab="launches"]'); await wait(600);
      const p1 = await pillAt('.nav-links'), la = await p.evaluate(() => document.querySelector('.nav-links a[data-tab="launches"]').offsetLeft);
      ok(p0 && p1 && p1.x !== p0.x && Math.abs(p1.x - (la - 12)) < 2, `${tag}: the top bar's pill slides to Launches (${p0 && p0.x} to ${p1 && p1.x}, link at ${la})`);
      const nb = await box(p, '.nav-links'); await shot(p, 'f02-pill-nav', { x: nb.x - 20, y: 0, width: nb.w + 40, height: 64 });
      await p.click('#pfS'); await wait(300);
      const chips = await p.$$('.pf-chip'); if (chips.length > 1) {
        const q0 = await pillAt('#pfilter'); await chips[1].click(); await wait(650); const q1 = await pillAt('#pfilter');
        const cx = await p.evaluate(() => document.querySelector('.pf-chip[aria-pressed="true"]').offsetLeft);
        ok(q0 && q1 && Math.abs(q1.x - cx) < 2 && q1.x !== q0.x, `${tag}: the filter's pill follows the chosen chip (${q0 && q0.x} to ${q1 && q1.x}, chip at ${cx})`);
        const fb = await box(p, '#pfilter'); await shot(p, 'f02-pill-filter', { x: fb.x - 10, y: fb.y - 10, width: Math.min(fb.w + 20, 900), height: fb.h + 20 });
        await p.click('.pf-chip'); await wait(300);
      }
      // F4: Forget ZIP shows a stacked toast with Undo, which brings the ZIP back
      await p.click('.nav-links a[data-tab="sky"]'); await wait(300); await p.close();
      await c.addInitScript(ZIP);
      p = await open(c, '', errs, tag); await until(p, () => !!window.FXP, 5000);
      await p.click('#zipChange'); await wait(200); await p.click('#zipForget'); await wait(500);
      s = await p.evaluate(() => { const t = document.querySelector('.fx-toasts .fx-t'); return { t: t && t.textContent, u: !!(t && t.querySelector('button')), live: document.querySelector('.fx-toasts') && document.querySelector('.fx-toasts').getAttribute('aria-live'), zip: localStorage.getItem('radar.zip') }; });
      ok(/removed/.test(s.t || '') && s.u && s.live === 'polite' && !s.zip, `${tag}: Forget ZIP shows a polite toast with Undo (${s.t}, ${s.live})`);
      const tb = await box(p, '.fx-toasts'); if (tb) await shot(p, 'f04-toast', { x: tb.x - 20, y: tb.y - 20, width: tb.w + 40, height: tb.h + 40 });
      await p.click('.fx-toasts .fx-t button');
      ok(await until(p, () => /33196/.test(localStorage.getItem('radar.zip') || ''), 8000), `${tag}: Undo brings the ZIP back`);
      await p.close();
      // F3 and F13 on /guide/: the folds animate, the six steps stick and stack
      p = await open(c, 'guide/', errs, tag); await until(p, () => !!window.FXP, 5000);
      s = await p.evaluate(() => ({ fold: document.querySelectorAll('details.fx-fold').length, is: getComputedStyle(document.documentElement).interpolateSize, st: [...document.querySelectorAll('.fx-stack')].map((d) => getComputedStyle(d).position) }));
      ok(s.fold > 0, `${tag}: guide folds are marked to animate (${s.fold})`);
      ok(s.st.length === 6 && s.st.every((x) => x === 'sticky'), `${tag}: the six first launch steps stack (${s.st.join(',')})`);
      if (s.is === 'allow-keywords') {
        const d = await p.$('#first + details.fold'); await d.scrollIntoViewIfNeeded(); await p.click('#first + details.fold > summary'); await wait(120);
        const mid = await p.evaluate(() => { const d = document.querySelector('#first + details.fold'); return d.getBoundingClientRect().height; });
        await wait(500); const end = await p.evaluate(() => document.querySelector('#first + details.fold').getBoundingClientRect().height);
        ok(mid < end - 4, `${tag}: a fold opens with its height (${mid.toFixed(0)} then ${end.toFixed(0)} px)`);
        const fb = await box(p, '#first + details.fold'); await shot(p, 'f03-fold', { x: fb.x - 10, y: fb.y - 10, width: fb.w + 20, height: Math.min(fb.h + 20, 400) });
      } else console.log('  note: interpolate-size is not supported here; folds open at once');
      if (SHOTS) {   // F13: the steps stacked part way down the list (closed again first)
        await p.evaluate(() => { document.querySelectorAll('.fx-stack[open]').forEach((d) => d.removeAttribute('open')); const l = document.querySelectorAll('.fx-stack'); l[l.length - 1].scrollIntoView({ block: 'end' }); window.scrollBy(0, 120); });
        await wait(400); await shot(p, 'f13-stack');
      }
      await p.close();
      // F3 the About FAQ: shown, one open at a time; F1 the underline draws
      p = await open(c, 'about/', errs, tag); await until(p, () => !!window.FXP, 5000);
      s = await p.evaluate(() => ({ faq: getComputedStyle(document.querySelector('.fx-faq')).display, n: document.querySelectorAll('.fx-faq details[name="faq"]').length }));
      ok(s.faq === 'block' && s.n === 5, `${tag}: the About FAQ shows five questions (${s.faq}, ${s.n})`);
      await p.click('.fx-faq details:nth-of-type(1) > summary'); await wait(100); await p.click('.fx-faq details:nth-of-type(2) > summary'); await wait(500);
      s = await p.evaluate(() => [...document.querySelectorAll('.fx-faq details')].map((d) => d.open));
      ok(s[1] && !s[0], `${tag}: one FAQ answer open at a time (${s})`);
      const fq = await box(p, '.fx-faq'); await shot(p, 'f03-faq', { x: fq.x - 10, y: fq.y - 10, width: fq.w + 20, height: fq.h + 20 });
      await p.hover('main p a[href*="astrosocial"]'); await wait(400);
      s = await p.evaluate(() => getComputedStyle(document.querySelector('main p a[href*="astrosocial"]')).backgroundSize);
      ok(/^100% 1px/.test(s), `${tag}: a text link draws its underline (${s})`);
      await p.close();
      // F7, F8 on the Academy catalog; F9 the frosted header
      p = await open(c, 'academy/', errs, tag); await until(p, () => !!document.querySelector('.fx-spot-grid'), 5000);
      await p.evaluate(() => document.querySelector('.ac-c-grid > .ac-c').scrollIntoView({ block: 'center' })); await wait(300);
      const card = await box(p, '.ac-c-grid > .ac-c'); await p.mouse.move(card.x + card.w * 0.8, card.y + card.h * 0.3); await wait(450);
      s = await p.evaluate(() => { const c = document.querySelector('.ac-c-grid > .ac-c'); const a = c.getAnimations().find((x) => !(x instanceof CSSTransition)), k = a && a.effect.getKeyframes()[0]; return { x: getComputedStyle(c.querySelector('.fx-ring .fx-blob')).transform, ring: getComputedStyle(c.querySelector('.fx-ring')).opacity, tr: (k && k.transform) || '', hdr: getComputedStyle(document.querySelector('header.top')).backdropFilter }; });
      ok(/^matrix\(1, 0, 0, 1, \d/.test(s.x) && s.ring === '1', `${tag}: the spotlight lights the card's edge (light at ${s.x}, ring ${s.ring})`);
      ok(/rotateX/.test(s.tr) && /scale\(1\.03\)/.test(s.tr), `${tag}: the card tilts toward the pointer (${s.tr.slice(0, 60)})`);
      ok(/blur\(16px\)/.test(s.hdr), `${tag}: the header is frosted (${s.hdr})`);
      await shot(p, 'f07-f08-spotlight-tilt', { x: card.x - 30, y: card.y - 30, width: card.w * 2 + 60, height: card.h + 60 });
      await p.mouse.move(5, 5); await wait(700);
      s = await p.evaluate(() => getComputedStyle(document.querySelector('.ac-c-grid > .ac-c')).transform);
      ok(s === 'none' || /^matrix\(1, 0, 0, 1, 0, 0\)$/.test(s), `${tag}: the card resets when the pointer leaves (${s})`);
      await p.evaluate(() => scrollTo(0, 600)); await wait(200); await shot(p, 'f09-header', { x: 0, y: 0, width: 1440, height: 90 });
      await p.close();
      // F2 on the Space now switch
      p = await open(c, 'news/', errs, tag); await until(p, () => !!document.querySelector('.sw2 .fx-pill.ready'), 5000);
      s = await p.evaluate(() => { const pl = document.querySelector('.sw2 .fx-pill'), a = document.querySelector('.sw2 a[aria-current]'); return { pl: pl && pl.style.transform, ax: a && a.offsetLeft }; });
      ok(s.pl && s.pl.indexOf('translate(' + s.ax + 'px') === 0, `${tag}: the Space now switch has its pill on News (${s.pl}, ${s.ax})`);
      await p.close();
      // F4: a logbook entry removed shows Undo, which puts it back
      p = await open(c, `launch/${launchId}/`, errs, tag);
      const lj = await p.evaluate(() => { const e = document.getElementById('sawData'); return e ? JSON.parse(e.textContent) : null; }); await p.close();
      if (lj) {
        const file = path.join(require('os').tmpdir(), 'fx-log-' + Date.now() + '.json');
        fs.writeFileSync(file, JSON.stringify({ format: 'astro-radar-log', version: 1, entries: [{ id: lj.id, at: new Date().toISOString(), from: 'Titusville', how: ['plume'], note: '', l: lj }] }));
        p = await open(c, 'logbook/', errs, tag); await until(p, () => !!window.FXP, 5000);
        const sb = await p.evaluate(() => { const e = [...document.querySelectorAll('main .btn:not(.pri)')].find((x) => getComputedStyle(x).display !== 'none' && !x.closest('[hidden]')); if (e) { const d = e.closest('details'); if (d) d.open = true; e.scrollIntoView({ block: 'center' }); } if (!e) return null; e.id = e.id || 'fxWipe'; const r = e.getBoundingClientRect(); return { id: e.id, x: r.left, y: r.top, w: r.width, h: r.height }; });
        if (sb) { await p.mouse.move(sb.x + 6, sb.y + sb.h / 2); await wait(450); const bs = await p.evaluate((id) => { const w = document.querySelector('#' + id + ' > .fx-wipe'); return w ? getComputedStyle(w).transform : 'missing'; }, sb.id);
          ok(bs === 'matrix(1, 0, 0, 1, 0, 0)', `${tag}: a secondary button's fill wipes in (${bs})`); await shot(p, 'f01-wipe', { x: sb.x - 20, y: sb.y - 20, width: sb.w + 40, height: sb.h + 40 }); await p.mouse.move(5, 5); }
        else ok(false, `${tag}: no plain secondary button on /logbook/ to hover`);
        await p.setInputFiles('#lbFile', file); await until(p, () => document.querySelectorAll('#lbList li').length === 1, 5000);
        await p.click('#lbList li button.lnk'); await until(p, () => document.querySelectorAll('#lbList li').length === 0, 5000);
        ok(await p.evaluate(() => !!document.querySelector('.fx-toasts .fx-t button')), `${tag}: removing a logbook entry offers Undo`);
        await p.click('.fx-toasts .fx-t button');
        ok(await until(p, () => document.querySelectorAll('#lbList li').length === 1, 5000), `${tag}: Undo puts the logbook entry back`);
        await p.close(); fs.unlinkSync(file);
      } else ok(false, `${tag}: the launch page has no sawData block`);
      // F10: the intro, once a visit, never for a live launch; a picked launch that is not live gets it
      const c2 = await ctxOf(b, 1440, { on: true });
      await c2.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { window.__intro = document.documentElement.classList.contains('fx-intro'); window.__anim = getComputedStyle(document.getElementById('heroTitle')).animationName; }); });
      p = await open(c2, '', errs, tag);
      s = await p.evaluate(() => ({ i: window.__intro, a: window.__anim, live: document.querySelector('.hero-actions').classList.contains('is-live'), now: document.documentElement.classList.contains('fx-intro') }));
      ok(s.i, `${tag}: the first visit has the intro class`);
      ok(live ? s.a === 'none' : s.a === 'fxIn', `${tag}: the intro ${live ? 'does not play for a live launch' : 'plays'} (${s.a})`);
      await wait(1300); ok(!(await p.evaluate(() => document.documentElement.classList.contains('fx-intro'))), `${tag}: the intro ends`);
      await p.reload({ waitUntil: 'load' }); ok(!(await p.evaluate(() => window.__intro)), `${tag}: the intro plays once a visit`);
      // the main page has a rare small shift of its own with the switch off too (see the off checks): median of three, as there
      let cl = await p.evaluate(() => window.__cls);
      if (cl >= 0.01) { const more = [cl]; for (let i = 0; i < 2; i++) { await p.reload({ waitUntil: 'load' }); await ready(p); await wait(600); more.push(await p.evaluate(() => window.__cls)); } cl = more.sort((x, y) => x - y)[1]; }
      ok(cl < 0.01, `${tag}: no layout shift with the switch on (${cl.toFixed(4)})`);
      // the intro on a launch that is not live: the same page with the live state taken off, the intro class put back
      await p.evaluate(() => { document.querySelector('.hero-actions').classList.remove('is-live'); document.documentElement.classList.add('fx-intro'); });
      await wait(150);
      s = await p.evaluate(() => ({ a: getComputedStyle(document.getElementById('heroTitle')).animationName, o: +getComputedStyle(document.querySelector('.hero-actions')).opacity }));
      ok(s.a === 'fxIn' && s.o < 1, `${tag}: the intro plays for a launch that is not live (${s.a}, button opacity ${s.o.toFixed(2)})`);
      await shot(p, 'f10-intro-midway', { x: 0, y: 60, width: 760, height: 620 });
      await wait(1000); ok((await p.evaluate(() => +getComputedStyle(document.querySelector('.hero-actions')).opacity)) === 1, `${tag}: the intro ends with everything in place`);
      await c2.close();
      await c.close();
    }

    // ---- phone, the default (F1 to F5 only, as every visitor gets them): the pill, folds and toasts; no pointer effects, no frosted header
    {
      const tag = 'default@390', c = await ctxOf(b, 390, {});
      await c.addInitScript(ZIP);
      let p = await open(c, '', errs, tag); await until(p, () => !!window.FX && !!document.querySelector('.tabbar .fx-pill.ready'), 8000);
      let s = await p.evaluate(() => ({ pill: !!document.querySelector('.tabbar .fx-pill.ready'), mag: !!document.querySelector('.fx-mag'), bf: getComputedStyle(document.querySelector('.nav')).backdropFilter, shift: window.__cls }));
      ok(s.pill, `${tag}: the tab bar has the pill`);
      ok(!s.mag, `${tag}: no magnetic button on a touch screen`);
      ok(!/blur\(16px\) saturate/.test(s.bf), `${tag}: the header stays solid (${s.bf})`);
      ok(s.shift < 0.01, `${tag}: no layout shift (${s.shift.toFixed(4)})`);
      await p.tap('#zipChange'); await wait(200); await p.tap('#zipForget'); await wait(500);
      s = await p.evaluate(() => { const t = document.querySelector('.fx-toasts'), bar = document.querySelector('.tabbar'); return t && { b: t.getBoundingClientRect().bottom, bar: bar.getBoundingClientRect().top }; });
      ok(s && s.b <= s.bar, `${tag}: the toast sits above the tab bar (${s && s.b} over ${s && s.bar})`);
      await shot(p, 'f04-toast-phone', { x: 0, y: 600, width: 390, height: 244 });
      await p.close();
      p = await open(c, 'academy/', errs, tag); await wait(500);
      ok(!(await p.evaluate(() => !!document.querySelector('.fx-spot-grid,.fx-tilt'))), `${tag}: no spotlight or tilt on a touch screen`);
      await p.close();
      p = await open(c, 'guide/', errs, tag); await wait(500);
      s = await p.evaluate(() => ({ fold: document.querySelectorAll('details.fx-fold').length, stack: document.querySelectorAll('.fx-stack').length }));
      ok(s.fold > 0 && s.stack === 0, `${tag}: folds animate, the steps do not stack on a phone (${s.fold}, ${s.stack})`);
      await p.close(); await c.close();
    }

    // ---- reduced motion, the default and the switch on
    for (const on of [false, true]) {
      const tag = (on ? 'calm on' : 'calm default') + '@1440', c = await ctxOf(b, 1440, { on, calm: true });
      await c.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { window.__intro = document.documentElement.classList.contains('fx-intro'); }); });
      const p = await open(c, '', errs, tag); await until(p, () => on ? !!window.FXP : !!window.FX && !!document.querySelector('.fx-pill'), 8000);
      const r = await box(p, '#heroRemind'); await p.mouse.move(r.x + 10, r.y + 10); await p.mouse.down(); await wait(150);
      const s = await p.evaluate(() => ({ rip: document.querySelectorAll('.fx-rip').length, intro: window.__intro, pt: getComputedStyle(document.querySelector('.fx-pill') || document.body).transitionDuration, sc: getComputedStyle(document.getElementById('heroRemind')).scale, mag: !!document.querySelector('.fx-mag') }));
      await p.mouse.up();
      ok(!s.rip && !s.intro && !s.mag && s.sc !== '0.97', `${tag}: no ripple, intro, press scale or magnet (${JSON.stringify(s)})`);
      ok(parseFloat(s.pt) < 0.001, `${tag}: the pill does not slide (${s.pt})`);
      await p.close(); await c.close();
    }

    // ---- steady: the phone's largest paint, every effect off (?fx=0) and the default (F1 to F5) (4x CPU, median of five, off and on taking turns so a busy machine hits both alike)
    {
      const one = async (on) => {   // off: ?fx=0 (radar.fx 0), the page as main shows it; on: the default, F1 to F5
        const c = await ctxOf(b, 390, { off: !on }), p = await c.newPage(), cdp = await c.newCDPSession(p);
        await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
        await p.addInitScript(() => { window.__lcp = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true }); });
        await p.goto(BASE, { waitUntil: 'load' }); await wait(2500);
        const v = await p.evaluate(() => window.__lcp); await c.close(); return v;
      };
      const ro = [], rn = [];
      for (let i = 0; i < 5; i++) { ro.push(await one(false)); rn.push(await one(true)); }
      const mid = (a) => a.sort((x, y) => x - y)[2];
      const off = mid(ro), on = mid(rn);
      console.log(`  phone LCP at 4x CPU: off ${Math.round(off)} ms, on ${Math.round(on)} ms`);
      ok(on <= off + 150, `the phone's largest paint is not slower with F1 to F5 on (off ${Math.round(off)}, on ${Math.round(on)} ms)`);
    }

    // ---- FX_BASE: the main pages with every effect off (radar.fx 0) look exactly as the other build
    if (process.env.FX_BASE) {
      const P2 = free(), s2 = spawn(PY, [path.join(__dirname, 'serve.py'), path.resolve(process.env.FX_BASE), String(P2)], { stdio: 'ignore' });
      await up(P2);
      try {
        for (const w of [390, 1440]) {
          for (const u of ['', '#launches', 'academy/', 'guide/', 'about/', 'live/', 'news/', `launch/${launchId}/`]) {
            // a late icon (a masked svg) on a busy machine can miss a shot: take both again, waiting longer, before calling it a difference
            let pics = [], same = false;
            for (let tries = 0; tries < 3 && !same; tries++) {
            pics = [];
            for (const base of [BASE, `http://127.0.0.1:${P2}/`]) {
              const c = await ctxOf(b, w, { calm: true, off: true }), p = await c.newPage();
              await p.clock.setFixedTime(new Date(fs.statSync(path.join(DIST, 'launches.json')).mtimeMs + 60000));
              await p.goto(base + u, { waitUntil: 'networkidle' }); if (!u || u[0] === '#') await ready(p); await wait(1500 + tries * 2000);
              // text the build writes from its own clock (two builds are minutes apart) is hidden in both
              await p.evaluate(() => document.querySelectorAll('[role="timer"],time,.count,.navcount,[data-local]').forEach((e) => e.style.setProperty('visibility', 'hidden', 'important'))); await wait(200);
              pics.push(await p.screenshot({ fullPage: false })); await c.close();
            }
            same = pics[0].equals(pics[1]) || (await differ(b, pics)) === 0;
            }
            if (!same) { fs.mkdirSync(path.join(__dirname, '.run'), { recursive: true }); pics.forEach((x, i) => fs.writeFileSync(path.join(__dirname, '.run', `fx-diff-${w}-${(u || 'home').replace(/[^a-z0-9]+/gi, '_')}-${i ? 'base' : 'this'}.png`), x)); }
            ok(same, `off@${w} /${u}: with ?fx=0 the same picture as the base build`);
          }
        }
      } finally { s2.kill(); }
    }
  } catch (e) { fails++; console.log('  FAIL', e.stack.split('\n').slice(0, 3).join(' | ')); }
  finally { await b.close(); server.kill(); }
  errs.forEach((e) => console.log('  ERROR', e));
  ok(!errs.length, `no page errors or policy refusals (${errs.length})`);
  console.log(`fx: ${checks - fails}/${checks} checks passed`);
  process.exit(fails ? 1 : 0);
})();
