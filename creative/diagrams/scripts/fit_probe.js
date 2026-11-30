// Fit-to-frame + clip probe for a fixed-aspect HTML infographic.
// Usage: node fit_probe.js <input.html> [width] [height] [panelSelector]
// Reports:
//   1. body.scrollHeight  -- must equal target height for a clean screenshot
//   2. which elements' bottom exceeds the target (the overflow culprits)
//   3. per-panel clip check (scrollHeight > clientHeight => content hidden by overflow:hidden)
const puppeteer = require('puppeteer');
(async () => {
  const [,, htmlPath, W = '1920', H = '1080', panelSel = '.panel'] = process.argv;
  const width = parseInt(W, 10), height = parseInt(H, 10);
  const browser = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const page = await browser.newPage();
  await page.setViewport({ width, height });
  await page.goto('file://' + require('path').resolve(htmlPath), { waitUntil: 'networkidle0' });
  const report = await page.evaluate((target, sel) => {
    const sh = document.body.scrollHeight;
    // culprits: any laid-out block whose bottom exceeds the target height
    const overflow = [...document.querySelectorAll('*')]
      .map(e => ({ c: (e.className || e.tagName).toString().split(' ')[0],
                   top: Math.round(e.getBoundingClientRect().top),
                   bottom: Math.round(e.getBoundingClientRect().bottom) }))
      .filter(x => x.bottom > target + 1 && x.c && x.top < target)
      .slice(0, 12);
    const clipped = [...document.querySelectorAll(sel)]
      .map(e => ({ c: (e.className || '').toString(),
                   client: e.clientHeight, scroll: e.scrollHeight,
                   clipped: e.scrollHeight > e.clientHeight }));
    return { scrollHeight: sh, target, fits: sh === target, overflow, clipped };
  }, height, panelSel);
  console.log(JSON.stringify(report, null, 2));
  await browser.close();
})();
