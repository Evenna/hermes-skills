# Archive / File-Browser Selection UI Pattern

## Context
Evans-home redesign (June 2026): user replaced the "data stream + narrative" flow with an "archive / file selection" interaction model — browsing through labeled dossiers/cards to pick a scene.

User confirmed intent: **3D effect, archive/dossier card selection, isometric stacked panels, Canvas 2D.**

---

## When the Reference Image Is Unavailable

If the reference image arrives as grayscale (R=G=B, all ~160–220) or can't be parsed:

1. **Do NOT attempt to analyze it** — it's broken, move on immediately.
2. Ask the user to either: (a) re-send from their local machine, or (b) upload to GitHub and provide the raw URL.
3. If still unavailable, ask for **a verbal description in 3–5 words** of the key visual impression, e.g. "像侦探档案袋" / "像OS文件系统" / "像博物馆目录".
4. Then confirm your interpretation before writing code: 「你是说类似 X 风格的 3D 档案选择界面吗？」
5. Never start building from assumption on a visual-heavy request like "完全复刻".

---

## Implemented: Canvas 2D Isometric Archive (Evans, June 2026)

This is the **actual working implementation** used in `/root/evans-home/`. Use this as the template for future Canvas 2D archive UIs.

### Visual Description
- Black background (`#000`)
- Left side: 15 cards stacked isometrically (each offset +13px X, +8px Y)
- Right side: large "main panel" showing detail of hovered/active card
- White wireframe lines only — no fills, no color (except status badges)
- Each card has: outer rect border, top-tab (折角 tag), code label, title, dots, inner content rect
- Cards appear sequentially (stagger animation, 0.10s interval per card)
- Hover: right-side main panel updates to show hovered card detail
- Connection lines (dashed) link stack to main panel

### Key Layout Numbers
```js
// Stack (left)
sX = W * 0.08;   // stack origin X (% of canvas width)
sY = H * 0.20;   // stack origin Y
sDx = 13 * DPR;  // per-card X offset (isometric step)
sDy = 8  * DPR;  // per-card Y offset
cW  = 240 * DPR; // card width
cH  = 148 * DPR; // card height

// Main panel (right)
mX = W * 0.50;
mY = H * 0.10;
mW = 390 * DPR;
mH = 240 * DPR;
```

### Architecture Pattern
```
archiveTick(ts) → updates cardStates[].revealT / hoverT (lerp)
               → drawArchive()
                    → background grid + scatter dots
                    → stacked cards (bottom to top, increasing alpha)
                    → main panel (topmost card, or hovered card)
                    → connection lines
                    → header text

mousemove: hit-test against stacked cards (top-to-bottom order), set archiveHover
click: onArchiveClick() — trigger scene open
```

### Card State Object
```js
const cardStates = panels.map(() => ({
  revealT: 0,  // 0→1, drives alpha. Stagger: target=1 only after archiveTime > i*0.10
  hoverT:  0,  // 0→1, lerp to 1 when hovered, drives glow fill + border weight
}));
```

### `drawCard()` recipe
```js
function drawCard(ctx, x, y, w, h, panel, alpha, hoverT, D, isBig) {
  // 1. Outer rect border (white, alpha-driven)
  ctx.strokeStyle = `rgba(255,255,255,${alpha})`;
  ctx.strokeRect(x, y, w, h);

  // 2. Folded-corner tab (折角标签)
  const tagW = w * 0.36, tagH = 15 * D;
  ctx.beginPath();
  ctx.moveTo(x, y); ctx.lineTo(x + tagW, y);
  ctx.lineTo(x + tagW + 5*D, y + tagH);
  ctx.lineTo(x, y + tagH);
  ctx.closePath(); ctx.stroke();

  // 3. Hover fill (linear gradient glow)
  if (hoverT > 0.05) { /* gradient fill */ }

  // 4. Code label top-left: "■ ARC-001"
  // 5. If big: sub-title, main title (EB Garamond 22px), status badge, dot-matrix, inner rect
  // 6. If small: just label + status text + dots
}
```

### Dot-matrix decoration
```js
function drawDots(ctx, x, y, cols, rows, alpha, D) {
  for (let r = 0; r < rows; r++)
    for (let c = 0; c < cols; c++) {
      const a = alpha * (0.4 + Math.sin(c*0.7 + r*1.3 + archiveTime*0.8) * 0.3);
      ctx.fillStyle = `rgba(255,255,255,${a})`;
      ctx.fillRect(x + c*6*D, y + r*7*D, 1.1*D, 3.5*D);
    }
}
```

### Hit testing (mousemove)
```js
// Test top-to-bottom (i = N-1 downto 0) so topmost card wins
for (let i = N-1; i >= 0; i--) {
  const x = sX + i*sDx, y = sY + i*sDy;
  if (mx >= x && mx <= x+cW && my >= y && my <= y+cH) { hit = i; break; }
}
```

---

## Design References in this Category

### Black-and-white wireframe / scan-line aesthetic (implemented ↑)
- Pure black bg, white lines only, isometric stacked panels
- Monochrome with status-color exceptions (amber for '机密', green for '进行中')
- Canvas 2D — no Three.js needed for this look

### FBI-dossier / redacted archive aesthetic
- Dark background (near-black), manila folder colors (#c8a06e), red CLASSIFIED stamps
- Typewriter or courier font for labels
- Cards with corner dog-ears, paper texture overlays

### Luxury editorial file-browser
- Two-column layout: left sidebar (index) + right main area (card grid)
- Dark luxury palette (Evans: `#07080a` bg, `#c8a96e` gold, `#e8e6e0` text)
- Hover: gold border hairline appears, card lifts (translateY -4px)

### OS-style file grid
- Files as icon+label grid, like Finder or Explorer
- Right-click context menu for interactions

---

## 3D Archive Effect Techniques

### 1. Canvas 2D Isometric Stack (implemented — see above)
No perspective matrix, just fixed X/Y offsets. Looks 3D because of layering + alpha.
Advantage: simple, fast, full control, easy hit testing.

### 2. CSS 3D Card Stack / Spread
```css
.card-stack { perspective: 1200px; }
.card {
  transform-style: preserve-3d;
  transform: rotateY(calc(var(--i) * 8deg)) translateZ(calc(var(--i) * -20px));
}
.card-stack:hover .card {
  transform: rotateY(calc(var(--i) * 20deg)) translateX(calc(var(--i) * 60px));
}
```

### 3. Three.js 3D File Gallery
Cards float as 3D planes. Camera orbits or user drags.
- Each card = `PlaneGeometry` with scene texture
- Good for: high-art, gallery/museum aesthetic

### 4. CSS flip-to-open
```css
.card-inner { transform-style: preserve-3d; transition: transform 0.6s; }
.card:hover .card-inner { transform: rotateY(180deg); }
.card-front, .card-back { backface-visibility: hidden; }
.card-back { transform: rotateY(180deg); }
```

### 5. GSAP 3D card fan
```js
gsap.to(".card", {
  rotationY: (i) => (i - 7) * 12,
  z: (i) => -Math.abs(i - 7) * 30,
  x: (i) => (i - 7) * 80,
  stagger: 0.05,
  ease: "power3.out"
});
```

---

## Evans-Specific Constraints
- 15 scenes (S01–S15), each with title and gold quote
- S15 intentionally blank/silent
- Color palette: bg `#07080a` / text `#e8e6e0` / gold `#c8a96e` / dark-gold `#6a5830` / teal `#3a6a5a` / amber `#b8823a`
- No red, no emoji
- Font: EB Garamond (emotional) + Space Grotesk (structural) + JetBrains Mono (data)
- Code: `/root/evans-home/` — `index.html`, `main.js`, `style.css`
- Pages: https://evenna.github.io/evans-home/
- `archiveLocked=true` until Evans finishes speaking; `unlockArchive()` enables hover/click
- `restartIntro()` must reset: cancel RAF, reset archiveTime/archiveHover/cardStates, set archiveLocked=true

---

## CSS for Canvas Container
```css
#archive-canvas {
  position: absolute;
  inset: 0;
  display: block;
}
/* stage2 wrapper */
#stage2 { position: fixed; inset: 0; z-index: 50; opacity: 0; pointer-events: none; transition: opacity 0.8s; }
#stage2.visible { opacity: 1; pointer-events: all; }
```

---

## Workflow: "完全复刻" requests

1. Get the reference image working (see "When Reference Image Unavailable" above)
2. Identify which 3D technique type it uses (CSS stack / Canvas 2D / Three.js / flip / scroll)
3. Confirm in one sentence: 「是[X类型]的效果对吗？」
4. Build → push to GitHub → provide http://9.135.56.14:PORT preview link
5. Screenshot → push raw URL to GitHub for backup

---

## CRITICAL PITFALLS

### Standalone test page vs. main.js ES module scope
When functions are defined inside an ES module (`type="module"` script), they are NOT
accessible from `window` or the browser console by default.
**Fix:** Explicitly expose them at DOMContentLoaded:
```js
document.addEventListener('DOMContentLoaded', () => {
  window.__initArchive   = initArchive;
  window.__unlockArchive = unlockArchive;
  window.__enterStage2   = enterStage2;
});
```
And for console-driven testing, build a **standalone test HTML** that inlines the archive
logic without importing from main.js. This avoids module scope, missing DOM elements
(stage1, avatar-canvas etc.), and import errors.

### Canvas DPR / size not set before initArchive runs
If `initArchive()` is called before the canvas is in the DOM or before the stage is visible,
the canvas `width`/`height` will be 300×150 (browser default). Always call `initArchive()`
AFTER the stage element is visible:
```js
// BAD: calls initArchive() then makes visible
initArchive();
stage2.classList.add('visible');

// GOOD: make visible first, then init with a short delay
stage2.classList.add('visible');
setTimeout(() => initArchive(), 100);
```

### Verifying canvas content from the browser console
```js
const c = document.getElementById('archive-canvas');
const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data;
let nz = 0;
for (let i=0; i<d.length; i+=4) if(d[i]>5||d[i+1]>5||d[i+2]>5) nz++;
console.log(`canvas ${c.width}x${c.height}, nonzero: ${nz}`);
// If nz=0 and canvas is 300x150 → DPR/size was never set → initArchive didn't run
// If nz>0 → rendering is happening
```

### Extracting canvas screenshot without Puppeteer
When Puppeteer is not installed but you need a PNG preview:
```js
// In browser console — saves base64 to a variable then POST it, or read it manually
const dataUrl = document.querySelector('#archive-canvas').toDataURL('image/png');
// Then in terminal:
python3 -c "
import re, base64
with open('/path/to/saved-output.txt') as f: content = f.read()
m = re.search(r'data:image/png;base64,([A-Za-z0-9+/=]+)', content)
with open('/tmp/preview.png','wb') as out: out.write(base64.b64decode(m.group(1)))
"
```
Use `browser_console(expression=...)` to get the dataUrl, which is auto-saved to
`/tmp/hermes-results/<tool_id>.txt`. Then use the terminal python3 snippet above.
