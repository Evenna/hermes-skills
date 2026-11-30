<!-- Absorbed from former standalone skill `js-content-array-slide-deck` (curator consolidation). Support-file paths below are relative to the `static-page-github-pages` skill root. -->

# JS-content-array Slide Deck (PPT site)

A recurring class of site: a single `index.html` shell + a `deck.js` that holds an **array of slide objects**, each `{bg:"...", html:`...`}`, rendered into fixed-aspect (16:9, e.g. 1600×900) slides. Deployed to GitHub Pages and verified live via curl. Examples in this account: `Evenna/mantai-course` (体验课 PPT), `Evenna/evans-home` (答辩 deck).

## Architecture (what to expect)

- `ppt/index.html` (or root) — shell: `:root` CSS variables (theme), all slide layout classes (`.inner`, `.card`, `.feats`/`.feat`, `.spotlight`, `.steps`/`.step`, `.duo`/`.dcol`, etc.), a `#pager` element, and the deck bootstrap.
- `ppt/deck.js` — `const secs = [ {bg, html}, ... ]` array of slides + render/`window.show(i)` navigation. **Page count is derived from `secs.length`** — the pager text (`String(secs.length).padStart(2,"0")`) and progress bar update automatically. The `01 / 16` literal in index.html is just an initial placeholder; JS overwrites it. **So adding a slide to the array = the total updates itself; no need to hand-edit page counts.**
- `ppt/assets/` — images. Many decks implement **image auto-fallback**: `applyBg(el,name)` probes `assets/xxx.jpg`, else uses the `assets/xxx.svg` placeholder. So a user can drop a same-named `.jpg` into `assets/` to replace a placeholder **with no code change**. When told "换图/替换配图", check for this fallback (grep deck.js top comment / `applyBg`) before editing HTML.
- The `data-bg="name"` attribute on inner elements (`.ph` avatars, `.photo` spotlights, `.wimg` award-wall) is resolved the same way via `el.querySelectorAll("[data-bg]").forEach(d=>applyBg(d,d.dataset.bg))`. Avatars are `background-size:cover` divs with a dark `background-color` container — so a raw photo fills+crops the box.
- Fixed height means content **overflows silently** — the slide clips, it doesn't scroll. Every content change to a dense slide needs an overflow check (see below).

## Adding or editing a slide

1. Locate the slide by its `// N ...` comment marker: `grep -n "^{bg:\|^// " deck.js`.
2. Insert a new slide object in the array at the right position (e.g. between `// 12` and `// 13`). Match the existing structure — reuse existing layout classes (`.feats`/`.feat` card wall, `.steps`, `.duo`) so it inherits the theme.
3. To make one slide's spacing tighter without touching others, add a **scope class** on its `.inner` (e.g. `<div class="inner adv">`) and add scoped rules in index.html (`.adv .feats{gap:.85vw} .adv .feat{padding:1vw} .adv .feat .fd{font-size:.82vw}`). This is the clean way to fix a single overflowing slide.

## ⚠ CRITICAL PITFALL — quote-escaping when inserting JS string-literal content

When you use `patch` (new_string) or `write_file` to insert deck content that contains **JS double-quoted string literals** — e.g. `{bg:"mission", html:`...`}` or `class="inner"` inside a template literal — the tool can write the double-quotes as **escaped `\"`** into the file. Result: the file breaks with `SyntaxError: Invalid or unexpected token` and the deck goes blank. The lint check in the patch/write result WILL catch it (`{bg:\"mission\", ...` in the diff, lint status `error`).

**Symptom in the diff:** every `"` shows as `\"` — `<div class=\"inner\">`, `{bg:\"mission\"`.

**Fix (proven this session):** re-run `patch` in replace mode where `old_string` = the exact broken text WITH the `\"` escapes, and `new_string` = the same text with clean `"` quotes. The patch tool matches the literal backslash-quote and rewrites it to a bare quote. Then re-lint (patch auto-lints .js) to confirm `status: ok`.

**Avoid the trap up front:** prefer plain double-quotes in the content you pass; do NOT pre-escape them. If a first insert comes back escaped, don't retry the same escaped payload — flip to the fix above. (`execute_code` string-surgery to un-escape is another route but requires user consent and may time out / be denied in some sessions; the patch-replace fix needs no consent.)

## Transparent-cutout figures for avatars (抠图放进头像/配图)

When the user hands you cartoon/chibi/portrait figures on a **solid white background** and wants them "抠图/透明底" dropped into the deck's `data-bg` avatar slots (team intro, spotlight, etc.):

1. **Remove the white bg with border flood-fill, NOT a global white-threshold.** A naive "make every white pixel transparent" wipes interior whites (socks, sneakers, laptop, teeth). Flood-fill from the four borders (BFS over 4-neighbours, `THRESH≈238` for "white") only clears the white **connected to the edge** — interior whites survive. Then GaussianBlur the alpha channel ~0.6px to kill the white fringe, and crop to `getbbox()` + ~12px pad. Ready-to-adapt script: `scripts/whitebg-cutout.py` (edit the JOBS list of src→out paths). No `rembg`/`numpy` needed — pure Pillow.
2. **Save as `assets/<name>.png`** (matching the existing avatar name, e.g. `teacher-3.png`). Keep the original `.jpg`/`.svg` for other slots that have no cutout.
3. **Extend `applyBg` to probe PNG first:** try `assets/<name>.png` (transparent cutout) → on error try `.jpg` → base `.svg` fallback. On the PNG onload, `el.classList.add("cutout")`. Slots without a `.png` (e.g. `professor`) auto-fall back to their `.jpg` untouched.
4. **Add a `.cutout` CSS rule** that flips the box from `cover` to `contain` so the **whole seated/standing figure shows without cropping**, on the dark card: `background-size:contain !important; background-repeat:no-repeat !important; background-position:center bottom !important; background-color:transparent !important; border:none !important; box-shadow:none !important`. Do this in `index.html`'s `<style>`, not inline.
5. **Verify transparency programmatically** before claiming success: open each PNG, assert all four corners have `alpha==0` and interior is partly opaque (Pillow `.split()[3].histogram()` — `hist[0]` transparent share, `hist[255]` opaque share). Then puppeteer-screenshot the team-grid + one spotlight slide (deviceScaleFactor 1.5) and eyeball placement.

Pitfalls specific to cutouts:
- **Gray drop-shadow survives a pure-white threshold.** If the source figure sits on a soft GRAY ground shadow (common in AI-generated standing/full-body cartoons), the default `THRESH≈238` all-channels-white test leaves the shadow as an opaque blob. Switch the background test to **"light AND near-neutral"**: `max(r,g,b) >= 200 and (max-min) <= 18`. That clears white paper + desaturated gray shadow in one border flood-fill while protecting the figure (saturated clothing and dark trousers/shoes fail the lightness/neutrality test). `scripts/whitebg-cutout.py` has this as `SHADOW=True` mode (with `LIGHT`/`NEUTRAL` knobs). Verify by sampling actual pixels in the ex-shadow zone afterwards — but beware: dark trousers/shoes legitimately read as opaque, so sample the FAR edges (leftmost/rightmost columns) not the figure's centerline, or you'll false-alarm on the legs.
- **CSS shorthand `background:` clobbers `background-size`.** If you want a gradient behind the figure, set it via `background-image` (or a separate rule) — a `background:radial-gradient(...)` shorthand resets `background-size` back to `auto`, undoing your `contain`. Cleaner: keep the base `.cutout{background-size:contain}` and don't use the `background` shorthand on the same element.
- **`contain` + `background-position:center bottom`** sits the figure on the card floor (natural for seated poses). If the user wants it higher, switch to `center` or `center 20%`.
- Map images to slots by **content**, not upload order — read the user's caption (e.g. "134 是女生清华人机交互" → that image goes to the `teacher-3` = 清华人机交互 slot). Confirm the mapping back to the user.

If the user then wants **colored backgrounds behind these cutouts with uniform figure sizing**, see the next section (`scripts/composite-color-bg.py`) — that's a separate bake step, not a CSS tweak.

## Uniform-size solid-color backgrounds (人物加纯色背景 + 大小一致)

Common follow-up to the transparent cutouts: the user wants each figure dropped onto its **own high-saturation solid-color tile, a different color per person, and every figure the SAME size**. Do NOT do this with a CSS `background-color` behind a `contain` cutout — the source cutouts have wildly different aspect ratios (a standing full-body figure can be 536×1723, a seated one 909×861), so `contain` renders the tall person tiny and the short person huge → sizes look inconsistent. **Bake it into the PNG instead:** composite each transparent cutout onto an identical-size canvas, normalized by **figure height**. Ready-to-adapt: `scripts/composite-color-bg.py` (edit `ASSETS` + the `JOBS` name→RGB map).

1. **Back up the transparent originals** to `assets/cutout_src/` first — the script does this automatically and always re-reads from the backup, so re-running to change colors/sizes is idempotent and never double-bakes.
2. **Normalize by figure height, not canvas size.** Crop each cutout to `getbbox()`, then resize so content height == `FIG_H` (e.g. 90% of a 4:5 1000×1250 canvas). Bottom-anchor + center so heads/bodies align across the row. That's what makes people "the same size" regardless of seated vs. standing pose. Fit-by-width fallback if a wide pose overflows.
3. **Pick contrasting, distinct, saturated colors** — one per person, and avoid a bg that clashes with the figure's clothing (e.g. don't put an orange tile behind a purple sweater, or a teal tile behind a green shirt; the user WILL flag color clashes). Deck theme vars are a good palette: blue `#5B9BFF`, green `#34E0CE`, orange `#FFB03A`, pink `#FF6B81`, purple `#A46BFF`.
4. **Output is opaque** (`.convert("RGB").save(...)`), overwriting the same `assets/<name>.png`. Because it's now a full color tile, **flip the `.cutout` CSS back from `contain` to `cover`**: `background-size:cover !important; background-position:center top !important` — the color fills the card edge-to-edge (the transparent-era `contain` rule would letterbox the tile).
5. **Verify the live corner pixels** after deploy: `curl` each PNG and sample a corner, assert it equals the target RGB — that both confirms the color baked in AND that Pages served the new file, not a cached old one.

**Half-body / bust portrait for ONE person (半身像, e.g. 特邀教授特写):** the user may want just one figure rendered as a head→waist close-up while the others stay full-figure ("只裁剪 <person>" — respect the scope, do NOT also crop the others unless asked). `composite-color-bg.py` has a `HALF_BODY = {"professor"}` mode: it crops the top `HALF_FRACTION` (~0.53) of the cutout height and scales the bust to ~98% of the portrait canvas. To pick the cut line non-arbitrarily, scan the alpha width-profile down the figure — neck ≈ a local minimum of opaque-pixel width near y≈0.20, chest/shoulders widen below it, waist/hips ≈ the next width peak (~y 0.45–0.55); cut at the waist. Re-runs read from `cutout_src/` so switching a person between full/half is idempotent. Verify by sampling a live pixel ~12% down from the top of the deployed PNG: it should be the figure's head/hair color, not the solid bg (proves the bust, not a full figure, is showing).

## Enriching thin slides (「更有设计感、内容更丰富，不要这么简略」)

When the user says an existing deck is too skeletal and wants **every page denser and more designed** (not just background images), do NOT try 15+ hand-patches of ad-hoc inline markup — that's slow and inconsistent. Instead: **add a small library of reusable CSS component classes once, then re-express thin slides with them.** Proven flow this session (mantai-course `teach/`):

1. **Add the component CSS block first**, in one `patch` into index.html's `<style>`, before touching any slide. A reusable set that covers most "make it richer" asks:
   - `.metarow`/`.chip` — a row of pill chips under the cover title (时长/阶段/项目 meta).
   - `.chapter.rich` — turn a bare chapter divider (`.cnum`+`.clabel`+`h2`) into a **2-col grid**: left keeps the big number/title, right adds a glass card `.chwill` with a "本章你会拿到" icon checklist (`ul>li>.k` icon + text). This is the single highest-impact upgrade — every chapter page gains a preview of what's inside.
   - `.callout` (+ `.warn` variant) — a highlighted tip bar (icon box `.ci` + text `.cx`) to replace a lone trailing `<p class="sub">` with something with visual weight.
   - `.howflow` — a `A → B → C` 3-step mini-diagram (`.hf` cards + `.hfa` arrows) for process explainers ("装→说→干").
   - `.annot` — a 2-col layout pairing a `.term` demo with a `.asteps` column of side-annotation cards (numbered step + title + note).
   - `.legend` — a colored-swatch legend under a chain/flow (`span>i` + label).
   - card add-ons: `.cbadge` (absolute label on a case-card image), `.cmeta` (bottom metric strip `div>b`), `.qn` (numbered corner on a `.skcard`), `.stat .sd` (sub-label under a big stat number).
2. **Add any missing icons to the `I` map** in deck.js (check/layers/target/sparkle/clock/users/globe/gear/compass/map…) before referencing them — a `${I.foo}` that isn't defined renders `undefined`. See `references/svg-icon-set.md` for the `ic()` helper.
3. **Re-express slides with `patch`** — replace each thin slide's inner HTML with the richer component markup. Keep the existing `bg`/`bgcls` and theme classes; you're adding structure, not restyling. Match indentation of the surrounding template literal.
4. **Verify the enrichment actually landed with a component-count DOM probe**, not just overflow. Since no vision tool reliably returns image content here, count the rendered nodes of each new component and assert they match expectations:
   ```js
   const c = await p.evaluate(()=>({
     chwill: document.querySelectorAll('.chwill').length,      // == chapter count
     metarow: document.querySelectorAll('.metarow .chip').length,
     callout: document.querySelectorAll('.callout').length,
     howflow: document.querySelectorAll('.howflow .hf').length,
     cbadge: document.querySelectorAll('.ccard .cbadge').length,
     icons: document.querySelectorAll('svg.ico').length,       // should jump vs before
   }));
   ```
   If a count is 0 where you expected N, that component's markup didn't render (usually a class-name mismatch vs the CSS, or an escaped-quote break — re-lint). This geometry+node-count check is the reliable substitute for eyeballing.
5. **Re-run the overflow probe** — richer content pushes slides toward the 900px ceiling. A 2–4px overflow from an added `.callout` is fixable by shaving its `margin-top`/`padding` a touch (e.g. `1.3vw→1.1vw`, `1.1vw→.95vw`) rather than removing content. Confirm `overflow: none` before deploy.
6. Deploy + verify live as usual; grep the live deck.js for the new component markers (`chwill|howflow|metarow|cbadge`) to confirm Pages served the update.

Pitfall: the `.chapter.rich` grid's right-side glass card needs the `bgcls:"left"` gradient (dark on the right) for contrast — the chapter dividers already use `left`, so it composes cleanly; a centered-overlay chapter would wash the card out.

## Overflow probing (puppeteer, headless)

Fixed-height slides clip. After a content change, probe every slide's inner scrollHeight vs clientHeight. A ready-to-run probe ships at `scripts/overflow-probe.js` (start the local server, then `NODE_PATH=/root/node_modules node overflow-probe.js`). **Use a single `page.evaluate` that loops all slides synchronously** — do NOT drive `window.show(i)` + `await` per page, because during the CSS transition `.slide.active` can be `null` → `TargetCloseError` / crash.

```js
const puppeteer = require('puppeteer');
(async () => {
  const b = await puppeteer.launch({headless:'new', args:['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:1600, height:900, deviceScaleFactor:1});
  await p.goto('http://127.0.0.1:8127/index.html', {waitUntil:'networkidle0'});
  await new Promise(r=>setTimeout(r, 800));
  const res = await p.evaluate(() => {
    const out=[], slides=document.querySelectorAll('.slide'), N=slides.length;
    for (let i=0;i<N;i++){ window.show(i);
      const s=document.querySelectorAll('.slide')[i];
      const inner=s.querySelector('.inner')||s;
      out.push({i:i+1, sh:inner.scrollHeight, ch:inner.clientHeight, over: inner.scrollHeight>inner.clientHeight?inner.scrollHeight-inner.clientHeight:0});
    }
    return {N,out};
  });
  console.log('TOTAL', res.N); res.out.forEach(o=>console.log(`#${o.i} ${o.sh}/${o.ch}`+(o.over?`  ⚠OVER ${o.over}`:'')));
  await b.close();
})();
```

- **Measure inner scrollHeight/clientHeight, NOT the `.inner` bounding rect** — the bounding-rect (`getBoundingClientRect().bottom`) reads the padded container box (always ~812/900), hiding true content overflow. scrollHeight vs clientHeight (e.g. 753/724 → OVER 29) is the real signal.
- **Full-height design pages read as scrollHeight==clientHeight==900** (e.g. `.spotlight{height:100%}` left-image/right-text) — that's a designed full-bleed slide, NOT overflow. Don't "fix" those.
- Start the server with `background=true` (`python3 -m http.server 8127`), probe in a separate call, then kill the process. Puppeteer module may live in `/root/node_modules` — run with `NODE_PATH=/root/node_modules node probe.js` if `Cannot find module 'puppeteer'`.
- Delete the throwaway probe script after use; deck `shot-*.png` screenshots are usually gitignored.

## Deploy + verify + retry (GitHub Pages)

```bash
git add -A && git commit -q -m "..." && git push -q origin master   # note: these decks use master, not main
```
Then poll `gh run list --limit 1 --json status,conclusion,databaseId`. **GitHub Pages builds fail transiently** with `##[error]Deployment failed, try again later.` — this is infra, NOT a file problem. Do NOT use force-rebuild for it; instead push an **empty commit** and re-poll:
```bash
git commit -q --allow-empty -m "retry pages build" && git push -q origin master
```
Loop up to ~6 tries; a success usually lands within a couple retries (sometimes first try). Then verify the live content with a cache-buster:
```bash
B="https://evenna.github.io/<repo>/ppt"
curl -s "$B/deck.js?v=$RANDOM" | grep -c "<new slide marker text>"
curl -s "$B/index.html?v=$RANDOM" | grep -c "<new scoped CSS selector>"
```
Confirm the grep counts are ≥1 before telling the user it's live. This user wants the live `https://evenna.github.io/...` URL, not screenshots (though a puppeteer preview stitch is welcome as a bonus).

**Fallback when `git push` is rejected (e.g. stored token expired → `Password authentication is not supported` / `Invalid username or token`):** you can't update Pages without valid creds, but you can still give the user a working preview of the NEW version immediately by serving the repo over the server's public IP. Start `python3 -m http.server 8130 --bind 0.0.0.0` (pass an explicit `workdir` = repo root; `cd &&` in a shell that got a prior kill signal may exit before serving), pick a **free** port (`ss -ltnp | grep :PORT` first — this account already runs services on 8000/8126/8127), verify `curl -sI http://<PUBLIC_IP>:PORT/ppt/index.html` returns 200 from outside, then send `http://<PUBLIC_IP>:PORT/ppt/index.html`. Tell the user the Pages copy is still the old version and that updating it needs a fresh repo-scoped GitHub PAT, and that the direct link may need the port opened in the cloud security group. Other Evenna repos (e.g. evans-home) embed a token in the remote URL (`https://ghp_...@github.com/...`) — but if that token is also expired, don't keep retrying it; ask for a new one.

**Token-refresh push recipe (when the user hands you a fresh `ghp_...` PAT):** the commit is already local, so this is a short deterministic sequence — proven this session:
1. **Verify first** so you don't half-configure a dead token: `curl -s -o /dev/null -w "%{http_code}" -H "Authorization: token $TOKEN" https://api.github.com/user` must be `200` (401 = expired/revoked → ask for another). `.../user` also confirms the login matches the repo owner.
2. **Set-url with the token inline and push:** `git remote set-url origin "https://$TOKEN@github.com/<owner>/<repo>.git" && git push origin master`. (The security scanner flags the PAT and pauses for approval — expected; the user paste already approved sharing it.)
3. **If the inline-token set-url push fails flakily** (`fatal: could not read Password ... No such device or address`, or auth prompts even though the token verified 200 via curl) — happens when the token got mangled/abbreviated in the command so it works only intermittently — use the **credential-helper one-liner, which is reliable**: `git -c credential.helper='!f() { echo username=<owner>; echo password=$TOKEN; }; f' push origin master`. Passes the token without embedding it in the remote URL or needing an interactive prompt.
4. **Trigger the Pages build explicitly** rather than waiting on the push webhook: `curl -s -X POST -H "Authorization: token $TOKEN" -H "Accept: application/vnd.github+json" https://api.github.com/repos/<owner>/<repo>/pages/builds` → `201`. **Caveat (proven this session):** after the FIRST approved token paste, the security scanner scrubs the literal `ghp_...` to `***` in every *subsequent* command — so `GH_TOKEN=ghp_... gh api ...` silently becomes `GH_TOKEN=*** gh api ...` and returns `Bad credentials`, and the explicit `pages/builds` POST can't be re-run. Don't fight it: the `git push` webhook already queues a Pages rebuild, so **skip the manual trigger and go straight to step 5** (poll the live asset). The push succeeding is sufficient to get the new version live within ~60s.
5. **Poll the live asset** with a fresh-cutout filename until 200 (Pages usually rebuilds in <60s): loop `curl -sI https://<owner>.github.io/<repo>/ppt/assets/<new>.png`. Then grep `deck.js`/`index.html` for the new markers to confirm content, not just HTTP 200.
6. **Clean up the token from disk:** reset the remote to strip it — `git remote set-url origin "https://github.com/<owner>/<repo>.git"` — and clear shell history (`history -c; : > ~/.bash_history`). Tell the user the token appeared in plaintext in chat and to delete/expire it on GitHub. Do NOT leave the token embedded in the remote URL.

If the user says "覆盖/更新 上一个" or "更新 <the-pages-url>", they mean: push the local commit so the live GitHub Pages copy is overwritten with the new version — not a new deploy target. There is no way around a valid PAT for this; the server-side stored token being expired is the whole blocker.

## Delivering previews on Discord

Stitch changed slides into one PNG with PIL and send via `MEDIA:/path`. Text deliverables (scripts/copy) this user wants pasted inline, not as files — but slide **preview images** are fine as MEDIA. Send to the CURRENT chat, not a DM/other channel.

## Pitfalls

- **Quote-escaping breaks deck.js** — see the CRITICAL section above. This is the #1 way to blank the deck.
- **Page count is auto-derived from `secs.length`** — don't hand-edit `01 / 16`; adding an array item updates it.
- **Bounding-rect hides overflow** — probe scrollHeight/clientHeight of `.inner`, not the box rect.
- **Per-page transition null crash** — loop all slides in one synchronous `evaluate`, never `show(i)`+`await` per page.
- **Pages transient failure** — retry with empty commit, don't force-rebuild; it's infra not files.
- **Scoped-CSS class is the surgical fix** for a single overflowing slide (`.adv .feat{...}`), leaving already-approved slides untouched — safer than editing the shared `.feat` rule which would perturb every deck page.
- **Report honestly about pre-existing overflow you didn't cause.** If probing surfaces slides that already overflowed before your change (deep-linked to a prior theme edit), don't silently "fix" them and risk regressing an already-approved layout — tell the user the amount and offer to fix, rather than touching approved pages unasked. This user iterates step-by-step and reacts sharply to unrequested changes.
- **heredoc (`cat > x.js <<EOF`) can fail to write** in a shell affected by a prior `pkill`/kill signal (exit -15, empty file) — use `write_file` for probe/build scripts instead.

## Building a NEW deck.js from scratch (not editing an existing one)

When you author a brand-new `deck.js` (new `teach/` dir, new deck) rather than adding slides to one that already boots, two silent-blank traps bite:

- **Forgot the bootstrap call → `TOTAL SLIDES: 0`.** Defining `render()`, `show()`, `boot()` is not enough — nothing calls them at load. The overflow probe reports `TOTAL SLIDES: 0` and the page is blank with no JS error. **Always end deck.js with an explicit bootstrap:**
  ```js
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded", render);
  else render();
  ```
  If `TOTAL SLIDES: 0` but the file parses fine, this missing call is the cause 90% of the time.
- **deck.js markup class names must match index.html CSS class names exactly.** When you write the slide HTML and the theme CSS separately, it's easy to invent `.cnode/.cn/.ch` in the markup while the CSS defines `.clink/.cst/.ctt` (or `.case/.cmeta` vs `.ccard/.cimg/.cbody`). The slide renders but looks unstyled/broken. Before probing, cross-check every custom class you used in deck.js against the selectors defined in index.html's `<style>`; reconcile by editing deck.js to the CSS names (cheaper) or adding the missing CSS.
- **Any CSS class you use that isn't in index.html shows nothing.** New layout patterns (`.stats/.phases/.recap/.term.tall/.bg.end`) need matching rules added to index.html `<style>` — grep the deck.js for class names, diff against index.html selectors, add whatever's missing before deploy.
- **`data-bg` slots with no matching asset render as ugly gray boxes** (`.cimg{background-color:var(--bg2)}` fallback). This user hates 灰色空白. For placeholder case/showcase cards with no real image, use an inline gradient + a centered **line-style SVG icon** (NOT an emoji — see the Icons section below): a `.cimg` div with an inline `background:linear-gradient(...)` and a `<span class=cemo>` wrapping `${I.gyro}`, with `.cemo .ico{width:1em;height:1em;color:#fff}` and `.cemo{font-size:3.2vw}`.

## Adding real stock photos as slide backgrounds (多配图 / 找图)

When the user says 「多配一点图片，你去网上找」 — populate empty/placeholder slides with real high-res photos. Proven flow this session:

1. **Pick the high-impact slots first**, not every slide: the cover (full-bleed), each chapter divider, the project/intro slide, and any gradient-placeholder showcase/case cards. Content-dense slides (terminal demos, step rows, method chains) usually read better WITHOUT a busy photo — leave them clean.
2. **Source from Unsplash CDN by stable photo-ID** — no API key needed. `curl -sL "https://images.unsplash.com/photo-<ID>?w=1600&q=80&fm=jpg&fit=crop" -o img/<name>.jpg`. Download a themed batch in one `execute_code` loop (parallel `&` backgrounding is rejected by the terminal tool — loop sequentially in Python calling `terminal()` per file, capture the `%{http_code}` and assert `200`). Save to a `teach/img/` (or `ppt/img/`) dir, NOT `assets/` (keep them separate from the auto-fallback placeholders). Verify each is a real full-res JPEG: `PIL Image.open(f).size` should be ~1600px wide, not a tiny error page.
3. **Extend `applyBg` to accept a direct path** so slides can reference `bg:"img/cover.jpg"` instead of only the `assets/<name>` auto-probe. Add at the top of `applyBg`:
   ```js
   if(/\//.test(name) || /\.(jpg|jpeg|png|webp|svg)$/i.test(name)){
     el.style.backgroundImage = `url("${name}")`; return;
   }
   ```
   Then set each slide's `bg:"img/<name>.jpg"`. For inner `.cimg`/showcase cards, use `data-bg="img/<name>.jpg"` (resolved by the same `querySelectorAll("[data-bg]")` loop) and delete the old gradient+`<span class=cemo>` icon placeholder.
4. **Choose the overlay per layout for text legibility** — the `.bg::after` gradient is what keeps text readable over a photo:
   - Centered content (`.inner`, stats, project intro) → default `.bg::after` (top→bottom `rgba(11,11,16,.62)→.92`).
   - Left-aligned text or big chapter numbers → add `bgcls:"left"` (`.bg.left::after` = left→right `.35→.94`, so the right side stays dark under the text column).
   - End/bookend slides → keep the existing `bgcls:"end"` radial+vertical wash.
5. **Verify backgrounds actually applied** with the puppeteer probe: `getComputedStyle(bg).backgroundImage !== 'none'` per slide, plus `[data-bg]` elements — report which slide indices got a photo. Run the overflow probe too (adding a bg doesn't change layout height, but confirm zero regressions). No vision tool is reliably available here (the vision subagent may not return image content), so trust the darkening gradients + geometry rather than blocking on a visual read.
6. **Deploy + verify live**: push, wait ~50s for Pages, then `curl -o /dev/null -w "%{http_code}"` EACH `img/*.jpg` on the live URL (assert 200 — confirms Pages served the new dir), and re-run the live overflow/bg probe.

Pitfalls: stock space photos read as 偏写实太空摄影 — offer to swap for more 设计感/艺术感 shots if the user wants; don't assume the first batch is final. Point the user at specific slide names when asking which to change.

## Embedding real website screenshots (把网站截图插进 PPT)

When the deck references specific web pages (a course homepage, a tool's install page, a live demo) and the user wants **the actual site shown**, don't paste a raw screenshot flush against the slide — frame it.

> **This screenshot preference is one instance of the deck-wide de-boxing rule** (see the "De-boxing" section above): this user rejects visible frames/borders/rings on ANY component, screenshots included. The floating-with-hairline treatment below IS the de-boxed way to present a screenshot.

> ⚠️ **DESIGN CORRECTION — TWO rejections, current preferred style is the THIRD (proven across sessions):** this user rejected screenshot framing twice in a row. Learn the trajectory so you START at the right place, not iterate through the losers again:
> 1. ❌ Fake **Mac browser-window mockup** (traffic-light dots + URL bar) — 「不好看/cheap」.
> 2. ❌ **Gradient-ring `.shot` frame** (colored ring border via `background:linear-gradient(...)`+`padding:1.5px`) — 「线框还是丑」. **The colored ring border IS the "线框" this user hates.** Any visible frame/border/ring around a screenshot reads as ugly to this user.
> 3. ✅ **Linear/Framer-style FLOATING screenshot** — NO frame, NO colored ring, NO chrome. Just the raw screenshot floating on the dark canvas with: a **hairline white edge** (`rgba(255,255,255,.09)`, Linear's exact value — barely visible, just traces the screen outline), a **big soft diffuse drop-shadow** beneath, an **ambient color glow** blurred behind the image, and a **3D perspective tilt**. This is how Stripe / Linear / Framer actually present product screenshots (source: `popular-web-designs` skill, Linear "Image Treatment" section: screenshots float with `rgba(255,255,255,0.08)` border + subtle shadow, no heavy frame). **Default to this. Do not put ANY colored/visible border around a screenshot ever again unless the user explicitly asks for a frame.**

### ★ Preferred: Linear/Framer floating screenshot (no frame, ambient glow, 3D tilt)
```css
/* wrapper: owns the ambient glow + perspective stage; does NOT clip the shot */
.shotwrap{position:relative;perspective:2200px;padding:1.6vw 0}
.shotwrap::before{content:"";position:absolute;left:50%;top:46%;transform:translate(-50%,-50%);  /* color glow behind */
  width:88%;height:78%;border-radius:50%;z-index:0;pointer-events:none;
  background:radial-gradient(45% 50% at 50% 50%,rgba(91,155,255,.42),rgba(164,107,255,.26) 55%,transparent 75%);
  filter:blur(46px);opacity:.9}
/* the shot itself: pure — NO colored ring, only a hairline white edge + big soft shadow */
.shot{position:relative;z-index:1;border-radius:.9vw;overflow:hidden;
  border:1px solid rgba(255,255,255,.09);background:#0e0e15;
  box-shadow:0 40px 90px -30px rgba(0,0,0,.75),0 12px 30px -12px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.14)}
.shot img{display:block;width:100%;border-radius:.9vw;object-fit:cover;object-position:top center}
.shot .glow{position:absolute;inset:0;border-radius:.9vw;pointer-events:none;z-index:2;  /* faint top glass-highlight ON the image, not a border */
  background:linear-gradient(180deg,rgba(255,255,255,.08),transparent 14%);
  box-shadow:inset 0 -60px 80px -60px rgba(0,0,0,.55)}
.shot.tilt{transform:rotateX(4deg) rotateY(-7deg) rotateZ(.5deg);transform-style:preserve-3d}   /* lean toward content on the RIGHT */
.shot.tiltR{transform:rotateX(4deg) rotateY(7deg) rotateZ(-.5deg);transform-style:preserve-3d}  /* .flip layout: shot on LEFT, lean toward content on right */
.shot .tag{position:absolute;right:.9vw;bottom:.9vw;z-index:3;display:inline-flex;align-items:center;gap:.4vw;
  font-size:.76vw;font-weight:600;color:#fff;letter-spacing:.02em;background:rgba(11,11,16,.62);backdrop-filter:blur(10px);
  border:1px solid rgba(255,255,255,.12);border-radius:2vw;padding:.38vw .85vw;box-shadow:0 6px 18px rgba(0,0,0,.4)}
.shot .tag .dot{width:.42vw;height:.42vw;border-radius:50%;background:var(--green);box-shadow:0 0 8px var(--green)}
```
Markup — **wrap the shot in `.shotwrap`** (glow + perspective) and give it `.tilt` (or `.tiltR` in a `.flip` layout so it leans toward the copy):
```html
<div class="shotwrap">
  <div class="shot win tilt" style="height:34vh">
    <img src="img/hero-mantai.jpg" alt="...">
    <div class="glow"></div>
    <div class="tag"><span class="dot"></span>mantai.me</div>
  </div>
</div>
```
Tips: the URL pill uses a glowing green **dot** (not a globe icon) — cleaner. For a `.flip` layout (screenshot on the left, text on the right) use `.tiltR` so it tilts toward the text. Gallery shots (`.gallery .shot`) stay FLAT (a uniform-tilted 3-up row looks messy) — they still inherit the clean hairline border + shadow + `background:#0e0e15` automatically. **Verify** (no vision tool): `getComputedStyle(shot).backgroundImage` must be `none` (proves the colored ring is GONE — the #1 regression to check), `borderTopColor`≈`rgba(255,255,255,0.09)`, `transform` is a `matrix3d(...)` (tilt active), and `getComputedStyle(shotwrap,'::before').filter`==`blur(46px)` (glow present). Live-grep that the old `padding:1.5px` gradient-ring marker is **gone** and `shotwrap`/`rotateX` are present.

### (Disfavored) Gradient-ring `.shot` frame — rejected, reference only
Rejected as 「线框还是丑」. A screenshot on a colored gradient ring (`background:linear-gradient(135deg,rgba(91,155,255,.5)...)`+`padding:1.5px`+`::before` top-light mask). Any visible ring/border is the problem. Retained only so you recognize and REPLACE it, never author it fresh.

### ★★ Keep the ORIGINAL aspect ratio — do NOT crop (保持原有比例不要截断)

**This user explicitly wants screenshots shown WHOLE, uncropped** — 「保持原有比例不要截断，完整放到 ppt 里」. `object-fit:cover` crops the bottom off and will be rejected. Use **`object-fit:contain` on a dark card** so the full image shows, letterboxed:
```css
.shot.win{display:flex;background:linear-gradient(135deg,rgba(91,155,255,.45),rgba(164,107,255,.4))}
.shot.win img{width:100%;height:100%;object-fit:contain;background:#0e0e15}   /* fixed-height viewport, whole image */
.gallery .shot img{width:100%;height:auto;max-height:30vh;object-fit:contain;background:#0e0e15}  /* natural height */
```
Trade-off: `contain` letterboxes. To keep letterbox negligible, **make all images in a row a consistent ~1.5 landscape ratio** (see slicing below) — then contain fits almost edge-to-edge.

### Capturing + slicing screenshots (multiple shots, natural ratio)

When the user wants **more screenshots** 「官网那些截图多一点」, capture both a viewport hero AND full-page, then slice the long page into section bands:
1. **Capture with puppeteer at retina** (`deviceScaleFactor:2`, `waitUntil:'networkidle2'`, `setTimeout 2500ms`). Grab BOTH a **viewport hero** (`fullPage:false` → 2880×1800, clean 16:10, complete top-of-page framing — best for a `.shot.win` beside copy) AND a **full-page** capture (`fullPage:true`) for slicing. To trigger lazy sections before a full-page shot, auto-scroll to the bottom in steps then back to top.
2. **Slice the long full-page image into meaningful section bands with PIL** — a 2880×22030 landing page can't show whole on one slide. Get section boundaries via puppeteer `document.querySelectorAll('h2')` → each heading's `getBoundingClientRect().top + scrollY` (CSS px; ×dpr for image px). Then `im.crop((0, top*dpr, W, bottom*dpr)).save(...)`. **Text-matching headings by string is fragile — dump the h2 tops as data first, then crop by pixel coordinate** (don't try to match Chinese heading text inside `page.evaluate`). Pitfall: dark-themed sites have NO flat pixel bands, so gap-detection by row-variance finds nothing — use the heading-coordinate method, not pixel-gap scanning.
3. **For a multi-up gallery, re-slice to a CONSISTENT ~1.5 landscape ratio.** Raw section slices vary wildly (a 2-card mentor row is ratio 2.5 wide, a 3-card case grid is 0.69 tall); mixing them in one `contain` gallery makes some tiny with huge letterbox. Re-crop each to a fixed height (`sl(css_top, css_h≈900–960, name)`) so all land at ratio ~1.5–1.6 — then the gallery looks uniform and near-edge-to-edge even with `contain`.
4. **Sanity-check each shot isn't blank** (no vision tool here): PIL-sample ~2000 random pixels, assert `len(set(pixels)) > ~100` (rich color = real render). uniq < ~30 = page didn't load → longer wait / check URL.
5. **Layout patterns:** hero-beside-copy = `.sitegrid{grid-template-columns:1.15fr .85fr}` (add `.flip` to swap sides) with a `.sinfo` column (reuse `.chwill` checklist or a `.term`+`.callout` for density); multi-shot row = `.gallery.g3{grid-template-columns:1fr 1fr 1fr}` with a `.cap` caption under each. Place each shot on the contextually-right slide (homepage → intro slide after cover; install page → beside the install terminal demo), NOT a generic dump.
6. **A full-bleed screenshot background** is available via `.bg.shotbg::after{background:linear-gradient(180deg,rgba(11,11,16,.55),rgba(11,11,16,.82) 60%,rgba(11,11,16,.95))}` — darker wash so overlaid text stays legible over a busy screenshot.
7. **Verify frame CSS actually rendered** (substitute for eyeballing): for the ✅ floating style, puppeteer `getComputedStyle(shot)` — assert `backgroundImage`==`none` (the colored ring is GONE — #1 regression check), `borderTopColor`≈`rgba(255,255,255,0.09)`, `boxShadow` present (big soft shadow), `transform` is `matrix3d(...)` (tilt active), and `getComputedStyle(shotwrap,'::before').filter`==`blur(46px)` (ambient glow). Plus `.shot img` `naturalWidth/Height` (full-res loaded) and displayed `dw/dh` (confirm the contain ratio matches source, not cropped).
8. **Clean up unused captures before commit** — the `full-*.jpg` slicing source (can be 3+ MB) and any discarded section crops. Grep deck.js for `img/*.jpg` references and `rm` anything not referenced, so the repo stays lean.
9. **Deploy + verify live**: `curl -s -o /dev/null -w "%{http_code}"` each `img/*.jpg` on Pages (assert 200), and grep live deck.js for the new markers (`shotwrap`, `shot win tilt`, `tiltR`, `gallery g3`, section-slice filenames) — plus grep that any OLD disfavored markers are **gone**: `bchrome` (browser-chrome) and `padding:1.5px` (gradient-ring border) should both return 0 if you replaced them.

### (Disfavored) Original browser-chrome recipe — reference only

1. **Capture with puppeteer at retina**, not the browser-navigate snapshot tool: `deviceScaleFactor:2`, `waitUntil:'networkidle2'`, then `await new Promise(r=>setTimeout(r,2500))` before `screenshot` so lazy content/fonts settle. Save JPEG q≈88 to the deck's `img/` dir. A viewport shot (default 1440×900 → 2880×1800 file) grabs the hero/top of the page — usually what you want.
2. **Sanity-check the shot isn't a blank/error page** before trusting it (no vision tool here): open with PIL, sample ~2000 random pixels, assert `len(set(pixels)) > ~100` (rich color variety = real render) and note the avg RGB. A near-uniform image (uniq < ~30) means the page didn't load — retry with a longer wait or check the URL.
3. **Add a `.browser` chrome component to index.html `<style>` once:**
   - `.browser{border-radius:1vw;overflow:hidden;border:1px solid var(--hair);background:var(--bg2);box-shadow:0 26px 60px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.08)}`
   - `.bchrome` = flex bar with `.bdots i` (three 0.72vw circles colored `#FF5F57/#FEBC2E/#28C840`) + a `.burl` pill (`flex:1`, monospace-ish, `overflow:hidden;white-space:nowrap`) holding a `${I.globe}` icon + the URL text.
   - `.bshot{display:block;width:100%;object-fit:cover;object-position:top center}` — set an explicit `height:` (inline or via a `.sitegrid` rule) so it crops predictably.
   - For a screenshot-beside-copy layout: `.sitegrid{display:grid;grid-template-columns:1.25fr .75fr;gap:2.2vw;align-items:center}` with a `.sinfo` text column (reuse a `.chwill` glass checklist on the side for density).
4. **Place each shot on the contextually-right slide**, not a generic gallery: the course homepage → a dedicated intro slide right after the cover (\"我们从这里出发\"); a tool's install page → embedded on the slide that teaches installing that tool (right under the terminal demo, before the callout). Reference the real URL in the `.burl` so it doubles as instruction.
5. **Watch overflow on the install slide** — terminal demo + a 22vh browser shot + a callout can approach the 900px/56.25vw ceiling. Cap the embedded `.bshot` height (`height:22vh` inline) and re-run the overflow probe; this session it fit at zero overflow but it's the tightest page.
6. **Deploy + verify the images are live**: `curl -s -o /dev/null -w \"%{http_code} %{size_download}\"` each `img/site-*.jpg` on the Pages URL (assert 200 + non-trivial byte size), and grep live deck.js for the `class=\"browser` / `site-<name>` markers.

## De-boxing: kill card containers, use hairline dividers (「全部的框都改，能不用框尽量不用，选择细线分割」)

**This user's standing aesthetic is Linear-flat: content sits DIRECTLY on the dark canvas, separated by hairline lines — NOT wrapped in cards.** This is the SAME preference behind the screenshot-frame rejections above (no visible frames/rings), now extended to every component. When the user says 「去框 / 能不用框尽量不用 / 用细线分割 / 太多卡片」, or when you're building a new deck, **default to flat + hairlines from the start** — don't ship boxed cards and wait to be told.

**What counts as a \"框\" to strip** (any decorative container): `background:var(--card)` / any fill, `border:1px solid var(--hair)`, `border-radius`, `backdrop-filter:blur`, and the big `box-shadow:...rgba(0,0,0,.4-.5)` drop-shadow. Icon \"magnet tiles\" (a tinted rounded box behind an SVG icon) also count — strip them so the **colored line-icon stands alone**.

**The de-box transform, per layout type:**
- **Horizontal grid** (roadmap 5-col, feats 4-col, stats 4-col, recap 3-col): `gap:0` + `.cell:not(:last-child){border-right:1px solid var(--hair)}` → vertical hairlines between columns. Add horizontal breathing padding (`padding:.4vw 1.4vw`).
- **Vertical stack** (step rows, checklist items): `gap:0` + `.item:not(:last-child){border-bottom:1px solid var(--hair)}` → horizontal hairlines between rows.
- **2×2 grid** (skill wall): a cross of hairlines — `nth-child(odd){border-right}` (left column) + `nth-child(n+3){border-top}` (bottom row). Verified geometry: card0 br=1/bt=0, card1 br=0/bt=0, card2 br=1/bt=1, card3 br=0/bt=1.
- **Two-column compare** (痛点 vs 方案): drop both tinted panels, `gap:0` + `.left-col{border-right:1px solid var(--hair)}` — keep the colored ✕/✓ list markers + colored headings for the semantics (color survives, the box dies).
- **Callout / tip bar**: replace the tinted box with a **left accent bar** — `border-left:2px solid <semantic-color>`, `padding:.4vw 0 .4vw 1.2vw`, no bg. `.warn` variant just changes `border-left-color`.
- **Side checklist** (chapter `.chwill`): `border-left:1px solid var(--hair)` on the whole list + `li:not(:last-child){border-bottom:1px solid var(--hair)}` between items.
- **Pills/chips/badges** (meta chips, chapter trail, phase pills): strip the pill outline, lay them inline separated by `border-right:1px solid var(--hair)` + `padding-right`. Keep only the text (colored where it carried meaning).
- **Nav buttons**: from white circle buttons → ghost `background:transparent;border:none;opacity:.55` chevrons that brighten on hover. Functional chrome should also go flat for consistency.

**Keep as surfaces (functional, not decorative):** terminal/file-tree code panels need a dark fill to read code (Linear itself keeps code blocks) — but strip their heavy border + big shadow, leave just `background:#07070c;border-radius:.8vw` and the `.bar` bottom-hairline. Screenshots keep the approved Linear floating treatment (hairline white edge + soft shadow + tilt). Labels overlaid ON a photo (`.cbadge`) keep a bg for legibility.

**Verify de-boxing rendered (no vision tool):** puppeteer `getComputedStyle` on a sample of each card-family class — assert `backgroundColor`==`rgba(0, 0, 0, 0)` (transparent, box gone), `boxShadow`==`none`, and the divider border is present where expected (`borderRightWidth`/`borderBottomWidth`==`1px` on the right cells). Then the usual overflow probe (de-boxing usually REDUCES height, but confirm zero regressions) + live-grep for the new `border-right:1px solid var(--hair)` markers being present and old `background:var(--card);...border-radius` card declarations being **0**.

**Pitfall — batch the strip, don't hand-edit 15 slides.** These are all CSS-class edits in index.html's `<style>`; one `patch` per class-family (or a V4A multi-hunk patch) flips the whole deck at once. The slide markup in deck.js does NOT change — you're restyling the shared classes, so every slide using them updates together.

## Icons: use line-style SVG, NOT emoji (用户明确讨厌 emoji 当图标)

**This user rejects decorative emoji as card/step/feature icons** — 「不要 emoji，你去找一些图标来做，做的细致好看一点，精致」. On new decks, ship a hand-authored **inline line-style SVG icon set** from the start; on existing decks that use emoji icons (📦🧩⚡🚀🏆 / 📕🎬🔍🎨 / 🗣️🧠📌 / 📡🃏📰🖼️), replace them proactively — don't wait to be told.

Full ready-to-adapt library (16 UI icons + 3 case placeholders), the `.ico{width:1em}` sizing trick, per-`:nth-child` accent tinting, the "magnet tile" container CSS, the grep-and-replace recipe, and — importantly — how to **verify icons render correctly via browser-console `getBBox()` geometry when no vision tool is available** (the vision subagent route may not actually return image content here) all live in `references/svg-icon-set.md`. Load it whenever a deck needs icons. Key rule captured there: **keep `✓` and `→`** (terminal checks / flow arrows are legit typographic UI, not the emoji to strip).

**Write large deck.js in chunks:** a full deck.js can exceed the ~8K-token tool-call limit and stall the stream. Write the render/boot scaffold + first 2 slides with `write_file`, then append each batch of 2–4 slides with `patch` (insert before the `// ===== 渲染 =====` marker). The patch auto-lint catches quote-escaping per batch.
