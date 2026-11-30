# v11: crystal-glass corner titles + tinted zone backgrounds (ported from the approved mockup board)

Context: the user re-sent mockup A (a full home-view board generated with gpt-image-2) and said: "你没有按你设计的那个玻璃效果来…晶莹剔透…不同分类后面的小纹理、小颜色也比现在的好". v9 had only borrowed the *position* of the titles from that mockup. The lesson: **once the user approves a mockup, port every visible element in it** (glass recipe, glyph style, zone tint, texture, tile rims). Don't port just the layout.

## Titles (still pinned to the 4 screen corners)
- DOM: `zt-glyph` + `zt-text > strong(中文名) + .zt-row(.zt-en + .zt-count "锅中 N")`. The guiding question moves into `el.title` (a tooltip), to match the mockup's two-line capsule.
- Glass that reads "晶莹剔透" rather than milky:
  - `linear-gradient(160deg, rgba(255,255,255,.78), .38 at 48%, .56)`
  - `backdrop-filter: blur(14px) saturate(1.6) brightness(1.04)`
  - `1px solid rgba(255,255,255,.9)` border, `border-radius: 28px`
  - Shadows: `inset 0 1.5px 0 #fff`, `inset 0 -2px 6px rgba(255,255,255,.55)`, a faint zone-colour ring (`color-mix(var(--zc) 10%)`), and a zone-tinted drop shadow (`0 14px 34px color-mix(var(--zc) 16%, …)`).
  - A top specular highlight: `::after` covering the top 42%, white→transparent.
- Glyph = a glossy 3D "gem" in the item's shape, about 40px:
  - Circle: radial gradient with a white hotspot at 34% 28%.
  - Capsule: 46×22, vertical gradient.
  - Octagon: clip-path.
  - Challenge: an orange **bookmark** (`polygon(0 0,100% 0,100% 100%,50% 78%,0 100%)`).
- Typography: Chinese name at 23px/700 with .06em tracking. English tag in Space Grotesk at 10.5px with .14em tracking, in the zone colour. The count is a solid zone-colour pill.

## Zone backgrounds (SVG territories)
- Each zone uses two stacked paths with the same `d`:
  - `territory-region`, filled with a `radialGradient` (`gradientUnits=userSpaceOnUse cx=0 cy=0 r=1700`): light near the pan, deeper tint toward the outer corner.
  - `territory-texture`, filled with the pattern.
- **Pitfall:** the path-update code used `querySelector('[data-kind=x]')`, which only updates the first match. Switch it to `querySelectorAll('path[data-kind=x]')` and set `d` and `transform` on each.
- Textures (subtle; opacity .2–.34):

| Zone | Texture |
|---|---|
| space | Sparse 0.9px dots on a 30px grid, plus a clipped `<g class=orbits clip-path=url(#clip-space)>` of about 18 concentric circles (every third one thicker) and 4 small "planet" dots, like the mockup's orbit lines |
| scene | Long gentle horizontal waves (pattern 260×24) |
| earth | Denser 1.3px dot grid (16px) |
| challenge | Long waves rotated −12° |

## Tiles (matching the board)
- Circle and capsule: `box-shadow: 0 0 0 3px rgba(255,255,255,.92)` (white rim) plus a zone-coloured soft drop shadow.
- Octagon: a white rim made from two `drop-shadow(0 0 1.5px #fff)` filters (clip-path kills box-shadow), plus a green drop shadow.
- Challenge banner: a warm gradient outline (`#f0c9b2→#dca587`) with a cream inner face.
- All of these are scoped with `:not(.expanded)` so the v10 lookbook card stays untouched.

## Verify
- Run t13 (expand all 4 kinds; expect `errs []`) and t14 (fraction of each title covered: 0.06–0.21 after the restyle), on localhost and on the live site.
- The agent can't see the rendering, so ask the user to compare it with the mockup by eye.

---

# v12–v14: what came after (user + another session iterated in parallel)

The user (from their Mac, plus another agent session) reworked the background themselves. They pushed `reference-finish.css` (loaded after forge.css) and rewrote the SVG defs in app.js:
- Soft feathered radial "washes" (`wash-blue/purple/green/orange`, stop-opacity fading to 0).
- Dotted orbit ellipses for blue and purple.
- A masked `precision-cross` pattern for green.
- About 38 stacked contour paths for orange.

The territory paths are now `fill:none`. The user said the background "感觉改得还可以了" and asked for three things.

## User feedback → fix

| Feedback | Fix |
|---|---|
| Colours a bit stronger, but keep the gradients and textures fine and delicate (细腻精致) | Multiply the wash `stop-opacity` by about 1.32 (cap .6). Raise the orbit and contour line opacity by about 0.08–0.1. **Do not** thicken strokes or change density. |
| Titles still look blurry, not clear (还是太模糊，没有晶莹剔透) | Remove almost all of the blur (see the pitfall below). |
| Titles too big | Chinese name 23→17px, glyph 40→29px, padding 7/17/7/11, `min-width:0`, English tag 9px |

## Pitfall: a JS refraction layer can override the CSS blur

`assets/glass-refraction.js` treats any element with `[data-refract]` as glass. It writes an inline `backdrop-filter: url(#filter) blur(Npx) saturate(170%)` to the element, where N comes from `data-refract-blur`. Inline styles beat stylesheet rules that lack `!important`, so lowering the CSS blur alone may change nothing. Check:
- `grep -n refract app.js` to find where the attributes are set. The zone titles get them in `buildZoneTitles`.
- The JS value: lower `data-refract-blur` to about `0.6`.
- The CSS value: also set it with `!important`.

## Recipe for glass that reads "crystal clear" (v14)

The look comes from sharp edges and highlights. A clear background and a crisp rim read as glass; a milky white fill reads as frosted. The recipe:
- `backdrop-filter: blur(.6px) saturate(140%) brightness(1.06)`
- Fill almost transparent: `linear-gradient(155deg, #ffffff5c, #ffffff0f 42%, #ffffff05 60%, #ffffff40)`
- `1px solid #ffffffe6` border
- Inset shadows:
  - `inset 0 1.5px 0 #fff`
  - `inset 0 -1px 1px #ffffffb0`
  - `inset 0 0 0 .5px` in the zone colour at 30%
  - `inset 0 -10px 16px -10px` in the zone colour at 22% (a bottom caustic)
- A small zone-tinted drop shadow
- `::before`: a 2px gradient rim that is bright at the top-left and bottom-right and transparent in the middle
- `::after`: a pill-shaped highlight over the top 42% that fades from white to transparent. Do **not** use a full white inner face.
- Keep the text readable with a `text-shadow: 0 0 6px #fff` halo instead of a fill.

## Pitfall: t13 clicked a tile that was already in the pot

`t13.js` picks the tile of each kind closest to the pot. If that tile has the `.inpot` class, double-clicking it does not expand it, so the test reports `"NOT"` even though the app is fine. First check whether the live baseline passes. Then add `&&!e.classList.contains('inpot')` to the candidate filter. Debug by calling `elementFromPoint` at the click point and checking whether it hits the same tile.
