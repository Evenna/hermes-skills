---
name: image-to-dxf
description: "Convert raster images (PNG/JPG) to DXF vector files via edge detection and contour extraction."
version: 1.0.0
author: Hermes Agent
platforms: [linux]
metadata:
  hermes:
    tags: [dxf, cad, vector, image-conversion, opencv, ezdxf]
    related_skills: [ocr-and-documents, segment-anything-model]
---

# Image → DXF Conversion

Convert raster images (PNG, JPG, JPEG) to DXF CAD vector files using edge detection and contour extraction.

## When to use

- User sends a floor plan, line drawing, CAD screenshot, or schematic and asks for a DXF
- User wants to import a hand-drawn sketch into AutoCAD / Fusion 360 / Illustrator

## Dependencies

```bash
pip install opencv-python-headless ezdxf
```

## Core technique

1. Load image with OpenCV → convert to grayscale
2. Canny edge detection → binary edge map
3. `findContours` → extract contour point arrays
4. Simplify each contour with `approxPolyDP` (epsilon ≈ 0.5–2.0)
5. Write as `LWPOLYLINE` entities into an ezdxf modelspace
6. Flip Y-axis: DXF uses bottom-left origin, images use top-left (`y_dxf = height - y_image`)

## Working script

```python
import cv2
import numpy as np
import ezdxf

def image_to_dxf(input_path: str, output_path: str, canny_low=50, canny_high=150, epsilon=0.5):
    img = cv2.imread(input_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, canny_low, canny_high)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

    doc = ezdxf.new('R2010')
    msp = doc.modelspace()
    h = img.shape[0]
    count = 0
    for contour in contours:
        if len(contour) < 2:
            continue
        approx = cv2.approxPolyDP(contour, epsilon, False)
        pts = [(float(p[0][0]), float(h - p[0][1])) for p in approx]
        if len(pts) >= 2:
            msp.add_lwpolyline(pts, close=False)
            count += 1

    doc.saveas(output_path)
    return count

n = image_to_dxf("/path/to/input.png", "/tmp/output.dxf")
print(f"Written {n} polylines")
```

## Tuning parameters

| Parameter | Effect | Typical range |
|-----------|--------|---------------|
| `canny_low` | Lower threshold — more edges | 30–80 |
| `canny_high` | Upper threshold — fewer noisy edges | 100–200 |
| `epsilon` | Contour simplification — lower = more detail | 0.3–3.0 |

- **Too many lines** → raise `canny_low` / `canny_high`, raise `epsilon`
- **Too few lines / missing detail** → lower thresholds, lower `epsilon`
- **Photos/complex images** → pre-process with `cv2.GaussianBlur(gray, (5,5), 0)` before Canny

## Enhanced quality pass

For better results (circle detection, filled regions, clean lines), use this pipeline instead of raw Canny:

```python
import cv2
import numpy as np
import ezdxf

def image_to_dxf_quality(input_path: str, output_path: str):
    img = cv2.imread(input_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape

    # Threshold + morphological cleanup (better than Canny for line drawings)
    _, binary = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
    kernel = np.ones((2, 2), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

    # RETR_CCOMP preserves outer + inner (hole) contours
    contours, hierarchy = cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)

    doc = ezdxf.new('R2010')
    doc.layers.add('FILL', color=7)
    doc.layers.add('OUTLINE', color=1)
    msp = doc.modelspace()

    def try_fit_circle(pts):
        """Least-squares circle fit. Returns (cx, cy, r) or None."""
        if len(pts) < 5:
            return None
        x, y = pts[:, 0].astype(float), pts[:, 1].astype(float)
        A = np.column_stack([x, y, np.ones(len(x))])
        b = x**2 + y**2
        try:
            c, *_ = np.linalg.lstsq(A, b, rcond=None)
            cx, cy = c[0] / 2, c[1] / 2
            r = np.sqrt(c[2] + cx**2 + cy**2)
            err = np.std(np.sqrt((x - cx)**2 + (y - cy)**2) - r) / r
            if err < 0.08 and r > 2:
                return cx, cy, r
        except Exception:
            pass
        return None

    for contour in contours:
        if cv2.contourArea(contour) < 5:
            continue
        pts = contour[:, 0, :]
        circle = try_fit_circle(pts)
        if circle:
            cx, cy, r = circle
            cy_dxf = h - cy
            hatch = msp.add_hatch(color=7, dxfattribs={'layer': 'FILL'})
            hatch.paths.add_edge_path().add_arc((cx, cy_dxf), r, 0, 360)
            msp.add_circle((cx, cy_dxf), r, dxfattribs={'layer': 'OUTLINE'})
        else:
            epsilon = 0.005 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            approx_pts = [(float(p[0][0]), float(h - p[0][1])) for p in approx]
            if len(approx_pts) < 3:
                continue
            try:
                hatch = msp.add_hatch(color=7, dxfattribs={'layer': 'FILL'})
                hatch.paths.add_polyline_path(approx_pts, is_closed=True)
            except Exception:
                pass
            msp.add_lwpolyline(approx_pts, close=True, dxfattribs={'layer': 'OUTLINE'})

    doc.saveas(output_path)

image_to_dxf_quality("/path/to/input.png", "/tmp/output_clean.dxf")
```

**Key improvements over basic Canny approach:**
- Morphological close+open removes noise and closes tiny gaps
- Least-squares circle fitting: circles become true `CIRCLE` entities, not jagged polylines
- HATCH fills closed regions for visual fidelity in CAD viewers
- `RETR_CCOMP` captures both outer shapes and inner holes

## Output

Deliver the DXF as a **zip file** on Discord — raw `.dxf` may not preview well as an attachment:

```bash
cd /tmp && zip output.zip output.dxf
```

Then send `MEDIA:/tmp/output.zip`.

If not on Discord, deliver the raw `.dxf` via `MEDIA:/tmp/output.dxf`.

## Spline pass (curviest contours)

For shapes with smooth curves (logos, organic outlines), use B-Spline output instead of polylines. The key heuristic: if `approxPolyDP` with `epsilon = 0.02 * perimeter` produces **more than 6 points**, the shape is predominantly curved — use spline; otherwise use a fine polyline.

```python
from ezdxf.math import BSpline  # noqa – not called directly but ezdxf must be >= 0.18

def resample_contour(contour, n=80):
    """Uniform arc-length resampling for even spline knots."""
    pts = contour[:, 0, :].astype(float)
    diffs = np.diff(pts, axis=0)
    dists = np.sqrt((diffs**2).sum(axis=1))
    cumlen = np.concatenate([[0], np.cumsum(dists)])
    total = cumlen[-1]
    if total < 1:
        return pts
    target = np.linspace(0, total, n)
    return np.column_stack([np.interp(target, cumlen, pts[:, 0]),
                            np.interp(target, cumlen, pts[:, 1])])

peri = cv2.arcLength(contour, True)
approx_coarse = cv2.approxPolyDP(contour, 0.02 * peri, True)

if len(approx_coarse) <= 6:
    # Straight-edge shape — use fine polyline
    approx_fine = cv2.approxPolyDP(contour, 0.004 * peri, True)
    pts = [(float(p[0][0]), float(h - p[0][1])) for p in approx_fine]
    msp.add_lwpolyline(pts, close=True)
else:
    # Curved shape — use B-Spline
    n_resample = min(max(len(contour), 20), 120)
    resampled = resample_contour(contour, n=n_resample)
    ctrl_pts = [(float(p[0]), float(h - p[1]), 0) for p in resampled]
    ctrl_pts.append(ctrl_pts[0])  # close the loop
    try:
        msp.add_spline(ctrl_pts, degree=3, dxfattribs={'closed': True})
    except Exception:
        msp.add_lwpolyline([(p[0], p[1]) for p in ctrl_pts], close=True)
```

**Why uniform resampling matters**: uneven control-point spacing causes spline bunching — resample to arc-length-uniform points first.

## Recommended DXF viewers (share with user proactively)

**CONFIRMED FAILURE MODE (observed in the wild):** User asked "我该在什么里能预览" as a follow-up after receiving the file. This means delivering the DXF file WITHOUT the viewer tip in the same message will always generate a follow-up question. The viewer tip is a REQUIRED part of the deliverable — not optional context. Always include it in the SAME message as the file delivery, never as a separate follow-up.

- **Autodesk Viewer** (browser, free, no install): https://viewer.autodesk.com — drag and drop
- **LibreCAD** (desktop, free): good for editing
- **ShareCAD** (browser): https://sharecad.org

Always suggest Autodesk Viewer first — it's the fastest path for users without CAD software.

Example delivery message:
> 文件发给你了！直接把 `.dxf` 拖到 https://viewer.autodesk.com 就能预览，不需要安装任何软件 😊

## Pitfalls

- **Y-axis flip is mandatory** — DXF origin is bottom-left; images are top-left. Without `h - y`, the drawing is vertically mirrored.
- **`opencv-python` (non-headless) may fail on servers** with no display — use `opencv-python-headless` instead.
- **Very complex photos** produce thousands of noisy contours — always report contour count and offer to re-run with different parameters if the result looks cluttered.
- **Line drawings / floor plans give best results** — photos of 3D scenes give poor DXF quality; warn the user if the image looks photographic.
- **Diagnose first** — before committing to DXF, run `cv2.drawContours` on a copy of the image and save as PNG preview (`/tmp/contour_preview.png`). Send `MEDIA:/tmp/contour_preview.png` so the user can confirm the contour detection looks right before you generate the DXF.
- **Discord users want zip delivery** — always zip the DXF: `cd /tmp && zip output.zip output.dxf` and send `MEDIA:/tmp/output.zip`.
