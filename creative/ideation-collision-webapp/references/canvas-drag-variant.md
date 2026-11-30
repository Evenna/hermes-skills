# Full-screen canvas drag-to-forge (Variant B) — build notes

The game-feel variant the user preferred for "灵感碰撞 · 太空 × 地球 脑暴厨房" (repo `Evenna/space-cook`,
live `https://evenna.github.io/space-cook/`). Chosen after the user rejected a two-column "两个方槽" UI and
sent reference collages (ART CIRCLES arc-collage, SATTO.STUDIO image-cards-around-a-ring + center dot-grid,
a folder-of-scattered-cards-pulling-into-a-ball). Design tone: minimal light-grey paper ground + lots of
whitespace + a decorative dot ring, NOT dark sci-fi.

## File roles (same split as Variant A)
- `index.html` — shell + all CSS. Canvas version DOM contract (see below). CSS vars baseline:
  `--bg:#eeece6; --bg2:#e7e4dc; --ink:#1a1a1a; --mute:#9a978d; --line:#d8d5ca; --blue:#2E4BFF;
   --blue-soft:#e7eaff; --scene:#16a37f; --chal:#e8663a; --note-blue:#dce7fb; --note-yellow:#fbf1cf`.
  Fonts: Noto Sans SC + Space Grotesk.
- `data.js` — `SPACE_SIGNALS` (30) + `EARTH_PRODUCTS` (30), each `{id,name,tag,desc,kw,img}`.
- `spice.js` — `SCENES` (12, `{who,moment,emo,tag,name}`) + `CHALLENGES` (12, `{block,twist,name}`) + `SPICE_PHOTOS`.
- `photos.js` — `PHOTOS` 60× id→Unsplash photo-id (all verified 200).
- `app.js` — scatter layout / pointer-drag + ghost / renderCluster / luckyFill(手气) / cook vortex+burst /
  renderNotes popcorn / aiGenerate(DeepSeek) + localGenerate fallback / remix / wire / boot / `window.__sc`.

## DOM contract (data-attrs the test + app rely on)
`#canvas` holds scattered `.tile[data-kind][data-key]` (kind ∈ space|earth|scene|challenge).
`#stage` (gets `.has`/`.hot`) wraps `#forge` (catcher ring) + `#catcher` + `#cluster` (holds `.pin`) +
`#ringDots` (40 decorative dots). Controls: `#cookBtn` (+`#cookHint`), `#diceBtn`, `#shuffleBtn`, filter pills `.fxpill`.
Results overlay `#results` (`.show`) with `#noteGrid` (sticky notes) + `#recipeLine` (ingredient chips).
Modals: `#keyModal` (paste DeepSeek key → localStorage `ds_key`), `#howModal`.

## Scatter layout math
- Hole radius = `0.30*min(W,H)`; keep center clear for the forge.
- Per-category angular arc bias: space→upper-left, earth→lower-right, scene/challenge sprinkled.
- Candidate must be ≥ ~96px from every placed tile AND outside the hole; retry ≤ 40×, else accept last.
- Sample a subset (9 space + 9 earth + 5 scene + 5 challenge = 28) so canvas is full but not cramped.
- Each tile: `--dur`/`--delay`/`--rot`/`--sz` randomized; `floaty` keyframe (translateY + micro rotate); hover pauses + shows label.

## Pointer drag + ghost
Pointer Events + `setPointerCapture`; one shared `#ghost` div follows cursor
(`transform:translate(x-w/2,y-w/2) scale(1.06)`). First move → `.dragging` on tile + show ghost.
Over-forge test: pointer within `forgeRect` center ± (R+40) → `catcher.over`. pointerup over forge → `addToPot`;
a no-move pointerup is a tap → also `addToPot`. Ghost mirrors tile (photo vs gradient text chip; match radius).

## Cluster + cook
- Cluster: pins radial `angle=i/n·2π−π/2`, radius `min(66,34+n*6)`; new pin springs via
  WAAPI 460ms `cubic-bezier(.34,1.56,.64,1)`; hover ✕ removes; source tile gets `.inpot` (hidden).
- Cook: each pin animates to center, rotate 180–540°, scale→0, `fill:'forwards'`, 900ms `cubic-bezier(.6,0,.9,.3)`;
  catcher squash→overshoot; 22 colored particle divs burst outward (WAAPI, onfinish→remove); then open `#results` loading.
- Gate `canCook() = hasSignal && hasEarth`; live `#cookHint`.

## Idea structure (card-chain fusion — see business-story-hook)
`{title, value(「我们为〔谁〕，在〔什么时刻〕，通过〔怎么做〕，带来〔什么〕」, keywords in <b>),
  moment(接住的关键时刻), tags[3-4]}`. AI → DeepSeek chat/completions temp 1.1 strict-JSON 4 ideas;
fallback `localGenerate` = 4 template stems (舱 / 零重力·X / 订阅服务 / 星空版) shuffled, no repeats on remix.
Notes render in a CSS Grid popcorn burst (560ms, i*130ms stagger).

## e2e test shape
App exposes `window.__sc` for e2e. Puppeteer executablePath
`/root/.cache/puppeteer/chrome/linux-<ver>/chrome-linux64/chrome`. Drive real DOM + `window.__sc`.
Assert: 28 tiles (9+9+5+5), 40 ring dots, cook gated until 1 space+1 earth, pins cluster, stage `.hot`,
4 sticky notes each with value+moment+tags(+bold), recipe line shows chosen ingredients, remix returns 4,
and the error interceptor `window._errs` is empty. Run localhost first, then live Pages URL (hard-refresh `?v=canvas`).

## Deploy
Classic token direct-push, `HOME=/root` (creds in `/root/.git-credentials`, token `/root/.fdl_token`).
Create repo + enable Pages + `POST /repos/Evenna/space-cook/pages/builds` (201) → poll live index/app.js for a
marker string until it appears. Give `https://evenna.github.io/space-cook/`.
