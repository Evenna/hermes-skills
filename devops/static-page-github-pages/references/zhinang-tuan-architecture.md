# zhinang-tuan (《苏格拉底请回答》) — architecture and ship recipe

The repo is `/root/zhinang-tuan`, GitHub `Evenna/zhinang-tuan`. Pages is served from `main:/docs`.

Live link: `https://evenna.github.io/zhinang-tuan/app/?v=<sha>`. Add `&view=stories` for the stories page.

## Source vs built output
- Edit only the root `index.html` (about 10k lines, contains all the app JS) and `assets/*`.
- `scripts/build_public_preview.py` produces `docs/app`. It does three things:
  - Copies the html.
  - Converts cutouts to webp (`thumbnail 900`, q86).
  - Copies a **hardcoded list** of assets.
- **Add every new asset file to that copy list.** Otherwise it loads locally but returns 404 on Pages. This bit us with `advisor-life.js/.css` and `person-timelines.js`.
- New `<script>` tags go before the main inline script, next to the story-community includes.
- After building, `git checkout -- docs/app/**/*.webp` to undo re-encode churn. Commit only real changes. **But don't revert webp files that are genuinely new or changed.** For example, when the line-art plates are new, use: `git status --short | grep '^ M.*webp' | grep -v lines | awk '{print $2}' | xargs -r git checkout --`.
- Image-only fix: write the webp straight into `docs/app/assets/character_cutouts/` and patch both index files. No rebuild needed.

## Backend
- FastAPI in `backend/`, served by uvicorn on 127.0.0.1:8000.
- Exposed through the cloudflared quick tunnel. Its URL lives in `docs/app/api-config.js`, and the LIVE probe hits `/api/health`. When the tunnel restarts, the URL changes; update this file and push.
- Endpoints:
  - `/api/recommend` (cards)
  - `/api/chat/respond` (solo)
  - `/api/chat/group` (roundtable)
  - `/api/stories`, `/api/stories/{advisor}/{user}`
  - `/api/people/{slug}`, `/api/people/{slug}/timeline`
- LLM: the DeepSeek-compatible provider, falling back to the hermes config provider when direct DeepSeek times out.

### Where the backend and model come from (user asked: "你背后接的模型是我给你的还是你官网搞的?")
Answer plainly. Check these first rather than answering from memory:
- `backend/app/core/config.py` and `services/llm.py`. The original code defaults to **MiniMax** (`MiniMax-M3`, `api.minimaxi.com`), but no `MINIMAX_API_KEY` is set. When that key is missing, the code falls back to DeepSeek.
- In `backend/.env`, `DEEPSEEK_BASE_URL` points to the **Venus gateway**, the same one the yiwen hermes profile uses. `DEEPSEEK_MODEL=deepseek-v4-flash`.
  - So it is neither a key the user gave us nor one from the DeepSeek official site. It is the assistant's own Venus quota.
  - Say that honestly. Offer two ways to switch: the user provides a MiniMax key (the original design, so it switches back automatically), or a DeepSeek official key (a one-line config change).
- Hosting: uvicorn runs on this server (32 cores, 61 GB RAM), and the cloudflared quick tunnel exposes it to the Pages front end.
  - Downside: the tunnel URL changes when it restarts, so it is not suitable for long-term production.
  - Mention re-checking it before the defense.

## Themes page (`#themesPage`, `THEMES` const, `renderThemes`/`syncThemeAside`)
- Current layout: oversized stacked type rows on the right, with an aside on the left. The user **likes this layout**.
- Clicking a row jumps to the Advisors page with a domain search. The user **dislikes** this: "交互很奇怪" (the interaction feels weird).
- Redesign concept: **"The Agora"** (School of Athens feeling). Each theme is a debate hall, and clicking a theme enters that hall instead of searching advisors.
  1. Index (theme landing page): keep the big rows, adding a live count to each, plus very faint gold line-drawn arcades behind them. The aside shows the motion of the week, 3 resident niches, and an "Enter the hall" button.
  2. Hall: a School-of-Athens composition. A big arch drawn in concentric gold lines holds the motion. Residents stand on flat step bands in FOR (left) and AGAINST (right) groups, with an undecided advisor on the center axis. A for/against bar, an "on the floor" column, and a composer to pull people in and start the debate.
  3. Debate: reuse the existing roundtable with stance tags, seat kick/invite, a running verdict, and "Publish to Stories".
- Status: the v6 flow mockups are approved in direction, and the user is confirming the flow. The gallery is at `https://evenna.github.io/zhinang-tuan/agora-design/` (`docs/agora-design/`). The agreed flow:
  1. **Index**: huge theme words on the right, like the original page, about 150px and filling two-thirds of the width. The aside shows the motion of the week, 3 niches, "21 residents · 3 debates live", and an "Enter the hall" button.
  2. **Hall, choosing who takes the floor**: an editable motion. A horizontally scrollable colonnade of resident niches; clicking one selects it (lifted, gold outline and check). The selection drops into a "THE FLOOR" tray with 5 seats (each with an x to remove), plus "Invite from all 251". A "Convene the debate" button. The right column shows past debates from Stories.
  3. **Debate**: a line-art arch holding the motion and a FOR/AGAINST/UNDECIDED bar. Niches stand left, right or center by stance and change position after each round. The transcript has stance tags, @ to address one speaker, a seats panel for kicking and inviting, "Next round" and "Close the debate".
  4. **Verdict**: a cream inscription panel with a summary and three columns (FOR / AGAINST / STILL OPEN) showing who held each view. Buttons: "Publish to Stories" (likes and comments live there), Continue, and Back to hall.
  - New backend needs: residents and motion of the week per theme, a per-round stance classification, and publishing to Stories. Everything else reuses `/api/chat/group` and the stories endpoints.
- **SHIPPED** (commits `57e69a7`, `8f1d15b`). Live at `app/?view=themes`, deep links `&hall=<id>`, `&debate=agora/<hall>-NN`.

### Agora implementation map (read before touching)
- **Backend** `backend/app/api/routers/agora.py` (prefix `/api/agora`):
  - `GET /halls`, `GET /halls/{id}` (residents = `featured` + DB `domain_category` ∈ hall.domains).
  - `GET /debates?hall=`, `GET /debates/{id:path}`.
  - `POST /round`: parallel per-seat LLM, JSON `{stance for|against|undecided, move, text}`, returns turns + tally. All failed → 502.
  - `POST /verdict`: scribe JSON (`headline`, `summary`, `for`, `against`, `open`, `tension`, `positions`).
  - `POST /publish`: appends to `backend/data/agora_published.json`, max 300.
- **Data**:
  - `backend/data/agora_halls.json`: 7 halls; ids match `THEMES` ids in index.html.
  - `agora_debates.json`: 28 seeded demo debates, generated by `scripts/seed_agora_debates.py`.
- **Front end**:
  - `assets/agora.css`. Later blocks override earlier ones, so **append** polish rather than hunting.
  - `assets/agora.js`: index aside, hall, picker modal. Exposes `window.__agora` (AG state, `esc`, `niche`, `miniAv`, …).
  - `assets/agora-floor.js`: debate floor, verdict stele, past-debate reader, `window.agoraRoute`/`agoraOnThemes`.
  - Both scripts are `defer`.
  - The old theme-row click → people search handler was removed from index.html; `.agora-view#agoraView` sits inside `#themesPage`, and `#themesPage.agora-open` hides `.theme-menu`.
- **Offline fallback**: the build script imports the agora router and writes `docs/app/assets/agora-static.json` (`halls`/`details`/`debates`), used when the API is down.
- **Pitfall — deferred scripts miss the initial route.** The inline router runs `showThemesPage()` before `defer` scripts execute. End `agora-floor.js` with a catch-up call (if `#themesPage.show`, then `syncAside()`), and for `?view=themes` wait for `load` before calling `agoraRoute`. Symptom: the aside is empty and `[data-ag-enter]` is not found.
- **Session key** for the author name is `localStorage['zhinang-local-session']`.
- **Visual fixes that vision review found** (already applied; keep them):
  - The motion field is a `textarea` so long motions don't clip.
  - Name plates wrap with a fixed min-height, so plates don't get "WARREN BUFFE…".
  - No lift on the picked niche, so the row baseline stays even.
  - Gallery padding-left so the first niche isn't clipped.
  - ~~Colonnade opacity 0.12–0.14~~. **Superseded by user feedback (round 2, below).** At that opacity the user said the columns were "没了" (gone).
  - The debate page is a fixed-height grid where only `.ag-log` scrolls.

### User feedback round 2 on the shipped Agora (commit `e84d6d9`) — keep these
- **The thin-line Roman colonnade is a signature element; keep it clearly visible.**
  - `colonnade()` in `agora.js` now draws the following, mirroring the mockup:
    - 2 pairs of mirrored fluted columns with Doric capitals and stepped bases
    - an entablature with dentils
    - a coffered barrel arch with radial voussoir ticks
    - a stepped floor with perspective tiles
  - The SVG uses `viewBox 1440x900`, `xMidYMid slice` and stroke `rgba(212,175,123,.62)`. The container opacity is about 0.5 (0.24 on the index).
  - Protect readability with a **dark veil panel behind the text** (`.ag-log` uses `rgba(9,7,5,.86)` plus a large soft box-shadow, and the stage has a radial dark gradient). Don't fade the lines to near zero.
  - The index adds it inside `.theme-menu` with a left mask, so it doesn't run through the aside.
- **On the debate page the dialogue is the main event.** Keep the stage compact, about one third of the height with the log at about two thirds:
  - no "The motion" pill
  - motion text at 20–28px
  - tally bar at most 420px wide, with a 64px min per segment so zero camps still show
  - camp niches 64px wide
- **Right "on the floor" sidebar:** 320px wide. Each seat uses a full arched `niche(slug,{width:72,plate:false})` instead of the tiny `miniAv`, with an 18px DM Serif name. The current speaker gets a gold ring.
- **Index resident wall** (`paintWall(hall)` in `agora.js`, called from `syncAside`):
  - `.ag-wall` is prepended into `.theme-menu`, starts at about 31% from the left, and sits behind the big words.
  - It shows every resident of the hovered hall as faint 84px niches (opacity 0.1, grayscale). The 3 `featured` residents are spread into the middle rows and lit (about 0.4–0.55).
  - Each resident appears once, then the non-featured ones repeat to fill the area. Repeating the whole list made the same 4 faces tile and look cheap.
  - The wall is masked on all 4 edges so the top row isn't cut by the header.
  - **Pitfall:** waiting on `hallDetail()` before painting left the wall empty for several seconds over the tunnel. Instead, paint the featured residents immediately, repaint when the details arrive, and prefetch all halls about 1.2s after load.
  - **Round 3 (commit `4f74ce0`), user: "随机点亮的人物不要往文字那边放…抢主次…往右边空白的地方点亮…不要头重脚轻".** Lit faces must NEVER overlap the big words. The current approach is `placeLit(wall, hall, rest)`, run after the faint grid is painted:
    1. Measure each word's real glyph box with `document.createRange().selectNodeContents(.theme-title)`. Element boxes are too wide because the rows are full width. Trim the line-height (about 20% top). Pad 70px on the left for the hover shift and arrow, plus a GAP of about 44px. Measure `.theme-num` as well.
    2. Do not snap to the 84px wall grid. The grid cells that are free of words were all in 1–2 columns, which produced a vertical line. Scan candidate positions every 14px, between `aside.right+60` and the wall's right edge, and add the lit niches as absolutely positioned `.ag-lit-float` elements (78px wide).
    3. Light `featured+1` niches, one per horizontal band from top to bottom, alternating toward the min and max x of the free area so they zig-zag. Seed the random choice by hall id so each hall keeps a stable arrangement. Give featured niches `.is-lit` (0.85) and the extra one `.is-glow` (0.6, with a gold ring).
    4. Grid niches under a word or under a float get `.is-under` (opacity 0.05), so the type always wins.
    5. Repaint on resize after a 250ms debounce, resetting `wall.dataset.hall`.
    - Remaining trade-off, raised with the user: everything lit sits to the left of the words, so the bottom-right corner has no light. A small faint face could go between the words there if the user wants balance.
  - **Round 4 (commit `5b7d038`) SUPERSEDES round 3. User: "不要那个随机点亮了…只保留那3个(左侧aside)亮…背景全部若隐若现的名人铺满…铺到字那块就不要再铺了，慢慢淡掉，渐变过去".**
    - The wall has NO lit faces at all. The only lit residents are the 3 featured niches in the left aside. `placeLit` is no longer called; the `.ag-lit-float` CSS is `display:none`, and `is-lit`/`is-under` all share the same opacity.
    - Fill: 72 slots made of **shuffled passes** of the non-featured residents, seeded by hall id, with no repeat at the seams. A plain repeat tiles visibly.
    - Opacity 0.15, with `grayscale(.75) brightness(.75)` on the arch.
    - Fade: one **radial-gradient ellipse mask** on `.ag-wall` (`ellipse 17% 40% at 17% 46%`, from #000 to transparent), set with `mask-composite:add`. Stacked linear masks with `intersect` kept showing a rectangular block with hard left and top edges.
    - The faces are gone about 75px before the first word.
    - The index colonnade is at about 0.32 and masked from 26% to 62%, so its lines don't tangle behind the words.
    - Open issue, offered to the user: a faint grid feel is still visible at the left and top edges. Possible fixes are a staggered or offset layout, or a softer edge.
    - **Lesson for this class of work: when the user asks for an atmospheric background behind type, the type is the hero.** Never put accent or highlight elements in the background layer. Fade the background out *before* it reaches the text; don't tuck accents into gaps between words. The user wants calm and harmony, not clever placement.
  - **Round 5 (commit `26bf0d5`) SUPERSEDES the opacity/SVG parts of round 2 and round 4. User: "人物太淡了压根看不清…你生成好的那个UI图背景画的柱子很好看，要完全复刻他那个背景的线条".**
    - **Wall faces were raised well above 0.15** (see the last `.ag-wall` block in `agora.css` for the current values). At 0.15–0.2 the user saw nothing. "若隐若现" (faintly visible) for this user means *clearly recognisable but recessive*, not near-invisible. After that round, vision found the top row, bottom row and leftmost column still faded too much. Widen the mask ellipse rather than lowering opacity.
    - **Line art is no longer a hand-coded SVG; it is the approved mockup itself.**
      - Recipe: run gpt-image-2 `/images/edits` on the approved mockup PNG with the prompt "keep ONLY the thin gold line architecture EXACTLY as drawn; remove all text/UI/tiles; continue lines where UI covered them; flat #0A0A0A bg". The script was `/tmp/agora/plate.py`, taking a src and an out path.
      - Convert to transparent gold with PIL: alpha = `0 if L<16 else min(255,(L-16)*4.5)` on RGB (226,192,138). Save as `assets/agora-index-lines.webp` and `assets/agora-debate-lines.webp`.
      - **Add both to the build copy list.** Without that the asset returns 404 on Pages. Expect Pages to lag about 1–2 minutes after the push.
    - `colonnade(kind)` now returns `<div class="ag-colonnade ag-lines ag-lines--{kind}">`, and the old SVG is kept as `colonnadeSvg()`.
      - The index uses `'index'`: `position:fixed; inset:0`, opacity 0.7, cover, no mask.
      - Every other page uses the debate plate at opacity 0.5.
      - `.ag-log` background goes to 0.94 so the lines don't bleed through.
    - **Lesson:** when the user says a generated mockup's decoration is "很好看/完全复刻" (beautiful / recreate it exactly), extract it from the mockup image. Don't approximate it in SVG/CSS. Three rounds of hand-drawn SVG never satisfied the user.
  - **Round 6 (commit `668334a`) TEMPERS round 5's opacities. User: "背景太亮了，你好好看看参考图".** Round 5 overshot: index line pixels came out around rgb(151,128,92) on a #050505 ground, while the plate's line-only areas sit around **rgb(53,41,30) on a ~#101010 ground**. Faces were also too loud.
    - Current values (last blocks of `agora.css`): `.ag-lines--index` opacity **0.24**; wall niches opacity **0.2** with `grayscale(.6) brightness(.78)`. The debate plate at 0.5 already matched the reference (p99 ≈ 180–220 in both), so it was left alone.
    - **Method:** crop a line-only region (no text) in the reference and the same region in the screenshot, both resized to 1440×900. Compare median (ground) and p99.5 (line) luminance with PIL (`/tmp/agora/lum.py`, `lum2.py`). Tune opacity until the line luminance matches, *then* ask vision. Vision alone flip-flops between "too bright" and "too dark".
    - The swing between rounds 4, 5 and 6 (0.15 → 0.42 → 0.2) shows that "若隐若现" sits in a narrow band. Measure it numerically against the reference; don't guess by feel.
  - **Round 7 (commit `931ed6a`). User: "首页现在还可以，点进去的那几个页面也一样背景也太亮了…参考图的那个感觉".** Lesson: when the user flags brightness on one page, apply the same fix to **every page that shares the layer** (hall, debate, verdict) in the same pass; don't wait to be told page by page.
    - Inner pages: `.ag-hall/.ag-debate/.ag-verdict .ag-lines { opacity:0.3 !important }` plus a warm radial ground (`#17130e → #110e0b → #0a0807`) on those containers. A plain near-black ground read as "cold" next to the reference's warm brown.
    - 0.22 overshot: vision said all three pages were a step darker than the reference and the colonnade enclosure was lost. 0.3 plus the warm ground is the middle.
    - Comparison workflow: `/tmp/agora/s4.js` (first 4 shots of shoot.js) → `lum3.py` (per-region p50/p90/p99 for ref vs impl at 1440×900; the corners tl/tr/bl/br are line-only zones) → a single 2-column PIL grid (`cmp_all.jpg`, rows = pages, left = ref, right = impl) → one vision call asking "brighter/darker/close per row". Regions overlapping UI cards give misleading p99 = 227/236; trust the corner zones.
  - **Round 8 (commit `e427e9c`) SUPERSEDES round 7's values. User: "内部的页面还是很亮".** Round 7's "0.3 + warm radial ground" was still too bright for the user, even though corner-zone numbers looked close to the reference.
    - **Cause 1, stale cache:** Pages serves assets with `cache-control: max-age=600`, so the user may have been looking at the previous CSS. `index.html` now loads `assets/agora.css?v=…`, `agora.js?v=…` and `agora-floor.js?v=…`. **Bump that tag on every CSS/JS change** (`sed -i 's/v=OLD/v=NEW/g' index.html`), then check the live `index.html` contains the new tag.
    - **Cause 2, "brightness" is the overall grey haze, not only the lines.** Vision found it by listing every large bright area: the warm radial ground (#1a1612, a step lighter than the black header), the semi-transparent `.ag-floor` panel, the stage radial gradient, and the `.ag-log` box-shadow veil. Together these made the page look grey.
    - Current values (last block of `agora.css`, "inner pages"):
      - flat `#0e0d0b` ground
      - `.ag-lines` opacity **0.13 !important**
      - `.ag-floor` `rgba(10,9,7,.7)`, border 0.16
      - stage background none
      - `.ag-log` `rgba(10,9,7,.6)`, no box-shadow
      - niche arches `brightness(.85)`
    - **Lesson:** this user's "还是很亮" (still too bright) means the screen should *feel* dark. Matching the reference's p99 line luminance is not enough. Make one decisive cut (about halve the line opacity, flatten the ground, darken the translucent panels) instead of creeping 0.3 → 0.22 → 0.3. When asking vision, use the prompt "list every large bright/grey area (not text)". "Brighter or darker than the ref?" comparisons were noisy, and vision drifted into layout critique.
  - **Measuring the fade:** sample brightness columns of the screenshot with PIL (max luminance per 40px cell) to see where the faces actually end relative to the word boxes. Vision replies about "hard edges" are noisy, so confirm them with numbers before iterating again.
  - The empty camp placeholders are hidden, because they read as broken images.
  - Headings use **DM Serif Display**: Bodoni Moda renders odd spacing ("V ision").
### Round 9 (commit `ba52153`, "v7"): simplify + conversational pacing. SUPERSEDES the hall "THE FLOOR tray" and the debate right sidebar above
User: "选人界面太复杂一屏展示不完…嘣嘣嘣地往出蹦…一个说完另一个再说…右边也有人物重复…点上面人物就能@…不是每一个人都要回复我…你是真的接了模型吗？反应这么快".
- **Hall = one screen, no scroll** (`.ag-hall--v7`, fixed height `100svh - header`, overflow hidden). It holds only: crumb, the big title, a textarea motion, ≤3 alternate motions as one line of quiet text links (`.ag-alt`, "or …"), a "Who takes the floor N/5 · Invite anyone →" header, ONE horizontal row of 88px niches (wheel → horizontal scroll, hidden scrollbar, fade at the right edge), and a footer with the hint and "Open the debate". The floor tray / slots are gone. The sidebar is a compact `pastLine()` list.
- **Toggling a pick updates classes in place** (`togglePick` toggles `.is-picked` and updates the count/hint/button). Never call `renderHall()` on click, because the re-mount replays entrance animations, which is the "嘣嘣嘣" the user hated. Same rule on the debate floor: `refreshStage()` / `refreshComposer()` / `appendHTML()`; a full `renderDebate()` only on enter.
- **Debate = single column, people appear once.** Stage = motion + tally + ONE centered row of seats (`.ag-seat-row` > `.ag-seat-col` = niche + stance tag, ordered for→undecided→against) + a "+" slot to pull someone in. **Click a face = @ that person** (click again to clear, the chip shows in the composer). Hover × = kick. "Next round" and "Verdict" live inside the composer pill, after a divider. The right `.ag-floor-side` column is removed.
- **Sequential turns, not a parallel batch.** New backend `POST /api/agora/turn` `{motion, seats, speaker, transcript, stances, question, direct, allow_pass, round}` → `{turn|null}`. With `allow_pass`, the prompt lets the speaker reply PASS when they have nothing to add, and the server returns `turn:null`. The front end (`runRound`) loops over the speakers one at a time: pending row → POST → wait at least 1.4s → replace with the turn → reveal word by word (~62ms/word, 210ms at punctuation, blinking caret) → pause 650ms → next speaker. Each call sends the updated transcript, so later speakers react to earlier ones.
  - Opening round: everyone speaks (no pass). User message: the first speaker must answer, the others may pass, at most 3 voices. @target: the target must answer, plus at most one other who may chime in. Next round: shuffled order, at most 4.
  - If nobody speaks, append "The floor listens in silence".
  - The old `/round` (parallel `asyncio.gather`) remains for the seed/verdict paths only.
- **Answer to "is this a real model?"**: the old `/round` fired every seat in parallel and revealed all the replies 0.9s apart, so it looked canned. Explain this plainly, then fix the pacing. Measured timing: about 30s for the opening round with 3 seats (deepseek-v4-flash).
- **After editing a router, restart uvicorn** (it runs without `--reload`; a new route returns 404 `Not Found` until restarted). Do the kill and restart in a `background=true` terminal.
- Test script `/tmp/agora/s7.js`: enter hall → check `scrollHeight == innerHeight` (one screen) → open → poll `{n turns, pending name, busy}` every 0.7s to prove the turns arrive one by one → click a face → type → send → poll again.
- Vision nits fixed after the first pass: names truncated with an ellipsis (use `white-space:nowrap` + `overflow:visible` + 120% width), the picked niche lifting (it broke the baseline; use a gold ring instead), and the log text cut at the top (mask-fade the top and bottom of the log).

- **E2E screenshot script** pattern: `/tmp/agora/shoot.js` (index hover → enter → open debate → wait until `.ag-turn:not(.is-pending)` ≥ 2 → close → stele). A real LLM round takes 30–90 s, so allow a timeout of about 240 s. Use `waitUntil: 'domcontentloaded'` for the second navigation; `networkidle2` times out because of the tunnel.

### How the user steered the mockups (4 rounds — follow this from the start)
1. v1, a free-invented UI with gold-line avatars: rejected with "UI必须统一，人物要参考原有风格" (the UI must be consistent; the characters must follow the original style).
2. v2, made with the **existing-page screenshots as references**: the characters felt right, but the page lacked an agora / School of Athens atmosphere.
3. v3 and v4, realistic 3D marble halls with full-body figures placed in the scene: rejected as "太立体/太像游戏/和别的页面不搭" (too three-dimensional, too much like a game, doesn't match the other pages). Another problem: placing 251 people into a scene one by one doesn't scale.
4. v5, accepted direction: **flat editorial graphic design**. Thin gold/cream line-art arches, colonnades and steps, like a museum sign or a poster. A little layered depth is fine; no rendering or texture. Every advisor uses **one repeatable module**: the existing low-poly cutout inside a flat colour tile shaped like an **arched niche**, with an uppercase name plate. Atmosphere comes from the composition (arch, steps, two camps), not from 3D.
- The general lesson lives in `references/new-page-mockup-consistency.md`.
- Recipe: `/tmp/agora/gen6.py`, which may be gone. Use gpt-image-2 `/images/edits` at 1536x1024, quality high, with **per-screen refs** (`REFS_D[k]`): the original themes screenshot, the closest approved v5 mockup, and a strip of 6 real cutouts.
5. v6 = one mockup per flow step, made after the user asked "先设计清楚交互流程再出图" (design the interaction flow first, then generate the images).
6. **After the user says "这个还可以…帮我复刻/做好" (this is OK, recreate it / build it), that IS approval. Start implementing; don't send the gallery link back asking them to "confirm the flow" again.** When reporting, describe uncommitted work you wrote this task as this task's work; never call it "leftover from before".
- The user may keep one screen's original layout and ask for the mockup everywhere else. Here the index kept the original right-aligned hover-shift words, and only the aside follows the mockup. Record that kind of exception explicitly.

## Branding + accounts (commits `c94b122`, `b367115`)
- **FINAL English name: "Dear Socrates"** (commit `b367115`). It replaced "Ask Socrates", and briefly "Reply, Socrates".
  - User: "不要用那种中式英语，很地道的英语". "Reply, Socrates" read as a literal translation: native speakers rarely command someone with "Reply". "Dear Socrates" follows the advice-column convention ("Dear Abby", "Dear Sugar"): you write a letter with your life question and get a reply. That fits the product and the 请回答 meaning.
  - The user also liked "Over to You, Socrates". We picked Dear because the user wants 格调 (refinement and taste); "over to you" sounds like a TV handover, too light, and is too long for a logo.
  - **"Over to you" is reused as product copy.** Home input placeholder: "Over to you — what's on your mind?". Debate composer placeholder in agora-floor.js: "Over to you. Speak to the floor — or tap a face".
  - Rename every place the name appears, not only index.html:
    - index.html: `<title>`, `.logo` (`Dear <i>Socrates</i>`), the About lead, the footer
    - `agent.html`
    - `backend/app/core/agent_prompt.py` and `prompts.py`. LLM prompts carry the brand name, so restart uvicorn after changing them.
    - `backend/app/data/english.json`
    - `assets/story-community.js`
    - Find them all with `grep -rn "<old name>"`, excluding docs/ and .venv.
  - **Naming lesson:** when this user asks for an English name, give one confident recommendation with reasons a native speaker would accept, plus at most 2–3 alternatives with their tone. If they hesitate between two, decide and explain the trade-off; don't bounce the choice back to them. A runner-up name can often live on as UI copy.
- **The home hero title IS the project name.** User: "首页那个大问题标题应该是我项目的名字". Layout:
  - ~~a small gold `.hero-eyebrow` "苏格拉底请回答"~~ **REMOVED (commit `20aae7d`). User: "英文的页面就不需要再出现中文了".** The CSS rule `.hero-eyebrow` still exists but is unused.
  - a big serif "Dear / *Socrates,*" (italic gold `em`). The trailing comma makes it read like the opening of a letter, which leads into the question box.
  - then a poetic subtitle: "Bring the question that keeps you up at night. Twenty-five centuries are listening."

  Don't put a generic slogan ("Big questions. Timeless perspectives.") in the hero. The user wants 格调 (refinement and taste), not a slogan.
- **English UI = zero Chinese characters on screen.** No bilingual eyebrows, no "Science · 科学" crumbs (`hall.zh` was dropped from the agora.js breadcrumb). Chinese in asset file paths or in the hidden `data-*` attributes is fine.
  - **Audit with a script; don't eyeball it.** Use puppeteer to visit each view (`?view=home|people|themes|stories|about|login`), plus the deep states: person chat (`document.querySelector('.person-tile').click()` via evaluate), story reader (`.story-user-tile`), hall (`[data-ag-enter]`), a past debate, and Ask → card results. On each one, walk the TreeWalker text nodes whose parent `getClientRects().length > 0`, plus the placeholder/title/aria-label attributes, and match against `/[\u4e00-\u9fff]/`. The script is `/tmp/agora/cjk.js`, `cjk2.js` and `cjk3.js`.
  - Use `pg.evaluate(()=>el.click())` rather than `pg.click` for tiles; `pg.click` throws "Node is either not clickable".
  - When removing something from one page, fix every page that shares it in the same pass. Here the hero eyebrow showed on home, Advisors and About.
  - Known open bug (offered to the user, not fixed yet): on the Ask → card results spread, a dark arc mask cuts off the lower half of the cards (names and roles are clipped), and there is a large empty area below.
- **Accounts are real, server-side**: `backend/app/api/routers/auth.py`, mounted at `/api/auth`.
  - `POST /register {name,email,password}` returns `{token,user}`. The `users` and `auth_tokens` tables are created via `create_all` at import time.
  - `POST /login` returns `{token,user}`. `GET /me` takes a Bearer token. `POST /logout` deletes the token.
  - Passwords use stdlib PBKDF2-SHA256 at 200k rounds with a per-user salt. Tokens last 60 days.
- **Front end**:
  - Login page has Sign in / Create account tabs (`[data-login-mode]`, `setLoginMode`). `authCall(path, body, token)` uses `API_BASE`, and server `detail` strings are shown in `#loginError`.
  - `verifySession()` runs on load: on a 401 it drops the session, and an old token-less local session is discarded.
  - Signed in, the nav shows an initial avatar plus the name (`.nav-btn.is-user`). `?view=login` deep-links to the page.
  - `localStorage['zhinang-local-session']` now holds `{id,name,email,since,token}`. agora-floor.js still reads `.name` from it, so the shape is compatible.
- The old login was localStorage-only, with typos ("At least 6 people", label "Title"). If the user says the login "有点问题" (has problems), check whether it is fake before polishing the UI.
- **When the user asks "需要我有服务器吗"** (do I need my own server?), answer in plain language:
  - Right now, no. The backend runs on the assistant's server, and the cloudflared quick tunnel connects it to Pages.
  - Caveats: the URL changes when the tunnel restarts, so it needs a config re-push; and if this machine is off, the backend features are down.
  - For long-term public use, they need a fixed cloud server (about tens of RMB per month). Offer to deploy it all for them.
- Test: `/tmp/agora/lt.js` does signup → checks the nav and account card → reloads → checks the user is still signed in. Also curl the tunnel `/api/auth/login` with `Origin: https://evenna.github.io` and check for `access-control-allow-origin`.
- Pitfall: a constant line like `TOKEN_DAYS = 60` written via write_file got mangled to `TOKEN_DAYS=***` by secret redaction, because the name contained "TOKEN". Name such constants without TOKEN/KEY/SECRET (e.g. `SESSION_LIFETIME_DAYS`), and grep the file after writing.

## Data (generated offline by LLM, served both statically and through the API)
- `backend/data/person_timelines.json` maps to `assets/person-timelines.js` (`window.PERSON_TIMELINES`). It covers 251 people. Batman, Joker, Spider-Man and Yoda were removed at the user's request.
- `backend/data/story_community.json` maps to `assets/story-community.js` (v3).
  - Top level: `advisors[{slug,name,users[]}]`.
  - Each user: `mode` is `'solo'|'roundtable'`, plus `participants`, `transcript[{speaker:'user'|slug,text}]`, `summary{tldr,positions,conclusion,tension}`, `comments`, `likes`, `shares`.
  - The communities are fictional. Label them as such in the UI.
- Generators: `scripts/generate_person_timelines.py` and `scripts/upgrade_story_community.py`.

## Features shipped this round (front end)
- Each card has a chat button (`data-chat-slug`) that opens solo chat directly.
- Roundtable seats max out at 6. Kicked seats are tracked in front-end state, and requests send only the seated members. An invite picker adds people.
- The life timeline sidebar (`window.AdvisorLife`) highlights events mentioned in a reply using keyword scoring, with no extra LLM call.
- Likes and comments in the story reader are stored in localStorage only. Share copies a deep link.

## Build and test gotchas
- Run the build with the backend venv, not system python: `HOME=/root backend/.venv/bin/python scripts/build_public_preview.py`. The script imports sqlalchemy and the DB session.
- Backend fields: `stories.py::_summary` whitelists list-view fields. A new field the list or cards need (e.g. `mode`, `participants`, `likes`) has to be added there, or it is silently missing.
- Start the local servers with `terminal(background=true)`: uvicorn :8000 from `backend/`, and `python3 -m http.server 8125` from `docs/`. Then test at `http://localhost:8125/app/`.
- Console handles for browser tests:
  - `state.people` holds the 255 advisors. The raw catalog is `window.ASK_SOCRATES_CATALOG`.
  - Useful functions: `openPersonChat(slug, person)`, `kickRoundtableSeat`, `inviteRoundtableSeat`, `getSeatedCards`, `state.roundtable.messages`.
- **The roundtable DOM (`#roundtableView`, `#roundtableBtn`) exists only after a card spread is shown.** Calling the functions from the Stories page updates state but renders nothing.
  - To test the roundtable, go through the real flow: type in `#questionInput`, click Ask, wait for `state.currentCards`, then click `#roundtableBtn`.
- Story deep link: `?view=stories&story=<advisor>/<user-id>` auto-opens the reader. This is handy for checking `.st-summary`, `.st-position`, `.st-comment`, and `.st-msg` counts.
- Roundtable advisors sometimes answer just "Pass." That is model behavior, not a bug. Mention it to the user and offer to force every advisor to take a stance.

## Removing an advisor (all places it lives)
Use this when the user says to drop some characters, for example ones the image model refuses to draw because they are copyrighted. In that case, remove them; don't keep retrying generation.
1. **DB** (`backend/data/app.db`, sqlite).
   - Back it up to `/tmp` first.
   - Delete from the child tables `persona_profiles`, `knowledge_chunks`, `quotes` and `works_or_events` (`where person_id in ids`), then from `people`.
   - Run `pragma wal_checkpoint(TRUNCATE)`.
   - The DB is gitignored, but the build exports from it, so it still matters.
2. **Timelines.** Pop the slugs from `backend/data/person_timelines.json`.
   - Rewrite the file with `indent=1`, the generator's format. Any other indent produces a huge diff.
   - Regenerate `assets/person-timelines.js` as `'// Advisor life timelines (generated).\nwindow.PERSON_TIMELINES = ' + json.dumps(d, ensure_ascii=False, separators=(',',':')) + ';\n'`.
3. **Datasets.** In `data/people_dataset_v1.json`, filter `people[]` by slug. In `data/people_dataset_cache.json`, pop the English-name keys, e.g. `'Batman'`.
4. **index.html.** Clear the slugs out of `PEOPLE_EMPTY_IMAGE_SLUGS`, `PORTRAIT_ADJUSTMENTS` and `PEOPLE_DEMOTED_SLUGS`.
5. **Stories.** grep `story_community.json` for the slugs. If someone appears there, also remove those stories.
6. **Build, then verify.**
   - Run the build. Restore any `.webp` churn.
   - Check the build log: `Exported N public advisor profiles` should show N reduced.
   - Check that `/api/people/<slug>` returns 404.
   - Grep `docs/app/public-preview.js` for `"slug":"<slug>"` and expect 0.
   - Leftover keyword hits such as "batman begins" inside *other* people's timelines are fine.
7. **Commit and push.**
   - Commit the data deletion and push it as one separate command.
   - The push can be blocked waiting for approval because it is a destructive change. If it is blocked, tell the user plainly: "已删好未上线，等你在界面点允许" (deleted locally, not live yet, waiting for you to click Allow in the interface). Don't retry or rephrase the command.

## Card cutout layout (PORTRAIT_ADJUSTMENTS)
- Cutouts should be adjusted to match the framing statistics of the old cards. Do this with the per-slug `scale` and `y` values; don't re-crop the images.
- Targets, measured on `.poster-cutout.main` relative to card height and using natural image size:
  - head top ≈ 0.19
  - bottom ≈ 1.04 (slightly past the card bottom)
  - head width ≤ 0.49
- Typical result: scale 0.97, y 40.
- New cutouts with missing or None entries render floating or oversized. Solve each one with a puppeteer measure-and-fit loop, then visually check a grid screenshot of the tiles.

## Verify before reporting
1. `curl` the live JS and CSS assets and expect 200.
2. Open the app in the browser and check `window._errs`.
3. Confirm the LIVE badge appears.
4. Click through card → chat, roundtable kick and invite, and the story reader.
