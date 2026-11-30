// 每镜 4 帧关键帧条（入场 12% / 38% / 64% / 出场前 90%）→ strips/sNN_k.jpg（1/3 缩放），给「详细分镜」页用
// 用法：在工程目录 node strips.js <part> <np>，例：3 路并行 part=0,1,2 np=3（写进 .sh 用 background 跑）
const puppeteer = require('/root/node_modules/puppeteer'); const fs = require('fs');
const PART = +(process.argv[2] || 0), NP = +(process.argv[3] || 1);
(async () => {
  fs.mkdirSync(process.cwd() + '/strips', { recursive: true });
  const b = await puppeteer.launch({ headless: 'new', executablePath: '/root/.cache/puppeteer/chrome/linux-149.0.7827.22/chrome-linux64/chrome', args: ['--no-sandbox', '--allow-file-access-from-files', '--force-color-profile=srgb'] });
  const p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 / 3 }); // 横版改 1920×1080
  await p.goto('file://' + process.cwd() + '/stage.html', { waitUntil: 'load' });
  const S = await p.evaluate(() => window.__shots);
  for (const s of S) { if (s.i % NP !== PART) continue;
    const ts = [.12, .38, .64, .9].map(f => s.t0 + Math.min(s.dur * f, s.dur - .2));
    for (let k = 0; k < 4; k++) { await p.evaluate(t => __seek(t), ts[k]); await p.evaluate(() => __ready()); await p.evaluate(t => __seek(t), ts[k]);
      await p.screenshot({ path: `strips/s${String(s.i + 1).padStart(2, '0')}_${k}.jpg`, type: 'jpeg', quality: 78 }); } }
  await b.close(); console.log('strips done', PART);
})();
