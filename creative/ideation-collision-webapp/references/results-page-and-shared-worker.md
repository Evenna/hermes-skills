# Results page one-screen layout + shared-Worker regressions (v45–v47)

## 1. 「本轮灵感」 one-screen 16:9 layout (v45)

User complaint: "有时右边太多、有时左边太多，乱糟糟；不要往下滑；主厨说的在上面，便利贴在中间，用到的素材放最下面，一页 16:9 放好".

Structure (desktop ≥861px):
```css
.round-reading{height:100%;display:flex!important;flex-direction:column;justify-content:flex-start!important;overflow:hidden}
.round-reading>*{flex:none}
.round-reading .result-spread{container-type:size;flex:1 1 0!important;min-height:0;display:flex;justify-content:center;align-items:center;gap:clamp(16px,2vw,30px)}
.round-reading .result-spread>.note-position{
  --note-size:min(250px,calc((100cqw - (var(--count) - 1)*gap)/max(var(--count),3)),calc(100cqh - 18px))!important;
  width:var(--note-size)!important;height:var(--note-size)!important}
.round-reading .round-footer{border-top:1px solid #e3dacd;padding-left:140px /* room for fixed mini-pan */}
```
- JS sets `style="--count:${ideas.length}"` on `.result-spread`; 1–4 notes all stay centred.
- Reduce per-note `--dy` jitter (±6px) — big offsets read as messy.
- Use `display:flex` + `flex:1 1 0` for the middle row. A CSS-grid `minmax(0,1fr)` row with `container-type:size` collapsed to 0 when the chef block was absent (notes width 0).

Chef band ("主厨札记") — symmetric, centred, never leans:
- kicker → serif title (1 line, ellipsis, `title=` full text) → quote (line-clamp 2, 1 when `max-height:760px`)
- conflicts as an `<ol>` grid with `repeat(var(--n),1fr)` equal columns + hairline separators
- one muted footer line: note (ellipsis) + "只留" pills
- Narrow screens: single column, scrolling allowed.

Verification (`rd.t.js` pattern): seed rounds via `Journal.commitRound(ideas, clues, 'ai', {doneness, pot})` with long / short / null pot and 1–4 ideas; at 1280×720, 1366×768, 1440×900, 1920×1080 assert `#journal.scrollHeight-clientHeight===0`, note x positions symmetric, and no text overflow.

## 2. Never let a relayout look like a deletion (v47)

After v45 the user said "主厨说的怎么没了？我让你排版不是删掉". Root cause: backend failed, so `round.pot` was empty and `potBlock` returned ''. Fix: `fallbackPot(round)` builds label/fusion/conflicts/note from the round's recipe cards whenever `pot` lacks label/fusion/note. A section the user asked to re-layout must always render, including for old rounds, local fallback and offline.

## 3. Rotating wait captions stacking (v46)

Symptom: the cooking captions under the pan sometimes overlap ("有时粘在一起，有时好的"). Cause: the old `<span>` was removed in `animation.finished.then(remove)`. Backgrounded tabs and jank pause WAAPI, so the old line stays and the new one stacks on it.

Fix:
- Remove all but the latest span synchronously.
- Remove the outgoing one with `setTimeout(remove, dur+10)`, never with `.finished`.
- Skip the animation when `document.hidden` or reduced-motion is on.
- Make the out-fade (260ms) finish before the in-fade delay (280ms), so two lines are never visible together.

Test: sample the visible spans (opacity >0.05) every 80ms for 12s, pausing all animations mid-run; max visible must be 1.

Also: absolutely-positioned footnotes (`.generation-label`) collided with the fixed bottom-left mini-pan label. When the user says something overlaps and "不要了", delete it.

## 4. "Cooking 秒出结果 / 没接模型" = Worker was overwritten by another session

Symptom: the result appears instantly and has no chef analysis. The frontend's `backendCook` threw (CORS) and the app silently used `localGenerate`.

Cause: another session ran `wrangler deploy` from its own uncommitted `worker/` copy. That dropped the `X-SC-Client` entry from `Access-Control-Allow-Headers` (the header is added by the api-config.js fetch wrapper), so every preflight failed.

Diagnose (no need to reach workers.dev from this box):
```bash
cd worker; export CLOUDFLARE_API_TOKEN CLOUDFLARE_ACCOUNT_ID CI=1
npx wrangler deployments list | tail -25          # a deploy after yours = suspect
# download the live script (multipart; index.js part) and grep markers
printf 'Authorization: Bearer %s' "$T" > /tmp/h   # use a header file; inline "Bearer $VAR" got mangled → CF 9106 auth error
curl -s -H @/tmp/h "https://api.cloudflare.com/client/v4/accounts/$A/workers/scripts/<name>/content/v2" | grep -c "X-SC-Client\|<their marker>"; rm /tmp/h
```

Fix: merge, don't overwrite.
1. Run `cd /root/<repo> && git diff worker/ > /tmp/other.patch` to capture the other session's uncommitted work.
2. Run `git apply --3way /tmp/other.patch` in your worktree.
3. Run `node -e "import('./src/index.js')"` as a smoke test.
4. Deploy, then confirm the live script contains both sides' markers.
5. Commit the merged worker, so the next deployer starts from it.
6. Tell the user to warn the other collaborator to pull before deploying.

Secondary safeguard: when the backend fails, the frontend already shows a notice. If the user still reports "秒出", go straight to this check rather than suspecting the model.
