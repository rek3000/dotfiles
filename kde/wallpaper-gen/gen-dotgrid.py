#!/usr/bin/env python3
"""Dot-grid wallpaper with a Phone (3)-style Glyph Matrix, dark and light.

Usage: gen-dotgrid.py OUTDIR [WIDTH HEIGHT]
A portrait size (a phone) gets 40 columns and a centred matrix.
OUTDIR is a Plasma wallpaper package (kde/assets/wallpapers/NothingDots):
writes contents/images/WxH.png (light) and contents/images_dark/WxH.png. Rendered at 2x
and downsampled so the dots stay round.
"""
import math, os, sys
from PIL import Image, ImageDraw

out = sys.argv[1]
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (3840, 2160)
S = 2                      # supersample
PORTRAIT = H > W
PITCH = W // (40 if PORTRAIT else 96)   # grid spacing in columns across
DOT = max(2, PITCH // 9)   # grid dot radius
RED = (235, 49, 49)

# The Phone (3) Glyph Matrix: 25x25 LEDs clipped to a circle (Glyph Matrix
# Developer Kit). Lit cells: a 3/4 arc, like the matrix's progress ring.
N = 25
def lit(i, j):
    c = (N - 1) / 2
    dx, dy = j - c, i - c
    r = math.hypot(dx, dy)
    ang = (math.degrees(math.atan2(dx, -dy)) + 360) % 360   # 0 at top, clockwise
    return 9.2 <= r <= 11.2 and ang <= 270

def render(bg, grid, off, on):
    im = Image.new("RGB", (W * S, H * S), bg)
    d = ImageDraw.Draw(im)
    p, r = PITCH * S, DOT * S / 2
    for y in range(p // 2, H * S, p):          # background dot grid
        for x in range(p // 2, W * S, p):
            d.ellipse((x - r, y - r, x + r, y + r), fill=grid)
    # matrix on the right third, pitch half the grid's, cleared ground behind it
    mp = p * 0.62
    cx, cy = (W * S * 0.5, H * S * 0.40) if PORTRAIT else (W * S * 0.70, H * S * 0.52)
    R = mp * N / 2 + mp
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=bg)
    for i in range(N):
        for j in range(N):
            c = (N - 1) / 2
            if math.hypot(i - c, j - c) > N / 2:
                continue
            x, y = cx + (j - c) * mp, cy + (i - c) * mp
            rr = mp * 0.34
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=on if lit(i, j) else off)
    return im.resize((W, H), Image.LANCZOS)

name = f"{W}x{H}.png"
for sub, args in (("images_dark", ((15, 15, 16), (34, 34, 37), (40, 40, 44), (200, 44, 44))),
                  ("images", ((236, 236, 234), (210, 210, 208), (214, 214, 212), (225, 52, 52)))):
    d = os.path.join(out, "contents", sub)
    os.makedirs(d, exist_ok=True)
    render(*args).save(os.path.join(d, name), optimize=True)
print("wrote", out)
