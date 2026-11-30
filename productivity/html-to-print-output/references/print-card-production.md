<!-- Absorbed from former standalone skill `print-card-production` (curator consolidation). Support-file paths below are relative to the `html-to-print-output` skill root. -->

# Print Card Production

Produce print-ready card layouts from HTML templates, export at 300+ dpi, and convert to CMYK TIFF for offset printing.

## Trigger Conditions

Load this skill when the user asks for:
- Printed cards, postcards, brochures with specific physical dimensions (mm/cm/inch)
- "Print-ready", CMYK, TIFF, 300dpi output
- Puppeteer screenshot at specific physical sizes
- Batch card generation from data

## Pixel ↔ Physical Dimension Math

```
px = mm × (deviceScaleFactor × 96 / 25.4)
```

At `deviceScaleFactor=2` and CSS viewport set to logical pixels:
- 320mm → 320 × (2 × 96/25.4) ≈ **2418 px** (logical: 1209px)
- 150mm → 150 × (2 × 96/25.4) ≈ **1134 px** (logical: 567px)

For **super hi-res 4×** (archival/CMYK source):
- 320mm → **4836 px** (logical: 1209px, scale=4)
- 150mm → **2268 px**

Rule of thumb for 300dpi print:
- Physical size(mm) / 25.4 × 300 = pixel count needed
- 320mm → 3780px, 150mm → 1772px  → 4× Puppeteer exceeds this comfortably

## Font Setup

### CJK (Chinese/Japanese/Korean)
```bash
# Check available Noto CJK fonts
fc-list | grep -i noto | grep -i cjk

# Path on this server:
# /usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Black.otf   (heaviest weight)
# /usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Bold.otf
```

Load via `@font-face` in HTML with absolute `file://` path:
```html
<style>
@font-face {
  font-family: 'NotoSansCJK';
  src: url('file:///usr/share/fonts/google-noto-cjk/NotoSansCJKsc-Black.otf');
  font-weight: 900;
}
</style>
```

### Latin/Serif (Times New Roman equivalent)
```bash
# Liberation Serif — metric-compatible with Times New Roman
# Download if not present:
wget https://github.com/liberationfonts/liberation-fonts/files/7261832/liberation-fonts-ttf-2.1.5.tar.gz \
  -O /tmp/liberation.tar.gz
cd /root/evans-cards/fonts && tar xzf /tmp/liberation.tar.gz
# Files: LiberationSerif-Regular.ttf, -Bold.ttf, -Italic.ttf, -BoldItalic.ttf
```

```html
@font-face {
  font-family: 'LiberationSerif';
  src: url('file:///root/evans-cards/fonts/liberation-fonts-ttf-2.1.5/LiberationSerif-Regular.ttf');
}
```

## HTML Template Structure

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  /* Logical dimensions at 2× scale → 320mm × 150mm */
  body { margin: 0; padding: 0; background: white; }
  .card {
    width: 1209px;   /* 320mm @ 96dpi */
    height: 567px;   /* 150mm @ 96dpi */
    display: flex;
    overflow: hidden;
    background: white;
  }
  .image-col {
    width: 63%;    /* ~200mm */
    flex-shrink: 0;
    overflow: hidden;
  }
  .image-col img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
  }
  .text-col {
    flex: 1;
    padding: 32px 36px 32px 40px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-sizing: border-box;
  }
</style>
</head>
<body>
<div class="card">
  <div class="image-col"><img src="file:///absolute/path/to/image.jpg"></div>
  <div class="text-col">
    <!-- content -->
  </div>
</div>
</body>
</html>
```

**Pitfall:** Always use `file://` URIs for local images and fonts. Relative paths fail in Puppeteer when launched from a different directory.

## Puppeteer Screenshot Script

**Important — two valid approaches for achieving high-res output:**

### Approach A: Large logical viewport (used in this project — simpler)
Set the viewport to the full physical pixel size and `deviceScaleFactor: 1`.
HTML is authored at full 2× physical size (2418×1134). Clip matches viewport exactly.

```javascript
await page.setViewport({ width: 2418, height: 1134, deviceScaleFactor: 1 });
await page.screenshot({
  path: outPath,
  clip: { x: 0, y: 0, width: 2418, height: 1134 }
});
```

For 4× super-hi-res, use a separate `capture_hires.js` that sets `deviceScaleFactor: 4`
with the *logical* viewport (2418×1134) — actual screenshot will be 9672×4536.

### Approach B: Small logical viewport + deviceScaleFactor (classic)

```javascript
// capture.js — run with: node capture.js
const puppeteer = require('puppeteer');
const path = require('path');

async function captureCard(htmlFile, outputPng, scaleFactor = 4) {
  const browser = await puppeteer.launch({
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--font-render-hinting=none']
  });
  const page = await browser.newPage();

  // Logical dimensions (HTML is authored for scale=1 at 96dpi)
  const logicalW = 1209;  // 320mm
  const logicalH = 567;   // 150mm

  await page.setViewport({
    width: logicalW,
    height: logicalH,
    deviceScaleFactor: scaleFactor   // 2 = 2×, 4 = 4×
  });

  const url = 'file://' + path.resolve(htmlFile);
  await page.goto(url, { waitUntil: 'networkidle0' });

  // Extra wait for fonts/images to render
  await new Promise(r => setTimeout(r, 800));

  await page.screenshot({
    path: outputPng,
    type: 'png',
    clip: {
      x: 0, y: 0,
      width: logicalW,
      height: logicalH
    }
  });

  await browser.close();
}

// Batch example
(async () => {
  const cards = [
    ['s01_white.html', 's01_hires.png'],
    ['s02_white.html', 's02_hires.png'],
  ];
  for (const [html, png] of cards) {
    await captureCard(html, png);
    console.log('Done:', png);
  }
})();
```

**Pitfall:** `page.waitForTimeout()` is deprecated and removed in newer Puppeteer versions. Replace with:
```javascript
await new Promise(r => setTimeout(r, 800));
```

**Pitfall:** `--font-render-hinting=none` is critical for sharp CJK font rendering in Puppeteer. Without it, CJK text may look blurry.

**Pitfall:** Use `waitUntil: 'networkidle0'` + an extra `setTimeout(800)` — fonts and images loaded via `file://` URLs may not be fully painted at `load` event.

## RGB PNG → CMYK TIFF Conversion

```python
# to_cmyk.py
from PIL import Image
import os

INPUT_DIR = './hires_output'   # folder of 4× PNG files
OUTPUT_DIR = './cmyk_output'
os.makedirs(OUTPUT_DIR, exist_ok=True)

DPI = 300   # metadata tag (actual resolution depends on physical size + px count)

for fname in sorted(os.listdir(INPUT_DIR)):
    if not fname.endswith('.png'):
        continue
    src = os.path.join(INPUT_DIR, fname)
    dst = os.path.join(OUTPUT_DIR, fname.replace('.png', '.tiff'))

    img = Image.open(src).convert('CMYK')
    img.save(dst, format='TIFF', dpi=(DPI, DPI), compression='tiff_lzw')
    print(f'{fname} → {os.path.basename(dst)}  ({img.size[0]}×{img.size[1]})')
```

**Pitfall:** PNG does not support CMYK color space — always output TIFF for CMYK. Pillow's CMYK conversion is a basic RGB→CMYK approximation (no ICC profiles). For strict color-critical work, use a real color management tool (ImageMagick with ICC profile, or Photoshop).

**Pitfall:** CMYK TIFFs look grey/washed when opened in standard RGB viewers (macOS Preview, Windows Photos). This is correct — they need an ICC-aware app (Photoshop, Acrobat, Affinity) to render correctly. Inform the user before they panic.

## Delivery: Large Files via GitHub Release

CMYK TIFFs for a 15-card set at 4× scale are ~167MB each → 627MB total zip. Do not `git push` files >50MB.

```bash
# 1. Zip the CMYK folder
cd /path/to/project
zip -j evans_cards_cmyk.zip cmyk_output/*.tiff
```

```python
# 2. Create Release + upload via Python (urllib for create, subprocess+curl for upload)
# urllib is fine for the JSON POST, but NOT for large binary upload — use curl for that.
import subprocess, urllib.request, json

TOKEN = "ghp_..."  # from git remote get-url origin

# Create release
data = json.dumps({
    "tag_name": "cmyk-v2",
    "name": "Evans Cards CMYK v2",
    "body": "15 cards CMYK TIFF 300dpi"
}).encode()
req = urllib.request.Request(
    'https://api.github.com/repos/OWNER/REPO/releases',
    data=data,
    headers={"Authorization": f"token {TOKEN}", "Content-Type": "application/json"},
    method='POST'
)
with urllib.request.urlopen(req) as resp:
    d = json.load(resp)

upload_url = d['upload_url'].split('{')[0]   # strip the {?name,label} template part

# Upload asset — use subprocess+curl for large files (urllib streams poorly >100MB)
result = subprocess.run([
    'curl', '-s', '-X', 'POST',
    '-H', f'Authorization: token {TOKEN}',
    '-H', 'Content-Type: application/zip',
    '--data-binary', '@/path/to/evans_cards_cmyk.zip',
    f'{upload_url}?name=evans_cards_cmyk.zip'
], capture_output=True, text=True, timeout=600)

d2 = json.loads(result.stdout)
print(d2['browser_download_url'])   # share this link
```

**Pitfall:** `upload_url` from the GitHub API response ends with `{?name,label}` — strip everything from `{` onwards before using it.

**Pitfall:** urllib / requests stream large files poorly. Always use `curl --data-binary` via subprocess for files >100MB to GitHub Release assets.

**Pitfall:** Token extraction — if `gh` CLI is not installed, extract the token from the git remote URL:
```python
import subprocess, re
r = subprocess.run(['git','-C','/repo','remote','get-url','origin'], capture_output=True, text=True)
m = re.search(r'https://(.+?)@github', r.stdout.strip())
TOKEN = m.group(1) if m else ""
```

## Quality Checklist

- [ ] HTML uses `file://` absolute paths for fonts and images
- [ ] `deviceScaleFactor: 4` for print-quality output
- [ ] Puppeteer `clip` matches exact logical dimensions
- [ ] Font `@font-face` weight matches `font-weight` in CSS rules
- [ ] TIFF exported at DPI matching physical size (4× at 96dpi logical → ~480 effective dpi for 320mm card, well above 300dpi minimum)
- [ ] Verified one sample in Photoshop/Acrobat before sending to printer

## This Project's Specs (Evans Cards)

- Cards: 320mm × 150mm (logical 2418×1134px at scale=1; or scale=4 with logical 2418×1134 → actual 9672×4536px output, ~167MB/card TIFF)
- Left column: image, 63% width, `object-fit: cover`
- Right column: text — CJK NotoSansCJKsc-Black, Latin LiberationSerif
- 15 scenes (S01–S15), 5 characters
- Source files: `/root/evans-cards/`
- Fonts: `/usr/share/fonts/google-noto-cjk/` + `/root/evans-cards/fonts/liberation-fonts-ttf-2.1.5/`
- See `references/evans-cards-scene-map.md` for image→scene mapping (includes HTML↔image table, all 15 scenes)

### Single-card Image Swap Workflow

When user sends a new photo to replace one scene's image:
```bash
# 1. Copy uploaded image to cards dir with a clear name
cp /tmp/uploaded_img.png /root/evans-cards/img_sXX_new.png

# 2. Update the HTML (sed is fine here — one known src value per file)
sed -i "s|old_img_name.png|img_sXX_new.png|g" /root/evans-cards/sXX_white.html

# 3. Capture just that one card
node /root/evans-cards/capture_single.js   # or inline Puppeteer snippet

# 4. Push preview to GitHub
cd /root/evans-home && cp /root/evans-cards/sXX_preview.png . && git add sXX_preview.png && git commit -m "update SXX image" && git push
```

**Pitfall:** After replacing many images in a session, the CMYK Release zip becomes stale. The `cmyk-v1` release only contains the 11 original cards. Regenerate by running `capture_hires.js` (4×) + `to_cmyk.py` on all 15 HTMLs, then upload a new `cmyk-v2` release.
