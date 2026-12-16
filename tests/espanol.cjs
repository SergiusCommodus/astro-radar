// The Spanish site in a real browser: node tests/espanol.cjs (serves dist/ itself on a free port; Playwright as in smoke.cjs).
// Opens the Spanish twin of every kind of page at 390 (a phone) and 1440, with a ZIP saved and once with none, waits for the page's
// scripts to write their text, and checks:
//   Spanish      no visible text left in English (an English word that is not also Spanish, outside a name or a lang="en" block), in the
//                text the scripts write too (the countdown, Look Up, the rows, the data tag); the html is lang="es"
//   dates        no English day or month names
//   layout       no sideways scroll, no button, tab or nav link cut off or wider than its box with the longer Spanish words, no
//                "undefined" or "NaN" anywhere, no page errors or policy violations
//   links        the links the scripts write stay on the Spanish site; the EN switch goes to the English twin
//   night mode   Launch night mode opens in Spanish
const { spawn } = require('child_process');
const fs = require('fs');
const net = require('net');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist');
let fails = 0, checks = 0, BASE = '';
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const freePort = () => new Promise((r) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); });

const EN = `the and of to from with your you is are this that will for at by its an be can when where what how which who launch launches
launched watch before after about only more here there see look looks set show shows hide get open close liftoff time times today
tonight tomorrow yesterday next last first all any every each other than then into over under near far away up down out off live data
updated minutes hours days seconds weather clouds sky sun moon night day clear page pages link links share copy calendar reminder
rocket rockets provider providers pad pads place places parking fees restrooms closures source sources checked dated stated not would
could should has have had was were been our we us it they their them why because while until since also just very much many most some
few`.split(/\s+/);
const SAME = `astro radar nasa noaa spacex starlink falcon heavy starship dragon crew blue origin new shepard glenn rocket lab electron neutron
ula vulcan atlas delta firefly alpha relativity terran stoke nova isro gslv pslv lvm3 jaxa h3 arianespace ariane vega roscosmos soyuz
angara proton cnsa long march kuiper kosmos epic celestrak swpc eonet jpl apod iss usa fl ca tx space coast cape canaveral kennedy
vandenberg starbase boca chica launch library thespacedevs devs spaceflight news api github supabase google apple ios android iphone
safari chrome firefox webkit youtube x twitter utc est edt pst pdt cst cdt mst mdt am pm km mi kp openstreetmap osm wikimedia commons
gibs blue marble terran planet shinyman cgtrader`.split(/\s+/);
const DAYS = /\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|January|February|April|June|July|August|September|October|November|December|Mon|Tue|Wed|Thu|Fri|Sat|Sun|Jan|Feb|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(?![\p{L}])/u;

// names the pages may show, longest first: the feed, the providers, the viewing places
function names() {
  const out = new Set(), add = (v) => { if (typeof v === 'string' && v.trim()) out.add(v.trim()); };
  const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
  for (const L of (feed.launches || []).concat(feed.recent || [])) {
    ['mis', 'veh', 'vsrc', 'mt', 'orbit'].forEach((k) => add(L[k]));
    const p = L.pad || {}; add(p.n); add(p.full); (p.full || '').split(',').forEach(add);
    if (L.bst) add(L.bst.sn);
  }
  const pv = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'providers.json'), 'utf8'));
  pv.providers.forEach((p) => { add(p.n); add(p.liveSrc); (p.match || []).forEach(add); });
  (pv.others || []).forEach((o) => add(o.n));
  const vs = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'viewing_spots.json'), 'utf8'));
  (vs.places || []).forEach((p) => { ['name', 'n', 'area', 'town'].forEach((k) => add(p[k])); (p.sources || []).forEach((s) => { if (s && typeof s === 'object') { add(s.title); add(s.name); } }); });
  ['National Weather Service', 'Space Weather Prediction Center', 'Spaceflight News API', 'Center for Near Earth Object Studies', 'The Space Devs',
    'Launch Library 2', 'Image and Video Library', 'Blue Marble'].forEach(add);
  return [...new Set([...out].concat([...out].map((n) => n.replace(/-/g, ' '))))].sort((a, b) => b.length - a.length);
}
const NAMES = names();
function english(t) {
  let s = ' ' + t.replace(/\s+/g, ' ') + ' ';
  for (const n of NAMES) if (s.includes(n)) s = s.split(n).join(' ');
  s = s.replace(/https?:\/\/\S+|\S+@\S+|\b[\w.-]+\.(?:io|com|org|gov|net|json|ics|js)\b|radar\.\w+/g, ' ');
  return (s.match(/[A-Za-zÀ-ÿ']+/g) || []).filter((w) => EN.includes(w.toLowerCase()) && !SAME.includes(w.toLowerCase()));
}

// what the page shows: each visible text node outside lang="en", translate="no", scripts and closed menus, and the labels
function shown() {
  const out = [];
  const skip = (e) => { for (; e && e.nodeType === 1; e = e.parentElement) { const l = e.getAttribute('lang'); if (l && /^en/.test(l)) return true; if (e.getAttribute('translate') === 'no') return true; if (/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|CODE|svg)$/.test(e.tagName)) return true; } return false; };
  const vis = (e) => { const r = e.getBoundingClientRect(); if (!r.width && !r.height) return false; const s = getComputedStyle(e); return s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity !== 0; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) { const t = n.nodeValue.trim(); if (t && /[A-Za-z]{2}/.test(t) && !skip(n.parentElement) && vis(n.parentElement)) out.push(t); }
  document.querySelectorAll('[aria-label],[title],[placeholder],img[alt]').forEach((e) => { if (skip(e)) return; ['aria-label', 'title', 'placeholder', 'alt'].forEach((a) => { const v = e.getAttribute(a); if (v && /[A-Za-z]{2}/.test(v)) out.push(v); }); });
  return out;
}

(async () => {
  const port = await freePort();
  BASE = `http://127.0.0.1:${port}/`;
  const srv = spawn(process.env.PYTHON || 'python3', [path.join(__dirname, 'serve.py'), DIST, String(port)], { stdio: 'ignore' });
  for (let i = 0; i < 50; i++) { try { await fetch(BASE + 'es/'); break; } catch (e) { await new Promise((r) => setTimeout(r, 100)); } }
  const browser = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
  const up = (feed.launches || []).find((l) => l.st !== 'flight' && fs.existsSync(path.join(DIST, 'es', 'launch', l.id, 'index.html')));
  const pad = fs.readdirSync(path.join(DIST, 'es', 'pad'))[0], prov = fs.readdirSync(path.join(DIST, 'es', 'provider')).find((d) => fs.statSync(path.join(DIST, 'es', 'provider', d)).isDirectory());
  const PAGES = ['', 'launch/' + up.id + '/', 'guide/', 'spacecoast/', 'vandenberg/', 'starbase/', 'pad/' + pad + '/', 'tonight/', 'live/', 'news/',
    'provider/', 'provider/' + prov + '/', 'stats/', 'about/', 'privacy/', 'data/', 'astro/', 'logbook/'];
  for (const W of [390, 1440]) {
    for (const zip of [true, false]) {
      if (!zip && W === 1440) continue;
      const ctx = await browser.newContext({ viewport: { width: W, height: W === 390 ? 844 : 900 }, deviceScaleFactor: 1, reducedMotion: 'reduce', locale: 'es-US', timezoneId: 'America/New_York' });
      await ctx.route(/^https:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());     // the network beyond the site: the page must cope without it
      await ctx.addInitScript((zip) => { try { if (zip) { localStorage.setItem('radar.zip', '"33196"'); localStorage.setItem('radar.zipinfo', JSON.stringify({ zip: '33196', lat: 25.66, lon: -80.44, city: 'Miami' })); } } catch (e) {} }, zip);
      for (const rel of PAGES) {
        if (!zip && !['', 'launch/' + up.id + '/'].includes(rel)) continue;
        const tag = `${W} ${zip ? 'zip' : 'nozip'} /es/${rel}`;
        const p = await ctx.newPage(), errs = [];
        p.on('pageerror', (e) => errs.push(String(e)));
        p.on('console', (m) => { if (m.type() === 'error' && /Content Security Policy|Refused/.test(m.text())) errs.push(m.text()); });
        await p.goto(BASE + 'es/' + rel, { waitUntil: 'load' });
        await p.waitForTimeout(1500);
        ok(!errs.length, `${tag}: errors ${errs.join(' | ').slice(0, 300)}`);
        ok(await p.evaluate(() => document.documentElement.lang === 'es'), `${tag}: html lang`);
        // the main page: open the first row and Your sky's details, so the text they write is checked too
        if (rel === '') await p.evaluate(() => { const r = document.querySelector('#rows .row button, #rows [data-id]'); if (r) r.click(); const d = document.querySelector('#skyDet'); if (d && 'open' in d) d.open = true; });
        await p.waitForTimeout(300);
        const texts = await p.evaluate(shown);
        const bad = [...new Set(texts.filter((t) => { const w = english(t); return w.length >= 2 || (w.length && t.split(/\s+/).length <= 3); }))];
        ok(!bad.length, `${tag}: ${bad.length} texts in English: ${bad.slice(0, 12).map((t) => JSON.stringify(t.slice(0, 90))).join(', ')}`);
        const days = [...new Set(texts.filter((t) => DAYS.test(t.replace(new RegExp(NAMES.map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).slice(0, 400).join('|'), 'g'), ''))))];
        ok(!days.length, `${tag}: English dates ${days.slice(0, 5).join(' | ')}`);
        const lay = await p.evaluate(() => {
          const out = [], vw = document.documentElement.clientWidth;
          if (document.documentElement.scrollWidth > vw + 1) out.push('sideways scroll ' + document.documentElement.scrollWidth);
          document.querySelectorAll('button, .btn, a.q, nav a, .tabbar a, summary').forEach((e) => {
            const r = e.getBoundingClientRect(), s = getComputedStyle(e);
            if (!r.width || s.visibility === 'hidden' || s.display === 'none' || e.closest('details:not([open]) > :not(summary)')) return;
            if (r.right > vw + 1 || r.left < -1) out.push('off screen: ' + (e.textContent || '').trim().slice(0, 40));
            if (e.scrollWidth > e.clientWidth + 2 && s.overflow === 'visible' && s.whiteSpace === 'nowrap') out.push('cut: ' + (e.textContent || '').trim().slice(0, 40));
          });
          if (/\bundefined\b|\bNaN\b/.test(document.body.innerText)) out.push('undefined or NaN in the text');
          return out;
        });
        ok(!lay.length, `${tag}: layout ${lay.slice(0, 6).join(' | ')}`);
        const links = await p.evaluate((pages) => [...document.querySelectorAll('a[href^="/"]')].map((a) => a.getAttribute('href'))
          .filter((h) => !h.startsWith('/es/') && !h.startsWith('//') && !/\.[a-z0-9]{2,5}$/.test(h.split(/[?#]/)[0]) && (h === '/' || h.startsWith('/#') || pages.includes(h.slice(1).split(/[/?#]/)[0]))), PAGES.map((r) => r.split('/')[0]).filter(Boolean).concat(['launch', 'pad', 'provider']));
        const sw = await p.evaluate(() => [...document.querySelectorAll('a.lang[data-lang]')].map((a) => a.getAttribute('href')));
        ok(sw.length && sw.every((h) => h === '/' + rel), `${tag}: EN switch ${sw.join(',')}`);
        ok(links.every((h) => sw.includes(h)), `${tag}: links left on the English site ${links.filter((h) => !sw.includes(h)).slice(0, 5).join(', ')}`);
        // Phase 17 A1: a file beside a page (launch.ics, share cards, pdf) is shared with the English site; es.js once turned /launch/<id>/launch.ics into /es/launch/<id>/launch.ics (404)
        const fileLinks = await p.evaluate(() => [...document.querySelectorAll('a[href^="/es/"]')].map((a) => a.getAttribute('href')).filter((h) => /\.(ics|jpg|jpeg|png|pdf|xml|json|svg|webp|webmanifest|txt)$/.test(h.split(/[?#]/)[0])));
        ok(!fileLinks.length, `${tag}: file links sent to /es/: ${fileLinks.slice(0, 3).join(', ')}`);
        if (rel.startsWith('launch/') && zip) {
          if (await p.$('#nmGo')) {
            await p.click('#nmGo');
            for (let i = 0; i < 60 && !(await p.evaluate(() => { const n = document.querySelector('#nmName'); return !!(n && n.offsetParent && n.textContent.trim()); })); i++) await p.waitForTimeout(100);
            await p.waitForTimeout(400);
            const nt = await p.evaluate(() => { const r = document.querySelector('#nm'); return r ? [...r.querySelectorAll('*')].filter((e) => e.children.length === 0 && e.offsetParent !== null).map((e) => e.textContent.trim()).filter((t) => /[A-Za-z]{2}/.test(t)) : []; });
            const nb = nt.filter((t) => { const w = english(t); return w.length >= 2 || (w.length && t.split(/\s+/).length <= 3); });
            ok(nt.length && !nb.length, `${tag}: night mode in English: ${nb.slice(0, 6).join(' | ')}`);
          }
        }
        await p.close();
      }
      await ctx.close();
    }
  }
  await browser.close();
  srv.kill();
  console.log(`espanol: ${checks - fails}/${checks} checks passed`);
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
