#!/usr/bin/env python3
"""Render Lucent-style tiles: translucent dark squircle + white app glyph.

glyph sources: Lawnicons SVG (stroke line art) or a raster pulled from the app APK
(mask is extracted from alpha, or from distance to the icon's background colour).
"""
import io, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 192             # xxxhdpi launcher icon
TILE_RGBA = (24, 24, 26, 150)    # frosted dark glass
EDGE_TOP = (255, 255, 255, 70)   # rim light
EDGE_BOT = (255, 255, 255, 14)
GLYPH = (240, 240, 240)
GLYPH_BOX = 0.50    # glyph fit box as fraction of tile


def squircle_mask(size, n=5.0, ss=4):
    """superellipse |x|^n+|y|^n<=1, supersampled for AA."""
    big = size * ss
    y, x = np.mgrid[0:big, 0:big]
    c = (big - 1) / 2
    r = big / 2 - ss * 1.0
    v = np.abs((x - c) / r) ** n + np.abs((y - c) / r) ** n
    m = Image.fromarray(((v <= 1) * 255).astype(np.uint8))
    return m.resize((size, size), Image.LANCZOS)


def tile():
    m = squircle_mask(S)
    base = Image.new('RGBA', (S, S), TILE_RGBA)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    out.paste(base, (0, 0), m)
    # soft top sheen
    g = np.linspace(28, 0, S).reshape(S, 1).repeat(S, 1).astype(np.uint8)
    sheen = Image.new('RGBA', (S, S), (255, 255, 255, 0))
    sheen.putalpha(ImageChops.multiply(Image.fromarray(g), m))
    out = Image.alpha_composite(out, sheen)
    # rim: ring = mask - eroded mask, alpha graded top->bottom
    inner = m.filter(ImageFilter.MinFilter(5))
    ring = ImageChops.subtract(m, inner)
    t = np.linspace(0, 1, S).reshape(S, 1)
    col = np.zeros((S, S, 4), np.float32)
    for i in range(4):
        col[..., i] = EDGE_TOP[i] * (1 - t) + EDGE_BOT[i] * t
    col[..., 3] *= np.asarray(ring, np.float32) / 255
    out = Image.alpha_composite(out, Image.fromarray(col.astype(np.uint8)))
    return out


def svg_mask(path):
    svg = open(path).read().replace('#000', '#fff').replace('black', 'white')
    png = subprocess.run(['rsvg-convert', '-w', '768', '-h', '768'], input=svg.encode(),
                         capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).getchannel('A')


def _dist(a, c):
    return np.sqrt(((a[..., :3] - c) ** 2).sum(-1))


def raster_mask(path, kind, mode='plate'):
    """kind: 'fg' (adaptive foreground, transparent bg) or 'full' (whole icon).
    mode: 'plate'    every non-background pixel
          'symbol'   only the mark drawn on top of the plate
          'white'    only near-white pixels on the plate
          'knockout' plate with the mark cut out
    """
    a = np.asarray(Image.open(path).convert('RGBA'), np.float32)
    h, w = a.shape[:2]
    if kind == 'fg':
        plate = a[..., 3]
    else:
        op = a[..., 3] > 200
        ring = np.zeros_like(op)
        k = max(2, h // 10)
        ring[k:k + 3, :] = ring[-k - 3:-k, :] = ring[:, k:k + 3] = ring[:, -k - 3:-k] = True
        bg = np.median(a[ring & op][:, :3], axis=0)
        plate = np.clip((_dist(a, bg) - 40) * 4, 0, 255) * (a[..., 3] / 255)
        yy, xx = np.mgrid[0:h, 0:w]
        plate[np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) > 0.86] = 0
    if mode == 'plate':
        return Image.fromarray(plate.astype(np.uint8))
    solid = plate > 200
    pc = np.median(a[solid][:, :3], axis=0)
    mark = np.clip((_dist(a, pc) - 60) * 4, 0, 255) * (plate / 255)
    # keep the mark off the plate's anti-aliased rim
    inner = np.asarray(Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)))
    mark *= inner / 255
    if mode == 'white':  # only near-white strokes (white mark on gradient plate)
        lum = a[..., :3].min(-1)
        mark = np.clip((lum - 200) * 5, 0, 255) * (plate / 255) * inner / 255
        mode = 'symbol'
    out = mark if mode == 'symbol' else plate * (1 - mark / 255)
    return Image.fromarray(out.astype(np.uint8))


def compose(mask, box=GLYPH_BOX):
    bb = mask.point(lambda v: 255 if v > 24 else 0).getbbox()
    if not bb:
        return tile()
    g = mask.crop(bb)
    gw, gh = g.size
    # wide wordmarks get more width so they stay legible
    f = min(S * box * min(1.35, max(1, gw / gh) ** 0.5) / gw, S * box / gh)
    g = g.resize((max(1, round(gw * f)), max(1, round(gh * f))), Image.LANCZOS)
    layer = Image.new('RGBA', (S, S), GLYPH + (0,))
    a = Image.new('L', (S, S), 0)
    a.paste(g, ((S - g.width) // 2, (S - g.height) // 2))
    layer.putalpha(a)
    return Image.alpha_composite(tile(), layer)
