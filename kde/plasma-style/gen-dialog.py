#!/usr/bin/env python3
"""Generate Plasma dialogs/background.svgz: rounded popup frame with 1px border and soft shadow.

Usage: gen-dialog.py OUT.svgz [radius_px]
Uses only shapes and gradients that QtSvg renders (no clipPath, no filters).
"""
import gzip, sys

out = sys.argv[1]
R = float(sys.argv[2]) if len(sys.argv) > 2 else 10
FILL, BORDER = "#1b1b1d", "#2e2e33"
S = 18          # shadow size
MID = 10        # stretchable middle tile
defs, parts = [], []


def frame(prefix, ox, oy, fill, border):
    """9-slice rounded rect with corner tiles of size R at origin (ox, oy)."""
    c, m = R, MID
    b = f'stroke="{border}" stroke-width="1"' if border else 'stroke="none"'
    h = 0.5 if border else 0  # keep the 1px stroke inside the tile
    corners = {
        "topleft": (ox, oy, f"M{ox+c},{oy+c} H{ox} V{oy+c} A{c-h},{c-h} 0 0 1 {ox+c},{oy+h} Z",
                    f"M{ox+h},{oy+c} A{c-h},{c-h} 0 0 1 {ox+c},{oy+h}"),
        "topright": (ox+c+m, oy, f"M{ox+c+m},{oy+c} V{oy+h} A{c-h},{c-h} 0 0 1 {ox+2*c+m-h},{oy+c} Z",
                     f"M{ox+c+m},{oy+h} A{c-h},{c-h} 0 0 1 {ox+2*c+m-h},{oy+c}"),
        "bottomleft": (ox, oy+c+m, f"M{ox+c},{oy+c+m} H{ox+h} A{c-h},{c-h} 0 0 0 {ox+c},{oy+2*c+m-h} Z",
                       f"M{ox+h},{oy+c+m} A{c-h},{c-h} 0 0 0 {ox+c},{oy+2*c+m-h}"),
        "bottomright": (ox+c+m, oy+c+m, f"M{ox+c+m},{oy+c+m} H{ox+2*c+m-h} A{c-h},{c-h} 0 0 1 {ox+c+m},{oy+2*c+m-h} Z",
                        f"M{ox+2*c+m-h},{oy+c+m} A{c-h},{c-h} 0 0 1 {ox+c+m},{oy+2*c+m-h}"),
    }
    for name, (_, _, fill_d, arc_d) in corners.items():
        g = f'<path d="{fill_d}" fill="{fill}"/>'
        if border:
            g += f'<path d="{arc_d}" fill="none" {b}/>'
        parts.append(f'<g id="{prefix}{name}">{g}</g>')
    edges = {
        "top": (ox+c, oy, m, c, (ox+c, oy+h, ox+c+m, oy+h)),
        "bottom": (ox+c, oy+c+m, m, c, (ox+c, oy+2*c+m-h, ox+c+m, oy+2*c+m-h)),
        "left": (ox, oy+c, c, m, (ox+h, oy+c, ox+h, oy+c+m)),
        "right": (ox+c+m, oy+c, c, m, (ox+2*c+m-h, oy+c, ox+2*c+m-h, oy+c+m)),
    }
    for name, (x, y, w, hh, (x1, y1, x2, y2)) in edges.items():
        g = f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="{fill}"/>'
        if border:
            g += f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" {b}/>'
        parts.append(f'<g id="{prefix}{name}">{g}</g>')
    parts.append(f'<rect id="{prefix}center" x="{ox+c}" y="{oy+c}" width="{m}" height="{m}" fill="{fill}"/>')


# no stroke: Plasma smears thin edge strokes into lighter bands, the shadow separates the popup
frame("", 0, 0, FILL, None)
frame("mask-", 0, 60, "#ffffff", None)

# shadow: gradients fading out from the frame edge
ox, oy = 0, 120
T = S + R  # corner tile size of the shadow
off = R / T  # part of the tile hidden under the frame
# nothing under the frame (it would show through the transparent rounded corners as dark dots)
stops = (f'<stop offset="0" stop-color="#000" stop-opacity="0"/>'
         f'<stop offset="{off-0.001:.3f}" stop-color="#000" stop-opacity="0"/>'
         f'<stop offset="{off:.3f}" stop-color="#000" stop-opacity="0.22"/>'
         f'<stop offset="{off + (1-off)*0.45:.3f}" stop-color="#000" stop-opacity="0.08"/>'
         f'<stop offset="1" stop-color="#000" stop-opacity="0"/>')
for gid, (x1, y1, x2, y2) in {"sh-t": (0, 1, 0, 0), "sh-b": (0, 0, 0, 1), "sh-l": (1, 0, 0, 0), "sh-r": (0, 0, 1, 0)}.items():
    defs.append(f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>')
cx = {"topleft": (ox+T, oy+T), "topright": (ox+T+MID, oy+T), "bottomleft": (ox+T, oy+T+MID), "bottomright": (ox+T+MID, oy+T+MID)}
for name, (x, y) in cx.items():
    rid = f"sh-{name}"
    # radial fade from the rounded frame edge (at distance R from the tile's inner corner) outwards
    off = R / T
    # bounding-box units: Plasma renders each tile on its own, so user-space gradient
    # coordinates end up outside the tile and the corner comes out empty
    fx = 1 if "left" in name else 0
    fy = 1 if "top" in name else 0
    defs.append(f'<radialGradient id="{rid}" cx="{fx}" cy="{fy}" r="1" fx="{fx}" fy="{fy}">'
                f'<stop offset="0" stop-color="#000" stop-opacity="0"/>'
                f'<stop offset="{off-0.001:.3f}" stop-color="#000" stop-opacity="0"/>'
                f'<stop offset="{off:.3f}" stop-color="#000" stop-opacity="0.22"/>'
                f'<stop offset="{off + (1-off)*0.45:.3f}" stop-color="#000" stop-opacity="0.08"/>'
                f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    tx = x - T if "left" in name else x
    ty = y - T if "top" in name else y
    parts.append(f'<rect id="shadow-{name}" x="{tx}" y="{ty}" width="{T}" height="{T}" fill="url(#{rid})"/>')
parts += [
    f'<rect id="shadow-top" x="{ox+T}" y="{oy}" width="{MID}" height="{T}" fill="url(#sh-t)"/>',
    f'<rect id="shadow-bottom" x="{ox+T}" y="{oy+T+MID}" width="{MID}" height="{T}" fill="url(#sh-b)"/>',
    f'<rect id="shadow-left" x="{ox}" y="{oy+T}" width="{T}" height="{MID}" fill="url(#sh-l)"/>',
    f'<rect id="shadow-right" x="{ox+T+MID}" y="{oy+T}" width="{T}" height="{MID}" fill="url(#sh-r)"/>',
    f'<rect id="shadow-center" x="{ox+T}" y="{oy+T}" width="{MID}" height="{MID}" fill="none"/>',
]
# shadow hints: how far the shadow extends beyond the frame
for side, (w, h) in {"top": (4, S), "bottom": (4, S), "left": (S, 4), "right": (S, 4)}.items():
    parts.append(f'<rect id="shadow-hint-{side}-margin" x="200" y="{oy}" width="{w}" height="{h}" fill="none"/>')

parts.append('<rect id="hint-stretch-borders" x="250" y="0" width="1" height="1" fill="none"/>')
parts.append('<rect id="mask-hint-stretch-borders" x="250" y="4" width="1" height="1" fill="none"/>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="260" height="200"><defs>{"".join(defs)}</defs>'
       + "".join(parts) + "</svg>")
with gzip.open(out, "wt") as f:
    f.write(svg)
print(f"wrote {out} radius={R}")
