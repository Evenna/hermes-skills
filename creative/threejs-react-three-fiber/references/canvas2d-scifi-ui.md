# Canvas 2D Sci-Fi UI (reference — absorbed from canvas2d-scifi-ui)

> Absorbed into `threejs-react-three-fiber` as a reference. Use when building a
> Canvas 2D sci-fi HUD / archive UI: black bg, wireframe panels, stacked 3D
> cards, dot arrays, fold-tab labels (Evans-home and similar dark-terminal
> interactive pages). Companion spec: `canvas2d-scifi-archive-panel.md`.

## Canvas 2D Sci-Fi UI

## Visual Language (Evans / ARCHIVE SYSTEM style)

All rendering on a `<canvas>` via Canvas 2D API. **No DOM cards, no CSS grid** — user corrected this explicitly when the DOM grid approach was used. The aesthetic:

- **Black background** `#000` (pure black)
- **White wireframe only** — `rgba(255,255,255,x)` strokes, no colour accents
- **Angled background grid** — diagonal lines, opacity ~0.04–0.06
- **Scattered pixel dots** — ~120 fixed dots using `Math.sin(i*91.37)` pattern
- **Dashed connection lines** — `setLineDash([3D, 5D])` between panels

## Core Panel Primitives

### Fold-tab label (signature element)
```js
ctx.beginPath();
ctx.moveTo(x, y);
ctx.lineTo(x + w * 0.34, y);
ctx.lineTo(x + w * 0.39, 16 * D);
ctx.lineTo(x, 16 * D);
ctx.closePath();
ctx.stroke();
// Text inside fold-tab: "■ ARC-001"
```

### Dot array (animated breathing)
```js
function drawDots(ctx, x, y, cols, rows, alpha, D) {
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const a = alpha * (0.4 + Math.sin(c * 0.7 + r * 1.3 + arcT * 0.8) * 0.3);
      ctx.fillStyle = `rgba(255,255,255,${a})`;
      ctx.fillRect(x + c * 6 * D, y + r * 7 * D, 1.1 * D, 3.5 * D);
    }
  }
}
```

### Concentric ellipses (image-sense fill)
```js
for (let i = 0; i < 6; i++) {
  ctx.beginPath();
  ctx.ellipse(cx, cy, (32 + i*13)*D, (15 + i*7)*D, -0.32, 0, Math.PI*2);
  ctx.stroke();
}
```

## Layout: 3D Stacked Archive

Canonical Evans archive layout — left stack of 15 cards, right multi-panel display.

**Stack params:**
```js
const stackX = W * 0.08;
const stackY = H * 0.22;
const dX     = 16 * D;   // horizontal offset per card
const dY     = 10 * D;   // vertical offset per card
const cardW  = 260 * D;
const cardH  = 162 * D;
```

**Right panels (static decorative + main display):**
```js
panel(W*0.43, H*0.02, 320*D, 80*D,  0.38)  // top-right small
panel(W*0.46, H*0.10, 420*D, 270*D, 0.62)  // main display — click fills here
panel(W*0.67, H*0.38, 280*D, 170*D, 0.42)  // right overlay
panel(W*0.47, H*0.63, 420*D, 210*D, 0.30)  // bottom large
panel(W*0.76, H*0.67, 240*D, 150*D, 0.44)  // bottom-right small
```

**Card alpha progression (0→N, top card brightest):**
```js
const baseA = 0.08 + i * 0.038;
// i=0: 0.08 (dim, back of stack)
// i=14: ~0.61 (bright, top of stack)
```

## Interaction

```js
// Hover: scan top-to-bottom
for (let i = SCENES.length - 1; i >= 0; i--) {
  const x = stackX + i * dX;
  const y = stackY + i * dY;
  if (mx >= x && mx <= x + cardW && my >= y && my <= y + cardH) { hit = i; break; }
}

// Click: toggle selection; main panel fills with scene detail
arcSelected = arcSelected === arcHover ? -1 : arcHover;
```

## Transition: Terminal → Archive

**Hard cut — no fade, no delay.** User explicitly corrected the fade approach.

```js
// WRONG (causes pause):
term.style.transition = 'opacity 0.7s ease';
term.style.opacity = '0';
setTimeout(() => { term.remove(); enterStage2(); }, 750);

// CORRECT (instant cut):
setTimeout(() => {
  term.remove();
  layer.style.display = 'none';
  enterStage2();
  resolve();
}, STREAM_DURATION);
```

## Pitfalls

1. **DOM grid rejected** — user corrected CSS grid approach; always use Canvas 2D for this project's archive room.
2. **Reference HTML = exact spec** — when user sends reference HTML, extract panel positions, alpha values, and primitive functions verbatim before writing any code.
3. **`document` error in Node syntax check** — `node --input-type=module < file.js` throws `ReferenceError: document is not defined`; this is expected. Only fail on `SyntaxError`.
4. **Duplicate function declarations** — when replacing archive blocks, grep for old `enterStage2` / `initArchive` stubs from previous versions and remove them first or get `SyntaxError: Identifier already declared`.
5. **DPR scaling** — all coordinates must multiply by `D = arcDPR`. Set `canvas.width = Math.round(W * D)` and `canvas.style.width = W + 'px'`.
6. **GitHub Pages CDN cache** — JS files cached by filename. Always copy to new versioned filename (`main.vN.js`) and update `index.html` reference. Poll with curl until live.

## Versioning Workflow

```bash
cp main.vN.js main.v(N+1).js
sed -i 's/main\.vN\.js/main.v(N+1).js/g' index.html
git add main.v(N+1).js index.html
git commit -m "feat: v(N+1) — description"
git push
for i in $(seq 1 8); do
  sleep 15
  r=$(curl -s "https://evenna.github.io/evans-home/" | grep "main\.v")
  echo "[$i] $r"
  [[ "$r" == *"v(N+1)"* ]] && break
done
```

## References

- `references/archive-panel-reference.md` — annotated breakdown of user's reference HTML (panel positions, alpha ladder, exact primitive code)
