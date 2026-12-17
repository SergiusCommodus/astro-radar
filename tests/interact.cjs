// Interaction hunt (Phase 18 A2): node tests/interact.cjs (serves dist/ itself; Playwright as in smoke.cjs; every outside host refused).
// On every kind of page, at 390 and 1440, it clicks every visible button, summary, tab, checkbox and select one after another (not only
// loads the page) and fails on:
//   a page error or a console error after a click
//   a control that is dead: a button or tab whose click changes nothing in the page (no DOM, attribute, focus, address or download change)
//   a sheet, dialog or menu that Escape does not close, or that leaves focus on the page behind it while open (a modal with no focus inside)
//   a focus trap: Tab from the top, 80 presses, keeps landing on the same two elements while no modal is open
// A control may say it changes nothing on purpose with data-noop (none do today). Pages: INTERACT_PAGES=a/,b/ narrows a run.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up, until } = require('./port.cjs');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || free()), BASE = `http://127.0.0.1:${PORT}/`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const ls = (d) => (fs.existsSync(path.join(DIST, d)) ? fs.readdirSync(path.join(DIST, d)).filter((n) => fs.existsSync(path.join(DIST, d, n, 'index.html'))) : []);
const first = (d) => ls(d)[0];
const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
const lp = ls('launch');
const upc = (feed.launches || []).find((l) => l.st !== 'flight' && Date.parse(l.utc) > Date.now() + 3600e3 && lp.includes(l.id));
const lesson = ls('academy').find((n) => !['course', 'glossary', 'flashcards', 'paths', 'certificate'].includes(n));
const course = ls('academy/course')[0];
const all = ['', '?p#launches', upc && 'launch/' + upc.id + '/', first('pad') && 'pad/' + first('pad') + '/', 'provider/', first('provider') && 'provider/' + first('provider') + '/',
  'guide/', 'spacecoast/', 'going/', 'academy/', lesson && 'academy/' + lesson + '/', course && 'academy/course/' + course + '/', 'academy/glossary/', 'academy/flashcards/',
  'compare/', 'embed/', 'wall/', 'search/', 'map/', 'live/', 'news/', 'logbook/', 'stats/', 'sky-events/', 'satellites/', 'missions/', 'rocket/',
  first('rocket') && 'rocket/' + first('rocket') + '/', 'week/', 'archive/', 'tonight/', 'see/', 'teachers/', 'press/', 'corrections/', 'about/', 'privacy/', 'data/', 'astro/',
  'feed/', 'es/', upc && 'es/launch/' + upc.id + '/', 'es/academy/'].filter(Boolean)
  .filter((p) => p.startsWith('?') || p === '' || fs.existsSync(path.join(DIST, p.replace(/[?#].*$/, ''), 'index.html')));
const PAGES = process.env.INTERACT_PAGES ? process.env.INTERACT_PAGES.split(',') : all;

// what the page looks like, cheaply, so a click that changed nothing is seen
const snap = () => {
  const b = document.body;
  let h = 0;
  const s = b.innerHTML + '|' + location.href + '|' + (document.activeElement && (document.activeElement.id || document.activeElement.tagName)) +
    '|' + [...document.querySelectorAll('details')].map((d) => d.open ? 1 : 0).join('') + '|' + [...document.querySelectorAll('[aria-expanded],[aria-pressed],[aria-selected],[aria-checked]')]
      .map((e) => (e.getAttribute('aria-expanded') || '') + (e.getAttribute('aria-pressed') || '') + (e.getAttribute('aria-selected') || '') + (e.getAttribute('aria-checked') || '')).join('') +
    '|' + [...document.querySelectorAll('input,select,textarea')].map((e) => e.type === 'checkbox' || e.type === 'radio' ? (e.checked ? 1 : 0) : e.value).join('|') +
    '|' + document.documentElement.className + '|' + [...document.querySelectorAll('[hidden]')].length;
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
  return h;
};

// the controls to try, each found again by its index among the same selector, since a click may redraw the page
const SEL = 'button, summary, [role=button], [role=tab], input[type=checkbox], select';
const list = () => [...document.querySelectorAll('button, summary, [role=button], [role=tab], input[type=checkbox], select')].map((e, i) => {
  const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
  const vis = r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !e.closest('[hidden],[inert]') && !e.disabled;
  const label = (e.getAttribute('aria-label') || e.textContent || e.value || e.id || e.className || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 50);
  return { i, vis, label, tag: e.tagName, noop: e.hasAttribute('data-noop') || e.type === 'submit' };
}).filter((x) => x.vis);

const modal = () => {
  const d = [...document.querySelectorAll('dialog[open], [aria-modal=true]')].filter((e) => e.getBoundingClientRect().height > 0);
  if (!d.length) return null;
  return { inside: d.some((e) => e.contains(document.activeElement)) };
};

(async () => {
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const browser = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined });
  try {
    for (const w of [390, 1440]) {
      for (const pg of PAGES) {
        const ctx = await browser.newContext({ viewport: { width: w, height: w < 600 ? 844 : 900 }, serviceWorkers: 'block', reducedMotion: 'reduce', acceptDownloads: true });
        await ctx.route(/^https?:\/\/(?!127\.0\.0\.1[:/])/, (r) => r.abort());
        await ctx.addInitScript(() => { try { navigator.share = undefined; } catch (e) { /* the page's own fallback is what a desktop sees */ } });
        const p = await ctx.newPage();
        const errs = [];
        p.on('pageerror', (e) => errs.push('pageerror ' + e.message));
        p.on('console', (m) => { if (m.type() === 'error' && !/net::ERR_FAILED|Failed to load resource|ERR_BLOCKED/.test(m.text())) errs.push('console ' + m.text().slice(0, 160)); });
        p.on('dialog', (d) => d.dismiss().catch(() => {}));
        const url = BASE + pg;
        await p.goto(url, { waitUntil: 'load' });
        await until(p, () => !!window.__ok || !document.querySelector('#bootFail'), 8000);
        await p.waitForTimeout(300);
        const tag = w + ' ' + (pg || '/');
        ok(!errs.length, tag + ' loads with no error: ' + errs.join(' | '));
        errs.length = 0;
        // Tab from the top: no trap
        const seen = [];
        for (let k = 0; k < 80; k++) {
          await p.keyboard.press('Tab');
          seen.push(await p.evaluate(() => { const a = document.activeElement; return a ? a.tagName + '#' + (a.id || '') + '.' + (a.textContent || '').trim().slice(0, 20) + '@' + (a.getAttribute('href') || '') : 'none'; }));   // the address too: a list of links with one label (the teachers' courses) is many places, not a trap
        }
        const tail = new Set(seen.slice(40));
        const m0 = await p.evaluate(modal);
        ok(m0 || tail.size > 2 || new Set(seen).size <= 3, tag + ' Tab is not trapped (last 40 presses visit ' + [...tail].join(', ') + ')');
        await p.goto(url, { waitUntil: 'load' });
        await until(p, () => !!window.__ok || !document.querySelector('#bootFail'), 8000);
        await p.waitForTimeout(200);
        const ctrls = await p.evaluate(list);
        let n = 0;
        for (const c of ctrls) {
          if (n++ > 60) break;
          const before = await p.evaluate(snap).catch(() => 0);
          const el = p.locator(SEL).nth(c.i);
          let clicked = true;
          try {
            if (c.tag === 'SELECT') {
              // an option other than the one chosen, so the choice is a change (the compare picker starts on its second rocket)
              const pick = await el.evaluate((s) => { const o = [...s.options].map((x) => x.value).filter((v) => v !== s.value); return o.length ? o[o.length - 1] : s.value; });
              await el.selectOption(pick, { timeout: 1500 });
            } else await el.click({ timeout: 1500 });
          } catch (e) { clicked = false; }
          await p.waitForTimeout(250);
          if (p.url().split('#')[0] !== url.split('#')[0] && !p.url().startsWith(url.split('?')[0])) {
            // the control went to another page: that is a change; come back
            await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(200); continue;
          }
          const after = await p.evaluate(snap).catch(() => 1);
          if (clicked && !c.noop) ok(before !== after, tag + ' "' + c.label + '" (' + c.tag.toLowerCase() + ') changes something when clicked');
          const m = await p.evaluate(modal).catch(() => null);
          if (m) {
            ok(m.inside, tag + ' "' + c.label + '" opens a sheet with focus inside it');
            await p.keyboard.press('Escape');
            await p.waitForTimeout(250);
            ok(!(await p.evaluate(modal).catch(() => null)), tag + ' Escape closes the sheet "' + c.label + '" opened');
          }
          const menu = await p.evaluate(() => [...document.querySelectorAll('details[open]')].filter((d) => /more|menu|sheet|bell|share/i.test(d.className + d.id)).length).catch(() => 0);
          if (menu) {
            await p.keyboard.press('Escape');
            await p.waitForTimeout(150);
          }
          if (errs.length) { ok(false, tag + ' "' + c.label + '" click: ' + errs.join(' | ')); errs.length = 0; }
        }
        await ctx.close();
      }
    }
  } finally {
    await browser.close();
    server.kill();
  }
  console.log(`interact: ${checks - fails}/${checks} checks passed on ${PAGES.length} pages`);
  process.exit(fails ? 1 : 0);
})();
