#!/usr/bin/env python3
"""Offline twin of PF.build (models-src/pf-helper.js) for when Blockbench is busy with someone else's project.
spec models-src/spec/<name>.json -> models-src/out/<name>.bundle.json ({model, png, name}), same cubes, same UV
math and the same material-swatch painting (PIL instead of a canvas). Then run tools/unbundle.py as usual.
Usage: pfbuild.py name [name...]   |   pfbuild.py --selftest (geometry/UVs must match Blockbench-made bundles)"""
import base64, io, json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX, SW = 128, 32


def hexc(c):
    c = c.lstrip('#')
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def rgb(a, f): return tuple(max(0, min(255, round(v * f))) for v in a)


class Rnd:                       # same LCG as the JS helper
    def __init__(self, s): self.s = s
    def __call__(self):
        self.s = (self.s * 16807) % 2147483647
        return self.s / 2147483647


def blend(px, x, y, col, a):
    r, g, b, al = px[x, y]
    px[x, y] = (round(r + (col[0] - r) * a), round(g + (col[1] - g) * a), round(b + (col[2] - b) * a), al)


def paint(img, x, y, mat):
    px, c, s = img.load(), hexc(mat['c']), mat.get('s', 'paint')
    rnd = Rnd(7 + x * 13 + y * 29)
    for j in range(SW):
        col = rgb(c, 1.06 - 0.12 * j / SW)
        for i in range(SW): px[x + i, y + j] = col + (255,)
    W = (255, 255, 255); K = (0, 0, 0)
    if s == 'metal':
        for j in range(SW):
            if rnd() < 0.45:
                a = 0.05 + rnd() * 0.07
                for i in range(SW): blend(px, x + i, y + j, W, a)
        for j in range(3):
            for i in range(SW): blend(px, x + i, y + j, W, 0.10)
    elif s == 'wood':
        for _ in range(7):
            p = x + rnd() * SW; a = 0.08 + rnd() * 0.08
            for j in range(SW):
                p += (rnd() - 0.5) * 0.8
                if x <= round(p) < x + SW: blend(px, round(p), y + j, K, a)
    elif s == 'granite':
        spots = [hexc(mat.get('c2', '#222222')), hexc(mat.get('c3', '#eeeeee')), [v * 0.6 for v in c]]
        for k in range(170):
            sp = spots[k % 3]; a = 0.35 + rnd() * 0.4
            blend(px, x + int(rnd() * SW), y + int(rnd() * SW), rgb(sp, 1), a)
    elif s == 'marble':
        d = ImageDraw.Draw(img, 'RGBA')
        for _ in range(3):
            p, q = x + rnd() * SW, y
            for _ in range(8):
                np_, nq = max(x, min(x + SW - 1, p + (rnd() - 0.3) * 6)), q + SW / 8
                d.line([(p, q), (np_, nq)], fill=(110, 110, 125, 90)); p, q = np_, nq
    elif s == 'glass':
        for j in range(SW):
            for i in range(3): blend(px, x + (j + 4 + i) % SW, y + j, W, 0.35)
            blend(px, x + (j + 14) % SW, y + j, W, 0.35)
    elif s == 'glow':
        for j in range(SW // 4, SW * 3 // 4):
            for i in range(SW // 4, SW * 3 // 4): blend(px, x + i, y + j, W, 0.35)
    elif s == 'tile':
        t = rgb(hexc(mat.get('c2', '#bfc4c9')), 1)
        for k in range(0, SW, 8):
            for j in range(SW): px[x + k, y + j] = t + (255,); px[x + j, y + k] = t + (255,)
    elif s == 'fabric':
        for j in range(SW):
            for i in range(SW):
                if (i + j) & 1 == 0: blend(px, x + i, y + j, K, 0.06)
    elif s in ('porcelain', 'paint'):
        for j in range(2):
            for i in range(SW): blend(px, x + i, y + j, W, 0.12)
    elif s == 'dark':
        for j in range(SW):
            for i in range(2): blend(px, x + (j + 8 + i) % SW, y + j, W, 0.07)
    for i in range(SW): blend(px, x + i, y + SW - 1, K, 0.05)
    if mat.get('a'):
        al = round(255 * mat['a'])
        for j in range(SW):
            for i in range(SW): px[x + i, y + j] = px[x + i, y + j][:3] + (al,)


def build(spec):
    mats = list(spec['mats'])
    if len(mats) > 16: raise SystemExit(spec['name'] + ': max 16 materials')
    img = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
    slot = {}
    for i, m in enumerate(mats):
        slot[m] = ((i % 4) * SW, (i // 4) * SW)
        paint(img, *slot[m], spec['mats'][m])
    U = 16 / TEX
    els = []
    for c in spec['cubes']:
        f, t = c['f'], c['t']
        sz = [t[i] - f[i] for i in range(3)]
        sx, sy = slot[c['m']]
        faces = {}
        for fn in ('north', 'east', 'south', 'west', 'up', 'down'):
            if fn in c.get('hide', []): continue
            w, h = (sz[0], sz[1]) if fn in ('north', 'south') else (sz[2], sz[1]) if fn in ('east', 'west') else (sz[0], sz[2])
            w = max(0.25, min(4, w)); h = max(0.25, min(4, h))
            u0, v0 = sx * U + 0.05, sy * U + 0.05
            faces[fn] = {'uv': [round(u0, 4), round(v0, 4), round(u0 + min(w, 3.9), 4), round(v0 + min(h, 3.9), 4)], 'texture': '#0'}
        e = {'name': c['n'], 'from': f, 'to': t}
        if c.get('r'):
            ax, ang = c['r'][0], c['r'][1]
            e['rotation'] = {'angle': ang, 'axis': ax, 'origin': c['r'][2] if len(c['r']) > 2 else [8, 8, 8]}
        e['faces'] = faces
        els.append(e)
    model = {'credit': 'Made with Blockbench', 'textures': {'0': 'pridefurniture:block/' + spec['name']}, 'elements': els}
    buf = io.BytesIO(); img.save(buf, 'PNG')
    return {'model': model, 'png': 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode(), 'name': spec['name']}


def selftest():
    for n in ('toaster', 'plant_monstera', 'shower'):          # these bundles came out of real Blockbench
        mine = build(json.load(open(f'{ROOT}/models-src/spec/{n}.json')))['model']['elements']
        bb = json.load(open(f'{ROOT}/models-src/out/{n}.bundle.json'))['model']
        bb = json.loads(bb) if isinstance(bb, str) else bb
        for e, o in zip(mine, bb['elements'], strict=True):
            assert (e['from'], e['to'], e.get('rotation')) == (o['from'], o['to'], o.get('rotation')), (n, e['name'])
            assert set(e['faces']) == set(o['faces']), (n, e['name'])
            for f, v in e['faces'].items(): assert all(abs(a - b) < 1e-3 for a, b in zip(v['uv'], o['faces'][f]['uv'])), (n, e['name'], f)
    print('selftest ok')


if sys.argv[1:] == ['--selftest']: selftest(); sys.exit()
for n in sys.argv[1:]:
    s = json.load(open(f'{ROOT}/models-src/spec/{n}.json'))
    json.dump(build(s), open(f'{ROOT}/models-src/out/{n}.bundle.json', 'w'))
    print(n, len(s['cubes']), 'cubes')
