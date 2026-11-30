---
name: interactive-explainer
description: "Build beginner-friendly interactive explainer / courseware web pages: split-pane demo + zero-code analogies + animated canvas diagrams + copy-paste AI prompts. For teaching tech to non-coders."
tags: [courseware, explainer, education, beginner, vibecoding, analogy, canvas, static-html, github-pages]
---

# Interactive Explainer (Zero-Code Courseware)

Build side-by-side interactive course pages that teach complex technical projects to complete beginners. The viewer sees a live demo on the left and a chapter-by-chapter explanation on the right.

## When to use this skill

- User wants to explain a technical project to a non-technical audience
- User asks for a "Vibe Coding tutorial" or "how-to-replicate" guide for a creative dev project
- Audience has **zero coding background** — explaining what tools do, not how they work internally

## Core Rule: No Code Blocks

> Code blocks are the #1 cause of beginners disengaging. Remove them entirely.

If you need to illustrate a concept that normally takes code:
- Use a **life analogy card** instead (see Analogy Pattern)
- Use a **Canvas 2D diagram** that animates the concept
- Use a **step-card with plain-language** description

## Layout: Split Pane

```
┌─────────────────────┬──────────────────────┐
│  Left: live demo    │  Right: chapter panel │
│  iframe embed or    │  tabs + scroll area   │
│  hosted preview     │  + prev/next buttons  │
└─────────────────────┴──────────────────────┘
```

- Left pane: `flex:1`, contains `<iframe>` or Canvas demo
- Right pane: fixed ~430px, contains tabs + scroll + bottom nav
- Progress bar at top of right pane (fills as chapters advance)
- Bottom nav: prev ← | chapter X / N | → next

## File Structure (pure static, no build step)

```
project/
  index.html       ← layout shell + all CSS
  noise.js         ← floating particle bg canvas
  chapters.js      ← window.CHAPTERS = [...] data
  r1.js            ← render functions for chapters 1-3
  r2.js            ← render functions for chapters 4-6
  r3.js            ← render functions for chapters 7-9
  mount.js         ← tab click / keyboard nav / goTo(i)
```

For 12-chapter builds, add `r4.js` for chapters 7-9 (technical deep-dives) and shift the original Ch7-9 (milestones/prompts/traps) to `r3.js`. Naming stays non-sequential (r1/r2/r4/r3) to preserve r3 as the final chapter group — this is intentional, don't rename to r1/r2/r3/r4 in source order.

Split render functions across files to avoid single-file >8K token stream timeout.

## Content Architecture (9 or 12 Chapters)

**9-chapter structure** (standard):

| # | Chapter | Purpose |
|---|---------|---------|\n| 1 | 先玩一遍 | Experience the demo first — no explanation |\n| 2 | 它是怎么做的 | Big picture: 3 systems working together |\n| 3 | 用什么工具 | Kitchen analogy: tools as cookware |\n| 4 | 为什么好看 | Core visual technique in life terms |\n| 5 | 核心机制 | The main technical mechanism (physics / shader / etc.) |\n| 6 | 场景设计 | How the space/map/layout is structured |\n| 7 | 怎么开始做 | 7 milestones, each independently runnable |\n| 8 | 怎么跟AI说 | Ready-to-paste AI prompts per milestone |\n| 9 | 会遇到什么坑 | Top 5 beginner traps + copy-paste fix prompts |

**Extended to 12 chapters** when the project has deep technical layers (e.g. a 3D+WebGL library):

| # | Chapter | Purpose |
|---|---------|---------|
| 1-3 | (same) | Experience → Big picture → Tools |
| 4 | 缓动曲线 | Visual design principle: easing = rhythm |
| 5 | Stagger | Cascade/domino effect pattern |
| 6 | Scroll Observer | Scroll-triggered animation |
| 7 | 技术揭秘 | Under the hood: Three.js + GLB + Draco — how 3D models load |
| 8 | 动效架构 | Four-layer architecture model for complex animations |
| 9 | Timeline深讲 | Deep dive into timeline orchestration |
| 10 | 怎么开始做 | 8 milestones for this specific project |
| 11 | 怎么跟AI说 | Chapter-specific prompts |
| 12 | 会踩什么坑 | 6 traps + fix prompts |

File split for 12 chapters: r1 (Ch1-3), r2 (Ch4-6), r4 (Ch7-9, named r4 to avoid r3 conflict), r3 (Ch10-12). Adjust `mount.js` `renderMap` and `index.html` tabs accordingly.

## Analogy Pattern

For every technical concept, find a **real-world parallel the viewer already knows**:

```
Three.js    → 舞台布景师 (stage designer)
Cannon.js   → 物理老师 (physics teacher who calculates where things land)
GSAP        → 导演 (director who calls "lights at 3 seconds")
Matcap      → 把光照烘焙进一张照片贴到物体上 (vs. setting up real lights)
物理引擎     → 看不见的平行世界，每秒60次把坐标告诉视觉层
Anime.js    → 网页版「幻灯片动画面板」，但比 PPT 强100倍
Timeline    → 乐谱 — 钢琴第0秒进，小提琴第3秒进，鼓第5秒进
Stagger     → 骨牌 — 推第一张，后面依次倒下，间隔固定
Scroll Observer → 路灯感应器 — 人走近就亮，人离开就灭
Draggable   → 磁铁 — 拖动后松手弹回，带惯性
Spring      → 橡皮筋 — 拉到终点松手，先超过再振荡停稳
缓动曲线    → 赛车的油门/刹车节奏 — 速度变化创造「感觉」
```

**Structure of an analogy card:**
```html
<div class="analogy">
  <div class="analogy-icon">[emoji]</div>
  <p>想象你有…… [familiar scenario]<br>
  [technical concept] 的做法：[mapped to familiar scenario]<br>
  结果？[outcome] — <em>[why this matters</em></p>
</div>
```

## Animated Canvas Diagrams

Use inline `<canvas>` + `requestAnimationFrame` to animate concepts that would otherwise need code or static images.

**Patterns proven to work:**
1. **System flow diagram** (e.g. Cannon→Three.js→Screen): 3 colored boxes with animated dashed arrows
2. **Physics sync animation**: two colored rectangles (orange=physics, blue=visual) moving along the same path with slight lag, connected by a dashed line
3. **Isometric map**: top-down view with zones, roads, and a car marker
4. **Matcap comparison**: draw a radial-gradient sphere on left, morphed shape on right, arrow between them
5. **Easing comparison**: two balls on parallel tracks, same progress `t`, different easing functions — linear ball (blue `#4f8fff`) vs elastic ball (purple `#bf5af2`), looped every 120 frames
6. **Stagger wave**: N colored rectangles, each with `delay = i * STAGGER`, progress = `(t - delay) % CYCLE / (CYCLE * 0.45)`, easeOut applied, balls drop from above — visually shows bone-domino cascade
7. **Scroll observer sync**: vertical scrollbar + thumb (animated), dashed arrow to moving element whose X-position and opacity track `scrollPos / 100`
8. **Milestone roadmap**: horizontal row of N colored rounded boxes with arrows between them, step number large + label small inside

**Utility function needed for canvas color ops:**
```js
function hexToRgb(hex) {
  const r = parseInt(hex.slice(1,3),16);
  const g = parseInt(hex.slice(3,5),16);
  const b = parseInt(hex.slice(5,7),16);
  return `${r},${g},${b}`;
}
// Usage: ctx.fillStyle = `rgba(${hexToRgb('#4f8fff')},0.18)`;
```

Rules:
- Draw on dark bg `#0d1015` 
- Use the color palette: `#4f8fff` (blue) / `#ff9f0a` (orange) / `#30d158` (green) / `#c8a96e` (gold) / `#bf5af2` (purple)
- Labels in `JetBrains Mono` 9–12px, captions below canvas in mono 10px
- Always put canvas draw code inside `requestAnimationFrame(()=>{...})` to ensure DOM is ready
- Set `cv.width = cv.parentElement.offsetWidth || 382` before drawing — otherwise canvas is 300px default and clips on narrow panes

## AI Prompt Blocks (Chapter 8)

Each milestone gets a full copy-paste prompt. Format:

```html
<div class="prompt">
  <div class="prompt-lbl">直接复制给 AI</div>
  <pre class="prompt-body" id="p1">[prompt text here]</pre>
  <button class="copy-btn" onclick="navigator.clipboard.writeText(...)">复制</button>
</div>
```

**Prompt content rules:**
- Start with: "帮我用 Vite 搭一个 Three.js 项目，在现有代码基础上……"
- Each prompt is self-contained: specifies what to add AND what context to carry forward
- Ends with: "我现在的代码是：[把你当前的代码粘贴在这里]" — teaches the correct Vibe Coding workflow
- No jargon — if a technical term must appear, immediately explain it in parentheses

## Trap Cards (Chapter 9)

For each common pitfall:
1. **Name it** in plain language ("白屏，什么都看不到")
2. **Explain root cause** in one sentence, no tech jargon
3. **Provide a copy-paste fix prompt** the user can paste directly to AI

Avoid writing "check your CORS settings" or similar developer-speak. Write: "因为浏览器不让直接读取本地文件，要通过开发服务器。" Then give the exact AI prompt to fix it.

## Target Audience Check (before writing)

Before writing any content chunk, ask: *Can a high school student with no programming background understand this sentence?*

If the answer is no:
1. Remove technical terminology or replace with analogy
2. Use numbers/quantities to make things concrete ("每秒60次" not "60fps")
3. Use contrast ("不是假装在动，是真的遵循物理规律")

## Design Tokens

```css
--bg:#08090b; --surf:#0d1015; --card:#13161c;
--txt:#e8e6e0; --txt2:#8a8f98; --txt3:#4a4e57;
--accent:#4f8fff; --green:#30d158; --orange:#ff9f0a;
--gold:#c8a96e; --purple:#bf5af2;
--serif:'EB Garamond',Georgia,serif;
--sans:'Space Grotesk',system-ui,sans-serif;
--mono:'JetBrains Mono',monospace;
```

## Deployment

Pure static files → push to `evans-home` repo subdirectory → GitHub Pages auto-deploys. No build step, no Actions needed.

## Live Demo Stage (preferred for embed-blocked sites)

When the target site blocks iframe embedding (`X-Frame-Options: SAMEORIGIN` / CSP `frame-ancestors 'self'`), **do NOT fall back to a link card**. A link card leaves the left pane dead. Instead, build a **per-chapter live demo stage** using the library itself.

### Architecture

```
#stage (flex:1, left pane)
  ├── #demo-area      ← library-driven animations run here
  ├── #ch-overlay     ← "Ch.0N · 章节名" label, top-left
  └── #demo-badge     ← "● Live Demo" badge, bottom center

demos.js              ← window.DEMOS[0..N-1], one fn per chapter
mount.js              ← calls DEMOS[current]() on every goTo(i)
```

### Demo function contract

```js
window.DEMOS[i] = function() {
  const area = clearStage();   // clears DOM + pauses old instances
  setDemoLabel('描述');
  setChOverlay('Ch.0N · 名称');
  // Build DOM, run real library animations
};
```

`clearStage()` must: (1) set `area.innerHTML = ''`, (2) pause/null `window._demoAnime`, (3) cancel `window._demoRaf`.

### Why this beats iframe + fallback

- Left pane is always alive — never shows a dead state
- Each demo directly illustrates its chapter's concept in real time
- Uses the actual library via CDN — "the demo IS what we're teaching"
- No third-party embed permission dependency

> **Pitfall:** Do NOT revert to the iframe approach once the live demo stage is in place. The fallback card approach was tried and rejected — the empty left pane feels broken to users even though it technically explains why. See `references/animejs-explainer-pattern.md` for the full history.

---

## Compact Right-Panel Tutorial (distinct sub-pattern)

When the goal is a **single-project explainer where the real site IS embeddable**, use the compact 7-slide right-panel format instead of the full 9-chapter layout.

**When to use this instead of 9-chapter:**
- Site is iframe-embeddable (no X-Frame-Options block)
- Audience wants to "experience + learn simultaneously" — not a deep course
- Slides should be self-contained cards, not tab-based chapters
- No AI prompt section needed (just "how to replicate" steps)

### File structure (4 files, no build step)

```
project/
  index.html    ← layout shell + NO JS beyond loading scripts
  style.css     ← all styles separated out (avoids 8K token write timeout)
  slides.js     ← window.SLIDES = [{id, html}, ...] — content only
  app.js        ← goTo(), dot nav, keyboard, swipe, resize handle drag
```

> **Critical:** Split CSS into its own file. A single HTML file with all CSS + slides + app JS will exceed 8K tokens and trigger a stream timeout on write. Always write as 4 separate files.

### Layout

```
┌─────────────────────────────┬─────────────────┐
│  Left: sim panel (flex)     │  Right: 380px   │
│  <iframe> full height       │  tutorial panel │
│                             │  header (logo + │
│  hint text fades after 4s   │  progress bar)  │
│                             │  slides area    │
│                             │  bottom nav     │
└─────────────────────────────┴─────────────────┘
```

- `#sim-panel`: `position:fixed; left:0; width:calc(100vw - 380px)`
- `#tutorial-panel`: `position:fixed; right:0; width:380px`
- `#resize-handle`: 4px bar at the boundary, `cursor:ew-resize`, mousemove drag to resize both panels
- Hint text: `position:absolute; bottom:18px; left:50%; animation: hintFade 4s ease-in-out 2s forwards`

### Slide format

```js
window.SLIDES = [
  { id: 'cover', html: `<div class="cover-slide">...</div>` },
  { id: 'what',  html: `<div class="s-eyebrow">...</div><div class="s-title">...</div>...` },
  // ...7 total
];
```

Slides container uses `display:flex` + `transform:translateX(-${cur * 100}%)` for smooth slide transition.

### 7-slide content structure (for WebGL/shader/technical projects)

| # | Slide | Purpose |
|---|-------|---------|
| 0 | 封面 | Title, tech tags, one-line hook |
| 1 | 这是什么 | 3 key facts — not video, runs on GPU, based on real physics |
| 2 | 用了什么技术 | Tech stack as layered cards (HTML → WebGL → GLSL → JS) |
| 3 | 工作原理 | 5–6 numbered steps, each one sentence, plain language |
| 4 | 参数解读 | 2-col param grid — name, plain value label, plain desc, tip |
| 5 | Vibe Coding 步骤 | 5 numbered steps: Fork → Pages → config → AI → embed |
| 6 | 项目定制改动 | What this specific project added on top of the open source base |

### Design tokens (compact panel, differs from 9-chapter palette)

```css
--bg: #0a0b0d; --panel: #0f1014;
--blue: #0A84FF; --green: #30D158; --orange: #FF9F0A;
--txt: rgba(245,245,247,0.95); --txt2: #8a8f98; --txt3: #3a3e47;
```

Cards use the memory-spec glassmorphism:
```css
background: linear-gradient(135deg, rgba(255,255,255,.065), rgba(255,255,255,.02));
border: 0.5px solid rgba(255,255,255,.1);
box-shadow: inset 0 1px 0 rgba(255,255,255,.12);
backdrop-filter: blur(20px);
```

### Navigation (app.js)
- `goTo(n)`: update `transform`, progress bar width `((cur+1)/TOTAL)*100%`, dots, step label, reset scroll
- Keyboard: ArrowRight / ArrowDown → next; ArrowLeft / ArrowUp → prev
- Touch swipe: `dx < -40` → next; `dx > 40` → prev (touchstart/touchend, passive)
- Resize handle: mousedown → mousemove → clamp panelW to [300, 600]
- `window.tutPrev` / `window.tutNext` for HTML onclick buttons

### Reference
See `references/webgl-fluid-tutorial-pattern.md` for the complete file listing from the first build.

---

## Showcase / Gallery Courseware (distinct sub-pattern)

When the goal is a **showcase of finished work** (not a tutorial), the rules are different:

> **Rule: Real sites, not demos.** When showing creative coding projects, always embed the *actual live website* in an iframe. Canvas demo substitutes are rejected — they look like toys next to the real thing and defeat the purpose of showing what's possible.

### Workflow for showcase slides
1. **Collect candidate URLs** first — don't build until you have real URLs
2. **Check iframe embeddability** before writing any HTML (see pitfall below)
3. **Split layout: 380px info panel left, iframe right** — use `grid-template-columns: 380px 1fr`
4. **For non-embeddable sites**: show a styled "open in new tab" card, NOT a canvas re-implementation
5. **Info panel content**: category eyebrow, award badge (if any), title, author, 2-paragraph description with `<strong>` highlights, tech tags, external link

### Iframe embeddability check (fast, before building)
```bash
# Check all candidates in one pass
for url in "https://site1.com" "https://site2.com"; do
  echo "=== $url ==="
  curl -sIL --max-time 5 "$url" 2>/dev/null \
    | grep -iE '(x-frame-options|frame-ancestors|HTTP/|location:)' | head -4
done
```
- `X-Frame-Options: DENY` or `SAMEORIGIN` → not embeddable → show link card
- No X-Frame-Options header → embeddable → use iframe
- Check redirects too (follow with `-L`)

### Cover slide for showcase format
- Full-bleed dark (#08090a) with subtle grid overlay
- Large display type: `clamp(64px, 10vw, 130px)`, tight tracking `-.05em`
- Subtitle listing the categories covered
- Bottom scroll hint animating with CSS `@keyframes bob`

## Left Stage: Decision Tree

**Three options, in priority order:**

1. **Self-hosted GitHub Pages mirror** (best) — If the target site blocks embedding but you've already created a `website-mirror` of it, embed the mirror via iframe. GitHub Pages never sets `X-Frame-Options`, so a mirror is always embeddable. The user gets the real 3D/WebGL/animation experience, not a canvas re-implementation. Confirm with `curl -sI https://owner.github.io/repo/ | grep -i frame` — no header = embeddable.

2. **Per-chapter live demo stage** (fallback when no mirror exists) — Load the library via CDN (`demos.js` pattern below). Each demo uses the real library and illustrates the chapter concept directly.

3. **Styled link-out card** — Only for showcase format, never for courseware. Courseware with a dead left pane feels broken.

**Never embed a third-party origin directly.** Most interesting sites block embedding (`X-Frame-Options: SAMEORIGIN`). Even when it works initially, the 3-second fallback detection leaves a blank stage during load.

**Better pattern when no mirror exists: per-chapter live demos using the actual library being taught.**
- Load the library via CDN in `index.html`
- Create `demos.js` with `window.DEMOS[chapterIndex] = function() { ... }` for each chapter
- Each demo uses the real library (e.g. real `anime()` calls, not canvas re-implementations)
- `mount.js` calls `window.DEMOS[current]()` alongside the chapter render function on every tab change
- This means the left stage IS the teaching tool — it demonstrates exactly what the chapter explains

```js
// demos.js pattern
function clearStage() {
  const area = document.getElementById('demo-area');
  area.innerHTML = '';
  if (window._demoAnime) { try { window._demoAnime.pause(); } catch(e){} window._demoAnime = null; }
  if (window._demoRaf) { cancelAnimationFrame(window._demoRaf); window._demoRaf = null; }
  return area;
}
window.DEMOS[0] = function() {
  const area = clearStage();
  // ... real anime.js code here
};
```

Canvas diagrams in the RIGHT panel are still fine for static concept illustrations (easing curve comparison, architecture stack). The LEFT stage should use the real library.

## Content Angle: 从零用AI对话实现 (critical for Evans audience)

When building a tutorial for Evenna / Evans audience, the correct pedagogical angle is:

> **「从一个空白文件，用AI对话说出这个效果」** — not a tech explainer, not a fork-from-source guide.

Two angles that were tried and explicitly rejected:

1. ❌ **Tech explainer angle** — "这是什么技术 / 工作原理 / 着色器参数"  
   → Rejected: "讲解不太好，我是面向小白"

2. ❌ **Fork-from-source angle** — "找开源源码 → Fork → 改默认参数"  
   → Rejected: "不找源代码，直接从0实现"

3. ✓ **从零AI对话角度** — Start from empty file, use natural language with AI to build it step by step:
   - Slide 1: 你在做什么（一个 index.html，液体是算的，用显卡）
   - Slide 2: 听说过这些词就够了（HTML/WebGL/Shader — 不需要学，只需要能跟AI说）
   - Slide 3: 第一句话怎么说（完整可复制的起始 Prompt → 存成 index.html）
   - Slide 4: 效果出来了但不好看，怎么迭代（颜色/发光/流动/开场动画）
   - Slide 5: 让它变成「你的」（叠文字/改交互/加彩蛋）
   - Slide 6: 怎么发布上线（GitHub Pages 三步）
   - Slide 7: 改坏了怎么办（F12报错/缓存/永远让AI给完整文件）
   - Slide 8: Vibe Coding本质总结（你是导演，AI写代码；描述越具体越准；迭代是正常的）

**Key framing principle**: The audience's job is not to understand the technology — it's to describe what they want clearly enough for AI to build it. Every slide should reinforce this.

**Starting prompt template to give users** (copy-pasteable):
```
我想做一个网页，打开后全屏显示一个实时流体模拟效果，像彩色液体在流动。
用 WebGL 实现，鼠标拖动时在那个位置倒入彩色颜料，颜料会顺着物理规律扩散。
背景是黑色，颜色鲜艳。
帮我生成一个完整的 index.html 文件，所有代码都在这一个文件里，
不要分成多个文件，不要依赖外部库。
```

**Iteration prompt framing**: Each iteration step should give the concrete phrasing, e.g.:
- 「颜色太暗了，我想要更鲜艳的霓虹色调，像紫色、青色、粉色。帮我修改颜色生成的部分，给我完整修改后的 index.html。」
- Not just「modify the color」— give the exact words to paste.

**Fix prompt framing**: For debugging, always give the copy-paste sentence:
- 「我现在的 index.html 是这个（粘贴全部代码）。我想实现___，帮我修改，给我完整的新版本。」

## Pitfalls

- **Showing code blocks kills beginner engagement** — even a short snippet makes non-coders feel excluded. Always convert to analogy or step-card.
- **"Technical but simplified" ≠ beginner-friendly** — "Three.js is a JavaScript library for 3D rendering" is still jargon. Use: "Three.js 是浏览器里的3D画布，你看到的所有立体东西都画在上面。"
- **Canvas draw code needs `requestAnimationFrame` wrapper** — if you query `document.getElementById()` before DOM settles, the canvas element will be null (render function runs before HTML is written to DOM). Always wrap in `requestAnimationFrame(()=>{...})` or `setTimeout(()=>{...},0)`.
- **Canvas RAF loops stack up on chapter change** — each chapter that starts a `requestAnimationFrame` loop must expose a stop handle so `mount.js` can cancel it before rendering the next chapter. Pattern: `cv._stopAnim = () => { if (rafId) cancelAnimationFrame(rafId); }`. In `mount.js`, call `wrap.querySelectorAll('canvas').forEach(cv => cv._stopAnim?.())` before every `goTo()`. Without this, switching chapters leaves orphaned RAF loops running in the background, draining CPU.
- **`ctx.roundRect()` availability** — `ctx.roundRect()` is Chromium 99+ / Firefox 112+; use a hand-written helper for broader compat: `function roundRect(ctx,x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();}` — define once in r1.js, available globally.
- **Shared utilities across r1/r2/r3 files** — define `hexToRgb()`, `roundRect()`, and any other canvas helpers in r1.js (loaded first). r2.js and r3.js can call them without re-declaring. If r2.js calls a function defined only in r2.js but r1.js needs it later during a reorder, it breaks silently — keep all shared utilities in r1.js.
- **Copy-button state across render files** — for Prompt / Trap copy buttons that need access to their text content after render, store the arrays on `window` (e.g. `window._prompts = [...]`, `window._traps = [...]`). The `onclick` handler references the global by index. This is the simplest pattern for multi-file courseware without a bundler.
- **Split render files to avoid token stream timeout** — a single JS file with all 9 chapter render functions will exceed 8K tokens and cause write stream to time out. Split into r1/r2/r3 (~3 chapters each).
- **Avoid emoji in tab labels on some screens** — fine for desktop but test on mobile if needed.
- **Canvas demos ≠ real projects in showcase context** — when the user says "show the actual project," building a canvas re-implementation is wrong. They want the real site in an iframe. Only fall back to canvas if the site genuinely cannot be embedded (DENY/SAMEORIGIN). In that case, build a **live demo stage** (see section above) — NOT a link-out card.
- **Link-out fallback card is NOT sufficient for courseware** — a card saying "该网站限制了嵌入，点击新标签页打开" leaves the left pane dead. Users will complain ("还是无法嵌入"). The correct response when iframe is blocked: build the live demo stage — per-chapter demos using the library itself via CDN. This is better than the real site anyway: each demo illustrates exactly the chapter concept.
- **iframe sandbox for GitHub Pages mirrors** — `sandbox="allow-scripts allow-same-origin allow-popups"` works correctly for GitHub Pages mirrors. For third-party origins (animejs.com, etc.), iframe is almost always blocked by `X-Frame-Options`. If iframe fails for a third-party site, use the **live demo stage** pattern. For a showcase build, use a styled link-out card. Never leave the left pane blank or broken.
- **Self-hosted mirror → iframe is the best courseware pattern** — When you control the mirror (e.g. `evenna.github.io/animejs-mirror/`), embedding it via iframe gives the real 3D/model/animation experience. GitHub Pages never sets X-Frame-Options, so a mirror is always embeddable. Use `loading="eager"` + a loading overlay (spinner div with `transition:opacity .6s`) that hides on the iframe `load` event. Add `sandbox="allow-scripts allow-same-origin allow-popups"` for safety.
- **Detect iframe block at runtime** — use a `setTimeout(..., 3000)` after page load to try accessing `iframe.contentDocument`. If it throws or the doc title is empty, show a fallback `<div>` with a link to open the site in a new tab. Don't just show a broken embed — swap it out entirely.
- **Tab labels for 9+ chapters: use numbers only** — text tab labels overflow and need horizontal scroll on 9 chapters. Use numeric labels (`1` through `9`) with `title` tooltips for the full chapter name. Much cleaner.
- **Chapter-specific prompt starters** — for CDN-based projects (no npm/Vite), start prompts with: `「帮我在现有的 index.html 基础上……我只需要复制粘贴一个完整的 index.html 文件」` instead of the Vite-specific opener. Match the project's actual setup.

## References

- `references/folio-v3-pattern.md` — full chapter structure, analogy map, and copy-paste prompt templates from the folio-2019 (Bruno Simon) courseware build
- `references/animejs-explainer-pattern.md` — Anime.js courseware build: iframe-block detection pattern, canvas diagram recipes (easing/stagger/scroll), CDN-variant prompt templates, full analogy bank for Anime.js concepts
- `references/vibe-coding-showcase-sites.md` — curated list of confirmed-embeddable art-grade vibe coding sites (Awwwards-tier, verified June 2026) + non-embeddable list + proven slide structure for showcase format
