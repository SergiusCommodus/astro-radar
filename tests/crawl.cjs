// Crawl every page of a site as a visitor sees it (Phase 17 A1): node tests/crawl.cjs <base url> [--sample N] [--es]
// For each page in sitemap.xml, at 390 and 1440 wide: console errors and page errors, failed requests, broken images, sideways scroll,
// elements that stick out past the right edge, headings whose last line is one short word (orphan), text blocks with no words,
// links to pages or anchors that are not there (checked once per URL), and on /es/ pages visible English left over from a short list of
// common words. Prints one line per problem and a summary; exit 1 when any.
//   --sample N   every Nth page only (a quick pass)      --only <text>   pages whose address contains the text
//   --widths 390,1440                                    --live  count requests to other hosts as problems too
'use strict';
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const args = process.argv.slice(2);
const BASE = (args[0] || 'http://127.0.0.1:8000').replace(/\/$/, '');
const opt = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : (args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : true); };
const SAMPLE = Number(opt('sample', 1)) || 1, ONLY = opt('only', ''), WIDTHS = String(opt('widths', '390,1440')).split(',').map(Number);
const problems = [];
const bad = (page, w, msg) => { problems.push({ page, w, msg }); console.log('  PROBLEM', w, page, msg); };
const linkSeen = new Map();

async function checkLink(ctx, from, href) {
  let u;
  try { u = new URL(href, BASE + from); } catch (e) { return; }
  if (u.origin !== BASE) return;
  const key = u.pathname + u.search;
  let res = linkSeen.get(key);
  if (!res) {
    try {
      let r = await ctx.request.get(u.origin + u.pathname + u.search, { maxRedirects: 5, timeout: 15000 });
      // a host's passing 5xx (GitHub Pages answered 503 once for a file that is there, Phase 18 A1) is asked once more
      if (r.status() >= 500) { await new Promise((ok) => setTimeout(ok, 2000)); r = await ctx.request.get(u.origin + u.pathname + u.search, { maxRedirects: 5, timeout: 15000 }); }
      const ct = r.headers()['content-type'] || '';
      res = { status: r.status(), ids: /html/.test(ct) ? new Set([...(await r.text()).matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])) : null };
    } catch (e) { res = { status: 0, ids: null }; }
    linkSeen.set(key, res);
  }
  if (res.status !== 200) bad(from, 0, 'link to ' + u.pathname + ' answers ' + res.status);
  else if (u.hash && u.hash.length > 1 && res.ids && !res.ids.has(decodeURIComponent(u.hash.slice(1)))) bad(from, 0, 'link to anchor ' + u.pathname + u.hash + ' has no such id');
}

(async () => {
  const browser = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined });
  const probe = await browser.newContext();
  const sm = await (await probe.request.get(BASE + '/sitemap.xml')).text();
  let pages = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => new URL(m[1]).pathname);
  pages = [...new Set(pages)].filter((p) => !ONLY || p.includes(ONLY));
  if (SAMPLE > 1) pages = pages.filter((_, i) => i % SAMPLE === 0);
  console.log('crawling', pages.length, 'pages at', WIDTHS.join(', '), 'on', BASE);
  let n = 0;
  for (const w of WIDTHS) {
    const ctx = await browser.newContext({ viewport: { width: w, height: w < 700 ? 844 : 900 }, isMobile: w < 700, hasTouch: w < 700, deviceScaleFactor: 1, serviceWorkers: 'block' });
    for (const path of pages) {
      n++;
      const p = await ctx.newPage();
      const errs = [], fails = [];
      p.on('pageerror', (e) => errs.push('page error: ' + String(e).slice(0, 160)));
      p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push('console: ' + m.text().slice(0, 160)); });
      p.on('requestfailed', (r) => { const u = r.url(); if (!/analytics|google-analytics/.test(u)) fails.push(r.failure() && r.failure().errorText + ' ' + u.slice(0, 120)); });
      p.on('response', (r) => { if (r.status() >= 400 && r.url().startsWith(BASE)) fails.push(r.status() + ' ' + r.url().slice(0, 120)); });
      try {
        const r = await p.goto(BASE + path, { waitUntil: 'load', timeout: 30000 });
        if (!r || r.status() !== 200) bad(path, w, 'page answers ' + (r && r.status()));
        await p.waitForTimeout(700);
        const info = await p.evaluate(() => {
          const out = { over: 0, wide: [], imgs: [], empty: [], orphan: [], links: [], lang: document.documentElement.lang, text: '' };
          const vw = document.documentElement.clientWidth;
          out.over = document.documentElement.scrollWidth - vw;
          for (const el of document.querySelectorAll('body *')) {
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden' || el.closest('[hidden],details:not([open]) > :not(summary),dialog:not([open])')) continue;
            const b = el.getBoundingClientRect();
            if (b.width === 0 || b.height === 0) continue;
            if (b.right > vw + 2 && !el.closest('.scroll,.strip,[data-scroll],svg,canvas,table,pre,.tabbar,.sr-only,[style*="overflow"]') && cs.position !== 'fixed' && cs.position !== 'absolute') {
              let anc = el.parentElement, clipped = false;
              while (anc && anc !== document.body) { const o = getComputedStyle(anc).overflowX; if (o !== 'visible') { clipped = true; break; } anc = anc.parentElement; }
              if (!clipped && out.wide.length < 4) out.wide.push(el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '') + ' right ' + Math.round(b.right) + ' of ' + vw);
            }
          }
          for (const im of document.images) if (im.complete && im.naturalWidth === 0 && im.currentSrc) out.imgs.push(im.currentSrc.slice(0, 100));
          for (const h of document.querySelectorAll('h1,h2')) {
            const t = (h.textContent || '').trim();
            if (!t) { out.empty.push(h.tagName + ' empty'); continue; }
            const r = document.createRange(); r.selectNodeContents(h);
            const rects = [...r.getClientRects()]; const lines = new Set(rects.map((q) => Math.round(q.top)));
            const words = t.split(/\s+/);
            if (lines.size >= 2 && words.length >= 4) {
              const last = rects[rects.length - 1]; const first = rects[0];
              if (last && last.width < 0.18 * Math.max(...rects.map((q) => q.width)) && words[words.length - 1].length <= 7 && h.getBoundingClientRect().width > 200) out.orphan.push(t.slice(0, 70));
            }
          }
          for (const sel of ['main p', 'main li', 'main dd', 'main td']) for (const e of document.querySelectorAll(sel)) {
            if (!e.children.length && !(e.textContent || '').trim() && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0 && !e.id && !e.closest('[aria-live],[hidden]')) { out.empty.push(sel + ' with no words'); break; }
          }
          out.links = [...new Set([...document.querySelectorAll('a[href]')].map((a) => a.getAttribute('href')).filter((h) => h && !/^(mailto:|tel:|javascript:|#$)/.test(h)))];
          const mainEl = (document.querySelector('main') || document.body).cloneNode(true);
          mainEl.querySelectorAll('[lang="en"],script,style,svg,time,a[href^="http"]').forEach((e) => e.remove());
          out.text = mainEl.textContent.split(/\n+/).join('\n');
          return out;
        });
        if (info.over > 1) bad(path, w, 'sideways scroll by ' + info.over + ' px');
        for (const x of info.wide) bad(path, w, 'sticks out: ' + x);
        for (const x of info.imgs) bad(path, w, 'broken image ' + x);
        for (const x of info.empty) bad(path, w, x);
        for (const x of info.orphan) bad(path, w, 'heading ends on a lone short word: ' + x);
        for (const e of errs) bad(path, w, e);
        for (const f of fails) bad(path, w, 'request failed: ' + f);
        if (info.lang === 'es' && w === WIDTHS[0]) {
          const eng = (info.text.match(/\b(the|and|with|your|from|Get alerts|Learn more|Read more|Click here)\b/g) || []);
          const lines = info.text.split('\n').filter((l) => /\b(the|your|with|and|from)\b/.test(l) && !/[áéíóúñ¿¡]/.test(l) && l.split(' ').length > 3).slice(0, 2);
          if (lines.length && !/\/es\/(news|launch|sky|archive)\//.test(path)) bad(path, w, 'English left on a Spanish page: ' + lines.map((l) => l.slice(0, 60)).join(' | '));
        }
        if (w === WIDTHS[0]) for (const h of info.links) await checkLink(ctx, path, h);
      } catch (e) { bad(path, w, 'crawl error ' + String(e).slice(0, 140)); }
      await p.close();
      if (n % 100 === 0) console.log('...', n, 'of', pages.length * WIDTHS.length);
    }
    await ctx.close();
  }
  await browser.close();
  const kinds = {};
  for (const x of problems) { const k = x.msg.replace(/[0-9]+/g, 'N').replace(/ [^ ]*\/[^ ]*/g, ' …').slice(0, 50); kinds[k] = (kinds[k] || 0) + 1; }
  console.log('\n' + problems.length + ' problems on', new Set(problems.map((x) => x.page)).size, 'pages');
  for (const [k, v] of Object.entries(kinds).sort((a, b) => b[1] - a[1]).slice(0, 25)) console.log('  ', v, k);
  process.exit(problems.length ? 1 : 0);
})();
