// Launch alerts in a real browser, against the real Worker code (tests/alerts_worker.mjs): node tests/alerts.cjs
// Needs a build with alerts on, pointed at the mock:  ALERTS=on ALERTS_URL=http://127.0.0.1:8303 python3 build.py
// Chromium as an Android phone (390 by 844):
//   the bell on a launch page, a pad page, a provider page and the main page's hero; the sheet (follow, alerts, how), 44 px targets
//   Turn on notifications: the permission asked on the tap, the subscription stored by the Worker, the bell says Alerts on
//   a scrub: the Worker sends at once; the message, decrypted with the browser's keys, is delivered to the service worker (CDP), which
//     shows it with the launch page as its target
//   Go outside: offered only with a saved ZIP
//   Your alerts: Turn off all alerts deletes the record
//   email: Email me, the confirmation (a GET shows a button, the POST confirms), an alert with one click unsubscribe, unsubscribe deletes
// WebKit as an iPhone 13 (BROWSERS=webkit or chromium,webkit): in Safari the sheet explains Add to Home Screen and asks nothing.
// SHOTS=<folder> saves a screenshot of each step. No page errors or policy violations anywhere.
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { free, up } = require('./port.cjs');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist');
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const PORT = Number(process.env.PORT) || free(), MOCK = 8303, BASE = 'http://127.0.0.1:' + PORT, API = 'http://127.0.0.1:' + MOCK;
const SHOTS = process.env.SHOTS || '';
const BROWSERS = (process.env.BROWSERS || 'chromium').split(',');
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } else if (process.env.VERBOSE) console.log('  ok', m); };
const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
const has = (p) => fs.existsSync(path.join(DIST, p));
const up1 = feed.launches.find((l) => l.st !== 'flight' && Date.parse(l.utc) > Date.now() + 3 * 3600000 && has('launch/' + l.id + '/index.html')
  && /al-bell/.test(fs.readFileSync(path.join(DIST, 'launch', l.id, 'index.html'), 'utf8')));
const shot = async (p, name) => { if (SHOTS) { fs.mkdirSync(SHOTS, { recursive: true }); await p.screenshot({ path: path.join(SHOTS, name + '.png'), caret: 'initial' }); } };  // caret 'hide' injects a <style>, which the pages' policy refuses (WebKit reports it)
const j = (u, o) => fetch(API + u, o).then((r) => r.json());
// poll in the page (waitForFunction evaluates a string, which the pages' policy refuses)
async function until(page, fn, arg, ms = 8000) {
  for (const t = Date.now(); Date.now() - t < ms; await new Promise((r) => setTimeout(r, 100))) {
    const v = await page.evaluate(fn, arg).catch(() => null);
    if (v) return v;
  }
  return null;
}

async function decrypt(b64, keys) {
  const { decrypt: dec } = await import('../worker/src/push.js');
  return dec(new Uint8Array(Buffer.from(b64, 'base64')), keys.keys, keys.auth);
}

async function context(b, kind, keys) {
  const opts = kind === 'webkit' ? { ...pw.devices['iPhone 13'] } : { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true };
  const ctx = await b.newContext(opts);
  await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
  if (kind === 'chromium' && keys) await ctx.grantPermissions(['notifications'], { origin: BASE });
  // headless Chromium has no push service: subscribe answers as a browser would, with keys the test holds (so it can read what arrives)
  if (keys) {
    await ctx.addInitScript(({ sub }) => {
      if (!window.PushManager) return;
      const fake = { endpoint: sub.endpoint, toJSON: () => sub, unsubscribe: () => Promise.resolve(true), getKey: () => null };
      let have = null;
      PushManager.prototype.subscribe = function () { have = fake; return Promise.resolve(fake); };
      PushManager.prototype.getSubscription = function () { return Promise.resolve(have); };
    }, { sub: keys.sub });
  }
  return ctx;
}

function watch(page, errs) {
  page.on('pageerror', (e) => errs.push(e.message));
  page.on('console', (m) => { if (process.env.VERBOSE && m.type() === 'error') console.log('  console:', m.text().slice(0, 200), m.location && JSON.stringify(m.location())); if (m.type() === 'error' && !/Failed to load resource|ERR_FAILED|net::|status of 404/.test(m.text())) errs.push(m.text()); });
}

async function chromium(b) {
  console.log('Chromium, Android phone 390 by 844');
  const bk = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const auth = crypto.getRandomValues(new Uint8Array(16));
  const b64 = (u) => Buffer.from(u).toString('base64url');
  const keys = { keys: bk, auth, sub: { endpoint: 'https://push.test/browser-1', expirationTime: null, keys: { p256dh: b64(new Uint8Array(await crypto.subtle.exportKey('raw', bk.publicKey))), auth: b64(auth) } } };
  const ctx = await context(b, 'chromium', keys);
  const page = await ctx.newPage(), errs = [];
  watch(page, errs);
  // a saved ZIP, so Go outside is offered
  await page.addInitScript(() => { try { if (!sessionStorage.getItem('z0')) { sessionStorage.setItem('z0', '1'); localStorage.setItem('radar.zip', '"33196"'); localStorage.setItem('radar.zipinfo', JSON.stringify({ zip: '33196', lat: 25.6615, lon: -80.441, city: 'Miami', short: 'Miami', st: 'FL' })); } } catch (e) {} });
  await page.goto(BASE + '/launch/' + up1.id + '/');
  const bell = page.locator('.al-bell').first();
  ok(await bell.isVisible(), 'the bell is on the launch page');
  ok((await bell.textContent()).trim() === 'Get alerts', 'it says Get alerts');
  const bb = await bell.boundingBox();
  ok(bb && bb.height >= 44, 'the bell is 44 px tall (' + (bb && bb.height) + ')');
  await bell.scrollIntoViewIfNeeded();
  await shot(page, '01-launch-page-bell');
  await bell.click();
  const dlg = page.locator('dialog.al-dlg');
  await dlg.waitFor();
  ok(await dlg.locator('input[name=l]').isChecked(), 'This launch is ticked');
  ok(!(await dlg.locator('input[name=p]').isChecked()) && !(await dlg.locator('input[name=v]').isChecked()), 'the pad and provider are offered, not ticked');
  ok(await dlg.locator('input[name=mute]').count() === 1, 'Mute Starlink is offered');
  ok(!(await dlg.locator('input[name=t-go]').isDisabled()), 'Go outside is offered with a saved ZIP');
  ok(!(await dlg.locator('input[name=t-go]').isChecked()), 'and off by default');
  const on = async (n) => dlg.locator('input[name=t-' + n + ']').isChecked();
  ok((await on('h1')) && (await on('m10')) && (await on('move')) && !(await on('d1')) && !(await on('lift')), 'by default: 1 hour, 10 minutes, scrub or slip or hold; not a day before or liftoff');
  ok(await dlg.locator('input[name=scope][value=sky]').isChecked() && !(await dlg.locator('input[name=scope][value=all]').isChecked()), 'and only launches I may see from my ZIP');
  for (const el of await dlg.locator('button, label.al-c, input[type=email]').all()) {
    const r = await el.boundingBox();
    if (r && r.height < 44) ok(false, '44 px: ' + (await el.textContent()) + ' is ' + r.height);
  }
  const w = await page.evaluate(() => document.querySelector('dialog').getBoundingClientRect().width);
  ok(w <= 390 - 32 + 1, 'the sheet fits the phone (' + w + ')');
  await shot(page, '02-sheet');
  const onBtn = dlg.locator('button', { hasText: 'Turn on notifications' });
  ok(await onBtn.isEnabled(), 'Turn on notifications can be pressed (permission ' + (await page.evaluate(() => Notification.permission)) + ')');
  await onBtn.click({ timeout: 5000 });
  await page.locator('.al-msg', { hasText: 'Alerts are on' }).waitFor({ timeout: 8000 }).catch(() => {});
  ok(/Alerts are on/.test(await page.locator('.al-msg').textContent()), 'Turn on notifications works');
  await shot(page, '03-notifications-on');
  let st = await j('/__test/state');
  ok(st.subs.length === 1 && st.subs[0].via === 'push' && st.subs[0].follows.l[0] === up1.id, 'the Worker keeps the subscription with this launch');
  ok(st.subs[0].zip && st.subs[0].zip.zip === '33196', 'and the ZIP, for Go outside');
  const kept = await page.evaluate(() => JSON.parse(localStorage.getItem('radar.alerts')));
  ok(kept && /^[\w-]+\.[\w-]+$/.test(kept.t) && kept.f.l[0] === up1.id, 'this browser keeps radar.alerts');
  await page.locator('.al-x').click();
  ok((await bell.textContent()).trim() === 'Alerts on', 'the bell says Alerts on');

  // a scrub: two copies of the feed; the Worker sends in the same call
  const L1 = { ...up1, st: 'go', utc: new Date(Date.now() + 3 * 3600000).toISOString().replace(/\.\d+Z/, 'Z') };
  await j('/__test/feed', { method: 'POST', body: JSON.stringify({ feed: { generated: new Date().toISOString(), launches: [L1], recent: [] } }) });
  const t0 = Date.now();
  const L2 = { ...L1, utc: new Date(Date.parse(L1.utc) + 86400000).toISOString().replace(/\.\d+Z/, 'Z') };
  await j('/__test/feed', { method: 'POST', body: JSON.stringify({ feed: { generated: new Date().toISOString(), launches: [L2], recent: [] } }) });
  const out = await j('/__test/out');
  ok(out.pushes.length === 1, 'one push for the scrub (' + out.pushes.length + ')');
  ok(out.pushes[0] && out.pushes[0].at - t0 < 120000, 'sent within 2 minutes of the Worker seeing it (' + (out.pushes[0] && out.pushes[0].at - t0) + ' ms)');
  const msg = JSON.parse(await decrypt(out.pushes[0].body, keys));
  ok(msg.web_push === 8030 && /scrubbed$/.test(msg.notification.title), 'the browser reads a Declarative Web Push message: ' + msg.notification.title);
  ok(msg.notification.navigate === 'https://astroradar.io/launch/' + up1.id + '/', 'it opens the launch page');
  // deliver it to the service worker as Chrome's push service would
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('ServiceWorker.enable');
  const reg = await new Promise((r) => { cdp.on('ServiceWorker.workerRegistrationUpdated', (e) => { const x = e.registrations.find((y) => y.scopeURL === BASE + '/'); if (x) r(x); }); setTimeout(() => r(null), 5000); });
  ok(!!reg, 'the service worker is registered');
  if (reg) {
    await cdp.send('ServiceWorker.deliverPushMessage', { origin: BASE, registrationId: reg.registrationId, data: JSON.stringify(msg) });
    const shown = (await until(page, () => navigator.serviceWorker.ready.then((r) => r.getNotifications()).then((n) => n.length && n.map((x) => ({ t: x.title, b: x.body, d: x.data }))))) || [];
    ok(shown.length === 1 && shown[0].t === msg.notification.title && shown[0].d.url === msg.notification.navigate, 'the service worker shows it, with the launch page to open');
    fs.writeFileSync(path.join(SHOTS || require('os').tmpdir(), 'notification.json'), JSON.stringify(shown, null, 2));
  }

  // pad and provider pages: their own bells
  const padPage = fs.readdirSync(path.join(DIST, 'pad')).find((d) => /al-bell/.test(fs.readFileSync(path.join(DIST, 'pad', d, 'index.html'), 'utf8')));
  await page.goto(BASE + '/pad/' + padPage + '/');
  await page.locator('.al-bell').first().click();
  ok(await page.locator('dialog input[name=p]').isChecked() && await page.locator('dialog input[name=l]').count() === 0, 'a pad page follows the pad');
  ok(/Your alerts/.test(await page.locator('#alH').textContent()), 'and knows this browser already has alerts');
  await shot(page, '04-pad-page-sheet');
  await page.locator('.al-x').click();
  await page.goto(BASE + '/provider/spacex/');
  await page.locator('.al-bell').first().click();
  ok(await page.locator('dialog input[name=v]').isChecked(), 'a provider page follows the provider');
  await page.locator('dialog input[name=mute]').check();
  await page.locator('dialog button', { hasText: 'Save' }).click();
  await page.locator('.al-msg', { hasText: 'Saved' }).waitFor({ timeout: 8000 }).catch(() => {});
  st = await j('/__test/state');
  ok(st.subs.length === 1 && st.subs[0].follows.v.includes('spacex') && st.subs[0].follows.l.includes(up1.id) && st.subs[0].mute === true, 'Save adds SpaceX, keeps the launch, mutes Starlink');
  await shot(page, '05-provider-saved');
  // Phase 16 A3: more choices (a region, crewed only, quiet hours) and Send a test
  await page.locator('dialog .al-more summary').click();
  await page.locator('dialog input[name=r-fl]').check();
  await page.locator('dialog input[name=crew]').check();
  await page.locator('dialog select[name=qf]').selectOption('22');
  await page.locator('dialog select[name=qt]').selectOption('7');
  await page.locator('dialog button', { hasText: 'Save' }).click();
  await page.locator('.al-msg', { hasText: 'Saved' }).waitFor({ timeout: 8000 }).catch(() => {});
  st = await j('/__test/state');
  ok(st.subs[0].follows.r && st.subs[0].follows.r.includes('fl') && st.subs[0].crew === true && st.subs[0].qh && st.subs[0].qh.from === 22 && st.subs[0].qh.to === 7, 'a region, crewed only and quiet hours are kept by the Worker');
  const kept2 = await page.evaluate(() => JSON.parse(localStorage.getItem('radar.alerts')));
  ok(kept2.f.r.includes('fl') && kept2.crew === true && kept2.qh.from === 22, 'and by this browser');
  await page.locator('dialog button', { hasText: 'Send a test' }).click();
  await page.locator('.al-msg', { hasText: 'test is on its way' }).waitFor({ timeout: 8000 }).catch(() => {});
  ok(/test is on its way/.test(await page.locator('.al-msg').textContent()), 'Send a test says it is on its way');
  for (const b of await page.locator('dialog button, dialog summary, dialog select').all()) {
    const r = await b.boundingBox(); if (r && r.height < 44 && await b.isVisible()) ok(false, '44 px: ' + (await b.textContent()) + ' is ' + r.height);
  }
  await page.locator('dialog button', { hasText: 'Turn off all alerts' }).click();
  await page.locator('.al-msg', { hasText: 'All alerts are off' }).waitFor({ timeout: 8000 }).catch(() => {});
  st = await j('/__test/state');
  ok(st.subs.length === 0 && !st.keys.some((k) => /^(sub|ep):/.test(k)), 'Turn off all alerts deletes the record');
  ok(await page.evaluate(() => localStorage.getItem('radar.alerts')) === null, 'and this browser forgets it');
  await shot(page, '06-turned-off');
  await page.locator('.al-x').click();

  // main page: the hero's bell
  // the mock's times are relative to its build, so the first launch may be in flight (no bell then): pick one still to come
  await page.goto(BASE + '/?launch=' + encodeURIComponent(up1.id));
  await until(page, () => window.__ok, null, 15000);
  const hb = page.locator('#heroBell');
  ok(await hb.isVisible() && (await hb.getAttribute('data-al-l')) === up1.id, 'the hero has a bell for the launch on show');
  const fl = feed.launches.find((l) => l.st === 'flight');
  if (fl) {
    await page.goto(BASE + '/?launch=' + encodeURIComponent(fl.id));
    await until(page, () => window.__ok, null, 15000);
    ok(await hb.isHidden(), 'and none for a launch in flight');
  }

  // email, with no ZIP saved: Go outside is not offered
  await page.evaluate(() => { localStorage.removeItem('radar.zip'); localStorage.removeItem('radar.zipinfo'); });
  await page.goto(BASE + '/launch/' + up1.id + '/');
  await page.locator('.al-bell').first().click();
  ok(await page.locator('dialog input[name=t-go]').isDisabled(), 'no ZIP: Go outside is not offered');
  await page.locator('#alEm').fill('fan@example.com');
  await page.locator('dialog button', { hasText: 'Email me' }).click();
  await page.locator('.al-msg', { hasText: 'Check your inbox' }).waitFor({ timeout: 8000 }).catch(() => {});
  ok(/Check your inbox/.test(await page.locator('.al-msg').textContent()), 'Email me asks to confirm');
  await shot(page, '07-email-sent');
  let mails = (await j('/__test/out')).mails;
  const conf = mails.length && /(http:\/\/127\.0\.0\.1:\d+\/alerts\/confirm\?i=[\w-]+&t=[\w-]+)/.exec(mails[mails.length - 1].text);
  ok(!!conf, 'a confirmation email with its link');
  st = await j('/__test/state');
  ok(st.subs.length === 0, 'nothing followed before it is confirmed');
  await page.goto(conf[1]);
  await shot(page, '08-confirm-page');
  st = await j('/__test/state');
  ok(st.subs.length === 0, 'opening the link (as a mail scanner would) confirms nothing');
  await page.locator('button', { hasText: 'Confirm' }).click();
  await page.locator('h1', { hasText: 'You are in' }).waitFor();
  await shot(page, '09-confirmed');
  st = await j('/__test/state');
  ok(st.subs.length === 1 && st.subs[0].via === 'email' && st.subs[0].email === 'fan@example.com' && !st.subs[0].zip, 'confirmed: the address follows the launch, with no ZIP');
  // an hour before liftoff (a default): the reminder by email, with one click unsubscribe
  const L3 = { ...up1, st: 'go', utc: new Date(Date.now() + 55 * 60000).toISOString().replace(/\.\d+Z/, 'Z') };
  await j('/__test/feed', { method: 'POST', body: JSON.stringify({ feed: { generated: new Date().toISOString(), launches: [L3], recent: [] } }) });
  mails = (await j('/__test/out')).mails;
  const rem = mails.find((x) => /liftoff in 1 hour/.test(x.subject)) || mails[mails.length - 1];
  ok(/liftoff in 1 hour/.test(rem.subject) && rem.headers['List-Unsubscribe-Post'] === 'List-Unsubscribe=One-Click', 'the reminder email has one click unsubscribe: ' + rem.subject);
  fs.writeFileSync(path.join(SHOTS || require('os').tmpdir(), 'email.json'), JSON.stringify(rem, null, 2));
  const off = /^<(.+)>$/.exec(rem.headers['List-Unsubscribe'])[1];
  await page.goto(off);
  await shot(page, '10-unsubscribe-page');
  ok((await j('/__test/state')).subs.length === 1, 'opening the unsubscribe link changes nothing by itself');
  await page.locator('button', { hasText: 'Unsubscribe' }).click();
  await page.locator('h1', { hasText: 'You are unsubscribed' }).waitFor();
  await shot(page, '11-unsubscribed');
  st = await j('/__test/state');
  ok(st.subs.length === 0 && !st.keys.some((k) => /^(sub|em|pend):/.test(k)), 'one click on Unsubscribe deletes the address and its settings');
  ok(errs.length === 0, 'no page errors or policy violations: ' + errs.join(' | '));
  await ctx.close();

  // a visitor who blocked notifications: the button is off and the sheet says why, and email is still offered
  const bctx = await context(b, 'chromium');
  await bctx.addInitScript(() => { if (window.Notification) Object.defineProperty(Notification, 'permission', { configurable: true, get: () => 'denied' }); });
  const bp = await bctx.newPage(), berrs = [];
  watch(bp, berrs);
  await bp.goto(BASE + '/launch/' + up1.id + '/');
  await bp.locator('.al-bell').first().click();
  const bd = bp.locator('dialog.al-dlg');
  await bd.waitFor();
  ok(await bd.locator('button', { hasText: 'Turn on notifications' }).isDisabled(), 'blocked: Turn on notifications is off');
  ok(await bd.locator('.al-note', { hasText: 'Notifications are blocked for this site in your browser settings.' }).isVisible(), 'and the sheet says notifications are blocked');
  ok(await bd.locator('input[type=email]').isVisible(), 'and email is still offered');
  ok(berrs.length === 0, 'no page errors when blocked: ' + berrs.join(' | '));
  await bctx.close();
}

async function webkit(b) {
  console.log('WebKit, iPhone 13 (Safari, not on the Home Screen)');
  const ctx = await context(b, 'webkit');
  const page = await ctx.newPage(), errs = [];
  watch(page, errs);
  await page.goto(BASE + '/launch/' + up1.id + '/');
  const bell = page.locator('.al-bell').first();
  ok(await bell.isVisible(), 'the bell is on the launch page');
  await bell.click();
  await page.locator('dialog.al-dlg').waitFor();
  ok(await page.locator('dialog .al-steps li').count() === 3, 'Add to Home Screen, in three steps');
  ok(await page.locator('dialog button', { hasText: 'Turn on notifications' }).count() === 0, 'and no permission asked in Safari');
  ok(await page.locator('#alEm').isVisible(), 'email is offered');
  ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
  await shot(page, 'ios-01-add-to-home-screen');  // after the check: Playwright's WebKit screenshot adds a style the page's policy refuses
  await page.locator('.al-x').click();
  await ctx.close();
}

// every way this run can end prints one result line and a non zero exit unless every check passed: a thrown error, an unhandled
// rejection, a browser that crashed or closed, a server that died, or Node leaving with nothing left to do before the summary
let done = false, step = 'start';
function end(why) {
  if (done) return;
  done = true;
  if (why) { checks++; fails++; console.log('  FAIL ended early during ' + step + ': ' + why); }
  console.log(`${checks - fails}/${checks} checks passed` + (why ? ' (ended early)' : ''));
  process.exitCode = fails || !checks ? 1 : 0;
}
const err = (e) => (e && (e.stack || e.message)) || String(e);
process.on('unhandledRejection', (e) => { end('unhandled rejection: ' + err(e)); process.exit(); });
process.on('uncaughtException', (e) => { end('uncaught exception: ' + err(e)); process.exit(); });
const kids = [];  // the page server and the mock Worker: killed on every way out, or a leftover mock would hold port 8303 for the next run
process.on('exit', () => { end('the process ended before the summary'); for (const k of kids) try { k.kill(); } catch (e) {} });
const knock = (port) => new Promise((r) => { const s = require('net').connect(port, '127.0.0.1', () => { s.end(); r(true); }); s.on('error', () => r(false)); });

(async () => {
  if (!up1) { end('build with alerts on first (ALERTS=on ALERTS_URL=' + API + ' python3 build.py), with a feed'); return; }
  // the build bakes the mock Worker's port in, so it is fixed: another run holding it would answer this run's calls
  step = 'the mock Worker';
  if (await knock(MOCK)) { end('port ' + MOCK + ' is already in use (another alerts test running?)'); return; }
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  const mock = spawn(process.execPath, [path.join(__dirname, 'alerts_worker.mjs'), String(MOCK)], { stdio: ['ignore', 'inherit', 'inherit'] });
  kids.push(server, mock);
  let closing = false;
  const died = (name) => (code, sig) => { if (!closing) { end(name + ' stopped (' + (sig || code) + ')'); process.exit(); } };
  server.on('exit', died('the page server')); mock.on('exit', died('the mock Worker'));
  try {
    step = 'starting the servers';
    await up(PORT); await up(MOCK);
    for (const kind of BROWSERS) {
      const b = await pw[kind].launch(kind !== 'chromium' ? {} : process.env.CHROME ? { executablePath: process.env.CHROME }
        // the full browser in its new headless mode: Playwright's headless shell answers Notification.permission 'denied' after the grant
        // and cannot show a notification from the service worker, so the push half of this test needs a real Chromium
        : { channel: 'chromium' });
      let ours = false;
      b.on('disconnected', () => { if (!ours) { end(kind + ' crashed or closed'); process.exit(); } });
      step = kind;
      try { await (kind === 'webkit' ? webkit(b) : chromium(b)); } finally { ours = true; await b.close(); }
    }
    step = 'the summary';
  } finally { closing = true; server.kill(); mock.kill(); }
  end();
  process.exit();
})().catch((e) => { end(err(e)); process.exit(); });
