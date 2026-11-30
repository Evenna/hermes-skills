---
name: mediapipe-gesture-webgl
description: "Add MediaPipe Hands camera gesture control to existing WebGL/Canvas projects — fingertip tracking drives particle systems, fluid simulations, or any pointer-based effect."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [MediaPipe, WebGL, gestures, particles, fluid, camera, creative-coding, interactive]
    related_skills: [threejs-react-three-fiber, pixijs, p5js]
---

# MediaPipe Hands → WebGL Gesture Control

Add real-time hand/finger tracking to any existing WebGL canvas project (fluid simulation, particles, Three.js, PixiJS, etc.) without touching the core rendering engine. Each extended fingertip becomes an independent pointer.

## When to use this skill

- User wants「摄像头手势控制」/ camera gesture interaction with a visual effect
- User says「手经过的地方有特效」/ "where the hand passes, effects appear" — classic TouchDesigner paradigm
- Replacing or augmenting mouse/touch input with hand tracking
- Adding hands-free interaction to an existing canvas/WebGL demo
- Interactive art installation or demo that needs body input
- User asks to recommend or find hand gesture visual effect demos for reference

When the user asks for **demo inspiration or reference**, load `references/gesture-visual-demos-verified.md` for a curated list of verified working URLs (flow field, particles, fire, full production demos). Do NOT re-search from scratch — the list is already vetted.

## Core architecture: the thin shim pattern

**Never modify the rendering engine core.** Instead:

1. **Expose** the engine's internal pointer API to `window` (6 lines added to the engine)
2. **Write a separate `hand-fluid.js`** (or `hand-controller.js`) that loads MediaPipe via CDN, reads camera frames, and calls the exposed pointer API

This keeps diffs minimal and the original code intact.

## Step 1 — Expose the engine's pointer internals

Find these functions/variables in the engine source and add to `window` **at the bottom** of the engine script:

```js
// Add to bottom of existing engine script (e.g. script.js)
window.updatePointerDownData = updatePointerDownData;
window.updatePointerMoveData = updatePointerMoveData;
window.updatePointerUpData   = updatePointerUpData;
window.pointerPrototype      = pointerPrototype;
window.pointers              = pointers;       // array ref — same object, not a copy
window.fluidCanvas           = canvas;         // rename if 'canvas' would conflict
```

**Pitfall:** `const canvas` declared in the engine is NOT on `window` automatically. Must explicitly assign as `window.fluidCanvas = canvas`.

**Pitfall:** `pointers` is an array reference — assigning to `window.pointers` gives the controller direct access to the live array. No sync needed.

## Step 2 — MediaPipe CDN loading

Load lazily (only when camera is activated) to avoid blocking page load:

```js
async function initMediaPipe() {
  if (typeof Hands === 'undefined') {
    await loadScript('https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js');
    await loadScript('https://cdn.jsdelivr.net/npm/@mediapipe/camera_utils/camera_utils.js');
  }

  handsModel = new Hands({
    locateFile: (file) =>
      `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`
  });

  handsModel.setOptions({
    maxNumHands: 2,
    modelComplexity: 1,
    minDetectionConfidence: 0.7,
    minTrackingConfidence: 0.6,
  });

  handsModel.onResults(onHandResults);

  const camera = new window.Camera(videoEl, {
    onFrame: async () => { await handsModel.send({ image: videoEl }); },
    width: 640, height: 480,
  });
  camera.start();
}

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const s = document.createElement('script');
    s.src = src; s.onload = resolve; s.onerror = reject;
    document.head.appendChild(s);
  });
}
```

**CDN note:** Use unpinned (latest) URLs — e.g. `https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js`. Pinned version numbers like `@0.4.1646424915` frequently 404. Also check `window.Camera` (not bare `Camera`) — MediaPipe Camera utils attaches to `window` but the global bare reference is unreliable in some browsers; use `new window.Camera(videoEl, {...})`.

## Step 3 — Finger extension detection

```js
const FINGER_TIPS  = [4, 8, 12, 16, 20];  // thumb → pinky
const FINGER_BASES = [2, 5,  9, 13, 17];

function getExtendedFingers(landmarks) {
  const extended = [];
  for (let i = 0; i < 5; i++) {
    const tip = landmarks[FINGER_TIPS[i]];
    const mid = landmarks[FINGER_TIPS[i] - 1];  // one joint below tip
    let isExtended;
    if (i === 0) {
      // Thumb: x-distance from wrist (y heuristic unreliable for thumb)
      isExtended = Math.abs(tip.x - landmarks[0].x) > 0.08;
    } else {
      // Fingers: tip higher than mid joint in image space (y=0 is top)
      isExtended = tip.y < mid.y - 0.02;
    }
    if (isExtended) extended.push(i);
  }
  return extended;
}
```

## Step 4 — Coordinate mapping

MediaPipe landmarks are normalized `[0, 1]`. The x-axis is **mirror-flipped** relative to what looks natural (0 = left side of webcam frame = right hand side in selfie view).

```js
// In onHandResults:
const fx = 1.0 - tipLm.x;  // flip x to match natural left/right
const fy = tipLm.y;          // y is already top=0 to bottom=1

// Convert to canvas pixel coords for the engine:
const posX = fx * fluidCanvas.width;
const posY = fy * fluidCanvas.height;
```

## Step 5 — Per-finger pointer injection

Each finger gets a stable `id` based on `handIdx * 5 + fingerIdx`, offset by a constant (e.g. 100) to avoid collision with mouse pointer IDs.

```js
const HAND_POINTER_ID_BASE = 100;
const SMOOTHING = 0.5;   // lerp factor (0 = raw, 1 = frozen)
const MIN_MOVE = 0.003;  // minimum normalised movement to trigger splat

function injectFingerIntoFluid(fs) {
  const fc  = window.fluidCanvas;
  const pts = window.pointers;
  const posX = fs.x * fc.width;
  const posY = fs.y * fc.height;

  let ptr = pts.find(p => p.id === fs.id);

  if (fs.active) {
    if (!ptr || fs.justActivated) {
      if (!ptr) { ptr = new window.pointerPrototype(); pts.push(ptr); }
      window.updatePointerDownData(ptr, fs.id, posX, posY);
      ptr.color = fs.color;  // assign per-finger color after down
    } else {
      const dx = Math.abs(fs.x - fs.prevX);
      const dy = Math.abs(fs.y - fs.prevY);
      if (dx > MIN_MOVE || dy > MIN_MOVE)
        window.updatePointerMoveData(ptr, posX, posY);
    }
  } else if (ptr) {
    window.updatePointerUpData(ptr);
    ptr.id = -999;  // orphan — prevents re-find
  }
}
```

## Step 6 — Per-finger color assignment

Fluid engines call `generateColor()` on `updatePointerDownData`. To override with per-finger colors, **set `ptr.color` after calling `updatePointerDownData`**:

```js
const FINGER_FLUID_COLORS = [
  { r: 0.3,  g: 0.05, b: 0.05 },  // thumb  → red
  { r: 0.3,  g: 0.3,  b: 0.02 },  // index  → yellow
  { r: 0.02, g: 0.3,  b: 0.05 },  // middle → green
  { r: 0.02, g: 0.1,  b: 0.35 },  // ring   → blue
  { r: 0.25, g: 0.02, b: 0.35 },  // pinky  → purple
];
```

Colors are in the engine's low-scale format (0.0–0.3 range, not 0–1) — check how `generateColor()` scales its output in the target engine.

## Step 7 — UI chrome

Minimal floating button + mini camera preview + skeleton overlay canvas:

```js
// Status badge (bottom-left)
const statusEl = document.createElement('div');
Object.assign(statusEl.style, {
  position: 'fixed', bottom: '20px', left: '20px',
  background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(8px)',
  border: '1px solid rgba(255,255,255,0.15)',
  color: '#fff', fontFamily: 'monospace', fontSize: '13px',
  padding: '8px 14px', borderRadius: '8px', zIndex: '999',
  cursor: 'pointer',
});
statusEl.textContent = '📷 启用手势控制';
statusEl.addEventListener('click', toggleCamera);
document.body.appendChild(statusEl);
```

Draw skeleton on a mirrored overlay canvas (same position as the video preview, with `transform: scaleX(-1)` on video for natural selfie view).

## HTML integration

Just add the controller script **after** the engine script:

```html
<script src="./script.js"></script>
<script src="./hand-fluid.js"></script>
```

No changes to existing HTML structure needed.

## Pitfalls

- **`window.Camera` not bare `Camera`** — MediaPipe Camera utils CDN attaches to `window.Camera`, but `new Camera(...)` bare reference may be undefined in some browsers. Always use `new window.Camera(videoEl, {...})`.
- **`ptr.down` lifecycle bug** — if using a `justActivated` flag, the second frame after activation must call `updatePointerMoveData`, not `updatePointerDownData` again. A common bug: `justActivated` stays true for two frames → second `updatePointerDownData` call resets `ptr.down = false` → engine skips the pointer. Fix: clear `fresh`/`justActivated` after the first Down call, only call Down once per finger appearance.
- **Stale pointer zombie** — if a finger disappears but its `fingerState` entry is never deleted, the old pointer stays active forever (zombie). Use a `seenKeys` Set per frame: after processing all visible fingers, delete any `fingerState` entries whose key is not in `seenKeys` and call `updatePointerUpData` on them.
- **canvas` global not on `window`** — `const canvas` in an engine file is module-scoped. Must be manually exposed: `window.fluidCanvas = canvas;`. Using just `canvas` in the controller script will throw ReferenceError.
- **`pointers` array must be the same reference** — `window.pointers = pointers` assigns the reference. `new pointerPrototype()` pushed into `window.pointers` is the same array the engine iterates — works correctly.
- **x-axis flip** — MediaPipe's `x=0` is the camera's left edge. For selfie/mirror view, use `fx = 1.0 - tipLm.x` so moving your right hand moves the effect on the right side of screen.
- **Thumb extension heuristic** — y-based detection fails for thumb (it moves laterally). Use `|tip.x - wrist.x| > 0.08` instead.
- **Color override** — calling `updatePointerDownData` internally calls `generateColor()` and sets `ptr.color`. To use per-finger colors, re-assign `ptr.color` immediately after the call.
- **justActivated flag** — on the first frame a finger becomes active, call `updatePointerDownData` not `updatePointerMoveData`. Without this, the first frame tries to move a never-initialized pointer and produces a splat from (0,0).
- **Camera permission UX** — browser blocks `getUserMedia` on non-HTTPS origins (except localhost). GitHub Pages serves HTTPS — fine. A plain `http://` LAN URL will silently fail; the browser won't even show a permission prompt.
- **HTTPS requirement for MediaPipe** — same as above. Always test on GitHub Pages or a local HTTPS dev server.

## Advanced: Webcam pixels as the dye buffer — gesture warps the video itself (correct architecture)

This is the **right** architecture when the user wants "扭曲视频颜色" (warp/distort the camera image). It is **fundamentally different** from "overlay colors on top of the camera."

**Key insight:** the fluid engine's `dye` framebuffer IS what gets displayed. If you fill `dye` with webcam pixels every frame, the display shows the webcam image. When gestures add velocity, the fluid advection step smears those webcam pixels — producing a liquid-warp effect on the real camera feed, with zero extra color.

### What NOT to do (causes overexposure)
Adding a color splat on top of the webcam overlay = two layers of bright information → blown-out white wash. **Never combine webcam-overlay display shader + color splats.** Pick one: either webcam is in the display shader (overlay), or webcam fills the dye buffer (warp). Mixing both causes exposure blowout.

### Architecture: Webcam → dye buffer every frame

**1. Expose a velocity-only splat in `script.js`** (does NOT write to dye at all):
```js
window._splatVelocityOnly = function (x, y, dx, dy) {
    splatProgram.bind();
    gl.uniform1i(splatProgram.uniforms.uTarget, velocity.read.attach(0));
    gl.uniform1f(splatProgram.uniforms.aspectRatio, canvas.width / canvas.height);
    gl.uniform2f(splatProgram.uniforms.point, x, y);
    gl.uniform3f(splatProgram.uniforms.color, dx, dy, 0.0);
    gl.uniform1f(splatProgram.uniforms.radius, correctRadius(config.SPLAT_RADIUS / 100.0));
    blit(velocity.write);
    velocity.swap();
    // Note: NO dye write at all
};
```

**2. Inject webcam frame into dye each frame via `copyProgram`** (see "Why copyProgram" pitfall below for why direct `texImage2D` into dye fails):
```js
// Expose copyProgram in script.js:
window._fluidCopyProgram = () => copyProgram;

// Register hook after camera starts:
window._webcamUpdateDye = injectWebcamIntoDye;
// (full implementation in the copyProgram pitfall section below)
```

**3. Gestures emit velocity ONLY — no color:**
```js
function injectIntoFluid() {
    if (!window.fluidCanvas || !window._splatVelocityOnly) return;
    const fc = window.fluidCanvas;

    Object.values(fingerState).forEach(fs => {
        if (!fs.active) return;
        const x = fs.x, y = fs.y;

        if (fs.fresh) {
            // Register pointer to prevent applyInputs errors, but color = black (no dye)
            const pts = window.pointers;
            let ptr = pts && pts.find(p => p.id === fs.id);
            if (!ptr) { ptr = new window.pointerPrototype(); pts.push(ptr); }
            window.updatePointerDownData(ptr, fs.id, x * fc.width, y * fc.height);
            ptr.color = { r: 0, g: 0, b: 0 };  // black = no dye contribution
        } else {
            const dx = fs.x - fs.prevX;
            const dy = fs.y - fs.prevY;
            if (Math.abs(dx) > MIN_MOVE || Math.abs(dy) > MIN_MOVE) {
                window._splatVelocityOnly(x, y, dx * 5000, -dy * 5000);
                // Also sync the pointer so applyInputs doesn't double-splat
                const pts = window.pointers;
                const ptr = pts && pts.find(p => p.id === fs.id);
                if (ptr) {
                    window.updatePointerMoveData(ptr, x * fc.width, y * fc.height);
                    ptr.color = { r: 0, g: 0, b: 0 };
                }
            }
        }
    });
}
```

**4. Remove webcam from display shader** — not needed at all. `dye` already contains webcam pixels. Delete any `uWebcam`/`uWebcamMix` blending from the display shader's `main()`.

### Why `copyProgram` — NOT `texImage2D` directly into dye texture ⚠️ CRITICAL

**NEVER write `UNSIGNED_BYTE` pixel data directly into `dye.read.texture` via `texImage2D`.** The dye FBO uses `HALF_FLOAT` (or `FLOAT`) internal format — writing `UNSIGNED_BYTE` data into it produces format mismatch. In WebGL1 this silently overflows: `UNSIGNED_BYTE` values (0–255) get interpreted as half-float bit patterns, producing wildly blown-out colors (the entire screen goes blinding white). No WebGL error is thrown — it just looks overexposed.

**Correct approach: use `copyProgram` to blit via shader:**

```js
// Expose copyProgram in script.js:
window._fluidCopyProgram = () => copyProgram;

// In injectWebcamIntoDye():
function injectWebcamIntoDye() {
    if (!cameraActive || !webcamTex || videoEl.readyState < 2) return;
    const gl   = window._fluidGL;
    const dye  = window._fluidDye && window._fluidDye();
    const cp   = window._fluidCopyProgram && window._fluidCopyProgram();
    const blit = window._fluidBlit;
    if (!gl || !dye || !cp || !blit) return;

    // 1. Draw mirrored+Y-flipped video to offscreen canvas (fixed size)
    const sw = sampleCanvas.width, sh = sampleCanvas.height;
    sampleCtx.save();
    sampleCtx.translate(0, sh); sampleCtx.scale(1, -1);   // Y-flip
    sampleCtx.translate(sw, 0); sampleCtx.scale(-1, 1);   // mirror X
    sampleCtx.drawImage(videoEl, 0, 0, sw, sh);
    sampleCtx.restore();

    // 2. Upload UNSIGNED_BYTE canvas to a standalone RGB texture (NOT dye)
    gl.bindTexture(gl.TEXTURE_2D, webcamTex);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);  // already flipped in canvas
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, sampleCanvas);

    // 3. Use copyProgram to blit webcamTex → dye.write (HALF_FLOAT FBO)
    //    copyShader just does gl_FragColor = texture2D(uTexture, vUv)
    //    This correctly converts UNSIGNED_BYTE → HALF_FLOAT via the GPU
    gl.disable(gl.BLEND);
    cp.bind();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, webcamTex);
    gl.uniform1i(cp.uniforms.uTexture, 0);
    blit(dye.write);
    dye.swap();
}
```

The GPU shader samples the `RGB` texture (which it auto-converts to vec4) and writes into the HALF_FLOAT FBO correctly. This is the only way to inject `UNSIGNED_BYTE` canvas data into a `HALF_FLOAT` framebuffer without corruption.

### Pitfall: `sampleCanvas.width = N` per frame resets the 2D context ⚠️
Setting `sampleCanvas.width` or `sampleCanvas.height` to any value — even the same value — **clears the canvas AND resets all 2D context state** (transforms, fill styles, etc.). If you call `sampleCtx.save()` before the resize and `restore()` after, the restore has nothing to pop and context state is gone.

**Fix: keep `sampleCanvas` at a fixed size (e.g. 128×96) initialized once in `buildUI()`. Never reassign `.width`/`.height` in the per-frame injection function.**

The webcam content will be stretched to fit — that's fine, you just need pixel colors, not pixel-perfect geometry.

### Pitfall: `RGBA` not `RGB` for webcam standalone texture
When calling `gl.texImage2D` on the standalone `webcamTex` (not dye), use `gl.RGB`/`gl.RGB` (not RGBA) — video frames are RGB. When the copyProgram samples it, WebGL auto-expands to vec4 with alpha=1.0. This is correct and avoids allocating an extra alpha channel per frame.

---

## Advanced: Webcam as fluid background (real-pixel-color splats — OVERLAY approach)

The next level beyond per-finger colors: **use the live camera feed as the fluid background**, so hand movements smear the real-world image into fluid. Colors sampled from actual webcam pixels.

### Architecture additions

1. **Expose more internals** from the engine at the bottom of `script.js`:
```js
window._fluidGL              = gl;
window._fluidDye             = () => dye;
window._fluidBlit            = blit;
window._fluidSplatProgram    = () => splatProgram;
window._fluidVelocity        = () => velocity;
window._fluidCorrectRadius   = correctRadius;
```

2. **Add a hook in `update()`** (the engine's main loop):
```js
function update () {
    // ...existing code...
    if (window._webcamUpdateDye) window._webcamUpdateDye();
    render(null);
    requestAnimationFrame(update);
}
```

3. **Modify the display shader** to accept a `uWebcam` sampler and `uWebcamMix` float:
```glsl
uniform sampler2D uWebcam;
uniform float uWebcamMix;

// In main(), after existing color computation:
if (uWebcamMix > 0.0) {
    vec2 camUv = vec2(1.0 - vUv.x, vUv.y);  // mirror x for selfie
    vec3 cam = texture2D(uWebcam, camUv).rgb;
    float fluidLum = dot(c, vec3(0.299, 0.587, 0.114));
    float blend = clamp(fluidLum * 6.0, 0.0, 1.0);
    c = mix(cam, c + cam * 0.15, blend) * uWebcamMix
      + c * (1.0 - uWebcamMix);
}
```
Key: `fluidLum * 6.0` — dark fluid areas show camera, bright fluid areas show fluid color. The 6x multiplier makes the transition sharp.

4. **Pass webcam texture in `drawDisplay()`**:
```js
if (window._webcamTexture) {
    const slot = 4;
    gl.activeTexture(gl.TEXTURE0 + slot);
    gl.bindTexture(gl.TEXTURE_2D, window._webcamTexture);
    gl.uniform1i(displayMaterial.uniforms.uWebcam, slot);
    gl.uniform1f(displayMaterial.uniforms.uWebcamMix, 1.0);
} else {
    gl.uniform1f(displayMaterial.uniforms.uWebcamMix, 0.0);
}
```
Use texture slot 4+ to avoid conflicts (0 = dye, 1 = bloom, 2 = dithering, 3 = sunrays).

### In hand-fluid.js: WebGL texture + pixel sampling

```js
// Create texture once, upload every frame
function initWebcamTexture() {
    const gl = window._fluidGL;
    webcamTex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, webcamTex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    window._webcamTexture = webcamTex;
}
```js
// Called each frame via window._webcamUpdateDye hook
function uploadWebcamTexture() {
    if (videoEl.readyState < 2) return;
    const gl = window._fluidGL;
    // No UNPACK_FLIP_Y — Y-flip handled in display shader (1.0 - vUv.y)
    gl.bindTexture(gl.TEXTURE_2D, webcamTex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, videoEl);
}
```

**Pixel color sampling from video** (for real-color splats):
```js
// Offscreen 2D canvas — tiny is fine for color sampling
const sampleCanvas = document.createElement('canvas');
sampleCanvas.width = 128; sampleCanvas.height = 96;
const sampleCtx = sampleCanvas.getContext('2d', { willReadFrequently: true });

function sampleWebcamColor(fx, fy) {
    if (videoEl.readyState < 2) return null;
    sampleCtx.drawImage(videoEl, 0, 0, 128, 96);
    const px = Math.round(fx * 128);
    const py = Math.round(fy * 96);
    const d = sampleCtx.getImageData(
        Math.max(0, Math.min(127, px)),
        Math.max(0, Math.min(95, py)),
        1, 1
    ).data;
    // Scale to fluid intensity range (0–255 → 0–0.35)
    return { r: (d[0]/255)*0.35, g: (d[1]/255)*0.35, b: (d[2]/255)*0.35 };
}
```
- Use `willReadFrequently: true` on the 2D context — avoids GPU↔CPU readback penalty each frame
- Scale to `0–0.35` not `0–1` — fluid engines typically use low-magnitude colors; full 1.0 causes blown-out white

### Lifecycle: enable/disable cleanly
```js
// On camera start:
initWebcamTexture();
window._webcamUpdateDye = uploadWebcamTexture;

// On camera stop:
window._webcamTexture   = null;
window._webcamUpdateDye = null;
```
Setting `_webcamTexture = null` causes `drawDisplay()` to pass `uWebcamMix = 0.0`, reverting to black background instantly.

### Pitfalls specific to webcam-as-background

- **Video upside-down** ⚠️ — WebGL UV origin is bottom-left; video origin is top-left. The **only reliable fix** is in the GLSL display shader using `1.0 - vUv.y`:

```glsl
// In display shader, webcam section:
vec2 camUv = vec2(1.0 - vUv.x, 1.0 - vUv.y);  // mirror-x + flip-y
vec3 cam = texture2D(uWebcam, camUv).rgb;
```

Do **NOT** use `gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true)` — this affects the global WebGL state and can interfere with other textures being bound in the same frame. The shader approach is scoped to just the webcam texture and is 100% reliable.

**Summary of correct Y-flip approach:**
- Upload texture WITHOUT `UNPACK_FLIP_Y_WEBGL` (default state = false, leave it)
- In shader: `camUv.y = 1.0 - vUv.y` to flip
- In shader: `camUv.x = 1.0 - vUv.x` to mirror for selfie view

- **Subdirectory version (v1/) loses `window.*` expose block on git restore** ⚠️ — when creating a `v1/` subdirectory by checking out files from a known-good commit (`git show COMMIT:script.js > v1/script.js`), the `window.pointers = pointers` / `window.fluidCanvas = canvas` expose block **at the bottom of script.js** is only present in the version you added it to (e.g. current `master` script.js), NOT in the original commit. `hand-fluid.js`'s `injectIntoFluid()` opens with `if (!window.fluidCanvas) return` — so if canvas is not exposed, the whole gesture system **silently bails every frame with zero error, no console output**. Symptoms: hand skeleton draws correctly (overlay canvas works, green lines visible), but zero fluid effect, no splats at all. Root cause confirmed in production: `window.pointers` was `undefined`, `window.fluidCanvas` was `undefined`. Fix: manually append the expose block to `v1/script.js` after copying it.

  **Always verify after creating any subdirectory version:**
  ```js
  // In browser console at /v1/ URL:
  console.log(!!window.pointers, !!window.fluidCanvas, !!window.updatePointerDownData);
  // Must ALL be true — if any is false, add expose block to v1/script.js
  ```
  
  If `updatePointerDownData` is true but `pointers`/`fluidCanvas` are false — this is exactly the symptom. The expose block was partially added (just the functions) but not the object references. Append all 6 lines:
  ```js
  window.updatePointerDownData = updatePointerDownData;
  window.updatePointerMoveData = updatePointerMoveData;
  window.updatePointerUpData   = updatePointerUpData;
  window.pointerPrototype      = pointerPrototype;
  window.pointers              = pointers;
  window.fluidCanvas           = canvas;
  ```

- **`ptr.moved` not `ptr.down` — the actual trigger** ⚠️ — confirmed by reading `applyInputs()` source. The fluid engine loop is:
```js
function applyInputs() {
    pointers.forEach(p => {
        if (p.moved) {       // ← ONLY checks moved, never checks down
            p.moved = false;
            splatPointer(p);
        }
    });
}
```
Setting `ptr.down = true` every frame does **nothing** — `down` is not checked by `applyInputs`. What triggers a splat is `ptr.moved = true`. The fix: call `updatePointerMoveData` (which sets `moved=true` when delta ≠ 0), then force `ptr.moved = true` in case the delta rounds to zero:

```js
// in injectIntoFluid(), for non-fresh fingers:
const dx = fs.x - fs.prevX;
const dy = fs.y - fs.prevY;
const dist = Math.sqrt(dx * dx + dy * dy);
if (dist > MIN_MOVE) {
    window.updatePointerMoveData(ptr, posX, posY);
    ptr.moved = true;   // ← force true in case delta rounds to 0
    ptr.color = fs.color;
}
```
Never set `ptr.down = true` in the per-frame loop — it has no effect on splat triggering.

- **Fluid color intensity — find the right range for your engine** ⚠️ — this is highly engine-dependent and needs to be tuned. For PavelDoGreat WebGL-Fluid-Simulation:

  **Confirmed working values (user-tested):**
  ```js
  const COLOR_BOOST = 1.2;   // for webcam pixel sampling (0–255 → multiply by 1.2)
  
  // Fallback FLUID_COLORS (when webcam unavailable):
  // ⚠️ Values below 0.5 make fluid INVISIBLE on a black background — fluid renders
  // but is too dark to see. Use full-brightness values (0.8–1.0 range):
  const FLUID_COLORS = [
      { r: 1.0, g: 0.15, b: 0.1  },   // red
      { r: 0.1, g: 0.8,  b: 1.0  },   // cyan
      { r: 0.2, g: 1.0,  b: 0.2  },   // green
      { r: 0.6, g: 0.1,  b: 1.0  },   // purple
      { r: 1.0, g: 0.6,  b: 0.0  },   // orange
  ];
  // OLD "confirmed working" values (r:0.02–0.30) were WRONG — they produced
  // invisible fluid (too dark to see). High values DO NOT cause overexposure
  // in pure gesture mode (no webcam) because there is no additive overlay.
  // Overexposure only occurs when COMBINING webcam overlay + color splats.
  ```

  **DO NOT use** values like `COLOR_BOOST=10–12` or FLUID_COLORS `{r:3.0,...}` — these cause severe overexposure (blinding white wash) in this engine. The engine already applies internal scaling; raw high values blow out immediately.

  **IMPORTANT distinction:**
  - **Gesture-only mode (no webcam bg):** use bright colors freely (0.8–1.0). No overexposure risk.
  - **Webcam overlay + gesture color splats combined:** keep colors dim (0.02–0.35) OR use velocity-only splats. Combining both at full brightness = blowout.

  For webcam-sampled colors, apply **adaptive brightness** based on background luminance:
  ```js
  const lum = 0.299*r + 0.587*g + 0.114*b;
  if (lum > 0.5) {
      // bright background → use dark fluid (×0.25 to avoid blowout)
      return { r: r*0.25, g: g*0.25, b: b*0.25 };
  } else {
      // dark background → moderate brightness (×COLOR_BOOST)
      return { r: Math.max(r,0.08)*COLOR_BOOST, g: Math.max(g,0.08)*COLOR_BOOST, b: Math.max(b,0.08)*COLOR_BOOST };
  }
  ```
  The `Math.max(r, 0.08)` floor prevents near-black pixels from producing invisible splats on dark backgrounds.

- **Pixel sampling canvas must be mirror-drawn** — the raw video is NOT mirrored. The fingertip `fx = 1.0 - tip.x` is in mirrored space. Draw the sampling canvas mirrored to match:

```js
sampleCtx.save();
sampleCtx.scale(-1, 1);
sampleCtx.drawImage(videoEl, -sampleCanvas.width, 0, sampleCanvas.width, sampleCanvas.height);
sampleCtx.restore();
// then: sampleCtx.getImageData(Math.round(fx * sw), Math.round(fy * sh), 1, 1)
// fx is already mirrored (1.0 - tip.x), so sampling at fx directly is correct
```

- **Texture slot collision** — WebGL-Fluid-Simulation uses slots 0–3 for dye/bloom/dithering/sunrays. Always use slot 4+ for webcam.
- **`videoEl.readyState < 2`** — `HTMLMediaElement.HAVE_CURRENT_DATA = 2`. Uploading before this is a no-op or produces a black frame.
- **`willReadFrequently`** flag on 2D context — without it, browsers may de-optimize `getImageData` for a canvas used as GL source. Set it at creation time (cannot be changed later).
- **CDN version pinning** — pinned versions like `@mediapipe/hands@0.4.1646424915` occasionally 404. Using unpinned `https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js` (latest) is more stable for demos.

## Advanced: Separate WebGL warpCanvas — velocity field + shader liquid distortion with color

This is an **alternative** to the dye-buffer warp above. Instead of injecting webcam into the fluid's dye buffer, a **second, independent WebGL canvas** (`warpCanvas`) sits on top of the fluid canvas (`z-index: 1`). It runs its own velocity field at a low resolution (e.g. 128×128), uses splat shaders to write gesture velocity into the field, and a display shader that samples webcam pixels offset by the accumulated velocity — producing a liquid-warp of the real camera image.

**When to choose this architecture:**
- User wants large-amplitude liquid distortion of the video frame (far larger than normal fluid advection)
- User wants visible colored light along gesture trails (velocity → hue mapping)
- You want to keep the base fluid simulation completely untouched

### warpCanvas setup

```js
warpCanvas = document.createElement('canvas');
Object.assign(warpCanvas.style, {
  position: 'fixed', top: '0', left: '0',
  width: '100%', height: '100%',
  zIndex: '1', pointerEvents: 'none', display: 'none',
});
document.body.appendChild(warpCanvas);
warpGL = warpCanvas.getContext('webgl', { alpha: false, antialias: false });
// resize on window resize:
warpCanvas.width = window.innerWidth;
warpCanvas.height = window.innerHeight;
```

### Velocity field (double FBO, UNSIGNED_BYTE is fine here)

Unlike the fluid's dye FBO, this velocity field only needs to accumulate 8-bit RGBA — no HALF_FLOAT needed since we're not doing precise physics, just soft persistence:

```js
function createFBOTex(gl, w, h) {
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
  const fbo = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  return { tex, fbo };
}
const velFBO = { read: createFBOTex(gl, 128, 128), write: createFBOTex(gl, 128, 128) };
```

### Advection (decay) pass — called every frame before display

```glsl
// VEL_ADVECT fragment shader: read velocity field, apply decay
precision highp float;
varying vec2 vUv;
uniform sampler2D uVelocity;
uniform float uDecay;
void main() {
  vec2 v = texture2D(uVelocity, vUv).xy;
  gl_FragColor = vec4(v * uDecay, 0.0, 1.0);
}
```

`uDecay = 0.97` gives slow dissipation (liquid feel). Lower = snappier.

### Splat shader — writes gesture velocity into field

```glsl
precision highp float;
varying vec2 vUv;
uniform sampler2D uTarget;
uniform vec2 uPoint;    // [0,1] normalized finger position
uniform vec2 uVelocity; // scaled delta, e.g. dx * SPLAT_FORCE
uniform float uRadius;  // gaussian radius
void main() {
  vec2 p  = vUv - uPoint;
  float d = exp(-dot(p, p) / uRadius);
  vec2 base = texture2D(uTarget, vUv).xy;
  gl_FragColor = vec4(base + uVelocity * d, 0.0, 1.0);
}
```

Call with `uPoint = (fx, 1.0 - fy)` (Y-flip for WebGL), `uVelocity = (dx * SPLAT_FORCE, -dy * SPLAT_FORCE)`. Good defaults: `SPLAT_FORCE = 8000`, `uRadius = 0.35 * 0.35 * 0.01`.

### Display shader — warp webcam by velocity + hue color

```glsl
precision highp float;
varying vec2 vUv;
uniform sampler2D uWebcam;
uniform sampler2D uVelocity;
uniform float uWarpScale;   // try 0.2–0.35 for large warp
uniform float uColorMix;    // 0 = pure video, 1 = pure fluid color

vec3 hue2rgb(float h) {
  h = fract(h);
  float r = abs(h * 6.0 - 3.0) - 1.0;
  float g = 2.0 - abs(h * 6.0 - 2.0);
  float b = 2.0 - abs(h * 6.0 - 4.0);
  return clamp(vec3(r, g, b), 0.0, 1.0);
}

void main() {
  vec2 uv  = vec2(1.0 - vUv.x, vUv.y);   // mirror X for selfie
  vec2 vel = texture2D(uVelocity, vUv).xy;
  float speed = length(vel);
  // liquid warp: offset UV by velocity
  vec2 warpedUv = uv - vel * uWarpScale;
  vec3 cam = texture2D(uWebcam, warpedUv).rgb;
  // color: velocity direction → hue, speed → intensity
  float hue = atan(vel.y, vel.x) / 6.2832 + 0.5;
  vec3 fluidColor = hue2rgb(hue) * 1.2;
  float colorAmt  = clamp(speed * 80.0, 0.0, 1.0) * uColorMix;
  gl_FragColor = vec4(mix(cam, fluidColor, colorAmt), 1.0);
}
```

**Key parameters:**
- `uWarpScale = 0.25` — large amplitude distortion (0.05 = subtle, 0.4 = extreme)
- `uColorMix = 0.35` — 35% hue color over video along fast gestures
- `speed * 80.0` — clamp threshold; increase to require faster movement before color appears

### Per-frame render loop

```js
function renderFrame() {
  if (!cameraActive) return;
  stepVelocity();   // advect + decay
  renderWarp();     // warp webcam → screen
  requestAnimationFrame(renderFrame);
}

function stepVelocity() {
  // bind quad, run advect shader, swap FBO
}

function renderWarp() {
  // upload videoEl to webcamTex, bind warpProgram,
  // set uniforms, draw full-screen quad to null FBO
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, videoEl);
}
```

**Upload webcam directly from `videoEl`** — no intermediate canvas needed. Unlike writing into a HALF_FLOAT dye buffer (which needs copyProgram), the standalone `warpCanvas` WebGL context uses UNSIGNED_BYTE textures, so `texImage2D(..., videoEl)` is safe.

### Combine with original fluid: both layers active simultaneously

The warpCanvas sits **above** the fluid canvas. The original fluid still runs (with colored splats from `updatePointerMoveData`), visible underneath. The warpCanvas shows the distorted webcam. The user sees: webcam warped by gestures (top) + base fluid light (underneath, mostly visible in low-velocity areas where warpCanvas is less distorted).

To drive both layers from the same finger data:
```js
// inside driveVelocity():
// 1. drive original fluid pointer (colored splat)
window.updatePointerMoveData(ptr, fs.x * fc.width, fs.y * fc.height);
ptr.color = FINGER_COLORS[fi];
// 2. drive warp velocity field
splatVelocity(fs.x, fs.y, dx, dy);
```

### Fluid config for maximum visual impact
When using this combined mode, boost the base fluid params:
```js
config.DENSITY_DISSIPATION  = 0.97;   // was 1 (colors linger longer)
config.VELOCITY_DISSIPATION = 0.1;    // was 0.2 (more turbulence)
config.CURL                 = 40;     // was 30 (more swirl)
config.SPLAT_RADIUS         = 0.35;   // was 0.25 (wider strokes)
config.SPLAT_FORCE          = 8000;   // was 6000 (stronger push)
```

### Pitfalls

- **`warpCanvas` needs its own resize handler** — `warpCanvas.width = window.innerWidth` resets the GL viewport. Always pair with `warpGL.viewport(0, 0, warpCanvas.width, warpCanvas.height)` after resize.
- **Separate GL context = separate resources** — `quadBuf`, `webcamTex`, `velFBO`, all programs must be created on `warpGL`, NOT on the main fluid's `gl` context.
- **`videoEl.readyState < 2` guard** — skip `texImage2D` if video isn't ready yet, otherwise WebGL throws an error about incomplete texture data.
- **UNSIGNED_BYTE velocity field encoding** — the .xy components of UNSIGNED_BYTE RGBA are in [0, 1] range. The shader stores velocity as raw float, but because we use `LINEAR` filtering and only care about relative values (not precise physics), UNSIGNED_BYTE quantization is fine for this aesthetic use case.
- **splatProgram uniform locations must be re-queried or cached** — `gl.getUniformLocation` is cheap but not free. Cache locations in a uniform object rather than calling per-frame.

## Reference files

- `references/gesture-visual-demos-verified.md` — curated list of verified hand gesture + visual effect browser demos (flow field, particles, fire, production demos). Load when user asks for inspiration or demo recommendations.
- `references/webgl-fluid-debug-console.md` — full console debug playbook for WebGL-Fluid-Simulation.

## Embedding in presentations / course slides (iframe pattern)

When the finished WebGL + MediaPipe demo needs to be shown inside an HTML slide deck (e.g. a scroll-snap presentation, a course webpage, an exhibition page), embed it as an `<iframe>` with the `allow="camera;microphone"` permission attribute. Without this, the browser silently blocks `getUserMedia` inside the iframe even on HTTPS.

```html
<iframe
  src="https://evenna.github.io/WebGL-Fluid-Simulation/"
  style="width:100%;height:100%;border:none;display:block;"
  allow="camera;microphone"
  loading="lazy"
></iframe>
```

**Pitfalls:**
- `allow="camera"` alone is insufficient — MediaPipe Camera utils also requests the microphone permission in some builds. Use `allow="camera;microphone"` to be safe.
- The outer page must also be served over HTTPS (or localhost) — a plain `http://` parent page will block the iframe's `getUserMedia` regardless of the `allow` attribute.
- Add a visible hint overlay (e.g. `pointer-events:none` div over the iframe) telling users to click inside the iframe first — browsers require a user gesture within the iframe's own browsing context before the permission prompt fires.
- `loading="lazy"` defers MediaPipe script loading until the slide is visible; use it when the iframe is not the first visible slide to avoid slowing initial page load.

**Slide layout pattern (confirmed working):**
Left-side iframe (flex: 1.05) + right-side info cards (width: 320px, flex-shrink: 0) inside a `display:flex` container at full slide height. The iframe container needs `position:relative` to allow an absolutely-positioned hint overlay.

## "摄像头不显示画面 / camera won't show" — activation triage (FIRST thing to check)

When the user reports the camera isn't showing, do NOT immediately dive into JS/WebGL debugging. The overwhelmingly common cause is UX, not a bug: **the camera is click-to-activate, it never auto-starts.** The controller adds a floating button (`statusEl`, text `📷 开启手势控制` at bottom-center/left). `getUserMedia` only fires on click. No click = no camera prompt = black/absent preview, and this is by design.

Triage in this order — earliest wins:

1. **Did the user click the "📷 开启手势控制" button?** — it does not auto-start. Ask them to look for the bottom button and click it. This resolves most reports.
2. **What does the button text say after clicking?** — the status badge is the built-in diagnostic:
   - `⏳ 加载中…` stuck → MediaPipe CDN scripts failing to load (network/CDN 404).
   - `❌ <english message>` → `getUserMedia` threw. `Permission denied` = user blocked or previously denied camera (fix: address-bar 🔒 → allow camera → reload). `NotReadableError`/`Device in use` = another app (Zoom/腾讯会议/other tab) holds the camera.
   - `✋ 手势识别中` but no preview → camera is up but MediaPipe hands not drawing; check console for `Hands` load errors.
3. **Is the demo embedded in an iframe?** — parent `<iframe>` MUST have `allow="camera;microphone"` or `getUserMedia` is silently blocked even on HTTPS (see iframe section above). This is the #1 cause when the standalone URL works but the embedded slide doesn't.
4. **Wrong iframe src entirely** — a tutorial/slide page may embed the *mouse-only* fluid (`WebGL-Fluid-Simulation/` root has hand-fluid.js; but a plain PavelDoGreat build does NOT). Verify: `curl -s <url> | grep -iE "hand-fluid|getUserMedia|mediapipe"`. No match = the embedded build has no camera feature at all — swap the iframe src to the gesture build.

**Confirmed sub-case (correct src, missing `allow`)** — the `evans-home/fluid-tutorial/index.html` embed had the *right* gesture-build src but the `<iframe>` was missing `allow=`. Symptom: standalone URL works, embedded page's camera button does nothing. Fix is one attribute: add `allow="camera; microphone"`. When the user says "换/替换到那个网页" ("swap it into that page"), first `grep` the embed's current src — if it already points at the gesture build, the real fix is the `allow` attribute, not the URL. Don't blindly rewrite the src.

**Repo default-branch gotcha for evans-home** ⚠️ — `Evenna/evans-home` is on **`main`**, while `Evenna/WebGL-Fluid-Simulation` is on **`master`**. `git push origin master` fails with `src refspec master does not match any` on evans-home — use `git push origin main`. Check `git branch -a` before pushing rather than assuming.

**Which branch does GitHub Pages actually deploy?** ⚠️ Don't assume `gh-pages`. For Evenna/WebGL-Fluid-Simulation, Pages serves **master**, not `gh-pages` (the `gh-pages` branch is stale, missing hand-fluid.js). Confirm what's actually live rather than reading a local checkout of the wrong branch:
```bash
curl -s https://evenna.github.io/WebGL-Fluid-Simulation/ | grep -iE "script src|hand-fluid"
# compare against each branch: git show origin/<branch>:index.html | grep script
```
If the live index.html references `hand-fluid.js` but a branch's doesn't, that branch is not what Pages serves.

**Headless browser has NO camera** — `browser_navigate` + `browser_console` will show zero `getUserMedia` errors even when the code is correct, because there's no device to fail against and the button was never clicked. Absence of console errors in headless does NOT mean the camera path works. Only the user's real browser (after clicking the button) confirms camera behavior. Use headless only to verify the button/DOM exists and script tags loaded.

## Verified working example

`/root/WebGL-Fluid-Simulation/hand-fluid.js` + `script.js` — full implementation on the PavelDoGreat fluid simulation:
- `77c7e06` — 2D canvas displacement field approach (64×48 grid, weak warp, superseded)
- `1b5a020` — separate WebGL `warpCanvas` + 128×128 velocity field + display shader; large-amplitude liquid distortion + velocity→hue color
- `5231404` — **current**: clean upstream `script.js` + minimal 6-line expose block + fresh `hand-fluid.js`. Rebuilt after fork accumulated too many patches. This is the pattern to follow after any "broken fork, start from upstream" reset.

Live demo: https://evenna.github.io/WebGL-Fluid-Simulation/
v1 (gesture only, no webcam bg): https://evenna.github.io/WebGL-Fluid-Simulation/v1/

**Debugging checklist** (use browser console to verify):
⚠️ **Headless browser tools (Browserbase/Playwright) always return `gl: false`** — WebGL is not available in headless. Do NOT use browser_console to test WebGL context availability. Use it only for DOM checks (canvas exists, window.pointers exposed, etc.). For actual GL rendering, only the user's real browser counts.
1. `window._fluidGL` — must be truthy (WebGL2RenderingContext)
2. `window.updatePointerDownData` — must be a function
3. `window.pointers` — must be an array (if `undefined`, the expose block is missing from script.js — see v1 subdirectory pitfall above)
4. `window.fluidCanvas` — must be an HTMLCanvasElement (same as above if missing)
5. `window._webcamUpdateDye` — becomes a function after camera start; null before
6. `window._webcamTexture` — becomes a WebGLTexture after camera start (overlay mode); null before
7. `window._splatVelocityOnly` — must be a function (velocity-only / dye-warp mode)
8. `window._fluidCopyProgram` — must return a Program object (needed for webcam→dye blit)
- **GitHub Pages CDN caching — also apply to ALL subdirectory index.html files** ⚠️ — `v1/index.html` originally had bare `<script src="./script.js">` with no version param. Even after pushing fixes to `v1/script.js`, the browser served the cached (broken) old version. Symptoms: fluid completely absent, no errors. Fix: update the script tag to `<script src="./script.js?v=COMMITHASH">`. **Any `index.html` in a subdirectory (`v1/`, etc.) must have versioned script tags, not bare filenames.** Pages serves JS files with long cache headers. After pushing a fix, force reload with query-string versioning: `<script src="./hand-fluid.js?v=COMMITHASH"></script>`. **Always tell the user to Ctrl+Shift+R (hard refresh) after deploying a JS fix** — browser cache will also serve the old version.
8. Use `fetch('/path/to/hand-fluid.js?nc='+Date.now()).then(r=>r.text()).then(t=>console.log(t.substring(0,200)))` to verify deployed file is not stale cached

**Silent bail pattern — most common cause of "gestures don't work":**
`injectIntoFluid()` starts with `if (!window.fluidCanvas || !window.updatePointerDownData) return;` — if either of these is missing, it returns silently every frame, green skeleton draws fine, but ZERO fluid effect. No error is thrown. Always run the console checklist above before chasing other bugs.

**"Was working, now black screen" regression triage order:**
When the fluid was working before and is now black after a push, follow this sequence exactly:
1. `git log --oneline -10` — check what changed. Is it just a version bump? Is there a new commit that modified script.js?
2. `node --check v1/script.js && node --check hand-fluid.js` — syntax errors cause silent blank canvas. Runs in under 1 second.
3. In browser console: `console.log(!!window.pointers, !!window.fluidCanvas, !!window.updatePointerDownData)` — if any is `false`, the expose block is missing or script.js crashed before reaching the bottom.
4. If all are `true` but still no fluid: bump the `?v=` param in `index.html` and push. GitHub Pages CDN serves stale JS. Force cache-bust by incrementing: `?v=v1fix5` → `?v=v1fix6`. Tell user to Ctrl+Shift+R.
5. If headless browser test shows `gl: false` — that's expected (headless has no WebGL). Don't chase this. Focus on steps 1–4 instead.

**Nuclear option — "broken fork, start from upstream":**
When a fork has accumulated many fixes/reverts and the root cause of black screen is unclear after completing the triage above, the fastest fix is to **rebuild from the clean upstream source** rather than debugging further:

```bash
# 1. Fetch the original upstream script.js
curl -s https://raw.githubusercontent.com/PavelDoGreat/WebGL-Fluid-Simulation/master/script.js -o script_original.js
curl -s https://raw.githubusercontent.com/PavelDoGreat/WebGL-Fluid-Simulation/master/index.html -o index_original.html

# 2. Append the expose block to the original (do NOT modify anything else)
cat >> script_original.js << 'EOF'

// ── Expose internals for hand-fluid.js ──────────────────────────────────────
window.pointers              = pointers;
window.fluidCanvas           = canvas;
window.pointerPrototype      = pointerPrototype;
window.updatePointerDownData = updatePointerDownData;
window.updatePointerMoveData = updatePointerMoveData;
window.updatePointerUpData   = updatePointerUpData;
EOF

# 3. Replace repo's script.js with the clean version
cp script_original.js script.js

# 4. Update index.html to load script.js + hand-fluid.js with cache-bust
# (replace the single <script src="./script.js"> at the bottom)
```

Then write a fresh, clean `hand-fluid.js` from scratch — do NOT copy-paste from the broken fork. The hand-fluid.js architecture is stable; the fluid engine script.js is where corruption accumulates.

**Key principle:** the upstream PavelDoGreat `script.js` is always correct. Every bug in a fork of it was introduced by modifications. Resetting to upstream + appending the 6-line expose block is faster than debugging any individual modification.

**Black screen with no JS errors — use `window._errs[]` interceptor:**
When a page goes black and the browser console is flooded or hard to read, inject an early error interceptor to catch the **first** error with line number before the canvas goes black:
```js
// Inject at top of hand-fluid.js (or in browser console before reload):
window._errs = [];
window.addEventListener('error', e => window._errs.push({msg: e.message, line: e.lineno, src: e.filename}));
// After black screen, check:
console.log(window._errs[0]);
```
This is faster than scrolling through console output. Common causes of silent black screen:
- `ReferenceError: halUni is not defined` — deleted a particle layer but didn't clean up its render-loop references (must search all `halUni`/`halPts` usages and remove them)
- `ReferenceError: copyProgram is not defined` — exposed a `window._fluidCopyProgram` but the variable name in the engine is different

→ Full console debug playbook: `references/webgl-fluid-debug-console.md`
