/**
 * Evans UI 浮层 → 透明底 WebM 批量录制脚本
 *
 * 输出：VP9 alpha WebM（真透明通道），可直接在 Premiere/DaVinci/FFmpeg 叠加到视频上
 *
 * 安装：npm install puppeteer
 * 依赖：FFmpeg（系统需已安装，ffmpeg -version 确认）
 *
 * 关键点：
 *   - 透明背景必须用 CDP 设置，page.setBackgroundColor() 在新版 puppeteer 不存在
 *   - headless 必须写 true（布尔值），不要写 'new'（字符串）——兼容性更好
 *   - VP9 alpha WebM 必须加 -auto-alt-ref 0，否则编码失败
 *   - screenshot({ omitBackground: true }) 配合 CDP 才会输出真正的 RGBA transparent PNG
 *
 * 使用方法：
 *   修改下方 overlays 数组，然后运行：
 *   node capture_transparent_overlays.js
 */

const puppeteer = require('puppeteer');
const path = require('path');
const fs = require('fs');
const { execSync, spawnSync } = require('child_process');

// ── 配置：修改为你的项目路径和浮层列表 ──────────────────────────────────────
const UI_DIR  = '/root/evans-ui3';       // HTML 文件目录
const OUT_DIR = '/root/overlay_webm';    // WebM 输出目录
const TMP_DIR = '/tmp/overlay_frames';   // 临时帧目录（自动清理）

const overlays = [
  // { file: 'xxx.html', w: 宽, h: 高, fps: 30, duration: 秒数 }
  { file: 'brooch-silent.html',       w: 480,  h: 180,  fps: 30, duration: 4 },
  { file: 'brooch-thinking.html',     w: 480,  h: 180,  fps: 30, duration: 4 },
  { file: 'call-incoming.html',       w: 800,  h: 120,  fps: 30, duration: 5 },
  { file: 'char-chenjianguo.html',    w: 480,  h: 200,  fps: 30, duration: 4 },
  { file: 'char-huifang.html',        w: 480,  h: 200,  fps: 30, duration: 4 },
  { file: 'char-liming.html',         w: 480,  h: 200,  fps: 30, duration: 4 },
  { file: 'char-linhan.html',         w: 480,  h: 200,  fps: 30, duration: 4 },
  { file: 'char-suting.html',         w: 480,  h: 200,  fps: 30, duration: 4 },
  { file: 'screen-capsule.html',      w: 600,  h: 800,  fps: 30, duration: 5 },
  { file: 'screen-dispatch.html',     w: 390,  h: 844,  fps: 30, duration: 5 },
  { file: 'screen-filter.html',       w: 1440, h: 900,  fps: 30, duration: 5 },
  { file: 'screen-fraud.html',        w: 390,  h: 844,  fps: 30, duration: 5 },
  { file: 'screen-home.html',         w: 480,  h: 300,  fps: 30, duration: 5 },
  { file: 'screen-options.html',      w: 800,  h: 500,  fps: 30, duration: 5 },
  { file: 'screen-translate.html',    w: 390,  h: 844,  fps: 30, duration: 5 },
  { file: 'specs.html',               w: 900,  h: 600,  fps: 30, duration: 5 },
  { file: 'timestamp-latenight.html', w: 480,  h: 160,  fps: 30, duration: 4 },
  { file: 'timestamp-subway.html',    w: 480,  h: 160,  fps: 30, duration: 4 },
  { file: 'waveform.html',            w: 900,  h: 200,  fps: 30, duration: 5 },
];
// ─────────────────────────────────────────────────────────────────────────────

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });

async function captureOverlay(browser, overlay) {
  const { file, w, h, fps, duration } = overlay;
  const name      = path.basename(file, '.html');
  const framesDir = path.join(TMP_DIR, name);
  const webmOut   = path.join(OUT_DIR, `${name}.webm`);

  if (fs.existsSync(webmOut)) {
    console.log(`  ⏭  Skip (already done): ${name}`);
    return;
  }

  console.log(`\n▶ ${name}  (${w}×${h}  ${duration}s @ ${fps}fps)`);
  fs.mkdirSync(framesDir, { recursive: true });

  const page = await browser.newPage();
  await page.setViewport({ width: w, height: h, deviceScaleFactor: 2 });

  // ✅ 正确方式：用 CDP 设置透明背景（page.setBackgroundColor 在新版不存在）
  const cdp = await page.createCDPSession();
  await cdp.send('Emulation.setDefaultBackgroundColorOverride',
    { color: { r: 0, g: 0, b: 0, a: 0 } });

  await page.goto(`file://${path.join(UI_DIR, file)}`,
    { waitUntil: 'domcontentloaded', timeout: 15000 });

  // 等 CSS 动画初始化
  await new Promise(r => setTimeout(r, 1200));

  const totalFrames = fps * duration;
  const frameMs     = 1000 / fps;

  for (let i = 0; i < totalFrames; i++) {
    const framePath = path.join(framesDir, `f${String(i).padStart(5,'0')}.png`);
    await page.screenshot({
      path: framePath,
      omitBackground: true,   // 配合 CDP 设置，输出真正的透明 PNG
      type: 'png',
      clip: { x: 0, y: 0, width: w, height: h }
    });
    if (i % 15 === 0)
      process.stdout.write(`  frame ${i+1}/${totalFrames}\r`);
    await new Promise(r => setTimeout(r, frameMs));
  }
  console.log(`  ✓ ${totalFrames} frames captured`);

  // FFmpeg: PNG 序列 → VP9 透明 WebM
  // 关键 flags：-pix_fmt yuva420p（alpha 通道），-auto-alt-ref 0（VP9 alpha 必须关闭）
  const ret = spawnSync('ffmpeg', [
    '-y',
    '-framerate', String(fps),
    '-i', path.join(framesDir, 'f%05d.png'),
    '-c:v', 'libvpx-vp9',
    '-pix_fmt', 'yuva420p',
    '-b:v', '0',
    '-crf', '20',
    '-auto-alt-ref', '0',   // ← VP9 with alpha MUST have this
    webmOut
  ], { stdio: ['ignore', 'pipe', 'pipe'] });

  if (ret.status !== 0) {
    console.error('  ✗ FFmpeg error:\n', ret.stderr?.toString().slice(-400));
  } else {
    const size = (fs.statSync(webmOut).size / 1024 / 1024).toFixed(1);
    console.log(`  ✅ ${webmOut}  (${size} MB)`);
  }

  // 清理临时帧
  fs.rmSync(framesDir, { recursive: true, force: true });
  await page.close();
}

(async () => {
  console.log('🚀 Launching Puppeteer (headless)...');
  const browser = await puppeteer.launch({
    headless: true,   // ✅ 布尔值 true，不要写字符串 'new'
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--disable-gpu',
      '--allow-file-access-from-files',
      '--disable-web-security',
    ]
  });

  try {
    for (const ov of overlays) {
      await captureOverlay(browser, ov);
    }
  } finally {
    await browser.close();
  }

  // 打包所有 WebM
  const webms = fs.readdirSync(OUT_DIR).filter(f => f.endsWith('.webm'));
  if (webms.length === 0) {
    console.error('❌ No WebM files generated!');
    process.exit(1);
  }

  const zipPath = '/root/overlays_transparent.zip';
  execSync(`zip -j "${zipPath}" ${OUT_DIR}/*.webm`, { stdio: 'inherit' });
  const zipMB = (fs.statSync(zipPath).size / 1024 / 1024).toFixed(1);
  console.log(`\n📦 Done! ${webms.length} files → ${zipPath}  (${zipMB} MB)`);
})();
