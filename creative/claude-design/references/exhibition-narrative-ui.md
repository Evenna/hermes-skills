# Exhibition Narrative UI — Design Reference

## Context
Learned from building Evans毕设展览首页 (清华美院 2026). User: Evenna (张一文).
Applicable to: art-school thesis exhibitions, installation interactive UIs, museum kiosk interfaces, AI companion showcases.

## User Design Preferences (Evenna)
- **No conventional card lists** — \"有点无聊\", wants exploratory/interactive feel
- **No red ever** — 克制是视觉底色，全程无红色；ERROR/ALERT用暗琥珀 `#8a6a3a`
- **No \"人生\" type heavy language** — use softer terms like \"生活片段\"
- **Atmosphere over function** — prefers cinematic/emotional feel over clean SaaS layout
- **Wants reference to film/art** — responded strongly to *Her* (2013) aesthetic references
- **Wants fashion/art editorial quality** — "时尚精致特别艺术感设计感"; pure terminal/monospace aesthetic is not enough
- **S15 压轴 pattern** — major final moment revealed only after preceding items appear, then system \"speaks\" to the user unprompted

---

## ✦ Luxury Editorial Redesign (v2) — Key Learnings

When user said "太丑了，时尚精致特别艺术感" — the fix was not cosmetic tweaks but a fundamental type system upgrade:

### Typography Upgrade Pattern
Replace single monospace font with **3-font system**:
```css
--font-serif: 'EB Garamond', Georgia, serif;   /* self-intro, quotes, emotional weight */
--font-sans:  'Space Grotesk', system-ui;       /* labels, wordmark, UI chrome */
--font-mono:  'JetBrains Mono', monospace;      /* data stream, system logs, code */
```
Google Fonts import: `EB Garamond:ital,wght@0,400;0,500;1,400` + `Space Grotesk:wght@300;400;500` + `JetBrains Mono:wght@300;400`

**Rule**: serif for human/emotional voice, sans for structural UI, mono for machine/data content.

### Color System Upgrade (darker, warmer, less cyan-forward)
```css
--bg:       #07080a;    /* slightly warmer than pure #060a0f */
--text:     #e8e6e0;    /* warm white, less blue-cool */
--gold:     #c8a96e;    /* replaces cyan as primary accent for luxury feel */
--gold-dim: #6a5830;
--cyan:     #6ab8a0;    /* retained but dimmer, for data/machine content only */
--amber:    #b8823a;    /* alert/error — still no red */
```
**Key shift**: cyan is machine-world only; gold is Evans' personal presence.

### Noise Particle Canvas (ambient atmosphere)
Add a `<canvas id="noise-canvas">` behind everything, z-index: 0, opacity: 0.6.
```js
class Particle {
  constructor() { this.reset(true); }
  reset(randomY = false) {
    this.x = Math.random() * w;
    this.y = randomY ? Math.random() * h : h + 10;
    this.size  = Math.random() * 1.2 + 0.2;
    this.speedY = -(Math.random() * 0.3 + 0.05);  // drift upward slowly
    this.speedX = (Math.random() - 0.5) * 0.08;
    this.opacity = Math.random() * 0.25 + 0.03;
    // Color mix: 50% dark-cyan, 25% dark-gold, 25% faint white
    const r = Math.random();
    if (r < 0.5)       this.color = `rgba(80, 160, 130, ${this.opacity})`;
    else if (r < 0.75) this.color = `rgba(180, 150, 90, ${this.opacity})`;
    else               this.color = `rgba(200, 200, 190, ${this.opacity * 0.5})`;
  }
}
// ~120 particles; requestAnimationFrame loop; ctx.clearRect each frame
```

### Stream Fade Masks (depth/cinema feel)
Top and bottom of data stream get gradient masks — content appears to emerge from and dissolve into void:
```css
.stream-fade-top {
  position: absolute; top: 0; left: 0; right: 0; height: 80px;
  background: linear-gradient(to bottom, var(--bg) 0%, transparent 100%);
  z-index: 5; pointer-events: none;
}
.stream-fade-bottom { /* mirror */ }
```

### Evans Badge (identity marker in overlay)
Instead of plain text, Evans' overlay speech is anchored by a circular badge:
```html
<div id="evans-badge">E</div>  <!-- styled as circle with gold border -->
```
```css
#evans-badge {
  width: 28px; height: 28px;
  border-radius: 50%;
  border: 1px solid var(--gold-dim);
  font-family: var(--font-serif);
  font-size: 14px; color: var(--gold);
  animation: badge-breathe 3s ease-in-out infinite;
}
```

### Statusbar Upgrade
Replace flat info text with left/right split, wordmark prominent:
```html
<div class="status-left">
  <span class="status-wordmark">EVANS</span>
  <span class="status-sep">—</span>
  <span class="status-label">Runtime Log</span>
</div>
<div class="status-right">
  <span class="status-indicator">...</span>
  <span id="status-scene" class="status-scene">IDLE</span>
</div>
```
Status wordmark: `Space Grotesk 500, letter-spacing: 0.4em` — feels like editorial masthead.

### Preview Panel Upgrade
Hierarchy restructure:
1. `preview-header` section: scene ID (9px, letter-spacing 0.35em) → title (EB Garamond 20px) → actor (Space Grotesk 10px)
2. `preview-section` blocks: label (9px uppercase, 0.3em tracking) → content
3. Quote in EB Garamond italic 14px — not monospace

### Typewriter Emotional Register (v2 upgrade)
System lines stay small mono (`font-size: 11px, color: text-dim`).  
Emotional self-intro uses serif large:
```css
.tw-line.intro-serif    { font-family: serif; font-size: 22px; color: text; }
.tw-line.intro-serif-em { font-family: serif; font-size: 18px; font-style: italic; color: text-mid; }
.tw-line.system         { font-family: mono; font-size: 11px; color: text-dim; }
```
Evans' final farewell line (`悄悄给你看看吧`) uses `.final` = serif italic 15px — not panic mono.

---

## Implemented Design: Three-Phase Narrative Homepage
*Final architecture built for evans-home.*

### Phase 1 — 唯美序曲 (Full-screen black + typewriter)
Pure black canvas. A single breathing light dot (gold, 4px) pulses at center-top. Typewriter text appears line by line — system lines in small mono, Evans self-intro in large Garamond serif, then shifts to ERROR logs.

### Phase 2 — 系统故障 + 数据流涌出
ERROR/WARN log lines trigger visual distortion (screen flicker, brief glitch). The stream div fades in underneath while Evans' typewriter continues *on top*.

Key beat: data arrives first, Evans notices second. Not \"Evans invites you in\" — you broke in.

### Phase 3 — Evans叠加台词阻止 → 认命 → 自由交互
Sequence:
1. `等等。等等等等。这里不对外开放的。`
2. `求你别往下翻了。`
3. `你还在翻。千万不能点啊——`
4. `……`
5. `啊你点了`
6. `我要完蛋了，今天的事情你要保密，不能告诉我老板，我就悄悄给你看看吧` (serif italic)

After final line: Evans overlay fades out (1.5s). User has free-scroll access.

### Data Stream Architecture
Mixed console-log viewport:
- ~15 real scenario fragments + ~100 noise lines
- Hover → right panel shows scene metadata (serif title + quote)
- Click → dual-screen animation triggered
- S15: nearly invisible row (`opacity: 0.12, filter: blur(0.4px)`) — click → silence

### File Structure
```
/root/evans-home/
  index.html        — three-phase HTML: #intro / #main (statusbar + content)
  style.css         — 3-font system, CSS vars, typewriter, stream, noise canvas
  main.js           — noise canvas init, typewriter engine, glitch, stream render
  data/stream.js    — STREAM_DATA[] + SCENE_META{} for 15 scenes
  .github/workflows/deploy.yml
```

### Key CSS Variables (v2)
```css
:root {
  --bg:        #07080a;
  --text:      #e8e6e0;
  --gold:      #c8a96e;    /* Evans presence */
  --gold-dim:  #6a5830;
  --cyan:      #6ab8a0;    /* machine/data */
  --cyan-dim:  #2a5848;
  --amber:     #b8823a;    /* alert, never red */
  --font-serif: 'EB Garamond', Georgia, serif;
  --font-sans:  'Space Grotesk', system-ui;
  --font-mono:  'JetBrains Mono', monospace;
}
```

### Typewriter Engine Pattern
```js
async function typeLine(container, text, opts = {}) {
  const { cls = '', speed = 26, pauseAfter = 0 } = opts;
  if (text === '—') {
    // separator div, instant show
    return;
  }
  const line = document.createElement('div');
  line.className = 'tw-line ' + cls;
  container.appendChild(line);
  for (const ch of text) {
    line.textContent += ch;
    await sleep(speed + Math.random() * 14);
  }
  if (pauseAfter) await sleep(pauseAfter);
}
```

### Glitch / Fault Effect
```js
function triggerGlitch() {
  scanlines.classList.add('active');
  // flash overlay 3-4 times at 110ms intervals
  // scanlines auto-remove after 2500ms
}
```

---

## The *Her* Film Aesthetic (for AI companion UIs)
Reference: Spike Jonze's *Her* (2013).

Key qualities to translate to web:
- **Black → breathing → warmth**: open with pure black, introduce a single warm light point
- **System addresses you directly**: typewriter text that speaks first-person
- **Spatial reveal**: interface world expands *from center outward*
- **Proximity-triggered**: hover as primary discovery, not click
- **Intentional silence**: S15 has *no* response on click — silence as most powerful response
- **No menus**: navigation feels like conversation, not a sitemap

---

## Reference Sites (Luxury × Data Art intersection)
- **Refik Anadol** (refikanadol.com) — data as art, flowing particles, QUALIA / MoMA Unsupervised
- **Cartier Watches & Wonders 2026** (Awwwards SOTD, by Immersive Garden) — Three.js + GLSL, luxury × 3D immersive scroll; shows luxury brand + technical depth can coexist
- **Active Theory, Resn.co.nz** — cinematic interactive narrative, scroll-as-film
- **Awwwards SOTD dark category** — current benchmark for dark/artistic web

---

## Color/Visual Rules for This Aesthetic
- Background: `#07080a` (warmer) or `#060a0f` (cooler/more clinical)
- Primary text: `#e8e6e0` — warm off-white, not blue-cool
- Evans presence: gold `#c8a96e` (breath dot, badge, breathing effects)
- Data/machine: cyan `#6ab8a0` (stream types, indicators)
- Danger/alert: amber `#b8823a` — never red
- S15 text: near-invisible (`opacity: 0.12`)
- No SaaS gradients — only radial glows from single points

## Breathing Light Point
```css
/* Gold breathing dot — Evans' presence */
#breath-dot {
  width: 4px; height: 4px;
  border-radius: 50%; background: var(--gold);
  animation: breathe 3.5s ease-in-out infinite;
}
@keyframes breathe {
  0%, 100% { opacity: 0.15; transform: scale(0.8); box-shadow: 0 0 4px var(--gold-dim); }
  50%       { opacity: 0.8;  transform: scale(1.3); box-shadow: 0 0 14px var(--gold-dim), 0 0 28px rgba(200,169,110,0.15); }
}
```

## Evenna's Scene List (15 scenarios, Evans毕设)
五幕分组:
- 第一幕·成长: S01
- 第二幕·老年: S02–S05
- 第三幕·青年: S06–S11
- 第四幕·中年: S12–S14
- 第五幕（压轴）: S15 — Evans沉默

S15 special behavior: near-blank row (`opacity: 0.12, filter: blur(0.4px)`), click → no animation, Evans says `选择了沉默。`

---

## ✦ Sci-Fi HUD Overlay Pattern (Stage 1 叠层, June 2026)

When user sends a reference showing 大屏/dashboard aesthetic (corner brackets, top info bar, side panels, glowing cyan lines), the intended UI is a **HUD overlay** atop the existing particle sphere — not a replacement.

### Key structural pieces
1. **Four-corner brackets** (`#hud-corners`) — absolutely positioned `<div class="hud-corner tl/tr/bl/br">`, each with `::before` (horizontal 1px line) and `::after` (vertical 1px line), flipped with `transform: scaleX(-1)/scaleY(-1)/scale(-1)`. Color: `var(--cyan)` at 55% opacity.
2. **Top header bar** (`#hud-header`) — `fixed; top:0; height:44px`. Three zones: left (mono, system ID + status dot), center (serif, title), right (mono, clock + ONLINE + dot). Border-bottom `0.5px solid rgba(cyan,0.12)`.
3. **Side info columns** (`#hud-left`, `#hud-right`) — `fixed; top:50%; transform:translateY(-50%)`. Each `.hud-item` = label (9px, `letter-spacing:0.18em`) + value (13px) + thin progress bar (`::after` width driven by `--pct` CSS custom property).
4. **Bottom status bar** (`#hud-footer`) — mirror of header with smaller text.
5. **Pulsing dot** (`.hud-dot`) — 4px circle, `animation: hud-pulse 2.4s ease-in-out infinite` cycles `opacity 0.3→0.9` and `scale 1→1.4`.
6. **Live clock** + **uptime counter** + **sync jitter** — JS `setInterval` loops updating `#hud-clock`, `#hud-uptime`, `#hud-sync` every 1s/3.2s.

### Timing / fade sequence
- HUD fades IN after sphere is visible (600ms delay after page load).
- Corners first → 500ms → side panels (staggered via CSS transition-delay).
- When stage transition fires (data stream), HUD fades OUT simultaneously with stage1 (`opacity:0; transition: opacity 1s ease`).

### z-index layering
- stage1 canvas: z-index 100
- HUD elements: z-index 105–106 (above canvas)
- datastream layer: z-index 40 (below stage1; stage1 fades out exposing it)

### Aesthetic notes
- Keep corner brackets at 55% opacity — full opacity is too aggressive for the dark background.
- Cyan (`#6ab8a0`) for HUD chrome; gold (`#c8a96e`) for center title only.
- Label uppercase + 0.18em tracking is the rhythm of this aesthetic.
- Don't put too much info — 3 items per side column is the right density.

---

## ✦ Particle Sphere: Center-Sparse Pattern

To make the sphere look like a hollow shell (particles clustered at poles/surface, sparse at equator):

```js
// Rejection sampling: skip ~55% of equatorial particles
const latFactor = Math.abs(cosP); // 0 = equator, 1 = pole
if (latFactor < 0.25 && Math.random() < 0.55) { i--; continue; }
```

Combine with `pow(abs(u), 0.45)` polar distribution — this already clusters toward poles.
The rejection adds a visible center void without touching radius or warp logic.

**Pitfall**: this is a `continue` inside a `for (let i = 0; i < N; i++)` loop — the `i--` before `continue` re-tries the same slot. This is intentional rejection sampling, not a bug.

---

## GitHub Pages Deployment (for this user)
User cannot access server ports — deploy all previews to GitHub Pages.
- evans-home: `https://evenna.github.io/evans-home/`
- screen3: `https://evenna.github.io/screen3/`
- six-layer: `https://evenna.github.io/six-layer-projection-interface-v1/`
- PAT needs both `repo` AND `workflow` scopes when pushing Actions workflows
- Static HTML in repo root, no build step needed for plain HTML/CSS/JS projects
