#!/usr/bin/env python3
"""Composite transparent-cutout figures onto UNIFORM-size solid-color canvases.

Follow-up to whitebg-cutout.py. When the user says "人物加个高饱和度纯色背景，
不同颜色，每个人物大小一致" they want each cutout dropped onto its own punchy
solid-color tile, with every figure scaled to the SAME visual height and
bottom-anchored/centered so heads/bodies line up across the row — regardless of
whether the source pose was seated (wide) or standing (tall).

Key ideas:
- Normalize by FIGURE HEIGHT (crop to getbbox first, then resize so content
  height == FIG_H). This is what makes people "the same size" — NOT matching
  raw canvas dimensions, which differ wildly (a standing full-body cutout can be
  536x1723 while a seated one is 909x861).
- Fixed 4:5 canvas matches the .spotlight box and cover-crops cleanly in the 1:1
  team-grid cell, so one baked image works in both slot types.
- Output is OPAQUE (solid bg baked in) -> save as RGB .png, overwriting the
  transparent avatar. BACK UP the transparent originals to assets/cutout_src/
  first so you can re-color / re-scale later without re-running the cutout.
- After baking, flip the CSS .cutout rule from `contain`(transparent era) back to
  `cover` + `background-position:center top` so the color tile fills the card
  edge-to-edge. See SKILL.md 'Uniform-size solid-color backgrounds'.

Usage: edit ASSETS + JOBS (name -> high-saturation RGB), then run.
Pure Pillow, no numpy.
"""
import os
from PIL import Image

ASSETS = "/root/<repo>/ppt/assets"          # EDIT: repo assets dir
SRC = os.path.join(ASSETS, "cutout_src")    # pristine transparent backups

CW, CH = 1000, 1250                 # uniform canvas, 4:5 (spotlight-shaped)
FIG_H = int(CH * 0.90)              # every figure == 90% of canvas height
BOTTOM_MARGIN = int(CH * 0.03)     # gap below feet

# --- Optional HALF-BODY (bust / 半身像) mode -----------------------------------
# Set to a set of names to render as a head->waist portrait instead of the full
# figure (user: "教授改半身像" / "只裁剪 <person>"). The rest stay full-figure.
# We crop the top FRACTION of the cutout's height, then scale the bust to ~98% of
# canvas height so it reads as a close portrait. To pick FRACTION programmatically,
# scan the ALPHA width-profile down the figure: neck = a local min of opaque-pixel
# width near the top (~y 0.18-0.25), shoulders/chest = the widening below it,
# waist/hips ~ where width peaks again (~y 0.45-0.55). Cut just below chest/at the
# waist. This session used 0.53 for a standing full-body cartoon (head->waist).
HALF_BODY = set()                   # e.g. {"professor"}
HALF_FRACTION = 0.53                # top share of cutout height to keep for a bust
HALF_FIG_H = int(CH * 0.98)         # bust fills nearly the whole portrait canvas

# EDIT: avatar-name -> punchy per-person background (high saturation, distinct).
# Pick colors that CONTRAST the figure's clothing (e.g. don't put an orange bg
# behind an orange shirt). Deck theme vars are a good palette source:
# blue #5B9BFF, green #34E0CE, orange #FFB03A, pink #FF6B81, purple #A46BFF.
JOBS = {
    # "teacher-1": (0x3B, 0x7D, 0xFF),   # blue
    # "teacher-2": (0x12, 0xC7, 0xA6),   # teal-green
    # "teacher-3": (0xFF, 0x4D, 0x7D),   # pink
    # "professor": (0xFF, 0x8A, 0x1E),   # orange
}

os.makedirs(SRC, exist_ok=True)

for name, rgb in JOBS.items():
    p = os.path.join(ASSETS, name + ".png")
    bak = os.path.join(SRC, name + ".png")
    # always start from the pristine transparent cutout (idempotent re-runs)
    if os.path.exists(bak):
        fig = Image.open(bak).convert("RGBA")
    else:
        fig = Image.open(p).convert("RGBA")
        fig.save(bak)

    bb = fig.getbbox()
    if bb:
        fig = fig.crop(bb)

    # half-body: keep only the top HALF_FRACTION (head->waist), then scale bigger
    if name in HALF_BODY:
        fw0, fh0 = fig.size
        fig = fig.crop((0, 0, fw0, int(fh0 * HALF_FRACTION)))
        target_h = HALF_FIG_H
    else:
        target_h = FIG_H

    fw, fh = fig.size
    scale = target_h / fh
    nw, nh = max(1, round(fw * scale)), FIG_H
    fig = fig.resize((nw, nh), Image.LANCZOS)
    # if a wide seated pose overflows the canvas width, fit by width instead
    if nw > CW - 40:
        s2 = (CW - 40) / nw
        nw, nh = round(nw * s2), round(nh * s2)
        fig = fig.resize((nw, nh), Image.LANCZOS)

    canvas = Image.new("RGBA", (CW, CH), rgb + (255,))
    x = (CW - nw) // 2
    y = CH - BOTTOM_MARGIN - nh
    canvas.alpha_composite(fig, (x, y))
    canvas.convert("RGB").save(p)   # opaque
    print(f"{name}: bg={rgb} figH={nh} -> {p}")

print("done")
