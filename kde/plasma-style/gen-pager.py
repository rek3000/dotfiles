#!/usr/bin/env python3
"""Generate Plasma widgets/pager.svgz: compact desktop switcher.

Usage: gen-pager.py OUT.svgz [radius_px]
Other desktops are flat, hover is a soft pill, the current desktop is a red-tinted pill.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frames import blend, rounded, write

out = sys.argv[1]
r = float(sys.argv[2]) if len(sys.argv) > 2 else 6
PANEL = "#1b1b1d"
states = {
    "normal": None,
    "hover": blend("#ffffff", 0.07, PANEL),
    "active": blend("#eb3131", 0.30, PANEL),
}
parts, y, W = [], 0, 0
for state, fill in states.items():
    p, W = rounded(state, 0, y, r, fill)
    parts += p
    y += W + 4
write(out, parts, W + 8, y)
