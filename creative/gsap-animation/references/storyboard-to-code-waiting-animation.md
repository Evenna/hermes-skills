# Storyboard-first → code: polished "waiting / processing" transition animation

Source: space-cook "Cooking" interlude (LLM call takes 10–15s; animation loops while waiting). 
Files: /root/space-cook/cook-show.{css,js} (window.CookShow = {enter,start,stop,exit}), storyboards in storyboard/v1..v3/.

## Workflow that converged (user preference)
1. User said code-only v1 "太丑" → do NOT iterate blindly in code. Generate a **storyboard first** (gpt-image-2, 6 frames incl. one overview grid, use a page screenshot + the real asset e.g. pan.png as reference images), publish as a Pages gallery (`storyboard/vN/index.html`), send 3 key frames.
2. Expect 2–3 rounds of style alignment. This user's ladder: v1 photoreal cinematic (rejected: 写实灶台/3D颠勺代码做不了) → v2 flat vector (rejected: 太扁平) → v3 **"original asset + soft semi-realistic"** (accepted). Default to the middle ground from the start next time.
3. Every storyboard frame must carry a **"代码实现" note** (which transform/opacity/gradient/particle makes it) — user explicitly requires "代码可以实现的". Never storyboard things needing 3D flips, camera moves, or physics on a fixed 2D asset.
4. Keep the existing page asset untouched (only 2D translate/scale/slight rotate); don't replace it with a generated version.
5. After approval ("做得丝滑一点"): implement, then report in plain language what each beat does + what I could NOT verify (no visual check, headless fps not representative).

## Beat structure (loopable)
enter (bg fades/blurs, hero element centers+scales) → intro beats once (heat, drop-in) → **loop [stir ⇄ steam ⇄ season] while `live`** → stop (pause loops, fade particles out from their *current* opacity, sparkle burst) → exit (reset all inline styles, remove particles).
Wire into app: `enter()` at click, `start()` after ~900ms, on result `await stop(); verdict; wait 650; exit()`, and `exit()` again in `finally`. Skip any legacy competing animation (`window.CookShow ? null : tossPan()`).

## Smoothness techniques (Web Animations API, no library)
- Animate **only transform/opacity** (filter blur only on short-lived text). `will-change` on particles.
- Centering the stage: use the individual CSS props `translate` / `scale` with a CSS transition (doesn't collide with element's own `transform` animations).
- Easing set: out `cubic-bezier(.22,.9,.24,1)`, inout `(.45,0,.55,1)`, in `(.5,0,.9,.4)`, steam rise `(.3,.55,.4,1)`.
- Drop with bounce: keyframes with per-keyframe `easing` (fall ease-in → land ease-out → −5px rebound → rest), staggered 70ms, `fill:'backwards'`.
- Orbit around center for items already positioned by `translate(x,y) rotate(a)`: prepend `rotate(sweep)` before the base transform. After finish, **commit the rotated position back into style.transform** (rotate x,y by sweep, add angle) and cancel animations — otherwise next loop snaps back to origin.
- Caption change = cross-fade (old: up+blur out 380ms; new: from below 520ms, 140ms delay), never textContent swap.
- Progress bar: `scaleX(min(.94, 1-exp(-t/9)))` (never reaches 100% until result), jump to 1 on stop.
- Heat ring: radial-gradient `closest-side` with transparent center so glow sits at the rim; breathing scale .97↔1.04 2.4s. Flame tongues: N divs `rotate(a) translateY(-R%)`, inner `<i>` teardrop gradient with scaleY flicker, randomized delay/duration.
- Steam on light background: puff = radial gradient white core → warm grey edge (pure white disappears on cream bg); grow .35→1.45 while rising, opacity peak ~28%.
- Particle helper: `el.animate(...).finished.then(remove, remove)`; keep all `setTimeout` ids in an array and clear on stop/exit.
- Respect `prefers-reduced-motion`.

## Polish-round feedback (v25→v26, accepted direction) — apply from the start next time
- **No explanatory text labels in the animation** ("撒盐" chips, "完美出锅" verdict pill) — user: "加了文字就AI味太重了". Actions speak; on result just sparkle → open results. Only keep the subtle step caption + progress bar under the pan.
- **Hide legacy decorations** that clash during the show (the page's SVG 3-wavy-line `.pan-steam` read as "black squiggles"): `body.cook-mode .pan-steam{display:none!important}`. Grep the page for old waiting-state FX before shipping.
- **Steam: more is better** once the look is right — spawn every 170–320ms, 50% chance of a second puff.
- **Floating keywords must not overlap/clutter the cards**: put each word *inside* its own big puff (`::before` blurred radial cream ellipse as backing + spawn a puff at the same spot), float higher (y≈−0.3W), alternate left/right, one every ~2.3s. **Differentiate typography** from in-pan card text: serif (Songti/Noto Serif SC) + warm orange + wide letter-spacing + tiny underline vs. the cards' sans.
- **Stir needs variety**: 4 pan moves randomly rotated, never the same twice in a row — swirl (orbit + commit), shake (pan left-right damped, cards lag with inertia), toss (pan dips then pushes up; 40–70% of cards jump: squash → rise scale 1.22 + drop-shadow → land → −7px rebound, commit dx/spin back to style with radius clamp so they stay in the pan), slide (pan draws small damped ellipse, cards follow with phase offset). Add an extra quick toss ~55% of loops.
- **Seasoning = mixed, silent**: each pinch randomly picks 2–3 of salt (white square) / pepper (dark blob) / chili flake (red gradient) / herb (green leaf `border-radius:0 100%`) / sesame (cream oval); groups staggered 750ms from different sides, particles rotate while falling. Return the duration so the loop awaits it.

## Verification (headless puppeteer)
Mock the backend (`window.SPACE_COOK_API='http://x'; backendCook=async()=>{await sleep(12000); return fake}`), sample at 0.5/1.6/3.5/6/9s: caption text, particle counts, heat opacity, pin transforms changing; wait for result state; assert 0 leftover particles and stage inline styles cleared; collect `pageerror`. rAF frame-time stats in headless (no GPU) are ~30fps and NOT representative — tell the user to judge smoothness on their machine.
Bump the cache-bust version on ALL asset links in index.html (other collaborators change the version string — re-grep before sed).
