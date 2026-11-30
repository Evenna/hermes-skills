# Vibe Coding Showcase Deck Pattern

**When to use:** User wants a「课件 / showcase / gallery」web deck collecting AI creative coding examples, tools, or case studies — sourced from the web rather than user-supplied content.

## ⚠️ Critical: Read the URL Before Editing

The vibe-coding showcase lives at `https://evenna.github.io/evans-home/vibe/` — its source files are in `/root/evans-home/vibe/`. A separate standalone repo `Evenna/vibe-coding-showcase` also exists (mirror of the same files). **Always confirm which repo/path** the user wants before editing. Editing `deck/` (the graduation defense deck) is wrong.

Since June 2026 a standalone independent repo was created:
- **Standalone**: `/root/vibe-coding-showcase/` → `https://evenna.github.io/vibe-coding-showcase/`
- **Also embedded in evans-home**: `/root/evans-home/vibe/` → `https://evenna.github.io/evans-home/vibe/`

## File Structure

```
index.html        — CSS vars, layout shell, nav dots, progress bar
slides.js         — slides 01–04 (creative demos: 3D, particle, portfolio, brand)
slides2.js        — slides 05–11 + OUTRO (tools, multi-modal, games, real products)
mount.js          — IntersectionObserver, keyboard nav, touch swipe
```

## Search Strategy (works around IP-blocked platforms)

1. `site:metaschool.so vibe coding projects` — best single source, structured list with descriptions
2. `site:apidog.com vibe coding examples` — top-10 style articles with per-project summaries
3. `site:producthunt.com vibe coding` — real user apps with creator names
4. `github.com/topics/vibe-coding` — GitHub topic page lists repos with descriptions
5. `site:dev.to vibe coding showcase` — AWS builders / community examples
6. Search for specific viral creators: `Pieter Levels flight simulator`, `Kyle Corbitt flocking`, `Alex Albert Tetris`
7. **For real products with metrics**: `site:indiehackers.com vibe coding`, `site:zapier.com vibe coding examples`, `en.wikipedia.org vibe coding` (Wikipedia cites Cursor Stats 70K installs, Suika Babies #1 App Store — authoritative anchors)

## Canonical Vibe-Coding Categories (2025)

### Visual/Creative (slides.js — slides 01–04)

| Category | Color Token | Key Examples |
|---|---|------|
| 3D 场景 | `#4f8fff` | fly.pieter.com, 3D DVD logo, sci-fi portfolio |
| 粒子系统 | `#30d158` | Kyle Corbitt flocking, AmaralSecurity lab, bubble wrap |
| 个人作品集 | `#bf5af2` | 3D portfolio in 2 days, cockpit portfolio |
| 摄像头交互 | `#40c8e0` | Charlie Gerard gesture, Handsfree.js, Teachable Machine |
| 游戏 | `#ff9f0a` | Tetris (Alex Albert), AI Grand Prix, 3D dungeon crawler |
| 效率工具 & App | `#30d158` | Slack app, SpeakPath, Morgan Stanley AI |
| 生成艺术 | `#ff375f` | Refik Anadol MoMA, Game of Life, Claude Artifacts gallery |

### Real Products (slides2.js — waterfall slide, added June 2026)

| Category | Color Token | Key Examples |
|---|---|------|
| 🎮 游戏 | `var(--green)` | fly.pieter.com (500K players), Suika Babies (App Store #1) |
| 💼 SaaS | `var(--blue)` | PhotoAI ($45K/mo), Chatbase ($1M ARR), Gamma ($10M+ ARR), InteriorAI |
| 🌐 社区 | `var(--purple)` | NomadList (1M+ members), RemoteOK (3M/mo visits) |
| 🛠 开发工具 | `var(--teal)` | GitDiagram (HN top), ShipFast ($1M+), Cursor Stats (70K installs), Phind |
| 😄 趣味病毒 | `var(--orange)` | GitHub Roast, AvatarAI, WebSim AI, Supermeme.ai (5M+ generated) |

## Slide Architecture (current — 11 slides + OUTRO)

```
slides.js:
  01 封面        — category chips
  02 概念解释    — Karpathy definition + 3-step flow + quote
  03 工具全景    — 8 tool cards grid
  04 品牌叙事    — split: info + iframe demo

slides2.js:
  05 多人互动    — Spotify Wrapped Party
  06 品牌沉浸    — Lacoste Polo Factory
  07 AI产品官网  — Elva Labs
  08 多模态手势交互 — WebGL Fluid (Evenna's own project, iframe + camera permission)
  09 Vibe Coding传奇 — fly.pieter.com
  10 实用产品瀑布流 — waterfall gallery (16 real products, 5 categories, scrollable)
  11 OUTRO      — closing quote + tool chips
```

## Card Component Patterns

### Split Slide (left info + right iframe)
```js
slide('id', function(el) {
  el.innerHTML = `
    <div class="split">
      <div class="info">
        <div class="eyebrow" style="color:var(--COLOR)">NN · 类别标签</div>
        <div class="award">🏆 奖项/指标</div>
        <h2 class="title">产品名<br>副标题</h2>
        <div class="author">作者 · 机构</div>
        <p class="desc">描述文字...</p>
        <div class="tags">
          <span class="tag">Tech Tag</span>
        </div>
        <a class="link" href="URL" target="_blank">domain.com ↗</a>
      </div>
      <div class="demo">
        <iframe src="URL" loading="lazy" allow="camera; microphone"></iframe>
        <span class="demo-tag">✋ 交互提示</span>
        <span class="demo-src">domain.com</span>
      </div>
    </div>
  `;
});
```

### Waterfall Gallery Slide — text-only cards (columns layout)
Used for the "real products" section when iframe previews are not needed. Key implementation notes:
- The slide itself must be `overflow-y: auto; display: block; padding: 0` to allow internal scrolling
- Use CSS `columns: 3` (not CSS Grid) for true masonry/waterfall — cards break across columns naturally
- Embed `<style>` inline inside the slide's innerHTML (scoped to `.wf-*` classes)
- Category pills: small `cat-*` labels with colored bg + matching text
- Metric display: `wf-metric` (mono) + `wf-metric-val` (accent color variants)

```js
slide('waterfall', function(el) {
  el.style.cssText += 'overflow-y:auto;scroll-snap-align:start;display:block;padding:0;';
  el.innerHTML = `
  <style>
    .wf-grid { columns:3; column-gap:16px; }
    .wf-card { break-inside:avoid; margin-bottom:16px; border-radius:14px;
               background:linear-gradient(135deg,rgba(255,255,255,0.07),rgba(255,255,255,0.025));
               border:0.5px solid rgba(255,255,255,0.09); padding:20px; }
    /* ... full styles inline ... */
  </style>
  <div class="wf-wrap">...</div>`;
});
```

### Waterfall Gallery Slide — iframe preview cards (masonry with scaled iframe thumbnails)

**Upgraded pattern (June 2026).** Each card has an upper half showing a live (scaled) iframe preview and a lower info bar. More visually impressive than text-only cards.

**Design evolution note:** User feedback removed the big title heading from the waterfall slide. Use only a minimal left-aligned eyebrow tag (`10 · Real Products · Vibe Built`) and a right-side color legend. No `<h2>` or large section header.

**Gallery scale:** 16 cards minimum, 4 columns. Fewer cards makes the slide feel thin.

**The scaled-iframe thumbnail trick:**
```css
.wf-iframe-wrap {
  position: relative;
  width: 100%;
  padding-top: 62.5%;   /* controls preview height; 160px on a 256px-wide card */
  overflow: hidden;
  border-radius: 10px 10px 0 0;
  background: #0a0a0c;
}
.wf-iframe-wrap iframe {
  position: absolute;
  top: 0; left: 0;
  width: 160%;          /* 1 / scale = 1.6× */
  height: 160%;
  transform: scale(0.625);
  transform-origin: top left;
  border: none;
  pointer-events: none; /* static preview, no interaction */
}
```

**Card height variants** — cycle through to break monotony:
- `tall`: `padding-top: 75%`
- `mid` (default): `padding-top: 62.5%`
- `short`: `padding-top: 50%`

**Info bar below the preview:**
```html
<div class="wf-info">
  <div class="wf-meta">
    <span class="wf-cat cat-saas">💼 SaaS</span>
    <span class="wf-metric">$45K<span class="wf-metric-val">/月</span></span>
  </div>
  <div class="wf-name">PhotoAI</div>
  <div class="wf-desc">AI 写真 · Pieter Levels</div>
  <a class="wf-link" href="https://photoai.com" target="_blank">photoai.com ↗</a>
</div>
```

### ⚠️ X-Frame-Options / iframe embedding pitfall

Many SaaS and product sites block iframe embedding via:
- `X-Frame-Options: DENY` or `SAMEORIGIN`
- `Content-Security-Policy: frame-ancestors 'none'`

**Verified embeddable (as of June 2026):** fly.pieter.com, github-roast.pages.dev, gitdiagram.com, photoai.com, shipfa.st, remoteok.com, websim.ai, interiorai.com, avatarai.me, makereal.tldraw.com.

**Known blockers (use custom viz instead):**
- `chatbase.co` — `X-Frame-Options: SAMEORIGIN` → use Chatbase Dashboard viz (blue `#0A84FF`, metric cards + message list)
- `phind.com` — `X-Frame-Options: SAMEORIGIN` + strict CSP → use Phind Search viz (cyan `#40C8E0`, search bar + code answer block)
- `nomadlist.com` — `X-Frame-Options: SAMEORIGIN` → use NomadList City Ranking viz (green `#30D158`, 5-city ranked list with flag + cost + score)
- `supermeme.ai` — `X-Frame-Options: SAMEORIGIN` → use Supermeme Meme Gen viz (purple `#BF5AF2`, input box + 2×2 template grid)
- `gamma.app` — **no X-Frame header but renders blank** (Cloudflare JS challenge) → use Gamma AI Presentation viz (purple `#7C5CBF`, prompt box + slide preview cards)
- `cursorstats.com` — **no X-Frame header but renders blank** (JS auth redirect) → use Cursor Stats Token Tracker viz (cyan `#40C8E0`, TODAY/REMAINING metric grid + session list)

> ⚠️ **Critical rule:** `curl -sI` header check is NECESSARY but NOT SUFFICIENT. Sites can pass header inspection but still render blank in practice — Cloudflare JS challenges, login redirects, and SSR auth walls all produce an empty iframe with no header warning. ALWAYS do a second-pass verification after building the gallery.

#### Step 0 — batch-check before building the gallery

Always detect which sites block embedding **before** writing card HTML, so you can assign fallbacks upfront:

```bash
for URL in "https://chatbase.co" "https://www.phind.com" "https://photoai.com"; do
  echo -n "$URL: "
  curl -sI --max-time 6 "$URL" | grep -i 'x-frame\|frame-ancestors' | head -1 || echo "(embeddable)"
done
```

Run this as an `execute_code` batch over all N product URLs at once. Takes ~20s for 12 sites. Classify results before writing a single line of HTML.

#### Step 1 — second-pass live render verification (MANDATORY)

After pushing the gallery, open it in the browser tool and check actual iframe render state via console:

```js
// Run in browser_console after navigating to the gallery page:
const wfCards = document.querySelectorAll('.wf-card');
const result = Array.from(wfCards).map((card, i) => {
  const iframe = card.querySelector('iframe');
  const name = card.querySelector('.wf-name');
  if (!iframe) return null;
  const doc = iframe.contentDocument;
  return {
    pos: i+1,
    name: name ? name.textContent : '?',
    title: doc ? doc.title : 'cross-origin-blocked',
    readyState: doc ? doc.readyState : 'n/a'
  };
}).filter(Boolean);
JSON.stringify(result);
```

**Diagnosis:** If `title === ""` and `readyState === "complete"`, the iframe loaded something but it rendered blank — likely a JS challenge or login redirect. Replace with custom viz. This is the pattern that caught gamma.app and cursorstats.com in June 2026 (both passed header check, both rendered empty).

#### Mitigation priority (best → acceptable)

1. **Prefer GitHub Pages URLs** — user-controlled projects always embed
2. **Custom data visualization** — for blocked sites, build a styled mock-UI that represents the product's UI/UX instead of a dead grey frame. This is better than a screenshot (live feel) and better than a grey box (no dead-end signal). See pattern below.
3. **Screenshot fallback** — Puppeteer-snapshot the site in advance and swap `<iframe>` for `<img>`
4. **Accept blank with label** — last resort; blocked = real product, note it explicitly

#### Custom viz fallback pattern (replaces blocked iframes)

Design a mini HTML-in-JS dashboard that mimics the blocked product's core UI. It should:
- Match the product's brand color (Chatbase → `#0A84FF`, Phind → `#40C8E0`)
- Show realistic (not identical) UI chrome: search bar, metric cards, message list, code block, etc.
- Use the same `.wf-preview` container with a `.wf-viz` div instead of `<iframe>`
- Be implemented as a JS template literal (`const chatbaseViz = \`...\``) then injected as `<div class="wf-viz">${chatbaseViz}</div>`

```js
const chatbaseViz = `
  <div style="width:100%;height:100%;background:linear-gradient(160deg,#0d1117,#0a0f1a);
              display:flex;flex-direction:column;padding:18px;
              font-family:'JetBrains Mono',monospace;overflow:hidden;">
    <div style="font-size:9px;letter-spacing:.14em;color:#0A84FF;opacity:.7">CHATBASE · DASHBOARD</div>
    <!-- metric cards -->
    <!-- recent-message rows with animated opacity gradient -->
  </div>`;
```

```html
<!-- In the card HTML: -->
<div class="wf-preview r-t">
  <div class="wf-viz">${chatbaseViz}</div>
  <span class="wf-badge">SaaS</span>
</div>
```

**Avoid grey/empty states.** A custom viz that captures the product's feel is more compelling to an audience than even a real iframe — it shows intentional curation.

```js
// Swap blocked iframes to screenshots (older pattern, still valid)
iframe.addEventListener('load', function() {
  try { if (!this.contentDocument) swapImg(this); } catch(e) { swapImg(this); }
});
function swapImg(iframe) {
  const img = document.createElement('img');
  img.src = 'assets/screenshots/' + iframe.dataset.site + '.png';
  img.style.cssText = 'width:100%;height:100%;object-fit:cover;position:absolute;top:0;left:0;';
  iframe.parentNode.replaceChild(img, iframe);
}
```

## Adding a New Slide (iframe + gesture/camera)

When adding a slide that embeds a webcam-enabled page:
```html
<iframe src="URL" loading="lazy" allow="camera; microphone"></iframe>
```
The `allow="camera; microphone"` attribute is required — without it the embedded page cannot request camera access.

## Replacing / Deleting a Slide Block

### ⚠️ `sed -i 'N,Md'` eats the next slide's `slide(` header

When you `sed -i '164,519d'` to delete a waterfall block, the line immediately after the range may be `slide('outro', function(el) {`. If your range is off by even one line, the `slide('outro',` opener disappears — leaving only the body (`el.className += ...`) without a wrapping function. The browser then throws `SyntaxError: Unexpected token '.'`.

**Safer approach — always use `patch` (old_string / new_string) instead of line-range deletes.** If you must use `sed -i`, always:
1. Check the last few lines INSIDE the range with `sed -n 'N-2,Mp'` before deleting
2. Check the first line AFTER the range with `sed -n 'M+1p'`
3. After deletion, run `node --check slides2.js` to catch the error immediately
4. If the opener got eaten, patch it back in — the body (`el.className += ...`) will be dangling at top-level scope

**Recovery recipe:**
```bash
# Confirm damage
node --check slides2.js
# Find the orphaned body
grep -n "el.className" slides2.js
# Then patch the slide() opener back in before the first orphaned line
```

## Inserting Into Existing Deck

1. `grep -n "NEXT_SLIDE_COMMENT" slides2.js` — find insertion point
2. Patch the file: insert new `slide()` block before the target comment
3. Update `eyebrow` numbering of subsequent slides (e.g. `08 ·` → `09 ·`)
4. `node --check slides2.js` — verify no syntax errors
5. `git add slides2.js && git commit -m "feat: add slide NN — description" && git push origin main`

## Notable Projects Reference

### Visual/Creative
- **fly.pieter.com** — Pieter Levels (@levelsio), flight simulator, Cursor + Claude
- **ai.grand.prix** — Pieter Levels, browser racing game
- **AmaralSecurity/vibe-coding-lab** — 40+ Claude-generated experiments (GitHub)
- **Kyle Corbitt flocking** — OpenAI engineer, emergent particle behavior
- **Alex Albert Tetris** — Anthropic dev advocate, Claude Artifacts
- **Charlie Gerard** — charliegerard.dev, MediaPipe gesture projects
- **Refik Anadol Unsupervised** — MoMA AI data sculpture, refikanadol.com
- **claudeartifacts.com** — community gallery
- **WebGL Fluid (Evenna)** — `https://evenna.github.io/WebGL-Fluid-Simulation/` — MediaPipe Hands + 5-finger colored fluid, Evans毕设原型

### Real Products (for waterfall section)
- **PhotoAI** — photoai.com, @levelsio, $45K/月, AI写真
- **Chatbase** — chatbase.co, @yasser_elsaid_, $1M ARR, AI客服机器人
- **Gamma** — gamma.app, $10M+ ARR, AI演示文稿
- **NomadList** — nomadlist.com, @levelsio, 100万会员, 数字游民社区
- **RemoteOK** — remoteok.com, @levelsio, 300万/月访问
- **GitDiagram** — gitdiagram.com, @ahmedkhaleel2004, Claude API, GitHub可视化
- **ShipFast** — shipfa.st, @marc_louvion, $1M+总收入, Next.js SaaS模板
- **Cursor Stats** — Chrome扩展, 70,000+安装 (Wikipedia引用)
- **Suika Babies** — App Store #1 (2025.3), Vibe Coding手游 (Wikipedia引用)
- **AvatarAI** — avatarai.me, @levelsio, $29一次, AI头像
- **GitHub Roast** — github-roast.pages.dev, Twitter病毒传播
- **WebSim AI** — websim.ai, 平行互联网生成器
- **Supermeme.ai** — supermeme.ai, 500万+梗图生成
- **InteriorAI** — interiorai.com, @levelsio, $10K/月
- **Phind** — phind.com, 程序员AI搜索引擎
- **tldraw makereal** — makereal.tldraw.com, 手绘线框→真实UI (GPT-4V), 病毒Demo
- **AvatarAI** — avatarai.me, @levelsio, $29一次, AI头像
- **WebSim AI** — websim.ai, 平行互联网生成器, 多次病毒传播
- **Supermeme.ai** — supermeme.ai, 500万+梗图生成
- **tldraw makereal** — makereal.tldraw.com, GPT-4V手绘→UI病毒Demo

## Key Stats (for data callout cards)

- 700+ real users: Andy Allen's vibe-coded app
- 25%: GitHub new repo code AI-generated (2025, GitHub report)
- "1-person team" completing what needed 10 people (MIT Tech Review)
- Morgan Stanley: enterprise GPT-4 internal tool for financial advisors
- Pieter Levels (@levelsio): $200K+/月 from a portfolio of AI-built tools
- Wikipedia-cited facts (authoritative): Cursor Stats 70K installs, Suika Babies #1 App Store March 2025
