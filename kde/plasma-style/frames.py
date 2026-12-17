"""Shared helpers for the Plasma style generators.

Lessons baked in (each one showed up as a visible artifact on screen):
- Plasma renders every tile on its own, so gradients must use bounding-box units.
- Groups that hold zero-area paths (thin strokes) get dropped: use filled shapes only.
- Tiles overlap a little when stretched, so translucent fills show darker seams:
  use opaque colours pre-blended over the surface they sit on.
"""
import gzip

TILES = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")


def blend(fg, alpha, bg="#1b1b1d"):
    """Opaque colour that looks like `fg` at `alpha` over `bg`."""
    f = [int(fg[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a * alpha + c * (1 - alpha)):02x}" for a, c in zip(f, b))


def rounded(prefix, ox, oy, r, fill, mid=6, dash=None, corner=None, pad=0):
    """9-slice rounded rectangle. fill=None draws an invisible (but non-empty) frame.

    dash=(colour, height, inset) draws a bar along the bottom edge tile, `inset` px
    above the bottom. It spans the stretched middle only, so it reads as a short dash.
    corner: tile size (>= r). Bigger corner tiles make the dash shorter.
    pad: transparent gap between the shape and the frame edge, so the shape
    sits inset inside its item (the dash inset counts from the shape edge).
    Returns (svg parts, total size).
    """
    c = max(corner or r, r) + pad
    p = pad
    W = 2 * c + mid
    paint = f'fill="{fill}"' if fill else 'fill="#000000" fill-opacity="0"'
    pre = f"{prefix}-" if prefix else ""
    L, T, R_, B = ox + p, oy + p, ox + W - p, oy + W - p
    corners = {
        "topleft": f"M{ox+c},{oy+c} H{L} V{T+r} A{r},{r} 0 0 1 {L+r},{T} H{ox+c} Z",
        "topright": f"M{ox+c+mid},{oy+c} V{T} H{R_-r} A{r},{r} 0 0 1 {R_},{T+r} V{oy+c} Z",
        "bottomleft": f"M{ox+c},{oy+c+mid} H{L} V{B-r} A{r},{r} 0 0 0 {L+r},{B} H{ox+c} Z",
        "bottomright": f"M{ox+c+mid},{oy+c+mid} H{R_} V{B-r} A{r},{r} 0 0 1 {R_-r},{B} H{ox+c+mid} Z",
    }
    # KSvg sizes each tile by its element bounding box, so with pad > 0 every tile
    # carries an invisible full-size rect to keep the transparent gap.
    clear = 'fill="#000000" fill-opacity="0"'
    tiles = {
        "topleft": (ox, oy), "topright": (ox + c + mid, oy),
        "bottomleft": (ox, oy + c + mid), "bottomright": (ox + c + mid, oy + c + mid),
        "top": (ox + c, oy, mid, c), "bottom": (ox + c, oy + c + mid, mid, c),
        "left": (ox, oy + c, c, mid), "right": (ox + c + mid, oy + c, c, mid),
    }

    def box(n):
        if not p:
            return ""
        x, y, *wh = tiles[n]
        w, h = wh or (c, c)
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {clear}/>'

    parts = [f'<g id="{pre}{n}">{box(n)}<path d="{d}" {paint}/></g>' if p
             else f'<path id="{pre}{n}" d="{d}" {paint}/>' for n, d in corners.items()]
    edges = {
        "top": (ox + c, T, mid, c - p),
        "bottom": (ox + c, oy + c + mid, mid, c - p),
        "left": (L, oy + c, c - p, mid),
        "right": (ox + c + mid, oy + c, c - p, mid),
        "center": (ox + c, oy + c, mid, mid),
    }
    for n, (x, y, w, h) in edges.items():
        if n == "bottom" and dash:
            col, dh, inset = dash
            parts.append(
                f'<g id="{pre}{n}">{box(n)}<rect x="{x}" y="{y}" width="{w}" height="{h}" {paint}/>'
                f'<rect x="{x}" y="{y + h - inset - dh}" width="{w}" height="{dh}" fill="{col}"/></g>'
            )
        elif p and n != "center":
            parts.append(f'<g id="{pre}{n}">{box(n)}<rect x="{x}" y="{y}" width="{w}" height="{h}" {paint}/></g>')
        else:
            parts.append(f'<rect id="{pre}{n}" x="{x}" y="{y}" width="{w}" height="{h}" {paint}/>')
    parts.append(f'<rect id="{pre}hint-stretch-borders" x="{ox + W + 2}" y="{oy}" width="1" height="1" fill="none"/>')
    return parts, W


def margins(prefix, x, y, top, bottom, left, right):
    pre = f"{prefix}-" if prefix else ""
    out = []
    for i, (side, v) in enumerate((("top", top), ("bottom", bottom), ("left", left), ("right", right))):
        w, h = (2, v) if side in ("top", "bottom") else (v, 2)
        out.append(f'<rect id="{pre}hint-{side}-margin" x="{x + i * 12}" y="{y}" width="{w}" height="{h}" fill="none"/>')
    return out


def write(path, parts, width, height, defs=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
           f'<defs>{defs}</defs>' + "".join(parts) + "</svg>")
    with gzip.open(path, "wt") as f:
        f.write(svg)
    print(f"wrote {path}")
