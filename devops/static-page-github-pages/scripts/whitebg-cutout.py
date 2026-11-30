#!/usr/bin/env python3
"""Border flood-fill white-background removal -> transparent PNG.

Why flood-fill and not a global white-threshold: interior whites (socks,
sneakers, laptop, teeth) must survive. Only white pixels CONNECTED to the
image border are made transparent. Pure Pillow, no rembg / numpy needed.

Usage: edit JOBS (src -> out), then `python3 whitebg-cutout.py`.
Output PNGs are alpha-blurred (kills white fringe) and cropped to content.
Drop the result into the deck's assets/ as <avatar-name>.png and extend
applyBg to probe .png first (see SKILL.md 'Transparent-cutout figures').
"""
from collections import deque
from PIL import Image, ImageFilter

JOBS = [
    # ("/path/to/src.png", "/root/<repo>/ppt/assets/teacher-1.png"),
]

THRESH = 238   # channels >= this count as "white background"
BLUR   = 0.6   # alpha-edge Gaussian blur px (anti-fringe)
PAD    = 12    # crop padding px around content bbox

# Drop-shadow mode: if the source has a soft GRAY ground shadow (not pure
# white), a pure-white threshold leaves the shadow behind. Set SHADOW=True to
# treat "light AND near-neutral" pixels as background too: max(r,g,b) >= LIGHT
# and (max-min) <= NEUTRAL. This clears white paper + desaturated gray shadow
# while protecting the figure (saturated clothing / dark trousers+shoes fail
# the neutrality/lightness test). Proven on a chibi professor with a floor
# shadow. Tune LIGHT down / NEUTRAL up if shadow persists; if it starts eating
# into pale skin or a white shirt edge, tighten them back.
SHADOW  = False
LIGHT   = 200
NEUTRAL = 18


def process(src, out):
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    px = im.load()

    def is_white(x, y):
        r, g, b, _ = px[x, y]
        if SHADOW:
            return max(r, g, b) >= LIGHT and (max(r, g, b) - min(r, g, b)) <= NEUTRAL
        return r >= THRESH and g >= THRESH and b >= THRESH

    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_white(x, y) and not visited[y * w + x]:
                visited[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if is_white(x, y) and not visited[y * w + x]:
                visited[y * w + x] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not visited[ny * w + nx] and is_white(nx, ny):
                visited[ny * w + nx] = 1
                q.append((nx, ny))

    for i in range(w * h):
        if visited[i]:
            x, y = i % w, i // w
            r, g, b, _ = px[x, y]
            px[x, y] = (r, g, b, 0)

    r, g, b, a = im.split()
    a = a.filter(ImageFilter.GaussianBlur(BLUR))
    im = Image.merge("RGBA", (r, g, b, a))

    bbox = im.getbbox()
    if bbox:
        l, t, rr, bb = bbox
        im = im.crop((max(0, l - PAD), max(0, t - PAD),
                      min(w, rr + PAD), min(h, bb + PAD)))
    im.save(out)

    # verify: corners transparent, interior partly opaque
    aa = im.split()[3]
    W, H = im.size
    corners = [aa.getpixel((0, 0)), aa.getpixel((W - 1, 0)),
               aa.getpixel((0, H - 1)), aa.getpixel((W - 1, H - 1))]
    hist = aa.histogram()
    print(f"{out}  size={im.size}  corners_alpha={corners}  "
          f"transp={hist[0] / (W * H) * 100:.1f}%  opaque={hist[255] / (W * H) * 100:.1f}%")


if __name__ == "__main__":
    for s, o in JOBS:
        process(s, o)
    print("done")
