# Silky pan drag: in, out, put back, miss (v16)

The user's complaint was: "拖进锅里没有动画，它就浮在那个锅上面 … 往锅里拖、从锅里拿出来，都要很流畅很丝滑".

## Root cause: the animation ran, but nothing was visible
A WAAPI trace showed `landIngredient` ran its full 780ms. The flight was invisible because it started at the release point, and the user usually drops right on top of the pin's slot. With `dist≈0`, the old arc had almost no lift, so the card simply appeared in place.

**Lesson:** before you "add" an animation, instrument the one that already exists. Wrap `Element.prototype.animate` and `remove` in puppeteer and log cancel, finish and remove times, plus the stack. Then check for a degenerate path, such as zero distance or a hidden ghost.

## What shipped
1. **Spring-follow ghost.** `G={pose,target,raf}`. `ghostSet(cx,cy,s,r,instant)` lerps position by k=.42 and scale/rotate by .22 in a rAF loop. `ghostStop()` cancels it. The ghost's real pose (`G.pose`) is the handoff point for every follow-up animation, so nothing jumps.
2. **Rim magnet.** `potPull(x,y)` returns `m = clamp((1.35R - dist)/(1.05R))`. The ghost is pulled `m²·.28` toward the pan centre. Its scale goes from 1.05 to 1.05−.17m, and it tilts toward the centre.
3. **Make room.** While the card hovers over the pan, each `.pin` gets a CSS `translate` (an individual property, so it doesn't fight the transform layout), pointing away from the pointer, up to 18px·m. A CSS `transition:translate .32s` smooths it. `stage.drag-over` warms the pan glow. Call `clearRoom()` on release.
4. **Landing.** It starts from the ghost pose (`origin.scale/rot`). There is always a toss: `lift = max(70, …)`. The path is a 5-keyframe arc with per-keyframe easing: rise and hang (.36), gravity fall with squash `scale(1.16,.8)` (.72), stretch rebound (.86), then settle. At 72% the effects fire: ripple, sparks, `stirPan()` (every other pin hops 9–16px outward with a twist, staggered by distance from the centre), and a pan wobble with 4 keyframes.
5. **Lift-out.** On the first move, put the ghost exactly on the pin's rect and angle (`scale = pin.offsetWidth/gw`). It then springs to the finger, with the scale and rotation blending by `out = dist/R`. Past `.98R`, call `pin.remove()` immediately (no fade-out duplicate) and `sendHome(p)`. `sendHome` starts from `ghost.style.transform`, not from a recomputed pose.
6. **Put back.** If the user releases inside the pan, the ghost animates back to the saved home rect with an overshoot ease (320ms), and the pin gets a small bounce.
7. **Miss.** A canvas drag released outside the pan makes the ghost glide back to the tile's rect in 380ms. The tile is hidden meanwhile, so it never just vanishes.
8. Everything is gated by `reduceMotion()`.

## v17: auto-drop near the pan (no release needed)
User after v16: "靠近锅不变小，贴在锅上不进去". The bar is that getting close is enough. No release.
- Shrink continuously as distance drops: the scale goes from 1.05 to about 0.75–0.83, and the ghost is pulled harder toward the centre.
- When the ghost touches the rim (about 1.0R), end the drag yourself while the button is still held. Call `addToPot` and run the landing from the current ghost pose. The pins make room straight away.
- Keep the whole approach-and-drop under about 0.5s.
- Test (`auto.js`): drag in 20 steps for each of the 4 kinds. Log the step where the item auto-dropped (12–15 of 20 was good) and the scale trajectory. Expect errs [].

## v18: an item in the pot is hidden on the canvas
User: "已经拖进锅里的东西，在画布上就应该消失". The pot and the canvas must never show the same item twice.
- Add `.tile.inpot{opacity:0;pointer-events:none;transition:opacity .22s}` and `.tile.inpot::after{display:none}`.
- Hide the default pot items on boot as well.
- When you take an item out, `sendHome` flies it back and then the tile shows again.
- The "下锅" button on an expanded card should also collapse the card (`setTimeout(()=>toggleExpand(node),60)`), because the tile is about to disappear.
- Test (`gone.js`): over the add and remove cycle the pot goes 7→8→7, and the count of visible `.tile.inpot` stays 0.

## Verification (`/tmp/sc/pot3.js` pattern)
- Drag in 24 steps toward the pan centre. Sample the ghost transform: it should shrink and be pulled in, `translate` should be set on all pins, and `drag-over` should be true.
- After `mouse.up`, poll every 110ms for the `.ingredient-flight` rect (y should go up, then down), the count of `pin.getAnimations()` (other pins stirring), and `#panRig.getAnimations()`.
- Take-out: `pot.some(id)===false`. Put-back: the pot count is unchanged. Miss: the ghost is on at 150ms and off at 550ms.
- Re-run t13/t12/t7 for regressions. Expect errs `[]` locally and on the live site.
