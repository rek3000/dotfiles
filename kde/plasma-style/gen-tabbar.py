#!/usr/bin/env python3
"""Generate Plasma widgets/tabbar.svgz: rounded tinted pill for active tabs and open panel widgets.

Usage: gen-tabbar.py OUT.svgz [radius_px]
Replaces the flat red underline with a rounded red tint that fits the 10px islands.
"""
import gzip, sys

out = sys.argv[1]
r = float(sys.argv[2]) if len(sys.argv) > 2 else 8
c, mid = r, 6
# opaque, pre-blended (22% red over #1b1b1d): Plasma overlaps tile edges, so any
# transparency shows darker squares where tiles meet
COLOR, ALPHA = "#49201f", 1.0
BORDER_ALPHA = 0  # strokes smear at tile seams, fill only
paint = f'fill="{COLOR}" fill-opacity="{ALPHA}"'
line = f'stroke="{COLOR}" stroke-opacity="{BORDER_ALPHA}" stroke-width="1" fill="none"'
h = 0.5

parts = []
y = 0
for prefix in ["north-active-tab", "south-active-tab", "east-active-tab", "west-active-tab"]:
    ox, oy = 0, y
    R = c - h
    corners = {
        "topleft": (f"M{ox+c},{oy+c} H{ox} V{oy+c} A{c},{c} 0 0 1 {ox+c},{oy} Z",
                    f"M{ox+h},{oy+c} A{R},{R} 0 0 1 {ox+c},{oy+h}"),
        "topright": (f"M{ox+c+mid},{oy+c} V{oy} A{c},{c} 0 0 1 {ox+2*c+mid},{oy+c} Z",
                     f"M{ox+c+mid},{oy+h} A{R},{R} 0 0 1 {ox+2*c+mid-h},{oy+c}"),
        "bottomleft": (f"M{ox+c},{oy+c+mid} H{ox} A{c},{c} 0 0 0 {ox+c},{oy+2*c+mid} Z",
                       f"M{ox+h},{oy+c+mid} A{R},{R} 0 0 0 {ox+c},{oy+2*c+mid-h}"),
        "bottomright": (f"M{ox+c+mid},{oy+c+mid} H{ox+2*c+mid} A{c},{c} 0 0 1 {ox+c+mid},{oy+2*c+mid} Z",
                        f"M{ox+2*c+mid-h},{oy+c+mid} A{R},{R} 0 0 1 {ox+c+mid},{oy+2*c+mid-h}"),
    }
    for name, (fd, ad) in corners.items():
        # plain shapes, no groups: Plasma drops tiles whose group holds a zero-area path
        parts.append(f'<path id="{prefix}-{name}" d="{fd}" {paint}/>')
    edges = {
        "top": (ox+c, oy, mid, c, f"M{ox+c},{oy+h} H{ox+c+mid}"),
        "bottom": (ox+c, oy+c+mid, mid, c, f"M{ox+c},{oy+2*c+mid-h} H{ox+c+mid}"),
        "left": (ox, oy+c, c, mid, f"M{ox+h},{oy+c} V{oy+c+mid}"),
        "right": (ox+c+mid, oy+c, c, mid, f"M{ox+2*c+mid-h},{oy+c} V{oy+c+mid}"),
    }
    for name, (x, yy, w, hh, d) in edges.items():
        if name == "bottom":
            # Nothing-style red line under the active item, drawn as a solid stripe
            # (no stroke) so it survives Plasma stretching the tile
            parts.append(f'<g id="{prefix}-{name}"><rect x="{x}" y="{yy}" width="{w}" height="{hh}" {paint}/>'
                         f'<rect x="{x}" y="{yy+hh-2}" width="{w}" height="2" fill="#eb3131"/></g>')
        else:
            parts.append(f'<rect id="{prefix}-{name}" x="{x}" y="{yy}" width="{w}" height="{hh}" {paint}/>')
    parts.append(f'<rect id="{prefix}-center" x="{ox+c}" y="{oy+c}" width="{mid}" height="{mid}" {paint}/>')
    y += 2 * c + mid + 4

for pre in ["north", "south", "east", "west"]:
    parts.append(f'<rect id="{pre}-active-tab-hint-stretch-borders" x="0" y="0" width="0.5" height="0.5" fill="none"/>')
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{2*c+mid+2}" height="{y}">' + "".join(parts) + "</svg>"
with gzip.open(out, "wt") as f:
    f.write(svg)
print(f"wrote {out} radius={r}")
