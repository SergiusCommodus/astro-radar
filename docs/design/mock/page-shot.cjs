// node docs/design/mock/page-shot.cjs <path like academy/> <out prefix> [progress]   (serves dist/ itself; PLAYWRIGHT=path)
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const [pg, out, prog] = process.argv.slice(2);
  const port = 8570 + Math.floor(Math.random() * 30);
  const srv = spawn(process.platform === 'win32' ? 'py' : 'python3', [path.join(__dirname, '..', '..', '..', 'tests', 'serve.py'), path.join(__dirname, '..', '..', '..', 'dist'), String(port)], { stdio: 'ignore' });
  await new Promise((r) => setTimeout(r, 1500));
  const b = await pw.chromium.launch({ channel: 'chrome' });
  try {
    for (const [w, h] of [[390, 844], [1440, 900]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: w < 500 ? 2 : 1 });
      const p = await ctx.newPage();
      p.on('pageerror', (e) => console.log('pageerror', e.message));
      if (prog) await p.addInitScript((j) => localStorage.setItem('radar.lessons', j), prog);
      await p.goto(`http://127.0.0.1:${port}/${pg}`, { waitUntil: 'load' });
      await p.waitForTimeout(900);
      await p.screenshot({ path: `${out}-${w}.png`, fullPage: process.env.FULL !== '0' });
      await ctx.close();
    }
  } finally { await b.close(); srv.kill(); }
})();
