#!/usr/bin/env python3
"""Generate Plasma widgets/bar_meter_horizontal.svgz: dot-matrix progress bars.

Usage: gen-barmeter.py OUT.svgz
Used by the volume/brightness OSD and every progress bar. The center tile is
one dot and hint-tile-center makes Plasma repeat it, so the bar reads as a row
of LEDs: red for the filled part, dim gray for the rest.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frames import write

out = sys.argv[1]
CELL, D, E = 8, 5, 1      # tile width, dot diameter, transparent edge tiles
H = D                      # center tile height: one row of dots
CLEAR = 'fill="#000000" fill-opacity="0"'
colors = {"bar-active": "#eb3131", "bar-inactive": "#3a3a3f"}

parts = []
for row, (prefix, col) in enumerate(colors.items()):
    oy = row * 20
    W = 2 * E + CELL
    tiles = {
        "topleft": (0, oy, E, E), "top": (E, oy, CELL, E), "topright": (E + CELL, oy, E, E),
        "left": (0, oy + E, E, H), "right": (E + CELL, oy + E, E, H),
        "bottomleft": (0, oy + E + H, E, E), "bottom": (E, oy + E + H, CELL, E),
        "bottomright": (E + CELL, oy + E + H, E, E),
    }
    for n, (x, y, w, h) in tiles.items():
        parts.append(f'<rect id="{prefix}-{n}" x="{x}" y="{y}" width="{w}" height="{h}" {CLEAR}/>')
    # center: one round dot in a CELL x H box (the clear rect keeps the box size)
    cx = E + (CELL - D) / 2 + D / 2
    parts.append(
        f'<g id="{prefix}-center"><rect x="{E}" y="{oy + E}" width="{CELL}" height="{H}" {CLEAR}/>'
        f'<circle cx="{cx}" cy="{oy + E + H / 2}" r="{D / 2}" fill="{col}"/></g>'
    )
parts.append(f'<rect id="hint-tile-center" x="40" y="0" width="1" height="1" {CLEAR}/>')
parts.append(f'<rect id="hint-bar-size" x="40" y="4" width="{2 * E + CELL}" height="{2 * E + H}" {CLEAR}/>')
write(out, parts, 48, 44)
