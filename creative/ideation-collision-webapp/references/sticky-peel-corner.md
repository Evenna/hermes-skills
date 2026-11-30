# Realistic sticky note + mouse-driven peel corner (space-cook v20 → v22 → v48)

User ask: "写实的很好看的便利贴，右下角有个角，鼠标移到那里角自然翻起来，像要把它揭开" + "烤糊的便利贴太糊，和画面不搭".

## v20 was REJECTED, and why
The v20 approach (`clip-path` polygon corner cut + a CSS `.paper-fold` triangle with a 135deg gradient) was rejected: "折角不自然…左上角还有一阴影很奇怪…撕的时候不是那么规整…太假了". The causes:
- **Odd shadow up-left of the flap**: `filter:drop-shadow(calc(var(--c)*-.07) calc(var(--c)*-.07) …)` on the flap, with a negative offset, throws a shadow onto the paper toward the top-left. A real lifted corner casts its shadow **outside the paper, below and right**, never onto the note face.
- **A flat triangle with a straight crease** reads as a CSS chamfer, not as paper. Real paper ROLLS: the crease is curved, the flap is foreshortened, the edges bow, the tip twists, and the size is different on every note.

Lesson: for "写实/自然" physical paper, don't use polygon clip + gradient triangle. Draw the geometry per frame in SVG.

## v22 (shipped): per-note SVG peel drawn by JS
For each `.note-position > .sticky`, a MutationObserver injects an `<svg class="peel">` sibling at the same box, rotated by the same `--tilt` (copy `--tilt` onto the wrapper). For each frame, with peel size `c`:
- **Irregular per note**: `seed=hash(data-idea)`. Bottom cut `a=c*skew` and side cut `b=c*(2-skew)*.92`, with `skew∈[.78,1.28]`. The rest size is `7+seed*5` px, so every note sits slightly lifted at rest.
- **Curved crease**: a quadratic from `P1=(W-a,H)` to `P2=(W,H-b)`, with control point `Q = midpoint − normal*bow` (`bow=(.1..0.2)*L`) plus a small tangential offset.
- **Rolled flap**: reflect the corner across the crease, then foreshorten (`roll=.9−min(.28,c/size*.5)`) and add a small twist. The two flap edges are quadratic curves bowed slightly inward.
- **Note body**: `el.style.clipPath = path('M0 0H W V P2y Q … P1 H0Z')`. The crease is curved here too.
- **Flap fill**: a linearGradient along the crease→tip direction. It goes dark at the crease, then a bright highlight band, then the paper's back colour (paper bg mixed 45% toward cream). A thin white edge stroke at .55 sits on top.
- **Shadows are clipped to OUTSIDE the paper**. Use a clipPath with `evenodd` = big rect minus body path:
  - a cast shadow: the flap path, blurred and translated down-right, with blur and offset growing with `c`;
  - a gap gradient in the uncovered corner triangle (dark near the crease, fading toward the corner);
  - a soft shadow strip under the bottom edge.
- **Bend highlight**: a faint white band on the body just before the crease (clipped to the body), so the paper looks like it bends instead of snapping.
- **Spring**: in rAF, `v=v*.62+(target−cur)*.16`. That gives a small overshoot on lift and a soft settle back.
- **Pointer mapping**: un-rotate the pointer into the note's frame, then `u=1−dist(corner)/(size*.7)` with smoothstep. Target = `rest+8+ease*(size*.36−rest−8)`. Reset on leave, on pointerdown (capture), and while `.note-moving`. Gate on `e.pointerType==='mouse'`. With reduced motion, jump straight to the target.
- CSS: hide `.paper-fold` and `.sticky::after`, and remove the hover `rotateX` / box-shadow. Put the base shadow as `drop-shadow` on `.note-position`. Give `.note-position>.peel` `position:absolute;z-index:3;pointer-events:none;overflow:visible;transform:rotate(var(--tilt))`.
- Expose `window.__peel` (a Map from el to state) for tests.

> **Current implementation (later versions):** `journal.js` now builds the sheet as one in-note SVG. `paperSheet()` builds `svg.note-sheet` with `[data-sheet=body|fold|crease|shadow]` paths. `sheetGeometry(curl)` returns their `d` strings. `bindPaperCurl(el)` runs a spring (omega 11) that redraws every `[data-sheet]` path. The target is 14 at rest, `16+near*70` on mouse hover, and 54 on `:focus-within`.

## Toasted (not charred) burnt note
Keep the colour warm (`--paper:#efdcb9`, photo `sepia(.28)`) and never let it go dark brown.

### v48 bug: brown square under the curled corner
The toasted tint used to be a `.char-layer` span: a rectangle with `inset:0` and radial gradients concentrated at the bottom-right. The sheet's curl only reshapes SVG paths, so when the corner curled away, the rectangle stayed square. Its brown bottom-right corner showed through where the paper had lifted. The user's report: "角翻上去的时候，下面怎么还有棕色的那块".

The fix is to make the tint part of the paper itself:

```js
function paperSheet(index, done='') {
  // tone = <radialGradient id="${id}-t1" cx="1" cy="1" r=".55">…#b0743c .2→0…</radialGradient> (+t2 at 0,0; t3 at 1,0)
  // raw: white glints at (.78,.3) and (.22,.8)
  // after the grain body path:
  //   ${toneFill.map(n=>`<path data-sheet="body" d="${shape.body}" fill="url(#${id}-t${n})"/>`).join('')}
}
// call site: ${paperSheet(index, done)}
```

Add this CSS:

```css
.sticky.done-burnt .char-layer,.sticky.done-raw .char-layer{background:none!important;box-shadow:none!important}
```

Keep the span itself, because its `::after` draws the cook smoke.

**General rule:** anything drawn on a deformable or curling shape (tints, stains, highlights, "saved" marks) must use the same geometry as the shape, either as an extra `data-sheet` path or by being clipped to it. It must never be a separate rectangular overlay.

### Verifying the fix (`/tmp/sc/burn.t.js`)
1. Commit a burnt round with `Journal.commitRound(ideas, clues, 'local', {doneness:'burnt'})`, then open `#round=<id>`.
2. Focus a button inside `.sticky.done-burnt`. This forces curl 54, a much bigger curl than a mouse-hover in headless gives.
3. Take a clip screenshot of the note.
4. Run `git stash` and repeat steps 1–3 on the old build, then compare the pixels along the bottom-right diagonal.

In the old build the area under the lifted corner read `(210,179,139)`. In the new build it read `(230,212,177)`, which is paper and shadow only.

## Test (/tmp/sc/peel.js)
1. Click `#cookBtn`, then wait for `.sticky`. The backend is variable, so poll for up to about 90s rather than 40s.
2. Move the pointer outside the note, then onto it, then near the bottom-right corner.
3. Read the flap path `d`, and check that the paths are being redrawn.

The assistant can't view screenshots here, so the naturalness can't be verified automatically. Ask the user to check it, and offer concrete knobs: 翘高/卷度/影子深浅/平时翘不翘.
