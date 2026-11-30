// Capture a fixed-aspect HTML infographic at 2x resolution.
// Usage: node shot.js <input.html> <output.png> [width] [height]
// Defaults: 1920x1080 (16:9). 2x scale => output is 2*width x 2*height.
const puppeteer = require('puppeteer');
(async () => {
  const [,, htmlPath, outPath,
    W = '1920', H = '1080'] = process.argv;
  if (!htmlPath || !outPath) {
    console.error('usage: node shot.js <input.html> <output.png> [width] [height]');
    process.exit(1);
  }
  const width = parseInt(W, 10), height = parseInt(H, 10);
  const browser = await puppeteer.launch({
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--font-render-hinting=none'],
  });
  const page = await browser.newPage();
  await page.setViewport({ width, height, deviceScaleFactor: 2 });
  const url = htmlPath.startsWith('file://') ? htmlPath : 'file://' + require('path').resolve(htmlPath);
  await page.goto(url, { waitUntil: 'networkidle0' });
  await new Promise(r => setTimeout(r, 600)); // fonts/images via file:// finish painting
  await page.screenshot({ path: outPath });
  await browser.close();
  console.log('done ->', outPath);
})();
