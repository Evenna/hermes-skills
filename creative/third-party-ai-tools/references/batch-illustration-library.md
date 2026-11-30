# Batch "generic image library" for content-matched card art (gpt-image-2 via Venus)

Use this when a web app shows the same few images on every generated card or idea, for example a fixed 4-cell atlas picked by `index%4`. The user does not want a live image generated per request, because that is costly and slow.

The fix is to generate a small themed library once, then pick from it on the frontend in a few milliseconds.

## STEP 0 — match the style of the site's EXISTING imagery (user correction)
Before you write the STYLE prefix, look at the photos the site already shows: material and corpus cards (`assets/corpus/*.jpg`) and the old example images on the cards. **Match that style.**

For space-cook, those are realistic photos. The first library was flat illustration, and the user rejected it: "怎么全是插画风格呀？应该是写实风格，跟我的素材那种感觉差不多". All 23 images had to be regenerated.

- The memory note "偏平面忌3D写实" applies to **UI, characters and components**. It does **not** apply to content photos that sit next to existing realistic photos.
- If you are unsure, generate 2 samples in the candidate style and show them before running the batch.

Working **realistic STYLE prefix**:
- realistic editorial documentary photograph, 35mm lens, natural soft window light
- muted warm cinematic grade, gentle film grain, shallow depth of field
- near-future space-hotel interior: fabric panels, warm wood, matte metal, Earth in the window when relevant
- "premium travel magazine, not CGI, not illustration, not a render"
- no text, letters, numbers, logos, signage, watermark or UI
- square 1:1

Abstract subjects ("diagram", "geometric tokens") come out badly as photos. Rewrite them as physical scenes, for example a plant-wall life-support garden, or a cabin board with pegs.

## Sizing the library (user asked "最少多少张能覆盖")
1. Load the corpus with node. Use `new Function(src + 'return [A,B,...]')` on the data js files.
2. Regex-bucket every card into about 9 themes and count each theme. Report coverage, e.g. "9 themes cover 97%", and list the leftover IDs.
3. Offer two sizes:
   - **Recommended:** themes × 3 views, plus one image per carrier type.
   - **Minimal:** themes × 2 views, plus one per carrier.

   The user chose minimal: 9×2+5 = 23. Do not pitch 80–120 images.

**Expansion (v42, 23→62):** the user complained that a "共享餐桌" idea got the sleeping-bag photo. 23 images were too few, so the matcher fell through to unrelated scenes.
- Re-bucket the corpus with about 23 finer themes: meal, cook, grow, hyg, wear, eva, float, play, learn, family, social, safe, work, service…
- Give each theme its own image list `[key, regex, [imgs]]`. Add 4 neutral `gen-*` images (corridor, lounge, workbench, window silhouette) as the **only** fallback, so the matcher never falls back to a specific unrelated scene.
- Score title hits ×100, but only ×30 for broad themes (`ART_BROAD`: space, social, view, ops, work, food — 舱/一起/窗 appear everywhere). Body hits ×10.
- Version the stored art (`idea.artV = 2`) so old rounds re-match automatically. Bump the img query to `?p3`.
- gpt-image-2 returns 400 (moderation) on prompts with "child" or "parent and child". Rewrite them with adult subjects.
- 39 images took about 20 minutes sequentially, with 2 retries.

## Rate-safe generation (zero 429s across 46 images, ~14–20s each)
- Test 2–4 images in the foreground first.
- Run the rest **sequentially**: `sleep 8` between images, retry up to 3 times with 30s/60s backoff, and skip files that already exist so the run is resumable.
- Use `terminal(background=true, notify_on_complete=true)`. 21 images took about 8 minutes.
- When you redo the library in a new style, move the old PNGs into a subfolder (`illu/`) first. Otherwise the skip-if-exists check keeps the old images.
- Script pattern: `list.py` holds the STYLE prefix and a list of `(key, theme, subject)`. `gen.py` POSTs `{base}/images/generations` with `{"model":"gpt-image-2","size":"1024x1024","n":1}` and handles both `b64_json` and `url` responses.

## Post-process — don't over-compress (user correction)
- 640px at webp q80 looked **blurry** on the cards. The user even asked whether the images were cut from the contact sheet.
- Use **960px, webp q86, method=6** instead. 23 photos came to about 1.5MB, which is fine.
- **Cache-bust the image URLs** when you replace files under the same names, e.g. `assets/ideas/${art}.webp?p2`. Bumping `?v=` on index.html does not refresh images the browser has already cached.
- Build a 6×4 contact sheet with 240px tiles and send it with MEDIA:. The user audits it and names any images to redo.
- If the card image slot is a wide banner, say so: square images will be cropped top and bottom. Offer a squarer slot.

## Frontend matching (journal.js pattern)
- Keep `ART_THEMES = [[key, /regex/], ...]`.
  - Score each theme by its regex hit count over `title + value + moment + tags + ext.how/artifact/carrier`.
  - Subtract a tiny index penalty to break ties.
- Build the candidate order:
  1. Top themes, alternating `-a`/`-b` by `hash(title)`.
  2. The carrier image, spliced in at position 2.
  3. All remaining images, shuffled deterministically by the hash.
- `assignArt(ideas)` runs once when a round is saved (`assignArt(normalizedIdeas(...))`):
  - Use a `taken` Set so no image repeats within a round.
  - Keep the last 8 images in `localStorage['…art-recent.v1']`.
  - Persist `idea.art` on the idea and whitelist it in the normalizer: `/^[a-z]+-[a-z]+$/`.
- Old rounds without `art` fall back to `artFor(idea)` at render time. Old cards upgrade automatically.
- `photo()` renders `<img src="assets/ideas/${art}.webp?pN" loading="lazy" style="width:100%;height:100%;object-fit:cover">`.

## Verification
- Run Puppeteer with `window.__sc.cook()` four times in one page, using the local fallback (no API key). Collect the distinct `img` srcs for each round.
- Expected result: rounds 1–3 are all different and round 4 cycles back. There should be 0 pageerrors.

**Pitfall:** do not reload the page between rounds. A mid-cook navigation saves no round, so it looks like "same images every round".
