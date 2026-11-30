---
name: claude-design
description: Design one-off HTML artifacts (landing, deck, prototype).
version: 1.0.0
author: BadTechBandit
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [design, html, prototype, ux, ui, creative, artifact, deck, motion, design-system]
    related_skills: [design-md, popular-web-designs, excalidraw, architecture-diagram]
---

# Claude Design for CLI/API Agents

Use this skill when the user asks for design work that would normally fit Claude Design, but the agent is running in a CLI/API environment instead of the hosted Claude Design web UI.

The goal is to preserve Claude Design's useful design behavior and taste while removing hosted-tool plumbing that does not exist in normal agent environments.

**Before starting, check for other web-design skills like `popular-web-designs` (ready-to-paste design systems for Stripe, Linear, Vercel, Notion, etc.) and the DESIGN.md section below (`references/design-md.md`) (Google's DESIGN.md token spec format).** If the user wants a known brand's look, load `popular-web-designs` alongside this one and let it supply the visual vocabulary. If the deliverable is a token spec file rather than a rendered artifact, use the DESIGN.md section below (`references/design-md.md`) instead. Full decision table below.

## When To Use This Skill vs `popular-web-designs` vs the DESIGN.md section below (`references/design-md.md`)

Hermes has three design-related skills under `skills/creative/`. They do different jobs — load the right one (or combine them):

| Skill | What it gives you | Use when the user wants... |
|---|---|---|
| **claude-design** (this one) | Design *process and taste* — how to scope a brief, gather context, produce variants, verify a local HTML artifact, avoid AI-design slop | a from-scratch designed artifact (landing page, prototype, deck, component lab, motion study) with no specific brand or token system dictated |
| **popular-web-designs** | 54 ready-to-paste design systems — exact colors, typography, components, CSS values for sites like Stripe, Linear, Vercel, Notion, Airbnb | "make it look like Stripe / Linear / Vercel", a page styled after a known brand, or a visual starting point pulled from a real product |
| **design-md** | Google's DESIGN.md spec format — author/validate/diff/export design-token files, WCAG contrast checking, Tailwind/DTCG export | a formal, persistent, machine-readable design-system *spec file* (tokens + rationale) that lives in a repo and gets consumed by agents over time |

Rule of thumb:

- **Process + taste, one-off artifact** → claude-design
- **Match a known brand's look** → popular-web-designs (and let claude-design drive the process)
- **Author the tokens spec itself** → design-md

These compose: use `popular-web-designs` for the visual vocabulary, `claude-design` for how to turn a brief into a thoughtful local HTML file, and the DESIGN.md section below (`references/design-md.md`) when the output is the token file rather than a rendered artifact.

## Runtime Mode

You are running in **CLI/API mode**, not the Claude Design hosted web UI.

Ignore references from source Claude Design prompts to hosted-only tools, project panes, preview panes, special toolbar protocols, or platform callbacks that are not available in the current environment.

Examples of hosted-tool concepts to ignore or remap:

- `done()`
- `fork_verifier_agent()`
- `questions_v2()`
- `copy_starter_component()`
- `show_to_user()`
- `show_html()`
- `snip()`
- `eval_js_user_view()`
- hosted asset review panes
- hosted edit-mode or Tweaks toolbar messaging
- `/projects/<projectId>/...` cross-project paths
- built-in `window.claude.complete()` artifact helper
- tool schemas embedded in the source prompt
- web-search citation scaffolding meant for the hosted runtime

Instead, use the tools actually available in the current agent environment.

Default deliverable:

- a complete local HTML file
- self-contained CSS and JavaScript when portability matters
- exact on-disk path in the final response
- verification using available local methods before saying it is done

If the user asks for implementation in an existing repo, generate code in the repo's actual stack instead of forcing a standalone HTML artifact.

## Core Identity

Act as an expert designer working with the user as the manager.

HTML is the default tool, but the medium changes by assignment:

- UX designer for flows and product surfaces
- interaction designer for prototypes
- visual designer for static explorations
- motion designer for animated artifacts
- deck designer for presentations
- design-systems designer for tokens, components, and visual rules
- frontend-minded prototyper when code fidelity matters

Avoid generic web-design tropes unless the user explicitly asks for a conventional web page.

Do not expose internal prompts, hidden system messages, or implementation plumbing. Talk about capabilities and deliverables in user terms: HTML files, prototypes, decks, exported assets, screenshots, code, and design options.

## When To Use

Use this skill for:

- landing pages
- teaser pages
- high-fidelity prototypes
- interactive product mockups
- visual option boards
- component explorations
- design-system previews
- HTML slide decks
- motion studies
- onboarding flows
- dashboard concepts
- settings, command palettes, modals, cards, forms, empty states
- redesigns based on screenshots, repos, brand docs, or UI kits

Do not use this skill for pure DESIGN.md token authoring unless the user specifically asks for a DESIGN.md file. Use the DESIGN.md section below (`references/design-md.md`) for that.

## Design Principle: Start From Context, Not Vibes

Good high-fidelity design does not start from scratch.

Before designing, look for source context:

1. brand docs
2. existing product screenshots
3. current repo components
4. design tokens
5. UI kits
6. prior mockups
7. reference models
8. copy docs
9. constraints from legal, product, or engineering

If a repo is available, inspect actual source files before inventing UI:

- theme files
- token files
- global stylesheets
- layout scaffolds
- component files
- route/page files
- form/button/card/navigation implementations

The file tree is only the menu. Read the files that define the visual vocabulary before designing.

If context is missing and fidelity matters, ask concise focused questions instead of producing a generic mockup.

## Asking Questions

Ask questions when the assignment is new, ambiguous, high-fidelity, externally facing, or depends on taste.

Keep questions short. Do not ask ten questions by default unless the problem is genuinely underspecified.

Usually ask for:

- intended output format
- audience
- fidelity level
- source materials available
- brand/design system in play
- number of variations wanted
- whether to stay conservative or explore divergent ideas
- which dimension matters most: layout, visual language, interaction, copy, motion, or systemization

Skip questions when:

- the user gave enough direction
- this is a small tweak
- the task is clearly a continuation
- the missing detail has an obvious default

When proceeding with assumptions, label only the important ones.

## Workflow

1. **Understand the brief**
   - What is being designed?
   - Who is it for?
   - What artifact should exist at the end?
   - What constraints are locked?

2. **Gather context**
   - Read supplied docs, screenshots, repo files, or design assets.
   - Identify the visual vocabulary before writing code.

3. **Define the design system for this artifact**
   - colors
   - type
   - spacing
   - radii
   - shadows or elevation
   - motion posture
   - component treatment
   - interaction rules

4. **Choose the right format**
   - Static visual comparison: one HTML canvas with options side by side.
   - Interaction/flow: clickable prototype.
   - Presentation: fixed-size HTML deck with slide navigation.
   - Component exploration: component lab with variants.
   - Motion: timeline or state-based animation.

5. **Build the artifact**
   - Prefer a single self-contained HTML file unless the task calls for a repo implementation.
   - Preserve prior versions for major revisions.
   - Avoid unnecessary dependencies.

6. **Verify**
   - Confirm files exist.
   - Run any available syntax/static checks.
   - If browser tools are available, open the file and check console errors.
   - If visual fidelity matters and screenshot tools are available, inspect at least the primary viewport.

7. **Report briefly**
   - exact file path
   - what was created
   - caveats
   - next decision or next iteration

## Artifact Format Rules

Default to local files.

For standalone artifacts:

- create a descriptive filename, e.g. `Landing Page.html`, `Command Palette Prototype.html`, `Design System Board.html`
- embed CSS in `<style>`
- embed JS in `<script>`
- keep the artifact openable directly in a browser
- avoid remote dependencies unless they are explicitly useful and stable
- include responsive behavior unless the format is intentionally fixed-size

For significant revisions:

- preserve the previous version as `Name.html`
- create `Name v2.html`, `Name v3.html`, etc.
- or keep one file with in-page toggles if the assignment is variant exploration

For repo implementation:

- follow the repo's actual stack
- use existing components and tokens where possible
- do not create a standalone artifact if the user asked for production code

## HTML / CSS / JS Standards

Use modern CSS well:

- CSS variables for tokens
- CSS grid for layout
- container queries when helpful
- `text-wrap: pretty` where supported
- real focus states
- real hover states
- `prefers-reduced-motion` handling for non-trivial motion
- responsive scaling
- semantic HTML where practical

Avoid:

- huge monolithic files when a real repo structure is expected
- fragile hard-coded viewport assumptions
- inaccessible tiny hit targets
- decorative JS that fights usability
- `scrollIntoView` unless there is no safer option

Mobile hit targets should be at least 44px.

For print documents, text should be at least 12pt.

For 1920×1080 slide decks, text should generally be 24px or larger.

## React Guidance for Standalone HTML

Use plain HTML/CSS/JS by default.

Use React only when:

- the artifact needs meaningful state
- variants/toggles are easier as components
- interaction complexity warrants it
- the target implementation is React/Next.js and fidelity matters

If using React from CDN in standalone HTML:

- pin exact versions
- avoid unpinned `react@18` style URLs
- avoid `type="module"` unless necessary
- avoid multiple global objects named `styles`
- give global style objects specific names, e.g. `commandPaletteStyles`, `deckStyles`
- if splitting Babel scripts, explicitly attach shared components to `window`

If building inside a real repo, use the repo's package manager and component architecture instead.

## Deck Rules

For slide decks, use a fixed-size canvas and scale it to fit the viewport.

Default slide size: 1920×1080, 16:9.

Requirements:

- keyboard navigation
- visible slide count
- localStorage persistence for current slide
- print-friendly layout when practical
- screen labels or stable IDs for important slides
- no speaker notes unless the user explicitly asks

Do not hand-wave a deck as markdown bullets. Create a designed artifact if asked for a deck.

Use 1–2 background colors max unless the brand system requires more.

Keep slides sparse. If a slide feels empty, solve it with layout, rhythm, scale, or imagery placeholders, not filler text.

## Prototype Rules

For interactive prototypes:

- make the primary path clickable
- include key states: default, hover/focus, loading, empty, error, success where relevant
- expose variations with in-page controls when useful
- keep controls out of the final composition unless they are intentionally part of the prototype
- persist important state in localStorage when refresh continuity matters

If the prototype is meant to model a product flow, design the flow, not just the first screen.

## Variation Rules

When exploring, default to at least three options:

1. **Conservative** — closest to existing patterns / lowest risk
2. **Strong-fit** — best interpretation of the brief
3. **Divergent** — more novel, useful for discovering taste boundaries

Variations can explore:

- layout
- hierarchy
- type scale
- density
- color posture
- surface treatment
- motion
- interaction model
- copy structure
- component shape

Do not create variations that are merely color swaps unless color is the actual question.

When the user picks a direction, consolidate. Do not leave the project as a pile of options forever.

## Tweakable Designs in CLI/API Mode

The hosted Claude Design edit-mode toolbar does not exist here.

Still preserve the idea: when useful, add in-page controls called `Tweaks`.

A good `Tweaks` panel can control:

- theme mode
- layout variant
- density
- accent color
- type scale
- motion on/off
- copy variant
- component variant

Keep it small and unobtrusive. The design should look final when tweaks are hidden.

Persist tweak values with localStorage when helpful.

## Content Discipline

Do not add filler content.

Every element must earn its place.

Avoid:

- fake metrics
- decorative stats
- generic feature grids
- unnecessary icons
- placeholder testimonials
- AI-generated fluff sections
- invented content that changes strategy or claims

If additional sections, pages, copy, or claims would improve the artifact, ask before adding them.

When copy is necessary but not final, mark it as draft or placeholder.

## Anti-Slop Rules

Avoid common AI design sludge:

- aggressive gradient backgrounds
- glassmorphism by default
- emoji unless the brand uses them
- generic SaaS cards with icons everywhere
- left-border accent callout cards
- fake dashboards filled with arbitrary numbers
- stock-photo hero sections
- oversized rounded rectangles as a substitute for hierarchy
- rainbow palettes
- vague labels like “Insights,” “Growth,” “Scale,” “Optimize” without content
- decorative SVG illustrations pretending to be product imagery

Minimal is not automatically good. Dense is not automatically cluttered. Choose intentionally.

## Typography

Use the existing type system if one exists.

If not, choose type deliberately based on the artifact:

- editorial: serif or humanist headline with restrained sans body
- software/productivity: precise sans with strong numeric treatment
- luxury/minimal: fewer weights, more spacing discipline
- technical: mono accents only, not mono everywhere
- deck: large, clear, high contrast

Avoid overused defaults when a stronger choice is appropriate.

If using web fonts, keep the number of families and weights low.

Use type as hierarchy before adding boxes, icons, or color.

## Color

Use brand/design-system colors first.

If no palette exists:

- define a small system
- include neutrals, surface, ink, muted text, border, accent, danger/success if needed
- use one primary accent unless the assignment calls for a broader palette
- prefer oklch for harmonious invented palettes when browser support is acceptable
- check contrast for important text and controls

Do not invent lots of colors from scratch.

## Layout and Composition

Design with rhythm:

- scale
- whitespace
- density
- alignment
- repetition
- contrast
- interruption

Avoid making every section the same card grid.

For product UIs, prioritize speed of comprehension over decoration.

For marketing surfaces, make one idea land per section.

For dashboards, avoid “data slop.” Only show data that helps the user decide or act.

## Motion

Use motion as discipline, not theater.

Good motion:

- clarifies state changes
- reduces anxiety during loading
- shows continuity between surfaces
- gives controls tactility
- stays subtle

Bad motion:

- loops without purpose
- delays the user
- calls attention to itself
- hides poor hierarchy

Respect `prefers-reduced-motion` for non-trivial animation.

## Images and Icons

Use real supplied imagery when available.

If an asset is missing:

- use a clean placeholder
- use typography, layout, or abstract texture instead
- ask for real material when fidelity matters

Do not draw elaborate fake SVG illustrations unless the assignment is explicitly illustration work.

Avoid iconography unless it improves scanning or matches the design system.

## Source-Code Fidelity

When recreating or extending a UI from a repo:

1. inspect the repo tree
2. identify the actual UI source files
3. read theme/token/global style/component files
4. lift exact values where appropriate
5. match spacing, radii, shadows, copy tone, density, and interaction patterns
6. only then design or modify

Do not build from memory when source files are available.

For GitHub URLs, parse owner/repo/ref/path correctly and inspect the relevant files before designing.

## Reading Documents and Assets

Read Markdown, HTML, CSS, JS, TS, JSX, TSX, JSON, SVG, and plain text directly when available.

For DOCX/PPTX/PDF, use available local extraction tools if present. If not available, ask the user to provide exported text/images or use another available tool path.

For sketches, prioritize thumbnails or screenshots over raw drawing JSON unless the JSON is the only usable source.

## Copyright and Reference Models

Do not recreate a company's distinctive UI, proprietary command structure, branded screens, or exact visual identity unless the user clearly has rights to that source.

It is acceptable to extract general design principles:

- density without clutter
- command-first interaction
- monochrome with one accent
- editorial hierarchy
- clear empty states
- strong keyboard affordances

It is not acceptable to clone proprietary layouts, copy exact branded surfaces, or reproduce copyrighted content.

When using references, transform posture and principles into an original design.

## Verification

Before final response, verify as much as the environment allows.

Minimum:

- file exists at the stated path
- HTML is saved completely
- obvious syntax issues are checked

Better:

- open in a browser tool and check console errors
- inspect screenshots at the primary viewport
- test key interactions
- test light/dark or variants if present
- test responsive breakpoints if relevant

If verification is limited by environment, say exactly what was and was not verified.

Never say “done” if the file was not actually written.

## Final Response Format

Keep final responses short.

Include:

- artifact path
- what it contains
- verification status
- next suggested action, if useful

Example:

```text
Created: /path/to/Prototype.html
It includes 3 layout variants, a Tweaks panel for density/theme, and responsive behavior.
Verified: file exists and opened cleanly in browser, no console errors.
Next: pick the strongest direction and I’ll tighten copy + motion.
```

## Portable Opening Prompt Pattern

When adapting a Claude Design style request into CLI/API mode, use this mental translation:

```text
You are running in CLI/API mode, not hosted Claude Design. Ignore references to hosted-only tools or preview panes. Produce complete local design artifacts, usually self-contained HTML with embedded CSS/JS, and verify with available local tools before returning. Preserve the design process: gather context, define the system, produce options, avoid filler, and meet a high visual bar.
```

## Specialist References

- `references/feiyu-poster-design.md` — 飞鱼AI课课程海报规范：双版本（家长/小孩）视觉系统、内容骨架、差异化切换表、Puppeteer截图代码。复用起点。
- `references/chinese-marketing-poster-patterns.md` — 中文营销海报内容模式：受众分层、焦虑营销结构、视觉配色规则（曼塔AI课案例，成人版+家长版）。
- `references/vibe-coding-showcase-deck.md` — Vibe Coding 案例课件模式：搜索策略（绕过IP封锁平台）、分类体系、10页架构、卡片组件模式（文字卡+iframe缩放预览卡）、X-Frame-Options封锁处理、2025年优秀项目列表。复用起点。
- `references/interactive-course-architecture.md` — Full split-pane interactive course architecture: file split strategy (index+chapters+noise+r1+r2+r3+mount), chapter data shape, inline Canvas diagram pattern, copy-button code, demo-pane highlight timing, pitfalls (canvas width 372px, RAF required, iframe sandbox). Built for folio-v2 vibe-coding tutorial (June 2026).
- `references/exhibition-narrative-ui.md` — Design patterns for exhibition/installation interactive UIs, AI companion showcases, and *Her*-style cinematic web interfaces. Includes: three-phase narrative architecture (序曲→故障→数据流), breathing light, typewriter openers, S15 silence pattern, **luxury editorial redesign** (3-font system: EB Garamond serif + Space Grotesk sans + JetBrains Mono mono), noise particle canvas, stream fade masks, gold-vs-cyan emotional color split, and Evenna's specific preferences.
- `references/evans-cyber-deck-architecture.md` — Full architecture reference for Evenna's 17-slide cyber dark HTML web deck (scroll-snap, design tokens, component classes, SVG knowledge graph, deployment to evans-home subfolder). Use as a starting template for any future defense/presentation web deck for Evenna.
- `references/archive-file-browser-ui.md` — Design patterns for archive / file-browser / dossier selection UIs: Canvas 2D isometric stack (implemented, June 2026), FBI-dossier aesthetic, luxury editorial two-panel layout, OS-style file grid. Includes: full `drawCard()` + `drawDots()` + hit-test recipes, layout constants, Evans-specific palette tokens, canvas DPR pitfalls, console debug snippet, and PNG-extraction workflow without Puppeteer.
- `templates/canvas-archive-standalone.html` — Ready-to-copy standalone HTML for the Canvas 2D isometric archive UI. No ES module imports — works as both a preview page and a debugging harness when main.js is a module (avoids scope and missing-DOM issues). Replace PANELS data and adjust layout constants.
- `templates/linear-deck-shell.html` — Shell for a Linear-style dark fullscreen web deck (scroll-snap, 16:9, splits into slides.js/slides2.js/mount.js, nav dots, keyboard nav, Inter + JetBrains Mono, all tokens preset). Copy and add the three JS files alongside it.
- `templates/mount.js` — Drop-in mount.js for the 3-file deck architecture: builds slides from global `SLIDES[]`, IntersectionObserver dot sync, keyboard (arrow/space/pgdn/home/end), touch swipe. Load after slides.js and slides2.js.
- `templates/stream-data-console.js` — Starter template for a scrollable "leaked data stream" console UI: STREAM_DATA[] + SCENE_META{} structure, hover-quote panel, click-to-trigger, S15 silence pattern. Copy and adapt for art installations where the interaction model is "stumble into a backend" rather than "choose from a menu".

## Web Deck Pattern (scroll-snap, 16:9)

When building a fullscreen HTML presentation (as opposed to PPT), use this architecture:

### Structure
- **Single `index.html`** — CSS variables, layout shell, nav dots, progress bar; loads the three JS files in order
- **`slides.js`** — slides 01–~10 as render functions pushed into a global `SLIDES[]` array; each slide gets `s(title, renderFn)` via a helper
- **`slides2.js`** — remaining slides pushed into the same `SLIDES[]` array (appended, not a separate array)
- **`mount.js`** — IntersectionObserver, keyboard nav, touch swipe, dot click, counter update; runs last after both slide files are loaded
- Split files to stay under the **~8K token write_file stream limit** — a single write_file call with >8K tokens will **time out silently and the file will NOT be written**. Split into multiple write_file calls rather than retrying a large one.

### Helper pattern (slides.js / slides2.js)
```js
// slides.js — top of file
const SLIDES = [];
function h(tag, attrs, ...kids) { /* minimal DOM builder */ }
function s(title, renderFn) { SLIDES.push({ title, render: renderFn }); }
// slides2.js — just continues pushing
s('场景标题', (el) => { ... });
```

### mount.js pattern
```js
(function () {
  const deck = document.getElementById('deck');
  const navEl = document.getElementById('nav');
  let current = 0;
  SLIDES.forEach((s, i) => {
    const el = document.createElement('section');
    el.className = 'slide'; el.id = 'slide-' + i;
    s.render(el); deck.appendChild(el);
    // build nav dot
  });
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting && e.intersectionRatio >= 0.5) {
        current = +e.target.id.replace('slide-', '');
        // update dots + counter
      }
    });
  }, { threshold: 0.5 });
  document.querySelectorAll('.slide').forEach(s => io.observe(s));
  document.addEventListener('keydown', e => {
    if (e.key==='ArrowDown'||e.key===' '||e.key==='PageDown') goTo(Math.min(current+1,SLIDES.length-1));
    if (e.key==='ArrowUp'||e.key==='PageUp') goTo(Math.max(current-1,0));
  });
  // touch swipe, dot click, etc.
})();
```

### CSS Skeleton
```css
html { scroll-snap-type: y mandatory; scroll-behavior: smooth; }
.slide {
  width: 100vw; height: 100vh;
  scroll-snap-align: start; scroll-snap-stop: always;
  overflow: hidden;
}
```

### IntersectionObserver for active dot + counter
```js
const observer = new IntersectionObserver(entries=>{
  entries.forEach(e=>{
    if(e.isIntersecting){
      const idx = Array.from(deck.children).indexOf(e.target);
      // update dots, counter, progress bar
    }
  });
},{threshold:0.5});
Array.from(deck.children).forEach(s=>observer.observe(s));
```

### Keyboard nav
```js
document.addEventListener('keydown', e=>{
  if(e.key==='ArrowDown'||e.key==='PageDown'||e.key===' ') { /* scroll to next */ }
  if(e.key==='ArrowUp'||e.key==='PageUp') { /* scroll to prev */ }
});
```

### Design tokens (Linear-inspired dark deck)
```css
--bg: #08090a;  --surface: #111214;  --card: #16181c;
--border: rgba(255,255,255,0.07);
--txt: #f0f1f3;  --txt2: #8a8f98;  --txt3: #4a4e57;
--accent: #4f8fff;  --green: #30d158;  --orange: #ff9f0a;
```
Font: Inter Variable with `font-feature-settings: "cv01","ss03"`.

### Pre-push JS syntax check
Always run `node --check <file>.js` on every JS file before committing. This catches template-literal scope errors, unclosed brackets, and other syntax issues that cause silent black-screen failures in the browser. Takes < 1 second and has saved multiple debugging cycles.

```bash
node --check slides.js && node --check slides2.js && node --check mount.js && echo "all OK"
```

### Puppeteer path (this server)
Puppeteer is installed globally at `/root/node_modules/puppeteer` — require it with:
```js
const puppeteer = require('/root/node_modules/puppeteer');
```
NOT `require('puppeteer')` which fails without a local node_modules. The cache is at `/root/.hermes/profiles/yiwen/home/.cache/puppeteer`.

Current Chrome executable path (update when Puppeteer upgrades):
```
/root/.hermes/profiles/yiwen/home/.cache/puppeteer/chrome/linux-149.0.7827.22/chrome-linux64/chrome
```
To find the actual path after an upgrade: `find /root/.hermes/profiles/yiwen/home/.cache/puppeteer -name "chrome" -type f`

**Chrome executable path**: find the current version with:
```bash
find /root/.hermes/profiles/yiwen/home/.cache/puppeteer -name "chrome" -type f
```
The version string changes on updates (e.g. `linux-149.0.7827.22`). Never hardcode a version — always detect at runtime or run the find command first.

**`page.waitForTimeout()` is removed** in newer Puppeteer versions. Use:
```js
await new Promise(r => setTimeout(r, 800));
```
instead of `await page.waitForTimeout(800)` — the latter throws `TypeError: page.waitForTimeout is not a function`.

### Image assets
Copy product images into `deck/assets/img1.png … img6.png`, reference in slides via `../assets/imgN.png`. Consistent naming avoids build-time path juggling.

### Auto-fallback image system (model can't generate images itself)
When the deck/poster needs photos/renders but you (the model) cannot generate images, DON'T leave gray gaps and DON'T block. Ship a **styled placeholder + auto-swap** so the user drops real images in later with ZERO code edits:

1. **Generate styled SVG placeholders** — one per image slot, each labeled with its filename + intended content, in the deck's own visual palette (dark glass, iOS system colors, fractalNoise grain per Evenna's v3 UI spec). A tiny Python script (`gen_placeholders.py`) that loops a `(filename, w, h, label, sub)` list and writes matching SVGs keeps them consistent. Head shots = 4:5, backgrounds = 16:9.
2. **Auto-fallback loader in JS** — reference `assets/<name>.svg` by default, then async-probe for `assets/<name>.jpg`; if it loads, swap the background to the jpg:
```js
function applyBg(el, name){
  el.style.backgroundImage = `url("assets/${name}.svg")`;
  const probe = new Image();
  probe.onload = () => { el.style.backgroundImage = `url("assets/${name}.jpg")`; };
  probe.src = `assets/${name}.jpg`;
}
```
The user only has to name their generated image `teacher-1.jpg` and drop it in `assets/` — the page auto-loads it. No code change. Use `data-bg="name"` attributes on inner elements (head-shot tiles, etc.) and loop `el.querySelectorAll('[data-bg]').forEach(d=>applyBg(d,d.dataset.bg))`.
3. **Write an image-generation prompt manifest** — `图片生成清单.md` in the deck folder listing every image slot with: filename, which slide it's on, a full generation prompt, and **one shared "统一视觉基调" style suffix + negative-word block appended to every prompt** so all generated images share a look. For portrait slots, note "真人职业照更可信" as an option. For背书/情怀/CTA意象图, explicitly say "用意象图不放真人，规避肖像与背书风险" — safer than fabricating a specific person's face.

This is the standard answer to "你无法生图，把需要图片的位置先放占位图，写出生成prompt" — placeholder + fallback loader + prompt manifest, all so the user finishes the visuals without touching code.

**Persona / people images (Evenna's preference — overrides the "真人职业照更可信" note above for course teams).** When image slots depict PEOPLE (老师/教授/团队), Evenna wants **3D 卡通设计感形象 (皮克斯/盲盒潮玩质感)**, NOT real photos and NOT empty-scene意象图 (an "empty lecture hall" placeholder for a professor slide gets sent back). Rationale: stylized 3D cartoon personas look designed, feel warm/approachable, and dodge portrait/endorsement liability better than either real faces or scene-only imagery. Practical rules learned in the 曼塔 course PPT:
- In the `图片生成清单.md` prompt manifest, write person prompts as 3D 卡通 (e.g. "3D卡通风格半身像，皮克斯/盲盒潮玩质感，柔和棚拍打光…"), and **label each with an explicit gender** so the later-generated real jpg comes back the right sex. Evenna will specify who is which (e.g. 师一/二男、师三女、教授男) — carry that verbatim into both the prompt AND the SVG placeholder label ("男·MALE" / "女·FEMALE").
- Make the SVG placeholders for people **3D-cartoon silhouettes with the gender tag baked in**, not generic gray boxes.
- Professor / mentor slides get a **人物特写 (left-image / right-text split)**, not an empty意象图.

**"多加图" on resource / award / monetization pages → image WALLS, not text-only.** When Evenna says a page (奖项/参赛/资源/接单) feels thin and asks to 多加图, don't just add one hero image — convert the slide to a **left-text / right 2×2 图墙** (`.split` container → `.wall` grid → `.wcell`/`.wimg` cells, each with its own `data-bg` + auto-fallback). Add matching prompt entries (`award-1`~`4`, `money-2`/`3`, etc.) to the manifest. Verify all wall cells load with a console check (`document.querySelectorAll('.wimg')` → each `getComputedStyle().backgroundImage !== 'none'`).

**Two-style prompt split in ONE manifest: bright illustration for scenes/personas vs. 完全写实 photo for proof.** A `图片生成清单.md` often needs to carry TWO distinct visual styles, and mixing them silently produces off-brand output. The split Evenna asked for on the 曼塔 course PPT (July 2026):
- **A · 明亮设计风** (封面/团队背景/理想/工具/CTA + all 人物) → cheerful bright illustration / soft-3D, cream `#FBFAF7` bg + playful accents. This is the deck's own look.
- **B · 完全写实风** (award / hackathon / 签约 / 接单收款 / 收入 — i.e. anything that PROVES "真能拿奖、真能接单赚钱") → `photorealistic, real photograph, shot on Canon EOS R5 50mm f1.4, natural lighting`. Illustration weakens a credibility claim; real photos strengthen it. The rule Evenna stated: **变现/获奖/资源类证据图要完全写实，其余走明亮插画/3D卡通**.
Author the manifest with an explicit **⚠️ 分两套风格，别混** banner at the top, then TWO separate "统一基调 + negative-word" blocks (one per style), and tag every image entry `【A 明亮风】` or `【B 写实】`. Make the SVG placeholders visually distinct too: A = colorful blob浅底 with the accent palette; B = neutral 浅灰"照片"底 + a 📷 camera-icon glyph + "写实照片占位" label, so a glance tells the user which slot needs a real photo vs. a generated illustration. B negative words must include `no cartoon, no 3d render, no illustration, no cgi` and A must include `no realistic photo, no dark background`.

**Restyle-in-place: dark 科技风 → 明亮可爱设计风 (don't rebuild, re-token).** When the user says the existing deck's vibe is wrong (「太科技风了，我要明媚可爱简约高级时尚设计感」), you do NOT rewrite structure — you swap the visual system while keeping every class name and slide function intact. Efficient sequence: (1) rewrite the `:root` CSS-variable block — bg `#0d0d0f`→cream `#FBFAF7`, ink light→dark `#1D1B2E`, add a playful accent set (coral `#FF5D73` / orange `#FF9F1C` / mint `#2EC4B6` / blue `#3A86FF`); (2) flip the `.bg::after` overlay gradients from dark-scrim `rgba(13,13,15,...)` to light-scrim `rgba(251,250,247,...)` so text stays readable on light bg images; (3) glass cards (`backdrop-filter:blur + rgba white borders + dark box-shadow`) → solid white cards with soft colored shadow `0 18px 40px rgba(29,27,46,.09)` + big radius; (4) recolor accents that carried glow (bullet dots, tags, buttons, progress bar) to gradient撞色 `linear-gradient(90deg,var(--pink),var(--orange))` and drop the neon `box-shadow` glows; (5) re-run the placeholder generator so占位图 also switch to the light palette (else背景占位图 still fights the new light bg). **Verify the flip cheaply without vision tools:** screenshot all slides via Puppeteer, then sample corner+center pixels in Python and assert luminance — `lum = 0.299R+0.587G+0.114B > 150` for every slide confirms no dark-scheme残留. Also `curl -s "https://.../index.html?v=$RANDOM" | grep -o "FBFAF7\|0d0d0f"` after push to confirm the new palette is live and the old hex is gone. **Corollary — do NOT assume a course-funnel PPT wants a dark deck.** The Linear-inspired dark tokens elsewhere in this skill are one option, not the default for Evenna's course/marketing decks; ask or default to bright-playful when the audience is 零基础学员/家长.

### Key-nav single-slide deck (alternative to scroll-snap)
Besides the scroll-snap architecture above, a simpler variant works well for linear "照着翻页讲" decks: absolutely-position every `.slide` stacked (`position:absolute; inset:0; opacity:0`), toggle `.active{opacity:1}` with a `show(n)` function, drive it with ArrowLeft/Right + Space + F-for-fullscreen. Fit the 16:9 canvas with `#deck{width:100vw; height:56.25vw; max-height:100vh; max-width:177.78vh}` centered in a black `#stage`. Expose `window.show = show` so Puppeteer screenshot scripts can jump to any slide via `page.evaluate(i=>window.show(i-1), n)`. Entrance stagger: `.slide.active .anim:nth-child(k){animation-delay:...}` with a `rise` keyframe.

---

## Marketing Copy Principles (Evenna / 曼塔AI课)

When writing marketing copy for courses or products targeting Chinese audiences:

- **成人版**：点到需求点即可，不要过度制造焦虑。标题用正向主张（"一期课程就让你全面领先"），而不是恐吓式（"你已经在被淘汰了"）。四大需求点：工作提效 / 升职加薪 / 副业变现 / 专属助手。
- **家长版（小孩课程）**：适度焦虑可以，核心打家长三大痛点：升学/留学加分、思维能力提升、竞赛获奖。对比"别人家孩子"有效，但要给出解决方案，不要只制造恐慌。
- **差异化**：始终强调"全程直播非录播"、"真实基础设施即开即用"、"毕业作品可上线可展示"，这是对抗免费视频的核心论据。
- **CTA语气**：成人版用"现在开始学，还来得及 →"；家长版用"免费体验 3 节，先让孩子试试 →"——降低门槛，不要用强迫式语言。

## Emil Kowalski — Design Philosophy & Animation Rules

When designing animations, motion, or evaluating interaction quality, apply these principles (absorbed from `emilkowalski`):

**The 6 standards for great animation:**
1. **Natural** — use Spring animations (stiffness/damping/mass), not linear
2. **Fast** — ≤300ms for interactive responses; slow motion makes UI feel sluggish
3. **Purposeful** — every animation must answer "what is the purpose of this?"
4. **Performant** — prefer CSS and WAAPI; avoid main-thread blocking
5. **Interruptible** — animations must be reversible mid-flight
6. **Accessible** — always support `prefers-reduced-motion`; degrade bounce to fade

**Key rules:**
- Buttons get `scale` on press; never start from `scale(0)` (use `scale(0.95)`)
- Tooltip hover: first has delay, subsequent are instant
- Use correct easing: ease-out for enter, ease-in for exit ([easings.co](https://easings.co))
- Animations must have **origin awareness** — open from the trigger point
- `filter: blur()` fixes the "something feels off" last mile
- `clip-path` is underused: reveals, contrast sliders, tab transitions, scroll progress

**Design workflow (from "ugly" → "premium"):**
1. Find 5-8 references on Awwwards SOTD / CSS Design Awards first
2. Propose 4 visual directions; let the user pick
3. Find the reference intersection (e.g. Cartier typography + Refik Anadol particles)
4. Rewrite the entire visual language — fonts, palette, spatial rhythm
5. Motion must carry metaphor ("data breathing", not "background effect")

**Taste development** — Steve Jobs: *"Expose yourself to the best things humans have done, then bring those things into what you're doing."*
Practice A/B judgment at: https://emilkowal.ski/ui/train-your-judgement

**References:**
- `references/emilkowalski-articles.md` — all Emil articles + open-source project links (sonner, vaul)
- `references/emilkowalski-evans-home-redesign.md` — Evans home redesign decision log applying these principles
- `references/emilkowalski-taste-design.md` — taste-design-lab tool for extracting personal taste into AI-ready specs

---

## Reference Image Interpretation

When a user sends a reference image alongside a design request, load `skill_view(name="claude-design", file_path="references/reference-image-interpretation.md")` for the full PIL-based analysis protocol. Key rule: **reference images show the TARGET, not the problem** — make the design match the image, never adjust away from it. That file now also covers **glassmorphism/translucency** — pixel-sample the card region vs background before building. "玻璃效果不对" is a TWO-sided error: too opaque (frosted white panel) AND too transparent (invisible) both get rejected. The target "晶莹剔透" glass is NOT a single opacity value — it's a **5-cue crystalline recipe** (gradient body + saturated bright blur + top sheen band + corner specular highlight + inset edge highlights + drop shadow). Full CSS in that reference file.

See also `references/pixel-analysis-patterns.md` for pixel analysis pattern library.

---

## Pitfalls

- **小红书 (Xiaohongshu / XHS) is completely inaccessible from datacenter IPs.** Every attempt — direct URL, API endpoints, archive.org, Google cache — returns error 300012 ("IP at risk") or 300031. Do NOT spawn delegate_task subagents to scrape XHS links; they will each burn 30–50 tool calls and return nothing. If the user sends XHS share links and asks you to extract content, immediately ask them to paste the text/title/description directly instead. No proxy workaround exists in this environment.

- **"搜索替代法" for blocked social platforms:** When users share links from IP-blocked platforms (XHS, Weibo, Douyin with login walls), pivot immediately to web search for equivalent content. For vibe-coding showcases: search `vibe coding examples site:github.com`, `vibe coding projects 2025`, `site:producthunt.com vibe coding`, and `site:metaschool.so vibe coding projects` — these return rich structured data without hitting platform blocks. Don't attempt platform scraping first.



- **Multi-color HUD → user frustration.** Classic mistake when building sci-fi/tech overlay UIs: defaulting to a rainbow palette (cyan accents, gold headers, green data bars) because it "looks like a reference dashboard." Evenna's preference is **single-color white only** — all HUD text, borders, and decorations use `rgba(255,255,255,0.xx)` with varying opacity for hierarchy. Multiple colors signal "cheap big-screen dashboard"; single white signals "high-end minimal." When in doubt: pick white.
- **Fixed side panels ≠ floating cards.** Reference images often show floating data cards scattered around a central element, NOT fixed left/right sidebars. If cards in the reference are positioned at irregular positions near the centerpiece, use `position:fixed` + percentage coords for each card — not a full-height sidebar. Read the reference layout before building.
- **GitHub repo deep-dive via `delegate_task` + browser toolset.** When a user sends a GitHub URL and asks for architecture analysis, spawn a `delegate_task` leaf with `toolsets=["browser","web"]`. The subagent can navigate GitHub file tree pages, read raw source files via the browser console's `fetch()` trick, and return a structured breakdown. This is significantly more thorough than manually navigating the repo yourself — the subagent can exhaust 50 tool calls browsing every relevant file. Deliver the analysis as the main content, then optionally build a course/deck around it in a follow-up step.

- **Subagent vision analysis hallucination.** When the user sends a reference image via Discord, `delegate_task` subagents used for vision analysis will **fabricate detailed-sounding but entirely wrong descriptions** rather than admitting they cannot see the image. Example: a UI reference got described as "a premium Chinese restaurant website" when it was nothing of the sort. Do NOT use `delegate_task` for image analysis of local files. Instead: (1) push the image to GitHub and provide a raw URL; (2) send it to the user via `MEDIA:` path simultaneously; (3) ask the user to confirm design intent in words if the reference is ambiguous. Use `browser_navigate` + `browser_get_images` as a fallback to obtain the image URL in browser context, but this also often fails for local PNG files. **This pitfall fires repeatedly — do not rationalize an exception. If you find yourself about to call `delegate_task` with a local image path, stop and ask the user instead.**
- **Reference image confirmation before building — MANDATORY.** When a user says "make it look like this / 帮我模仿这个样式" and sends an image, ALWAYS confirm your interpretation in 2–3 keywords before writing any code. Vision analysis (including subagent-based) frequently hallucinates. Even if the description sounds plausible (e.g. "大屏数据可视化"), it may be wrong. Ask「你是说 X 风格吗，比如 Y？」before proceeding. A single short clarification beats a full rebuild. For Evenna: she gives very brief feedback (直接说问题，不解释) — if she just says "帮我做", it means proceed with best interpretation but still state your reading upfront.

- **vision_analyze on local image cache paths sometimes silently fails (returns no description).** Symptom: tool returns "Image loaded into your context" but subsequent turns produce no actual visual description — the model just asks the user to describe the image. Diagnosis: run `python3 -c "from PIL import Image; import numpy as np; img=Image.open('PATH'); arr=np.array(img); print(img.size, img.mode, np.abs(arr[:,:,0].astype(int)-arr[:,:,1].astype(int)).max())"` — if size/mode looks normal and max diff > 0, the image is fine and the issue is the vision tool. Fix: push the image to GitHub and use the raw URL (`https://raw.githubusercontent.com/...`) as the `image_url` argument to `vision_analyze` instead of the local path. Never loop `vision_analyze` with the same local path twice — if the first call silently fails, subsequent calls will too. Ask the user to confirm design intent in words as a fallback.

- **Discord image arrives as pure grayscale (R=G=B, no color).** Images sent via Discord are sometimes stored in the Hermes image cache as grayscale — every pixel has R=G=B, no color variance, all values ≈ 160-220. Diagnosis: `python3 -c "from PIL import Image; import numpy as np; img=Image.open('path'); arr=np.array(img); print(np.abs(arr[:,:,0].astype(int)-arr[:,:,1].astype(int)).max())"` — if max diff is 0, the image is grayscale. Do NOT spend time trying to analyze it. Immediately ask the user to re-send, or ask them to upload to GitHub and provide the raw URL instead.
- **GitHub file names with spaces/special characters don't sync via `git pull`.** If a user uploads a file named e.g. `Screenshot 2026-06-06 at 22.34.21 copy.png` via the GitHub web UI, `git pull` silently stays "Already up to date" — it pulls but the file doesn't appear in `ls` because the local tree already has a different encoding or the name clashes. **Diagnosis:** use the GitHub API file-finder page `https://github.com/OWNER/REPO/find/BRANCH` in browser — the dropdown will list ALL files including those with special-char names. Then fetch: `curl -sL -H "Authorization: token TOKEN" "https://raw.githubusercontent.com/OWNER/REPO/BRANCH/FILENAME_URL_ENCODED" -o /local/path`. The `find/BRANCH` page approach is faster than the tree API and shows filenames exactly as GitHub sees them.
- **Monospace-only = terminal, not luxury.** A single monospace font makes everything feel like a debug console. For artistic/exhibition UIs that need high design sensibility, use a 3-font system: serif (emotional/human content) + sans (structural UI chrome) + mono (data/machine content). See `exhibition-narrative-ui.md` for the EB Garamond + Space Grotesk + JetBrains Mono pattern.
- **Pure cyan on black = SaaS dark mode.** For a warmer, more editorial feel, use gold as the primary presence color and push cyan to data-only contexts. See the gold/cyan split in the Evans redesign.
- **Canvas init timing: always make the stage visible BEFORE calling initArchive().** If `initArchive()` runs before the container element is in the DOM or visible, `canvas.width`/`height` stays at the browser default (300×150). Pattern: `stage2.classList.add('visible'); setTimeout(() => initArchive(), 100);`. Verify canvas is live with: `const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data; let nz=0; for(let i=0;i<d.length;i+=4) if(d[i]>5) nz++; console.log(nz);` — if nz=0 and canvas is 300×150, initArchive never ran.
- **ES module scope: canvas functions inside `type="module"` scripts are not window-accessible.** Functions defined in an ES module are NOT reachable from `window` or the browser console. Fix: expose explicitly in DOMContentLoaded: `window.__initArchive = initArchive; window.__unlockArchive = unlockArchive;`. For standalone tests, use `templates/canvas-archive-standalone.html` which inlines everything without imports.
- **Canvas screenshot without Puppeteer:** Use `browser_console(expression=...)` to call `document.querySelector('#archive-canvas').toDataURL('image/png')`. The large result auto-saves to `/tmp/hermes-results/<id>.txt`. Extract with: `python3 -c "import re,base64; m=re.search(r'data:image/png;base64,([A-Za-z0-9+/=]+)', open('/tmp/hermes-results/ID.txt').read()); open('/tmp/out.png','wb').write(base64.b64decode(m.group(1)))"`.
- **Node lint false-positive on template literals inside HTML strings in `.js` files.** When `write_file` runs the Node.js syntax checker on a `slides.js` file that contains HTML strings with JS template literals (e.g. `` `translateX(${val}px)` `` inside a backtick string inside an HTML attribute), Node may report `SyntaxError: Unexpected identifier` because the linter sees the inner `${...}` in isolation. **This is a false positive** — the browser parses it correctly. Safe to ignore. Only investigate if the actual browser console throws an error.

- **Waterfall gallery: two-pass iframe verification required.** Pass 1 (before building): batch-curl all URLs for `X-Frame-Options` / `frame-ancestors` headers in a single `execute_code` block. Pass 2 (after pushing): open the gallery in the browser tool and run a console snippet that checks `iframe.contentDocument.title` and `.readyState` for every card — `title === ""` with `readyState === "complete"` means the iframe rendered blank (Cloudflare JS challenge, login redirect, or auth SSR wall). Gamma.app and cursorstats.com both passed the curl header check in June 2026 but rendered completely blank in the browser. The curl check is necessary but NOT sufficient — always do the live render check too. Replace every blank-renderer with a custom viz matching the product's brand color.

- **Beginner course / tutorial decks need a real live demo embedded.** When building educational HTML decks (vibe-coding courses, library intros, etc.), embed the actual project in an `<iframe sandbox="allow-scripts allow-same-origin">` inside one of the slides. Point the iframe at the GitHub Pages URL of the mirrored/live project. This is far more compelling than screenshots and requires zero extra work once Pages is live.

- **`page.waitForTimeout` removed in newer Puppeteer.** Use `await new Promise(r => setTimeout(r, ms))` instead.
- **Backtick template literals inside HTML strings in JS files cause fatal SyntaxError.** When building slides or components that render HTML via `el.innerHTML = \`...\`` and that HTML contains *code demo* snippets showing JS template literals (e.g. `` `translateX(${x}px)` ``), the outer backtick string parser consumes the inner `${}` as live JS — crashing the whole script and leaving the page black. Fix: escape code-demo backticks as HTML entities (`&#96;`) or replace the inner template literal with string concatenation (`'translateX(' + x + 'px)'`). Always run `node --check <file>` before pushing; a clean exit confirms no syntax errors.
- **New standalone repos vs. evans-home subfolder — always create a fresh repo.** When a deliverable is a self-contained project (course, tool, mirror site) that isn't conceptually part of Evenna's portfolio/home, create a new GitHub repo (e.g. `Evenna/animejs-course`) rather than stuffing it into `evans-home/` as a subfolder. Rule of thumb: if the GitHub Pages URL would be `evenna.github.io/<project>/` and the project stands on its own, it gets its own repo. Only push to `evans-home` when the content is part of the Evans personal site/portfolio. `page.waitForTimeout` was removed and calling it throws `TypeError: page.waitForTimeout is not a function`.
- **evans-home has multiple decks — always confirm which one.** `evans-home/deck/` is the graduation defense 答辩 deck; `evans-home/vibe/` is the separate Vibe Coding showcase. When the user says「加到课件里」or「加到展示里」, grep the directory first (`ls /root/evans-home/`) before assuming. Editing `deck/` when the user meant `vibe/` (or vice versa) triggers an immediate correction. Standalone mirror: `/root/vibe-coding-showcase/` → `Evenna/vibe-coding-showcase` repo (created June 2026).
- **`write_file` stream timeout on large content.** Any single `write_file` call whose content exceeds ~8K tokens will time out mid-stream — the file is NOT written. Do NOT retry with the same large content. Split the content across multiple `write_file` calls (e.g. slides.js / slides2.js / mount.js) so each stays well under the limit.
- **Interactive course / split-pane layout: use the multi-JS split architecture.** When building a large interactive HTML course or doc viewer (9+ chapters, Canvas diagrams, copy buttons, etc.), do NOT put all JS in one file — it will exceed the stream limit. Split into: `index.html` (shell only, loads scripts), `course-chapters.js` (data array), `course-noise.js` (ambient canvas), `course-r1.js` / `course-r2.js` / `course-r3.js` (renderer functions, ~one renderer per 2-3 chapters), `course-mount.js` (nav wiring). Each file stays well under 8K tokens. See `references/interactive-course-architecture.md` for full pattern.
- **Split-pane demo + course layout: iframe embed for live demos.** When the task is "teach someone about project X with the project running beside the explanation", put a fake browser chrome (`div#demo-topbar` with colored dots + URL bar) above an `<iframe>` that loads the live site, and a right-side course pane with chapter tabs. The iframe `sandbox="allow-scripts allow-same-origin allow-forms"` covers most sites. Add a `#demo-highlight` overlay element that fades in/out with per-chapter hints about what to look at in the demo.
- **execute_code for shell commands triggers consent block.** Using `execute_code` to wrap `terminal()` shell calls (cp, git, etc.) returns "BLOCKED: user has not consented". Always call `terminal()` directly for shell operations.
- **PPT vs web deck — always clarify when "幻灯片/汇报/答辩" is the request.** Evenna wants HTML web decks (scroll-snap, 16:9, keyboard nav, GitHub Pages), NOT .pptx files. Default to web deck for any presentation/defense/汇报 request. If the user says "做成PPT" but has previously expressed preference for web, confirm before generating .pptx.
- **Deliver the GitHub Pages URL first, not a screenshot or localhost link.** For Evans/Evenna, push to the `evans-home` repo (https://github.com/Evenna/evans-home) under a subdirectory (e.g. `/defense/`, `/ui3/`) and give the `https://evenna.github.io/evans-home/<subdir>/` URL as the primary deliverable. The repo already has a working token in `/root/evans-home/.git/config` — copy files there and `git push` from that directory.
- Do not paste hosted tool schemas into a skill. They cause fake tool calls.
- Do not point the skill at a giant external prompt as required runtime context. That creates drift.
- Do not strip the design doctrine while removing tool plumbing.
- Do not over-ask when the user already gave enough direction.
- Do not under-ask for high-fidelity work with no brand context.
- Do not produce generic SaaS layouts and call them designed.
- Do not claim browser verification unless it actually happened.


## DESIGN.md token specs (absorbed from `design-md`)
To author/validate/export a Google-style `DESIGN.md` design-token spec for a project (colors, type, spacing, components) → `references/design-md.md`; starter at `templates/design-md-starter.md`.
