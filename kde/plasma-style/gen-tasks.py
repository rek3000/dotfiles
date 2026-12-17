#!/usr/bin/env python3
"""Generate Plasma widgets/tasks.svgz: dock task highlights.

Usage: gen-tasks.py OUT.svgz [radius_px]
running: gray dash, focused: soft pill + red dash, hover: soft pill,
minimized: dim dash, attention: red-tinted pill + red dash.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frames import blend, rounded, margins, write

out = sys.argv[1]
r = float(sys.argv[2]) if len(sys.argv) > 2 else 8
PAD = 3  # gap between pill and dock edge (dock radius 12 - pill 8 - 1)
RED, GRAY, DIM = "#eb3131", "#6a6a70", "#3a3a3f"
PANEL = "#1b1b1d"  # dock background from gen-panel.py

states = {
    "normal": (None, (GRAY, 2, 1)),
    "minimized": (None, (DIM, 2, 1)),
    "hover": (blend("#ffffff", 0.07, PANEL), None),
    "focus": (blend("#ffffff", 0.05, PANEL), (RED, 2, 1)),
    "attention": (blend(RED, 0.18, PANEL), (RED, 2, 1)),
    "progress": (blend("#ffffff", 0.10, PANEL), None),
}

parts, y, W = [], 0, 0
for orient in ("", "north", "east", "west"):
    for state, (fill, dash) in states.items():
        prefix = f"{orient}-{state}" if orient else state
        # 18px corner tiles keep the dash short (about icon width minus 36px)
        p, W = rounded(prefix, 0, y, r, fill, dash=dash, corner=18, pad=PAD)
        parts += p
        y += W + 4
# padding between the frame and the icon
parts += margins("normal", 60, 0, PAD + 3, PAD + 3, PAD + 3, PAD + 3)
write(out, parts, W + 120, y)
