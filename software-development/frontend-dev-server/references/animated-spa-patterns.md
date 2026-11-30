# Animated SPA Patterns — Pitfalls & Recipes

Reference from evans-home single-page animated experience (Three.js particle sphere + terminal sequence).

---

## Async transition functions — must return Promise

**Bug pattern:** An animation phase function (e.g. `enterDatastream()`) is internally async (uses `setTimeout` chains, `requestAnimationFrame`, etc.) but is called as a void function from an `async` orchestrator. The orchestrator then uses `await sleep(hardcodedMs)` to wait — but the hardcoded delay is wrong and both run concurrently, causing timing collapse.

**Symptom:** After one phase ends, the next phase either never starts or starts too early; the page "freezes" after dialogue finishes.

**Fix:** Make every transition function return a `Promise` that resolves when the transition is truly complete:

```js
function enterDatastream() {
  return new Promise(resolve => {
    // ... all setTimeout/RAF logic ...
    
    // At the very last cleanup step:
    setTimeout(() => {
      term.remove();
      layer.style.display = 'none';
      enterNextStage();
      resolve();   // ← signals completion to caller
    }, FADE_DURATION);
  });
}

// Caller:
async function runIntro() {
  // ...
  await enterDatastream();   // waits for real completion
  await sleep(400);          // small buffer only
  // now safe to start next phase
}
```

**Rule:** Any function that drives multi-second animations should return a Promise. Never use `await sleep(hardcodedMs)` as a substitute for awaiting the actual completion signal.

---

## String safety in color-coded HTML builders

**Bug pattern:** A helper `c(color, text)` that calls `text.replace(...)` crashes when `text` is a number (e.g. a Unix timestamp, epoch integer, or numeric percentage).

**Symptom:** `TypeError: text.replace is not a function` — module crashes silently, entire animation never starts. The crash happens inside `enterDatastream()`, so the page stays frozen after the intro dialogue with zero visible error.

**Fix:** Always coerce to string at the entry point:

```js
function c(color, text) {
  const s = String(text);   // ← handles numbers, undefined, null
  return `<span style="color:${color}">${s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}</span>`;
}
```

---

## DOM-based fullscreen terminal (lines scroll upward, typewriter per-char)

Canvas-based terminals are complex. A DOM approach produces a more authentic feel with automatic line-wrapping, font smoothing, and natural scrolling.

### Layout

**Key trick:** `flex-direction:column; justify-content:flex-end` — new lines appended to the bottom push older lines upward, exactly like a real terminal.

```js
const term = document.createElement('div');
term.style.cssText = `
  position:fixed; inset:0; z-index:200;
  background:#0a0c10;
  font-family:"JetBrains Mono","Fira Code","Courier New",monospace;
  font-size:13px; line-height:20px;
  padding: 20px 56px;
  box-sizing:border-box;
  overflow:hidden;
  display:flex; flex-direction:column; justify-content:flex-end;
  opacity:0; transition: opacity 0.35s ease;
`;

const termInner = document.createElement('div');
termInner.style.cssText = `display:flex; flex-direction:column; width:100%; min-height:0;`;
term.appendChild(termInner);
container.appendChild(term);
```

### Line pruning

Keep line count bounded (important for long-running terminals):
```js
const maxLines = Math.ceil(window.innerHeight / LINE_H) + 4;
while (termInner.children.length > maxLines) {
  termInner.removeChild(termInner.firstChild);
}
```

### Typewriter engine — char-by-char with color preservation

To print HTML spans char-by-char while preserving colors, parse the HTML into a flat `[{ch, color}]` sequence, then rebuild on each tick:

```js
function printLine(html, delay, onDone) {
  const div = document.createElement('div');
  termInner.appendChild(div);

  // Parse HTML into colored char sequence
  const tmp = document.createElement('div');
  tmp.innerHTML = html;
  const chars = [];
  (function walk(node, color) {
    if (node.nodeType === 3) {
      for (const ch of node.textContent) chars.push({ ch, color });
    } else if (node.nodeType === 1) {
      const col = node.style.color || color;
      node.childNodes.forEach(n => walk(n, col));
    }
  })(tmp, '#cdd6f4');

  let ci = 0;
  function tick() {
    if (ci > chars.length) { onDone(); return; }
    // Rebuild visible chars as color-grouped spans
    let html = '', seg = '', segColor = '';
    for (let k = 0; k < ci; k++) {
      const { ch, color } = chars[k];
      if (color !== segColor) {
        if (seg) html += `<span style="color:${segColor}">${seg}</span>`;
        seg = ''; segColor = color;
      }
      seg += ch === '&' ? '&amp;' : ch === '<' ? '&lt;' : ch;
    }
    if (seg) html += `<span style="color:${segColor}">${seg}</span>`;
    // Blinking cursor at end
    html += `<span style="color:#89b4fa;animation:blink 0.6s step-end infinite">▋</span>`;
    div.innerHTML = html;
    ci++;
    setTimeout(tick, delay);
  }
  tick();
}

// Inject blink keyframe once
if (!document.getElementById('term-blink-style')) {
  const st = document.createElement('style');
  st.id = 'term-blink-style';
  st.textContent = '@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }';
  document.head.appendChild(st);
}
```

### Delay tuning for authentic feel

```js
// cmd prompt lines — longer pause (reading the command)
// blank/sep — very fast (structural)
// progress bars — medium (watching progress)
// log output — fast with slight jitter (machine output)
const delay = html.includes('$ ') ? 120
            : html.includes('height:8px') || html.includes('─') ? 15
            : html.includes('░') || html.includes('█') ? 60
            : 30 + Math.random() * 20;
```

### Color palette (Catppuccin Mocha)

```js
const C = {
  bg:     '#0a0c10',
  white:  '#cdd6f4',
  dim:    '#4a4d60',
  blue:   '#89b4fa',
  green:  '#a6e3a1',
  yellow: '#f9e2af',
  red:    '#f38ba8',
  cyan:   '#89dceb',
  mauve:  '#cba6f7',
  orange: '#fab387',
};
```

---

## Pitfall: patch() leaves orphan code when old function has nested braces

When using `patch(mode='replace')` to replace a function, if the `old_string` only matches the function's opening signature (not its entire body), the new code gets inserted but the old body remains below — producing a JS file with two code blocks that both try to execute.

**Symptom:** `node --input-type=module < file.js` succeeds (no syntax error), but the page behaves incorrectly because duplicate variables are declared or duplicate logic runs.

**Detection:**
```bash
python3 -c "
content = open('main.js').read()
start = content.index('function targetFn() {')
depth = 0; i = start
while i < len(content):
    if content[i] == '{': depth += 1
    elif content[i] == '}':
        depth -= 1
        if depth == 0: print(f'fn ends at char {i}'); break
    i += 1
print(f'total file chars: {len(content)}')
"
```

**Safe replacement pattern** — use Python to splice by brace-counting instead of patch():
```python
content = open('main.js').read()
new_fn  = open('/tmp/new_function.js').read()

start = content.index('function targetFn() {')
depth = 0; i = start
while i < len(content):
    if content[i] == '{': depth += 1
    elif content[i] == '}':
        depth -= 1
        if depth == 0: end = i+1; break
    i += 1

new_content = content[:start] + new_fn + content[end:]
open('main.js','w').write(new_content)
```

Use this approach for any function replacement > 50 lines. `patch()` is fine for small targeted edits; for whole-function rewrites, brace-counting splice is safer.

---

## Debugging black screen after removing a Three.js particle layer

When you delete a particle geometry/material/points object from the scene, you MUST also remove every reference to it in the `tick()` / render loop. Missed references cause `ReferenceError: xxx is not defined` on every animation frame → black screen.

**Checklist when removing layer `fooLayer`:**
- [ ] Remove `fooGeo`, `fooMat`, `fooPts`, `fooTex` declarations
- [ ] Remove `fooUni.uTime.value = ...` in tick()
- [ ] Remove `fooUni.uSpeak.value = ...` in tick()
- [ ] Remove `fooPts.rotation.x/y/z = ...` in tick()
- [ ] `grep -n "foo" main.js` → must return 0 matches

**Diagnosis tool:** add this interceptor before the render loop:
```js
window._errs = [];
window.addEventListener('error', e => window._errs.push(e.message + ' @ ' + e.lineno));
// Then check: window._errs[0]  — first error + line number
```

---

## Evans-home terminal UX requirements (user preference — do not regress)

These are confirmed user preferences for the terminal data-stream sequence in `evans-home`. Violating any of these will get an immediate "还是不对" correction.

| Requirement | Detail |
|---|---|
| **全屏铺满** | `position:fixed; inset:0` — NOT a small box inside a canvas |
| **从底往上推** | `flex-direction:column; justify-content:flex-end` — new lines at bottom, old lines pushed up |
| **每行很长** | Lines must fill the full screen width — pad with IP, req_id, hex hashes, full params |
| **内容量要足够** | 200+ lines: 60 training epochs, 80 HTTP log entries, 20 GC entries, full boot/build/test/decrypt blocks |
| **速度极快** | Whole-line insert 15ms/line — user wants "飞快刷屏", NOT char-by-char (see strategy note below) |
| **总时长 ~10 秒** | `STREAM_DURATION = 10000` then fade + jump to archive |
| **禁止小框、绿色Matrix雨** | User explicitly rejected: canvas-in-a-box layout, Matrix-style vertical green column rain |
| **内容要真实** | Real terminal feel: BOOT logs, npm install, lint/test, model training epochs, HTTP access logs, GC, openssl verify, archive decrypt |

If the user says "太慢了" / "还是小框" / "没有往上翻" / "没有铺满" / "字粘在一起" — these are the knobs to check first.

### Critical: char-by-char typewriter is TOO SLOW for fill-screen scrolling

**Do NOT use char-by-char typewriter** when the user wants lines to fill the whole screen and scroll fast. At `delay=4ms/char` with lines averaging 120 chars, each line takes ~480ms — you can only fit ~20 lines in 10 seconds. That is nowhere near full-screen.

**Use instant whole-line insert instead:**

```js
// Instant-line scrolling engine (correct for fast-fill terminal)
const LINE_H = 20;
const MAX_LINES = Math.ceil((window.innerHeight || 900) / LINE_H) + 6;

function flushLine(item) {
  const div = document.createElement('div');
  div.innerHTML = item.html;
  termInner.appendChild(div);
  while (termInner.children.length > MAX_LINES) {
    termInner.removeChild(termInner.firstChild);
  }
}

function runQueue() {
  if (qi >= QUEUE.length) return;
  flushLine(QUEUE[qi++]);
  setTimeout(runQueue, 15);  // 15ms/line = ~660 lines in 10s
}
```

**When to use each:**

| Scenario | Approach |
|---|---|
| User wants "fill whole screen, scroll fast" | Instant whole-line insert (15ms/line) |
| User wants typewriter for a small amount of text | Char-by-char (2–30ms/char) |
| Evans dialogue (typewriter) then datastream (fast scroll) | Both, different functions |

---

## Replacing a large feature block — section-marker splice

When you need to replace a large section of a JS file (e.g. swap a Canvas 2D implementation for a DOM one), `patch(mode='replace')` is too fragile for 200–12000 char blocks. The safe pattern uses **comment markers as anchors**:

```python
content    = open('main.js').read()
new_block  = open('/tmp/new_impl.js').read()

# Use two known comment/identifier strings as anchors
# Start: first line of old block (e.g. const/function declaration)
# End:   known comment that immediately follows the block
archive_start = content.index('const ARCHIVE_PANELS')
archive_end   = content.index("// ============================================================\n// 启动")

new_content = content[:archive_start] + new_block + '\n' + content[archive_end:]
open('main.js','w').write(new_content)
print(f"replaced {archive_end-archive_start} chars → {len(new_block)} chars")
```

**Selection rules:**
- Start anchor: the first `const/function/let` declaration of the section — unique enough, stable
- End anchor: a large block comment that won't appear inside the replaced section
- Verify with `python3 -c "content=open('f').read(); print(content.index('END_ANCHOR') - content.index('START_ANCHOR'))"` before splicing

**Always validate syntax after splice:**
```bash
node --input-type=module < main.js 2>&1 | grep -v "Warning\|document\|MODULE"
# Only 'ReferenceError: document is not defined' is acceptable (Node has no DOM)
# Any SyntaxError or duplicate identifier = splice went wrong
```

**Duplicate-declaration bug:** If the replaced section contained a function (`enterStage2`, etc.) that you also define in the new block, you'll get `SyntaxError: Identifier 'X' has already been declared`. Fix: grep for the old declaration and remove/stub it before the splice.

---

## Canvas 2D wireframe archive grid — preserving old visual style while changing layout

**User correction pattern:** When the user says "用上一版的样式，铺满" (use the previous version's style, fill screen), they want the **visual aesthetic preserved** — not a DOM/CSS redesign. Do NOT switch to DOM cards. Read the old Canvas drawCard() code first, understand its visual signature, then re-implement the grid layout on Canvas.

**Evans-home archive visual signature (Canvas 2D):**
- Black background (`#000`)
- White hairline rectangle border (`strokeRect`, alpha 0.2–0.9)
- Folded-corner tag in top-left (trapezoid shape, same white line)
- Code label (`■ ARC-001`) inside the folded corner
- Chinese title text mid-card, English subtitle below it, smaller
- Animated dot-matrix (`drawDots`) in lower card area — columns of 1×3.5px rects breathing with `sin(archiveTime)`
- Bottom inner rectangle hairline
- Hover: fill gradient overlay + brighter border
- Selected: strongest border, white glow

**Grid implementation (Canvas):**
```js
function getGridLayout() {
  const D    = archiveDPR;
  const W    = archiveW * D;
  const H    = archiveH * D;
  const COLS = 5;
  const ROWS = Math.ceil(PANELS.length / COLS);
  const PAD  = 22 * D;
  const GAP  = 14 * D;
  const availW = W - PAD * 2;
  const availH = H - PAD * 2 - 44 * D;  // top title bar
  const cardW  = (availW - GAP * (COLS - 1)) / COLS;
  const cardH  = (availH - GAP * (ROWS - 1)) / ROWS;
  const startX = PAD;
  const startY = 50 * D;
  return { D, W, H, COLS, ROWS, cardW, cardH, GAP, startX, startY };
}

// In drawArchive(), iterate all panels:
PANELS.forEach((panel, i) => {
  const col = i % COLS;
  const row = Math.floor(i / COLS);
  const x   = startX + col * (cardW + GAP);
  const y   = startY + row * (cardH + GAP);
  drawCard(ctx, x, y, cardW, cardH, panel, cardStates[i], D, isSelected);
});
```

**Hit-testing on Canvas grid:**
```js
function onArchiveMove(e) {
  const { D, COLS, cardW, cardH, GAP, startX, startY } = getGridLayout();
  const mx = e.clientX * D;
  const my = e.clientY * D;
  let hit = -1;
  for (let i = PANELS.length - 1; i >= 0; i--) {
    const col = i % COLS, row = Math.floor(i / COLS);
    const x = startX + col * (cardW + GAP);
    const y = startY + row * (cardH + GAP);
    if (mx >= x && mx <= x + cardW && my >= y && my <= y + cardH) { hit = i; break; }
  }
  archiveHover = hit;
  archiveCanvas.style.cursor = hit >= 0 ? 'pointer' : 'default';
}
```

**Side detail panel:** Keep as a DOM overlay (`position:fixed; right:0; transform:translateX(100%)`) even when the archive itself is Canvas — DOM is fine for the side panel, only the card grid needs to be Canvas to match the old style.

**Decision rule:**
- User said "重新排版" / "make it a grid" → DOM/CSS approach (flexible, easier)
- User said "用上一版的样式" / "保持原来风格" → Canvas approach, preserve drawCard() visuals

---

## DOM archive grid — fullscreen card grid with hover lift and slide-in detail panel

For an archive/gallery UI with many cards, a pure DOM/CSS approach beats Canvas 2D:

### Grid layout (fills any screen width)

```css
#arc-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
  padding: 20px 28px;
  overflow-y: auto;
}
```

`auto-fill` + `minmax` fills the screen regardless of viewport width — no hardcoded column count needed.

### Card hover lift (cubic-bezier spring feel)

```css
.arc-card {
  transform: translateY(0) scale(1);
  transition: transform 0.18s cubic-bezier(.34, 1.56, .64, 1),
              border-color 0.18s,
              box-shadow 0.18s;
}
.arc-card.hovered {
  transform: translateY(-6px) scale(1.02);
  border-color: rgba(137, 180, 250, 0.45);
  box-shadow: 0 12px 32px rgba(0,0,0,0.45);
}
```

Add/remove `.hovered` class via `mouseenter`/`mouseleave` JS listeners.

### Slide-in side detail panel (not modal)

```css
#arc-detail {
  position: fixed; top: 0; right: 0; bottom: 0; width: 360px;
  transform: translateX(100%);
  transition: transform 0.32s cubic-bezier(.4, 0, .2, 1);
}
#arc-detail.open { transform: translateX(0); }
```

Open/close by toggling `.open` class. No overlay, no z-index fight — the panel slides in from the right and the grid remains interactive.

### Tiling with repeating data (N×K copies)

To fill a full screen with 15 items (some screens need 45+), tile by repetition:

```js
const tiles = [...SCENES, ...SCENES, ...SCENES];  // 15 × 3 = 45 tiles
tiles.forEach((sc, idx) => {
  const realIdx = idx % SCENES.length;
  const card = document.createElement('div');
  card.dataset.idx = realIdx;
  // click handler: openDetail(realIdx)  ← always resolves to original data
});
```

### Injecting CSS dynamically (SPA pattern)

```js
function injectArchiveCSS() {
  if (document.getElementById('arc-css')) return;  // idempotent
  const st = document.createElement('style');
  st.id = 'arc-css';
  st.textContent = `/* ... all CSS ... */`;
  document.head.appendChild(st);
}
```

Call this at the end of `initArchiveDOM()`. The guard prevents duplicate injection if the function is called again.

---

## Instant hard-cut between stages (no fade delay)

**User request pattern:** "代码跑完不要停顿，直接切换" / "不要淡出，直接跳" — user wants zero delay between terminal ending and next stage appearing.

**Before (wrong):** fade-out + setTimeout delay:
```js
term.style.transition = 'opacity 0.7s ease';
term.style.opacity = '0';
setTimeout(() => {
  term.remove();
  layer.style.display = 'none';
  enterStage2();
  resolve();
}, 750);  // extra 750ms stall
```

**After (correct):** instant cut:
```js
term.remove();
layer.style.display = 'none';
enterStage2();
resolve();
```

No transition, no setTimeout wrapper. The next stage initialises and renders on the very next frame. Apply this pattern whenever the user says the transition "stops" or "pauses".

---

## Diagnosing silent ES module failures via browser_console

When the page loads but nothing animates, check function availability first:

```js
// Step 1: is the module even running?
JSON.stringify({
  jsLoaded: typeof runIntro,       // 'undefined' = module never ran
  scripts: Array.from(document.scripts).map(s => s.src),
})

// Step 2: fetch the JS directly to confirm CDN is serving new version
fetch('/main.v26.js?_=' + Date.now())
  .then(r => r.text())
  .then(t => { window.__jsHead = t.slice(0, 300); })
// then: window.__jsHead

// Step 3: navigate fresh, immediately read console
// browser_navigate() then browser_console() — errors appear in console_messages
```

**Common pattern:** `typeof runIntro === 'undefined'` but `window.__jsHead` shows correct new code → the module threw an error at parse/init time. Check `console_messages` for the actual error.
