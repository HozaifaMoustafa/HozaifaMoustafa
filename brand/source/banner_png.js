// LinkedIn banner PNGs from linkedin-banner.svg: 1584x396 (LinkedIn's size) and a 2x for sharper uploads.
// Usage: node banner_png.js ..   (folder that holds linkedin-banner.svg)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const dir = process.argv[2] || '..';
  const svg = fs.readFileSync(path.join(dir, 'linkedin-banner.svg'), 'utf8');
  const b = await chromium.launch();
  for (const [scale, name] of [[1, 'linkedin-banner-1584x396.png'], [2, 'linkedin-banner-1584x396@2x.png']]) {
    const p = await b.newPage({ viewport: { width: 1584, height: 396 }, deviceScaleFactor: scale });
    await p.setContent(`<style>*{margin:0}svg{display:block}</style>${svg}`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(dir, name) });
    await p.close();
  }
  await b.close();
})();
