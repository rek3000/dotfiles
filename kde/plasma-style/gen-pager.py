#!/usr/bin/env python3
"""Generate Plasma widgets/pager.svgz: compact desktop switcher.

Usage: gen-pager.py OUT.svgz [radius_px]
Plasma draws these frames on top of the mini windows, so they must not have a fill
(an opaque pill hid the windows). Current desktop: red dash, hover: gray dash.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frames import rounded, write

out = sys.argv[1]
r = float(sys.argv[2]) if len(sys.argv) > 2 else 6
PANEL = "#1b1b1d"
states = {
    "normal": None,
    "hover": ("#6a6a70", 2, 1),
    "active": ("#eb3131", 2, 1),
}
parts, y, W = [], 0, 0
for state, dash in states.items():
    p, W = rounded(state, 0, y, r, None, dash=dash, corner=14)
    parts += p
    y += W + 4
write(out, parts, W + 8, y)
