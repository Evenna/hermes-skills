# gpt-image-2 for web loading/transition animations: storyboard first, then assets

Use this when the user says a code-built web animation (loading screen, cooking/processing
transition) is "丑 / 粗糙", and wants it "像动画一样精美". Case: space-cook Cooking transition, 2026-11.

## User preferences learned (this user, encode in every round)
- **Storyboard before code.** When the animation gets rejected, do not keep iterating CSS blindly. First generate keyframe storyboards with gpt-image-2 and get the direction approved, then code it.
- **Style must match the page, and the user's existing asset stays unchanged.** The user rejected both extremes:
  - v1 photoreal: induction stove, real gas flame, the 3D pan tilting to toss food. Rejected as too realistic, and "代码根本没法实现颠勺".
  - v2 flat vector line art: rejected as too flat.
  - v3 direction: soft semi-real "premium soft illustration" (Apple/Airbnb/Headspace). Use the page's ORIGINAL pan image exactly, with soft gradients, glows and airbrushed blurred steam. Heat is only a warm radial halo plus soft gradient flame tongues. No stove hardware. Keep the light page background, not a dark stage.
- **Every frame must be code-implementable.** Allowed motion: translate, rotate, scale, opacity, blur, gradients, SVG stroke-dashoffset, particles. Fixed asset (pan) never tilts, flips, or changes perspective, only scales, nudges, or wobbles a few degrees in 2D. Things like 3D wok tossing are out.
- On the storyboard page, put a "代码怎么做" line under each frame. It proves feasibility and is the spec for the build.
- Dark "spotlight" stage was my choice in v22; it conflicts with a minimal cream site. Ask, or default to the light background.

## Storyboard generation recipe
- Use `POST {base}/images/edits` with gpt-image-2, `size=1536x1024`, `quality=high`, `n=1`.
- Pass these as `image[]`:
  1. A puppeteer screenshot of the live page (1536×1024).
  2. The fixed asset PNG (e.g. `assets/pan.png`).
- Write a shared BASE prompt containing:
  - "storyboard keyframe for a web loading animation built in code (list allowed ops)"
  - "Image 2 is THE pan: use EXACTLY as is … only scale/wobble"
  - the STYLE line
  - explicit NO-list: no stove, no photo fire, no 3D perspective, no dark background
  - the palette
  - "Chinese text only where specified"
- Add one paragraph per frame, e.g. 热锅 / 下料 / 翻炒 / 冒气 / 出锅, plus one 3×2 overview sheet with timing notes (0s, 0.6s, 循环…, 结束).
- Run 6 in parallel with ThreadPoolExecutor. Each takes ~80–90s; all succeeded.
- Publish:
  - Save JPGs to `repo/storyboard/vN/` plus an index.html with captions, then push to Pages.
  - Send 3 key frames to Discord DM via send_message (ASCII filenames).
  - Keep every version folder (v1/v2/v3) so the user can compare.
- If no vision tool is available, say plainly that the frames were not visually checked. Describe the prompt intent, not claimed image content.

## Generating matching animation assets (sprites)
- **Describe the existing asset first.** Send it on a magenta background to `/chat/completions` vision to get an 80-word style description. Reuse that text in the asset prompts so props match.
- **Solid objects** (spatula etc.):
  - Prompt "isolated on flat solid pure magenta #FF00FF background, no shadow".
  - Key out: alpha = 1 − clip(((r+b)/2 − g − 60)/80).
  - Despill: clamp r, b toward g.
  - Keep the largest connected component, crop to bbox, save webp ≤700px.
- **Steam / flame**:
  - Prompt "isolated on pure black background".
  - Steam: alpha = clip((L − 10)·1.25), rgb = white.
  - Flame: alpha = max(rgb)·1.15; rgb = rgb/alpha.
  - Use with `mix-blend-mode:screen` for flame.
- Check radial alpha profile with numpy to place ring-shaped sprites. Example: the flame ring's alpha sat at r = 0.7–0.9, so its width must exceed the pan's.

## Testing without the real backend
- If the local LLM backend is unreachable, monkey-patch the fetch function in puppeteer to simulate an 8s result:
  `backendCook = async () => { await sleep(8000); return {ideas:[...]} }`
- Then assert the following, all in one script:
  - end state: `journal-open`
  - 0 leftover `.cs-steam` / `.cs-spark`
  - veil opacity 0
  - stage translate reset
  - no pageerror
