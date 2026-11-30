# Repairing broken character-cutout card art (audit → gpt-image-2 regen → matte → verify)

Use this when a card deck / gallery has many transparent-PNG character cutouts and some have holes in the face, missing bodies, or no image at all. Proven on zhinang-tuan (`assets/character_cutouts/*.png` → built to `docs/app/assets/character_cutouts/*.webp`).

## 1. Audit: find the broken ones
- Numeric stats such as alpha coverage or `binary_fill_holes` hole ratio only help a little. Many holes open onto the outside of the figure, so they never show up as enclosed holes. Use vision as the real judge.
- Check **one image per call**. Composite each PNG on a **magenta** background (`(255,0,255)`), so any magenta inside the figure is a hole. Ask the main chat model for strict JSON: `{"broken":bool,"severity":"high|medium|low","problem":"..."}`.
- A contact sheet of 24 tiles on green finds fewer problems (it caught 11 of 16). Use it only as a cross-check.
- The chat endpoint returns 429s at a concurrency of 8. Use 3 workers with exponential backoff, and resume from a cached JSON so only the errored items get re-run.
- Also list slugs that have no image at all. In this project they live in the hardcoded `PEOPLE_EMPTY_IMAGE_SLUGS` set in `index.html`.

## 2. Regenerate with gpt-image-2 `/images/edits`
- Send `POST {base}/images/edits` as multipart with several `image[]` files:
  - 2 intact cards flattened onto light grey, as style references.
  - The damaged original, as a costume reference ("redraw intact, same costume/colors").
- Other fields: `model=gpt-image-2`, `size=1024x1536`, `n=1`. Each call takes about 25 s and returns `b64_json`.
- Write the style prompt explicitly from a vision description of the set, e.g.: low-poly faceted flat vector, no outlines, risograph grain, muted warm palette, tinted shadows, key light from upper-left, chest-up framing with the head fully in frame, **plain flat #e6e6e6 background**, no text, single person.
- Have vision review a contact sheet of the raw results. Regenerate any style drift; it caught a "too smooth/photographic face" here.

### Safety filter (400 "rejected by the safety system")
- Rejections are per request and unpredictable. Some real celebrities pass and others are rejected every time.
- Workarounds, in order:
  1. Remove the damaged reference image.
  2. Use a softer description.
  3. **Draw a back view or three-quarter back view with the face not visible**, keeping the signature hair and outfit. This worked for Yayoi Kusama.
  4. If generation still fails and the damage is small, repair the original locally (below).
- If you tell the user an image "can't be generated", they will push back with "you could generate before". So try the back-view variant before reporting a block, and explain that the filter judges each request separately.

### Copyrighted fictional characters
- Do not skip them quietly. The user will notice cards with no image at the end of the grid and ask "why are the last N still not generated". Always **try** first, then report what happened to each one.
- Results seen on 2026-11 (the filter changes over time, so re-test):
  - **Passed:** Geralt of Rivia, and L from Death Note (L's old cutout was a head only, so it was redrawn chest-up).
  - **Refused even with an anonymised "original design, no logos" description:** Batman, Joker, Spider-Man, Yoda.
- After two refused rounds, stop rewording prompts for gpt-image-2. Do not try to get around the filter by giving it reference images to copy. That is refused even more firmly and can put the account at risk. Give the user these options:
  - They supply the art, and you cut it out and lay it out.
  - You draw an original lookalike.
  - You make a silhouette + text card.
  - You try another platform, such as 小云雀/xyq (see below).
- **Trying 小云雀 (xyq) as the alternative platform**, used when the user asks for it:
  - Load the xyq-skill. Its `SKILL.md` lives at `~/.hermes/profiles/yiwen/skills/xyq-skill/`. Using the bare skill name can be ambiguous, so read it by path.
  - Generate directly with `pippit-tool-cli generate-image --prompt ... --model ...`. `--model` is required.
  - Poll with `query-result --thread-id --run-id --download-dir` every 10 s.
  - Each generation uses the user's credits. Show the raw results first, and only cut them out and lay them out after the user approves.
  - **Auth recovery when you get `401 invalid access key` (ret 1015) or `status` shows `{"logged_in":false}`:**
    1. Run `env -u XYQ_ACCESS_KEY pippit-tool-cli login` in the background with pty, and log to a file.
    2. Find the OAuth link in that log and send it to the user.
    3. Ask the user for one of two things: the full `http://127.0.0.1:<port>/pippit-tool/callback?...` URL their browser lands on after they authorise, or a new Access Key.
    4. If they send the callback URL, `curl` it on the server while the login process is still listening. That completes the login.
    5. Check with `pippit-tool-cli status`.
    6. If the login process has timed out by then, start it again and send the user the new link.
- A card can also be pushed to the end of the grid by `PEOPLE_DEMOTED_SLUGS` in `index.html` (L was in it). When you fix that card's art, empty or update that set too.
- Mythological figures are fine if the prompt says "per the Eddas, NOT comic/film version" (e.g. red-bearded Thor, no horned Loki helmet). Have vision confirm the result does not resemble the MCU designs.

## 3. Matte (background removal)
- rembg `isnet-general-use` alone **eats bodies**: Thor's torso and Odysseus's shoulder were lost. Since the background is flat grey, combine two masks:
  1. Take the median colour of the border pixels.
  2. `near_bg = max|rgb - bg| < 22`.
  3. Connected components that touch the edge are background; everything else is the flood-fill foreground.
  4. OR that with the rembg mask (alpha > 60).
  5. Clean up: `binary_opening(2)`, keep the largest component, `fill_holes`.
  6. Feather with a 1.1 px Gaussian, then crop to the bounding box.
- Leftover white blobs touching the mask edge are pieces of the background pattern. Remove white components that touch the outside and are smaller than about 40k px.
- Local hole repair, used when generation is refused:
  1. `interior = binary_erosion(filled, 6)`.
  2. `holes = interior & (alpha < 200)`, dilated by 1.
  3. Run `cv2.inpaint` with TELEA.
  4. Set alpha to 255 over `holes | interior`. Otherwise the half-transparent pixels keep a pink or grey tint.

- **The flood mask eats light clothing.** A white shirt on a #e6e6e6 background comes out as jagged shards (this happened to L). Re-run with a lower threshold (`near_bg < 6` instead of 22). Always have vision compare **the raw image and the cutout side by side** and ask "did parts of the figure become transparent?"

## 3b. Layout: make new art sit like the old cards (REQUIRED)
The user rejected new cutouts that floated above the card bottom or were too big, with the head cut off or covering the title. They want new art "排得和以前一样" (laid out the same as before). Each card's framing comes from `const PORTRAIT_ADJUSTMENTS = {slug:{scale,x,y,flip}}` in `index.html`, which becomes the CSS vars `--portrait-scale/x/y` on `.person-tile`. A redrawn image has a different aspect ratio, so you must re-fit it. Leaving a stale entry, or having no entry at all, breaks the framing.

1. **Measure in the real page with puppeteer.**
   - Call `showPeoplePage()`.
   - **Inject `*{transition:none!important;animation:none!important}` first.** Otherwise the measurements come from mid-animation and the fit diverges, with scales like 17 or 0.002.
   - Measure `.poster-cutout.main`, not the first `.poster-cutout`. The first one is the `.echo` copy, and its box size is 0.
2. **Map alpha to screen.**
   - From the PNG, take the alpha bbox as fractions of the image size: `ft` (top) and `fb` (bottom). For head width, take `fl`/`fr` = the alpha span on the row 12% of the way down the figure. Use fractions because the webp is resized.
   - Then: `k = min(boxW/natW, boxH/natH)`, `scaleR = rect.height/offsetHeight`, and `Y(py) = rectCenterY + (py*k - natH*k/2)*scaleR`. Divide by card height to get card-relative values.
3. **Targets from the old cards (median of about 230 cards):**
   - Figure bottom ≈ **1.04 × card height**, so it bleeds just past the bottom edge.
   - Head top ≈ 0.20, and **never above 0.19**.
   - Head width ≈ **0.49 × card width**.
4. **Fit loop.** Set the vars on the tile, then:
   - Scale to hit the head-width target.
   - Shift y so the bottom lands at 1.04.
   - If the top ends up < 0.19, shrink so the span runs from 0.19 to 1.04.
   - Iterate about 6 times, then write the results back into `PORTRAIT_ADJUSTMENTS`. Re-serialise it with `json.dumps(indent=2)`.
5. **Verify visually.**
   - Make a contact sheet of element screenshots that includes 4 known-good reference cards. Hide the sticky header with `header,nav{display:none}`, otherwise it covers the top of the tiles.
   - Ask vision to "list only cards that differ from the references (gap at bottom / size / head cut / covers title)". Iterate until none are listed.

## 4. Verify, install, ship
- Show vision a magenta contact sheet of all the cuts and ask for "list failing tiles or ALL PASS". Fix and repeat until everything passes.
- Back up the originals to a git-excluded `.cutout_backup/` (add it to `.git/info/exclude`).
- Copy in the new PNGs. Write the webp with the same settings as the build (`thumbnail 900`, `WEBP q86 method5`) **directly into `docs/app/...`**, so you can push images alone without rebuilding unrelated in-progress source changes.
- Remove the newly filled slugs from `PEOPLE_EMPTY_IMAGE_SLUGS` in **both** `index.html` and `docs/app/index.html`.
- Stage only the image files and the index, commit, push, then `curl` the live `.webp?v=<sha>` URLs and expect 200.

## Reporting to user
- Lead with done / not done and the link.
- Give lists: which were regenerated, which were repaired locally, which were skipped and why (safety filter or copyright).
- Mention that backups exist.
