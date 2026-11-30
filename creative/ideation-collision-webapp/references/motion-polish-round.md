# Motion polish round (Space Cook, 2026-11): six motion complaints, SHIPPED and verified

User feedback in their own words: "要很丝滑很灵动的 Cooking 动画 / 锅炒一炒", "便利贴卷角不自然不明显", "平底锅移动时卡住、素材跳来跳去闪来闪去，希望轻轻往外推、跟着走", "每个类别不一定只选一个", "拖进锅的动画要更高级", "分类区域的虚线不好看，换成不同背景纹理".
Live at evenna.github.io/space-cook (commit 7913c2f). There were zero page errors locally and live.

## 1. Cards jumping or flickering when the pan moves
- **Root cause:** the old code chose which side to push a card based on the pan's movement direction. When the direction reversed, the chosen side flipped and the card snapped across the pan.
- **Fix:** make the target offset a pure function of the card's position relative to the pan, then ease the displayed offset toward that target.
  ```js
  function softPush(d,R,k){if(d>=R*k)return 0;const t=1-d/(R*k);return R*t*t;}
  // supportOf = the card's half-extent toward the pan (round: hw; rect: |ux|*hw+|uy|*hh)
  // pushFromBowl: R=196s+support+18s, k=2.3
  // pushFromHandle: push away from the closest point on the segment (cx-135s,cy+150s)->(cx-240s,cy+260s)
  ```
- Separation between cards: recompute it fresh from the smooth targets each frame. Don't carry it over between frames, because that feedback causes oscillation.
- Easing: a time-based lerp toward the target (using `lastMotionTime`) that is fast when a card is pushed outward and slow when it returns. A small tilt can follow the velocity. Exact constants live in app.js; read them there rather than trusting numbers from memory.
- When you remove the old direction-based code, grep the whole file for leftover references (old state flags in the resize handler and the render loop). A dangling reference blacks out the canvas.
- Possible next step for the remaining small jitter: low-pass filter the push target itself, not just the displayed position.
- **Measured** with the same zigzag pan drag, before → after: frames with a jump over 8px went from 276 to 17, and the worst jump per frame went from 81px to 23px. The fix is a big improvement but not perfect.

## 2. Show every pot item (several per category)
- `potLayout(size)` places every item on **concentric rings** inside the pan's real pixel radius. Items shrink as the pan fills.
- Each item gets a stable small jitter from an FNV hash of its id (`hashUnit`), so the layout doesn't reshuffle on re-render.
- Verified with 13 items: each pin sat 32–58% of the pan radius from the centre, all inside the pan.

## 3. Drag-in animation
- The card flies in along an arc, sampled as WAAPI keyframes. It shrinks and rotates as it goes, then lands with a squash and rebound.
- When it lands, the pan sinks slightly and recovers. A ripple ring and sparks appear in the category colour, and the existing pins animate to their new ring slots instead of jumping.
- Sparks and ripples are children of `#catcher`, so it needs `overflow:visible`. Hide them under `prefers-reduced-motion`.

## 4. Cook "炒一炒" (about 2 s)
- The pan tosses 3 times, each higher than the last. Pins fly up with it and tumble, with sparks and steam on each toss. A glow follows, then `Journal.present` makes the notes fly out.
- **Spin must end on a multiple of 360°**, so the cards land at their original angle without snapping.
- Every keyframe must use the same transform function list, in the same order, so the browser interpolates between them correctly.

## 5. Sticky-note curl
- Keep the existing `--curl` var and its hover lift.
- `.paper-fold` uses a 315° gradient: `#c9b39a → #efe2cf → #fffaf2 → #f3e7d6 → #dccab3`, with `clip-path:polygon(0 0,100% 0,0 100%)` and `border-top-left-radius:40% 40%`. This makes the corner look like a curved paper underside instead of a flat triangle.
- `.sticky::after` is the shadow cast by the lifted corner, sized at `calc(var(--curl)*1.5)` with z-index 4. Set the gradient to `#0000 0 52%,#5a3f2638 63%,#5a3f2614 72%,#0000 84%` so the shadow falls outside the fold, not on top of it.

## 6. Region textures
- Remove the dashed stroke (`stroke-dasharray`) in forge.css.
- Add four SVG `<pattern>`s in the territory `<defs>`, each with its own base tint:

  | Pattern | Category | Motif | Base tint |
  |---|---|---|---|
  | `texture-space` | space | dots | #eef1f7 |
  | `texture-scene` | scene | 45° lines | #f6eff4 |
  | `texture-earth` | earth | small crosses | #eef4ec |
  | `texture-challenge` | challenge | waves | #f9efe7 |

- Ask the user whether the textures are too strong or too faint.

## Verification recipe (important pitfalls)
- **Don't measure jitter with tile `getBoundingClientRect`.** Tiles are virtualised and recycled as the camera pans, so keys swap and you get huge fake jumps. Sample the physics state directly. `cardMotion` is a top-level `const`, which is reachable from `page.evaluate` as a global lexical binding:
  `requestAnimationFrame` loop → `for(const [id,m] of cardMotion) o[id]=[m.x,m.y]`. Then compute the second difference per id and count frames over 8px.
- To pan the canvas, press the pointer on an empty point. Find one with `elementFromPoint` where the element is not inside `button,.topbar,.cookdock,.stage`, then do a zigzag drag of about 150 steps at 16ms each.
- To A/B against the old code: `git stash -q && node test.js; git stash pop -q`.
- To drag tiles into the pan, use real `page.mouse` down/move×15/up toward the `#catcher` centre. Check `.pin` count == `state.pot.length`.
- Wait for the live deploy with `curl app.js?x=$RANDOM | grep -c <newFunctionName>` in a loop, then rerun the same test against the live URL.
- If you can't view screenshots in this environment, say so to the user. Report the measured numbers, and ask them to eyeball curl, texture strength and animation speed. Don't claim visual quality you didn't see.
