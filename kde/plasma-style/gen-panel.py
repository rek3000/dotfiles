#!/usr/bin/env python3
"""Generate Plasma widgets/panel-background.svgz: rounded floating dock.

Also write the same file to solid/widgets/: Plasma swaps to the solid
variant when an adaptive panel touches a window, and without it falls
back to Breeze (4px corners).

Usage: gen-panel.py OUT.svgz [radius_px]
Opaque #1b1b1d body, soft shadow, blur mask. Used by the bottom dock
(the top bar hides its native background through Panel Colorizer).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frames import rounded, margins, write

out = sys.argv[1]
R = float(sys.argv[2]) if len(sys.argv) > 2 else 12
FILL = "#1b1b1d"
S = 16  # shadow size
parts, defs = [], []

for prefix, oy in (("", 0), ("thick", 40), ("mask", 80)):
    p, W = rounded(prefix, 0, oy, R, "#ffffff" if prefix == "mask" else FILL)
    parts += p

# content padding inside the dock
parts += margins("", 60, 0, 4, 4, 6, 6)
parts += margins("thick", 60, 10, 4, 4, 6, 6)

# shadow: same approach as dialogs (bbox gradients, nothing under the body)
T, MID, oy = S + R, 6, 120
off = R / T
stops = (f'<stop offset="0" stop-color="#000" stop-opacity="0"/>'
         f'<stop offset="{off-0.001:.3f}" stop-color="#000" stop-opacity="0"/>'
         f'<stop offset="{off:.3f}" stop-color="#000" stop-opacity="0.25"/>'
         f'<stop offset="{off + (1-off)*0.45:.3f}" stop-color="#000" stop-opacity="0.09"/>'
         f'<stop offset="1" stop-color="#000" stop-opacity="0"/>')
for gid, (x1, y1, x2, y2) in {"t": (0, 1, 0, 0), "b": (0, 0, 0, 1), "l": (1, 0, 0, 0), "r": (0, 0, 1, 0)}.items():
    defs.append(f'<linearGradient id="sh-{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>')
for name in ("topleft", "topright", "bottomleft", "bottomright"):
    fx = 1 if "left" in name else 0
    fy = 1 if "top" in name else 0
    defs.append(f'<radialGradient id="sh-{name}" cx="{fx}" cy="{fy}" r="1" fx="{fx}" fy="{fy}">{stops}</radialGradient>')
    tx = 0 if "left" in name else T + MID
    ty = oy if "top" in name else oy + T + MID
    parts.append(f'<rect id="shadow-{name}" x="{tx}" y="{ty}" width="{T}" height="{T}" fill="url(#sh-{name})"/>')
parts += [
    f'<rect id="shadow-top" x="{T}" y="{oy}" width="{MID}" height="{T}" fill="url(#sh-t)"/>',
    f'<rect id="shadow-bottom" x="{T}" y="{oy+T+MID}" width="{MID}" height="{T}" fill="url(#sh-b)"/>',
    f'<rect id="shadow-left" x="0" y="{oy+T}" width="{T}" height="{MID}" fill="url(#sh-l)"/>',
    f'<rect id="shadow-right" x="{T+MID}" y="{oy+T}" width="{T}" height="{MID}" fill="url(#sh-r)"/>',
    f'<rect id="shadow-center" x="{T}" y="{oy+T}" width="{MID}" height="{MID}" fill="none"/>',
    f'<rect id="shadow-hint-stretch-borders" x="200" y="{oy}" width="1" height="1" fill="none"/>',
]
for i, side in enumerate(("top", "bottom", "left", "right")):
    w, h = (2, S) if side in ("top", "bottom") else (S, 2)
    parts.append(f'<rect id="shadow-hint-{side}-margin" x="{220 + i*20}" y="{oy}" width="{w}" height="{h}" fill="none"/>')
write(out, parts, 320, oy + 2 * T + MID + 4, "".join(defs))
