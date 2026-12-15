// The browser tests' server port (Part D, reliability). free(): a port nothing listens on now, asked of the system, so two tests (or another
// project's) never fight over a fixed one; synchronous, so a test's constants can use it (PORT still wins when set). up(port): waits until a
// server answers there, in place of a fixed sleep that was too short on a busy machine and wasted time on an idle one.
'use strict';
const { execFileSync } = require('child_process'), net = require('net');

exports.free = () => +execFileSync(process.execPath, ['-e',
  "const s=require('net').createServer();s.listen(0,'127.0.0.1',()=>{process.stdout.write(String(s.address().port));s.close()})"]).toString();

const knock = (port) => new Promise((r) => {
  const s = net.connect(port, '127.0.0.1', () => { s.end(); r(true); });
  s.on('error', () => r(false));
});

exports.up = async (port, ms = 20000) => {
  for (const t = Date.now(); Date.now() - t < ms;) {
    if (await knock(port)) return true;
    await new Promise((r) => setTimeout(r, 50));
  }
  throw new Error('the test server did not start on port ' + port);
};

// ready(page): the main page has booted (app.js sets window.__ok), in place of a fixed sleep after opening it; never throws, so the check
// that follows still reports what it sees
// Why not page.waitForFunction (Phase 14 M8): it compiles its predicate with eval inside the page, which the pages' own policy (no unsafe-eval)
// refuses. Sometimes the refusal reaches the page as a pageerror ("EvalError: Refused to evaluate a string as JavaScript"), so a suite that
// counts page errors failed once and passed on the next run (the flow suite), and a wait that threw was swallowed by the catch, so the test
// did not wait at all. `until` polls with evaluate (the devtools protocol, never the page's policy) and never throws.
exports.until = async (p, fn, ms = 15000, arg) => {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    try { if (await p.evaluate(fn, arg)) return true; } catch (e) { /* the page is navigating: try again */ }
    await new Promise((r) => setTimeout(r, 100));
  }
  return false;
};
exports.ready = (p, ms = 15000) => exports.until(p, () => !!window.__ok, ms);
