# v37 — illustrated 玩法 guide, chrome cleanup (space-cook)

## What the user asked (one spoken message, 4 items)
1. 回到原点按钮更好看 → replaced the `⟲` glyph with an inline-SVG mini compass:
   a dashed ring, four ticks, and an accent dot. Hovering rotates the ring 90°. When the
   camera is away from the origin (`#panHome.away`), the dot pulses. The button sits on a
   cream gradient disc with an inset hairline. CSS lives in guide.css, written as
   `!important` overrides of forge.css `.pan-handle>span`.
2. Label under the pan said 「本轮灵感」 after cooking was over → the user thinks of it as
   「上轮灵感」. Rule: name things from the user's moment in time. Once cooked, the round is
   the *previous* one.
3. Topbar 「设置」 (paste-your-DeepSeek-key modal) → "不需要吧". Once the Worker backend
   exists, remove the BYO-key UI entirely:
   - delete the `#keyBtn` button and the `#keyModal` markup;
   - delete the 3 `key modal` wiring lines in app.js.
   Leave the `localStorage.getItem('ds_key')` fallback reads; they're harmless.
   grep `keyBtn|keyModal` → 0 afterwards, or `$('#keyBtn').onclick` throws on boot.
4. 玩法 should be detailed but short, fun, and visual → 5 step cards, each one a looping CSS mini-animation plus
   a bold verb title plus 1–2 short sentences:
   - 逛 — double-tap ring, and a tile zooms in place
   - 下锅 — a tile arcs into a tiny pan
   - Cooking — the pan tosses and 3 notes pop out
   - 深入研究 — a magnifier sweeps a note while its text lines grow
   - 圈 & 丢 — a marker draws a red circle (stroke-dashoffset) and another note flies into the bin
   The footer has 4 colour-dot category chips plus 「开始下厨」.
   The cards stagger in when `#howModal.show` is set. Under 760px the layout becomes a single column with the
   art on the left. Honour `prefers-reduced-motion`.
   Reuse real site assets (`assets/pan.png`, `assets/kit-bin.webp`, `kit-marker.webp`,
   `assets/corpus/*.jpg`) so the guide matches the site's look. Don't draw new icons.

## Test (guide.t.js)
1440 and 390 widths:
- `#keyBtn` absent;
- `#openDeck` text starts with 上轮灵感;
- click `#howBtn` → 5 `li` with opacity 1, no broken imgs (`naturalWidth`), sheet fits the viewport;
- `#howClose` closes it.
Also run perf.js; a modal with infinite animations should not affect canvas frames.

## Merge note
Another session pushed its own 「v37」 at the same time. The only conflict was the new
`<link guide.css>` line in index.html. Resolve it with a regex that keeps the added line, bump `?v=` to N+1 (38),
then `GIT_EDITOR=true git rebase --continue`.
