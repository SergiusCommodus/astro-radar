// Opt in sightings in a real browser: node tests/sightings.cjs. Needs a build with sightings on:
//   SIGHTINGS=on SIGHTINGS_URL=http://127.0.0.1:8304 python3 build.py
// A mock Worker on 8304 runs the real worker/src handler with a fake D1, so what the page sends is checked against what the Worker would keep.
//   the box        there on a launch that has flown, never ticked for you, not ticked again when the form reopens
//   not ticked     nothing is sent (no request to the Worker at all) and the sighting is kept in Your launches as before
//   ticked         exactly one POST with the launch, the five digit ZIP and what was seen; no note; the Worker keeps those and the day
//   a town         ticked with a town instead of a ZIP: nothing is sent and the page says why
//   Worker down    the sighting is still kept here and the page says it could not send
//   page policy    the launch page's own policy lets it reach the Worker and no other new host
const http = require('http');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const ROOT = path.join(__dirname, '..'), DIST = path.join(ROOT, 'dist'), PORT = +(process.env.PORT || require('./port.cjs').free()), BASE = `http://127.0.0.1:${PORT}/`, MOCK = 8304;
let fails = 0, checks = 0;
const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const feed = JSON.parse(fs.readFileSync(path.join(DIST, 'launches.json'), 'utf8'));
const has = (l) => fs.existsSync(path.join(DIST, 'launch', l.id, 'index.html'));
const flown = [...(feed.launches || []), ...(feed.recent || [])].filter(has).filter((l) => Date.parse(l.utc) < Date.now() - 3600e3).sort((a, b) => Date.parse(b.utc) - Date.parse(a.utc));

(async () => {
  if (!flown.length) { console.log('sightings: the feed needs a flown launch with a page'); process.exit(1); }
  if (!/data-sight="http:\/\/127\.0\.0\.1:8304"/.test(fs.readFileSync(path.join(DIST, 'launch', flown[0].id, 'index.html'), 'utf8'))) { console.log('sightings: build with SIGHTINGS=on SIGHTINGS_URL=http://127.0.0.1:8304 first'); process.exit(1); }
  const { handle } = await import(require('url').pathToFileURL(path.join(ROOT, 'worker/src/handler.js')).href);
  const sm = await import(require('url').pathToFileURL(path.join(ROOT, 'worker/src/sightings.js')).href);
  const rows = [], posts = [];
  let down = false;
  const db = { prepare: () => ({ bind: (...a) => ({ first: async () => ({ n: 0 }), run: async () => { rows.push({ launch: a[0], zip: a[1], seen: a[2], day: a[3] }); return {}; } }) }) };
  const mock = http.createServer(async (req, res) => {
    const chunks = []; for await (const c of req) chunks.push(c);
    const body = Buffer.concat(chunks).toString();
    if (req.method === 'POST') posts.push(body);
    if (down && req.method === 'POST') { res.writeHead(500, { 'Access-Control-Allow-Origin': req.headers.origin || '*' }); res.end('x'); return; }
    const r = await handle(new Request('http://x' + req.url, { method: req.method, headers: { Origin: req.headers.origin || '', 'Content-Type': 'application/json' }, body: req.method === 'POST' ? body : undefined }), { SIGHTINGS: db }, {}, { cache: {}, now: () => Date.now() });
    const h = {}; r.headers.forEach((v, k) => { h[k] = v; });
    res.writeHead(r.status, h); res.end(Buffer.from(await r.arrayBuffer()));
  }).listen(MOCK);
  const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'py' : 'python3'), [path.join(__dirname, 'serve.py'), DIST, String(PORT)], { stdio: 'ignore' });
  await require('./port.cjs').up(PORT);
  const b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  try {
    const ctx = await b.newContext({ viewport: { width: 390, height: 844 } });
    const outside = [];
    await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { outside.push(r.request().url()); r.abort(); });
    const errs = [];
    const open = async (n) => { const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(e.message)); await p.goto(BASE + 'launch/' + flown[n % flown.length].id + '/', { waitUntil: 'load' }); await p.waitForTimeout(400); return p; };
    let p = await open(0);
    ok((await p.locator('#sawSend').count()) === 1, 'the box is there on a launch that has flown');
    await p.click('#sawOpen');
    ok(!(await p.isChecked('#sawSend')), 'never ticked for you');
    ok(/never your note/i.test(await p.textContent('#sawSendH')), 'it says the note is never sent');
    // not ticked
    await p.fill('#sawFrom', '33196'); await p.check('input[name=how][value=plume]'); await p.fill('#sawNote', 'my private note');
    await p.click('#sawForm button[type=submit]'); await p.waitForTimeout(500);
    ok(posts.length === 0 && rows.length === 0, 'not ticked: nothing is sent');
    ok(/^Saved\.$/.test((await p.textContent('#sawMsg')).trim()), 'not ticked: kept in Your launches as before');
    // reopen: still unticked
    await p.click('#sawEdit'); ok(!(await p.isChecked('#sawSend')), 'not ticked again when the form reopens');
    // ticked
    await p.check('#sawSend'); await p.check('input[name=how][value=dot]');
    await p.click('#sawForm button[type=submit]'); await p.waitForTimeout(700);
    ok(posts.length === 1, 'ticked: exactly one request');
    const sent = JSON.parse(posts[0] || '{}');
    ok(JSON.stringify(Object.keys(sent).sort()) === '["launch","seen","zip"]' && sent.zip === '33196' && sent.launch === flown[0].id && sent.seen.slice().sort().join() === 'dot,plume', 'ticked: the launch, the ZIP and what was seen, nothing else ' + posts[0]);
    ok(!/private note/.test(posts[0] || ''), 'the note is never sent');
    ok(rows.length === 1 && rows[0].zip === '33196' && rows[0].seen === 'dot,plume', 'the Worker kept those three and the day ' + JSON.stringify(rows));
    ok(/sent to Astro Radar/.test(await p.textContent('#sawMsg')), 'the page says it was sent');
    // a town
    p = await open(1); await p.click('#sawOpen'); await p.fill('#sawFrom', 'Orlando'); await p.check('input[name=how][value=trail]'); await p.check('#sawSend');
    const before = posts.length; await p.click('#sawForm button[type=submit]'); await p.waitForTimeout(500);
    ok(posts.length === before && /five digit ZIP/.test(await p.textContent('#sawMsg')), 'a town: nothing sent, and it says why');
    // the Worker down
    down = true; p = await open(2); await p.click('#sawOpen'); await p.fill('#sawFrom', '33130'); await p.check('input[name=how][value=trail]'); await p.check('#sawSend');
    await p.click('#sawForm button[type=submit]'); await p.waitForTimeout(700);
    ok(/Saved here/.test(await p.textContent('#sawMsg')), 'Worker down: kept here and it says it could not send');
    down = false;
    const html = fs.readFileSync(path.join(DIST, 'launch', flown[0].id, 'index.html'), 'utf8');
    const csp = /connect-src [^;"]*/.exec(html)[0];
    ok(csp === "connect-src 'self' https://api.weather.gov http://127.0.0.1:8304", 'the launch page policy lets it reach the Worker and nothing else new: ' + csp);
    ok(outside.length === 0, 'nothing asked of an outside host ' + outside.join(' '));
    ok(errs.length === 0, 'no page errors ' + errs.join('; '));
    await ctx.close();
  } catch (e) { fails++; console.log('  FAIL', e.stack || e); }
  await b.close(); server.kill(); mock.close();
  console.log(`sightings: ${checks - fails}/${checks} checks passed`); process.exit(fails ? 1 : 0);
})();
