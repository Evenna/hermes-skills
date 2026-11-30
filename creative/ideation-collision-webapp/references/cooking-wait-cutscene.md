# Cook wait: fast LLM pipeline + "real animation" cutscene (space-cook v21→v22)

## User bar
- Total wait about 20s, hard cap 40s. Was 1–2 min, which was unacceptable.
- While waiting, play a polished, looping cooking cutscene. Surrounding materials fade, the pan is centered.
- v21 hand-drawn SVG spatula, CSS flame divs and emoji step labels were rejected: "太丑太粗糙，要像真正的动画一样精美".
  - Fix: generate the props with gpt-image-2, matching the pan's render style, and use real steam textures.
  - Hand-drawn SVG/CSS props next to a photoreal pan PNG always read as cheap.

## Speed (DeepSeek through a Cloudflare Worker)
- The slowness came from deep thinking being on by default (effort=high). Turning it off took a short prompt from 14s to 3s.
- Pipeline: 1 planning call (fusion / collision points, plus a rule that the 4 ideas must each do different things), then 4 idea calls in parallel.
  - Measured: 1 card 9.5s, 4 cards 9.7s, 12 cards 13.9s. A single big call took 18.6s.
- Keep the diversity requirement in the planning step. Without it the parallel ideas converge on one motif.

## Cutscene architecture (`cook-show.js` / `cook-show.css`, `window.CookShow`)
- `enter()` runs on the Cook click.
  - Fade siblings: `#app>*:not(#stage):not(.cook-show-ui):not(.cs-veil)` → opacity .16, blur 4px, desaturated, pointer-events none.
  - Add a dark `.cs-veil`: radial gradient centred at `--cx/--cy`, plus a flickering warm `::after` glow (screen blend).
  - Centre and scale the stage with `stage.style.translate` and `scale` (individual transform props, so the existing `transform:translate(-50%,-50%)` stays intact).
- `start()` runs after the existing toss. It loops toss → stir, sometimes adds seasoning, and continuously spawns steam puffs (every 380–760ms), card names rising like smoke, and spark bursts.
- `stop()` cancels the WAAPI animations, removes particles and fades out the steam.
- After `stop()`: `showVerdict` → 650ms → `exit()`. Also call `exit()` in `finally`.
- The bottom caption has numbered steps (01–05, no emoji), a `火候 Ns` timer and a thin glowing progress bar (`1-exp(-s/9)`, capped at 94%).

## Generated FX assets (Venus gateway, gpt-image-2, about 80–95s each, 4 in parallel)
1. Ask the vision model to describe the existing pan's style in about 80 words. Reuse that text as the style prefix for the props.
2. Props (spatula) go on a flat `#FF00FF` background.
   - Key out with `alpha = 1 - clip(((r+b)/2 - g - 60)/80)`, then despill (clamp r and b toward g).
   - Keep the largest connected component, dilate it 3px, crop to `getbbox`, and save as webp at 700px.
3. Steam goes on pure black, 1024x1536.
   - Alpha = luminance: `alpha = clip((L-10)*1.25)`, rgb = white.
   - Crop, then save as webp at about 640x900.
4. Gas flame ring goes on pure black.
   - `alpha = max(rgb)*1.15`, then un-premultiply the rgb.
   - Check the alpha profile by radius: the ring sat at r≈0.8. Size the container about 142% of the pan so the flames show beyond the rim.
   - Two copies of the image, `mix-blend-mode:screen`, animated in opposite directions (scale and rotate).
5. Steam puffs are `<img>` elements animated with WAAPI.
   - Rise, widen and fade over 3.2–5s. Randomly flip on X (scaleX -1) so the two textures look like many.
6. Spatula: `transform-origin` at the handle end (95% 2%). Stir keyframes rotate and translate around the wrist, and the cards get flipped up mid-stir.

## Verification without eyes
- Puppeteer: override `backendCook` with an 8s fake (`backendCook=async()=>{await sleep(8000);return {ideas:[...]}}`).
  - This works because top-level function declarations are global bindings.
  - Assert that `journal-open` appears, no `.cs-steam/.cs-spark/.cs-word` are left, veil opacity is 0, `stage.style.translate` is empty and there are no pageerrors.
- Sample the DOM rects of the stage, flame, spatula and UI at 1.5, 4, 6.5 and 9s. The spatula opacity should be 1 once `cs-live` is set. Also count the steam elements.
- If you can't view the screenshots, say so and ask the user to screenshot problems.
