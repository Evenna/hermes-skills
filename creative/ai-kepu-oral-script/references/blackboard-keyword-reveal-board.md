<!-- Absorbed from former standalone skill `blackboard-keyword-reveal-board` (curator consolidation). Support-file paths below are relative to the `ai-kepu-oral-script` skill root. -->

# Blackboard Keyword-Reveal Board (板书动画)

Animated blackboard-style HTML boards used as **画面 overlay素材** for口播 videos:
the user records narration, then in editing lays this animation on the upper part
of the frame. Keywords / icons / cards appear ("蹦"/rise) one at a time in sync with
the spoken line, advancing board by board. Built as a single self-contained HTML page,
screen-recorded, deployed to GitHub Pages for review (Discord delivery is dead for this
user — always give a Pages URL).

This is a recurring class: one board set per口播 episode of Evenna's Agent / AI-科普
series. The companion script-writing craft lives in `ai-kepu-oral-script`; this skill
is the **visual/animation build**.

## The user's locked visual preferences (learned through correction — do not relitigate)

1. **纯黑底** — `radial-gradient` dark board, faint noise/grain底纹 at ~6% opacity. NOT a green chalkboard (she called green木纹 ugly). The board *surface* stays black; the frame around it is wood (see #2).
2. **棕色木框, thick, COMPLETE rectangle** — preference evolved across sessions: frameless → thin chalk frame → **her final locked choice is a brown WOOD frame** (`#7a4a24`, **14px 粗**), built with **三层描边做木框立体感 + 底部投影** so it reads like a real blackboard挂在墙上. (Supersedes the earlier "no wood frame / 6px chalk" note — do NOT revert to that.) It MUST close all four sides — see the frame pitfall below (this is where two rebuilds were lost). Implement as CSS `border` (not SVG stroke); the three-layer effect via `::before` border + inner/outer `box-shadow` for highlight/shadow bevels; `frameIn` animates opacity/scale to fully opaque so the wood reads solid.
3. **NO emoji. Use inline SVG line icons.** She said 不要emoji，要图标. Every concept gets
   a stroked line icon (flag/globe/brain/disk/wrench/target …), `fill:none; stroke:currentColor`.
4. **精简、结构化、可视化排版** — not dense流水行 text. Each board uses a visual layout:
   来历=时间线(timeline), 四件套=一排卡片(card row), 对比=左右分栏(split columns),
   分层=层级/结构图, 三场景=编号卡. Borrow layout logic from `baoyu-infographic`
   (hub-spoke / binary-comparison / periodic-table) but render as animated HTML.
4b. **化整为零 — prefer MANY lean boards over FEW dense ones.** Her default correction
   is 「每页文字更简洁，可以更多一点板书」: one point per board, board = title + 3–5
   keywords/short phrases, NO example sentences or explanatory clauses on the board (the
   spoken narration carries the detail — the board is just the蹦-out keywords). When a
   board packs two sub-topics (e.g. 记忆vs Skill AND system-prompt vs Skill; or 时间线
   AND 比喻), SPLIT it into two boards. Practical target: what fit in ~5 dense boards she
   wanted re-cut into ~10 lean ones. Drop long `desc`/`sd`/`note` strings; keep only the
   noun/verb/action word. For a pure 标语/口诀/比喻 board, use one big centered line
   (`.bigline`, `clamp(30px,5vw,58px)`, `.hl2` accent spans) instead of a paragraph.
   Since text is sparse, overflow basically vanishes — but still run the 720px overflow
   check below.

4c. **LEAN ≠ SMALL — type must be BIG and FILL the board.** The corollary to 4b that bit
   this session: once a board carries only 3–5 keywords, the default font-size scales leave
   the black surface mostly EMPTY and the text hard to read on camera. Her correction was
   「整体文字可以更大一点，要不然看不清，黑板很多空白」. On a lean board the type should be
   GENEROUS, not small — the emptiness is your budget to spend on legibility. Baseline scale
   that reads well at the 1280×720 record size (bump the whole scale up one notch from the
   old template defaults):
   - `.bigline` 大字标语板: `clamp(38px,6vw,72px)` (was 30/5vw/58 — too small)
   - `.title`: `clamp(32px,4.4vw,60px)`; `.kicker`: `clamp(16px,1.9vw,24px)`
   - `.subnote`: `clamp(18px,2.2vw,27px)`
   - 编号案例卡 `.scene .st`: `clamp(19px,2.3vw,28px)`; card icons `.cic`: `clamp(42px,5.2vw,62px)`
   - card `.h`: `clamp(20px,2.5vw,32px)`; 对比 `.pane .nm`: `clamp(20px,2.4vw,30px)`,
     `.desc`: `clamp(16px,1.9vw,23px)`
   - 分层 `.layer .lt`: `clamp(19px,2.3vw,29px)`; `.docpill`: `clamp(17px,2vw,25px)`
   Rule of thumb: if a board looks 空 at 720px, the answer is bigger type / bigger icons,
   NOT more words (words stay lean per 4b). After bumping, re-run the 720px overflow sweep —
   larger type can reintroduce overflow on the densest board.
5. **干净转场，无擦除动画** — she hates the擦黑板 wipe. Transition = whole board fade-out
   → next board fade-in; within a board, elements `.rise` (translateY + blur→sharp) in
   sequence.
6. **Hand-drawn feel via filter, not粉笔毛边** — after a clarify she chose "干净现代可视化风"
   BUT still wanted the frame/cards to read as手绘 (歪线, not死板直线). Achieve this by
   running borders/icons through an SVG `feDisplacementMap` roughLine filter — clean
   solid strokes with a slight organic wobble. Not fuzzy粉笔 texture.

## From文案 to boards (the intake step — do this when the user sends a script)

When the user hands you a口播文案 and says "做成这种黑板视频", turn prose into a lean
board sequence:

1. **Segment by beat, not by paragraph.** Read the文案 and mark each distinct *point* /
   金句 / 对比 / 列表 / 转折. Each becomes ONE board. A single dense paragraph usually
   contains 2–4 boards.
2. **Pick a layout per beat** from the registry above: a comparison line → `.vs`; a
   历史/来历 → `.timeline`; "有三种/四样…" → `.cards` or `.scenes`; a 金句/比喻/结论 →
   `.bigline`; a 递进/步骤 → `.stack`.
3. **Extract keywords only.** The board carries the 蹦-out words; the narration carries
   the sentences. Strip every explanatory clause — put title + 3–5 short words. If a draft
   board has a full sentence in it, cut it down or move it to a `.bigline`.
4. **Default to MANY lean boards** (preference 4b). When unsure whether to split, split.
5. **Always end with the 关注 follow board** (board11 pattern, handle **Manta_Ai**,
   tagline 分享更多 AI 知识) unless the user says otherwise.
6. Give the user the first 2–3 boards to confirm方向 before building the rest.
7. Deploy each episode to its own GitHub Pages path (e.g. `.../TOPIC-lesson/board.html`),
   give the live URL. Facts in the文案 that assert dates/names/product claims → verify per
   `ai-kepu-oral-script` before putting them on a board (never编造).



- One `board` container inside a `frame`. A JS `boards[]` array, each `{render:fn}`
  returning innerHTML. `play()` injects HTML, then staggers `.rise → .rise.in` by
  `data-i` order (~270ms apart, first at ~350ms).
- Transition: `transitionTo(n)` adds `.fadeboard` (fade out), after ~460ms swaps `idx`
  and calls `play()` which adds `.fadeIn`.
- HUD: 上一块 / 重播 / 下一块 / 自动播放 (autoMode翻页 waits ~2.6s after last element).
- Top dots as progress indicator.
- Icons: `const ICON={flag:`<svg …>`, …}`, viewBox `0 0 24 24`, stroked paths. The template's
  ICON map has both abstract concept icons (brain/disk/wrench/target/gear/layers/loop/compass/
  chip2/sparkle) AND a real-world action set (mail/clock/cart/refund/bell/shield/book/cloud/
  chat/handoff) — the latter is for concrete narrative cases (退款/比价/报名/开学). Add new
  `viewBox="0 0 24 24"` stroked icons to the map as needed; keep `fill:none;stroke:currentColor`.
- `templates/board.html` is a **complete, known-good, production reference** — the full
  11-board Skill-topic episode (frame-fixed, lean density, follow board included). It is
  BOTH the copy-me skeleton AND a worked example of every board layout. Workflow: copy it,
  then **replace only the `boards[]` array + the `boardN()` render functions** with the new
  文案's boards. Keep all CSS, the `ICON` map, the roughLine filter, and the play/transition
  engine as-is. The existing board1–11 show one instance of every layout type you can reuse:
  timeline (board1), 大字比喻 (board2), 四卡 card-row (board3), 左右axis对比 (board4),
  split-pane vs (board5/6), 分层堆叠 stack (board7), 大字+docpill (board8), 编号场景卡
  (board9), 大字口诀 (board10), 关注 follow (board11).
- **Board-layout registry** (pick per line of文案 — each is a proven CSS block already in the template):
  - `.bigline` + `.hl2` — **big centered标语板** for 比喻/好处/口诀/金句/关注. One line,
    `clamp(30px,5vw,58px)`, accent spans via `.hl2`. Use liberally — these read great on
    camera and are the leanest possible board.
  - `.timeline` (`.tl-node`/`.tl-dot`/`#tlline`) — 来历/演进/历史节点.
  - `.cards` (`.card`, `.card.hero` for the highlighted one) — 并列的 N 样东西/组成.
  - `.axis` (`.cell l`/`.cell r`/`.sep`) — 二分对照 (A管这头 / B管那头).
  - `.vs` (`.pane`/`.pane.gold`/`.vs-mid`/`.tagword`) — 概念 A vs 概念 B 逐项对比.
  - `.stack` (`.layer.l1/l2/l3`/`.lnum`) — 分层/步骤/递进结构.
  - `.docrow`+`.docpill` — 一排标签/文件类型/清单项 (配合 bigline 或场景板).
  - `.scenes`+`.scene` (`.snum` 关键词标签 / `.st` 一句话) — 编号场景/用法/清单.
  - `.scenes`+`.scene` **WITHOUT `.snum`** (just `${ICON[x]}` + `.st` short phrase, 3 cards) —
    **叙事案例的步骤流程卡**. When the文案 walks through a concrete example ("案例：开学准备 →\n    它读邮件→同步日历→揪出截止") render the 2–3 sub-steps as icon-topped scene cards with a\n    short `.st` phrase each (use `<br>` for two lines) and a `.subnote` takeaway below. Cleaner\n    and more条理清晰 than a prose paragraph — this is exactly the fix when she says a case is\n    「讲得太杂、太笼统」. Reuse mail/clock/cart/refund/handoff/book icons for real-world actions.
- **Closing 关注/follow board** — she caps the series with a follow card. Standard final
  board: kicker `follow / 关注我`, a large centered SVG icon (`.follow-ic`, sparkle/靶心),
  a `.bigline` `关注 <span class="hl2">HANDLE</span>` (her handle: **Manta_Ai**), and a
  `.subnote` tagline `分享更多 AI 知识`. Same大字标语 style as the 比喻/口诀 boards. Add it
  as the last entry in `boards[]` when she asks for a 关注 ending.

## CRITICAL PITFALLS (each cost a rebuild this session)

### Frame draws incomplete / not a full rectangle
**Do NOT** draw the frame as an SVG `<rect>` with `width="calc(100% - 12px)"` +
`stroke-dasharray:<fixed>` `stroke-dashoffset` draw animation. Two failures compound:
`calc()` in SVG geometry attrs is unreliable, AND a fixed dasharray (e.g. 2600) is
shorter than the actual perimeter (~3370px at 1178×507), so the stroke stops partway
→ frame is open on one side.
**Fix:** draw the frame as a plain **CSS `border` on a `::before`** (or the frame element
itself): `border:14px solid #7a4a24; border-radius:16px;` + `box-shadow` layers (outer
drop shadow + inner highlight/dark bevels) for the三层木框立体感. Animate opacity/scale in
(`frameIn`, target opacity 1 so the wood reads solid), not stroke-dashoffset. Four sides
always close. Optionally apply `filter:url(#roughLine)` for a手绘 wobble on the inner cards
(the wood frame itself reads better clean/straight).

### ③④⑤ boards report false overflow when the test viewport is short
When you `browser_console`-measure `scrollHeight > clientHeight` to check for overflow,
a **short test browser viewport** (e.g. 577px) clamps `frame height:min(90vh,720px)` down
to ~519px and reports false overflow on content-heavy boards. The real record size is the
full 720px. **Fix:** before concluding a board overflows, temporarily force `frame.style.height='720px'`
(the actual录屏 target) and re-measure — at 720px the boards fit. Only tighten padding/margins
if it still overflows at the true 720px.

### Card borders overlap / warp
**Do NOT** draw card outlines as SVG `<rect>` with `preserveAspectRatio="none"` — the
non-uniform stretch distorts `rx` corners and stroke width so adjacent cards visually
overlap.
**Fix:** use **CSS `border` on the card div** (`border:2.4px solid …; border-radius:14px;
filter:url(#roughLine)`). Uniform stroke, no overlap. Verify programmatically:
compare `getBoundingClientRect().right` of card[i] vs `.left` of card[i+1].

### Frame must stay FIXED across page turns — don't redraw it every board
She will say 「黑板是一直固定的，切换时候不需要一直动来动去」. The木框 should draw
ONCE on first load and then hold perfectly still — only the *content inside* fades
out/in per page. The bug: `play()` doing `frame.classList.remove('drawn'); void
frame.offsetWidth; frame.classList.add('drawn')` on every board replays the `frameIn`
animation, so the whole frame re-fades/抖 on each turn.
**Fix:** remove the `drawn` toggle from `play()` entirely. Add `frame.classList.add('drawn')`
ONCE at init, right before the initial `play()` call. Verify: `next()` twice via
`browser_console` and assert frame `getComputedStyle().opacity === '1'` and
`classList.contains('drawn') === true` before AND after each turn (frame never changes,
only `board` innerHTML does).

### Missing/invisible dots or markers
If a timeline needs node圆点, add them as explicit elements (`.tl-dot`) with a pop
animation (`transform:scale(0)→scale(1)` + glow `box-shadow`), fired after the nodes
rise. Don't assume the connecting line implies dots — draw them.

## Verify before push (always)

1. Serve locally (`python -m http.server`), `browser_navigate`, and use
   `browser_console` to assert: `.rise.in` count === `.rise` total (all elements rose),
   frame `borderTopWidth`/`borderRadius` correct, dots `.pop` count, card overlap===false,
   and `errs===0`. Click 下一块 and re-assert per board.
2. Push with `HOME=/root` (creds in /root/.git-credentials), token from `/root/.fdl_token`.
3. `sleep 35` then `curl` the live URL with `?v=$(date +%s%N)` cache-bust and `grep` for
   a NEW marker string unique to this version (e.g. `frame::before`, `tl-dot`). CDN edge
   often serves stale for ~30–60s after build — if the new marker misses, `sleep 25` and
   re-curl before concluding.
4. `write_file` can silently truncate large HTML and a sibling subagent may clobber the
   file — after writing, `wc -c` + `grep -c` your version's markers to confirm the on-disk
   file is yours before committing.

## Workflow order
Give the user ①② sample boards first, get方向 confirmed, THEN build ③④⑤. Avoids
rebuilding all boards after a direction miss. Default to LEAN density from the start
(see preference 4b) — one point per board, keywords only — so the near-certain 「文字更
简洁、多拆几块」 correction is already baked in and you don't have to re-cut afterward.
