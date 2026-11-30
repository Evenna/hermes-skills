# Canvas UI hierarchy round: fixed zone titles, captions in cards, double-click expand, realistic Post-it

What the user complained about:
- The zone titles ran off while they panned the canvas.
- The titles were the same size as the item captions, so nothing looked like the main heading.
- The captions under each image looked messy.
- The sticky-note fold corner looked fake. They wanted it to look like a real Post-it.
- They wanted to double-click a material to make it bigger and read its full details, then double-click again to shrink it back.
- Follow-up: "不需要再有弹窗了，双击的时候直接把完整资料完整地展示在那里". Remove every popup and show the full dossier inside the expanded card (see §3b).

## 1. Fixed zone titles
Put the titles in a fixed screen layer, not on the canvas.
- Delete the `zone-<kind>` title nodes from the canvas, so they no longer move or zoom with it.
- Write `buildZoneTitles()`. It creates the 4 `.zone-title` cards once and appends them to `#app`.
- **Call it in `boot()`.** In the first attempt this call was missing, so the titles never showed up. The test should check that there are exactly 4 titles.
- Each card has a clear size order:
  - a colour swatch that matches the region's texture
  - a large Chinese title
  - a small English tag
  - a guide question
  - `.zt-count`, which shows "锅里 N"
- Place them in the 4 screen corners, kept between y=150 at the top and h-60 at the bottom.
- Cache each card's width, but re-measure it:
  - when the count text changes
  - on `document.fonts.ready`
  - on `resize`

  Otherwise the right-side cards end up in the wrong place.
- Test result: the positions were exactly the same before and after dragging the canvas.

## 2. Captions inside the cards
Move `.tlabel` inside each card shape instead of below it.
- **Round signal card:** a small frosted pill near the bottom edge.
- **Product card:** a dark gradient band across the bottom of the image. It reuses the card's `clip-path`.
- **Scene capsule:** the text sits on the left half, inside the capsule.

Also remove the extra space that was reserved for captions in the push hitbox.

## 3. Double-click to expand in place
- **How to detect the double-click:** dragging uses pointer capture, which blocks the normal `dblclick` event. Instead, check for two taps in the pointerup branch where no drag started: if the same element was tapped twice close together (`lastTap`), call `toggleExpand(node)`.
- **Single tap:** it no longer opens a popup.
- **Expanded state:**
  - `node.big` is true and the tile gets `.expanded`.
  - Base size is `CARD_W=360, CARD_H=420`. The CSS transition animates width and height.
  - The image moves to the top and the details appear below it.
- **Buttons inside the tile:** the tile is itself a `<button>`, so inner buttons must be `span[role=button]`. Stop `pointerdown` from bubbling on them, or they start a drag. For real `<a>` source links, add `data-act="link"` and return before `preventDefault` so the link still opens.
- **Pushing neighbours aside:**
  - Use Chebyshev distance for the push field: `d=max(|nx|,|ny|)`. Euclidean distance on a rectangular card leaves the corners overlapping.
  - Use a 26px margin, scaled by `s*zoom`.
  - In the collision pass, give the big card weight 0 so it never gets pushed itself.
  - Measure the remaining overlap in puppeteer with `getBoundingClientRect`. It ends up around 7–16px.

## 3b. Full dossier inline, no popups at all (v4)
- `detailHTML(it)` contains everything the old dialog had:
  - kicker: category, status, tag
  - title
  - the zone's guide question
  - every `clueFields` row, full text with no line-clamp
  - keyword chips
  - **related clues** (from `DESIGN_LINKS`) as `.td-rel` chips that add to the pot on click and flip from ＋ to ✓
  - credit and source link
  - "加入锅中" button and the "双击收起" hint
- **Auto height:** once `mountDetail` has run, measure the detail block inside a `requestAnimationFrame`:

  ```
  hh = max(CARD_H, (imgH + detail.offsetHeight)/s + 4)
  ```

  Store it in `expanded.h` and redraw. Layout, the render size and the frame stamp (`':big'+expanded.h`) all read `expanded.h||CARD_H`, so the neighbours get pushed by the real height.
- When bringing the card into view, clamp the vertical half-height: `hh=min(h*.42, …)`. A tall card should not make the camera fly to a strange place.
- **Route every former popup entry through the canvas.**
  1. Rename the old function to `inspectClueDialog`.
  2. The new `inspectClue(it)` finds the node with `map.find(m=>m.it?.item.id===it.item.id)` and calls `toggleExpand` if that node isn't already open.
  3. It only falls back to the dialog when the item isn't on the canvas.

  This fixes pot pins, tray inspect buttons and related links in one place.
- **Test:** click a `[title^="查看已选材料"]` pot pin, wait 1.2s, then assert `clueDialog.open===false`, exactly one `.tile.expanded`, and that the detail text is present.

## 3c. Shape-preserving, content-sized expand (v5)
User complaint: "不要展开都一样大…形状也和它原本的形状保持一致…有多少文字内容你就展开多大，不要下面留空白". A single fixed `CARD_W×CARD_H` white rectangle for every type is wrong.

How it works: `fitExpanded(el,node)` is called from `mountDetail`.
1. Set `--map-scale`.
2. Define a measuring helper:
   ```js
   const m = w => { d.style.width = w*s + 'px'; return d.offsetHeight / s; };
   ```
   It sets the detail block's width and returns its natural height.
3. Solve the size for each shape:

| Shape (kind) | Text placement | How the size is found | Image |
|---|---|---|---|
| Circle (`space`) | Inside the disc | Loop `D` from 280 to 720 in steps of 10. Text width is `D*.66`. Stop at the first `D` where text height ≤ `D*.68`. | Fills the disc. A radial `::after` frosted veil sits under the text. Text is centred, `box.t = (D - t)/2`. |
| Octagon (`earth`) | Below the image | `W = max(330, node.w*2.1)`. `H = 10 + imgH + m(W - 8)`, so there is no slack. | `iw = W - 20`, `ih = iw*.5` |
| Capsule (`scene`) | In the body, to the right of the image | Start with `H = 200`. Iterate: `t = m(W - iw - 20 - padR)`, then `H = max(170, t + 34)`. If `H > W*.42`, add 70 to `W` and retry. | In the left cap, `iw = max(W*.3, H*.9)`. A fade `::after` blends the image into the body. |
| Pointed banner (`challenge`) | Between the tips | Start with `W = max(520, node.w*1.5)`. Repeat: `H = m(W - 2*tip - 24) + 30`, then `tip = clamp(26, H*.2, 64)`. | None. Use the CSS var `--tip` in the `clip-path` polygon and hide the original face's children. |

4. Store `expanded.{w,h,img}` and position the detail block with `left`/`top` in px.

Other changes:
- **Readers:**
  - Layout `tw/th` reads `expanded.w/h`.
  - Render reads `tw/th`, and `--width/--height` come from `expanded.img`.
  - The stamp is `':big'+w+'x'+h`.
  - The camera fit's `hw/hh` uses `expanded.w/h`.
- **CSS:**
  - Remove the generic `.tile.expanded::before` white card.
  - Add a per-kind `::after` background with `z-index: -1` that reuses the shape. The octagon uses `clip-path`, the capsule uses `border-radius: 999px`.
  - Reset `.tile-detail` with `padding: 0; right: auto; bottom: auto`. JS sets its box.
- **Verify** with puppeteer (t11): pick one visible tile of each kind, double-click it, then measure:
  - card size
  - detail-block offsets
  - the gap between the card bottom and the last child's bottom

  Measured results:

  | Kind | Card size | Bottom gap |
  |---|---|---|
  | Octagon (`earth`) | 299×491 | 18 |
  | Capsule (`scene`) | 889×353 | 15 |
  | Banner (`challenge`) | 602×288 | 14 |
  | Circle (`space`) | 308×308 | 51 above and below (symmetric) |

  The sizes differ by content, and the only gap below the text is padding.

## 3d. Editorial zone titles + drag out of the pot (v6)
The user rejected the boxed title card twice ("标题还是不好看"). The redesign removes the box entirely.

**Title markup:**
```html
<span class=zt-no>01</span>
<span class=zt-text>
  <span class=zt-en><span class=zt-swatch></span>FUTURE SIGNALS</span>
  <strong>未来信号</strong>
  <span class=zt-q>问题<span class=zt-count></span></span>
</span>
```

**Title CSS:**
- `.zone-title` has no background, no border and no blur.
- Readability over the canvas comes from a `text-shadow` halo in `var(--bg)` at 14px, 6px and 2px.
- Each kind sets one variable `--zc`: blue `#3f5687`, purple `#8b4f78`, green `#4d7346`, orange `#a35f35`.
- `.zt-no` uses Space Grotesk 300 at 46px, coloured `--zc`, with a hairline `border-right` in `color-mix(--zc 35%)`.
- `strong` uses Noto Serif SC 600 at 24px with letter-spacing .04em.
- The count is a solid `--zc` pill with white text that reads 锅中 N.
- The right-hand corners (scene, challenge) are mirrored: `flex-direction: row-reverse`, and the border moves to the left side.

**Drag a pin out of the pot (`attachPinDrag(pin,p)`, attached when the pin is created):**
- On pointerdown, call `stopPropagation` and use pointer capture.
- After the pointer moves 6px:
  - add `.lifting` to the pin (opacity .25)
  - call `setGhost(p, w*1.25, h*1.25)`
  - add the classes `on` and `from-pot`
- On every pointermove, compare against `!overForge`. When the pointer is outside the pan, toggle `#ghost.leaving` and `#catcher.releasing` (the pan fades to opacity .55).
- **Released outside the pan:**
  - strip the scale and rotate from the ghost transform and animate scale 1.035 → 1.08 → 0.6, fading out over 440ms
  - call `removeFromPot`, which also clears `.inpot` and `dataset.selected` on the canvas tile
  - call `panBurst(kind, {count:5})`
- **Released inside the pan:** hide the ghost and keep the ingredient.
- Set `pin._dragged` and clear it on the next tick, so the post-drag click doesn't call `inspectClue`.

**Test (t12):**
- Drag a pin 20 steps outward. `pot.length` should drop by 1, the removed id should be gone, and while the pointer was outside the ghost should have had the class `leaving`.
- A 15px wiggle inside the pan should keep the ingredient.
- The ghost should be hidden after release.
- `errs` should be empty.

## 4. Realistic Post-it, replacing the fold corner
A real Post-it is flat, glued along the top strip, and its bottom edge lifts slightly. A diagonal fold corner looks fake.
- Use `.sticky{clip-path:none}` with a tiny border-radius and the transform origin at the top.
- Tilt it with `rotateX` driven by `--lift`. **The value must be positive** (10 on hover, 5 while dragging) so the bottom edge comes toward the viewer. The negative values used at first curled it the wrong way.
- Add two soft shadows under the bottom corners, and remove the fold-corner element.
- Keep transforms off in the reduced-motion block.

## Verification (puppeteer)
- Load puppeteer from `require('/root/node_modules/puppeteer')`. A bare `require('puppeteer')` from /tmp fails.
- Check:
  1. 4 titles exist, and their rects are unchanged after panning the canvas.
  2. Double-clicking a tile adds `.expanded`, grows the size, shows the detail text, and leaves neighbour overlap small.
  3. Double-clicking again returns the tile to its original size.
  4. Clicking a pot pin expands the tile and no dialog opens.
  5. `errs` is empty.
  6. Rerun the doneness test so nothing regresses.

I couldn't view screenshots in this round, so tell the user which visuals weren't checked by eye: the Post-it curl, caption readability, title cards and the expanded card layout.
