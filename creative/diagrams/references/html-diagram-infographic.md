<!-- Absorbed from former standalone skill `html-diagram-infographic` (curator consolidation). Support-file paths below are relative to the `diagrams` skill root. -->

# HTML Diagram / Infographic Rebuild

Redraw a diagram/chart/tree/journey-map the user hands you (usually as a pasted screenshot) into a clean, high-end, **single-image** infographic. Author it as HTML+CSS, screenshot with Puppeteer at a **fixed aspect ratio** and 2× resolution, then deliver the PNG via `send_message` / `MEDIA:`.

## When to Use

- User pastes a diagram / flowchart / mindmap / **用户旅程图** / org-tree and says "做得好看/高级一点", "16:9摆放", "重做成汇报/答辩级", "背景换成 <hex>".
- You need a crisp deterministic layout (nodes, connectors, branches) — hand-authored HTML gives pixel control that `image_generate` cannot. Use `baoyu-infographic` (AI-generated) only when the user wants an illustrated/artistic infographic, not a faithful diagram redraw.
- User hands you a **reference design screenshot** and says 「和参考图一模一样」/「好好分析我的参考图」 — expecting 1:1 layout fidelity. When you can't visually read the image (no vision tool, OCR fails), pixel-sample it with PIL to reverse-engineer the real structure BEFORE writing CSS. Full recipe + fidelity lesson in `references/reference-image-analysis.md`. This applies whether the deliverable is a single PNG or a live GitHub Pages site.

## Workflow

1. **Read every node in the source image first.** Open it (`browser_navigate file://...` won't render content — just note dimensions; actually read the nodes from the attached image directly). Transcribe the full branch structure and all labels before touching CSS. Missing a branch is the #1 way to disappoint on a redraw.
2. **Author one HTML file** sized to the exact target canvas (e.g. `html,body { width:1920px; height:1080px; }` for 16:9). Use CSS grid/flex for the layout, chip/card nodes, and unified connector arrows.
3. **Screenshot with Puppeteer** at `deviceScaleFactor:2` → 3840×2160 output. `waitUntil:'networkidle0'` + `await new Promise(r=>setTimeout(r,600))`.
4. **Fit-to-frame loop** (see below) until `scrollHeight === targetHeight` exactly.
5. **Verify no content clipped** — for each panel check `scrollHeight <= clientHeight` (clipped:false). `overflow:hidden` hides overflow silently; the probe catches it.
6. **Deliver the PNG** via `MEDIA:/abs/path.png`. Copy to an ASCII-only filename first (Discord drops non-ASCII attachment names — see memory).

See `scripts/shot.js` for the capture script and `scripts/fit_probe.js` for the fit/clip probe.

## The Fit-to-Frame Debugging Loop (the expensive lesson)

Goal: page `scrollHeight` must equal the target canvas height exactly (e.g. 1080), or the screenshot has dead space / gets cut.

**Root cause of `scrollHeight > target` is almost NEVER internal row/chip spacing.** Shrinking font sizes and margins is a trap — it barely moves the number and wastes iterations. The real cause is a **container whose children's natural heights SUM to more than its fixed height**:

- A `.board { height:XXXpx }` grid with NO explicit `grid-template-rows` → children stack at content height and overflow the fixed height.
- **Fix:** give the grid explicit rows: `grid-template-rows: auto minmax(0,1fr)`, and add `min-height:0` to the flex/grid child that holds the tall content. `minmax(0,1fr)` (not `1fr`) is what actually lets a grid track shrink below its content.
- Add `overflow:hidden; min-height:0` to panels so a tall panel can't force the row taller (then verify nothing is actually clipped with the probe).

**Diagnose precisely instead of guessing** — dump bounding rects to find WHICH element's `bottom` exceeds the target:
```js
page.evaluate(() => [...document.querySelectorAll('.board,.panel,.foot')]
  .map(e => ({c:e.className, bottom:Math.round(e.getBoundingClientRect().bottom)}))
  .filter(x => x.bottom > TARGET))
```
Then read the offending element's `top` and compute the correct fixed height: `height = TARGET - top - bottomPadding`. Set it as a literal `px` value rather than a fragile `calc()` chain of guessed constants (the `calc()` guesswork is what caused the 6-iteration thrash — the constants were wrong).

## User's Design Taste (张一文 / Evenna)

- **"高级 / 好看" means:** glassmorphism cards (`background: linear-gradient(rgba(255,255,255,.5),...)`, `backdrop-filter:blur`, soft shadow, `inset 0 1px 0 #fff` top highlight), generous rounding, a subtle **textured** background (radial highlights + faint grain dots) layered over the requested flat color — never leave a flat fill bare.
- **Connectors:** one unified colored arrow glyph (`→`) in a single accent color. **Remove the source diagram's messy right-angle/elbow polylines** — they read as cluttered/low-end.
- **Color-code branches** by scene/category (colored panel tags + matching node accents + a legend chip row top-right), all harmonized under the requested background hue.
- **Frame furniture:** kicker (letter-spaced uppercase) + bilingual title + underline; small signed footer. This is the汇报/答辩 look she expects.
- Respect the exact background hex the user gives (e.g. `#F1C24B`); build the gradient/accents around it.
- If one branch has far less content, add a small "场景要点/注解" block to balance the columns visually rather than leaving a lopsided empty panel.
- She gives terse, direct feedback and wants it understood and fixed immediately. No visible hard borders on embedded screenshots (she calls borders "线框").

## Pitfalls

1. `browser_navigate file://.../x.png` returns an empty snapshot — it does NOT render image content for you to inspect, and OCR (tesseract) fails on faint white-on-photo text. When you must extract LAYOUT/COLOR from a reference image you cannot visually read (no vision tool available), **pixel-sample it with PIL** instead of guessing — see `references/reference-image-analysis.md`. Verify your OWN output by re-screenshotting the HTML, not by opening the PNG in the browser tool.
2. `page.waitForTimeout` is removed in current Puppeteer — use `await new Promise(r=>setTimeout(r,600))`.
3. Chinese/emoji filenames make Discord attachments silently undeliverable — `cp` to an ASCII name before `MEDIA:`.
4. `overflow:hidden` on panels can silently clip content. Always run the clip probe (`scrollHeight <= clientHeight`) after the fit loop.
