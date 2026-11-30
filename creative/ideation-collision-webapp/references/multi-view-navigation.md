# Multi-view navigation (canvas → round results → idea detail → research / history wall)

> **Status:** nav1, the three-tab design (sections 1–7 below), was REJECTED by the user. The rules in "nav2 requirements" override it wherever they conflict. Keep nav1 only for the hash-router notes and the sticky-column fix.

## nav2 requirements (user feedback after nav1, authoritative)
User quote: 「我点左上角的箭头…以人的感觉它就是会回到那个便签墙…但它又给我跳到这一轮的上一个idea，这个交互就很不自然」

1. **The top-left back arrow always means "go back to the previous screen"**, like browser history:
   - Opened from the wall → back returns to the wall.
   - Opened from the round results → back returns to the round results.
   - Round results reached after cooking → back returns to the cooking canvas.
   
   Never put the sibling switcher (‹ 01 02 03 04 ›) or its prev arrow where a back arrow is expected. Build back on a real route stack (or `history.back()` when the previous entry is in-app). Don't use hard-coded `from=` branches.
2. **Drop the 「本轮灵感」 tab.** The topbar shows only **便签墙** and **我喜欢的idea**. Nothing else goes there.
   - 我喜欢的idea = ideas that were deep-researched, plus notes circled with the marker. Reuse the `saved()` / favorite store.
3. **The small pan also goes in the wall's bottom-right corner.** Clicking it returns to ingredient selection.
4. **Wall tool tray, bottom-right:** 🖊 marker + 🗑 trash, with the pan beside them. Notes stay draggable as before.
   - **Trash:** iOS home-screen edit mode. Every note jiggles, and dragging one onto the trash tears it off and deletes it. Exit with Done / Esc.
   - **Marker:** freehand-circle a note. The circle stays as a hand-drawn SVG ring on the note and marks it as liked. Persist both states in localStorage.
5. **Deep research = a real LLM call.** Add a Worker endpoint (e.g. `/api/research`) that sends DeepSeek the idea and asks it to keep thinking about it. The key lives only in the CF secret. Notes that have been deep-researched glow or highlight on the wall automatically.
6. **Idea detail layout:** clean, readable reading order. Put a single **深入研究** button at the very bottom of the scroll. Don't scatter extra actions near the top.

### nav2 corrections after the user confirmed the plan (these override items 2/4 above)
- **Marker ≠ like.** A marker circle is ONLY a mark (`spacecook.circled.v1:<id>`). 「我喜欢的idea」 = deep-researched ideas ONLY (`spacecook.report.v1:<id>` holds `{text,at}`). Researched notes get a washi-tape strip on the wall.
- **「我喜欢的idea」 page is NOT a sticky wall**: left list + right full proposal report (`#liked=<id>`), with a pending item showing a skeleton + rotating Kimi-style short lines while the report runs.
- **Report = Worker `/api/research` `{mode:'report',user}`**: input capped ~8000 chars; streamed response with a space written every 10s as keep-alive; `chat(..., 0.75, 100000)` with fallback to a single non-stream call if the result is under 200 chars. A real cloud run took ~43s and gave ~2600 chars. Test it in the cloud with a temporary `scheduled()` + KV + `* * * * *` cron when the box can't reach the LLM, then restore wrangler.toml/index.js and delete the KV namespace.
- Routes carry `rf=` (idea opened from) / `from=` (round opened from) so back returns to the entry screen.

### nav2 v2 feedback (tool tray look + behaviour)
User: 马克笔/垃圾桶要和锅一样的质感(立体)；垃圾桶像 macOS 废纸篓,不用点,直接把便签拖进去就丢掉；便签墙/喜欢页的锅要和出锅后结果页左下角那只锅一模一样(锅里放几张卡)——复用同一个组件。
- **One pan component everywhere**: factor the results-page `.mini-pan` (pan.png + `.mini-pan-pins` showing 2 non-challenge recipe thumbnails of the latest round + 「继续选材」) into `panButton(round, extraClass)` and use it bottom-LEFT on results, wall and liked pages. Don't ship a second, simpler pan.
- **Tool icons must match the pan's material**: generate them with gpt-image-2 in the pan's style (photoreal 3D product shot, soft top-left light, magenta key bg), key to alpha, export ~256px webp: `kit-marker.webp`, `kit-bin.webp` (empty mesh can), `kit-binfull.webp` (crumpled notes inside). Through-mesh pixels pick up magenta spill → desaturate pinkish pixels toward their green channel after keying. Flat SVG / round-chip icons read as cheap next to the photoreal pan.
- **Trash is always armed (macOS)**: no mode toggle, no jiggle. Any note drag on the wall adds `.bin-ready` (lid/scale hint); `overBin(event)` with ~26px padding toggles `.bin-hot`; release over it → `tossNote` (shrink+spin into the bin, write removed flag, flip bin to `.is-full`). Clear both classes on pointerup AND pointercancel. Bin is a non-button `div role=img`. Initial full state from any `spacecook.removed.v1:*` key.

### Code map used (space-cook journal.js)
- `back()` ~L217 holds the hard-coded from-branching. Replace it with a stack.
- `syncTabs()` ~L251 handles `#tabCanvas/#historyBtn/#tabRound`.
- `renderRound` ~L258: `.mini-pan` with `data-action="canvas"`.
- `renderIdea` ~L343: crumbs, ideaSwitch, heading + detail-save, gallery | proposal (dl, extBlock, ingredients, idea-actions).
- `renderHistory` ~L388: heading, search, filter-all/saved, viewport, zoom tools.
- `wireNotes` ~L493: drag.
- `renderResearch` ~L547: the old local research workspace. It may be replaced by the LLM flow.
- `toggleSave/saved`: the favorite store.
- `app.js` `remix()` ~L1272; Escape ~L1409 calls `Journal.back()`.

## nav1 (rejected; kept for history)
Original complaint: 回锅再想 jumped to the canvas, 历史 opened all rounds, and the left column on long detail pages was empty.

What nav1 shipped:
1. Topbar tabs `选材 | 本轮灵感 | 便签墙`, with the active tab derived from the route.
2. Breadcrumbs.
3. Sibling chips ‹ 01–04 › plus ←/→ keys.
4. A prev/next round switcher.
5. Actions renamed to say where they go (e.g. 「↺ 用这组材料重新选材」).
6. **Sticky media column** (still valid): `@media(min-width:861px){.grid{align-items:start}.gallery{position:sticky;top:24px}}`. Without `align-items:start` the item stretches and never sticks. The scroller is `#journal`.

## Hash-router notes
- Routes live in `location.hash`, e.g. `#idea=ID&from=round|history`.
- `navigate()` sets the hash, and `render()` runs on `hashchange`.
- Record `lastCanvasFocus` only when leaving the canvas.

## Verification (puppeteer)
- Open a note by dispatching `keydown Enter` on `.sticky`. Pointer-drag swallows `.click()`.
- For each entry path (wall→idea→back, round→idea→back, cook→round→back), assert the hash after back equals the entry screen.
- Assert `pageerror` is empty.

## General rule
- Navigation must match ordinary user intuition, not the designer's information model. Back = previous screen, always.
- Tabs show only top-level collections the user cares about. "This round" is a transient state, not a tab.
- When a multi-view tool feels 「乱」, map all views and entry paths first, then design back, tabs and tools as one system.
