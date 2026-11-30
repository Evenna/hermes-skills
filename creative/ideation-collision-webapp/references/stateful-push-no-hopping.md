# Stateful push: cards that never hop when the pan sweeps past (v32)

## Symptom
User: "平底锅移动时素材卡在一个地方、跳来跳去闪来闪去" — wants cards gently pushed out and carried along.

## Root cause
A stateless push (recomputed from base position every frame) decides the push side from where the card's
BASE position is relative to the obstacle. When the pan centre crosses the card's base point, the side
flips → the card teleports to the opposite rim in one frame. Softening the falloff doesn't fix it.

## Fix (layoutVisible rewrite)
1. **Each card keeps its own displacement** `m={x,y}` in `cardMotion`. Start each frame at `base + m*relax`
   (relax = exp(-2.6·dt), slow return home).
2. **Hard obstacles push along obstacle→CURRENT position** (pushFromBowl/handle with k=0 = hard projection,
   hardDock ellipse, hardCard for the expanded card). Because direction comes from where the card is now,
   it slides around the rim and gets carried; it cannot teleport.
3. Optional `bowlBand`: soft cushion 46px outside the rim so neighbours lean before contact.
4. Neighbour separation: only for displaced cards, accumulate deltas into a Map then apply (order-independent),
   2 passes, separate along the shallower axis; re-run obstacles after.
5. Store `m = solved − base`.
6. **Corner titles are NOT stored**: apply `softTitles` after storing, display only, with a FIXED push
   direction (away from the screen edge the title sits on) and smooth-step magnitude. A stored/hard title
   projection on the nearest side caused 150px jumps when cards crossed a title's midline.
7. **Display spring layer**: critically damped spring (ω≈13) from the shown offset `m.dx/m.dy` toward the
   solved offset → any remaining discontinuity becomes a glide. Tilt reads from the spring velocity.
8. **Exclude in-pot tiles** (`inPot(kind,id)`): they are hidden (opacity 0) but were still being pushed and
   polluting both physics and measurements.
9. reduce-motion: relax instantly, spring off.

## Same-round companion changes (v32, user's motion wishlist)
- **Zone textures instead of dashed lines**: remove every `stroke-dasharray` orbit or path from the boundary SVG. Give each zone its own `<pattern>`:
  - space = dots
  - scene = diagonal lines
  - challenge = contour lines (already present)
  - earth = crosses

  Mask each pattern with a feathered radial-gradient ellipse so there are no hard edges. Check afterwards with `grep dasharray`.
- **More cards per category**: the burnt rule was raised from `n>=10 || per>=4` to `n>=16 || per>=6`, and the hint says each category can take more. The burnt test needs updating if it relied on the old thresholds.
- **Wok-toss cook** (cook-show.js): the pan pushes forward and flicks up, and the pins fly in WAAPI arcs with `rotateX`/`rotateY` before landing in new spots. Verify with puppeteer by sampling `getAnimations()` keyframes for `rotateX`.
- **Pancake plating**: each `.note-position` gets one entry animation, an arc out of the pan with a flip, followed by a small paper wobble.
- **Peel depth**: `target = hover ? 16 + near*70 : 14`. Verify by reading the fold path `d` at three pointer distances (out / mid / corner, which gave about 14 / 19 / 75).

## Measuring (do this before/after, A/B against old worktree on a 2nd port)
- Real mouse drag with `p.mouse.down/move` (synthetic dispatched events didn't pan).
- In-page rAF loop: collect tile centres, subtract the MEDIAN frame delta (= camera motion), count
  per-frame residual steps >12px. Filter to on-screen tiles, and separately to the central region
  (`hypot(x-720,y-450)<420`), because edge/title zones behave differently.
- Results this round: centre-region jumps 19 → 7; whole screen still ~180 (title corners) — not solved,
  reported honestly. Next step if asked: same stateful+spring treatment tuned for corner titles.
- Old-version worktree for A/B: `git worktree add /tmp/sc/old HEAD` before committing + `python3 -m http.server 8767` (background).
