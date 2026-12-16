#!/usr/bin/env python3
"""Generate Plasma widgets/lineedit.svgz: rounded text fields (KRunner, search boxes).

Usage: gen-lineedit.py OUT.svgz [radius_px]
base: dark fill + gray border, hover: lighter border, focus: red border drawn over base.
"""
import gzip, sys

out = sys.argv[1]
c = float(sys.argv[2]) if len(sys.argv) > 2 else 8
mid, h = 6, 0.5
R = c - h

states = {
    #          fill,      fill_a, stroke,    stroke_a
    # Borderless: Plasma stretches the corner tiles of small fields unevenly (gaps next to the
    # corners), so the field shows no frame and sits flat inside the rounded popup.
    "base":  ("#000000", 0.0, "#000000", 0.0),
    "hover": ("#000000", 0.0, "#000000", 0.0),
}

parts, y = [], 0
for p, (fill, fa, stroke, sa) in states.items():
    ox, oy = 0, y
    paint = f'fill="{fill}" fill-opacity="{fa}"'
    line = f'fill="none" stroke="{stroke}" stroke-opacity="{sa}" stroke-width="1"'
    W = 2 * c + mid
    corners = {
        "topleft": (f"M{ox+c},{oy+c} H{ox} A{c},{c} 0 0 1 {ox+c},{oy} Z", f"M{ox+h},{oy+c} A{R},{R} 0 0 1 {ox+c},{oy+h}"),
        "topright": (f"M{ox+c+mid},{oy+c} V{oy} A{c},{c} 0 0 1 {ox+W},{oy+c} Z", f"M{ox+c+mid},{oy+h} A{R},{R} 0 0 1 {ox+W-h},{oy+c}"),
        "bottomleft": (f"M{ox+c},{oy+c+mid} H{ox} A{c},{c} 0 0 0 {ox+c},{oy+W} Z", f"M{ox+h},{oy+c+mid} A{R},{R} 0 0 0 {ox+c},{oy+W-h}"),
        "bottomright": (f"M{ox+c+mid},{oy+c+mid} H{ox+W} A{c},{c} 0 0 1 {ox+c+mid},{oy+W} Z", f"M{ox+W-h},{oy+c+mid} A{R},{R} 0 0 1 {ox+c+mid},{oy+W-h}"),
    }
    for n, (fd, ad) in corners.items():
        parts.append(f'<g id="{p}-{n}"><path d="{fd}" {paint}/><path d="{ad}" {line}/></g>')
    edges = {
        "top": (ox+c, oy, mid, c, f"M{ox+c},{oy+h} H{ox+c+mid}"),
        "bottom": (ox+c, oy+c+mid, mid, c, f"M{ox+c},{oy+W-h} H{ox+c+mid}"),
        "left": (ox, oy+c, c, mid, f"M{ox+h},{oy+c} V{oy+c+mid}"),
        "right": (ox+c+mid, oy+c, c, mid, f"M{ox+W-h},{oy+c} V{oy+c+mid}"),
    }
    for n, (x, yy, w, hh, d) in edges.items():
        parts.append(f'<g id="{p}-{n}"><rect x="{x}" y="{yy}" width="{w}" height="{hh}" {paint}/><path d="{d}" {line}/></g>')
    parts.append(f'<rect id="{p}-center" x="{ox+c}" y="{oy+c}" width="{mid}" height="{mid}" {paint}/>')
    y += W + 4

# focus ring: Plasma draws the focus frame outside the base by its margins (= c here),
# so tiles are 2c wide with the ring drawn c inside, landing exactly on the base edge.
F, oy = 2 * c, y
# Plasma's focus-frame offset is hard to match on small fields, so the ring is invisible:
# focus is shown by the caret, and the field keeps its own rounded border.
ring = 'fill="none" stroke="none"'
def fp(n, d):
    parts.append(f'<g id="focus-{n}"><rect x="{d[0]}" y="{d[1]}" width="{d[2]}" height="{d[3]}" fill="none"/><path d="{d[4]}" {ring}/></g>')
a = c + h  # ring position inside the tile
fp("topleft", (0, oy, F, F, f"M{a},{oy+F} A{R},{R} 0 0 1 {F},{oy+a}"))
fp("topright", (F+mid, oy, F, F, f"M{F+mid},{oy+a} A{R},{R} 0 0 1 {F+mid+F-a},{oy+F}"))
fp("bottomleft", (0, oy+F+mid, F, F, f"M{a},{oy+F+mid} A{R},{R} 0 0 0 {F},{oy+F+mid+F-a}"))
fp("bottomright", (F+mid, oy+F+mid, F, F, f"M{F+mid+F-a},{oy+F+mid} A{R},{R} 0 0 1 {F+mid},{oy+F+mid+F-a}"))
fp("top", (F, oy, mid, F, f"M{F},{oy+a} H{F+mid}"))
fp("bottom", (F, oy+F+mid, mid, F, f"M{F},{oy+F+mid+F-a} H{F+mid}"))
fp("left", (0, oy+F, F, mid, f"M{a},{oy+F} V{oy+F+mid}"))
fp("right", (F+mid, oy+F, F, mid, f"M{F+mid+F-a},{oy+F} V{oy+F+mid}"))
parts.append(f'<rect id="focus-center" x="{F}" y="{oy+F}" width="{mid}" height="{mid}" fill="none"/>')
for i, side in enumerate(["top", "bottom", "left", "right"]):
    parts.append(f'<rect id="focus-hint-{side}-margin" x="70" y="{i*10}" width="{c}" height="{c}" fill="none"/>')
y = oy + 2 * F + mid + 4

# text padding inside the field
parts += [
    f'<rect id="base-hint-top-margin" x="60" y="0" width="2" height="4" fill="none"/>',
    f'<rect id="base-hint-bottom-margin" x="60" y="6" width="2" height="4" fill="none"/>',
    f'<rect id="base-hint-left-margin" x="60" y="12" width="8" height="2" fill="none"/>',
    f'<rect id="base-hint-right-margin" x="60" y="16" width="8" height="2" fill="none"/>',
    f'<rect id="hint-focus-over-base" x="60" y="20" width="2" height="2" fill="none"/>',
    *[f'<rect id="{p}-hint-stretch-borders" x="76" y="{i*4}" width="1" height="1" fill="none"/>'
      for i, p in enumerate(["base", "hover", "focus"])],
]
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="{y}">' + "".join(parts) + "</svg>"
with gzip.open(out, "wt") as f:
    f.write(svg)
print(f"wrote {out} radius={c}")
