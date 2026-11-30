# Lookbook opened card (v10, accepted)

This is the opened-card design that was accepted after the rejected glass versions (v7/v8) and three mockup rounds. Brief: simple, premium, fashionable, with the material photo as the hero. It combines mockup #1 (lookbook split) with mockup #4 (huge editorial number).

## JS changes (app.js)
- **`detailHTML(it)`** returns `<span class="tile-detail lb">` with these children, in order:
  1. `.td-kicker`: `.td-glyph`, the zone name, and the English tag in `<em>`
  2. `.td-no`: the ID split on `-`, joined by `<i>—</i>`
  3. `.td-title`
  4. `.td-meta`
  5. `.td-rule`
  6. `.td-field` rows
  7. `.td-tags`
  8. `.td-related`: each `.td-rel[data-k]` contains `<b>` (a colour dot) and `<u>` (✓ or ＋). The click handler updates `u.textContent`.
  9. `.td-actions`
  10. `.td-credit`
- **`fitExpanded`** uses one layout for every kind:
  - Wide layout: `W = 720` (640 for challenge). `IW = W*.46` (`.36` for challenge). `t = measure(W-IW-2*30)`. `H = max(400|320, t+60)`. The image box is `{w:IW, h:H}`. The text box sits at `IW+30`, vertically centred.
  - If the viewport is narrower than 720/s, add the `.stack` class: `W = 340`, the image is on top (`h = 210`, or 130 for challenge), and the text is below it.
  - The `expanded.img` dimensions feed `--width` and `--height`, so the CSS sizes `.material-image` to the left panel only.
- Remove the `.td-glass` injection.

## CSS (append at the end, with `!important` to beat the v5, v7 and v8 layers)
- `.tile.expanded::before` creates the card plate: `#fbfaf7`, radius 4, inset hairline.
- Remove `::after` on the card.
- `.material-image`: `inset:0 auto auto 0; width:var(--width); height:var(--height); clip-path:none`.
- Keyframes `lb-img` (clip-path round 50% → 0) and `lb-zoom` (img scale 1.18 → 1.04).
- Shape seal: `.material-image::after` is a 22px cream shape at the bottom-left (circle, octagon clip-path, or 30×14 pill). It is skipped for challenge.
- Challenge: `.challenge-face` becomes the left panel, filled with `color-mix(--kc 10%, #f6f1ec)`. Lay it out as a column in serif. Rotate the `↔` by 90°.
- Text and buttons:
  - `.td-no`: `300 54px/.9 Space Grotesk`
  - Title: Noto Serif SC, 22px, weight 600
  - `.td-field`: grid with columns `78px 1fr` and a bottom hairline
  - `.td-add`: square black button whose hover inverts to transparent
- Stagger the children with `lb-rise`, using delays .2s / .24s / .3s.
- Wrap every animation in a `prefers-reduced-motion` guard.

## Verify
- Run `t13.js`. For each of the 4 kinds, check that `rightGap` and `bottomGap` are about 27 (the padding), `potClear` is greater than 40, `potShift` returns to 0 after collapse, and `errs []`.
- Then poll the live `forge.css` for the `v10: lookbook` marker.

## Not done yet (offered as a follow-up)
- Mockup #4's "product breaking out of the frame" effect. It needs transparent cutouts of every material image, and none of the assets have alpha yet.
