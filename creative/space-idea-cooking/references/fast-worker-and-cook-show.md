# Fast cooking (≤20s) on Cloudflare Worker + Cooking cutscene animation

## The user's hard requirements
- Waiting **≈20s is acceptable, never >40s** (even with 12 cards). The old 1–2 min two-pass flow was rejected.
- While waiting there MUST be an engaging cutscene: clicking Cooking fades/blurs everything else, the pan moves to centre and grows, and a long, looping, polished "stir-frying" animation plays until the result arrives.

## Where the time went (measured on DeepSeek official, model `deepseek-flash` = V4.1-Flash)
| Setting | Short prompt test |
|---|---|
| default (thinking on, effort=high) | 14.2s, 3.7k reasoning tokens |
| `reasoning_effort:"low"` | 3.6s |
| `thinking:{type:"disabled"}` | **2.8s** |

Check models/effort levels: `GET https://api.deepseek.com/models` (it lists `effort.supported_levels`).
**Deep thinking was the main slowdown.** Turn it off first, then restructure.

## Fast pipeline (what's deployed in worker/src/index.js `cook()`)
1. **Plan call** (~5s): the S1 「拆→撞→散」 thinking is done "silently in the head". The output is only
   `{fusion, pot:{label,note,conflicts,suggest_keep}, seeds:[{title,operator,carrier,seed,wild}]}`, with exactly N seeds (4; 3 when overflow).
   - Add a hard rule: operators differ, carriers differ, **core actions completely different**. Without it, all 4 ideas orbit the same object (observed: 4 variations of the lattice window).
2. **Expand calls, in parallel** (`Promise.allSettled`, ~4s each): one call per seed, with the S2 review rules + a single-idea schema (`SCHEMA.ideas[0]`).
   - Drop failed calls; error only if zero ideas come back.
3. All calls use `thinking:{type:'disabled'}`, controlled by env `FAST!=='0'`. JSON is parsed with a 1-retry wrapper.

Measured end-to-end via `wrangler dev`: 1 card 9.5s, 4 cards 9.7s, 12 cards 13.9s. Full browser run from click to result: 14.3s.
For comparison, the single-call version with thinking off took 18.6s.
Quality stayed OK (still has artifact, fit/strained, grounding).

## Worker deploy/test (secret never in repo)
- deploy: `cd worker; read -r CLOUDFLARE_API_TOKEN < /root/.cf_token || true; export CLOUDFLARE_API_TOKEN CLOUDFLARE_ACCOUNT_ID=$(cat /root/.cf_account) CI=1; npx --yes wrangler deploy`
- local: `CI=1 npx wrangler dev --port 8787 --ip 127.0.0.1 --var ALLOW_ORIGIN:*`
  - `.dev.vars` values must be **double-quoted**: an unquoted `#` in a key is read as a comment and truncates it.
- The live workers.dev host may not resolve from this server. In that case, test with `wrangler dev` and ask the user to check live.
- Streaming `/api/cook`: send whitespace heartbeats first, then the final JSON `{ok,result}`. The frontend `backendCook` supports both this and the job/poll backend.

## Cooking cutscene (cook-show.js + cook-show.css, `window.CookShow`)
- `enter()` runs on click:
  - `body.cook-mode` fades every `#app>*` except `#stage` and `.cook-show-ui` (opacity .12, blur 3px, desaturate) and adds a warm radial glow.
  - `#stage` moves to the centre via the CSS `translate`/`scale` properties. Use these, not `transform`, because `.stage` already uses `transform: translate(-50%,-50%)` and the pan-rig animations use transform.
  - A flame row is prepended to the stage.
  - A caption is shown under the pan: step text that rotates every ~3.2s (切配→热锅→颠勺→调味→装盘), plus a seconds counter and a progress bar (asymptotic, capped at 94%).
- `start()` runs after the original `tossPan()`. It loops until stopped:
  - toss (pan-rig arc + pins flip in the air + `panBurst` sparks/puffs);
  - stir (SVG spatula sweeps, pins slide);
  - season every other round (shaker SVG + falling grains);
  - card names float up like steam every 0.9s.
- On result: `await stop()` → `showVerdict(level)` → 650ms → `exit()` → 500ms → then grab `panRect`/clone for the Journal fly-in.
- `exit()` also goes in `finally` so an error never leaves the page dimmed.
- `prefers-reduced-motion`: no loop and no flying props, only the dim plus the caption.
- The pan art is `assets/pan.png` (1254², handle at lower-left). Spatula placement: `left:56%; top:-14%; width:46%; height:82%`.
- Add new css/js files to index.html, then bump every `?v=` together.

## Verification without eyes
If you can't view images, check the cutscene with puppeteer-core plus the cached Chrome in `~/.cache/puppeteer/chrome/*/chrome-linux64/chrome`:
- Read the stage rect, the opacity of the dimmed siblings, and the caption text at ~5s.
- Log requests to the API host and confirm `/api/cook 200`.
- Confirm the newest `spacecook.round.v1:*` localStorage entry has `used:"ai"`. Old `local` rounds are from fallbacks.
- In the preview, set `window.SPACE_COOK_API` to the local worker before clicking.
