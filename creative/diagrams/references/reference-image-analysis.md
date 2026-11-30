# Reverse-Engineering a Reference Image with PIL (when you cannot see it)

## When this applies
The user hands you a **reference design screenshot** and says something like
「和参考图一模一样」/「好好分析我的参考图」/「按这个来做」 and expects **1:1 fidelity**,
not a re-interpretation. You have no vision tool, `browser_navigate file://x.png` returns an
empty snapshot, and `tesseract` OCR returns garbage on faint white-on-photo text.

**Do NOT eyeball it and guess the layout.** This user burned 3 full rebuild rounds
("玻璃不对" → "晶莹剔透呢" → "一模一样") because each round I assumed a structure
(glassmorphism cards) that the reference did not actually contain. When "一模一样" appears,
STOP guessing and MEASURE the pixels. The reference had **no cards at all** — just
full-bleed sea + a giant faint center watermark word + tiny corner text. Pixel measurement
is what finally revealed that.

## The measurement recipe (PIL / Pillow)

The image cache path is typically `~/.hermes/profiles/<profile>/image_cache/img_*.png`.

1. **Overall dimensions + dominant color** — `Image.open(p).size`, then average a region:
   ```python
   from PIL import Image
   im = Image.open(p).convert("RGB"); W,H = im.size
   px = im.load()
   # average a rectangle
   def avg(x0,y0,x1,y1):
       r=g=b=n=0
       for y in range(y0,y1,4):
           for x in range(x0,x1,4):
               pr,pg,pb=px[x,y]; r+=pr; g+=pg; b+=pb; n+=1
       return (r//n, g//n, b//n)
   print(avg(0,0,W,H))          # base background color
   ```
2. **Brightness grid** — split into a 12×12 grid, print mean luminance per cell.
   Bright bands reveal where text/light elements sit. A bright column that runs the
   FULL height = a giant vertical watermark word, not a panel.
   ```python
   import numpy as np
   a = np.asarray(im.convert("L"), dtype=float)
   gy, gx = 12, 12
   for j in range(gy):
       row=[]
       for i in range(gx):
           blk = a[j*H//gy:(j+1)*H//gy, i*W//gx:(i+1)*W//gx]
           row.append(int(blk.mean()))
       print(row)
   ```
3. **Edge detection to distinguish TEXT from PANEL** — many small edges inside a bright
   band = glyph strokes (it's text). A clean rectangular outline = a solid panel/card.
   ```python
   from PIL import ImageFilter
   edges = im.convert("L").filter(ImageFilter.FIND_EDGES)
   ea = np.asarray(edges, dtype=float)
   # column-sum of edge energy → find left/right extent of the bright band
   colsum = ea.sum(axis=0)
   print([i for i,v in enumerate(colsum) if v > colsum.mean()*1.5])
   ```
4. **Crop the corners and sample each** — nav strip (top), lower-left, lower-right,
   center. Compare each region's average brightness to tell where copy actually lives
   (e.g. top strip 112 = has white text; bottom-right 13 = nearly empty).
5. **Read out the structure** before writing any CSS: base fill color, whether the bright
   central mass is text vs. panel, its x-extent (font size / letter-spacing), which
   corners carry copy. THEN build to those measurements.

## What the measurement typically reveals (this project's answer)
- Full-bleed real-photo background, gradient darken-mask top+bottom for legibility.
- A **giant faint center watermark word** — `clamp(90px,20vw,300px)`, `font-weight:200`,
  `color: rgba(255,255,255,.14)`, absolutely centered.
- **Minimal corner text only** — small title lower-left, small live data lower-right.
  NO glass cards, NO panels. Big background beauty + tiny painful data is the whole tension.

## User-preference lesson (张一文 / Evenna) — reference fidelity
- When she supplies a reference and says 「一模一样」, she means it literally. Interpreting
  it as inspiration and adding your own flourishes (cards, glass, borders) reads as you not
  listening, and she gets frustrated fast. Match the measured structure exactly first;
  propose enhancements only after.
- If there is TEXT in the reference you physically cannot read (too faint, OCR fails),
  build with a sensible placeholder and **ask her for the exact word** rather than shipping
  a wrong guess. Say plainly "文字太淡我读不出，先用X占位，你告诉我确切的词我1:1替换".
- Terse, direct feedback. She wants the correction understood and applied immediately,
  no re-litigating.

## Deploy + cache verification (GitHub Pages sites, not just PNGs)
When the "rebuild" is a live site pushed to GitHub Pages (see memory for the token/HOME rules):
- Pages deploy is **slow** — this project took ~28 min for a change to go live. Don't
  declare done on push; poll `curl -sI https://<user>.github.io/<repo>/` and grep the new
  CSS/element out of the served HTML until `last-modified` updates.
- When the user says "没变化 / 没生效", it is very often **browser cache**, not a failed
  deploy. Confirm the served file actually contains the new markup, then tell her to
  hard-refresh (Cmd+Shift+R).
