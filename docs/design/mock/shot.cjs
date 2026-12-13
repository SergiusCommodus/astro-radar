// node docs/design/mock/shot.cjs <html file> <out prefix>  (PLAYWRIGHT=path to playwright)
const pw = require(process.env.PLAYWRIGHT || 'playwright');
const path = require('path');
(async () => {
  const [file, out] = process.argv.slice(2);
  const b = await pw.chromium.launch({ channel: 'chrome' });
  for (const [w, h, tag] of [[390, 844, '390'], [1440, 900, '1440']]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: w < 500 ? 2 : 1 });
    await p.goto('file:///' + path.resolve(file).replace(/\\/g, '/'));
    await p.waitForTimeout(400);
    await p.screenshot({ path: `${out}-${tag}.png`, fullPage: true });
    await p.close();
  }
  await b.close();
})();
