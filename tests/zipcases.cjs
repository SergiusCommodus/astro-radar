// ZIP and Look Up edge cases (Phase 17 A3): node tests/zipcases.cjs
// 1. The ways people type a ZIP: 33196, " 33196 ", 33196-1234, 33196 1234, a leading zero (02134), too short, letters. Both boxes (the main
//    page's and a launch page's) accept the first five and say plainly what is wrong with the rest.
// 2. Far away and odd places (Hawaii, Alaska, Guam, Puerto Rico, an APO, a ZIP that is not in the table): every launch page's verdict is
//    one of the five levels or a plain "not in our table", never says "never" or "too far to see" (only Below horizon may say it will not
//    rise), and has no NaN or undefined. The model's numbers are not touched; this only reads its words.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up, ready } = require('./port.cjs');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist');
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const PORT = Number(process.env.PORT) || free(), BASE = 'http://127.0.0.1:' + PORT;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };

const FORMS = [['33196', '33196'], [' 33196 ', '33196'], ['33196-1234', '33196'], ['33196 1234', '33196'], ['02134', '02134']];
const BADFORMS = ['3319', 'abcde', '12', ''];   // (the boxes keep only digits, so 331 96 and 33196-12 are read as 33196, a mistake that harms nothing)
const FAR = { Hawaii: '96813', Alaska: '99501', Guam: '96910', PuertoRico: '00901', APO: '09012', Missing: '00000', Missing2: '99999', Boston: '02134', Miami: '33196', Seattle: '98101' };
const LEVELS = /\b(Yes|Likely|Maybe|Unlikely|Below horizon)\b/;
const FORBIDDEN = /\bnever\b|too far to see|cannot be seen|impossible|\bNaN\b|\bundefined\b|\bnull\b/i;

(async () => {
  const srv = spawn(PY, [path.join(ROOT, 'tests/serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await up(PORT);
  const browser = await pw.chromium.launch({ executablePath: process.env.CHROME || undefined });
  const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
  const launches = feed.launches.filter((l) => l.st !== 'flight' && fs.existsSync(path.join(DIST, 'launch', l.id, 'index.html'))
    && fs.readFileSync(path.join(DIST, 'launch', l.id, 'index.html'), 'utf8').includes('id="luForm"'));
  const report = {};
  try {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());     // no weather, no outside host: clouds are not counted, and the page says so
    const errs = [];
    await ctx.addInitScript(() => { if (!sessionStorage.getItem('__c')) { localStorage.clear(); sessionStorage.setItem('__c', '1'); } });   // each tab starts with no saved ZIP
    // 1a. the main page's box
    for (const [typed, want] of FORMS.concat(BADFORMS.map((b) => [b, null]))) {
      const p = await ctx.newPage();
      p.on('pageerror', (e) => errs.push(String(e)));
      await p.goto(BASE + '/', { waitUntil: 'load' }); await ready(p);
      await p.focus('#zipInput');
      await p.keyboard.insertText(typed);          // a paste: the browser cuts it to maxlength first (a fill would skip that)
      await p.press('#zipInput', 'Enter');
      await p.waitForTimeout(900);
      const got = await p.evaluate(() => ({ z: localStorage.getItem('radar.zip'), err: document.getElementById('zipErr').textContent }));
      if (want) ok(got.z === JSON.stringify(want), `main box "${typed}" should save ${want}, saved ${got.z} (${got.err})`);
      else ok(!got.z && /5 digit|could not find/i.test(got.err), `main box "${typed}" should say what is wrong, said "${got.err}", saved ${got.z}`);
      ok(!/never/i.test(got.err), `main box "${typed}" wording "${got.err}"`);
      await p.close();
    }
    // 1b. a launch page's box
    const first = launches[0];
    for (const [typed, want] of FORMS.concat(BADFORMS.map((b) => [b, null]))) {
      const p = await ctx.newPage();
      p.on('pageerror', (e) => errs.push(String(e)));
      await p.goto(BASE + '/launch/' + first.id + '/', { waitUntil: 'load' }); await p.waitForTimeout(500);
      await p.focus('#luZip');
      await p.keyboard.insertText(typed);
      await p.press('#luZip', 'Enter');
      await p.waitForTimeout(1200);
      const got = await p.evaluate(() => ({ z: localStorage.getItem('radar.zip'), out: document.getElementById('luOut').innerText }));
      if (want) ok(got.z === JSON.stringify(want) && LEVELS.test(got.out), `launch box "${typed}" should save ${want} and give a verdict, saved ${got.z}: ${got.out.slice(0, 80)}`);
      else ok(!got.z && /five digit|not in our table/i.test(got.out), `launch box "${typed}" should say what is wrong, said "${got.out.slice(0, 80)}", saved ${got.z}`);
      await p.close();
    }
    // 2. far and odd places, every launch page
    for (const [name, zip] of Object.entries(FAR)) {
      report[name] = {};
      for (const l of launches) {
        const p = await ctx.newPage();
        p.on('pageerror', (e) => errs.push(name + ' ' + l.id + ': ' + String(e)));
        await p.goto(BASE + '/launch/' + l.id + '/', { waitUntil: 'load' });
        await p.fill('#luZip', zip);
        await p.press('#luZip', 'Enter');
        let out = '';
        for (let i = 0; i < 60 && !LEVELS.test(out) && !/not in our table/.test(out); i++) { await p.waitForTimeout(150); out = await p.evaluate(() => document.getElementById('luOut').innerText); }
        const lv = (out.match(LEVELS) || [/not in our table/.test(out) ? 'not in table' : 'NONE'])[0];
        report[name][lv] = (report[name][lv] || 0) + 1;
        ok(lv !== 'NONE', `${name} ${zip} on ${l.id}: no verdict, no plain message: ${out.slice(0, 100)}`);
        ok(!FORBIDDEN.test(out), `${name} ${zip} on ${l.id}: wording "${(out.match(FORBIDDEN) || [])[0]}" in: ${out.slice(0, 140)}`);
        await p.close();
      }
    }
    ok(!errs.length, 'page errors: ' + errs.slice(0, 3).join(' | '));
    await ctx.close();
  } finally {
    await browser.close();
    srv.kill();
  }
  console.log('verdicts by place over', launches.length, 'launch pages:');
  for (const [k, v] of Object.entries(report)) console.log('  ', k.padEnd(11), JSON.stringify(v));
  console.log(`zipcases: ${checks - fails}/${checks} checks passed`);
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.log('zipcases crashed', e); process.exit(1); });
