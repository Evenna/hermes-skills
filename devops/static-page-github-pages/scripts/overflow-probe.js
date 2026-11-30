// Overflow probe for JS-content-array slide decks.
// Loops ALL slides in a single page.evaluate (avoids per-page show(i)+await
// TargetCloseError during CSS transitions). Reports inner scrollHeight/clientHeight.
//
// Usage:
//   1) start a static server in the deck dir:  python3 -m http.server 8127  (background)
//   2) NODE_PATH=/root/node_modules node overflow-probe.js
//   3) kill the server, delete this script when done.
// Adjust URL/port and viewport if the deck's fixed size differs from 1600x900.

const puppeteer = require('puppeteer');
(async () => {
  const URL = process.env.DECK_URL || 'http://127.0.0.1:8127/index.html';
  const b = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const p = await b.newPage();
  await p.setViewport({ width: 1600, height: 900, deviceScaleFactor: 1 });
  await p.goto(URL, { waitUntil: 'networkidle0' });
  await new Promise(r => setTimeout(r, 800));
  const res = await p.evaluate(() => {
    const out = [];
    const slides = document.querySelectorAll('.slide');
    const N = slides.length;
    for (let i = 0; i < N; i++) {
      window.show(i);
      const s = document.querySelectorAll('.slide')[i];
      const inner = s.querySelector('.inner') || s;
      const sh = inner.scrollHeight, ch = inner.clientHeight;
      out.push({ i: i + 1, sh, ch, over: sh > ch ? sh - ch : 0 });
    }
    return { N, out };
  });
  console.log('TOTAL PAGES:', res.N);
  res.out.forEach(o =>
    console.log(`#${o.i} inner ${o.sh}/${o.ch}` + (o.over > 0 ? `  \u26A0 OVER ${o.over}` : ''))
  );
  await b.close();
})();
