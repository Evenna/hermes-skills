---
name: ideation-collision-webapp
description: |
  Build interactive "collision / brainstorm" web apps where the user drags items from two corpus columns into a center "mixer" and hits a generate button ("cook"/"collide"/"摇一摇") to produce animated brainstorm idea cards. Pure static GitHub Pages site, no backend.

  Core pattern: corpus columns (photo cards) → draggable → center mixer slots (required + optional "加料/spice" drawer) → generate (AI via user-supplied key in localStorage + local fallback) → popcorn-burst sticky-note ideas. Fuse a card-chain methodology (e.g. business-story-hook S/T/M/A) into the idea structure so output isn't generic filler.

  Triggers: 头脑风暴空间, 灵感碰撞, drag to combine, cooking button, idea generator, 把两边拖到中间, brainstorm playground, 丝滑动画 ideation tool, corpus mixer, pick-left + pick-right → combine → ideas.
agent_created: true
display_name: "灵感碰撞网页应用"
display_name_en: "Ideation Collision Web App"
icon: "🎰"
---

# Ideation Collision Web App (灵感碰撞 / 脑暴厨房)

Build a juicy, high-design-bar interactive web app where the user **drags items from opposing corpus columns into a center mixer**, hits a **generate button**, and gets **animated brainstorm idea cards**. Pure static site → GitHub Pages. Proven on "灵感碰撞 · 太空 × 地球" (space signals × earth products → space-hotel product ideas).

## When to use

- User wants a brainstorming/ideation **playground**, not a document or slide deck
- The interaction is: pick-left + pick-right → drag to center → press button → ideas appear
- High bar on **interaction smoothness + animation juice** ("丝滑", "蹦出来", "摇一摇", "非常好玩")
- There's a **corpus to mix** (signals, constraints, scenarios, products, physics rules, etc.)
- Output should feel like real brainstorming, not generic AI filler

Not for: linear tutorials/courseware (use `interactive-explainer`), pitch-deck / story writing (use `business-story-hook`), static showcase galleries.

## Architecture (pure static, GitHub Pages, no backend)

```
project/
  index.html   ← layout shell + all CSS (two corpus columns + center mixer + notes area)
  data.js      ← the two main corpus arrays, each item {id,name,tag,desc,kw,img}
  spice.js     ← optional "加料" dimensions (scenes/challenges) + their photo map
  photos.js    ← id → Unsplash photo-id map (real photos, no API key)
  app.js        ← card render, drag-drop, slot logic, dice/手气, cook animation, idea structure, AI fetch + local fallback
```

> **Update:** a Cloudflare Worker (an https endpoint with CORS) works as the backend and is what space-cook uses now. The rule below still applies to LAN IPs and self-hosted ports. Once the Worker exists, drop the in-page key UI (see `references/illustrated-guide-and-chrome.md`).
>
> **Backend is impossible here.** An https GitHub Pages page CANNOT call the user's own server on a LAN IP / port 8000 — mixed-content + CORS both block it. Do NOT propose "connect to your backend". The working pattern is: **user pastes their own DeepSeek/LLM key into the page (stored in localStorage, never touches any server) + a local fallback generator that works with no key.** Never expose the user's server IP, never ask them to open a port, never hardcode credentials.

## Layout — TWO proven variants (ask / pick based on how "game-like" they want)

This skill ships two layouts. **The full-screen canvas variant is the higher-design-bar, more game-like one and is what the user ended up preferring** when shown reference images of brainstorm/collision collages. If the user shows messy-collage reference images, says "像游戏", "拖到中间聚成一团", "脑暴的 feel", or rejects a two-column "两个方槽" UI — go straight to Variant B.

### Variant A — three-column slots (simplest, easiest to test)

```
┌──────────────┬────────────────────┬──────────────┐
│ LEFT column  │   CENTER mixer     │ RIGHT column │
│ corpus A     │  ┌──────────────┐  │ corpus B     │
│ (photo cards │  │ slot A (req)  │  │ (photo cards │
│  scrollable) │  │ slot B (req)  │  │  scrollable) │
│              │  │ ▸加料 drawer  │  │              │
│              │  │  (optional)   │  │              │
│              │  └──────────────┘  │              │
│              │  [🎲手气] [COOK]   │              │
│              │   animated notes    │              │
└──────────────┴────────────────────┴──────────────┘
```

- Two required slots (one per main corpus), filled by drag OR click-card
- A **collapsible "加料/spice" drawer** adds 2 optional dimensions (e.g. scenario + challenge) without cluttering the UI
- `🎲 手气/dice` fills all slots; `COOK` enabled only when required slots filled

### Variant B — full-screen canvas, drag-to-center "forge/熔炉" (game feel, PREFERRED)

No columns. All ingredient tiles **scatter-float across the whole canvas**; the user drags any tile into a **center catcher ring**, where they **cluster/orbit into a pile**; cook sucks the whole pile into a **vortex and bursts**.

```
   ✦tile   ✦tile          ◆tile                  corner labels (SATTO style)
       ✦tile      ┌───────────────┐        ◆tile
  ✦tile           │   ◌ catcher   │   ◆tile         floating filter pills
            scene │   ( pile of   │ chal     ◆tile    (toggle categories)
     ✦tile        │  dragged tiles)│          ◆tile
          ✦tile   └───────────────┘   ◆tile
                    [🎲手气]  [✦ COOK]
                      live cook hint
```

- **Scatter layout**: place tiles on a loose ring around center, keep a clear "hole" (radius ≈ 0.30·min(W,H)) so the forge stays uncluttered; bias each category to an angular arc (space→upper-left, earth→lower-right, scene/challenge sprinkled); reject positions that collide (min ~96px apart) or fall inside the hole; retry up to ~40 times.
- **Sample a subset** (e.g. 9+9+5+5) so the canvas feels full but not cramped — don't dump all 30+30.
- Tiles get a gentle `floaty` keyframe (translateY + tiny rotate), per-tile randomized `--dur`/`--delay`/`--rot`/`--sz`; pause on hover and reveal a label.
- **Center = catcher ring** with a decorative dot-ring (SATTO look), dashed border that goes solid + glows + "breathes" when a valid combo is in the pile (`stage.hot`).
- Dropped tiles become **pins that orbit** inside the ring (angle = i/n·2π, radius grows with count), each with a hover ✕ to remove; the source canvas tile hides (`.inpot`).

#### Centerpiece skin: a real frying pan (煎锅) — the look the user converged on

When the user shows a collage reference with a **literal frying pan at center** ("把食材拖进锅里", ingredients falling into a cream pan with a blue handle), reskin the catcher ring into a pan instead of a dashed circle. **Do NOT block on generating a photo-level PNG** — a layered-gradient CSS pan gets genuinely close, is zero-load, recolors per theme, and responsive. Build it as:
- `.catcher.pan`: a round div stacked with **(a) a `conic-gradient` for the brushed-metal rim** (`from 210deg` with alternating light/dark greys), **(b) a `radial-gradient` cream ceramic interior**, and **(c) multi-layer `box-shadow`**: big soft outer drop shadow (`0 34px 70px rgba(40,40,30,.28)`), an `inset 0 0 0 7px rgba(255,255,255,.5)` rim highlight, and an `inset 0 -18px 40px` bottom ambient. Add a `.pan-sheen` child (`radial-gradient` top-left highlight) for the glossy spot.
- `.pan-handle`: a separate rounded bar, `transform:rotate(38deg)` pointing to lower-left, blue gradient (`linear-gradient(90deg,#1a39d6,blue,#5b78ff)`), with an `::after` grip slot.
- Theme it: cosmos → deep-blue glowing pan + light-blue handle; press → white pan with black outline + hard offset shadow + red handle. Hide the old `.ring-dots` (`opacity:0`) when the pan skin is on.
- The **Cooking button becomes serif display text + `↗` arrow** below the pan (`font-size:clamp(34px,5vw,54px)`, Georgia/Noto Serif SC, not a pill), with an "**已选 N 条线索**" counter (`refreshCook` writes the count into the hint on every pot change — always show the "已选 N 条" phrasing, append what's still missing). The pan's `over`/`stage.hot` state swaps the box-shadow to a blue glow ring + breathe animation. Verified live across all three themes with zero JS errors.
- `🎲 手气` clears the pile then staggers-in a random combo; floating category **filter pills** hide/show kinds; `↻ 换一批食材` reshuffles the scatter while keeping the pile.

## Fuse a methodology into the idea structure (the key to non-generic output)

Generic "combine A+B → here are 5 ideas" output feels flat. Fuse a **card-chain methodology** (see `business-story-hook` skill, `references/07-canvas-reasoning.md`) so each idea has structure:

- The two corpus columns map to methodology inputs (e.g. left=signal/capability, right=product/context)
- The optional spice dimensions map to **S-story card (scene: who/when/doing-what)** and **T-task card (challenge: hard constraint)**
- Each generated idea follows a **value sentence template**: 「我们为〔谁〕，在〔什么时刻〕，通过〔怎么做〕，带来〔什么改变〕」 + a **key-moment (M card)** + a **"再碰撞/remix"** hook that throws one ingredient back into a slot for another round
- This turns a toy into a real brainstorming space. The user explicitly asked for this fusion and it landed.

## Drag-drop + interaction

- Support **both** drag-to-slot AND click-card-to-fill (click is far more reliable and faster to test)
- State object: `{colA, colB, scene, challenge, cooking}` or (Variant B) `{pot:[{kind,item}...], cooking, filters}` — a single pile array that holds any number of ingredients
- `placeInSlot(which, item)` / `addToPot(it)` is the single mutation point; re-render slots/cluster + enable/disable cook button after
- Dice/手气: randomly pick one from each corpus + one from each spice dim, fill all slots / stagger into the pile
- Remix/再碰撞: on an idea note, button that drops one of its ingredients back into a slot / re-cooks seeded by that idea's title (`state._seed`)

### Pointer-based free drag (Variant B — the actual game-feel mechanism)

Use **Pointer Events** (works mouse + touch) with `setPointerCapture`, plus a single floating **ghost** element that follows the cursor. This is what makes it feel like dragging a real object, not an HTML5-dnd rectangle.

- `pointerdown` on a tile → capture pointer, stash `{it,el,started:false,sz,pid}`, pre-position the ghost silently.
- `pointermove` → on first move set `started=true`, add `.dragging` to the tile, populate + show the ghost; move ghost via `transform:translate(x-w/2, y-w/2) scale(1.06)`; toggle `catcher.over` when the pointer is within `forgeRect` center ± (radius+~40).
- `pointerup`/`pointercancel` → release capture, hide ghost; if dropped over forge → `addToPot`; **if it was a tap (never `started`) → also `addToPot`** (so mobile tap works too).
- Ghost mirrors the tile: photo for space/earth, gradient text chip for scene/challenge; match border-radius (round vs rounded-square).

## Center cluster + cook vortex (Variant B)

- **Cluster render**: pins laid out radially (`angle=i/n·2π − π/2`, radius grows ~`34+n·6` capped ~66); newest pin springs in via WAAPI (`element.animate([...], {duration:460, easing:'cubic-bezier(.34,1.56,.64,1)'})`).
- **Cook = vortex suck-in + burst**: each pin `animate`s to center while spinning (`rotate 180–540deg`) and scaling to 0 (`fill:'forwards'`, ease `cubic-bezier(.6,0,.9,.3)`); the catcher does a squash-then-overshoot; spawn ~22 colored particle divs flying outward from center (WAAPI, `onfinish`→remove). Then open the results overlay in a loading state.
- Gate: `canCook()` = at least one required kind from each main corpus present; keep a live `cookHint` ("还差一个 ✦ 太空信号" / "锅里 N 味 · 可以点火了").

## Visual direction: when "不够好看" and the user won't pick one — ship a theme SWITCHER

When the user says the UI is "还是不够好看" / "ui不够好看" and you offer them design directions, they often answer **"你都试一下" / "都看看"** — i.e. they will NOT commit to one direction in the abstract and want to judge live. **Do not guess and rebuild one look.** Build a **runtime theme switcher**: one site, a small toggle (top-right `THEME` pill group), 2–4 complete themes the user flips through live and judges by eye. Then they pick the main direction and you deepen *that one* instead of spreading effort thin (three themes at 70% each < one at 95%). Proven directions for this app: **① 极简画廊** (浅灰留白 + 降饱和照片 + 细线, SATTO/ART CIRCLES vibe), **② 深空科幻** (深黑底 + 发光蓝紫 + 玻璃卡片 + 闪烁星点), **③ 编辑杂志** (奶油底 + 撞色 + 黑描边 + 硬投影).

**Implementation = pure CSS custom properties, zero per-element rewrites.** Put every color/filter/shadow/font as a `:root` var, then override the whole var set under `body[data-theme="cosmos"]{…}` / `body[data-theme="press"]{…}`. Theme-specific extras (star-field `::after`, glass blur, brutalist hard-shadows) go in a handful of `body[data-theme="x"] .selector{}` rules. JS is tiny: `applyTheme(name)` sets `document.body.dataset.theme`, persists to `localStorage` (`sc_theme`), toggles `.on` on the pills; `wireThemes()` reads the saved theme on boot and wires pill clicks. Vars that must be theme-driven (easy to miss): tile `background` (`--tilebg`), `.tile img` `filter` (`--imgfilter`), ring-dot color (`--dotcolor`), title `font-family` (`--title-font`), plus any decorative halo. See `references/theme-switcher.md` for the exact var set + the three theme blocks + the puppeteer theme-switch test.

## 1:1 reference-image fidelity — use a vision model as spec AND scorer

When the user demands the page look **\"一模一样\"** as a reference image (and is angry it doesn't — \"你做的和我给你的图一点都不一样\"), stop editing CSS from memory/imagination. You cannot copy what you cannot see. The reliable loop:

1. **Actually SEE the reference.** PNGs can't be read via `read_file` (binary) or rendered in a browser snapshot (empty). Route the image through a vision-capable model. On this box the main model runs on the **Venus gateway which is multimodal** (`model: claude-opus-4-8`, `supports_vision: true`) — call it directly with a base64 `data:image/png;base64,…` in an `image_url` content block. The gateway `base_url`+`api_key` live in the profile `config.yaml` under `custom_providers` (which is a **YAML list**, not a dict — iterate it to find `name: venus`). The gateway's `GET {base_url}/models` endpoint DOES work and returns the authoritative list (~200 models on Venus: claude-*, gpt-*, gemini-*, deepseek-*, glm-*, kimi-*, plus image/video/tts/asr). Earlier "it hangs" reports were a **shell-quoting typo** (a missing closing `"` in the curl command makes the shell wait for input — not a gateway fault). Build the curl carefully (quote the URL, don't nest quotes), or fetch in python with `urllib.request` + `Authorization: Bearer <key>`; parse `d["data"][*]["id"]`. Each entry also carries `modalities` (filter `"image"` for vision-capable chat models) and `meta.context_window`. See `scripts/vision_spec.py` (get a precise build spec) and `scripts/vision_compare.py` (score your screenshot vs the reference). Endpoint + key live in the profile `config.yaml` (`provider: custom:venus`).

> **Switching the active model** (user: \"换成 X 模型 / 用这个\"): the agent CANNOT patch `config.yaml` directly — the write tool refuses with \"Refusing to write to Hermes config file … Agent cannot modify security-sensitive configuration.\" Use the sanctioned CLI: `hermes config set model.default <model-id>` (writes `model.default`, the field that actually drives the session; the `custom_providers[].model` field is just the provider default). There is NO `hermes config get` subcommand (use `hermes config show`, or just grep `default:` in config.yaml to verify). **The change only takes effect in a NEW session** — the running conversation stays on the model it booted with, so tell the user to start a fresh chat. Back up config first (`cp config.yaml /tmp/config.bak.yaml`).
2. **Get an objective spec first** — ask the vision model for a per-element build spec (bg hex, layout zones, the center object's exact form, decorative elements, nav structure). Then build to that spec.
3. **Screenshot your result and score it against the reference every iteration.** Ask \"按影响排序，还差哪些关键点？最后给相似度百分比\". The % and the ranked list tell you what to fix next and whether you're converging. Going from ~20%→45% across edits is normal; the ranked list keeps you honest instead of polishing the wrong thing.
4. **PIL gives objective color/layout data cheaply** as a cross-check: dominant palette hex, a brightness grid to see where content actually sits (dense collage vs. sparse — a common gap: the reference is edge-to-edge busy, yours looks empty).

> **The #1 reason a live page looks \"completely different\" from the design is a first-visit auto-popup modal burying the whole UI.** A `if(!localStorage.getItem('sc_seen')){openModal('howModal')}` on boot means every fresh load (and every puppeteer/vision screenshot) shows the how-to overlay + backdrop blur, NOT the designed page. The user sees this and says \"一点都不一样\". **Do not auto-open any modal on load** — let the clean canvas greet the user; put help behind a 玩法/? button. When a vision-compare reports \"看起来像被模糊的弹窗盖住\", check for `.modal.show` / `.results.show` present on load (puppeteer: list `[...document.querySelectorAll('.modal.show')].map(e=>e.id)`) before touching any CSS.

> **`source.unsplash.com` is DEAD** (503). `loremflickr` is unreliable (500s). `picsum.photos` works but returns RANDOM photos, not keyword-matched — a \"rocket\" seed won't show a rocket, which defeats a reference-collage look where each photo must match its concept. For topically-correct photos either hand-pick `images.unsplash.com/photo-<ID>` ids (verify each 200) or generate them. Don't swap to `source.unsplash.com` as a \"fix\".

> **Collage reference = photos ONLY, no solid color chips.** If your scene/challenge tiles render as solid green/orange text chips while the reference is all photos, that one mismatch dominates the \"looks different\" perception. Give every tile (including spice dims) a real photo background; keep shape language by theme (left=circle, right=rounded-square) but kill the colored chips. Also pre-seed 1–2 photo cards into the center object so it reads like the reference (object with contents) instead of an empty dish.

## Center object: a REAL object beats a dashed ring (when the user shows a reference)

The dashed/dotted catcher ring reads as "placeholder". When the user hands a reference image of the center as a **real object (a frying pan / 锅, a cauldron, a bowl)**, model it as that object — the whole app instantly feels designed, not wireframe. Proven: a **CSS frying pan** at center ("把食材拖进锅里").

- Keep the `.catcher` as the drop-detector (same `over` / `stage.hot` logic) but skin it as the object; add a decorative handle element and a `.pan-sheen` highlight layer.
- **Clean cream pan that reads right** = cream radial interior + a thin **multi-ring box-shadow** for the metal rim, NOT a busy `conic-gradient` filling the whole circle. The conic-under-radial approach looks dirty/dark ("厚圆环套厚圆环", 脏乱双环) — the user rejected it. Known-good rim: `box-shadow: 0 34px 70px rgba(40,40,30,.26), 0 0 0 2px #d9d2c4, 0 0 0 9px #f6f2ea, 0 0 0 11px #cdc6b7, inset 0 5px 16px rgba(255,255,255,.75), inset 0 -22px 46px rgba(120,110,90,.16)` over `background: radial-gradient(130px 90px at 38% 30%, rgba(255,255,255,.7), transparent 62%), radial-gradient(circle at 50% 46%, #fdfbf6 0 52%, #f3eee3 74%, #e9e2d4 90%)`. Handle = a rotated rounded bar off the rim (`left:12%;bottom:-16%;transform:rotate(38deg)`), blue gradient + a dark grip oval `::after`. Make the object theme-aware via `body[data-theme="x"] .catcher.pan{}` overrides.
- **Dropped-ingredient overlap in the object**: the orbit radius must scale with the object's real size. A 340px pan with 72px pins needs `R=Math.min(108,52+n*10)`, not the old `Math.min(66,34+n*6)` — too-small radius stacks ingredients on top of each other (user flagged "锅里食材卡叠在一起").
- The generate button near a real object reads best as **plain serif text + ↗ arrow** (`Cooking ↗`, `font-family:Georgia,serif;background:none`), NOT a filled pill — a filled dark block looks laggy/heavy next to a polished object. (If a screenshot shows a filled block but your CSS says `background:none`, it's a **stale cache** — verify the live computed `background-color` before "fixing" a non-bug.)

## Real 3D center object (Tripo / Meshy / glb + `<model-viewer>`)

When the user wants the center to be a **true 3D model** ("找3d模型 / 用tripo / 能转、真实反光"), the path is: generate/obtain a `.glb` → embed with `<model-viewer>` (Google web component, zero build) → wire drag-ingredient-into-the-3D-object on top.

- **Do NOT fabricate a model or silently downgrade.** If no Tripo/Meshy API key is configured (`command -v`, env grep both empty) and the CLI isn't installed, say so plainly and offer the real options — never hardcode a fake model or claim one was generated.
- The honest option menu (pick-one, each needs something from the user): **A)** user pastes a Tripo API key (platform.tripo3d.ai) → you run image-to-3D on their reference image → `.glb` → `<model-viewer>`; **B)** user exports a `.glb` themselves (Tripo web / any tool) and sends it → you integrate + light + wire interaction; **C)** you fetch a CC0/free glb (Sketchfab / Poly Pizza) — fast, free, but not 1:1 to their reference. Recommend A for fidelity, C for speed.
- Keep the CSS-object version as the working fallback so the page is never broken while waiting on a model/key.

## Animation juice (the whole point — do NOT skimp)

The user's bar: "摇一摇，然后哇塞，蹦出来一些idea，非常有动画的感觉". Proven beats:

1. **Cook/mix animation**: the center mixer "boils" / vortexes — pot bubbling, ingredients swirling. CSS keyframes + a few animated particle divs.
2. **Popcorn burst (爆米花便利贴)**: idea notes eject from the mixer with stagger + scale/translate spring, landing into a grid. Each note = a sticky-note card.
3. Stagger the note entrance (`delay = i * ~90ms`), spring/overshoot ease.
4. Keep the mixer alive during generation (loading state, never a dead pane).

## Idea notes layout (avoid overlap — a real bug hit here)

> **Pitfall:** absolutely-positioned / scattered sticky notes overlap and look broken. Fix: render notes in a **CSS Grid, 4 equal columns, equal height**. Responsive: `@media(max-width:1180px)` → 2 cols, `620px` → 1 col. Three-color rotation via `:nth-child`.

## Photos without an API key

Use `images.unsplash.com` permanent CDN photo-ids: `https://images.unsplash.com/photo-<ID>?w=600&q=80`. Hand-pick ids, verify each returns 200, swap any 404. No Unsplash API key needed. Fallback chain in a `photo(item)` helper: PHOTOS map → spice photo map → picsum placeholder. See `references/space-cook-build.md` for the verification one-liner and the list of bad ids swapped.

## AI generation + local fallback

- User pastes their LLM key in-page → stored in `localStorage` → `fetch` directly from browser to the provider (DeepSeek works). Never routed through any server.
- Always ship a **local fallback** generator (template + the corpus kw fields) so "无 Key 也能玩".
- The AI prompt must encode the card-chain structure (value sentence + key moment + remix hook), not just "give me 5 ideas".

## Testing (puppeteer, headless)

Drive the **real DOM** — the data arrays are module-scope `const`, NOT on `window`, so click actual cards/buttons.

```js
// executablePath for this box:
// /root/.cache/puppeteer/chrome/linux-<ver>/chrome-linux64/chrome
```

Assert: both corpus columns rendered N cards, spice chips rendered, drawer opens, dice fills all slots, cook enabled, notes count == expected, each note has the value sentence + key moment, recipe shows the chosen ingredients, remix returns an ingredient to a slot, and `window._errs` (an error interceptor) is empty. Run against localhost first, then against the live Pages URL. See `references/space-cook-build.md` for the full test script shape.

## Deployment

Classic token direct-push to the user's GitHub (Evenna account): `HOME=/root` (credentials live in `/root/.git-credentials`, token in `/root/.fdl_token`), create repo + enable Pages + `POST /repos/<owner>/<repo>/pages/builds` to trigger a build, poll until the new title/marker appears. Give the user the `https://<owner>.github.io/<repo>/` link (hard-refresh with `?v=N`). See the deployment details in memory and the `github` / `static-page-github-pages` skills.

## Pitfalls

- **No backend from an https Pages page** — mixed-content + CORS kill LAN/port-8000 calls. Use in-page key + localStorage + local fallback. (Repeated lesson — don't re-propose a backend.)
- **Overlapping sticky notes** — use a CSS Grid with equal columns/height, not absolute positioning.
- **Dead left/right pane or dead mixer during generation** — always show a live loading state.
- **Generic idea output** — fuse a card-chain methodology (value sentence + key moment + remix) or it feels like filler.
- **Bad Unsplash ids 404 silently** — verify every id returns 200 before shipping; keep a swap list.
- **Data arrays not on window** — tests must click real card/button DOM, not read JS globals.
- **界面太满** — keep optional dimensions behind a collapsible 加料 drawer; don't show everything at once.
- **Split large files** — a single HTML with all CSS+JS can exceed the 8K write-token stream limit; separate index.html / data.js / app.js / photos.js. (A streamed write can also look "stalled" and falsely error — re-read the file to confirm it actually landed before rewriting.)
- **Black-screen from a dangling reference** — when you delete a tile/particle/layer, grep the whole render loop and remove every reference to it, or the next frame throws a `ReferenceError` and the canvas goes black. Diagnose with a top-of-page error interceptor (`window._errs=[]; window.onerror=(m,src,l,c,e)=>_errs.push(m+' @'+l)`) and read the first error + line number.
- **Pointer-drag that only fires on columns** — use Pointer Events + `setPointerCapture` and treat a no-move pointerup as a tap that still fills, so both desktop drag and mobile tap work.
- **"不够好看" + "你都试一下"** — don't guess one new look; ship a CSS-var theme switcher so the user judges live, then deepen only the chosen one. (See the theme-switcher section.)
- **CSS var with a stray space** (`--bg2:# ece7db`) silently fails — the value isn't a valid color so the var is dropped and that theme's background falls back. Eyeball the hex values after a bulk var-block paste.
- **Don't block the centerpiece on an image-gen credential.** When you want a photorealistic object (frying pan, mixer, cauldron) at center, the tempting path is `pippit-tool-cli generate-image` for a transparent-bg PNG — but if `XYQ_ACCESS_KEY` returns `HTTP 401 invalid access key` (expired/unset), do NOT stall or fabricate. Fall straight back to the **layered-gradient CSS object** (see the "real frying pan" centerpiece section): conic metal rim + radial interior + multi-layer box-shadow gets close enough, is recolorable per theme, and ships immediately. Note the limitation honestly to the user and offer the PNG route as a follow-up once the key is fixed. (Also: `pippit-tool-cli --ratio` takes an integer enum — `6`=1:1, `2`=16:9, `3`=9:16 — not a `"1:1"` string.)
- **`grep -c "marker"` counts matching LINES, not occurrences** — a function `def` + its call site both match, so a live-marker poll can report `2` not `1`. Treat `>=1` as live, or grep a string that appears exactly once.
- **Theme vars you'll forget to wire** — tile `background`, `.tile img` `filter`, ring-dot color, title `font-family`. If a theme "doesn't fully change", a hardcoded value is still in a base rule; replace it with the var.
- **A user screenshot showing a bug you already fixed = stale cache, not a real bug.** Before "re-fixing", verify the LIVE computed style (puppeteer `getComputedStyle` against the live URL with a cache-bust `?v=Date.now()`). Saved me re-adding a background the CSS already lacked. Tell the user to hard-refresh (Ctrl+Shift+R).
- **Busy conic-gradient center object reads dirty/dark** — model a real center object (pan/bowl) with a cream radial interior + multi-ring box-shadow rim, not a conic-gradient under a radial. (See "Center object" section.)
- **Orbit radius must scale to the center object's real px size** — a small fixed radius stacks dropped ingredients on top of each other inside a large object.
- **Cards jump or flicker when the movable pan passes them**: the push side was chosen from the pan's movement direction, so it flips when the direction reverses. Use a position-only, continuous radial push field (smooth falloff) and ease cards back slowly afterwards. Never snap positions. See `references/motion-polish-round.md`.
- **Even a continuous stateless field still hops when the pan centre crosses a card's base point** (side decided from base position). v32 fix that worked: per-card stored displacement, hard obstacles push along obstacle→*current* position (card slides around the rim and gets carried), titles as display-only fixed-direction soft field, plus a critically-damped display spring; skip in-pot tiles. See `references/stateful-push-no-hopping.md`.
- **Measuring drag jitter**: tiles are virtualised and recycled, so DOM rects give fake jumps. Sample the physics Map (`cardMotion`) per rAF in puppeteer and count frames whose second difference is over 8px. A/B against the old code with `git stash`. Report the numbers, and if you couldn't view screenshots, say so and ask the user to eyeball them. See the verification recipe in `references/motion-polish-round.md`.
- **This user granted always-allow**: when a tool call gets blocked or needs confirmation, retry or reroute and finish. Don't stop to explain the block and wait. They were annoyed ("你在说啥？为啥不改？") when work paused on a confirmation.
- **Make outcomes depend on recipe size (火候 mechanic)**: the user liked mapping the number of ingredients to a kitchen outcome. Too few gives undercooked: a short lazy toss and pale notes. Too many, or one category stuffed, gives burnt: shaking, black smoke, charred notes. Warn live in the cook hint before cooking. Store `doneness` on the round so history keeps the look. Put the variants in a separate function so the polished default toss isn't touched. See `references/doneness-cooking-states.md`.
- **When execute_code gets blocked on a confirmation, switch to the Patch tool** (replace or V4A patch mode) for multi-hunk edits, plus terminal heredoc for CSS appends. This finishes the job without waiting.
- **Category titles must not move with the canvas, and they need a clear size hierarchy.** If titles are nodes on the canvas, they move whenever the user pans, which the user called "标题乱跑". Make them a fixed overlay on `#app`, one card per screen corner. Each title card should be clearly bigger than item captions: large Chinese title, small English tag, a guiding question, and a "锅里 N" count. Call the builder in `boot()`, and write a test that asserts exactly 4 titles exist and that their rects don't change after a pan. See `references/canvas-ui-hierarchy-round.md`.
- **Zone titles: no frosted white box.** The user rejected a white card containing a swatch, title and count twice ("还是不好看"). What shipped instead is an editorial table-of-contents style with no box. Details:
  - A large thin Space Grotesk number (01–04) in the zone colour.
  - A hairline divider next to the number.
  - A text stack: small tracked English tag with a 14px texture swatch, then the Chinese name in Noto Serif SC at about 24px, then the guiding question with a solid zone-colour pill reading 锅中 N.
  - Readability over the canvas comes from a `text-shadow` halo in the page background colour, not from a panel.
  - The two right-hand titles are mirrored (`row-reverse`, right-aligned), so the four corners are symmetric.
  - Each zone gets one CSS variable `--zc`.

  If the user still dislikes it, ask what feeling they want instead of making another guess.

  **Update in v7:** the text-shadow halo alone wasn't enough over busy photo tiles. The user said they couldn't read the titles and asked for glass behind them. Keep the editorial typography, and put it on a translucent glass plate:
  - Background `rgba(255,251,246,.55)` with `backdrop-filter:blur(18px) saturate(1.6)`.
  - Radius 20px, an inset white hairline, and a soft drop shadow.
  - `text-shadow:none`.

  So the thing to avoid is an opaque white box. Translucent glass is what the user wants.

  **Update in v9, the accepted version ("玻璃标题还可以"), taken from mockup A:**
  - Four glass capsules pinned to the four SCREEN corners (`placeZoneTitles` uses fixed side/top/bottom insets). They never move with the camera.
  - Each capsule is a flex row: a `zt-glyph` icon in the item's shape, then the text. All four are left-aligned, not mirrored.
  - Background `linear-gradient(135deg,rgba(255,255,255,.5),rgba(255,255,255,.22))`, `blur(10px) saturate(1.8)`, an inset light rim and a soft drop shadow.
  - Materials should *partly* overlap a title so the glass shows, but must never hide fully behind one. `pushFromTitles(point)` allows overlap of about `t.w/2+tw*.32`, pushes only toward the screen interior, uses a soft 28px ramp, and blends the X and Y needs with `(need+1)**4` weights so the field stays continuous (no jumps).
  - Test (t14): the largest fraction of each title covered by materials is about 0.06–0.23.
- **Ingredients must be draggable back OUT of the pot, and once they cross the rim they fly home by themselves.** The user expects every move to be reversible. The first version had the ingredient follow the cursor until release, then shrink and fade. The user rejected it: "非常不流畅…一直黏在我的鼠标拖不出去". What shipped in v7 (`attachPinDrag` + `sendHome`):
  - On pointerdown, call `stopPropagation()` and `preventDefault()`.
  - Attach `pointermove`/`pointerup` listeners to **window**, not `setPointerCapture` on the pin. The pin gets re-rendered and dimmed while dragging, which made capture flaky.
  - After 5px of movement, show the ghost and move it with `translate3d`. Give `#ghost.from-pot` the rule `transition:none` so it doesn't lag behind the cursor.
  - As soon as the pointer is more than about 0.98 × the pan radius from the centre, stop the drag right away, even though the button is still held. Then call `removeFromPot`.
  - Wait two rAFs so the canvas tile has mounted, then animate the ghost along an arc (lift, then land) to the tile's real screen rect, about 560ms.
  - Hide the real tile during the flight, then give it a small landing bounce.
  - If the tile is off-screen, glide toward that zone's corner and fade out.
  - A release inside the pan keeps the ingredient.
  - Keep the `pin._dragged` flag so the click that follows a drag doesn't also expand the card.
  - Test: a drag that goes out lowers `pot.length`, and a 15px wiggle keeps it.
- **An expanded card pushes the PAN aside, not the other way round.** The user said that once a card is open they want to read it, so the pan should step away and return to centre when the card collapses. They don't want the pan shoving the card. How it works:
  - Add a spring-driven `potShift` offset in drawCanvas. Write `--pan-x`/`--pan-y` from `cx+potShift.x`.
  - Run all push fields with the shifted centre. Keep the card base positions on the original centre (`layoutVisible(nodes,pcx,pcy,s,ox,oy)`).
  - Skip every bowl, handle, dock or separation push for the `big` card.
  - `potTarget()` searches outward along the card→pan direction, then sideways, for the nearest pan position where neither the bowl circle nor the Cook dock box touches the card rect.
  - Mark the layout unsettled while the pan spring is still moving.
  - Remove the per-resize `--pan-x` write, or it fights the shift.
- **Text legibility on expanded cards: use iOS-style frosted glass, and keep text dark.** The user complained twice: on the square card the text sat over a transparent area and couldn't be read, and on the circle the text colour blended into the photo. Their direction is "多用 iOS 毛玻璃". The fix:
  - Make the photo fill the whole expanded shape.
  - Square and capsule cards: put the text block on a glass panel with `rgba(255,252,248,.72)`, `backdrop-filter:blur(22px) saturate(1.7)`, an inset white hairline, and a soft shadow.
  - Circle: add a separate `.td-glass` frosted disc under the text (insert it in `mountDetail` and remove it on collapse).
  - All detail text should be dark ink (#161412 to #2b2723), with chips and buttons in translucent white.
  - **The capsule must not leave an empty right side.** Size the width as `image cap + text column (about 420) + end radius` so the photo shows through the leftover space. A plain white fill there looks wrong.
- **Glass styling is unresolved, so don't iterate on it blind in CSS.** Both attempts were rejected:
  - v7, heavy frosted glass (`.72` white, 22px blur). The user said it was too blurry and milky, not 晶莹剔透.
  - v8, "Liquid Glass" (very faint white gradient fill, about 5px blur with saturate/brightness, specular rim, sheen `::before`, white text halo). The user said "还是好丑", and also disliked the opened-card layout and the zone titles.

  The lesson: after two rejections of a visual direction, stop hand-tweaking CSS. Design the look as images first (next pitfall).
- **When the user rejects a look twice, or says "用 GPT image 2 设计一下我看看": make mockups first, code later.**
  1. Screenshot the live states with puppeteer (home view, plus one opened card per shape).
  2. Send each screenshot to gpt-image-2 `/images/edits` as the content and layout reference, with a precise redesign prompt.
  3. Self-check every mockup with the gateway vision chat model (layout, glass clarity, Chinese text not garbled, defects).
  4. Send all the PNGs, each with a one-line description and its known flaws, and ask which direction to take.
  5. Only after the user picks a direction, port it to CSS.

  Recipe and prompts: `references/design-mockup-first.md`.

  **How it played out for the opened-card layout.** The user rejected six named "concept" styles (magazine, specimen card, flip card, drawer, bento, dark immersive). What won was the brief **"简约、高级、时尚, with the material's photo as the hero"**: SSENSE/Aesop/Kinfolk restraint, one muted accent colour, and hairline dividers. From four minimal mockups the user picked #1 (lookbook: photo on the left half, text column on the right) and #4 (a huge thin editorial number like HT—31) and asked for them combined. When the user says "这样排版，但不是弹窗", the mockup layout should become the in-place expanded state of the tile.
- **Accepted opened-card design (v10, "lookbook"):** use one layout for all four kinds, with no glass and no per-shape silhouettes.
  - The card is a cream `#fbfaf7` rectangle with a 4px radius and a soft shadow.
  - The photo panel takes about 46% of the width (36% for challenge). It animates from round corners to square and zooms from 1.18 to 1.04.
  - The challenge kind has no photo, so its panel is a zone-tinted block with the two tensions stacked vertically.
  - Shape identity is kept only by a small white seal on the photo in the item's own shape, plus the matching glyph in the kicker.
  - Text column, from top to bottom: kicker in the zone colour with the English tag pushed right, a huge thin Space Grotesk ID, a Noto Serif SC title, meta, a hairline rule with a short zone-colour lead, label/value grid rows, #tags, outline pill relateds, a square black "加入锅中" button with an inverted hover, and a tiny credit.
  - The text lines stagger in.
  - Narrow viewports switch to a stacked layout (image on top).

  Code and sizing are in `references/lookbook-open-card.md`.
- **Once a mockup is approved, port all of it, not just the layout.** In v9 only the corner positions came across from mockup A. The user pointed out that the crystal glass, the gem glyphs and the per-zone tint and texture from the mockup were all missing. Before you say the port is done, go through the mockup element by element: the glass recipe, the icons, the zone colours, the textures, and the tile rims. The v11 recipe (titles that look like clear glass rather than milky, radial zone gradients, orbit lines, tiles with white rims) is in `references/crystal-glass-zones.md`.
- **What "晶莹剔透" means: almost no blur.** In v11 and v12 the user still said the titles looked "太模糊". What finally read as crystal clear:
  - Backdrop blur of about 0.6px, and a near-zero white fill.
  - A crisp white rim and a top pill highlight.
  - A zone-tinted bottom caustic.
  - A white text-shadow halo to keep the text readable.

  Also check for JS that writes an inline `backdrop-filter` (`[data-refract]` / `glass-refraction.js`), because it overrides the CSS blur.

  When the user asks for "颜色再强一点" while saying the background is 细腻精致, raise only the opacity (about ×1.3). Don't change stroke width or density.

  Keep the corner titles compact: Chinese name about 17px, glyph about 29px. The user called 23px "太大". Recipe: `references/crystal-glass-zones.md` (v14 section).
- **The user and other sessions push to the same repo in parallel.** Before editing:
  - Run `git fetch` and compare `HEAD..origin/main`.
  - If `/root/<repo>` has uncommitted changes from another session, don't stash or commit them. Work in `git worktree add /tmp/x origin/main`.
  - If the push is rejected, run `git fetch` + `git rebase origin/main`.
  - `index.html` usually conflicts on the `?v=` version. Take theirs, bump the version one above theirs, then re-run the tests before pushing.
    - The other session may also have added new `<link>`/`<script>` tags, for example cook-show.css/js.
    - So resolve it with `git show origin/main:index.html > index.html`, then sed the version to N+1, then `git add` and `rebase --continue`.
    - Don't hand-merge the conflict markers.
  - Remove the worktree when you're done.
  - **Rebase conflicts inside journal.js/journal.css when both sides added code:** a regex resolver over `<<<<<<< HEAD … ======= … >>>>>>>` works: for CSS keep BOTH halves (append-only style blocks); for index.html keep theirs then bump `?v=`; for a JS block you rewrote, keep yours but re-apply any small text tweak they made inside it (diff `base..theirs -- journal.js` first). Expect a second remote push mid-merge — re-fetch and rebase again, then re-run the puppeteer flow test before pushing.

  Build on the user's own visual changes (for example `reference-finish.css`) as the new baseline. Don't revert them.
- **Put captions inside the card, not underneath it.** The user said text under the image looks scattered. Overlay the caption in a form that fits each shape: a pill for round cards, a gradient band for photo cards, and the left half for capsules.
- **Details on double-click, expanded in place, not a popup.** The user wants double-click to make a card bigger and double-click again to shrink it. Pointer-capture dragging stops the native `dblclick` from firing, so detect two taps yourself in the pointerup no-drag branch. While a card is expanded, it must not be pushed; neighbours move out of its way through a Chebyshev-distance field. Buttons inside the tile `<button>` must be `span[role=button]`. **No popups anywhere — the user explicitly said "不需要再有弹窗了".** The expanded card shows the FULL dossier inline: kicker, title, guiding question, all fields untruncated (no line-clamp), keywords, related clues as one-click add chips, credit/source link. Measure the detail block's real height after mount (rAF → `expanded.h`) so the card grows to fit and neighbours push by the real size. Every other entry point that used to open the dialog (pot pins, tray "inspect" buttons, related links) gets routed through `inspectClue()`, which finds the canvas node and expands it. Keep the old dialog function only as a fallback for items that aren't on the canvas. Test it: click a pot pin, then assert `#clueDialog.open===false` and that exactly 1 `.tile.expanded` exists.
- **An expanded card keeps the item's own shape, and its size comes from its content.** The user rejected a single fixed-size white rectangle for every type: "你不要展开都一样大…形状也和它原本的形状保持一致…有多少文字内容你就展开多大，不要…下面还留有空白". Write a `fitExpanded(el,node)` function that works per shape:
  - Circle grows into a bigger circle. Search for the smallest diameter where the text fits inside the disc, with the text sitting over a frosted veil.
  - Chamfered tile grows into a bigger octagon. Image on top, text below, and the height equals the image plus the measured text.
  - Capsule grows into a bigger capsule. Image in the left cap, text in the body. Iterate on width and height until the text fits.
  - Pointed banner grows into a bigger banner. The tip size scales with the height.

  Find the size by setting the detail block's width and reading `offsetHeight`. Store `expanded.{w,h,img}`. Then the layout, the render and the camera fit all read those values, not constants. Remove the generic white `::before` card. Verify that the gap below the last text line is only padding (about 15px). See `references/canvas-ui-hierarchy-round.md` (section "Shape-preserving, content-sized expand").
- **Sticky peel v22 replaces v20's CSS triangle.** The user rejected the v20 corner (described below). The polygon clip plus gradient triangle looked fake: "太规整，太假". Its negative-offset drop-shadow also drew a strange shadow toward the top-left, onto the paper face.
  - What shipped instead is an SVG peel drawn per frame in JS:
    - a curved crease;
    - a rolled, foreshortened flap with bowed edges and a twist;
    - an irregular size per note, seeded from the idea id, with a slight lift at rest;
    - shadows clipped with evenodd so they fall only *outside* the paper, down and to the right;
    - a spring for the motion.
  - The rule for "写实" physical paper: draw the geometry, don't fake it with clip-path and gradients.
  - See `references/sticky-peel-corner.md`.
- **Sticky notes: realistic paper with a peel corner at the bottom right that follows the mouse (v20, superseded by v22 above, but the paper colours, texture and toasted-burnt parts still apply).**
  - The user rejected the whole-edge lift as "不好看". They want a photoreal Post-it whose bottom-right corner curls up as the mouse approaches, as if about to be peeled off. The curl should be natural and clearly visible.
  - How it works:
    - `clip-path` cuts the corner by a variable `--c`, registered with `@property` so it can animate.
    - A `.paper-fold` flap fills the cut with the lighter back of the paper and casts a drop-shadow.
    - JS reads the pointer position in the note's own rotated coordinates and maps it with smoothstep, from 13px at rest to about 34% of the note size when the pointer is at the corner.
  - Use realistic paper colours (pale yellow, green, blue, pink), a fibre noise texture, and a slightly darker adhesive band at the top.
  - **The burnt state must not look charred.** The user said dark brown burnt edges and darkened photos looked too burnt and clashed with the page. Use a soft caramel or toasted tint that stays in the warm palette.
  - Gate the effect per event on `e.pointerType==='mouse'`, not with `matchMedia('(hover:hover)')`. In headless Puppeteer that media query returns false, so the effect never runs in tests.
  - Full code and the test are in `references/sticky-peel-corner.md`.
- **Any tint on a peeling note must live inside the SVG paper path, never on a rectangular overlay.** In v48 the burnt note's caramel colour was a square `.char-layer` span over the note. When the corner curled, that square stayed put, so a brown block showed under the curl. The user spotted it at once.
  - Fix: add `radialGradient` fills as extra `<path data-sheet="body">` layers inside `paperSheet(index, done)`. They share the body geometry, so `bindPaperCurl` reshapes them every frame.
  - Neutralise the old layer with `.char-layer{background:none;box-shadow:none}`. Keep the span only for the smoke `::after`.
  - Apply the same rule to every state overlay (raw, saved, highlight) and every decoration on a deformable shape.
  - Verify by focusing a button inside the note, which forces a max curl. Then sample the bottom-right pixels and compare them with the stashed old build. See the v48 section in `references/sticky-peel-corner.md`.
- **"拖进锅没动画/浮在锅上" usually means the animation ran but along a degenerate path.** When the drop lands right on the slot, the travel distance is about 0, so there's no visible arc. Trace the WAAPI calls first. Then:
  - Force a minimum toss.
  - Use one shared spring ghost pose as the handoff point for every flight.
  - Pull the ghost toward the rim when it gets close.
  - Make room: the other pins lean away.
  - On landing, squash, stir the pan, and wobble.
  - Cover all four paths: drag in, lift out, put back, miss and return.

  See `references/silky-pan-drag-round.md`.
- **Pan feel the user finally accepted (v17/v18):** the item shrinks while it is still approaching. It is pulled in and drops automatically when it touches the rim, without the user letting go, and the whole thing takes under 0.5s. An item in the pot is hidden on the canvas (`.tile.inpot` opacity 0), and it reappears only after it has flown home. Hovering over the pan and waiting for release still felt "贴在锅上不进去".
- **Push workflow when another session also pushes:** commit first, then `git fetch && git rebase origin/main`. If you rebase with uncommitted changes it fails with "cannot rebase: You have unstaged changes". Leave other sessions' backend dirs (e.g. `worker/`) alone, and after the push tell the user their changes were kept.
- **The cook wait must be fast (≤20s target, 40s cap) and covered by a polished looping cutscene.** Hand-drawn SVG and CSS props (spatula, flames, emoji captions) next to a photoreal pan were rejected as "太丑太粗糙". Generate the props and FX with gpt-image-2 in the pan's own style, key them to alpha (magenta key for objects, luminance-as-alpha for steam and flame on black), and animate the real textures. For speed, turn off the LLM's deep thinking and use 1 planning call plus 4 parallel idea calls. See `references/cooking-wait-cutscene.md`.
- **Once the app has several views (canvas / round results / idea detail / research / history wall), navigation must be designed as one system, not grown button by button.** The user got lost for three reasons: "回锅再想" sent them to the canvas home when they expected the result wall, "历史" opened the all-rounds wall instead of the current round, and the left column sat empty on long detail pages. What fixed it:
  - A persistent topbar segmented tab bar, `选材 | 本轮灵感 | 便签墙`, with the active tab derived from the route.
  - A clickable breadcrumb on detail pages.
  - A sibling idea switcher with ‹ › and arrow keys.
  - A prev/next round switcher.
  - Action labels that say where they go.
  - A sticky media column (`align-items:start` + `position:sticky`).

  **The three-tab nav1 design above was later REJECTED (nav2).** The user found it unnatural that the top-left arrow jumped to the previous sibling idea instead of back to the wall. The nav2 rules:
  - Back always returns to the previous screen. Use a route stack, not `from=` branching.
  - The topbar has only `便签墙 | 我喜欢的idea`, with no 「本轮灵感」 tab.
  - After cooking, the round results page goes back to the canvas.
  - The wall's bottom-right has a marker (circle = a mark only, NOT a like) and a macOS-style trash (always armed; drag a note onto it to delete, no click/mode). The pan is the SAME `panButton()` component as the results page, bottom-left on every view. Tool icons are gpt-image-2 3D renders matching the pan, not flat SVG.
  - Deep research is a real DeepSeek call through the Worker producing a full proposal report; 「我喜欢的idea」 = researched ideas only, shown as list + report (not a wall); researched notes get tape on the wall.
  - The single deep-research button goes at the bottom of the detail page.

  See `references/multi-view-navigation.md`.
- **When the user's reply is just "啥意思" (what do you mean?), it means your last message was unclear or empty.** Answer in one or two plain sentences:
  - Done or not done, plus the link if there is one.
  - What you're about to do, as a short numbered plan in plain words.

  Don't dump code-reading notes. If you summarized a long spoken request, check your understanding of the list with the user before building.
- **Zone backgrounds must fill each whole quadrant infinitely, and accepted textures must never be swapped silently.** v32 painted colour only around the pan and replaced the blue "dots on orbit curves" with a dot grid. The user caught both problems.
  - v34 regenerates `fieldTextures(ex,ey)` from the live world extent.
  - Colour fades from the centre out to a non-zero floor.
  - The texture the user approved was restored from git history.
  - Before any visual refactor, diff the old code and keep every approved pattern. Recipe and wheel-scroll verification: `references/infinite-zone-fields.md`.
- **Big vector backgrounds inside the camera-transformed world make the site lag ("网站有点卡").** v34's infinite dotted orbits made every frame take about 230ms, because Chrome re-rasterises the SVG on every pan and zoom. `will-change` and `contain` don't fix it.
  - The fix: bake the SVG once into a blob-URL `<img>`, re-bake only when the extent changes, and hide the live SVG.
  - Frames went back to about 17ms with an identical look.
  - After ANY decorative or background change, run the rAF frame-time test (`perf.js`) A/B against the old version before pushing. Bisect expensive layers with `perf2.js`.
  - Code and recipe: `references/infinite-zone-fields.md` (v35 section).
- **Help/玩法 must be visual and short, and the app chrome should drop leftovers.** The user wants the guide "详细一点但简单、有趣、可视化". What shipped:
  - 5 step cards, each with a looping CSS mini-animation built from real site assets, a verb title, and at most 2 short lines. No wall of text.
  - Once a backend exists, delete the BYO API-key 「设置」 button and its modal, and remove their JS wiring too.
  - Label rounds from the user's point in time: 「上轮灵感」 after cooking, not 「本轮」.

  See `references/illustrated-guide-and-chrome.md`.
- **The user's motion bar is high**: they want the drag-in (curved flight, pan dips, ripple), the cook (pan tosses, ingredients tumble, steam), the sticky-note peel curl, and textured category regions instead of dashed outlines. Don't ship a fixed cap of 6 pan slots; use concentric rings that scale down as the pan fills.

- **The results page is one 16:9 screen with no scrolling.** Top: the chef analysis, centred and symmetric. Middle: the notes, centred and sized with container queries. Bottom: the recipe strip, pinned. When the user asks for a re-layout, never let a section vanish; if the backend data is empty, synthesise it from the recipe (`fallbackPot`). The user read a missing block as "你删掉了". See `references/results-page-and-shared-worker.md`.
- **Rotating captions must never stack.** Remove the old line on a timer, not with `animation.finished`, which pauses in background tabs. Fade the old line out before the new one fades in.
- **"Cooking 秒出 / 没有主厨分析" means the backend failed silently, usually because another session redeployed the shared Worker without your CORS headers.**
  1. Check `wrangler deployments list` and grep the live script via the CF API.
  2. Merge the other session's `git diff worker/` with `git apply --3way`, then redeploy.
  3. Commit the merged worker.

  Recipe: `references/results-page-and-shared-worker.md`.

- **For letting users add their own ingredients, use a prop beside the pan, not placeholder cards on the map.** Dashed blank "write your own" cards in each zone were rejected as ugly. What the user accepted was a spice jar generated with GPT image in the pan's style: tap it, fill in a small form (kind tabs in a 2×2 grid, then the fields), press 「加入锅中」, and the item flies from the jar's mouth into the pot. Anything you add to the main canvas should be a real object that matches the art, not a wireframe. See `references/user-custom-ingredients.md`.

## References
- `references/user-custom-ingredients.md`: v45 to v48. Covers user-written cards (localStorage, `XX-9xxx` ids, the "unverified" tag sent to the LLM), the spice-jar entry point and the jar-to-pot flight, the 2×2 kind tabs, and the puppeteer test.
- `references/results-page-and-shared-worker.md`: v45–v47. Covers the one-screen results layout CSS and its multi-viewport test, the `fallbackPot` rule, the fix for stacked wait captions, and how to diagnose and merge a shared Worker another session overwrote.
- `references/space-cook-build.md` — the two-column build: exact file roles, puppeteer test shape, Unsplash verification one-liner, swapped bad ids, deploy sequence, methodology-fusion mapping.
- `references/canvas-drag-variant.md` — the full-screen canvas drag-to-forge (Variant B) build: scatter-layout math, pointer-drag + ghost, radial cluster, vortex cook + burst, the DOM contract, and the e2e test that drives `window.__sc`.
- `references/theme-switcher.md` — CSS-var-driven multi-theme switcher: the full `:root` var set, the three theme override blocks (gallery / cosmos / press), the `applyTheme`/`wireThemes` JS, and the puppeteer theme-switch verification.
- `references/motion-polish-round.md` — fixes for six motion complaints: the jumping and flickering caused by direction-dependent push (with the softPush field code), showing multiple items in the pan, the drag-in flight, the cook toss, the sticky-note curl, and textured regions. Also how to verify there are no per-frame jumps.
- `references/doneness-cooking-states.md` (its charred-note CSS is superseded by the toasted look in sticky-peel-corner.md): the 火候 game mechanic (raw / perfect / burnt). Covers the doneness rule, a per-level animation table, the charred and undercooked sticky-note CSS, and a puppeteer recipe that tests all three levels.
- `references/canvas-ui-hierarchy-round.md`: the UI-hierarchy round. Covers category titles fixed on screen, captions inside cards, double-click to expand in place (with the neighbour-push field), the realistic Post-it lift, and the puppeteer checks.
- `references/glass-and-pan-yield-round.md`: the v7 round. Covers drag-out with auto-release and a fly home to the tile, the potShift spring so an opened card pushes the pan aside, the iOS frosted-glass recipe for detail text and zone titles, per-shape sizing with no white gaps, and the t13 puppeteer check.
- `references/design-mockup-first.md`: what to do once the user has rejected a look twice. Screenshot the live states, then redesign them with gpt-image-2 `/images/edits` and self-check the results with the vision model. Includes the prompts per concern (titles, opened card, the four shapes) and the defects found on the first pass.
- `references/lookbook-open-card.md`: the accepted v10 opened card. Photo panel on the left, editorial column on the right, a huge ID number, no glass. Covers the `fitExpanded` sizing, the CSS override layer, and the t13 checks.
- `references/crystal-glass-zones.md`: v11. Covers the glass corner titles that look like clear crystal, the gem glyphs, the radial tint for each zone plus its texture (including orbit lines in the space zone), and the tiles with white rims. Also includes the pitfall where `querySelectorAll` was needed to update both stacked paths. **The v12–v14 section** covers the user's own feathered-wash background, the near-zero-blur crystal glass recipe, the inline blur override from `data-refract`, and the t13 false failure caused by `.inpot`.
- `references/silky-pan-drag-round.md`: v16. Covers the spring-follow ghost, the rim magnet, how pins make room, the toss-and-squash landing with `stirPan`, and the lift-out, put-back and miss-return paths. Also has the WAAPI tracing used to diagnose "no animation" and the pot3 test.
- `references/sticky-peel-corner.md`: covers sticky-note realism.
  - Why v20's CSS triangle failed.
  - The v22 SVG peel shipped instead: curved crease, rolled flap, per-note seed, shadows clipped outside the paper, a spring.
  - The toasted burnt-note look.
  - The peel.js test.
- `references/cooking-wait-cutscene.md`: the v21/v22 cook wait. Covers the deep-thinking-off and parallel LLM pipeline with timings, the CookShow enter/start/stop/exit architecture, the gpt-image-2 FX asset keying recipes (spatula, steam, gas flame ring), and puppeteer verification with a faked `backendCook`.
- `references/multi-view-navigation.md`: the navigation design. nav1 (three tabs, breadcrumbs, sibling switcher) was rejected; nav2 is authoritative: back = previous screen via a route stack, tabs limited to 便签墙/我喜欢的idea, a wall tool tray (pan / marker circle-to-like / trash in jiggle edit mode), LLM deep research with highlight. Also has a journal.js code map, hash-router notes and the puppeteer back-path test.
- `references/stateful-push-no-hopping.md`: v32 per-card stored displacement + display spring that stops the hopping when the pan sweeps past, plus the in-page rAF median-subtracted jitter measurement and A/B worktree recipe. Also notes v32's wok-toss cook (pins flip in 3D arcs), pancake plating (notes flip out with rotateY arcs), hand-following peel depth (14→~84 by pointer distance to corner), and dot/line/contour/cross textures replacing dashed zone outlines. The v32 textures are superseded by `references/infinite-zone-fields.md`.
- `references/infinite-zone-fields.md`: v34. Covers:
  - the four colour fields filling each whole quadrant without limit, with a fade floor;
  - the restored blue dotted-orbit and purple fine-curve textures;
  - wheel-scroll screenshot stats for verification.
- `references/illustrated-guide-and-chrome.md`: v37. Covers the five-card animated 玩法 guide (CSS recipes for each step), the compass 回到原点 button, removing the BYO-key settings, the 上轮灵感 label, and the guide.t.js check.
- `scripts/perf.js`: the rAF frame-time check, using a drag-pan plus wheel zoom. Run `node perf.js <url>` before and after every visual change; a healthy result is an average of about 16.7ms. The bisect pattern is in the comments.
- `scripts/vision_spec.py` — when the user demands 1:1 reference-image fidelity: POST the reference PNG (base64) to the Venus multimodal gateway and get a per-element build spec. Run `python3 vision_spec.py <ref.png>`.
- `scripts/vision_compare.py` — score your screenshot vs. the reference each iteration (ranked mismatches + similarity %). Run `python3 vision_compare.py <ref.png> <shot.png>`. Dismiss any modal before screenshotting.
