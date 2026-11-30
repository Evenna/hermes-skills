# Zone background fields that fill whole quadrants (v34) + keeping them fast (v35)

## User complaint (verbatim gist)
"四个不同区域的背景颜色和纹理，要一直往上去延伸、往下去延伸。不是只有锅在中间那一块有颜色……带着小渐变，一直都在。你现在又把纹理给我变了——蓝色背景是点点在曲线上面，很优美的。"

Two separate failures:
1. **Field only painted near the centre.** The colour and texture were drawn inside a fixed box around the pan. Once the user panned or scrolled, the edges went blank.
2. **A texture the user had accepted got silently replaced.** In v32, the blue zone's "dots strung along orbit curves" became a plain dot grid, and the purple zone's fine curves became diagonal hatching. That happened as a side effect of the "textures instead of dashed outlines" work, and the user noticed.

## Rules
- Each colour field covers its **entire quadrant**, sized from the live world extent (`territoryExtent`). Regenerate it whenever the extent grows, so it is unbounded in every direction.
- Use a soft gradient: dense near the centre, fading outward, but with a **floor** so it never reaches zero. Use a `fade(dist, step, start, floor)` helper.
  - v34 values: blue `fade(i,30,.66,.42)`, purple `fade(i,30,.48,.32)`, orange contours `fade(|i|,60,.44,.30)`.
- Textures per zone:

  | Zone | Texture | Status |
  |---|---|---|
  | Blue (space) | Small round dots placed **along elegant orbit curves** (`stroke-dasharray="0 gap"` + round linecap on ellipses) | Never a grid |
  | Purple (scene) | Fine flowing curves | Never hatching |
  | Orange (challenge) | Contour lines extending outward | |
  | Green (earth) | Small crosses tiled across the quadrant | |

- **Before changing any background, diff the old implementation first** (`git show <old>~1:app.js`, search for `blueOrbits` / `purpleOrbits`). Carry over the pattern the user accepted. Only change what was asked.

## Implementation shape
`function fieldTextures(ex,ey)` builds one SVG `.territory-boundaries` covering `[-ex,ex]×[-ey,ey]`, with one quadrant per zone. It is called as `territoryExtent=stamp; fieldTextures(ex,ey);`. It replaced the old "hand-composed contour drawing" block that ran up to `world.appendChild(boundarySvg)`.

- Per-quadrant colour floor = `rect[data-q]` filled with a userSpaceOnUse radialGradient (r≈2600, opacity .30→.15), masked by two linear gradients so the quadrant edge near the axes feathers in.
- Orbit rings must keep their spacing growing geometrically (`rx+=max(42,rx*.075)`) and dot gap growing with radius (`min(26, 7*(rx/278)^.55)`). Otherwise outer rings carry huge numbers of dots.

## v35: the infinite field made the site lag ("网站有点卡")
v34 shipped with **~230 ms frames** while panning or zooming (about 4 fps; it was 16.7 ms before). The cause: the field SVG lives inside the transformed `world`. Chrome re-rasterises the whole vector layer every frame, and the blue dotted ellipses meant tens of thousands of dash dots per repaint. `will-change`, `translateZ(0)` and `contain:strict` did NOT help (76–108 ms).

**Fix that worked: bake the SVG into a bitmap once.**
```js
const fieldImg=document.createElement('img');fieldImg.className='territory-raster';fieldImg.alt='';fieldImg.decoding='async';
world.insertBefore(fieldImg,boundarySvg);let fieldUrl='';
function bakeFields(){
  const clone=boundarySvg.cloneNode(true);clone.removeAttribute('style');clone.removeAttribute('class');
  clone.setAttribute('xmlns','http://www.w3.org/2000/svg');
  const vb=boundarySvg.getAttribute('viewBox').split(' ').map(Number);clone.setAttribute('width',vb[2]);clone.setAttribute('height',vb[3]);
  const url=URL.createObjectURL(new Blob([clone.outerHTML],{type:'image/svg+xml'}));
  const prev=fieldUrl;fieldUrl=url;
  fieldImg.onload=()=>{boundarySvg.style.visibility='hidden';if(prev)URL.revokeObjectURL(prev);};
  fieldImg.src=url;
}
// in renderTerritories: only re-bake when the viewBox (extent) changes; position BOTH elements every frame
if(boundarySvg.getAttribute('viewBox')!==vb){boundarySvg.setAttribute('viewBox',vb);bakeFields();}
for(const el of [boundarySvg,fieldImg]){el.style.left=...;el.style.top=...;el.style.width=...;el.style.height=...;}
```
CSS: `.territory-raster{position:absolute;pointer-events:none;user-select:none;max-width:none}`.
Result: average 19 ms, p90 16.7 ms. A pixel diff between the baked image and the live SVG gave a mean difference of 0.65/255, so it looks the same. The only cost is one hitch when panning far enough to grow the extent.

Gradients, masks and patterns all live inside the cloned SVG, so the blob is self-contained. No external refs → no tainting issues.

## Perf diagnosis recipe (use after ANY background / decorative change)
1. Run `perf.js`. It installs an rAF frame-time logger, does a 60-step circular drag-pan plus 20 wheel ticks, then prints `{avg,p90,max,over33,svgNodes}`. A/B it against the old worktree on another port. A healthy result is avg ≈16.7 and over33 ≈0.
2. Run `perf2.js <url> mode1,mode2…` to bisect the cost by deleting one layer per run: `notex` removes all `.field-tex`, `noblue`/`nopurple`/`noorange` remove one zone, `nomask` drops the masks, `nofloor` drops the colour rects. The layer whose removal restores about 17 ms is the culprit. In v34 that was `noblue`, which brought frames from 230 to 21 ms.
3. Fix it with caching (bake) rather than deleting the texture. The user approved the look.

**Lesson:** every visual change that adds big SVG or vector content inside the camera-transformed world must get a frame-time check before shipping. Visual checks alone missed a 14× slowdown.

## Verification (no vision available)
Puppeteer script (`bg4.js`):
1. Scroll the wheel 3 times up and 3 times down.
2. On each step, hide the tiles and titles, then screenshot.
3. Log the SVG's bounding rect. It must always contain the viewport.

Then use PIL + numpy on each shot:
- **Corner colour means** (12×6 block grid): all four corners must be tinted, not page-white.
- **Local std** of about 1.4–6.3 shows the texture is present.

For a before/after comparison, run the old worktree on another port and compare the same numbers. Report the numbers, and ask the user to eyeball the density and dot size.
