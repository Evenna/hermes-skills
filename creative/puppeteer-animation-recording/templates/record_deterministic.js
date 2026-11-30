/**
 * Deterministic frame recorder for animated HTML pages.
 * Hijacks requestAnimationFrame + performance.now so animation time advances
 * exactly DT_MS per frame regardless of how long each screenshot takes.
 * Eliminates "too fast" / "laggy" problem caused by real-time pacing.
 *
 * Usage: node record_deterministic.js <scene-name>
 * e.g.:  node record_deterministic.js scene-s01
 *
 * Tune constants below for your project.
 */

'use strict';

const puppeteer = require('/root/node_modules/puppeteer');
const fs = require('fs');
const { execSync } = require('child_process');
const path = require('path');

// ── CONFIGURATION ──────────────────────────────────────────────────────────
const BASE_URL      = 'http://localhost:7788';
const FRAMES_DIR    = '/tmp/cot_frames_det';
const OUTPUT_DIR    = '/tmp/cot_videos_hd';
const WIDTH         = 1920;
const HEIGHT        = 1080;
const TARGET_FPS    = 30;
const DURATION_S    = 35;
const TOTAL_FRAMES  = TARGET_FPS * DURATION_S;   // 1050
const DT_MS         = 1000 / TARGET_FPS;          // 33.33ms
// Initial delay before first rAF flush (match your animation's startDelay)
// COT project: sequenceState.startedAt = time + 260 → use 260
const INIT_DELAY_MS = 260;
// ───────────────────────────────────────────────────────────────────────────

async function recordScene(browser, sceneName) {
  const sceneFrameDir = path.join(FRAMES_DIR, sceneName);
  if (fs.existsSync(sceneFrameDir)) fs.rmSync(sceneFrameDir, { recursive: true });
  fs.mkdirSync(sceneFrameDir, { recursive: true });

  const page = await browser.newPage();
  await page.setViewport({ width: WIDTH, height: HEIGHT, deviceScaleFactor: 1 });

  // ── Inject time hijacker BEFORE page scripts run ──
  await page.evaluateOnNewDocument(() => {
    window.__fakeNow = 0;
    const _origNow = performance.now.bind(performance);
    performance.now = () => window.__fakeNow;
    window.__epoch = _origNow();
    Date.now = () => Math.round(window.__fakeNow + window.__epoch);

    const _rafQ = [];
    window.requestAnimationFrame = (cb) => { _rafQ.push(cb); return _rafQ.length; };
    window.cancelAnimationFrame = () => {};
    window.__flushRaf = () => {
      const q = _rafQ.splice(0);
      const t = window.__fakeNow;
      q.forEach(cb => { try { cb(t); } catch (e) { /* swallow */ } });
    };
    window.__tickTime = (dt) => { window.__fakeNow += dt; };
  });

  await page.goto(`${BASE_URL}/${sceneName}.html`, {
    waitUntil: 'domcontentloaded',
    timeout: 30000,
  });

  // Advance clock past initial delay so animation triggers
  await page.evaluate((delay) => {
    window.__tickTime(delay);
    window.__flushRaf();
  }, INIT_DELAY_MS);

  // Give DOM a moment to react (real-world settle time, not animation time)
  await new Promise(r => setTimeout(r, 200));

  const t0 = Date.now();
  for (let i = 0; i < TOTAL_FRAMES; i++) {
    // Advance synthetic animation clock by one frame
    await page.evaluate((dt) => {
      window.__tickTime(dt);
      window.__flushRaf();
    }, DT_MS);

    const framePath = path.join(sceneFrameDir, `frame_${String(i).padStart(5, '0')}.jpg`);
    try {
      await page.screenshot({ path: framePath, type: 'jpeg', quality: 92 });
    } catch (e) {
      // Copy previous frame on error to avoid gap in sequence
      const prev = path.join(sceneFrameDir, `frame_${String(Math.max(0, i - 1)).padStart(5, '0')}.jpg`);
      if (fs.existsSync(prev)) fs.copyFileSync(prev, framePath);
      console.warn(`  frame ${i} error: ${e.message} — used previous frame`);
    }

    if (i > 0 && i % 100 === 0) {
      const elapsed = ((Date.now() - t0) / 1000).toFixed(1);
      const rate = (i / (Date.now() - t0) * 1000).toFixed(1);
      console.log(`  [${sceneName}] frame ${i}/${TOTAL_FRAMES} — ${elapsed}s elapsed, ${rate} fps`);
    }
  }

  const elapsed = ((Date.now() - t0) / 1000).toFixed(1);
  console.log(`  [${sceneName}] capture done: ${TOTAL_FRAMES} frames in ${elapsed}s`);

  await page.close();

  // ── Encode frames → WebM VP9 (libvpx-vp9, CRF mode) ──
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  const outputPath = path.join(OUTPUT_DIR, `${sceneName}_hd35s.webm`);
  const ffcmd = [
    'ffmpeg -y',
    `-framerate ${TARGET_FPS}`,
    `-i "${path.join(sceneFrameDir, 'frame_%05d.jpg')}"`,
    '-c:v libvpx-vp9',
    '-b:v 0 -crf 18',   // b:v 0 = pure CRF mode; required for VP9
    '-pix_fmt yuv420p',
    `"${outputPath}"`,
  ].join(' ');

  console.log(`  [${sceneName}] encoding → ${outputPath}`);
  execSync(ffcmd, { stdio: 'pipe' });
  console.log(`  [${sceneName}] ✓ encoded: ${(fs.statSync(outputPath).size / 1024 / 1024).toFixed(1)} MB`);

  // Clean up frames to save disk space (~1.7 GB per scene uncompressed)
  fs.rmSync(sceneFrameDir, { recursive: true });

  return outputPath;
}

(async () => {
  const sceneName = process.argv[2];
  if (!sceneName) {
    console.error('Usage: node record_deterministic.js <scene-name>');
    console.error('  e.g. node record_deterministic.js scene-s01');
    process.exit(1);
  }

  const browser = await puppeteer.launch({
    headless: true,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--disable-web-security',
      '--autoplay-policy=no-user-gesture-required',
      `--window-size=${WIDTH},${HEIGHT}`,
    ],
  });

  try {
    const output = await recordScene(browser, sceneName);
    console.log(`\nDone: ${output}`);
  } finally {
    await browser.close();
  }
})();
