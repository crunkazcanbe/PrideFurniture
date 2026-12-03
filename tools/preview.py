#!/usr/bin/env python3
"""Quick offline contact sheet of model specs (flat-shaded iso view of the cubes, rotations applied), to catch broken
shapes before a game launch. Usage: preview.py out.png name [name...]   (names = models-src/spec/<name>.json)"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 220


def hexc(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def corners(c):
    f, t = c['f'], c['t']
    pts = [[x, y, z] for x in (f[0], t[0]) for y in (f[1], t[1]) for z in (f[2], t[2])]
    if c.get('r'):
        ax, ang, o = c['r'][0], math.radians(c['r'][1]), (c['r'][2] if len(c['r']) > 2 else [8, 8, 8])
        ca, sa = math.cos(ang), math.sin(ang)
        out = []
        for p in pts:
            x, y, z = p[0] - o[0], p[1] - o[1], p[2] - o[2]
            if ax == 'x': y, z = y * ca - z * sa, y * sa + z * ca
            elif ax == 'y': x, z = x * ca + z * sa, -x * sa + z * ca
            else: x, y = x * ca - y * sa, x * sa + y * ca
            out.append([x + o[0], y + o[1], z + o[2]])
        pts = out
    return pts


FACES = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]


def view(p):
    # camera in front (north, -z), to the left (-x... we look from -x,-z diagonal) and above
    x, y, z = p[0] - 8, p[1], p[2] - 8
    a = math.radians(35)
    rx = x * math.cos(a) - z * math.sin(a)
    rz = x * math.sin(a) + z * math.cos(a)
    e = math.radians(28)
    sy = y * math.cos(e) + rz * math.sin(e)
    depth = rz * math.cos(e) - y * math.sin(e)
    return rx, sy, depth


def render(spec):
    quads = []
    for c in spec['cubes']:
        m = spec['mats'][c['m']]
        col = hexc(m['c'])
        pts = corners(c)
        for fi, f in enumerate(FACES):
            q = [view(pts[i]) for i in f]
            # shade by face normal (approx: which face of the cube)
            shade = [0.7, 0.85, 0.55, 1.0, 0.75, 0.9][fi]
            quads.append((sum(v[2] for v in q) / 4, [(v[0], v[1]) for v in q], tuple(int(k * shade) for k in col), m.get('a')))
    return quads


def sheet(out, names):
    cols = 8
    rows = (len(names) + cols - 1) // cols
    img = Image.new('RGB', (cols * CELL, rows * CELL), (34, 30, 44))
    d = ImageDraw.Draw(img, 'RGBA')
    for k, n in enumerate(names):
        s = json.load(open(f'{ROOT}/models-src/spec/{n}.json'))
        quads = render(s)
        if not quads: continue
        xs = [p[0] for q in quads for p in q[1]]; ys = [p[1] for q in quads for p in q[1]]
        span = max(max(xs) - min(xs), max(ys) - min(ys), 8)
        sc = (CELL - 40) / span
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        ox, oy = (k % cols) * CELL + CELL / 2, (k // cols) * CELL + CELL / 2 - 8
        for depth, pts, col, a in sorted(quads, key=lambda q: -q[0]):
            d.polygon([(ox + (x - cx) * sc, oy - (y - cy) * sc) for x, y in pts], fill=col + (int(255 * (a or 1)),), outline=(0, 0, 0, 60))
        d.text(((k % cols) * CELL + 6, (k // cols) * CELL + CELL - 16), n, fill=(240, 230, 250))
    img.save(out)


if __name__ == '__main__':
    sheet(sys.argv[1], sys.argv[2:])
