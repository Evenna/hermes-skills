// Layout baseline for "desktop must not change" work.
// Records tag, id, class, rect, font-size and position of every visible element on each page,
// so two runs (before / after a CSS change) can be compared line by line.
//
// NOTE: rewritten from the ad-hoc version used in the zhinang-tuan session. Not yet run in this exact form;
// run `snap` twice on an unchanged build first and confirm `diff` reports 0.
//
// Usage (prefix with HOME=/root):
//   node layout-baseline.js snap <out.json> <width> <height> <target> [<target> ...]
//   node layout-baseline.js diff <before.json> <after.json>
//
// A target is  name=URL  or  name=URL@@<js to run after load>   e.g.
//   home=http://127.0.0.1:8125/app/
//   themes=http://127.0.0.1:8125/app/?view=themes
//   people=http://127.0.0.1:8125/app/@@document.getElementById('peopleNavLink').click()
const fs = require('fs');
const [mode, ...rest] = process.argv.slice(2);

if (mode === 'diff') {
  const a = JSON.parse(fs.readFileSync(rest[0], 'utf8'));
  const b = JSON.parse(fs.readFileSync(rest[1], 'utf8'));
  let total = 0;
  for (const key of Object.keys(a)) {
    const sa = new Set(a[key]);
    const sb = new Set(b[key] || []);
    const gone = [...sa].filter(l => !sb.has(l));
    const added = [...sb].filter(l => !sa.has(l));
    total += gone.length + added.length;
    console.log(`${key}: ${a[key].length} -> ${(b[key] || []).length} lines, removed ${gone.length}, added ${added.length}`);
    gone.slice(0, 4).forEach(l => console.log('   - ' + l.slice(0, 160)));
    added.slice(0, 4).forEach(l => console.log('   + ' + l.slice(0, 160)));
  }
  console.log(total === 0 ? 'IDENTICAL' : `DIFFERENT (${total} lines)`);
  process.exit(total === 0 ? 0 : 1);
}

if (mode !== 'snap' || rest.length < 4) {
  console.error('usage: snap <out.json> <width> <height> <name=url[@@js]> ...  |  diff <a.json> <b.json>');
  process.exit(2);
}

let puppeteer;
try { puppeteer = require('/root/node_modules/puppeteer'); } catch (e) { puppeteer = require('puppeteer'); }
const wait = ms => new Promise(r => setTimeout(r, ms));
const [outFile, width, height, ...targets] = rest;

const snap = () => {
  const lines = [];
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const cls = typeof el.className === 'string' ? el.className.trim() : '';
    lines.push(`${el.tagName}#${el.id}.${cls}|${Math.round(r.left + scrollX)},${Math.round(r.top + scrollY)},${Math.round(r.width)},${Math.round(r.height)}|${cs.fontSize}|${cs.position}`);
    if (lines.length >= 1500) break;
  }
  return lines;
};

(async () => {
  const browser = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox', '--disable-setuid-sandbox'] });
  const page = await browser.newPage();
  await page.setViewport({ width: +width, height: +height });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e).slice(0, 200)));
  const out = {};
  for (const target of targets) {
    const eq = target.indexOf('=');
    const name = target.slice(0, eq);
    const [url, js] = target.slice(eq + 1).split('@@');
    await page.goto(url, { waitUntil: 'networkidle2', timeout: 60000 });
    await wait(3500);
    if (js) { await page.evaluate(js); await wait(3500); }
    out[name] = await page.evaluate(snap);
    console.log(`${name}: ${out[name].length} elements`);
  }
  fs.writeFileSync(outFile, JSON.stringify(out));
  console.log('errors', JSON.stringify(errors));
  await browser.close();
})();
