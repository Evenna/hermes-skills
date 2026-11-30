# WebGL Fluid + MediaPipe — Browser Console Debug Playbook

Paste these snippets into DevTools console to diagnose issues without guessing.

## 1. Check all exposed internals are in place

```js
JSON.stringify({
  hasFluidGL:     !!window._fluidGL,
  hasPointers:    !!window.pointers,
  hasFluidCanvas: !!window.fluidCanvas,
  hasUpdateDown:  !!window.updatePointerDownData,
  hasWebcamHook:  !!window._webcamUpdateDye,
  hasWebcamTex:   !!window._webcamTexture,
  pointersLen:    window.pointers ? window.pointers.length : -1,
  glType:         window._fluidGL ? window._fluidGL.constructor.name : 'null',
})
```

Expected after camera start:
- `hasFluidGL: true`, `glType: "WebGL2RenderingContext"`
- `hasWebcamHook: true`, `hasWebcamTex: true`

## 2. Verify deployed file is not stale (cache buster)

```js
fetch('/WebGL-Fluid-Simulation/hand-fluid.js?nc=' + Date.now())
  .then(r => r.text())
  .then(t => {
    console.log({
      first200:    t.substring(0, 200),
      hasFlipY:    t.includes('UNPACK_FLIP_Y'),
      hasMoved:    t.includes('ptr.moved'),
      hasColorBoost: t.includes('COLOR_BOOST'),
    });
  });
```

## 3. Check what applyInputs actually checks (root cause of "gesture not working")

```js
// This tells you the real trigger condition
window.applyInputs ? window.applyInputs.toString() : 'not exposed'
// If not exposed, fetch script.js and search for applyInputs
fetch('/WebGL-Fluid-Simulation/script.js?nc='+Date.now())
  .then(r=>r.text())
  .then(t=>{
    const idx = t.indexOf('function applyInputs');
    console.log(t.substring(idx, idx+300));
  });
```

**Key insight from WebGL-Fluid-Simulation:** `applyInputs` checks `p.moved`, NOT `p.down`.
Setting `ptr.down = true` does nothing. Must set `ptr.moved = true`.

## 4. Read updatePointerMoveData to understand when moved=true is set

```js
window.updatePointerMoveData.toString()
```

Check the last line — usually:
`pointer.moved = Math.abs(pointer.deltaX) > 0 || Math.abs(pointer.deltaY) > 0;`

This means if finger barely moves (delta rounds to 0), `moved` stays false.
Fix: always force `ptr.moved = true` after calling `updatePointerMoveData`.

## 5. Check display shader for webcam uniforms

```js
fetch('/WebGL-Fluid-Simulation/script.js?nc='+Date.now())
  .then(r=>r.text())
  .then(t=>{
    const idx = t.indexOf('uWebcam');
    console.log('uWebcam found:', idx > -1);
    if (idx > -1) console.log(t.substring(idx-20, idx+200));
  });
```

## 6. Check update() hook is present

```js
fetch('/WebGL-Fluid-Simulation/script.js?nc='+Date.now())
  .then(r=>r.text())
  .then(t=>{
    const idx = t.indexOf('_webcamUpdateDye');
    console.log('hook found:', idx > -1, t.substring(idx-30, idx+80));
  });
```

## 7. Install global error catcher before clicking camera button

```js
window._errs = [];
window.addEventListener('error', e => {
  window._errs.push(e.message + ' @ ' + e.filename + ':' + e.lineno);
});
// After clicking start:
// setTimeout(() => console.log(JSON.stringify(window._errs)), 5000);
```

## 8. Check video readyState

```js
// After camera starts:
document.querySelector('video').readyState
// Must be >= 2 (HAVE_CURRENT_DATA) before texImage2D works
```

## 9. Verify v1 subdirectory has the window.* expose block

When using a `v1/` subdirectory restored from an earlier commit, the expose block at the bottom of `script.js` may be missing if it was only added after that commit.

```js
// Run this on the /v1/ page URL:
JSON.stringify({
  pointers:    !!window.pointers,
  fluidCanvas: !!window.fluidCanvas,
  updateDown:  !!window.updatePointerDownData,
  prototype:   !!window.pointerPrototype,
})
// All must be true — if any is false, append the expose block to v1/script.js
```

The expose block that must be at the bottom of `v1/script.js`:
```js
window.updatePointerDownData = updatePointerDownData;
window.updatePointerMoveData = updatePointerMoveData;
window.updatePointerUpData   = updatePointerUpData;
window.pointerPrototype      = pointerPrototype;
window.pointers              = pointers;
window.fluidCanvas           = canvas;
```

**Why this fails silently**: `injectIntoFluid()` opens with `if (!window.fluidCanvas) return` — no error, no warning, just zero effect every frame. The overlay skeleton still draws (it doesn't need these), so hand detection appears to be "working" but nothing happens to the fluid. This is a particularly nasty silent failure.

## 10. Verify copyProgram is exposed (dye-warp mode)

```js
// Required for webcam→dye blit via shader
typeof window._fluidCopyProgram === 'function' ? 'ok' : 'MISSING — add window._fluidCopyProgram = () => copyProgram to script.js'
```

## 11. Diagnose overexposure / blinding white wash

Overexposure (full white screen) almost always means **UNSIGNED_BYTE data was written directly to a HALF_FLOAT dye texture** via `texImage2D`. Check:

```js
// Has the dye-warp blit mode been set up with copyProgram?
!!window._fluidCopyProgram()  // should be a Program object, not null/undefined
```

If `_fluidCopyProgram` is missing and you see `texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, ...)` writing to `dye.read.texture` directly — that's the bug. UNSIGNED_BYTE 0–255 values interpreted as HALF_FLOAT produce values in the thousands, blowing out the display.

## 12. Diagnose sampleCanvas context loss after size reset

```js
// Test if context is alive:
const sc = document.querySelector('#sampleCanvas') || window._sampleCanvas;
if (sc) {
  const ctx = sc.getContext('2d');
  ctx.fillRect(0, 0, 1, 1);
  console.log('context ok');
} else {
  console.log('cannot find sampleCanvas');
}
```

If resizing `sampleCanvas.width` in the per-frame function, the context resets every frame. Fix: create with fixed dimensions once, never reassign `.width`/`.height`.

## Common failure modes and their console signatures

| Symptom | What to check | Fix |
|---------|--------------|-----|
| Camera opens, no fluid effect | `applyInputs` source — check if `p.moved` or `p.down` | Force `ptr.moved = true` |
| Hand skeleton visible but zero splats — no errors | `window.pointers` and `window.fluidCanvas` undefined | Add expose block to v1/script.js |
| Video upside-down | shader `camUv` Y-flip | Add `1.0 - vUv.y` in shader; OR in canvas: `translate(0,sh); scale(1,-1)` before drawImage |
| Black background instead of webcam | `_webcamTexture` null? Hook missing? | Check steps 1+6 |
| Entire screen white / overexposure | `texImage2D` into HALF_FLOAT dye | Switch to `copyProgram` blit (step 10) |
| Gesture distortion disappeared | `sampleCanvas` size resetting per-frame | Fix: init once with fixed size, never reassign `.width` |
| Colors invisible | `COLOR_BOOST` too low | Set to ~1.2; do NOT use 10-12× in this engine |
| `Hands is not defined` | CDN script not loaded | Check `loadScript` timing |
| `Camera is not defined` | Use `window.Camera` not bare `Camera` | `new window.Camera(...)` |
| Black screen, no JS errors | First error swallowed | Use `window._errs[]` interceptor (step 7) |
| GitHub Pages shows old behavior after push | Browser/CDN caching | Add `?v=COMMITHASH` to script tags; tell user Ctrl+Shift+R |
