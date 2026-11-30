# PIL Pixel Analysis Patterns

## Quick color character check
```python
from PIL import Image
import numpy as np

img = Image.open('/path/to/image.webp')
arr = np.array(img.convert('RGB'))
r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]

# Overall channel stats
print(f'R: mean={r.mean():.1f} max={r.max()} nonzero={np.count_nonzero(r)}')
print(f'G: mean={g.mean():.1f} max={g.max()} nonzero={np.count_nonzero(g)}')
print(f'B: mean={b.mean():.1f} max={b.max()} nonzero={np.count_nonzero(b)}')

total = arr.shape[0] * arr.shape[1]
print(f'Non-black pixels: {np.sum((arr>30).any(axis=2))} / {total}')
print(f'White-ish pixels: {np.sum((arr>200).all(axis=2))}')
```

## Dominant color detection
```python
red_dom   = np.sum((r>150) & (r>g*1.5) & (r>b*1.5))
green_dom = np.sum((g>150) & (g>r*1.5) & (g>b*1.5))
blue_dom  = np.sum((b>150) & (b>r*1.5) & (b>g*1.5))
gray      = np.sum((arr>50).all(axis=2) & (np.abs(r.astype(int)-g.astype(int))<15))
print(f'Red-dominant: {red_dom}, Green-dominant: {green_dom}, Blue-dominant: {blue_dom}, Grayscale: {gray}')
```

**Interpretation:**
- `G nonzero >> R nonzero, B nonzero` → pure green content (Matrix rain, etc.)
- `R≈G≈B nonzero` → grayscale UI screenshot
- Dark background + single channel → colored effect on black BG

## ASCII layout map
```python
H, W = arr.shape[:2]
sy, sx = max(1, H//46), max(1, W//82)
for ri in range(min(46, H//sy)):
    row = ''
    for ci in range(min(82, W//sx)):
        region = arr[ri*sy:(ri+1)*sy, ci*sx:(ci+1)*sx]
        avg = region.mean()
        row += '#' if avg>80 else '+' if avg>40 else '.' if avg>20 else ' '
    print(f'{ri:2d}|{row}|')
```

**Pattern reading:**
- `###` blocks = solid text/UI elements
- Scattered `.` / `+` top + bottom, `###` center = sphere + HUD overlay
- Regular vertical column spacing = animation frame (Matrix rain, etc.)
- Dense dots full-width = active datastream

## Find all bright pixel locations
```python
bright = np.argwhere((arr>150).any(axis=2))
if len(bright):
    print(f'Bright pixel Y range: {bright[:,0].min()} - {bright[:,0].max()}')
    print(f'Bright pixel X range: {bright[:,1].min()} - {bright[:,1].max()}')
    # Sample first 20
    for y, x in bright[:20]:
        p = arr[y,x]
        print(f'  ({y:3d},{x:4d}) R:{p[0]:3d} G:{p[1]:3d} B:{p[2]:3d}')
```

## Row density histogram (vertical structure)
```python
for band_start in range(0, H, 20):
    region = arr[band_start:band_start+20]
    count = np.sum((region>100).any(axis=2))
    if count > 0:
        print(f'  rows {band_start:3d}-{band_start+19:3d}: {count} bright pixels')
```

## Column density histogram (horizontal structure)
```python
for col_x in range(0, W, 50):
    col_data = arr[:, col_x:col_x+50]
    count = np.sum((col_data>100).any(axis=2))
    if count > 5:
        print(f'  cols {col_x:4d}-{col_x+49:4d}: {count} bright pixels')
```

## Session note: green Matrix rain (img_cbe23b7e41af.webp)
- Pure single-channel green: G max=255, R max=3, B max=2
- 19.92% non-black pixels, vertical column structure
- Content spans full 1280×720 frame
- Head characters: pure `(0,255,0)`, trail fades to `(0,10,0)`
- This IS the Matrix rain style — user used it as "make it look like THIS"
