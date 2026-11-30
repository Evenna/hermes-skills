# space-cook (灵感碰撞 · 太空 × 地球 脑暴厨房), an interactive canvas app on Pages

Repo `Evenna/space-cook`, Pages from `main` /. Backend is a CF Worker (see cloudflare-worker-backend.md).
Other sessions (and the user herself) push to this repo too, so work in a clean worktree:
```
cd /root/space-cook && HOME=/root git fetch -q origin && rm -rf /tmp/sc/wt && git worktree prune && git worktree add -q /tmp/sc/wt origin/main
```
Leave `/root/space-cook`'s uncommitted changes alone; they belong to another session.

## Ship loop (every change)
1. Edit, then run a Puppeteer test against a local server and require `errs=[]`. Test scripts live in /tmp/sc/*.js and use `require('/root/node_modules/puppeteer')`.
2. Commit, then `HOME=/root git fetch && git rebase origin/main`.
3. Read the highest version on origin with `git show origin/main:index.html | grep -o 'v=2026....-[0-9]*' | sort -t- -k2 -n | tail -1`. Bump to max+1 everywhere with `sed -i 's/v=2026MMDD-[0-9]*/v=...-N/g' index.html`.
4. `HOME=/root git push origin HEAD:main`, then poll the live URL with curl until a marker unique to the new code appears.
5. Re-run the same test on the live `?v=` URL. Send the user one link only.

Rebase conflicts in index.html are usually only in the `<link>` lines. Keep both sides, bump the version, then `GIT_EDITOR=true git rebase --continue`.

## Techniques that worked
- **Snap a UI button onto a feature painted inside a PNG** (e.g. the white knob at the end of the pan handle):
  1. Use PIL + `scipy.ndimage.label` on a near-white mask (`r,g,b>215`, alpha>200) to find components. Pick the round one by size and bbox (it was 78×79px at (155,1097) in the 1254² image).
  2. Convert to CSS percentages of the container. The img was offset `left:-30% top:-5.5%` and sized 142%, so `left = -30 + 142*(cx/W) - 142*(d/W)/2` (%), and the same for top. Set width = height = `142*d/W` %.
  3. Verify in Puppeteer by comparing the button's centre and diameter with the computed dot position from the img's bounding rect. A match within 1px at 1440 and 390 widths is the pass condition.
- **Put a label under a small button, not beside it**, so it never overlaps the artwork: `left:50%; top:calc(100% + 9px); translate:-50% 0`.
- **Heavy SVG background textures freeze pan/zoom.** One case took 230ms per frame. Bake the SVG once into a Blob-URL `<img>` and hide the SVG; re-bake only when the viewBox grows. Measure frame time with a drag+wheel perf script, where about 17–20ms is the pass mark.
- **Override layering:** older CSS files (forge.css, journal.css) set base styles. Add a new override sheet (guide.css, topbar.css, editorial.css) linked last and use `!important` for the old rules, instead of editing other sessions' files.

## Top nav redesign that shipped (user said the old one looked "简陋")
- **Brand:** small inline-SVG mark (pan + dotted orbit + 3 dots in the category colours + a moon that spins once on hover) and a serif wordmark.
- **Subtitle:** two lines, a tiny letter-spaced `SPACE · COOK` above the Chinese tagline, separated by a hairline.
- **Tabs:** segmented pill. The count badge is a small orange pill and is hidden when empty.
- **Help button:** a "玩法" capsule with a dark `?` disc that turns orange on hover.
- **Bottom border:** a 1px gradient in the four category colours, fading at both ends, plus a 1px white line above it.
- **Mobile:** hide the subtitle at ≤860px and the wordmark at ≤520px. Check that `.controls` does not overlap `.project-name`.

## User preferences for this app (on top of memory)
- When she says "按钮应该在 X 那里", she means pixel-exact on the artwork. Measure it; don't eyeball it.
- Labels must not touch the artwork.
- No pop-ups on the canvas, no explanatory text labels on animations, motion must respect `prefers-reduced-motion`.
- The "how to play" guide must be short, fun and visual: 5 steps, each with a tiny looping animation.
- I can't see renders, so state that and ask her to look. Give numbers from the measurements, not adjectives.

## Empty-field hint in forms: replace the browser's native bubble (v53, 加料 jar form)
The user called the default `required` validation bubble "丑". She wants the hint to match the editorial look. The recipe works for any form in her apps:
- Set `form.noValidate=true` to turn off the native bubble. In `onsubmit`, collect every empty `input:not([type=file])` (trim the value). Add the class `.jf-miss` to each field row, setting `--md` to `n*70ms` so the rows light up one after another. Restart the animation each time with `classList.remove` → `void f.offsetWidth` → `add`. Focus the first empty input with `{preventScroll:true}`.
- Look, all CSS and in the category colour `var(--bk)`:
  - a 1px `::after` underline that grows with `scaleX(0→1)` from the left
  - the label does a tiny ±3px nod
  - `::before` fades in a short italic serif word on the right of the row ("还空着")
  - give the input `padding-right` so typed text doesn't run under that word
  - no red, no icons, no boxes
- Remove the class on the `input` event once the field has text. Under `prefers-reduced-motion`, show the final state with no animation.
- Test with `/tmp/sc/jf.t.js`: fill only the first field, click submit, then expect `.jf-miss` count = 1, focus on the empty field and the form still open. Type into the field, then expect the count to be 0 and errs=[].

## Paper-note colour under a curled corner
A burnt or raw tint must be painted **inside the SVG paper sheet** that curls. Do not put it on the element's own `background` or on an overlay div. Otherwise, when the corner curls, a brown square shows underneath instead of white paper. To diagnose, read `getComputedStyle(article).backgroundColor` and set the base element's background to transparent with an override rule.

The square can come from more than one layer. In v49 I moved only the `.char-layer` overlay into SVG `radialGradient` paths that use the sheet's `body` d, so they curl with it. The article still had `background-color:#efdcb9!important` from an old rule, and the user said "还是旧的样子". **Before fixing, list every painted layer:** walk `[parent, el, ...el.querySelectorAll('*')]` and log any element whose backgroundColor, backgroundImage or boxShadow is not none. Fix all of them in one go (v51: `background:transparent!important` on `.sticky.done-burnt/.done-raw`). Pixel-sampling a screenshot at only a few points missed it; the computed-style list did not.

## The whole pan rig pushes materials, not just the bowl (v55)
The user expects the pan **and everything that travels with it** to shove material cards aside, never cover them: the pan, the handle + 回到原点 knob and label, the Cooking button, the per-category counters, the hint line, the bottom links (even at opacity 0) and the spice jar.

The solver (`layoutVisible` in app.js) originally knew only the analytic bowl, handle and dock ellipse. Add a measured obstacle set:
- **`measureRig()`**, called at most every 300ms in `drawCanvas` before `layoutVisible`:
  - Read the `#panRig` centre.
  - For each `.cookdock>*` (expand `nav` into its buttons), `#panHome`, `#panHome small` and `#spiceJar`, store the offset from the rig centre and the half-size plus padding.
  - Offsets stay constant while the pan moves, so measuring this rarely is cheap.
  - Skip only `display:none` and `visibility:hidden`, **not opacity 0**. The links fade in on hover, and skipping them left cards under them.
- **`hardRig(point,pcx,pcy)`**: rectangle push-out along the shallower axis, like `hardCard`.
  - Call it in the obstacles pass, which runs before neighbour separation and on every separation delta.
  - Call it again after `softTitles` in the final pass.
  - The existing ω=13 display spring keeps it smooth.
- **Test with `/tmp/sc/rigov.t.js`**: run 14 camera drags. After each one, count `.tile` rects that intersect any rig element rect by more than 4px. Before the fix this was 14; after, it is 0. Also re-run `pot3`, `auto`, `jit6` and `perf` (about 19ms per frame).

## Removing a UI element the user questions
When she asks "这个是干嘛的，去掉" (e.g. the bookmark/收藏 button on each sticky):
- Remove the markup and also add a CSS `display:none!important` guard, in case another session re-adds it.
- Keep the underlying feature reachable elsewhere (收藏 is still in the detail page).
- Reply in one sentence: what it was, that it's gone, and where the function now lives.

## One-screen 16:9 result page that stays balanced (v45, 本轮灵感 `.round-reading`)
The user complained that the page was "左边多/右边多，乱糟糟" and that she had to scroll to reach the ingredients. She wants it on one 16:9 screen with no scrolling: the chef note at the top, the sticky notes in the middle, and the ingredients used at the bottom. This recipe works for any "summary + cards + footer" result page:
- **Don't split variable-length text into two side-by-side columns.** One column's length always drifts away from the other's. Put the text on a centred axis instead:
  - Kicker, title (`nowrap`+ellipsis) and quote (`line-clamp:2`, `text-wrap:balance`) are all centred.
  - Conflicts go in `display:grid; grid-template-columns:repeat(var(--n),1fr)`, with hairline dividers and each item clamped to 2 lines.
  - The note and the "只留" chips sit together on one centred line below.
  - Put the full text in `title=` so nothing is lost.
- **Page layout (desktop ≥861px):**
  - The container is `height:100%; display:flex; flex-direction:column; overflow:hidden`. Every child gets `flex:none` except the card area, which gets `flex:1 1 0; min-height:0`.
  - All bands share `width:min(1180px,calc(100% - 60px)); margin:0 auto`, so their edges line up.
  - Old rules set `max-width`, so override `max-width:none` too, or the bands end up different widths.
  - A CSS grid with `auto auto 1fr auto` rows collapsed the cards to 0 width. Use the flex version.
- **Card size** comes from a container query, so 1–4 cards always sit centred in one row:
  - Put `container-type:size` on the card row and `style="--count:N"` from JS.
  - Size each card with `--note-size: min(250px, (100cqw - gaps)/max(N,3), 100cqh - 18px)`.
  - Reduce the random tilt and offset (±6px instead of ±16px) so the row reads as tidy.
- **Absolutely positioned extras** (e.g. a generation label) overlapped the footer. Make them `position:static` so they flow inside the column.
- **Short viewports:** at `max-height:760px`, clamp the quote and the conflicts to 1 line. On mobile (≤860px) the page may scroll normally.
- **Test with `/tmp/sc/rd.t.js`.** It loops over these cases: long note with 4 cards, short note with 2, no note with 3, and long note with 1. For each case, write the round with `Journal.commitRound(ideas, clues, 'ai', {pot})` and open `location.hash='round='+id`. Run it at 1280×720, 1366×768, 1440×900 and 1920×1080. Pass conditions:
  - `#journal` scrollHeight − clientHeight is 0.
  - The x positions of the note-positions are symmetric about the centre.
  - The footer bottom is at or above the viewport height.
  - No pageerror.

## Export + rate limit (v43)
- Export: journal.js `exportButtons/ideaParts/ideaMarkdown/ideaPrintHtml/exportIdea`. MD = Blob download; PDF = hidden iframe `#scPrint` + `print()` (user picks "Save as PDF"), A4 editorial print CSS inline. Test: override `window.print`, read `window.__scLastPrint`, render its HTML with `page.pdf()`.
- Rate limit (worker): in-memory sliding 10-min window per browser ID header `X-SC-Client` (set by fetch wrapper in api-config.js, localStorage `spacecook.client`) — NOT per IP (whole classroom shares one IP); IP cap only as very loose backstop. Limits: cook 30/10min, report 15, research 60 per browser; IP 1500/600/1500. Must add `X-SC-Client` to Access-Control-Allow-Headers and expose `Retry-After`, and deploy worker BEFORE frontend. Frontend shows friendly toast on 429 (cook falls back to local generate).
- Worker deploy works: `read -r CLOUDFLARE_API_TOKEN < /root/.cf_token||true; read -r CLOUDFLARE_ACCOUNT_ID < /root/.cf_account||true; export … CI=1; npx --yes wrangler deploy` in worker/. Local test of worker logic without network: `import w from worker/src/index.js; await w.fetch(new Request(...), env, {waitUntil(){}})` — set `CF-Connecting-IP`/`X-SC-Client`/`Origin` headers manually; cheap probe = `/api/research` with `mode:'report', user:''` (400 until limited, then 429). If live cross-origin check can't be run from the host, say so and ask the user to cook once on the live link.
- **Symptom "Cooking 秒出 + 主厨分析没了" means another session overwrote the Worker.** Their older build's CORS allow-headers lacked `X-SC-Client`. The preflight failed, so the frontend silently ran `localGenerate`: the result came back instantly with no `pot`.
  - **Check:** `npx wrangler deployments list`, then pull the live source via the CF API `/workers/scripts/space-cook-api/content/v2` (auth header from a temp file, `curl -H @file`) and grep for `X-SC-Client|function limited`.
  - **Fix:** run `git diff worker/` in the other checkout and `git apply --3way` it into the clean worktree, so their prompt and KV changes survive. Redeploy and re-grep.
  - Add the frontend fallback `fallbackPot` so the chef note never disappears.
  - Tell the user to ask the other editor to pull before deploying.
