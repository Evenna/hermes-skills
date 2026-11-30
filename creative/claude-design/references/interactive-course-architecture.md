# Interactive Course / Split-Pane Architecture

**Context**: Built for folio-v2 (June 2026) — a vibe-coding tutorial page that explains Bruno Simon's folio-2019 with the live site running in an iframe beside the lesson content.

---

## File Structure (multi-JS split to stay under 8K token write limit)

```
index.html          — shell: CSS tokens, layout, loads scripts in order
course-noise.js     — ambient noise particle canvas (background atmosphere)
course-chapters.js  — CHAPTERS[] data array (id, tab label, title, lead, demoHint, content key)
course-r1.js        — renderer functions for chapters 1–4 (intro, prepare, stack, matcap)
course-r2.js        — renderer functions for chapters 5–7 (physics, scene, steps)
course-r3.js        — renderer functions for chapters 8–9 (prompts, gotchas)
course-mount.js     — nav build, goTo(), IntersectionObserver, keyboard, bottom nav wiring
```

**Rule**: each `course-rN.js` ends with `Object.assign(window.RENDERERS, { key: renderFn, ... })`. Init in `index.html`: `<script>window.RENDERERS = {};</script>` before the renderer files load.

---

## HTML Layout Pattern

```
#app (flex, 100vh, overflow:hidden)
├── #demo-pane (flex:1)           ← left: fake browser + iframe
│   ├── #demo-topbar              ← colored dots + URL bar
│   ├── #demo-frame (iframe)      ← sandbox="allow-scripts allow-same-origin allow-forms"
│   └── #demo-highlight           ← per-chapter hint overlay, fades in/out 4s
└── #course-pane (width:420px)    ← right: chapter tabs + content
    ├── #chapter-nav              ← .ch-tab buttons, overflow-x:auto, scrollbar hidden
    ├── #ch-progress-wrap         ← 2px progress bar
    ├── #content-scroll           ← overflow-y:auto, scroll-behavior:smooth
    └── #bottom-nav               ← prev/next buttons + ch-counter
```

---

## Chapter Data Shape

```js
{
  id: 'physics',          // unique key
  tab: '🚗 物理引擎',      // nav tab label (emoji + short text)
  demoHint: '← 试着撞墙…', // overlay text on demo pane when this chapter is active
  title: '让小车',         // h1 first part
  titleEm: '真的会弹跳',   // italic/gold second part
  lead: '…',              // 2-3 sentence intro paragraph
  content: 'physics'      // key into window.RENDERERS
}
```

---

## Canvas Diagrams Inside Renderers

All inline Canvas diagrams use `requestAnimationFrame(() => { ... })` to defer drawing until the element is in the DOM after `innerHTML` sets. Pattern:

```js
function renderStack(el) {
  el.innerHTML = `... <canvas id="stack-diagram" width="372" height="180"> ...`;
  requestAnimationFrame(() => {
    const cv = document.getElementById('stack-diagram');
    if (!cv) return;
    const ctx = cv.getContext('2d');
    // draw ...
  });
}
```

Width: 372px matches the 420px panel minus 2×24px padding.

---

## Copy Button Pattern (for prompt boxes)

```js
function makeCopyBtn(text) {
  const btn = document.createElement('button');
  btn.className = 'copy-btn';
  btn.textContent = '复制';
  btn.addEventListener('click', () => {
    navigator.clipboard.writeText(text).then(() => {
      btn.textContent = '已复制 ✓';
      btn.classList.add('copied');
      setTimeout(() => { btn.textContent = '复制'; btn.classList.remove('copied'); }, 2000);
    });
  });
  return btn;
}
```

Strip HTML tags before copying: `text.replace(/<[^>]+>/g, '')`.

---

## Demo Pane Highlight Timing

```js
highlight.textContent = ch.demoHint;
highlight.classList.add('show');       // CSS: opacity:1, transition .4s
clearTimeout(highlight._t);
highlight._t = setTimeout(() => highlight.classList.remove('show'), 4000);
```

---

## CSS Tokens Used

Same dark editorial tokens as the main `claude-design` system:
`--bg #08090b`, `--card #13161b`, `--accent #4f8fff`, `--gold #c8a96e`, `--green #30d158`, `--orange #ff9f0a`, `--serif EB Garamond`, `--sans Space Grotesk`, `--mono JetBrains Mono`.

Panel width `--panel-w: 420px`. Left pane `flex:1 1 0` fills remaining space.

---

## Pitfalls

- **Canvas width 372px not 420px**: panel is 420px but has 24px padding each side → canvas must be 372 or less or it overflows horizontally.
- **`requestAnimationFrame` required for inline canvases**: `innerHTML` sets the element but it isn't in the live DOM for `getElementById` until the next paint tick. Always defer canvas init.
- **Iframe sandbox blocks some sites**: some sites refuse to load in iframes (X-Frame-Options). Test the target URL before finalizing. Bruno Simon's site loads fine as of 2026-06.
- **Nav tab scroll**: set `overflow-x: auto; scrollbar-width: none` on `#chapter-nav` and call `activeTab.scrollIntoView({ inline: 'center' })` in `goTo()` so tabs don't overflow when there are 9+.
