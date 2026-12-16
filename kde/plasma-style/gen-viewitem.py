#!/usr/bin/env python3
"""Generate a flat Plasma viewitem.svgz (list/menu highlight) with a chosen corner radius.

Usage: gen-viewitem.py OUT.svgz [radius_px]
Hover is a faint white tint, selected is the Nothing red. radius 0 = sharp.
"""
import gzip, sys

out = sys.argv[1]
r = float(sys.argv[2]) if len(sys.argv) > 2 else 0
c = max(r, 2)  # corner tile size; Plasma needs non-empty corner elements

states = {
    "normal": ("#000000", 0.0),
    "hover": ("#ffffff", 0.08),
    "selected": ("#eb3131", 0.85),
    "selected_hover": ("#eb3131", 1.0),
}


def corner(x, y, which):
    """Corner tile at (x, y) of size c, rounded with radius r on the outer side."""
    if r <= 0:
        return f'x="{x}" y="{y}" width="{c}" height="{c}"', "rect"
    # quarter circle anchored at the inner corner of the tile
    if which == "topleft":
        d = f"M{x+c},{y+c} H{x} V{y+r} A{r},{r} 0 0 1 {x+r},{y} H{x+c} Z"
    elif which == "topright":
        d = f"M{x},{y+c} V{y} H{x+c-r} A{r},{r} 0 0 1 {x+c},{y+r} V{y+c} Z"
    elif which == "bottomleft":
        d = f"M{x+c},{y} H{x} V{y+c-r} A{r},{r} 0 0 0 {x+r},{y+c} H{x+c} Z"
    else:  # bottomright
        d = f"M{x},{y} H{x+c} V{y+c-r} A{r},{r} 0 0 1 {x+c-r},{y+c} H{x} Z"
    return f'd="{d}"', "path"


parts = []
mid = 6
size = 2 * c + mid
y = 0
for name, (color, op) in states.items():
    paint = f'fill="{color}" fill-opacity="{op}"'
    x0, y0 = 0, y
    for t, (tx, ty) in {
        "topleft": (x0, y0),
        "topright": (x0 + c + mid, y0),
        "bottomleft": (x0, y0 + c + mid),
        "bottomright": (x0 + c + mid, y0 + c + mid),
    }.items():
        geo, tag = corner(tx, ty, t)
        parts.append(f'<{tag} id="{name}-{t}" {geo} {paint}/>')
    for t, (tx, ty, tw, th) in {
        "top": (x0 + c, y0, mid, c),
        "bottom": (x0 + c, y0 + c + mid, mid, c),
        "left": (x0, y0 + c, c, mid),
        "right": (x0 + c + mid, y0 + c, c, mid),
        "center": (x0 + c, y0 + c, mid, mid),
    }.items():
        parts.append(f'<rect id="{name}-{t}" x="{tx}" y="{ty}" width="{tw}" height="{th}" {paint}/>')
    parts.append(f'<rect id="{name}-hint-stretch-borders" x="{size+2}" y="{y0}" width="1" height="1" fill="none"/>')
    y += size + 4

svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{size+4}" height="{y}">' + "".join(parts) + "</svg>"
with gzip.open(out, "wt") as f:
    f.write(svg)
print(f"wrote {out} radius={r}")
