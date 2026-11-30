# Website Mirroring → GitHub Pages (scrape & self-host a third-party site)

> **Where this lives:** demoted from the former `website-mirror` skill into
> `static-page-github-pages`. Same umbrella class — "publish a static site to
> GitHub Pages" — but with a different **input**: you are *scraping* an
> existing third-party site instead of authoring a page. All the deploy /
> verify / token-redaction rules in the parent SKILL.md also apply here; this
> reference covers the scrape + asset-fix workflow and the pitfalls specific to
> self-hosting someone else's frontend.

## When to use

- User wants to embed a site that blocks iframes — mirror it and embed the mirror.
- User wants to preserve/study a site's source.
- User wants a self-hosted demo of a third-party site.

## Step-by-step

### 1. Grab HTML, JS, CSS

```bash
curl -s https://example.com/ -o index.html

# Find asset references
grep -o 'src="[^"]*\.js[^"]*"' index.html
grep -o 'href="[^"]*\.css[^"]*"' index.html
# e.g. /assets/js/scripts.js?v=4.4.1
#      /assets/css/styles.css?v=4.4.1

curl -s "https://example.com/assets/js/scripts.js?v=4.4.1" -o scripts.js
curl -s "https://example.com/assets/css/styles.css?v=4.4.1" -o styles.css
```

### 2. Format minified files (optional but useful)

```bash
npm install -g prettier
prettier --write scripts.js styles.css
# scripts.js: ~6K lines → ~50K lines after formatting
```

### 3. Find ALL referenced assets in JS/CSS

```bash
# 3D models
grep -o '"assets/models/[^"]*\.glb"' scripts.js | tr -d '"' | sort -u

# Fonts (check CSS @font-face)
grep -o 'url([^)]*\.woff2[^)]*)' styles.css | tr -d 'url(")'

# JSON data files
grep -o "'[^']*': '/[^']*\.json'" scripts.js

# Images
grep -o '/assets/images/[^"]*' index.html | sort -u
```

### 4. Download all assets preserving directory structure

```bash
mkdir -p assets/models assets/fonts assets/images/icons assets/json

# GLB models (or whatever asset type)
while IFS= read -r path; do
  curl -s "https://example.com/$path" -o "$path"
done < <(grep -o 'assets/models/[^"]*\.glb' scripts.js | sort -u)

# Fonts — watch for special chars in filename (encode brackets)
# "DINish[slnt,wdth,wght].woff2" needs URL encoding:
curl -s "https://example.com/assets/fonts/DINish%5Bslnt%2Cwdth%2Cwght%5D.woff2" \
     -o "assets/fonts/DINish[slnt,wdth,wght].woff2"
```

### 5. Fix asset paths in index.html

Change absolute server paths → relative local paths:

```bash
# CSS and JS
sed -i 's|href="/assets/css/styles.css?v=.*"|href="styles.css"|g' index.html
sed -i 's|src="/assets/js/scripts.js?v=.*"|src="scripts.js"|g' index.html

# Images
sed -i 's|src="/assets/images/|src="assets/images/|g' index.html
sed -i 's|href="/assets/images/favicon.png"|href="assets/images/favicon.png"|g' index.html

# Dynamic paths set in window.paths or similar JS config
sed -i "s|'easings': '/assets/json/easings.json'|'easings': 'assets/json/easings.json'|g" index.html

# External API endpoints — keep pointing to origin (don't try to self-host dynamic APIs)
sed -i "s|'demos': '/documentation-demos'|'demos': 'https://example.com/documentation-demos'|g" index.html
```

### 6. Deploy to GitHub Pages

```bash
cd /path/to/repo
git add -A
git commit -m "feat: fully self-hosted mirror with all assets"
git push origin master   # NOTE: old repos use 'master' not 'main'

# Trigger deploy if Pages doesn't auto-rebuild
gh api -X POST repos/OWNER/REPO/pages/builds

# Check build status
gh api repos/OWNER/REPO/pages/builds --jq '.[0] | {status, updated_at}'
```

### 7. Verify

```bash
curl -sI https://owner.github.io/repo/ | grep -E 'HTTP|last-modified'
# HTTP/2 200 = good
# last-modified should match your push time
```

## Pitfalls

- **Draco-compressed GLB models won't load without the decoder** — Three.js `DRACOLoader` calls `setDecoderPath('./assets/draco/')` (or similar) at init. If that directory is missing, ALL models silently fail to load (canvas renders but stays empty). Search `scripts.js` for `setDecoderPath` to find the expected path, then download the four decoder files from the matching Three.js version on unpkg:
  ```bash
  VER=$(grep -o '"three".*"[0-9.]*"' package.json | grep -o '[0-9.]*$')
  BASE="https://unpkg.com/three@${VER}/examples/jsm/libs/draco"
  mkdir -p assets/draco
  for f in draco_decoder.js draco_decoder.wasm draco_wasm_wrapper.js draco_encoder.js; do
    curl -sL "$BASE/$f" -o "assets/draco/$f"
  done
  ```
  If no `package.json`, check the `scripts.js` file header comments for the Three.js version (e.g. `three.js r172` → use `0.172.0`).

- **Debugging blank canvas (models not visible)** — Canvas + WebGL being active does NOT mean models loaded. Use this console sequence to diagnose:
  1. `fetch('assets/models/module-animate-01.glb').then(r => r.ok + ' ' + r.status)` — verifies model files are reachable (200 = files present, models exist on disk).
  2. `typeof window.paths` — check if the JS config object initialized (if undefined, JS crashed before it ran).
  3. `document.getElementById('renderer')` — if canvas element exists AND WebGL context is active (`canvas.getContext('webgl2') !== null`), the renderer is alive but models aren't loading.
  4. Intercept XHR before scrolling/interacting: `const _orig = XMLHttpRequest.prototype.open; window._xhrLog=[]; XMLHttpRequest.prototype.open = function(m,u,...r){window._xhrLog.push(u);return _orig.call(this,m,u,...r);}` — then scroll; check `window._xhrLog` for `.glb` requests.
  5. If files are reachable (step 1 = 200) but no XHR to `.glb` files → loader errored silently on init. **Most likely cause: missing Draco decoder.** Check `setDecoderPath` in scripts.js and confirm that directory exists.
  6. Add error intercept to catch suppressed errors: `window._errs=[]; window.addEventListener('error',e=>window._errs.push(e.message+' @'+e.lineno))`.

- **Font filenames with brackets** — `DINish[slnt,wdth,wght].woff2` needs URL encoding (`%5B` / `%5D` / `%2C`) in the curl URL, but save to disk with the original filename. Shell globs will expand brackets otherwise — quote the path.

- **GitHub Pages may not auto-trigger on push** — use `gh api -X POST repos/.../pages/builds` to force a rebuild.

- **Pages serves stale cache** — `last-modified` in curl headers tells you which version is live. Wait for it to match your commit time before declaring success.

- **scripts.js 1.6MB+ causes browser timeout** — normal; the page will still load, just slowly. Don't mistake slow load for broken.

- **Dynamic demo content (e.g. `/documentation-demos`)** — these are server-rendered or API-driven, NOT static files. You cannot mirror them by downloading. Keep them pointing to the origin, or accept they won't work in the mirror.

- **`window.paths` config** — many sites set asset paths in a `window.paths = {}` block inside `index.html`. These need manual patching, not just regex on `<link>` / `<script>` tags. Search the HTML for `window.paths` or similar.

- **Old repos default branch is `master` not `main`** — `git push origin main` will fail with "src refspec main does not match any". Check with `git branch` first.

- **GitHub Pages build state** — `gh api repos/OWNER/REPO/pages` shows current state. `gh api repos/OWNER/REPO/pages/builds` shows build history. `status: "built"` with old `updated_at` means the new push hasn't deployed yet.

## What can and can't be mirrored

| Asset type | Can mirror | Notes |
|-----------|-----------|-------|
| HTML/JS/CSS | ✅ | Download, format, fix paths |
| Fonts (.woff2) | ✅ | Usually freely downloadable |
| Images/SVG | ✅ | Simple curl |
| 3D models (.glb/.gltf) | ✅ | Binary files, just curl — but if Draco-compressed, also need `assets/draco/` decoder files (see pitfalls) |
| JSON data files | ✅ | Static, curl works |
| Server-rendered pages | ❌ | Need a backend |
| API endpoints | ❌ | Dynamic, can't self-host |
| Auth-gated content | ❌ | Need credentials |
| WebSocket / SSE | ❌ | Real-time, not static |
