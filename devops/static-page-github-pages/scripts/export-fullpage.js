// Full-page bilingual screenshot export for the Future Design Lab tools pages.
// Usage:
//   1) serve the repo:  python3 -m http.server 4173   (from repo root, background)
//   2) run:  NODE_PATH=/root/node_modules node export-fullpage.js [zh|en]
// Puppeteer lives in /root/node_modules in the Hermes env, hence NODE_PATH.
// Presets localStorage 'space-camp-language' BEFORE page scripts run (evaluateOnNewDocument),
// waits for all images, then fullPage screenshots each page. deviceScaleFactor=2 for crisp text.

const puppeteer = require('puppeteer');
const { execSync } = require('child_process');

const LANG = (process.argv[2] || 'en').toLowerCase() === 'zh' ? 'zh' : 'en';
const BASE = process.env.FDL_BASE || 'http://127.0.0.1:4173';
const OUTDIR = process.env.FDL_OUTDIR || '/root/fdl-repo/exports';

const PAGES = [
  { name: 'codex-setup',   url: `${BASE}/tools/codex-setup.html` },
  { name: 'skill-install', url: `${BASE}/tools/skill-install.html` },
  { name: 'verify',        url: `${BASE}/tools/verify.html` },
];

(async () => {
  execSync(`mkdir -p ${OUTDIR}`);
  const browser = await puppeteer.launch({
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox'],
  });
  for (const p of PAGES) {
    const page = await browser.newPage();
    await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 2 });
    await page.evaluateOnNewDocument((l) => localStorage.setItem('space-camp-language', l), LANG);
    await page.goto(p.url, { waitUntil: 'networkidle0', timeout: 60000 });
    await page.evaluate((l) => localStorage.setItem('space-camp-language', l), LANG);
    await page.reload({ waitUntil: 'networkidle0', timeout: 60000 });
    await page.evaluate(async () => {
      await Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; })));
    });
    await new Promise(r => setTimeout(r, 800));
    const appliedLang = await page.evaluate(() => document.documentElement.lang);
    const out = `${OUTDIR}/${p.name}-${LANG}-full.png`;
    await page.screenshot({ path: out, fullPage: true });
    let dims = '';
    try { dims = execSync(`python3 -c "from PIL import Image; print(Image.open('${out}').size)"`).toString().trim(); } catch (e) {}
    console.log(`${p.name}: html[lang]=${appliedLang} (want ${LANG === 'zh' ? 'zh-CN' : 'en'}), saved ${out} ${dims}`);
    await page.close();
  }
  await browser.close();
  console.log(`\nDone. Bundle with:  zip -j ${OUTDIR}/tools-${LANG}-fullpage.zip ${OUTDIR}/*-${LANG}-full.png`);
})();
