// Sign in with Astro, end to end against a mock Astro OpenID Connect provider (tests/mock_astro_oidc.mjs): node tests/signin_astro.cjs
// Build first with sign in on, in Astro mode, pointed at the mock:
//   AUTH=on AUTH_MODE=astro AUTH_ISSUER=http://127.0.0.1:8304 AUTH_CLIENT_ID=astro-radar python3 build.py
// It serves dist/ (tests/serve.py) and the mock, then checks at 390 and 1440:
//  - signed out: the Sign in link, nothing sent to Astro, no supabase.js, no password box or Google button on /signin/
//  - the happy path: authorization code with PKCE S256, the registered return address, scopes openid profile astro.plus, no client secret in
//    the token request, the name in the header, only name, plus, age, at and exp kept, the flow keys gone, ?next= back where you were
//  - every way the answer can be wrong is refused and shows no name: a wrong state, a wrong nonce, a signature by another key, an expired
//    token, the wrong audience, the wrong issuer, a code with no sign in under way; a cancelled sign in; a person Astro has not confirmed as
//    18 or over (nothing of the account shown)
//  - Astro Plus shows in the menu; an ended session signs out by itself; Sign out removes every radar.auth key and revokes the token
//  - the Spanish twin asks for its own registered return address
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');

const DIST = path.join(__dirname, '..', 'dist');
const PORT = +(process.env.PORT || require('./port.cjs').free()), MOCK = 8304, BASE = `http://127.0.0.1:${PORT}`, AS = `http://127.0.0.1:${MOCK}`;
const PY = process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
let fails = 0, passes = 0;
const ok = (cond, msg) => { if (cond) passes++; else { fails++; console.log('FAIL ' + msg); } };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (f, ms = 8000) => { const t = Date.now(); while (Date.now() - t < ms) { try { if (await f()) return true; } catch (e) {} await wait(100); } return false; };
const log = async () => (await fetch(AS + '/__mock/log')).json();
const reset = () => fetch(AS + '/__mock/reset', { method: 'POST' });
const scenario = (mode) => fetch(AS + '/__mock/scenario', { method: 'POST', body: JSON.stringify({ mode }) });

(async () => {
  const sp = path.join(DIST, 'signin', 'index.html');
  if (!fs.existsSync(sp)) { console.log('FAIL dist/signin/ is missing: build with AUTH=on AUTH_MODE=astro AUTH_ISSUER=' + AS + ' AUTH_CLIENT_ID=astro-radar'); process.exit(1); }
  if (!fs.readFileSync(sp, 'utf8').includes('data-iss="' + AS + '"')) { console.log('FAIL dist was built for another issuer, not ' + AS); process.exit(1); }
  const server = spawn(PY, [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  const mock = spawn(process.execPath, [path.join(__dirname, 'mock_astro_oidc.mjs'), String(MOCK)], { stdio: 'ignore' });
  const kill = () => { try { server.kill(); mock.kill(); } catch (e) {} };
  process.on('exit', kill);
  await until(async () => (await fetch(BASE + '/')).ok && (await fetch(AS + '/__mock/log')).ok, 15000);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : (process.env.CHANNEL ? { channel: process.env.CHANNEL } : {}));

  async function open(w) {
    const ctx = await b.newContext({ viewport: { width: w, height: w < 500 ? 844 : 900 }, deviceScaleFactor: w < 500 ? 2 : 1, serviceWorkers: 'block' });
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1[:/]|localhost[:/])/, (r) => r.abort());
    const page = await ctx.newPage(), errs = [];
    page.on('pageerror', (e) => errs.push('pageerror ' + e.message));
    page.on('console', (m) => { if (m.type() === 'error' && !/ERR_FAILED|net::ERR|Failed to load resource/.test(m.text())) errs.push('console ' + m.text()); });
    return { ctx, page, errs };
  }
  const stored = (page) => page.evaluate(() => ({ auth: localStorage.getItem('radar.auth'), keys: Object.keys(localStorage).filter((k) => k.startsWith('radar.auth')) }));
  const signIn = async (page, next) => {
    await page.goto(BASE + '/signin/' + (next ? '?next=' + encodeURIComponent(next) : ''));
    await page.locator('#siAstro').click();
  };

  for (const W of [390, 1440]) {
    const tag = '@' + W;
    // ---- signed out
    await reset();
    let { ctx, page, errs } = await open(W);
    const reqs = [];
    page.on('request', (r) => reqs.push(r.url()));
    await page.goto(BASE + '/');
    await page.waitForTimeout(800);
    ok(await page.locator('.acct-in').count() > 0, tag + ' the header has a Sign in link');
    ok(!reqs.some((u) => u.includes(':8304') || /supabase/.test(u)), tag + ' signed out: nothing is sent to Astro, no supabase.js');
    await page.goto(BASE + '/signin/');
    ok(await page.locator('#siAstro').isVisible() && /Sign in with Astro/.test(await page.locator('#siAstro').innerText()), tag + ' /signin/ has the Sign in with Astro button');
    ok(await page.locator('input[type=password], input[type=email], #siGoogle').count() === 0, tag + ' and no password box, email box or Google button');
    const bh = await page.locator('#siAstro').evaluate((e) => e.getBoundingClientRect().height);
    ok(bh >= 44, tag + ' the button is 44 px or taller: ' + Math.round(bh));
    ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), tag + ' no sideways scroll');
    ok(!(await fetch(BASE + '/vendor/supabase.js')).ok || /text\/html/.test((await fetch(BASE + '/vendor/supabase.js')).headers.get('content-type') || ''), tag + ' supabase.js is not published in this mode');

    // ---- the happy path
    await reset(); await scenario('ok');
    await signIn(page);
    await page.waitForURL(BASE + '/', { timeout: 10000 });
    await page.locator('.acct-m .acct-n').waitFor({ timeout: 8000 });
    ok((await page.locator('.acct-m .acct-n').innerText()).trim() === 'Sky Watcher', tag + ' signed in: the name shows in the header');
    let st = await stored(page), sess = JSON.parse(st.auth || 'null');
    ok(sess && JSON.stringify(Object.keys(sess).sort()) === JSON.stringify(['age', 'at', 'exp', 'name', 'plus']) && sess.age === true && sess.plus === false && sess.exp > Date.now(), tag + ' kept: name, plus, age, at, exp and nothing else');
    ok(st.keys.length === 1, tag + ' the flow keys are gone (radar.auth only): ' + st.keys.join());
    let lg = await log();
    const au = lg.find((x) => x.at === 'authorize'), tk = lg.find((x) => x.at === 'token');
    ok(au && !au.bad && au.scope === 'openid profile astro.plus' && au.redirect_uri === BASE + '/signin/', tag + ' authorize: S256, state, nonce, scopes, the registered return address');
    ok(tk && JSON.stringify(tk.fields) === JSON.stringify(['client_id', 'code', 'code_verifier', 'grant_type', 'redirect_uri']), tag + ' the token request has a verifier and no client secret: ' + (tk && tk.fields));
    ok(errs.length === 0, tag + ' no errors: ' + errs.join(' | '));
    // sign out: the token is revoked at Astro and every key goes
    await page.locator('.acct-m summary').click();
    await page.locator('.acct-p button', { hasText: 'Sign out' }).click();
    await until(async () => (await log()).some((x) => x.at === 'revoke'));
    await page.waitForLoadState();
    st = await stored(page);
    lg = await log();
    ok(st.keys.length === 0, tag + ' Sign out removes every radar.auth key');
    ok(lg.some((x) => x.at === 'revoke' && x.token === sess.at && x.client_id === 'astro-radar'), tag + ' and Astro is asked to end the token');
    await page.locator('.acct-in').waitFor({ timeout: 5000 });
    ok(true, tag + ' the header is a Sign in link again');

    // ---- ?next= back where you were, and never off the site
    await reset(); await scenario('ok');
    await signIn(page, '/guide/');
    await page.waitForURL(BASE + '/guide/', { timeout: 10000 });
    ok(new URL(page.url()).pathname === '/guide/', tag + ' ?next=/guide/ goes back to the guide');
    await page.evaluate(() => { localStorage.clear(); sessionStorage.clear(); });
    await signIn(page, '//evil.example/x');
    await page.waitForURL(BASE + '/', { timeout: 10000 });
    ok(new URL(page.url()).pathname === '/', tag + ' ?next=//evil.example goes to the home page: ' + page.url());
    await page.evaluate(() => localStorage.clear());

    // ---- Astro Plus
    await reset(); await scenario('plus');
    await signIn(page);
    await page.waitForURL(BASE + '/', { timeout: 10000 });
    await page.locator('.acct-m summary').click();
    ok(/Astro Plus/.test(await page.locator('.acct-p').innerText()), tag + ' Astro Plus shows in the menu');
    await page.evaluate(() => localStorage.clear());

    // ---- every wrong answer is refused, and no name shows
    for (const [mode, why] of [['badstate', 'a wrong state'], ['badnonce', 'a wrong nonce'], ['badsig', 'a signature by another key'], ['expired', 'an expired token'],
      ['wrongaud', 'the wrong audience'], ['wrongiss', 'the wrong issuer']]) {
      await reset(); await scenario(mode);
      await signIn(page);
      await page.waitForURL(BASE + '/signin/', { timeout: 10000 });
      await until(async () => (await page.locator('#siMsg').isVisible()) && !/Signing you in/.test(await page.locator('#siMsg').innerText()));
      st = await stored(page);
      ok(st.keys.length === 0 && (await page.locator('#siMsg').isVisible()), tag + ' refused: ' + why);
      ok(!/Sky Watcher/.test(await page.locator('body').innerText()), tag + ' and no name shown for ' + why);
    }
    // a code with no sign in under way (an old link, another browser)
    await page.goto(BASE + '/signin/?code=abc&state=def');
    await until(async () => await page.locator('#siMsg').isVisible());
    ok(/expired|another browser/.test(await page.locator('#siMsg').innerText()), tag + ' a link with no sign in under way says it expired');
    // a cancelled sign in
    await reset(); await scenario('denied');
    await signIn(page);
    await page.waitForURL(BASE + '/signin/', { timeout: 10000 });
    await until(async () => await page.locator('#siMsg').isVisible());
    ok(/cancelled/.test(await page.locator('#siMsg').innerText()) && (await stored(page)).keys.length === 0, tag + ' a cancelled sign in says so and keeps nothing');

    // ---- not confirmed as 18 or over: nothing of the account shows
    await reset(); await scenario('minor');
    await signIn(page);
    await page.locator('#siAge').waitFor({ state: 'visible', timeout: 10000 });
    const t = await page.locator('body').innerText();
    ok(!/Young Person/.test(t), tag + ' not age confirmed: the name is shown nowhere');
    ok(/18 or older/.test(await page.locator('#siAge').innerText()), tag + ' and a note says to confirm in Astro');
    await page.evaluate(() => localStorage.clear());

    // ---- an ended session signs out by itself
    await page.goto(BASE + '/');
    await page.evaluate(() => localStorage.setItem('radar.auth', JSON.stringify({ name: 'Old', plus: false, age: true, at: 'x', exp: Date.now() - 1000 })));
    await page.goto(BASE + '/');
    await page.waitForTimeout(600);
    ok((await page.locator('.acct-in').count()) > 0 && (await stored(page)).keys.length === 0, tag + ' an ended session is removed and the header says Sign in');
    ok(errs.length === 0, tag + ' no errors on the way: ' + errs.join(' | '));
    await ctx.close();
  }

  // ---- the Spanish twin
  if (fs.existsSync(path.join(DIST, 'es', 'signin', 'index.html'))) {
    await reset(); await scenario('ok');
    const { ctx, page } = await open(390);
    await page.goto(BASE + '/es/signin/');
    await page.locator('#siAstro').click();
    await page.waitForURL(BASE + '/es/signin/**', { timeout: 3000 }).catch(() => {});
    await until(async () => (await log()).some((x) => x.at === 'token'));
    const au = (await log()).find((x) => x.at === 'authorize');
    ok(au && !au.bad && au.redirect_uri === BASE + '/es/signin/', 'the Spanish page asks for its own registered return address: ' + (au && au.redirect_uri));
    await ctx.close();
  } else console.log('note: no Spanish sign in page in this build');

  await b.close(); kill();
  console.log(fails ? `${passes}/${passes + fails} checks passed` : `${passes}/${passes} checks passed`);
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.log('FAIL ' + (e && e.stack || e)); process.exit(1); });
