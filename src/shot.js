// 使い方: node src/shot.js <htmlのフォルダ> <出力フォルダ>
const {chromium} = require('playwright');
const path = require('path');
(async () => {
  const [inDir, outDir] = process.argv.slice(2).map(p => path.resolve(p));
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 720, height: 900}, deviceScaleFactor: 1.5});
  for (const k of ['nichiban', 'getsuban', 'nenban']) {
    await p.goto('file://' + path.join(inDir, k + '.html'));
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.screenshot({path: path.join(outDir, k + '.jpg'), type: 'jpeg', quality: 90});
  }
  await b.close();
})();
