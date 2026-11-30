# Build: 灵感碰撞 · 太空 × 地球 (aka SPACE·COOK / 脑暴厨房)

Live: `https://evenna.github.io/space-cook/` · Repo: `Evenna/space-cook` · Workdir: `/root/space-cook`

The reference "ideation collision" build. User wanted a drag-two-sides → cook → animated ideas brainstorm space, high design + animation bar, for imagining **space-hotel products**.

## Concept mapping

- **LEFT column — SPACE SIGNALS (独立于地球 / independent-from-earth)** = 30 Mars/space key-tech signals. Corpus from `future-design-lab.github.io/corpus/independent-from-earth.html`.
- **RIGHT column — EARTH DAILY (隐藏同款 / hidden-twins)** = 30 NASA spinoff civilian products. Corpus from `future-design-lab.github.io/corpus/hidden-twins.html`.
- **CENTER mixer (脑暴厨房 / cooking pot)** = 2 required slots (signal + earth) + collapsible 加料 drawer with 2 optional dims: **SCENES (场景, 12, S-story cards)** + **CHALLENGES (挑战, 12, T-task cards)**.
- **Output** = popcorn-burst sticky notes, each a space-hotel product idea.

## File roles (final)

- `data.js` — `SPACE_SIGNALS` (IE, 30) + `EARTH_PRODUCTS` (HT, 30); each `{id,name,tag,desc,kw,img}`
- `spice.js` (~7KB) — `SCENES` (SC-01..12) + `CHALLENGES` (CH-01..12) + `SPICE_PHOTOS` (24 Unsplash ids)
- `photos.js` — `PHOTOS`, 60 id→Unsplash photo-id
- `index.html` (~456 lines) — gallery-style: photo collage cards, cooking pot, 加料 drawer (`#spice`/`#spiceToggle`), `#chipsScene`/`#chipsChal`, `#diceBtn`, `#cookBtn`, notes area
- `app.js` (~25KB) — card render, drag + click-to-fill, spice chips, dice/手气, pot boil/vortex animation, popcorn-eject notes, idea card-chain structure + remix, DeepSeek fetch + local fallback

## Methodology fusion (business-story-hook card chain)

- SCENE chip = **S-story card**: who / when / doing-what
- CHALLENGE chip = **T-task card**: hard constraint
- Each idea note = value sentence 「我们为〔谁〕，在〔什么时刻〕，通过〔怎么做〕，带来〔什么改变〕」 + **关键时刻 (M card)** + **再碰撞/remix** button (throws the earth ingredient back into its slot for another round)
- AI prompt rewritten to emit this structure (not "list 5 ideas").
- Methodology source: skill `business-story-hook`, esp. `references/07-canvas-reasoning.md`.

## Visual baseline

Gallery style per user reference image `/root/.hermes/profiles/yiwen/image_cache/img_df44052e980b.png`: 浅米白画廊, 超粗黑中文大标题, real photo collage, 电光蓝 `#2E4BFF`, hand-drawn curves, sticky-note idea cards.

## Photos: Unsplash permanent CDN (no key)

URL shape: `https://images.unsplash.com/photo-<ID>?w=600&q=80`

Verify ids in bulk:
```bash
for id in <id1> <id2> ...; do
  code=$(curl -so /dev/null -w '%{http_code}' "https://images.unsplash.com/photo-$id?w=100")
  echo "$code $id"
done
```
`photo(item)` fallback chain: `PHOTOS[id]` → `SPICE_PHOTOS[id]` → picsum placeholder.

**Bad ids that 404'd and were swapped** (keep this list — same ids recur):
- spice CH-09 (睡眠) → `1500530855697-b586d89ba3ee`
- IE-06 → `1466692476868-aef1dfb1e735`
- IE-26 → `1518495973542-4542c06a5843`
- HT-11 → `1552664730-d307ca884978`
- HT-13 → `1490730141103-6cac27aaab94`

## Notes grid (overlap fix)

CSS Grid, 4 equal-width equal-height columns. `@media(max-width:1180px)` → 2 cols; `620px` → 1 col. Three-color rotation via `:nth-child`. (Earlier absolute-positioned version overlapped — users complained.)

## Puppeteer end-to-end test shape

```js
const puppeteer = require('/root/node_modules/puppeteer');
(async () => {
  const b = await puppeteer.launch({
    headless: 'new',
    executablePath: '/root/.cache/puppeteer/chrome/linux-149.0.7827.22/chrome-linux64/chrome',
    args: ['--no-sandbox']
  });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(URL, { waitUntil: 'networkidle2' });
  // count corpus cards, spice chips; open drawer (#spiceToggle);
  // click #diceBtn (fills slotS/E + sceneOn/chalOn); assert potCount==4;
  // assert #cookBtn enabled; click it; wait; count notes;
  // assert each note has value sentence + 关键时刻; check recipe lists 4 ingredients;
  // click a note's remix → assert ingredient returns to earth slot;
  // finally assert errs == []
  console.log(JSON.stringify({ /* all counts */ }));
  await b.close();
})();
```
Data arrays are module-scope `const` (NOT on `window`) — drive via real card/button clicks. Run localhost (`/tmp/nc2.js`) first, then live (`/tmp/nc2_live.js`, same script with live URL).

## Deploy sequence (Evenna account)

- `HOME=/root` so git uses `/root/.git-credentials`; classic token at `/root/.fdl_token`.
- Create repo + enable Pages via GitHub API; push; then `POST /repos/Evenna/space-cook/pages/builds` → returns 201.
- Poll `https://evenna.github.io/space-cook/` until title "灵感碰撞 · 太空 × 地球" / marker "脑暴厨房" appears (build ~1-3 tries).
- Hard-refresh with `?v=N`.

## Env

Node v23.8.0; puppeteer at `/root/node_modules/puppeteer`; chromium path above (version suffix changes — glob `/root/.cache/puppeteer/chrome/linux-*/chrome-linux64/chrome`).
