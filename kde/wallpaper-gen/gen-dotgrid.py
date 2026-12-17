#!/usr/bin/env python3
"""Dot-grid wallpaper with a faint red dot-matrix ring, dark and light.

Usage: gen-dotgrid.py OUTDIR [WIDTH HEIGHT]
OUTDIR is a Plasma wallpaper package (kde/assets/wallpapers/NothingDots):
writes contents/images/WxH.png (light) and contents/images_dark/WxH.png. Rendered at 2x
and downsampled so the dots stay round.
"""
import math, os, sys
from PIL import Image, ImageDraw

out = sys.argv[1]
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (3840, 2160)
S = 2                      # supersample
PITCH = W // 96            # grid spacing: 96 columns across
DOT = max(2, PITCH // 9)   # grid dot radius
RED = (235, 49, 49)

def render(bg, grid, ring_alpha):
    im = Image.new("RGB", (W * S, H * S), bg)
    d = ImageDraw.Draw(im)
    p, r = PITCH * S, DOT * S / 2
    # ring centre sits on a grid point, lower right third
    cx, cy = round(W * 0.70 / PITCH) * p, round(H * 0.60 / PITCH) * p
    R = 9.5 * p
    ring = tuple(round(c * ring_alpha + b * (1 - ring_alpha)) for c, b in zip(RED, bg))
    for y in range(p // 2, H * S, p):
        for x in range(p // 2, W * S, p):
            dist = math.hypot(x - cx, y - cy)
            if abs(dist - R) < p * 0.75:      # dots on the ring: red and bigger
                rr = r * 2.2
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=ring)
            else:
                d.ellipse((x - r, y - r, x + r, y + r), fill=grid)
    return im.resize((W, H), Image.LANCZOS)

name = f"{W}x{H}.png"
for sub, args in (("images_dark", ((15, 15, 16), (38, 38, 41), 0.55)),
                  ("images", ((236, 236, 234), (206, 206, 204), 0.75))):
    d = os.path.join(out, "contents", sub)
    os.makedirs(d, exist_ok=True)
    render(*args).save(os.path.join(d, name), optimize=True)
print("wrote", out)
