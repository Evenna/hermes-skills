# HTML Slide Deck — Scene Photo Insertion (Evans Pattern)

## Context
Evans 毕业答辩 PPT is an HTML slide deck (1920×1080 absolute-positioned `.slide-container`).
Slides live in `/root/evans-home/deck/`, served via GitHub Pages.
A `nav.html` inlines all slides via a Python body-extraction script.

## ⚠️ CRITICAL: nav.html Path Pitfall

**nav.html lives inside `deck/` — do NOT add `deck/` prefix to asset paths.**

When nav.html is at `deck/nav.html` and inlines content from slides that reference `assets/sc1.png`, those paths are correct AS-IS. The common mistake is "fixing" them to `deck/assets/sc1.png`, which creates `deck/deck/assets/sc1.png` — broken.

**Correct path in inlined nav.html content:** `assets/sc1.png` (and `chrome.css`)
**Wrong (double-deck):** `deck/assets/sc1.png` → resolves to `deck/deck/assets/sc1.png` → 404

Diagnose with Puppeteer:
```javascript
const failed = [];
page.on('requestfailed', req => failed.push(req.url()));
await page.goto(url, {waitUntil:'networkidle0'});
console.log('failed:', failed);  // Shows exact broken URLs
```

Also check: `getComputedStyle(document.documentElement).getPropertyValue('--accent')` — if empty, chrome.css isn't loading (same path issue).

---

## Photo Insertion CSS Patterns

### Full-bleed background — higher opacity for impact (recommended 0.30–0.38)
```html
<!-- Insert as FIRST child of .slide-container -->
<div style='position:absolute;inset:0;overflow:hidden;z-index:0'>
  <img src='assets/sc1.png' style='width:100%;height:100%;object-fit:cover;opacity:0.38;display:block;filter:grayscale(20%)'>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0.55) 0%,rgba(10,10,10,0.25) 40%,rgba(10,10,10,0.55) 70%,rgba(10,10,10,0.85) 100%)'></div>
</div>
```

### Right-side large panel (atmospheric, fades left — 720px wide for big impact)
```html
<div style='position:absolute;right:0;top:0;width:720px;height:1080px;overflow:hidden;z-index:0'>
  <img src='assets/sc3.png' style='width:100%;height:100%;object-fit:cover;object-position:center;opacity:0.45;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(to right,rgba(10,10,10,1) 0%,rgba(10,10,10,0.5) 45%,rgba(10,10,10,0.1) 100%)'></div>
</div>
```

### Right-side decorative strip (narrower, fades left)
```html
<div style='position:absolute;right:0;top:0;width:480px;height:1080px;overflow:hidden;z-index:0'>
  <img src='assets/sc2.png' style='width:100%;height:100%;object-fit:cover;opacity:0.55'>
  <div style='position:absolute;inset:0;background:linear-gradient(to right,#0A0A0A 0%,rgba(10,10,10,0.4) 60%,rgba(10,10,10,0) 100%)'></div>
</div>
```

### Two-column split background (one photo per column)
```html
<!-- Left column photo (fades toward center) -->
<div style='position:absolute;left:0;top:0;width:960px;height:1080px;overflow:hidden;z-index:0'>
  <img src='assets/sc4.png' style='width:100%;height:100%;object-fit:cover;opacity:0.18;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(to right,rgba(10,10,10,0.2) 40%,rgba(10,10,10,0.85) 100%)'></div>
</div>
<!-- Right column photo (fades toward center) -->
<div style='position:absolute;left:960px;top:0;width:960px;height:1080px;overflow:hidden;z-index:0'>
  <img src='assets/sc9.png' style='width:100%;height:100%;object-fit:cover;opacity:0.18;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(to left,rgba(10,10,10,0.2) 40%,rgba(10,10,10,0.85) 100%)'></div>
</div>
```

### Horizontal band (top or bottom — cinematic letterbox effect)
```html
<!-- Top band -->
<div style='position:absolute;left:0;top:0;width:1920px;height:280px;overflow:hidden;z-index:0'>
  <img src='assets/sc4.png' style='width:100%;height:100%;object-fit:cover;object-position:center 40%;opacity:0.35;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0.4) 0%,rgba(10,10,10,0.9) 100%)'></div>
</div>
<!-- Bottom band -->
<div style='position:absolute;left:0;bottom:0;width:1920px;height:260px;overflow:hidden;z-index:0'>
  <img src='assets/sc9.png' style='width:100%;height:100%;object-fit:cover;object-position:center 60%;opacity:0.32;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0.9) 0%,rgba(10,10,10,0.35) 100%)'></div>
</div>
```

### In-cell image replacing an image-placeholder (16:9 card slot)
```html
<!-- Replaces: <div class="image-placeholder" ...> ... </div> -->
<div style='position:absolute; left:80px; top:280px; width:566px; height:318px; z-index:5; overflow:hidden;'>
  <img src='assets/sc5.png' style='width:100%;height:100%;object-fit:cover;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0) 60%,rgba(10,10,10,0.6) 100%)'></div>
</div>
```

## Opacity Guide

| Usage | opacity | Effect |
|-------|---------|--------|
| Full-bleed, high impact | **0.48–0.65** | Rich cinematic texture; use gradient overlay to keep text readable |
| Full-bleed, subtle texture | 0.30–0.38 | Visible but safe for text-heavy slides |
| Decorative side strip | 0.55–0.72 | Strong atmosphere; left half of slide stays text-readable |
| Large atmospheric panel (720px+) | 0.55–0.65 | Cinematic; fade gradient handles text zone |
| In-cell card image | 1.0 (no opacity, use gradient) | Sharp image with bottom fade |
| Two-column bg texture | 0.35–0.45 | Adds depth; use fade gradients at seam |
| Horizontal band (top/bottom) | 0.45–0.58 | Edge texture; middle of slide stays dark |
| Cover tiled background (3 photos) | 0.50–0.55 each | Collage effect; center area cleared for hero hardware photo |

⚠️ **Never start at 0.18–0.22 for scene photos.** That range looks invisible/cheap. Evenna always asks to raise opacity when starting there. Default to 0.45+ and let gradient overlays handle text legibility.

**User preference note:** Evenna explicitly prefers photos「不用那么淡，高级一点」AND「再亮一点，多一点」(not so faint, more premium; bright and plentiful). Photos should sit at **0.40–0.65 for backgrounds and side panels**. The 0.18–0.22 range feels cheap and invisible — never use it as a default. When the user says images look faint, batch-raise ALL page opacities at once (see batch-raise pattern below), not page-by-page.

## Slide Selection Strategy

When choosing WHICH slides to add photos to:
- **Don't add to slides with dense content** (3+ columns of small text, tables, code blocks) — photos will compete
- **Best candidates:** Title/cover slides, single-quote slides, 2-column narrative slides, closing/thanks
- **Avoid adding to:** Exhibition/demo slides with specific screenshot placeholders (user may want those blank for actual screenshots)
- **Good effect combos:** Full-bleed on closing/thesis page; side-panel on question/research pages; horizontal bands on contribution summaries

## Workflow for Inserting Multiple Photos in Parallel

When inserting photos into 3+ slides, use `delegate_task` with independent subagents (max 3 concurrent):

```python
tasks = [
  {"goal": "Edit slide A: insert photo at ...", "toolsets": ["file"]},
  {"goal": "Edit slide B: insert photo at ...", "toolsets": ["file"]},
  {"goal": "Edit slide C: restore placeholder / edit ...", "toolsets": ["file"]},
]
# All 3 run in parallel, finish together
# For 5 slides: split into two batches of 3+2
```

Each subagent gets `context` with: slide dimensions (1920×1080), z-index rules (photos z-index:0, text z-index:10), the exact CSS pattern to use, and which photo file to insert.

## Rebuilding nav.html (Python body-extraction)

After editing individual slide HTML files, regenerate nav.html with this script. **Run from the repo root (`/root/evans-home`)**, output to `deck/nav.html`.

```python
import os, re

# Verify actual filenames FIRST: ls deck/*.html
slides = ["01-cover.html", "02-thesis.html", ...]  # use ACTUAL filenames from ls

deck_dir = "deck"

def extract_body(html):
    m = re.search(r'<body[^>]*>(.*?)</body>', html, re.S|re.I)
    return m.group(1).strip() if m else html

def get_label(html, fname):
    m = re.search(r'data-screen-label="([^"]+)"', html)
    if m: return m.group(1)
    m2 = re.search(r'<title>([^<]+)</title>', html, re.I)
    return m2.group(1).strip() if m2 else fname

cards = []
for fname in slides:
    path = os.path.join(deck_dir, fname)
    if not os.path.exists(path): continue
    html = open(path, encoding='utf-8').read()
    body = extract_body(html)
    body = re.sub(r'<script[^>]*cloudflare[^>]*>.*?</script>', '', body, flags=re.S|re.I)
    cards.append((get_label(html, fname), body))
```

nav.html CSS — scale each 1920px slide to fit viewport:
```css
.slide-viewport { position:relative; width:100%; aspect-ratio:16/9; overflow:hidden; }
.slide-scaler { position:absolute; top:0; left:0; width:1920px; height:1080px; transform-origin:top left; }
```

nav.html JS:
```javascript
function resizeAll(){
  document.querySelectorAll('.slide-viewport').forEach(function(vp){
    var s = vp.offsetWidth/1920;
    vp.querySelector('.slide-scaler').style.transform='scale('+s+')';
    vp.style.height=(1080*s)+'px';
  });
}
window.addEventListener('resize', resizeAll);
resizeAll();
```

**CSS reference path in nav.html:** `<link rel="stylesheet" href="chrome.css">` (NOT `deck/chrome.css` — nav.html IS in deck/)

## Batch Opacity Raise Pattern

When the user says photos look too faint ("再亮一点"), don't edit pages one-by-one. Use a Python script to raise ALL scene photo opacities across all modified slides at once:

```python
import os, re

# Files that have scene photos
slide_files = [
    'deck/02-thesis.html',
    'deck/03-background.html',
    'deck/04-question.html',
    'deck/13-scenes.html',
    'deck/14-reflection.html',
    'deck/15-contribution.html',
    'deck/16-closing.html',
]

def raise_opacity(html):
    # Raises all opacity values below 0.40 to the 0.45–0.65 range
    # Regex matches opacity:0.XX in style attributes
    def replacer(m):
        val = float(m.group(1))
        if val < 0.35:
            new_val = min(val * 1.8, 0.65)  # scale up proportionally
            return f'opacity:{new_val:.2f}'
        return m.group(0)
    return re.sub(r'opacity:(0\.\d+)', replacer, html)

for fpath in slide_files:
    html = open(fpath).read()
    new_html = raise_opacity(html)
    open(fpath, 'w').write(new_html)
    print(f'Updated: {fpath}')
```

After running, regenerate nav.html and push.

## Cover Slide: Three-Photo Tiled Background Pattern

For a rich cover slide, use three scene photos as a tiled background collage + hardware photo as a center hero:

```html
<!-- Background tile: full-bleed dark overlay -->
<div style='position:absolute;inset:0;background:#0A0A0A;z-index:0'></div>

<!-- Left photo: full height, 60% width, fades right -->
<div style='position:absolute;left:0;top:0;width:1152px;height:1080px;overflow:hidden;z-index:1'>
  <img src='assets/sc1.png' style='width:100%;height:100%;object-fit:cover;opacity:0.55;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(to right,rgba(10,10,10,0.1) 40%,rgba(10,10,10,0.95) 100%)'></div>
</div>

<!-- Top-right photo: upper 55% of right 55% -->
<div style='position:absolute;right:0;top:0;width:1056px;height:594px;overflow:hidden;z-index:1'>
  <img src='assets/sc5.png' style='width:100%;height:100%;object-fit:cover;opacity:0.50;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0) 30%,rgba(10,10,10,0.9) 100%)'></div>
  <div style='position:absolute;inset:0;background:linear-gradient(to left,rgba(10,10,10,0) 40%,rgba(10,10,10,0.85) 100%)'></div>
</div>

<!-- Bottom-right photo: lower 55% of right 55% -->
<div style='position:absolute;right:0;bottom:0;width:1056px;height:594px;overflow:hidden;z-index:1'>
  <img src='assets/sc8.png' style='width:100%;height:100%;object-fit:cover;opacity:0.50;display:block'>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0.9) 0%,rgba(10,10,10,0) 60%)'></div>
  <div style='position:absolute;inset:0;background:linear-gradient(to left,rgba(10,10,10,0) 40%,rgba(10,10,10,0.85) 100%)'></div>
</div>

<!-- Center hardware hero photo (e.g. hw2 device shot) -->
<div style='position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:680px;height:382px;overflow:hidden;z-index:3;border:1px solid rgba(255,255,255,0.15)'>
  <img src='assets/hw2.png' style='width:100%;height:100%;object-fit:cover;display:block;filter:brightness(1.1)'>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,0) 60%,rgba(10,10,10,0.6) 100%)'></div>
</div>
```

## ZIP Import Workflow

When the user sends a `.zip` containing original PPT/HTML slides for the deck:

1. Unzip to `/tmp/ppt_work/`: `unzip file.zip -d /tmp/ppt_work/`
2. Check what's inside: `ls /tmp/ppt_work/*/`
3. Copy HTML files to `deck/`: `cp /tmp/ppt_work/**/*.html /root/evans-home/deck/`
4. Fix CSS reference paths: all slides should use `chrome.css` (NOT `../assets/chrome.css` or absolute paths)
   ```bash
   cd /root/evans-home/deck
   sed -i 's|../assets/chrome\.css|chrome.css|g; s|/root/.*chrome\.css|chrome.css|g' *.html
   ```
5. Verify actual filenames: `ls deck/*.html | sort` — don't assume names from the zip
6. Regenerate nav.html (see Python script below) — inlines all slides in order

## Pitfalls

- **⚠️ `chrome.css` sets `body { overflow: hidden }`** — nav.html must override this with `overflow:auto!important` on the `<body>` tag, otherwise the page cannot scroll between slides. Add to nav.html's `<style>` block:
  ```css
  body { overflow: auto !important; height: auto !important; }
  ```

- **⚠️ DOUBLE-DECK PATH BUG (most common):** nav.html is inside `deck/`. Image paths in inlined content must be `assets/sc1.png` NOT `deck/assets/sc1.png`. The latter becomes `deck/deck/assets/sc1.png` → 404. Same for `chrome.css` vs `deck/chrome.css`. Diagnose with Puppeteer `requestfailed` listener.

- **Always verify actual slide filenames** before generating nav.html — filenames in the deck dir may differ from expected (e.g. `05-framework.html` not `05-research.html`). Run `ls deck/*.html` first.

- **Photo z-index must be 0**, all text z-index must be ≥ 10. If text disappears after insert, check z-index.

- **Insert photo div as FIRST child** of `.slide-container` for decorative/bg use, or REPLACE the `image-placeholder` div for card slots. Never insert after chrome-bottom.

- **GitHub Pages cache lag** — after push, CDN may be 5–15 min stale. Use local server + Puppeteer screenshot to confirm visually immediately. Start `python3 -m http.server 8090` (background=true), then `page.goto('http://localhost:8090/deck/nav.html')`.

- **Strip Cloudflare beacon script** from inlined body — otherwise nav.html makes Cloudflare analytics calls for every inlined slide.

- **User feedback "看不到图片/啥都看不见"** → first check is always the path bug above. Run Puppeteer with `requestfailed` listener to surface 404s immediately.
