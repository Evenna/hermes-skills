# Archive Panel Reference — User's Exact Spec

Source: user sent `message.txt` containing complete reference HTML for the "3D Archive UI".
This is the canonical visual target for the Evans archive room.

## Key Observations from Reference HTML

### Background grid
```js
ctx.strokeStyle = "rgba(255,255,255,0.055)";
const step = 56 * DPR;
// Diagonal lines: moveTo(i*step, H*0.08) → lineTo(i*step + W*0.35, H)
// Horizontal-ish: moveTo(0, H*0.22 + j*step*0.72) → lineTo(W, H*0.1 + j*step*0.72)
```

### Static panel layout (exact positions from reference)
```js
// Left stack: 24 cards, leftX=W*0.13, leftY=H*0.26, step dX=15*DPR, dY=9*DPR
// cardW=250*DPR, cardH=155*DPR, alpha ladder: 0.13 + i*0.013

// Right main: mainX=W*0.46, mainY=H*0.13, mainW=390*DPR, mainH=250*DPR, a=0.72
// Top panel:  W*0.43, H*0.03, 300*DPR, 92*DPR, a=0.45
// Overlay:    W*0.66, H*0.35, 270*DPR, 160*DPR, a=0.55
// Bot main:   W*0.47, H*0.62, 390*DPR, 200*DPR, a=0.38
// Bot small:  W*0.75, H*0.66, 230*DPR, 140*DPR, a=0.52
```

### Connection lines (exact coords)
```js
line(W*0.17, H*0.12, W*0.62, H*0.36, 0.42);
line(W*0.24, H*0.14, W*0.78, H*0.43, 0.34);
line(W*0.32, H*0.22, W*0.52, H*0.24, 0.32);
line(W*0.38, H*0.44, W*0.79, H*0.75, 0.28);
```

### Panel inner content (reference `panel()` function)
```js
// Fold-tab: 0→w*0.34, w*0.39→16px height
// Text at 10px, 12px: "■ PANEL 021", "NAVIGATOR 288 A"
// smallBars (dot array): x+14px, y+55px, 17 cols, 3 rows
// Inner rect: x+14px, y+h*0.48, w-28px, h*0.34
// Micro dots: [w*0.55, h*0.62] and [w*0.78, h*0.72]
```

### Image field (drawImageLikeField)
```js
// Radial gradient: center 0.22 → edge 0
// 7 concentric ellipses, tilt -0.35 rad
// ~60 random scatter dots at 0.18 alpha
```

### smallBars (dot array) — exact reference
```js
function smallBars(x, y, cols=18, rows=4, a=0.45) {
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const alpha = a * (0.45 + Math.random() * 0.55);  // NOTE: random, not sin
      ctx.fillStyle = `rgba(255,255,255,${alpha})`;
      ctx.fillRect(x + c*6*DPR, y + r*7*DPR, 1.1*DPR, 3.8*DPR);
    }
  }
}
// Evans version uses sin() instead of random() for deterministic animation
```

## Adaptation Notes for Evans

- Reference uses 24 stack cards; Evans uses 15 (one per scene S01–S15)
- Reference stack alpha: `0.13 + i*0.013`; Evans: `0.08 + i*0.038` (steeper contrast)
- Reference `dX=15*DPR, dY=9*DPR`; Evans `dX=16*D, dY=10*D`
- Evans replaces random dots with `sin()` for smooth animation
- Evans main panel switches content on click; reference is static
