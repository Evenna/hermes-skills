# CSS-freeze recorder (Web Animations API) — full recipe

Use when the page is a **hand-authored shot-list page**: one `<section class="shot">` per beat, CSS keyframes inside each, `<video>` layers as real footage, and a JS `window.__setShot(ms)` that toggles which section is active. No JS animation driver → rAF hijack won't work; freeze instead.

## Page contract (what the HTML must expose)

```js
// in the page
window.__setShot = (ms) => {
  const idx = SHOTS.findIndex(s => ms >= s.start && ms < s.end);
  if (idx !== cur) { /* toggle .active on sections, restart their CSS animations */ }
};
window.__ready = Promise.all([...document.querySelectorAll('video')].map(v =>
  v.readyState >= 2 ? 0 : new Promise(r => v.addEventListener('loadeddata', r, {once:true}))));
```

Keep all timing in a single `clips.json`-style table (`{id, start, end, type, ...}`) so the same data drives the page, the renderer and the shot list document.

## render.js (skeleton that worked)

```js
const puppeteer = require('/root/node_modules/puppeteer');
const fs = require('fs'); const path = require('path'); const { execSync } = require('child_process');

const FPS = 30, W = 1920, H = 1080, QUALITY = 92;
const TOTAL = Number(process.env.TOTAL_FRAMES || 1200);
const FRAMES = '/tmp/frames';

const browser = await puppeteer.launch({
  headless: 'new',
  executablePath: '/root/.cache/puppeteer/chrome/linux-149.0.7827.22/chrome-linux64/chrome', // P9
  args: ['--no-sandbox','--disable-setuid-sandbox','--autoplay-policy=no-user-gesture-required',
         '--allow-file-access-from-files','--font-render-hinting=none','--force-color-profile=srgb']
});
const page = await browser.newPage();
await page.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
await page.goto('file:///root/anim/index.html', { waitUntil: 'load' });
await page.evaluate(() => window.__ready);          // videos have metadata
await page.evaluate(() => document.getAnimations().forEach(a => a.pause()));

fs.mkdirSync(FRAMES, { recursive: true });
const t0 = Date.now();
for (let i = 0; i < TOTAL; i++) {
  const ms = (i * 1000) / FPS;
  await page.evaluate((ms) => {
    window.__setShot(ms);
    document.getAnimations().forEach(a => { a.pause(); a.currentTime = ms; });  // re-query each frame
    document.querySelectorAll('video').forEach(v => {
      if (v.duration) { v.pause(); v.currentTime = (ms / 1000) % v.duration; }
    });
  }, ms);
  const fp = path.join(FRAMES, `f_${String(i).padStart(5,'0')}.jpg`);
  await page.screenshot({ path: fp, type: 'jpeg', quality: QUALITY });
  if (i % 100 === 0) console.log(i, `${((Date.now()-t0)/1000).toFixed(1)}s`);
}
await browser.close();

execSync(['ffmpeg','-y','-framerate',FPS,'-i',`${FRAMES}/f_%05d.jpg`,
  '-c:v','libvpx-vp9','-b:v','0','-crf','26','-pix_fmt','yuv420p',
  '-an','/root/anim/out/motion.webm'].join(' '), { stdio: 'inherit' });
fs.rmSync(FRAMES, { recursive: true });   // P10 — free disk immediately
```

Measured on this server: **~150–200 ms/frame at 1080p JPEG q92** → 1200 frames ≈ 3–4 min. Run it `background=true, notify_on_complete=true` so it can't be killed by a foreground timeout.

## Visual grammar (why the clips read as "designed" instead of "PowerPoint")

Established for Evenna's 中文科普/口播 B-roll on this project. Reuse the component set rather than inventing per video:

| Shot type | Construction | Use |
|---|---|---|
| 章节卡 | huge Chinese title + oversized ghost number + shot no. / timecode top-left | chapter open |
| 数字 | 4 large numbers ticking 0→N | money, counts, hours |
| 对撞 | two columns + a single vertical rule between; opposing labels | A vs B tradeoff |
| 清单 | numbered rows, 1–2 rows flipped to accent red | process steps |
| 架构图 | stacked layer blocks, middle band in accent, 2–3 return arrows drawn on sequentially | model/system diagrams |
| 条形 | ratio bars for capacity/quota comparisons | memory, cost, limits |
| 实拍标注 | footage + red dot + leader line + label anchored to a point in frame | quote a real moment |
| 金句 | one line, accent bar behind the key clause | thesis sentence |
| 收束卡 | large question + signature rule | ending |

Rules that made it cohesive:
- **One easing curve for the whole film** (e.g. `cubic-bezier(.16,.84,.34,1)`); every element uses it, varying only duration. Mixed easings read as amateur.
- **Mono micro-typography for metadata** (timecode, shot no., units) against one serif/sans display face.
- **Directional scrim**: dark only on the side where the text sits, transparent over the subject. Never a uniform full-frame veil — it kills the footage (see P11).
- **Mask reveal** (`clip-path: inset()` or `scale` under an overflow-hidden parent) instead of fades for footage intros — one horizontal wipe, 400–600ms.
- **Accent color used once or twice per shot**, never as a general tint.

## QA checklist before delivering

1. 3-frame probe at 0 / mid / end — file sizes 200KB–2MB (see SKILL.md "Verifying a Frame Has Content").
2. Luminance spread on a footage region of a captured frame (P11) — flat 12–15 means the scrim ate the video.
3. `ffprobe` the output: duration matches `TOTAL/FPS`, `pix_fmt yuv420p`, no audio stream if it's B-roll.
4. Ship both the MP4/WebM **and** the page URL — the page is the deliverable the user will ask to tweak.
