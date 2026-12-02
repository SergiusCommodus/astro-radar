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
exports.ready = (p, ms = 15000) => p.waitForFunction(() => window.__ok, null, { timeout: ms }).catch(() => {});
