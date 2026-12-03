#!/usr/bin/env python3
"""Pride Furniture batch 2, sections A + B: fancy shelves & display, living room & dining.
Self-contained: model specs (merged into specs.py), the block table rows, recipes, tips and categories
(merged into gen_assets.py), and displays.json (where every shelf shows its items, storage sections, click zones),
which TileDisplay / DisplayRenderer read at runtime.

Spot = [x, y, z, size, mode, yaw] in north-facing model pixels.  mode: 0 stand on surface y, 1 lie flat on y,
2 hang below point y, 3 flat on a wall (centre y), 4 weapon lying sideways, 5 weapon standing up, 6 record spine,
7 book spines (non-books shown as items)."""
import json, math, os

SPECS, LAYOUT, B, RECIPES, CATEGORY = {}, {}, [], [], {}
PARTS = []          # extra models the renderer draws (item-model trick so they get baked)
STATE = {}          # blockstate overrides: id -> list of multipart parts
ITEMS = [('furniture_key', 'Furniture Key'), ('fabric_bin', 'Fabric Storage Bin')]
KINDS = ['SHELF', 'CASE', 'CUBBY', 'LIBRARY', 'RECORDS', 'TURNTABLE', 'MANNEQUIN', 'PLANTER', 'TABLE', 'HUTCH',
         'SIDEBOARD', 'RECLINER', 'ROCKER', 'GRANDFATHER', 'PIANO', 'HALLTREE']


def C(n, f, t, m, **kw):
    d = {'n': n, 'f': [round(v, 3) for v in f], 't': [round(v, 3) for v in t], 'm': m}
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def spec(name, mats, cubes, camH=8):
    assert len(mats) <= 16, name
    for c in cubes:
        for v in c['f'] + c['t']: assert -16.5 <= v <= 32.5, (name, c['n'], v)
        c['f'] = [max(-16, min(32, v)) for v in c['f']]; c['t'] = [max(-16, min(32, v)) for v in c['t']]
        if 'r' in c: assert c['r'][1] in (-45, -22.5, 0, 22.5, 45), (name, c['n'])
        assert c['m'] in mats, (name, c['m'])
    SPECS[name] = {'name': name, 'mats': mats, 'cubes': cubes, 'camH': camH}


def piece(bid, name, kind, flags, cat, recipe, spots=(), sec=(), **extra):
    """sec: [first slot, size, name, click zone [x0 y0 z0 x1 y1 z1] or None]; slot count = spots + sections"""
    slots = len(spots) + sum(s[1] for s in sec)
    B.append((bid, name, kind, flags, slots))
    CATEGORY[bid] = cat
    RECIPES.append((bid, recipe))
    lay = {'spots': [[round(v, 3) for v in s] for s in spots], 'sec': [list(s) for s in sec]}
    lay.update(extra)
    LAYOUT[bid] = lay


def secs(n_spots, *parts):
    """[(size, name, zone)] -> sections with slot ranges right after the display spots"""
    out, at = [], n_spots
    for size, nm, zone in parts:
        out.append([at, size, nm, zone]); at += size
    return out


def knob(n, x, y, z0=0.3, m='knob', s=0.8):
    return [C(n, [x - s / 2, y - s / 2, z0], [x + s / 2, y + s / 2, z0 + 0.7], m)]


def bar_h(n, x0, x1, y, z=0.0, m='knob'):
    return [C(n, [x0, y - 0.35, z], [x1, y + 0.35, z + 0.55], m),
            C(n + '_a', [x0, y - 0.3, z + 0.45], [x0 + 0.5, y + 0.3, z + 0.9], m),
            C(n + '_b', [x1 - 0.5, y - 0.3, z + 0.45], [x1, y + 0.3, z + 0.9], m)]


def panel(n, x0, x1, y0, y1, z=0.9, m='door', trim='trim', d=0.7):
    """raised-panel front: slab + 4 rails"""
    return [C(n, [x0, y0, z], [x1, y1, z + d], m),
            C(n + '_rt', [x0, y1 - 1.1, z - 0.3], [x1, y1, z], trim), C(n + '_rb', [x0, y0, z - 0.3], [x1, y0 + 1.1, z], trim),
            C(n + '_rl', [x0, y0 + 1.1, z - 0.3], [x0 + 1.1, y1 - 1.1, z], trim), C(n + '_rr', [x1 - 1.1, y0 + 1.1, z - 0.3], [x1, y1 - 1.1, z], trim)]


def glass_door(n, x0, x1, y0, y1, z, mullion=True, frame='trim', glass='glass'):
    c = [C(n + '_t', [x0, y1 - 1, z], [x1, y1, z + 0.7], frame), C(n + '_b', [x0, y0, z], [x1, y0 + 1, z + 0.7], frame),
         C(n + '_l', [x0, y0 + 1, z], [x0 + 1, y1 - 1, z + 0.7], frame), C(n + '_r', [x1 - 1, y0 + 1, z], [x1, y1 - 1, z + 0.7], frame),
         C(n + '_g', [x0 + 1, y0 + 1, z + 0.3], [x1 - 1, y1 - 1, z + 0.4], glass)]
    if mullion:
        ym = (y0 + y1) / 2
        c.append(C(n + '_mh', [x0 + 1, ym - 0.25, z + 0.15], [x1 - 1, ym + 0.25, z + 0.55], frame))
    return c


def turned_leg(n, x, z, y0, y1, w=1.6, m='body', ring='trim'):
    """a lathe-turned leg: square top block, thinner shaft with rings, a little foot"""
    h = y1 - y0
    cx, cz = x + w / 2, z + w / 2
    return [C(n + '_top', [x, y1 - h * 0.22, z], [x + w, y1, z + w], m),
            C(n + '_shaft', [cx - w * 0.32, y0 + h * 0.12, cz - w * 0.32], [cx + w * 0.32, y1 - h * 0.22, cz + w * 0.32], m),
            C(n + '_ring1', [cx - w * 0.45, y1 - h * 0.3, cz - w * 0.45], [cx + w * 0.45, y1 - h * 0.25, cz + w * 0.45], ring),
            C(n + '_ring2', [cx - w * 0.42, y0 + h * 0.45, cz - w * 0.42], [cx + w * 0.42, y0 + h * 0.5, cz + w * 0.42], ring),
            C(n + '_foot', [cx - w * 0.4, y0, cz - w * 0.4], [cx + w * 0.4, y0 + h * 0.12, cz + w * 0.4], m)]


# ------------------------------------------------------------------ materials
def M(c, s='paint', **kw):
    d = {'c': c, 's': s}; d.update(kw); return d


F8 = {'white': (M('#eceae4'), M('#f6f4ef')), 'oak': (M('#b9874f', 'wood'), M('#c9965c', 'wood')),
      'walnut': (M('#5a3b26', 'wood'), M('#6b4730', 'wood')), 'cherry': (M('#7e3324', 'wood'), M('#93402e', 'wood')),
      'black': (M('#2a292e'), M('#36353b')), 'shabby': (M('#ebe5d8', 'granite', c2='#a08262', c3='#fbf8f1'), M('#f2ede2', 'granite', c2='#a8896a', c3='#ffffff')),
      'sage': (M('#9fb39a'), M('#adc1a8')), 'navy': (M('#2f3f5e'), M('#3a4b6d'))}
FNAME = {'white': 'White', 'oak': 'Oak', 'walnut': 'Walnut', 'cherry': 'Cherry', 'black': 'Black', 'shabby': 'Shabby Chic',
         'sage': 'Sage Green', 'navy': 'Navy'}
FDYE = {'white': ('minecraft:dye', 15), 'oak': ('minecraft:log', 0), 'walnut': ('minecraft:dye', 3), 'cherry': ('minecraft:dye', 1),
        'black': ('minecraft:dye', 0), 'shabby': ('minecraft:dye', 7), 'sage': ('minecraft:dye', 2), 'navy': ('minecraft:dye', 4)}
BRASS, GOLD, CHROME = M('#c9a24a', 'metal'), M('#d8b24e', 'metal'), M('#dfe3e8', 'metal')
IRON, DARK = M('#2b2c30', 'dark'), M('#1c1c1f', 'dark')
GLASS = M('#d6eef5', 'glass', a=0.28)
MIRROR = M('#c9d8e2', 'metal')
FABRIC = {'pink': ('#e98bb8', '#f2a6c9'), 'gray': ('#8a8d93', '#9da0a6'), 'navy': ('#34456a', '#40527a'), 'sage': ('#8fa88a', '#a1b99c')}
CNAME = {'pink': 'Pink', 'gray': 'Gray', 'navy': 'Navy', 'sage': 'Sage', 'leather': 'Leather'}
WOOL = {'pink': 6, 'gray': 7, 'navy': 11, 'sage': 13, 'leather': 12}
PRIDE = ['#e40303', '#ff8c00', '#ffed00', '#008026', '#004dff', '#750787']


def wood(f):
    body, trim = F8[f]
    return {'body': body, 'trim': trim, 'door': trim, 'knob': BRASS if f not in ('black',) else CHROME}


def fd(f):
    return {'D': {'item': FDYE[f][0], 'data': FDYE[f][1]}}


def st(x, y, z, s=5, yaw=0): return [x, y, z, s, 0, yaw]
def flat(x, y, z, s=5, yaw=0): return [x, y, z, s, 1, yaw]
def hang(x, y, z, s=5, yaw=0): return [x, y, z, s, 2, yaw]
def wall(x, y, z, s=4, yaw=0): return [x, y, z, s, 3, yaw]


# ================================================================== A. shelves & display
def floating():
    for f in ('oak', 'walnut', 'white', 'glass'):
        if f == 'glass':
            mats = {'board': GLASS, 'trim': BRASS, 'bracket': BRASS, 'screw': M('#8a6f30', 'metal')}
        else:
            mats = {'board': F8[f][0], 'trim': F8[f][1], 'bracket': BRASS, 'screw': M('#8a6f30', 'metal')}
        for wide in (False, True):
            W = 32 if wide else 16
            bid = f'floating_shelf_{"wide_" if wide else ""}{f}'
            c = [C('board', [0.5, 5, 9], [W - 0.5, 6.4, 16], 'board')]
            if f == 'glass':
                c += [C('edge', [0.5, 4.8, 8.8], [W - 0.5, 5.2, 9.0], 'trim'), C('edge_top', [0.5, 6.4, 8.8], [W - 0.5, 6.6, 9.2], 'trim')]
            else:
                c += [C('lip', [0.5, 4.6, 8.6], [W - 0.5, 6.8, 9.1], 'trim'), C('bead', [0.5, 4.3, 8.9], [W - 0.5, 4.6, 9.4], 'trim')]
            for i, x in enumerate((2.5, W / 2 - 0.5, W - 3.5) if wide else (2.5, 12.5)):
                c += [C(f'plate{i}', [x, 0.8, 15.3], [x + 1, 6, 16], 'bracket'), C(f'arm{i}', [x, 4.2, 10], [x + 1, 5, 16], 'bracket'),
                      C(f'brace{i}', [x + 0.15, 1.6, 12.3], [x + 0.85, 5.6, 13.1], 'bracket', r=['x', 45, [x + 0.5, 3.4, 13.4]]),
                      C(f'scr{i}a', [x + 0.3, 1.4, 15.1], [x + 0.7, 1.8, 15.3], 'screw'), C(f'scr{i}b', [x + 0.3, 3.4, 15.1], [x + 0.7, 3.8, 15.3], 'screw')]
            spec(bid, mats, c, 5)
            xs = (4, 12, 20, 28) if wide else (2.6, 6.2, 9.8, 13.4)
            nm = ('Glass & Brass' if f == 'glass' else FNAME[f]) + (' Wide Floating Shelf' if wide else ' Floating Shelf')
            rec = ['GGG', 'N N'] if f == 'glass' else ['PPP', 'NDN']
            if wide: rec = [rec[0] * 1, rec[0], rec[1]]
            piece(bid, nm, 'SHELF', 'w' + ('g' if f == 'glass' else '') if wide else ('g' if f == 'glass' else ''), 'Shelves & Display',
                  ('shaped', rec, 1, fd(f) if f != 'glass' else {}), [st(x, 6.4, 12.6, 6 if wide else 5) for x in xs],
                  secs(4, (0, '', None)))


def corner():
    r = 14.0
    for f in ('oak', 'walnut', 'white', 'black'):
        mats = dict(wood(f))
        c = [C('back', [1.6, 0, 15.2], [16, 16, 16], 'body'), C('side', [15.2, 0, 1.6], [16, 16, 15.2], 'body')]
        spots = []
        for t, y in enumerate((0.4, 5.6, 10.8, 15.0)):
            th = 1.0
            for k in range(5):        # stepped quarter disc, bands from the back wall forward
                d0, d1 = k * r / 5, (k + 1) * r / 5
                wdt = math.sqrt(r * r - ((d0 + d1) / 2) ** 2)
                c.append(C(f'b{t}_{k}', [16 - wdt, y, 16 - d1], [16, y + th, 16 - d0], 'body' if t < 3 else 'trim'))
                if t < 3: c.append(C(f'lip{t}_{k}', [16 - wdt - 0.3, y + th, 16 - d1], [16 - wdt + 0.3, y + th + 0.6, 16 - d0], 'trim'))
            if t < 3:
                for a in (24, 66):
                    rr = 8.5
                    spots.append(st(16 - rr * math.sin(math.radians(a)), y + th, 16 - rr * math.cos(math.radians(a)), 4.2, a))
        c += [C('post', [15.0, 0, 15.0], [16, 16.4, 16], 'trim'), C('finial', [15.1, 16.4, 15.1], [15.9, 17.2, 15.9], 'knob'),
              C('crest_b', [3, 16, 15.4], [15, 17.4, 16], 'trim'), C('crest_s', [15.4, 16, 3], [16, 17.4, 15], 'trim')]
        spec(f'corner_shelf_{f}', mats, c, 8)
        piece(f'corner_shelf_{f}', f'{FNAME[f]} Corner Shelf', 'SHELF', '', 'Shelves & Display',
              ('shaped', ['P  ', 'PD ', 'PPP'], 1, fd(f)), spots)


def ladder():
    t225 = math.tan(math.radians(22.5))
    for f in ('oak', 'walnut', 'white', 'black'):
        mats = wood(f)
        c = []
        for side, x in (('l', 0.5), ('r', 14.3)):
            c.append(C(f'rail_{side}', [x, 0, 1.0], [x + 1.2, 32, 2.2], 'body', r=['x', 22.5, [x + 0.6, 0, 1.6]]))
            c.append(C(f'foot_{side}', [x - 0.1, 0, 0.6], [x + 1.3, 0.6, 3.2], 'trim'))
        spots = []
        for i, y in enumerate((2.5, 8.5, 14.5, 20.5, 26.0)):
            zf = 1.6 + (y + 0.5) * t225 + 0.6
            c.append(C(f'shelf{i}', [1.6, y, zf], [14.4, y + 1, 15.6], 'body'))
            c.append(C(f'edge{i}', [1.6, y - 0.2, zf - 0.3], [14.4, y + 1.2, zf], 'trim'))
            c.append(C(f'back{i}', [1.6, y + 1, 15.0], [14.4, y + 2.2, 15.6], 'trim'))
            depth = 15.6 - zf
            s = max(3.2, min(5.5, depth * 0.85))
            for x in (5.2, 10.8):
                spots.append(st(x, y + 1, (zf + 15.4) / 2, s))
        spec(f'ladder_shelf_{f}', mats, c, 15)
        piece(f'ladder_shelf_{f}', f'{FNAME[f]} Leaning Ladder Shelf', 'SHELF', 't', 'Shelves & Display',
              ('shaped', ['P P', 'PDP', 'P P'], 1, fd(f)), spots)


def cubbies():
    for f in ('white', 'oak', 'walnut', 'black'):
        mats = wood(f)
        mats['back'] = M('#d8d2c6') if f == 'white' else F8[f][0]
        for big in (False, True):
            n = 3 if big else 2
            W = 32 if big else 16
            th = 1.0
            cx, cy = (W - (n + 1) * th) / n, (W - 0.6 - (n + 1) * th) / n
            cell = min(cx, cy)
            c = [C('back', [0, 0, 15.2], [W, W, 16], 'back'), C('kick', [0.5, 0, 1.5], [W - 0.5, 0.6, 15], 'body')]
            c += [C(f'post{i}', [i * (cx + th), 0.6, 1], [i * (cx + th) + th, W - 0.6, 15.2], 'body') for i in range(n + 1)]
            c += [C(f'board{i}', [th, 0.6 + i * (cy + th), 1], [W - th, 0.6 + i * (cy + th) + th, 15.2], 'body') for i in range(n)]
            c += [C('edge_top', [0, W - 0.6, 0.6], [W, W, 15.6], 'trim'), C('edge_front', [0, W - 1.2, 0.5], [W, W - 0.6, 1.0], 'trim')]
            spots = []
            for j in range(n):            # rows bottom-up
                for i in range(n):
                    spots.append(st(th + i * (cx + th) + cx / 2, 0.6 + th + j * (cy + th), 7.5, min(6.5, cell * 0.7)))
            bid = f'cube_storage_{"3x3" if big else "2x2"}_{f}'
            spec(bid, mats, c, W / 2)
            piece(bid, f'{FNAME[f]} Cube Storage ({"3×3" if big else "2×2"})', 'CUBBY', 'wt' if big else '', 'Shelves & Display',
                  ('shaped', ['PPP', 'PDP', 'PPP'] if big else ['PP', 'DP'], 1, fd(f)), spots,
                  secs(n * n, *[(9, f'Bin {k + 1}', None) for k in range(n * n)]), cell=round(cell, 3))
    # the bin itself (item model + drawn into cubbies)
    spec('fabric_bin', {'fab': M('#b8ad9c', 'fabric'), 'rim': M('#8f8574', 'fabric'), 'dark': DARK, 'tag': BRASS},
         [C('body', [2, 0, 2], [14, 11, 14], 'fab'), C('rim', [1.8, 10.2, 1.8], [14.2, 11.2, 14.2], 'rim'),
          C('hole', [5.8, 8, 1.85], [10.2, 9.3, 2], 'dark'), C('hole_b', [5.8, 8, 14], [10.2, 9.3, 14.15], 'dark'),
          C('tag', [6.4, 3.6, 1.75], [9.6, 5.8, 2], 'tag'), C('tag_in', [6.8, 4, 1.7], [9.2, 5.4, 1.8], 'fab'),
          C('seam_l', [1.9, 0, 1.9], [2.3, 10.2, 2.3], 'rim'), C('seam_r', [13.7, 0, 1.9], [14.1, 10.2, 2.3], 'rim')], 6)


def victorian():
    for f, wd, tr in (('mahogany', M('#5e2418', 'wood'), GOLD), ('ivory', M('#efe8da'), GOLD)):
        mats = {'body': wd, 'trim': tr, 'mirror': MIRROR, 'dark': M('#3a170f', 'wood') if f == 'mahogany' else M('#d9cfbb')}
        c = [C('plinth', [0.5, 0, 1.5], [15.5, 2, 15.5], 'body'), C('plinth_bead', [0.3, 1.4, 1.2], [15.7, 2.1, 1.6], 'trim'),
             C('mirror', [2, 2, 14.8], [14, 28, 15.2], 'mirror'), C('back', [1, 2, 15.2], [15, 28, 16], 'body')]
        for i, (x, z) in enumerate(((0.6, 1.6), (13.4, 1.6), (0.6, 13.4), (13.4, 13.4))):
            c += turned_leg(f'col{i}', x, z, 2, 28, 2.0, 'body', 'trim')
        spots = []
        for i, y in enumerate((2.1, 8.9, 15.7, 22.5)):
            if i:
                c += [C(f'shelf{i}', [2.4, y - 0.8, 2], [13.6, y, 14.8], 'body'), C(f'gold{i}', [2.4, y - 0.9, 1.7], [13.6, y + 0.1, 2.1], 'trim'),
                      C(f'drop{i}', [6, y - 1.6, 1.8], [10, y - 0.8, 2.2], 'dark')]
            for x in (5.4, 10.6):
                spots.append(st(x, y, 8.2, 4.6))
        # crown: cornice, broken pediment with scrolls, finials
        c += [C('cornice', [0, 28, 1], [16, 29.2, 16], 'body'), C('cornice_g', [-0.2, 28.7, 0.7], [16.2, 29.4, 1.1], 'trim'),
              C('ped_l', [1.5, 29.2, 2], [7, 30.4, 3.2], 'body', r=['z', 22.5, [1.5, 29.2, 2.6]]),
              C('ped_r', [9, 29.2, 2], [14.5, 30.4, 3.2], 'body', r=['z', -22.5, [14.5, 29.2, 2.6]]),
              C('scroll_l', [6.3, 30.8, 2.1], [7.5, 32, 3.1], 'trim'), C('scroll_r', [8.5, 30.8, 2.1], [9.7, 32, 3.1], 'trim'),
              C('urn', [7.4, 29.4, 2.2], [8.6, 31.4, 3.4], 'trim'), C('fin_l', [0.4, 29.2, 1.4], [1.6, 31, 2.6], 'trim'),
              C('fin_r', [14.4, 29.2, 1.4], [15.6, 31, 2.6], 'trim'), C('apron', [2.4, 26.5, 1.6], [13.6, 28, 2.4], 'body'),
              C('apron_g', [4, 26.8, 1.4], [12, 27.6, 1.6], 'trim')]
        bid = f'victorian_shelf_{f}'
        spec(bid, mats, c, 15)
        piece(bid, f'Ornate Victorian Display ({"Mahogany & Gold" if f == "mahogany" else "Ivory & Gold"})', 'SHELF', 't', 'Shelves & Display',
              ('shaped', ['NPN', 'PDP', 'NPN'], 1, {'N': {'item': 'minecraft:gold_ingot'}, 'D': {'item': 'minecraft:dye', 'data': 1 if f == 'mahogany' else 15}}),
              spots)


def curio():
    for f in ('walnut', 'white', 'black'):
        mats = wood(f)
        mats.update(glass=GLASS, shelfg=M('#e6f6fb', 'glass', a=0.4), lock=BRASS, hole=DARK, mirror=MIRROR)
        c = [C('plinth', [0.5, 0, 1.5], [15.5, 1, 15.5], 'trim'), C('base', [0.8, 1, 1.8], [15.2, 4, 15.2], 'body')]
        c += panel('drawer', 1.2, 14.8, 1.2, 3.8, 1.3, 'door', 'trim', 0.5) + bar_h('pull', 6, 10, 2.5, 0.7)
        c += [C('deck', [0.8, 4, 1.4], [15.2, 4.6, 15.2], 'trim'), C('back', [1, 4.6, 15], [15, 29, 15.6], 'mirror'),
              C('back_wood', [0.8, 4.6, 15.6], [15.2, 29, 16], 'body')]
        for i, (x, z) in enumerate(((0.8, 1.4), (14, 1.4), (0.8, 14), (14, 14))):
            c.append(C(f'post{i}', [x, 4.6, z], [x + 1.2, 29, z + 1.2], 'body'))
        c += [C('side_l', [1, 4.6, 2.6], [1.1, 29, 14], 'glass'), C('side_r', [14.9, 4.6, 2.6], [15, 29, 14], 'glass')]
        c += glass_door('door', 2, 14, 4.6, 29, 1.2, False)
        c += [C('lock', [12, 15.4, 0.9], [13, 17, 1.2], 'lock'), C('keyhole', [12.35, 15.8, 0.8], [12.65, 16.5, 0.9], 'hole'),
              C('hinge1', [1.4, 7, 1.2], [2, 8.4, 1.9], 'lock'), C('hinge2', [1.4, 25, 1.2], [2, 26.4, 1.9], 'lock')]
        spots = []
        for i, y in enumerate((4.6, 10.6, 16.6, 22.6)):
            if i: c.append(C(f'shelf{i}', [1.1, y - 0.4, 2.6], [14.9, y, 14.9], 'shelfg'))
            for x in (4.0, 8.0, 12.0):
                spots.append(st(x, y, 8.6, 4.4))
        c += [C('crown', [0.2, 29, 0.8], [15.8, 30.2, 15.8], 'body'), C('crown2', [-0.2, 30.2, 0.4], [16.2, 31, 16], 'trim'),
              C('crest', [5, 31, 0.8], [11, 31.8, 1.6], 'trim')]
        bid = f'curio_cabinet_{f}'
        spec(bid, mats, c, 15)
        lights = [[1.4, y - 0.7, 2.8, 14.6, y - 0.4, 3.4] for y in (10.6, 16.6, 22.6, 29.0)]
        piece(bid, f'{FNAME[f]} Glass Curio Cabinet', 'CASE', 'tg', 'Shelves & Display',
              ('shaped', ['PGP', 'GLG', 'PCP'], 1, dict(fd(f), L={'item': 'minecraft:glowstone_dust'})), spots,
              secs(12, (9, 'Drawer', [0, 0, 0, 16, 4, 16])), lights=lights, light=0xFFF4D8)


def library():
    for f in ('oak', 'walnut', 'cherry', 'white'):
        mats = wood(f)
        mats.update(back=F8[f][0] if f != 'white' else M('#dcd6ca'), rail=BRASS, dark=DARK)
        low = [C('plinth', [0, 0, 7.6], [16, 2, 16], 'trim'), C('plinth_cap', [0, 2, 7.8], [16, 2.4, 16], 'body'),
               C('side_l', [0, 2, 8], [1, 32, 16], 'body'), C('side_r', [15, 2, 8], [16, 32, 16], 'body'),
               C('back', [1, 2, 15.4], [15, 32, 16], 'back'), C('pil_l', [0, 2.4, 7.6], [1.2, 32, 8], 'trim'),
               C('pil_r', [14.8, 2.4, 7.6], [16, 32, 8], 'trim'), C('div_lo', [7.7, 2.4, 9], [8.3, 9.5, 15.4], 'body')]
        for i, y in enumerate((9.5, 17.5, 25.5)):
            low += [C(f'board{i}', [1, y, 8], [15, y + 1, 15.4], 'body'), C(f'edge{i}', [1, y - 0.2, 7.7], [15, y + 1.1, 8.1], 'trim')]
        top = [C('side_l', [0, 0, 8], [1, 14, 16], 'body'), C('side_r', [15, 0, 8], [16, 14, 16], 'body'),
               C('back', [1, 0, 15.4], [15, 14, 16], 'back'), C('pil_l', [0, 0, 7.6], [1.2, 13, 8], 'trim'),
               C('pil_r', [14.8, 0, 7.6], [16, 13, 8], 'trim')]
        for i, y in enumerate((1.5, 9.5)):
            top += [C(f'board{i}', [1, y, 8], [15, y + 1, 15.4], 'body'), C(f'edge{i}', [1, y - 0.2, 7.7], [15, y + 1.1, 8.1], 'trim')]
        top += [C('frieze', [0, 10.5, 7.4], [16, 13, 8.2], 'body'), C('cornice', [-0.1, 13, 6.8], [16.1, 14.2, 16], 'trim'),
                C('cornice2', [-0.1, 14.2, 7.4], [16.1, 15.4, 16], 'body'),
                C('rail', [-0.1, 11.6, 5.6], [16.1, 12.4, 6.4], 'rail'), C('rail_br1', [3.6, 11.7, 6.4], [4.4, 12.3, 7.4], 'rail'),
                C('rail_br2', [11.6, 11.7, 6.4], [12.4, 12.3, 7.4], 'rail')]
        top += [C(f'dentil{k}', [0.6 + k * 1.9, 12.4, 7.0], [1.6 + k * 1.9, 13, 7.4], 'trim') for k in range(8)]
        bid = f'library_{f}'
        spec(bid, mats, low, 15)
        spec(f'library_top_{f}', mats, top, 8)
        PARTS.append(f'library_top_{f}')
        spots = []
        for y in (2.4, 10.5, 18.5, 26.5, 34.5):
            spots += [[4.4, y, 11.8, 5, 7, 0], [11.6, y, 11.8, 5, 7, 0]]
        piece(bid, f'{FNAME[f]} Rolling Library Bookcase', 'LIBRARY', 'T', 'Shelves & Display',
              ('shaped', ['PBP', 'PDP', 'PBP'], 1, dict(fd(f), B={'item': 'minecraft:book'})), spots)
    # the rolling ladder: built full size, stored at half scale (models stop at 32), drawn x2
    c = []
    for s, x in (('l', 2), ('r', 13)):
        c += [C(f'rail_{s}', [x, 0.8, 4.4], [x + 1, 45, 5.4], 'wood'), C(f'wheel_{s}', [x - 0.4, 0, 3.8], [x + 1.4, 1.6, 6.0], 'dark'),
              C(f'hook_{s}', [x, 44.4, 5.4], [x + 1, 45.2, 7.0], 'brass'), C(f'hookd_{s}', [x, 43.4, 6.4], [x + 1, 45.2, 7.0], 'brass')]
    c += [C(f'rung{k}', [3, 4 + k * 4.4, 4.5], [13, 4.8 + k * 4.4, 5.3], 'wood') for k in range(9)]
    for e in c:
        e['f'] = [v / 2 for v in e['f']]; e['t'] = [v / 2 for v in e['t']]
    spec('library_ladder', {'wood': M('#8a5a34', 'wood'), 'dark': DARK, 'brass': BRASS}, c, 12)
    PARTS.append('library_ladder')


def honeycomb():
    T = math.tan(math.radians(67.5))
    for f in ('oak', 'walnut', 'white', 'rainbow'):
        if f == 'rainbow':
            mats = {f'h{i}': M(PRIDE[i]) for i in range(6)}
            mats['back'] = M('#f6f4ef')
        else:
            mats = {'h0': F8[f][0], 'back': F8[f][1] if f != 'white' else M('#dcd6ca')}
        w, gap = 6.0, 0.35
        a2 = w / 4                      # half of the flat edge
        hh = a2 * T                     # half height
        L = math.hypot(a2, hh)
        c, spots = [], []
        centres = [(3.1, 4.1), (3.1, 4.1 + 2 * hh + gap), (3.1 + 0.75 * w + gap, 4.1 + hh + gap / 2),
                   (3.1 + 1.5 * w + 2 * gap, 4.1), (3.1 + 1.5 * w + 2 * gap, 4.1 + 2 * hh + gap)]
        for i, (cx, cy) in enumerate(centres):
            m = f'h{i}' if f == 'rainbow' else 'h0'
            th = 0.7
            c += [C(f'x{i}_bot', [cx - a2 - 0.25, cy - hh, 10.5], [cx + a2 + 0.25, cy - hh + th, 16], m),
                  C(f'x{i}_top', [cx - a2 - 0.25, cy + hh - th, 10.5], [cx + a2 + 0.25, cy + hh, 16], m),
                  C(f'x{i}_back', [cx - a2, cy - hh, 15.4], [cx + a2, cy + hh, 16], 'back'),
                  C(f'x{i}_backl', [cx - 2 * a2 + 0.6, cy - hh * 0.45, 15.4], [cx - a2, cy + hh * 0.45, 16], 'back'),
                  C(f'x{i}_backr', [cx + a2, cy - hh * 0.45, 15.4], [cx + 2 * a2 - 0.6, cy + hh * 0.45, 16], 'back')]
            for nm, sx, sy, ang in (('lb', -1, -1, 22.5), ('lt', -1, 1, -22.5), ('rb', 1, -1, -22.5), ('rt', 1, 1, 22.5)):
                mx, my = cx + sx * 1.5 * a2, cy + sy * hh / 2
                c.append(C(f'x{i}_{nm}', [mx - th / 2, my - L / 2, 10.5], [mx + th / 2, my + L / 2, 16], m, r=['z', ang, [mx, my, 13.2]]))
            spots.append(st(cx, cy - hh + th, 13.2, 3.6))
        bid = f'honeycomb_shelf_{f}'
        spec(bid, mats, c, 8)
        piece(bid, ('Pride Rainbow' if f == 'rainbow' else FNAME[f]) + ' Honeycomb Shelves', 'SHELF', 'n', 'Shelves & Display',
              ('shapeless', [{'type': 'forge:ore_dict', 'ore': 'plankWood'}] * 3 + (
                  [{'item': 'minecraft:dye', 'data': d} for d in (1, 14, 11, 10, 4, 5)] if f == 'rainbow' else [fd(f)['D']]), 2),
              spots)


def racks():
    oak = M('#b9874f', 'wood')
    # mug rack: scalloped backboard, top shelf, 4 brass cup hooks
    mats = {'board': M('#f2ede2'), 'trim': M('#e2dccf'), 'hook': BRASS, 'shelf': oak}
    c = [C('board', [1, 3, 15.2], [15, 12, 16], 'board'), C('scal1', [2, 12, 15.2], [6, 12.8, 16], 'board'),
         C('scal2', [10, 12, 15.2], [14, 12.8, 16], 'board'), C('scal3', [6.5, 12, 15.2], [9.5, 13.4, 16], 'board'),
         C('shelf', [0.5, 12, 11], [15.5, 13, 16], 'shelf'), C('shelf_lip', [0.5, 13, 11], [15.5, 13.6, 11.5], 'shelf'),
         C('br_l', [1.5, 9.5, 12.5], [2.3, 12, 15.2], 'shelf'), C('br_r', [13.7, 9.5, 12.5], [14.5, 12, 15.2], 'shelf'),
         C('rail', [1, 3, 14.8], [15, 3.6, 15.2], 'trim')]
    spots = []
    for i, x in enumerate((3.2, 6.4, 9.6, 12.8)):
        c += [C(f'arm{i}', [x - 0.3, 6.2, 12.8], [x + 0.3, 6.8, 15.2], 'hook'), C(f'tip{i}', [x - 0.3, 6.2, 12.4], [x + 0.3, 7.8, 13.0], 'hook')]
        spots.append(hang(x, 6.3, 12.7, 4.4))
    spots += [st(x, 13, 13.4, 3.6) for x in (3.5, 8, 12.5)]
    spec('mug_rack', mats, c, 8)
    piece('mug_rack', 'Mug Rack', 'SHELF', 'n', 'Shelves & Display',
          ('shaped', ['PPP', 'N N'], 1, {}), spots)
    # wall hooks: oak plank, 3 iron double hooks
    mats = {'board': oak, 'trim': M('#8a5a34', 'wood'), 'iron': IRON}
    c = [C('board', [0.5, 9, 15], [15.5, 12.5, 16], 'board'), C('cham_t', [0.5, 12.5, 15.4], [15.5, 12.9, 16], 'trim'),
         C('cham_b', [0.5, 8.6, 15.4], [15.5, 9, 16], 'trim')]
    spots = []
    for i, x in enumerate((3.5, 8, 12.5)):
        c += [C(f'stem{i}', [x - 0.4, 7, 14.2], [x + 0.4, 11, 15], 'iron'), C(f'curl{i}', [x - 0.4, 6.2, 12.2], [x + 0.4, 7, 14.6], 'iron'),
              C(f'tip{i}', [x - 0.4, 6.2, 12.0], [x + 0.4, 8.2, 12.8], 'iron'), C(f'up{i}', [x - 0.35, 10.4, 13], [x + 0.35, 11, 14.2], 'iron'),
              C(f'ball{i}', [x - 0.5, 10.3, 12.6], [x + 0.5, 11.3, 13.2], 'iron'), C(f'plate{i}', [x - 0.9, 9.6, 14.7], [x + 0.9, 11.8, 15], 'iron')]
        spots.append(hang(x, 6.6, 12.4, 6))
    spec('wall_hooks', mats, c, 8)
    piece('wall_hooks', 'Wall Hooks', 'SHELF', 'n', 'Shelves & Display', ('shaped', ['PPP', 'I I'], 1, {}), spots)
    # pegboard
    for f, col in (('tan', '#c8a473'), ('white', '#efece6'), ('pink', '#ef9fc8')):
        mats = {'board': M(col), 'frame': M('#8a5a34', 'wood') if f == 'tan' else M('#d8d2c6') if f == 'white' else M('#c96d9e'), 'hole': DARK}
        c = [C('board', [0.6, 0.6, 15.2], [15.4, 15.4, 16], 'board'),
             C('fr_t', [0, 15.2, 14.6], [16, 16, 16], 'frame'), C('fr_b', [0, 0, 14.6], [16, 0.8, 16], 'frame'),
             C('fr_l', [0, 0.8, 14.6], [0.8, 15.2, 16], 'frame'), C('fr_r', [15.2, 0.8, 14.6], [16, 15.2, 16], 'frame')]
        c += [C(f'h{i}{j}', [2.4 + i * 2.25, 2.4 + j * 2.25, 15.12], [2.9 + i * 2.25, 2.9 + j * 2.25, 15.2], 'hole') for i in range(6) for j in range(6)]
        spots = [wall(2.6 + i * 3.6, 2.6 + j * 3.6, 14.0, 3.4) for j in range(4) for i in range(4)]
        spec(f'pegboard_{f}', mats, c, 8)
        piece(f'pegboard_{f}', f'{f.title()} Pegboard', 'SHELF', 'n', 'Shelves & Display',
              ('shaped', ['PPP', 'PDP', 'PPP'], 2, {'D': {'item': 'minecraft:dye', 'data': {'tan': 14, 'white': 15, 'pink': 9}[f]}}),
              spots)


def plant_stand():
    for f in ('oak', 'iron'):
        mats = {'body': M('#b9874f', 'wood') if f == 'oak' else IRON, 'board': M('#c9965c', 'wood') if f == 'oak' else M('#3a3d42', 'dark'),
                'trim': M('#8a5a34', 'wood') if f == 'oak' else M('#4a4d52', 'metal')}
        c, spots = [], []
        for i, (y, z0, z1) in enumerate(((3, 1, 6), (8, 6, 11), (13, 11, 16))):
            c += [C(f'tier{i}', [1, y, z0], [15, y + 1, z1], 'board'), C(f'lip{i}', [1, y + 1, z0], [15, y + 1.5, z0 + 0.5], 'trim')]
            for x in (4.6, 11.4):
                spots.append(st(x, y + 1, (z0 + z1) / 2, 5.6))
        for side, x in (('l', 1), ('r', 14)):
            c += [C(f'leg_f_{side}', [x, 0, 1], [x + 1, 3, 2], 'body'), C(f'leg_m_{side}', [x, 0, 6], [x + 1, 8, 7], 'body'),
                  C(f'leg_b_{side}', [x, 0, 15], [x + 1, 15, 16], 'body'), C(f'stretch_{side}', [x + 0.2, 1, 2], [x + 0.8, 1.6, 15], 'trim'),
                  C(f'brace_{side}', [x + 0.25, 4, 3], [x + 0.75, 14.5, 3.6], 'trim', r=['x', 45, [x + 0.5, 8, 8]])]
        bid = f'plant_stand_{f}'
        spec(bid, mats, c, 8)
        piece(bid, ('Oak' if f == 'oak' else 'Wrought Iron') + ' Tiered Plant Stand', 'PLANTER', '', 'Shelves & Display',
              ('shaped', ['  P', ' PP', 'PPP'] if f == 'oak' else ['  I', ' II', 'III'], 1, {'I': {'item': 'minecraft:iron_bars'}}),
              spots)


def records():
    for f in ('walnut', 'oak', 'black'):
        mats = wood(f)
        mats.update(inside=M('#2c2420') if f != 'black' else M('#18171a'), leg=M('#2a2a2c', 'dark') if f != 'black' else BRASS)
        c = [C('top', [0, 13, 1], [16, 14, 16], 'body'), C('top_edge', [0, 12.6, 0.8], [16, 13.2, 1.4], 'trim'),
             C('bottom', [0.5, 1.6, 1.5], [15.5, 2.6, 16], 'body'), C('side_l', [0, 1.6, 1.5], [1, 13, 16], 'body'),
             C('side_r', [15, 1.6, 1.5], [16, 13, 16], 'body'), C('back', [1, 2.6, 15.2], [15, 13, 16], 'inside'),
             C('div', [7.6, 2.6, 1.8], [8.4, 13, 15.2], 'body'), C('inner', [1, 2.6, 14.6], [15, 12.6, 15.2], 'inside')]
        for i, (x, z) in enumerate(((1, 2), (14, 2), (1, 14), (14, 14))):
            c.append(C(f'leg{i}', [x + 0.2, 0, z], [x + 0.8, 1.6, z + 0.6], 'leg'))
        spots = []
        for k in range(16):
            x0 = 1.4 if k < 8 else 8.8
            spots.append([x0 + (k % 8) * 0.75 + 0.35, 2.6, 8.4, 1, 6, 0])
        spec(f'record_cabinet_{f}', mats, c, 7)
        piece(f'record_cabinet_{f}', f'{FNAME[f]} Record Cabinet', 'RECORDS', '', 'Music',
              ('shaped', ['PPP', 'PJP', 'P P'], 1, dict(fd(f), J={'item': 'minecraft:jukebox'})), spots)
    # record player
    mats = {'wood': M('#6b4428', 'wood'), 'plat': M('#2a2a2e', 'dark'), 'chrome': CHROME, 'dark': DARK, 'red': M('#e04a4a', 'glow'),
            'felt': M('#3a1a2a', 'fabric'), 'hinge': M('#9aa0a6', 'metal')}
    c = [C('plinth', [1, 0.5, 2], [15, 3, 14], 'wood'), C('plinth_top', [1.2, 3, 2.2], [14.8, 3.2, 13.8], 'dark'),
         C('foot1', [1.5, 0, 2.5], [3, 0.5, 4], 'dark'), C('foot2', [13, 0, 2.5], [14.5, 0.5, 4], 'dark'),
         C('foot3', [1.5, 0, 12], [3, 0.5, 13.5], 'dark'), C('foot4', [13, 0, 12], [14.5, 0.5, 13.5], 'dark'),
         C('platter', [2.6, 3.2, 3.6], [11.4, 3.5, 12.4], 'chrome'), C('mat', [2.9, 3.5, 3.9], [11.1, 3.55, 12.1], 'felt'),
         C('spindle', [6.85, 3.5, 7.85], [7.15, 4.3, 8.15], 'chrome'),
         C('arm_base', [12.2, 3.2, 10.2], [13.8, 4.3, 11.8], 'chrome'), C('arm_rest', [12.6, 3.2, 3.6], [13.4, 4.5, 4.4], 'chrome'),
         C('knob', [13.2, 3.2, 12.6], [14.2, 3.8, 13.6], 'chrome'), C('button', [2, 3.2, 12.8], [3, 3.4, 13.4], 'red'),
         C('led', [3.4, 3.2, 12.9], [3.8, 3.35, 13.3], 'red'), C('hinge_l', [3, 3, 13.8], [5, 3.8, 14.3], 'hinge'),
         C('hinge_r', [11, 3, 13.8], [13, 3.8, 14.3], 'hinge'), C('badge', [6, 1.2, 1.9], [10, 2.2, 2.0], 'chrome')]
    spec('record_player', mats, c, 4)
    spec('turntable_arm', {'chrome': CHROME, 'dark': DARK},
         [C('tube', [12.75, 4.6, 4.2], [13.25, 5.0, 11.2], 'chrome'), C('shell', [12.3, 4.3, 3.2], [13.5, 4.9, 4.4], 'dark'),
          C('stylus', [12.7, 4.0, 3.5], [12.9, 4.3, 3.7], 'chrome'), C('pivot', [12.6, 4.3, 10.6], [13.4, 5.2, 11.4], 'chrome'),
          C('weight', [12.4, 4.4, 11.2], [13.6, 5.4, 12.6], 'dark')], 4)
    PARTS.append('turntable_arm')
    piece('record_player', 'Record Player', 'TURNTABLE', '', 'Music',
          ('shaped', ['GGG', 'PJP'], 1, {'J': {'item': 'minecraft:jukebox'}, 'G': {'item': 'minecraft:glass_pane'}}), [], secs(0, (1, 'Record', None)))


def trophy():
    mats = {'body': M('#5a3b26', 'wood'), 'trim': GOLD, 'glass': GLASS, 'shelfg': M('#e6f6fb', 'glass', a=0.4), 'felt': M('#2d1a3a', 'fabric'),
            'plaque': GOLD, 'dark': DARK}
    c = [C('back', [0, 2, 14], [32, 16, 16], 'body'), C('felt', [1, 3, 13.8], [31, 15, 14], 'felt'),
         C('bottom', [0, 1, 6], [32, 3, 16], 'body'), C('top', [0, 15, 6], [32, 16.2, 16], 'body'),
         C('top_g', [-0.2, 15.6, 5.6], [32.2, 16.4, 6.0], 'trim'), C('bot_g', [-0.2, 0.7, 5.6], [32.2, 1.4, 6.0], 'trim'),
         C('side_l', [0, 3, 6], [1, 15, 14], 'body'), C('side_r', [31, 3, 6], [32, 15, 14], 'body'),
         C('glass', [1, 3, 6.0], [31, 15, 6.2], 'glass'), C('mull', [15.6, 3, 5.8], [16.4, 15, 6.4], 'body'),
         C('shelf', [1, 8.6, 6.4], [31, 9.0, 13.8], 'shelfg'), C('plaque', [12, 1.4, 5.7], [20, 2.6, 6.0], 'plaque'),
         C('lock', [16.6, 8.4, 5.6], [17.4, 9.6, 5.9], 'trim')]
    spots = [st(x, 3, 10, 5) for x in (4, 12, 20, 28)] + [st(x, 9, 10, 5) for x in (4, 12, 20, 28)]
    spec('trophy_case', mats, c, 8)
    piece('trophy_case', 'Lit Trophy Wall Case', 'CASE', 'wgn', 'Shelves & Display',
          ('shaped', ['PGP', 'NLN'], 1, {'N': {'item': 'minecraft:gold_ingot'}, 'L': {'item': 'minecraft:glowstone_dust'}}), spots,
          secs(8, (0, '', None)), lights=[[1.4, 14.4, 6.6, 30.6, 14.8, 7.4]], light=0xFFF8E8)


def weapons():
    mats = {'board': M('#5a3b26', 'wood'), 'trim': M('#3d2a1c', 'wood'), 'peg': BRASS, 'shield': M('#7a1f2b'), 'gold': GOLD}
    c = [C('board', [1, 1, 15], [15, 15, 16], 'board'), C('border_t', [0.5, 14.5, 14.5], [15.5, 15.5, 16], 'trim'),
         C('border_b', [0.5, 0.5, 14.5], [15.5, 1.5, 16], 'trim'), C('border_l', [0.5, 1.5, 14.5], [1.5, 14.5, 16], 'trim'),
         C('border_r', [14.5, 1.5, 14.5], [15.5, 14.5, 16], 'trim'), C('crest', [6.5, 12.6, 14.4], [9.5, 15.4, 15], 'shield'),
         C('crest_g', [7.6, 13.2, 14.3], [8.4, 14.8, 14.4], 'gold')]
    spots = []
    for i, y in enumerate((3.2, 7.2, 11.0)):
        for s, x in (('l', 2.6), ('r', 13.4)):
            c += [C(f'peg{i}{s}', [x - 0.4, y - 0.4, 12.6], [x + 0.4, y + 0.4, 15], 'peg'), C(f'pegt{i}{s}', [x - 0.4, y - 0.4, 12.4], [x + 0.4, y + 0.6, 12.8], 'peg')]
        spots.append([8, y + 0.5, 13.2, 11, 4, 0])
    spec('sword_rack', mats, c, 8)
    piece('sword_rack', 'Sword & Bow Rack', 'SHELF', 'n', 'Shelves & Display',
          ('shaped', ['PSP', 'NPN'], 1, {'S': {'item': 'minecraft:iron_sword'}, 'N': {'item': 'minecraft:gold_nugget'}}), spots)
    mats = {'base': M('#3d2a1c', 'wood'), 'pole': BRASS, 'form': M('#e8dcc8', 'fabric'), 'seam': M('#cdbfa6', 'fabric'), 'cap': M('#3d2a1c', 'wood')}
    c = [C('base', [3, 0, 3], [13, 0.8, 13], 'base'), C('base2', [4.5, 0.8, 4.5], [11.5, 1.6, 11.5], 'base'),
         C('pole', [7.4, 1.6, 7.4], [8.6, 12.5, 8.6], 'pole'), C('collar', [6.8, 11.5, 6.8], [9.2, 12.5, 9.2], 'pole'),
         C('hips', [4.2, 12.5, 5.8], [11.8, 15.5, 10.2], 'form'), C('waist', [4.8, 15.5, 6.2], [11.2, 18, 9.8], 'form'),
         C('chest', [4.0, 18, 5.6], [12, 21.5, 10.4], 'form'), C('bust', [4.6, 18.6, 5.2], [11.4, 21, 5.6], 'form'),
         C('shoulders', [3.6, 21.5, 6.0], [12.4, 23, 10.0], 'form'), C('neck', [7, 23, 7.2], [9, 25, 8.8], 'form'),
         C('cap', [6.6, 25, 6.8], [9.4, 25.6, 9.2], 'cap'), C('finial', [7.6, 25.6, 7.6], [8.4, 26.4, 8.4], 'pole'),
         C('seam', [7.85, 12.5, 5.5], [8.15, 23, 5.8], 'seam')]
    spec('armor_mannequin', mats, c, 15)
    piece('armor_mannequin', 'Armour Mannequin', 'MANNEQUIN', 't', 'Shelves & Display',
          ('shaped', [' W ', 'WAW', ' N '], 1, {'W': {'item': 'minecraft:wool', 'data': 0}, 'A': {'item': 'minecraft:armor_stand'}, 'N': {'item': 'minecraft:gold_ingot'}}),
          [], secs(0, (4, 'Armour', None)))


# ================================================================== B. living room & dining
TABLE_F = ('oak', 'walnut', 'cherry', 'white', 'black')


def tables():
    for f in TABLE_F:
        mats = wood(f)
        mats['top'] = F8[f][1] if f != 'white' else M('#f8f6f1')
        if f == 'white': mats['body'] = M('#e8e4dc')
        # round pedestal table
        c = [C('foot_a', [2, 0, 6.8], [14, 1.4, 9.2], 'body'), C('foot_b', [6.8, 0, 2], [9.2, 1.4, 14], 'body'),
             C('toe_a', [1.6, 0, 6.6], [2.6, 1.8, 9.4], 'trim'), C('toe_b', [13.4, 0, 6.6], [14.4, 1.8, 9.4], 'trim'),
             C('toe_c', [6.6, 0, 1.6], [9.4, 1.8, 2.6], 'trim'), C('toe_d', [6.6, 0, 13.4], [9.4, 1.8, 14.4], 'trim'),
             C('col_base', [6, 1.4, 6], [10, 3, 10], 'body'), C('col', [6.8, 3, 6.8], [9.2, 10, 9.2], 'body'),
             C('ring1', [6.3, 5, 6.3], [9.7, 5.8, 9.7], 'trim'), C('ring2', [6.5, 8, 6.5], [9.5, 8.6, 9.5], 'trim'),
             C('col_top', [5.5, 10, 5.5], [10.5, 11.6, 10.5], 'body'),
             C('apron', [3.5, 11, 3.5], [12.5, 12, 12.5], 'body')]
        c += [C('top_a', [1, 12, 4.1], [15, 13, 11.9], 'top'), C('top_b', [4.1, 12, 1], [11.9, 13, 15], 'top'),
              C('top_c', [2.1, 12, 2.1], [13.9, 13, 13.9], 'top', r=['y', 45, [8, 12, 8]]),
              C('top_d', [2.2, 12.02, 2.2], [13.8, 12.98, 13.8], 'top'), C('edge', [1.2, 11.7, 4.3], [14.8, 12.05, 11.7], 'trim')]
        spec(f'dining_round_{f}', mats, c, 7)
        sp = [flat(8, 13, 3.4, 4.6, 0), flat(12.6, 13, 8, 4.6, 90), flat(8, 13, 12.6, 4.6, 180), flat(3.4, 13, 8, 4.6, 270), st(8, 13, 8, 4.4)]
        piece(f'dining_round_{f}', f'{FNAME[f]} Round Dining Table', 'TABLE', '', 'Dining Room',
              ('shaped', ['PPP', ' P ', 'PDP'], 1, fd(f)), sp)
        # long table (2 wide)
        c = [C('top', [0.4, 12, 1], [31.6, 13.2, 15], 'top'), C('top_edge', [0.2, 11.8, 0.8], [31.8, 12.2, 15.2], 'trim'),
             C('apron_f', [2, 10.4, 2], [30, 12, 2.8], 'body'), C('apron_b', [2, 10.4, 13.2], [30, 12, 14], 'body'),
             C('apron_l', [2, 10.4, 2.8], [2.8, 12, 13.2], 'body'), C('apron_r', [29.2, 10.4, 2.8], [30, 12, 13.2], 'body'),
             C('bead_f', [2, 10.2, 1.8], [30, 10.5, 2.2], 'trim'), C('stretcher', [3.5, 2.4, 7.4], [28.5, 3.4, 8.6], 'body')]
        for i, (x, z) in enumerate(((1.8, 1.8), (28.6, 1.8), (1.8, 12.6), (28.6, 12.6))):
            c += turned_leg(f'leg{i}', x, z, 0, 12, 1.6, 'body', 'trim')
        spec(f'dining_long_{f}', mats, c, 8)
        sp = [flat(x, 13.2, 4, 4.6, 0) for x in (6, 16, 26)] + [flat(x, 13.2, 12, 4.6, 180) for x in (6, 16, 26)] + \
             [st(11, 13.2, 8, 4.2), st(21, 13.2, 8, 4.2)]
        piece(f'dining_long_{f}', f'{FNAME[f]} Long Dining Table', 'TABLE', 'w', 'Dining Room',
              ('shaped', ['PPP', 'PDP', 'P P'], 1, fd(f)), sp)
        # extendable table (3 wide footprint, centred): closed and with the leaf in
        def ext(open_):
            sh = 6 if open_ else 0
            cc = []
            for side, (x0, x1), sgn in (('l', (-10, 8), -1), ('r', (8, 26), 1)):
                a, b = x0 + sgn * sh, x1 + sgn * sh
                ax0, ax1 = (a + 1.6, b) if side == 'l' else (a, b - 1.6)
                cc += [C(f'top_{side}', [a, 12, 1], [b, 13.2, 15], 'top'), C(f'edge_{side}', [a, 11.8, 0.8], [b, 12.2, 15.2], 'trim'),
                       C(f'apron_{side}', [ax0, 10.4, 2], [ax1, 12, 2.8], 'body'), C(f'apronb_{side}', [ax0, 10.4, 13.2], [ax1, 12, 14], 'body')]
                lx = a + 1 if side == 'l' else b - 2.6
                cc += turned_leg(f'leg_{side}f', lx, 1.8, 0, 12, 1.6, 'body', 'trim') + turned_leg(f'leg_{side}b', lx, 12.6, 0, 12, 1.6, 'body', 'trim')
                cc.append(C(f'apron_end_{side}', [lx + 0.4, 10.4, 2.8], [lx + 1.2, 12, 13.2], 'body'))
            if open_:
                cc += [C('leaf', [2, 12, 1], [14, 13.2, 15], 'leaf'), C('leaf_edge', [2, 11.8, 0.8], [14, 12.2, 15.2], 'trim'),
                       C('leaf_seam_l', [1.9, 13.15, 1], [2.1, 13.25, 15], 'trim'), C('leaf_seam_r', [13.9, 13.15, 1], [14.1, 13.25, 15], 'trim')]
            else:
                cc += [C('seam', [7.9, 13.15, 1], [8.1, 13.25, 15], 'trim')]
            return cc
        m2 = dict(mats, leaf=M('#d9b582', 'wood') if f != 'white' and f != 'black' else F8[f][1])
        spec(f'dining_ext_{f}', m2, ext(False), 8)
        spec(f'dining_ext_{f}_open', m2, ext(True), 8)
        closed = [flat(x, 13.2, 4, 4.6, 0) for x in (-5, 3, 13, 21)] + [flat(x, 13.2, 12, 4.6, 180) for x in (-5, 3, 13, 21)] + \
                 [flat(8, 13.2, 4, 4.6, 0), flat(8, 13.2, 12, 4.6, 180)]
        opened = [flat(x, 13.2, 4, 4.6, 0) for x in (-11, -3, 19, 27)] + [flat(x, 13.2, 12, 4.6, 180) for x in (-11, -3, 19, 27)] + \
                 [flat(8, 13.2, 4, 4.6, 0), flat(8, 13.2, 12, 4.6, 180)]
        piece(f'dining_ext_{f}', f'{FNAME[f]} Extendable Dining Table', 'TABLE', 'W', 'Dining Room',
              ('shaped', ['PPP', 'PDP', 'PIP'], 1, fd(f)), closed, spotsOn=[[round(v, 3) for v in s] for s in opened], leaf=[8, 9])
        STATE[f'dining_ext_{f}'] = 'ext'


def chairs():
    for f in TABLE_F:
        mats = wood(f)
        if f == 'white': mats['body'] = M('#e8e4dc')
        mats.update(fab=M('#efe6d2', 'fabric'), rush=M('#c8a46a', 'fabric'), nail=BRASS)
        legs = lambda: [C(f'leg{i}', [x, 0, z], [x + 1.1, 7, z + 1.1], 'body') for i, (x, z) in enumerate(((3.2, 3.2), (11.7, 3.2), (3.2, 11.7), (11.7, 11.7)))]
        # windsor spindle chair
        c = legs() + [C('seat', [2.8, 7, 2.6], [13.2, 8.2, 13.4], 'trim'), C('seat_front', [3.2, 6.8, 2.4], [12.8, 7.6, 3], 'body'),
                      C('str_l', [3.5, 2.4, 4.3], [4.0, 3.0, 11.7], 'body'), C('str_r', [12.0, 2.4, 4.3], [12.5, 3.0, 11.7], 'body'),
                      C('str_m', [4.0, 2.6, 7.7], [12.0, 3.1, 8.3], 'body'),
                      C('post_l', [3.4, 8.2, 11.6], [4.4, 20, 12.6], 'body'), C('post_r', [11.6, 8.2, 11.6], [12.6, 20, 12.6], 'body'),
                      C('crest', [3.0, 19.4, 11.4], [13.0, 21, 12.8], 'trim'), C('crest_top', [4.5, 21, 11.6], [11.5, 21.6, 12.6], 'trim')]
        c += [C(f'spindle{i}', [x, 8.2, 11.85], [x + 0.5, 19.4, 12.35], 'body') for i, x in enumerate((5.5, 7.0, 8.5, 10.0))]
        spec(f'chair_spindle_{f}', mats, c, 10)
        # parsons upholstered
        c = [C(f'leg{i}', [x, 0, z], [x + 1.2, 7, z + 1.2], 'body') for i, (x, z) in enumerate(((2.8, 2.8), (12, 2.8), (2.8, 12), (12, 12)))]
        c += [C('seat', [2.4, 7, 2.4], [13.6, 9.2, 13.6], 'fab'), C('welt', [2.3, 7.0, 2.3], [13.7, 7.4, 13.7], 'fab'),
              C('back', [2.4, 9.2, 12], [13.6, 22, 13.6], 'fab'), C('back_top', [2.6, 22, 12.1], [13.4, 22.6, 13.5], 'fab')]
        c += [C(f'nail{i}', [2.9 + i * 1.6, 7.6, 2.2], [3.3 + i * 1.6, 8.0, 2.4], 'nail') for i in range(7)]
        c += [C('ring', [6, 19, 11.8], [10, 20.4, 12], 'nail')]
        spec(f'chair_parsons_{f}', mats, c, 11)
        # ladder-back with rush seat
        c = legs() + [C('seat', [3.0, 7, 2.8], [13, 7.8, 13.2], 'rush'), C('rail_f', [3.0, 6.8, 2.6], [13, 7.6, 3.2], 'body'),
                      C('rail_b', [3.0, 6.8, 12.8], [13, 7.6, 13.4], 'body'),
                      C('str_f', [4.3, 3, 3.5], [11.7, 3.6, 4.1], 'body'), C('str_l', [3.5, 4, 4.3], [4.0, 4.6, 11.7], 'body'),
                      C('str_r', [12.0, 4, 4.3], [12.5, 4.6, 11.7], 'body'),
                      C('post_l', [3.2, 7.8, 11.7], [4.3, 22, 12.8], 'body'), C('post_r', [11.7, 7.8, 11.7], [12.8, 22, 12.8], 'body'),
                      C('fin_l', [3.35, 22, 11.85], [4.15, 23.2, 12.65], 'trim'), C('fin_r', [11.85, 22, 11.85], [12.65, 23.2, 12.65], 'trim')]
        c += [C(f'slat{i}', [4.3, y, 11.9], [11.7, y + 1.7, 12.5], 'trim') for i, y in enumerate((11.5, 15, 18.5))]
        spec(f'chair_ladder_{f}', mats, c, 11)
        for st_, nm, r in (('spindle', 'Windsor Spindle Chair', ['P P', 'PPP', 'PDP']), ('parsons', 'Upholstered Parsons Chair', ['P W', 'PWP', 'PDP']),
                           ('ladder', 'Ladder-Back Chair', ['PSP', 'PPP', 'PDP'])):
            piece(f'chair_{st_}_{f}', f'{FNAME[f]} {nm}', 'SEAT', '', 'Dining Room',
                  ('shaped', r, 2, dict(fd(f), W={'item': 'minecraft:wool', 'data': 0}, S={'item': 'minecraft:stick'})))


def hutch():
    for f in F8:
        mats = wood(f)
        mats.update(glass=GLASS, inside=M('#e9e3d6') if f in ('white', 'shabby') else M('#3c3630'), dark=DARK)
        c = [C('carcass', [0, 1, 1.6], [16, 14.5, 16], 'body'), C('toe', [0.5, 0, 2.6], [15.5, 1, 15.5], 'dark'),
             C('counter', [-0.2, 14.5, 0.8], [16.2, 15.5, 16], 'trim'), C('counter_b', [-0.2, 14.3, 0.6], [16.2, 14.6, 1.1], 'body')]
        c += panel('dr_l', 0.3, 7.8, 10.6, 14.2, 0.9) + panel('dr_r', 8.2, 15.7, 10.6, 14.2, 0.9)
        c += panel('door_l', 0.3, 7.8, 1.3, 10.3, 0.9) + panel('door_r', 8.2, 15.7, 1.3, 10.3, 0.9)
        c += knob('k_dl', 4.05, 12.4, 0.2) + knob('k_dr', 11.95, 12.4, 0.2) + knob('k_l', 6.8, 6, 0.2) + knob('k_r', 9.2, 6, 0.2)
        c += [C('up_back', [0.8, 15.5, 15.2], [15.2, 30, 16], 'inside'), C('up_l', [0.4, 15.5, 8.6], [1.4, 30, 16], 'body'),
              C('up_r', [14.6, 15.5, 8.6], [15.6, 30, 16], 'body'), C('up_div', [7.6, 15.5, 8.6], [8.4, 30, 9.3], 'body')]
        c += glass_door('gd_l', 1.4, 7.8, 15.6, 29.6, 8.4) + glass_door('gd_r', 8.2, 14.6, 15.6, 29.6, 8.4)
        c += knob('k_gl', 7.2, 22, 7.7) + knob('k_gr', 8.8, 22, 7.7)
        spots = []
        for i, y in enumerate((15.5, 20.6, 25.4)):
            if i: c += [C(f'shelf{i}', [1.4, y - 0.6, 9.3], [14.6, y, 15.2], 'body'), C(f'groove{i}', [1.4, y, 13.6], [14.6, y + 0.3, 14.0], 'trim')]
            spots += [st(4.6, y, 13, 4.2), st(11.4, y, 13, 4.2)]
        c += [C('crown', [0, 30, 7.6], [16, 31, 16], 'trim'), C('crown2', [-0.3, 31, 7.0], [16.3, 32, 16], 'body'),
              C('frieze', [1.4, 29.6, 8.2], [14.6, 30, 8.6], 'trim')]
        spec(f'china_hutch_{f}', mats, c, 15)
        piece(f'china_hutch_{f}', f'{FNAME[f]} China Hutch', 'HUTCH', 'tg', 'Dining Room',
              ('shaped', ['PGP', 'PDP', 'CPC'], 1, fd(f)), spots,
              secs(6, (9, 'Left drawer', [0, 10.4, -1, 8, 15.5, 16]), (9, 'Right drawer', [8, 10.4, -1, 16, 15.5, 16]),
                   (18, 'Cupboard', [0, 0, -1, 16, 10.4, 16])))


def sideboard():
    for f in F8:
        mats = wood(f)
        mats.update(dark=DARK)
        c = [C('carcass', [0.3, 2.2, 1.6], [31.7, 13, 16], 'body'), C('top', [0, 13, 0.8], [32, 14.2, 16], 'trim'),
             C('top_bead', [0, 12.8, 0.6], [32, 13.2, 1.2], 'body'), C('plinth', [0.3, 1.6, 1.4], [31.7, 2.2, 15.8], 'trim')]
        for i, (x, z) in enumerate(((0.8, 2), (29.8, 2), (0.8, 13.6), (29.8, 13.6))):
            c += [C(f'leg{i}', [x, 0, z], [x + 1.4, 1.6, z + 1.4], 'body'), C(f'legb{i}', [x + 0.3, 0, z + 0.3], [x + 1.1, 0.4, z + 1.1], 'dark')]
        c += panel('door_l', 0.6, 10.8, 2.5, 12.6, 0.9) + panel('door_r', 21.2, 31.4, 2.5, 12.6, 0.9)
        c += knob('k_l', 9.6, 7.6, 0.2) + knob('k_r', 22.4, 7.6, 0.2)
        for i, (y0, y1) in enumerate(((9.4, 12.6), (5.9, 9.2), (2.5, 5.7))):
            c += panel(f'dr{i}', 11, 21, y0, y1, 0.9) + bar_h(f'pull{i}', 14, 18, (y0 + y1) / 2, 0.2)
        spec(f'sideboard_{f}', mats, c, 8)
        piece(f'sideboard_{f}', f'{FNAME[f]} Buffet Sideboard', 'SIDEBOARD', 'w', 'Dining Room',
              ('shaped', ['PPP', 'CDC', 'P P'], 1, fd(f)), [st(x, 14.2, 8, 6) for x in (4, 12, 20, 28)],
              secs(4, (18, 'Left cupboard', [0, 0, -1, 11, 13, 16]), (9, 'Top drawer', [11, 9.3, -1, 21, 13, 16]),
                   (9, 'Middle drawer', [11, 5.8, -1, 21, 9.3, 16]), (9, 'Bottom drawer', [11, 0, -1, 21, 5.8, 16]),
                   (18, 'Right cupboard', [21, 0, -1, 32, 13, 16])))


def bar_cart():
    for f, metal in (('brass', BRASS), ('chrome', CHROME)):
        mats = {'metal': metal, 'tray': MIRROR, 'wheel': DARK, 'rail': metal, 'tire': M('#111112', 'dark')}
        c = []
        for i, (x, z) in enumerate(((2.4, 2.4), (13, 2.4), (2.4, 13), (13, 13))):
            c.append(C(f'post{i}', [x, 1.4, z], [x + 0.7, 12.4, z + 0.7], 'metal'))
        for nm, y in (('low', 3), ('high', 10)):
            c += [C(f'{nm}_tray', [2.4, y, 2.4], [13.7, y + 0.5, 13.7], 'tray'),
                  C(f'{nm}_f', [2.4, y + 0.5, 2.4], [13.7, y + 1.6, 2.8], 'rail'), C(f'{nm}_b', [2.4, y + 0.5, 13.3], [13.7, y + 1.6, 13.7], 'rail'),
                  C(f'{nm}_l', [2.4, y + 0.5, 2.8], [2.8, y + 1.6, 13.3], 'rail'), C(f'{nm}_r', [13.3, y + 0.5, 2.8], [13.7, y + 1.6, 13.3], 'rail')]
        c += [C('handle', [0.6, 12.6, 3], [1.4, 13.4, 13], 'metal'), C('h_arm1', [1.4, 12.6, 3], [2.4, 13.2, 3.7], 'metal'),
              C('h_arm2', [1.4, 12.6, 12.3], [2.4, 13.2, 13], 'metal'),
              C('wheel_f', [13.6, 0, 1.6], [15.2, 3.2, 4.8], 'tire'), C('wheel_b', [13.6, 0, 11.2], [15.2, 3.2, 14.4], 'tire'),
              C('hub_f', [15.2, 1.2, 2.8], [15.5, 2.0, 3.6], 'metal'), C('hub_b', [15.2, 1.2, 12.4], [15.5, 2.0, 13.2], 'metal'),
              C('axle', [13.8, 1.3, 3.2], [14.2, 1.9, 12.8], 'metal'),
              C('caster_f', [2.2, 0, 2.2], [3.4, 1.4, 3.4], 'wheel'), C('caster_b', [2.2, 0, 12.6], [3.4, 1.4, 13.8], 'wheel')]
        spots = [st(x, y + 0.5, z, 5) for y in (10, 3) for z in (5.4, 10.6) for x in (5.4, 10.6)]
        spec(f'bar_cart_{f}', mats, c, 8)
        piece(f'bar_cart_{f}', f'{f.title()} Bar Cart', 'SHELF', 'g', 'Living Room',
              ('shaped', ['NGN', 'NGN', 'O O'], 1, {'N': {'item': 'minecraft:gold_ingot' if f == 'brass' else 'minecraft:iron_ingot'},
                                                    'G': {'item': 'minecraft:glass_pane'}, 'O': {'item': 'minecraft:iron_nugget'}}),
              spots)


def seating():
    leg = M('#3d2a1c', 'wood')
    cols = dict(FABRIC, leather=('#6b3f24', '#7d4b2c'))
    for col, (a, b) in cols.items():
        sty = 'paint' if col == 'leather' else 'fabric'
        m = {'fab': M(a, sty), 'cush': M(b, sty), 'leg': leg, 'lever': M('#5a3b26', 'wood')}
        base = [C('base', [1.5, 1, 1.5], [14.5, 7, 14.5], 'fab'), C('arm_l', [0.5, 1, 1.5], [3.5, 11, 15], 'fab'),
                C('arm_r', [12.5, 1, 1.5], [15.5, 11, 15], 'fab'), C('roll_l', [0.3, 10, 1.3], [3.7, 12.4, 13], 'cush'),
                C('roll_r', [12.3, 10, 1.3], [15.7, 12.4, 13], 'cush'), C('seat', [3.5, 7, 1.3], [12.5, 9.6, 12], 'cush'),
                C('lever', [15.5, 6, 4], [16, 9.5, 5], 'lever'),
                C('foot1', [1, 0, 1], [2.5, 1, 2.5], 'leg'), C('foot2', [13.5, 0, 1], [15, 1, 2.5], 'leg'),
                C('foot3', [1, 0, 13.5], [2.5, 1, 15], 'leg'), C('foot4', [13.5, 0, 13.5], [15, 1, 15], 'leg')]
        up = base + [C('back', [3, 7, 11.5], [13, 21, 15.5], 'fab'), C('pillow', [3.3, 17, 10.4], [12.7, 20.4, 12], 'cush'),
                     C('lumbar', [3.5, 9.6, 10.6], [12.5, 13.5, 11.8], 'cush'), C('footrest', [3.5, 2, 0.9], [12.5, 7, 1.6], 'fab')]
        rec = base + [C('back', [3, 7, 11.5], [13, 21, 15.5], 'fab', r=['x', 22.5, [8, 8, 13]]),
                      C('pillow', [3.3, 17, 10.4], [12.7, 20.4, 12], 'cush', r=['x', 22.5, [8, 8, 13]]),
                      C('lumbar', [3.5, 9.6, 10.6], [12.5, 13.5, 11.8], 'cush', r=['x', 22.5, [8, 8, 13]]),
                      C('footrest', [3.5, 6.6, -7], [12.5, 8.8, 0], 'cush'), C('fr_arm_l', [4, 4.5, -4], [4.8, 5.3, 2], 'leg', r=['x', 22.5, [4.4, 5, -1]]),
                      C('fr_arm_r', [11.2, 4.5, -4], [12, 5.3, 2], 'leg', r=['x', 22.5, [11.6, 5, -1]])]
        spec(f'recliner_{col}', m, up, 10)
        spec(f'recliner_{col}_reclined', m, rec, 10)
        STATE[f'recliner_{col}'] = 'recline'
        piece(f'recliner_{col}', f'{CNAME[col]} Recliner', 'RECLINER', '', 'Living Room',
              ('shaped', ['W  ', 'WWW', 'PRP'], 1, {'W': {'item': 'minecraft:leather'} if col == 'leather' else {'item': 'minecraft:wool', 'data': WOOL[col]},
                                                  'R': {'item': 'minecraft:lever'}}))
    for col, (a, b) in FABRIC.items():
        m = {'fab': M(a, 'fabric'), 'cush': M(b, 'fabric'), 'leg': leg, 'pip': M(b, 'fabric')}
        legs = lambda xs: [C(f'leg{i}', [x, 0, z], [x + 1.5, 2, z + 1.5], 'leg') for i, (x, z) in enumerate((xx, zz) for xx in xs for zz in (2, 12.5))]
        # loveseat (2 wide)
        c = [C('base', [0.5, 2, 1], [31.5, 6, 15], 'fab'), C('back', [0.5, 6, 11], [31.5, 15, 15], 'fab'),
             C('arm_l', [0.3, 2, 1], [3.3, 11, 15], 'fab'), C('arm_r', [28.7, 2, 1], [31.7, 11, 15], 'fab'),
             C('roll_l', [0, 10, 0.8], [3.6, 12.2, 14], 'cush'), C('roll_r', [28.4, 10, 0.8], [32, 12.2, 14], 'cush'),
             C('cush_l', [3.3, 6, 1.3], [15.9, 8.6, 11], 'cush'), C('cush_r', [16.1, 6, 1.3], [28.7, 8.6, 11], 'cush'),
             C('bk_l', [3.6, 8.6, 9.4], [15.9, 14.4, 11.2], 'cush'), C('bk_r', [16.1, 8.6, 9.4], [28.4, 14.4, 11.2], 'cush'),
             C('pillow', [24, 8.6, 7.6], [28.2, 12.6, 9.4], 'pip', r=['y', 22.5, [26, 10, 8.5]])] + legs((1, 15.25, 29.5))
        spec(f'loveseat_{col}', m, c, 7)
        piece(f'loveseat_{col}', f'{CNAME[col]} Loveseat', 'SEAT', 'w', 'Living Room',
              ('shaped', ['W W', 'WWW', 'P P'], 1, {'W': {'item': 'minecraft:wool', 'data': WOOL[col]}}))
        # sectional: arm-left end, arm-right end, corner (backs on two sides); plain sofas are the middles
        for side in ('left', 'right'):
            ax0, ax1 = (12.7, 15.7) if side == 'left' else (0.3, 3.3)
            sx0, sx1 = (0, 12.7) if side == 'left' else (3.3, 16)
            c = [C('base', [0, 2, 1], [16, 6, 15], 'fab'), C('back', [0, 6, 11], [16, 15, 15], 'fab'),
                 C('arm', [ax0, 2, 1], [ax1, 11, 15], 'fab'), C('roll', [ax0 - 0.3, 10, 0.8], [ax1 + 0.3, 12.2, 14], 'cush'),
                 C('cush', [sx0 + 0.2, 6, 1.3], [sx1 - 0.2, 8.6, 11], 'cush'), C('bk', [sx0 + 0.3, 8.6, 9.4], [sx1 - 0.3, 14.4, 11.2], 'cush')]
            c += legs((1, 13.5))
            spec(f'sectional_{side}_{col}', m, c, 7)
            piece(f'sectional_{side}_{col}', f'{CNAME[col]} Sectional ({"Left" if side == "left" else "Right"} Arm)', 'SEAT', '', 'Living Room',
                  ('shaped', ['W  ', 'WWW', 'P P'] if side == 'left' else ['  W', 'WWW', 'P P'], 1, {'W': {'item': 'minecraft:wool', 'data': WOOL[col]}}))
        c = [C('base', [0, 2, 0], [16, 6, 15], 'fab'), C('back', [0, 6, 11], [16, 15, 15], 'fab'), C('back_s', [11, 6, 0], [15, 15, 11], 'fab'),
             C('cush', [0.2, 6, 0.2], [10.8, 8.6, 10.8], 'cush'), C('bk', [0.3, 8.6, 9.4], [10.8, 14.4, 11], 'cush'),
             C('bk_s', [9.4, 8.6, 0.3], [11, 14.4, 9.4], 'cush'), C('pillow', [7, 8.6, 7], [10.4, 12.8, 8.8], 'pip', r=['y', 45, [8.7, 10, 7.9]])]
        c += [C(f'leg{i}', [x, 0, z], [x + 1.5, 2, z + 1.5], 'leg') for i, (x, z) in enumerate(((1, 1), (13.5, 1), (1, 12.5), (13.5, 12.5)))]
        spec(f'sectional_corner_{col}', m, c, 7)
        piece(f'sectional_corner_{col}', f'{CNAME[col]} Sectional Corner', 'SEAT', '', 'Living Room',
              ('shaped', ['WWW', 'W W', 'P P'], 1, {'W': {'item': 'minecraft:wool', 'data': WOOL[col]}}))
    # rocking chair: drawn rocking by the renderer while someone sits in it
    for f in ('oak', 'walnut', 'white'):
        mats = wood(f)
        mats.update(plaid=M('#b8423a', 'fabric'))
        c = []
        for s, x in (('l', 3), ('r', 12)):
            c += [C(f'rock_m_{s}', [x, 0, 4.5], [x + 1, 1, 11.5], 'trim'),
                  C(f'rock_f_{s}', [x, 0.4, 0.4], [x + 1, 1.4, 5.0], 'trim', r=['x', 22.5, [x + 0.5, 0.5, 4.8]]),
                  C(f'rock_b_{s}', [x, 0.4, 11.0], [x + 1, 1.4, 15.6], 'trim', r=['x', -22.5, [x + 0.5, 0.5, 11.2]]),
                  C(f'leg_f_{s}', [x, 1, 4], [x + 1, 7.5, 5], 'body'), C(f'leg_b_{s}', [x, 1, 11], [x + 1, 7.5, 12], 'body'),
                  C(f'post_{s}', [x, 7.5, 12], [x + 1, 22, 13], 'body'), C(f'apost_{s}', [x, 7.5, 3.6], [x + 1, 11.5, 4.6], 'body'),
                  C(f'arm_{s}', [x - 0.4, 11.5, 3.0], [x + 1.4, 12.3, 12.5], 'trim')]
        c += [C('seat', [3, 7.5, 3.5], [13, 8.5, 13], 'body'), C('cushion', [4, 8.5, 4], [12, 9.3, 12.4], 'plaid'),
              C('crest', [2.6, 21.5, 11.8], [13.4, 23.2, 13.2], 'trim'), C('mid_rail', [4, 15, 12.1], [12, 15.8, 12.9], 'body')]
        c += [C(f'sp{i}', [x, 8.5, 12.25], [x + 0.5, 21.5, 12.75], 'body') for i, x in enumerate((5, 6.6, 8.2, 9.8, 11.2))]
        spec(f'rocking_chair_{f}', mats, c, 11)
        PARTS.append(f'rocking_chair_{f}')
        STATE[f'rocking_chair_{f}'] = 'rock'
        piece(f'rocking_chair_{f}', f'{FNAME[f]} Rocking Chair', 'ROCKER', '', 'Living Room',
              ('shaped', ['P  ', 'PPP', 'S S'], 1, dict(fd(f), S={'item': 'minecraft:stick'})))


def chandeliers():
    # crystal: brass arms, candles, crystal drops; iron: wrought ring with candles
    mats = {'brass': BRASS, 'candle': M('#f8f4ea', 'porcelain'), 'crystal': M('#eaf8ff', 'glass', a=0.6), 'flame': M('#ffcf6a', 'glow')}
    c = [C('canopy', [6, 15, 6], [10, 16, 10], 'brass'), C('chain1', [7.6, 13.2, 7.6], [8.4, 15, 8.4], 'brass'),
         C('chain2', [7.7, 11.6, 7.7], [8.3, 13.2, 8.3], 'brass', r=['y', 45, [8, 12, 8]]),
         C('column', [7, 6, 7], [9, 11.6, 9], 'brass'), C('ball', [6.6, 8, 6.6], [9.4, 10, 9.4], 'brass'),
         C('bowl', [5, 4, 5], [11, 6, 11], 'crystal'), C('bowl2', [6, 2.8, 6], [10, 4, 10], 'crystal'),
         C('drop', [7.4, 0.6, 7.4], [8.6, 2.8, 8.6], 'crystal')]
    lit = []
    for k, rot in enumerate((None, ['y', 45, [8, 7, 8]])):
        r = rot
        c += [C(f'arm_x{k}', [1.6, 6.6, 7.6], [14.4, 7.4, 8.4], 'brass', r=r), C(f'arm_z{k}', [7.6, 6.6, 1.6], [8.4, 7.4, 14.4], 'brass', r=r)]
        for i, (x, z) in enumerate(((2.4, 8), (13.6, 8), (8, 2.4), (8, 13.6))):
            c += [C(f'cup{k}{i}', [x - 0.9, 7.4, z - 0.9], [x + 0.9, 8.2, z + 0.9], 'brass', r=r),
                  C(f'candle{k}{i}', [x - 0.45, 8.2, z - 0.45], [x + 0.45, 10.4, z + 0.45], 'candle', r=r),
                  C(f'prism{k}{i}', [x - 0.35, 4.6, z - 0.35], [x + 0.35, 6.6, z + 0.35], 'crystal', r=r)]
            lit.append(C(f'flame{k}{i}', [x - 0.3, 10.4, z - 0.3], [x + 0.3, 11.5, z + 0.3], 'flame', r=r))
    spec('chandelier_crystal', mats, c, 8)
    spec('chandelier_crystal_lit', {'flame': mats['flame']}, lit, 8)
    mats = {'iron': IRON, 'candle': M('#f3ead6', 'porcelain'), 'flame': M('#ffb84a', 'glow'), 'drip': M('#e8dcc0', 'porcelain')}
    c = [C('canopy', [6.5, 15.2, 6.5], [9.5, 16, 9.5], 'iron'), C('hook', [7.6, 13, 7.6], [8.4, 15.2, 8.4], 'iron'),
         C('hub', [7, 11.5, 7], [9, 13, 9], 'iron'), C('spire', [7.5, 3, 7.5], [8.5, 11.5, 8.5], 'iron'),
         C('spike', [7.7, 1.6, 7.7], [8.3, 3, 8.3], 'iron')]
    for k, r in enumerate((None, ['y', 45, [8, 6, 8]])):
        c += [C(f'ring_n{k}', [2, 5.2, 2], [14, 6, 2.8], 'iron', r=r), C(f'ring_s{k}', [2, 5.2, 13.2], [14, 6, 14], 'iron', r=r),
              C(f'ring_w{k}', [2, 5.2, 2.8], [2.8, 6, 13.2], 'iron', r=r), C(f'ring_e{k}', [13.2, 5.2, 2.8], [14, 6, 13.2], 'iron', r=r)]
    lit = []
    for i, (x, z) in enumerate(((2.4, 8), (13.6, 8), (8, 2.4), (8, 13.6))):
        c += [C(f'cup{i}', [x - 0.9, 6, z - 0.9], [x + 0.9, 6.8, z + 0.9], 'iron'), C(f'candle{i}', [x - 0.5, 6.8, z - 0.5], [x + 0.5, 9.6, z + 0.5], 'candle'),
              C(f'drip{i}', [x - 0.6, 8.6, z - 0.6], [x + 0.6, 9.0, z + 0.6], 'drip')]
        lit.append(C(f'flame{i}', [x - 0.3, 9.6, z - 0.3], [x + 0.3, 10.8, z + 0.3], 'flame'))
    for i, (x, z) in enumerate(((4, 4), (12, 4), (4, 12), (12, 12))):
        c.append(C(f'chain{i}', [x - 0.25, 6, z - 0.25], [x + 0.25, 12.2, z + 0.25], 'iron'))
    spec('chandelier_iron', mats, c, 8)
    spec('chandelier_iron_lit', {'flame': mats['flame']}, lit, 8)
    for k, nm in (('crystal', 'Crystal Chandelier'), ('iron', 'Wrought Iron Chandelier')):
        STATE[f'chandelier_{k}'] = 'lit'
        piece(f'chandelier_{k}', nm, 'LAMP', 'n', 'Living Room',
              ('shaped', [' I ', 'NLN', 'GGG' if k == 'crystal' else 'NNN'], 1,
               {'I': {'item': 'minecraft:iron_nugget'}, 'N': {'item': 'minecraft:gold_nugget' if k == 'crystal' else 'minecraft:iron_nugget'},
                'L': {'item': 'minecraft:glowstone'}, 'G': {'item': 'minecraft:glass_pane'}}))


def clock():
    for f in ('walnut', 'cherry', 'oak'):
        mats = wood(f)
        mats.update(glass=GLASS, face=M('#f6efdc', 'porcelain'), brass=BRASS, dark=DARK, moon=M('#2b3f78'))
        c = [C('plinth', [1, 0, 3], [15, 2, 15], 'trim'), C('base', [1.5, 2, 3.5], [14.5, 9, 14.5], 'body')]
        c += panel('base_door', 2.8, 13.2, 3, 8.4, 3.0, 'door', 'trim', 0.5) + knob('bk', 11.8, 5.7, 2.6, 'brass', 0.6)
        c += [C('waist_cap', [2, 9, 4], [14, 9.8, 14], 'trim'), C('trunk', [3, 9.8, 5], [13, 21, 14], 'body'),
              C('tr_l', [3, 9.8, 4.4], [4.2, 21, 5], 'trim'), C('tr_r', [11.8, 9.8, 4.4], [13, 21, 5], 'trim'),
              C('tr_t', [4.2, 19.8, 4.4], [11.8, 21, 5], 'trim'), C('tr_b', [4.2, 9.8, 4.4], [11.8, 11, 5], 'trim'),
              C('tr_glass', [4.2, 11, 4.6], [11.8, 19.8, 4.7], 'glass'), C('tr_back', [3.2, 9.8, 13.4], [12.8, 21, 13.8], 'dark'),
              C('w1', [5, 14.5, 10], [6.2, 18.5, 11.2], 'brass'), C('w2', [7.4, 13.5, 10], [8.6, 17.5, 11.2], 'brass'),
              C('w3', [9.8, 14.5, 10], [11, 18.5, 11.2], 'brass'),
              C('wc1', [5.5, 18.5, 10.5], [5.7, 21, 10.7], 'brass'), C('wc2', [7.9, 17.5, 10.5], [8.1, 21, 10.7], 'brass'),
              C('wc3', [10.3, 18.5, 10.5], [10.5, 21, 10.7], 'brass'),
              C('hood_cap', [1.5, 21, 3.5], [14.5, 22, 14.5], 'trim'), C('hood', [2, 22, 4], [14, 30, 14], 'body'),
              C('face', [3.5, 22.5, 3.3], [12.5, 28.5, 4], 'face'),
              C('bz_t', [3.2, 28.2, 3.0], [12.8, 28.8, 3.6], 'brass'), C('bz_b', [3.2, 22.2, 3.0], [12.8, 22.8, 3.6], 'brass'),
              C('bz_l', [3.2, 22.8, 3.0], [3.8, 28.2, 3.6], 'brass'), C('bz_r', [12.2, 22.8, 3.0], [12.8, 28.2, 3.6], 'brass'),
              C('moon', [5.5, 28.8, 3.4], [10.5, 29.8, 3.8], 'moon'), C('moon_arch', [5, 28.8, 3.2], [11, 30, 3.4], 'brass'),
              C('col_l', [2, 22, 3.2], [3, 30, 4.2], 'brass'), C('col_r', [13, 22, 3.2], [14, 30, 4.2], 'brass'),
              C('cornice', [1, 30, 3], [15, 31, 15], 'trim'), C('bonnet_l', [1.2, 31, 3.4], [6.4, 31.8, 4.6], 'body'),
              C('bonnet_r', [9.6, 31, 3.4], [14.8, 31.8, 4.6], 'body'), C('fin_c', [7.4, 31, 3.4], [8.6, 32, 4.6], 'brass'),
              C('fin_l', [1.4, 31.8, 3.6], [2.4, 32, 4.4], 'brass'), C('fin_r', [13.6, 31.8, 3.6], [14.6, 32, 4.4], 'brass')]
        c += [C(f'tick{i}', [7.85 + 3.6 * math.sin(math.radians(a)) - 0.15, 25.5 + 2.4 * math.cos(math.radians(a)) - 0.15, 3.25],
                [7.85 + 3.6 * math.sin(math.radians(a)) + 0.45, 25.5 + 2.4 * math.cos(math.radians(a)) + 0.45, 3.3], 'dark')
              for i, a in enumerate(range(0, 360, 30))]
        spec(f'grandfather_clock_{f}', mats, c, 15)
        piece(f'grandfather_clock_{f}', f'{FNAME[f]} Grandfather Clock', 'GRANDFATHER', 'tg', 'Living Room',
              ('shaped', ['PNP', 'PCP', 'PGP'], 1, dict(fd(f), N={'item': 'minecraft:clock'}, C={'item': 'minecraft:chest'}, G={'item': 'minecraft:gold_ingot'})),
              [], secs(0, (9, 'Cabinet', None)), clock=[8, 25.5, 3.2])
    spec('clock_pendulum', {'brass': BRASS, 'bob': GOLD},
         [C('rod', [7.8, 12, 7.8], [8.2, 21, 8.2], 'brass'), C('bob', [6.6, 10, 7.6], [9.4, 12.8, 8.4], 'bob'),
          C('bob_rim', [6.9, 10.3, 7.5], [9.1, 12.5, 7.6], 'brass')], 8)
    PARTS.append('clock_pendulum')


def pianos():
    WHITES = 14
    blacks_after = [0, 1, 3, 4, 6, 7, 8, 10, 11]      # white keys with a black key to their right (G A  C D  F G A  C D); F#3 / F#5 sit at the ends
    for f, body, accent in (('black', M('#141417'), GOLD), ('walnut', M('#4a2f1e', 'wood'), BRASS), ('white', M('#f4f2ee'), GOLD)):
        m = {'body': body, 'white': M('#f8f6f0', 'porcelain'), 'blk': M('#111113', 'dark'), 'gap': M('#9a9690'), 'gold': accent,
             'felt': M('#7a1a2a', 'fabric'), 'sheet': M('#fbfaf5'), 'sound': M('#d9b07a', 'wood'), 'plate': GOLD, 'str': M('#b8bcc2', 'metal')}
        if f != 'white':
            # upright (2 wide)
            x0, x1 = 2.5, 29.5
            kw = (x1 - x0) / WHITES
            c = [C('case', [0.5, 1, 7.2], [31.5, 22, 15.5], 'body'), C('lid', [0.2, 22, 6.8], [31.8, 23, 15.8], 'body'),
                 C('keybed', [0.5, 9.6, 2], [31.5, 12, 7.2], 'body'), C('cheek_l', [0.5, 12, 2], [2.5, 13.6, 7.2], 'body'),
                 C('cheek_r', [29.5, 12, 2], [31.5, 13.6, 7.2], 'body'), C('keys', [x0, 12, 2.2], [x1, 12.8, 6.8], 'white'),
                 C('felt', [x0, 12.8, 6.4], [x1, 13.0, 6.8], 'felt'), C('fall', [1.5, 12.8, 6.8], [30.5, 15.5, 7.4], 'body'),
                 C('nameplate', [13, 13.8, 6.7], [19, 14.6, 6.8], 'gold'),
                 C('desk', [7, 15.5, 6.2], [25, 19.8, 6.8], 'body', r=['x', 22.5, [16, 15.5, 6.5]]),
                 C('sheet', [10, 16, 5.9], [22, 19.6, 6.2], 'sheet', r=['x', 22.5, [16, 15.5, 6.5]]),
                 C('panel_up', [2.5, 15.5, 7.0], [29.5, 21, 7.2], 'body'), C('panel_low', [3, 2, 7.0], [29, 8.6, 7.2], 'body'),
                 C('toe_l', [1.2, 0, 2.4], [3.2, 9.6, 4.4], 'body'), C('toe_r', [28.8, 0, 2.4], [30.8, 9.6, 4.4], 'body'),
                 C('scroll_l', [1.4, 8.2, 2.0], [3.0, 9.6, 2.6], 'gold'), C('scroll_r', [29.0, 8.2, 2.0], [30.6, 9.6, 2.6], 'gold'),
                 C('pedal_l', [13.2, 0.6, 5.4], [14.6, 1.2, 7.2], 'gold'), C('pedal_m', [15.3, 0.6, 5.4], [16.7, 1.2, 7.2], 'gold'),
                 C('pedal_r', [17.4, 0.6, 5.4], [18.8, 1.2, 7.2], 'gold'), C('sconce_l', [3, 17, 6.4], [4.4, 18, 7.2], 'gold'),
                 C('sconce_r', [27.6, 17, 6.4], [29, 18, 7.2], 'gold')]
            c += [C(f'g{i}', [x0 + i * kw - 0.08, 12.0, 2.15], [x0 + i * kw + 0.08, 12.85, 6.8], 'gap') for i in range(1, WHITES)]
            c += [C(f'b{i}', [x0 + (w + 1) * kw - kw * 0.3, 12.8, 4.2], [x0 + (w + 1) * kw + kw * 0.3, 13.6, 6.8], 'blk') for i, w in enumerate(blacks_after)]
            c += [C('b_lo', [x0 + 0.1, 12.8, 4.2], [x0 + kw * 0.3, 13.6, 6.8], 'blk'), C('b_hi', [x1 - kw * 0.3, 12.8, 4.2], [x1 - 0.1, 13.6, 6.8], 'blk')]
            spec(f'piano_upright_{f}', m, c, 12)
            piece(f'piano_upright_{f}', f'{FNAME[f]} Upright Piano', 'PIANO', 'w', 'Music',
                  ('shaped', ['PPP', 'NNN', 'P P'] if f == 'walnut' else ['DDD', 'NNN', 'P P'], 1,
                   {'N': {'item': 'minecraft:noteblock'}, 'D': {'item': 'minecraft:dye', 'data': 0}}))
        if f != 'walnut':
            # grand (2 long), lid propped open
            x0, x1 = -2.5, 18.5
            kw = (x1 - x0) / WHITES
            lid = ['z', 22.5, [-5.5, 15.6, 18]]
            c = [C('rim_a', [-5.5, 10, 6], [21.5, 15, 20], 'body'), C('rim_b', [-5.5, 10, 20], [18, 15, 25], 'body'),
                 C('rim_c', [-5.5, 10, 25], [13, 15, 29], 'body'), C('rim_d', [-5.5, 10, 29], [7, 15, 31.5], 'body'),
                 C('sound', [-5, 14.6, 6.5], [21, 14.9, 19.5], 'sound'), C('plate', [-4.5, 14.9, 8], [19.5, 15.1, 18.5], 'plate'),
                 C('keybed', [-3.5, 10, 0.5], [19.5, 12, 6], 'body'), C('keys', [x0, 12, 0.7], [x1, 12.8, 5.2], 'white'),
                 C('cheek_l', [-4.5, 10, 0.5], [-2.5, 13.6, 6.2], 'body'), C('cheek_r', [18.5, 10, 0.5], [20.5, 13.6, 6.2], 'body'),
                 C('fall', [-2.5, 12.8, 5.2], [18.5, 14.4, 6.2], 'body'), C('name', [5, 13.4, 5.1], [11, 14.0, 5.2], 'gold'),
                 C('desk', [0, 15, 5.4], [16, 19.4, 6.0], 'body', r=['x', 22.5, [8, 15, 5.7]]),
                 C('sheet', [2.5, 15.5, 5.1], [13.5, 19.2, 5.4], 'sheet', r=['x', 22.5, [8, 15, 5.7]]),
                 C('lid_a', [-5.5, 15.1, 6], [21.5, 15.6, 20], 'body', r=lid), C('lid_b', [-5.5, 15.1, 20], [18, 15.6, 25], 'body', r=lid),
                 C('lid_c', [-5.5, 15.1, 25], [13, 15.6, 29], 'body', r=lid), C('prop', [16.5, 15, 13], [17.1, 21, 13.6], 'body'),
                 C('lyre', [7.2, 1.6, 5.2], [8.8, 10, 6.4], 'body'), C('lyre_base', [6, 0.6, 4.6], [10, 1.6, 7], 'body'),
                 C('pedal_l', [6.3, 0.4, 3.6], [7.3, 1.0, 5], 'gold'), C('pedal_m', [7.5, 0.4, 3.6], [8.5, 1.0, 5], 'gold'),
                 C('pedal_r', [8.7, 0.4, 3.6], [9.7, 1.0, 5], 'gold')]
            c += turned_leg('leg_l', -4.5, 7, 0, 10, 2.2, 'body', 'gold') + turned_leg('leg_r', 17.8, 7, 0, 10, 2.2, 'body', 'gold') + \
                 turned_leg('leg_b', -4.5, 27, 0, 10, 2.2, 'body', 'gold')
            c += [C(f's{i}', [-3.5 + i * 2.8, 15.1, 8.5], [-3.35 + i * 2.8, 15.25, 26 - i * 1.2], 'str') for i in range(8)]
            c += [C(f'g{i}', [x0 + i * kw - 0.08, 12.0, 0.65], [x0 + i * kw + 0.08, 12.85, 5.2], 'gap') for i in range(1, WHITES)]
            c += [C(f'b{i}', [x0 + (w + 1) * kw - kw * 0.3, 12.8, 2.7], [x0 + (w + 1) * kw + kw * 0.3, 13.6, 5.2], 'blk') for i, w in enumerate(blacks_after)]
            c += [C('b_lo', [x0 + 0.1, 12.8, 2.7], [x0 + kw * 0.3, 13.6, 5.2], 'blk'), C('b_hi', [x1 - kw * 0.3, 12.8, 2.7], [x1 - 0.1, 13.6, 5.2], 'blk')]
            spec(f'piano_grand_{f}', m, c, 12)
            piece(f'piano_grand_{f}', f'{FNAME[f]} Grand Piano', 'PIANO', 'l', 'Music',
                  ('shaped', ['NNN', 'GDG', 'P P'], 1, {'N': {'item': 'minecraft:noteblock'}, 'G': {'item': 'minecraft:gold_ingot'},
                                                        'D': {'item': 'minecraft:dye', 'data': 0 if f == 'black' else 15}}))
    for f, body in (('black', M('#141417')), ('walnut', M('#4a2f1e', 'wood'))):
        m = {'body': body, 'top': M('#1f1a1c', 'paint'), 'btn': BRASS}
        c = [C('top', [1.5, 8, 4], [14.5, 10, 12], 'top'), C('apron', [2, 6.6, 4.4], [14, 8, 11.6], 'body'),
             C('btn1', [5, 10, 7.6], [5.6, 10.2, 8.4], 'btn'), C('btn2', [10.4, 10, 7.6], [11, 10.2, 8.4], 'btn')]
        c += [C(f'leg{i}', [x, 0, z], [x + 1.2, 6.6, z + 1.2], 'body') for i, (x, z) in enumerate(((2.2, 4.6), (12.6, 4.6), (2.2, 10.2), (12.6, 10.2)))]
        c += [C('str', [3.4, 2, 7.6], [12.6, 2.6, 8.4], 'body')]
        spec(f'piano_bench_{f}', m, c, 6)
        piece(f'piano_bench_{f}', f'{FNAME[f]} Piano Bench', 'SEAT', '', 'Music',
              ('shaped', ['WWW', 'P P'], 1, {'W': {'item': 'minecraft:wool', 'data': 15}}))


def entry():
    for f in ('oak', 'walnut', 'white'):
        mats = wood(f)
        mats.update(mirror=MIRROR, hook=BRASS, dark=DARK)
        c = [C('box', [1, 1, 2], [15, 7.5, 13], 'body'), C('seat', [0.5, 7.5, 1.4], [15.5, 9, 13.4], 'trim'),
             C('kick', [1.4, 0, 2.6], [14.6, 1, 12.6], 'dark')]
        c += panel('dr_l', 1.4, 7.8, 1.6, 7.0, 1.6, 'door', 'trim', 0.5) + panel('dr_r', 8.2, 14.6, 1.6, 7.0, 1.6, 'door', 'trim', 0.5)
        c += knob('k_l', 4.6, 4.3, 1.0) + knob('k_r', 11.4, 4.3, 1.0)
        c += [C('post_l', [0, 0, 12.6], [1.6, 31, 15.6], 'body'), C('post_r', [14.4, 0, 12.6], [16, 31, 15.6], 'body'),
              C('fin_l', [0.3, 31, 13], [1.3, 32, 14], 'trim'), C('fin_r', [14.7, 31, 13], [15.7, 32, 14], 'trim'),
              C('arm_l', [0.4, 9, 2], [1.6, 12.6, 12.6], 'body'), C('arm_r', [14.4, 9, 2], [15.6, 12.6, 12.6], 'body'),
              C('back', [1.6, 9, 14.6], [14.4, 30, 15.4], 'body'), C('rail_mid', [1.6, 15.6, 13.8], [14.4, 16.6, 14.6], 'trim'),
              C('mirror', [3.2, 17.4, 13.9], [12.8, 25.6, 14.2], 'mirror'),
              C('mf_t', [2.4, 25.6, 13.6], [13.6, 26.4, 14.6], 'trim'), C('mf_b', [2.4, 16.6, 13.6], [13.6, 17.4, 14.6], 'trim'),
              C('mf_l', [2.4, 17.4, 13.6], [3.2, 25.6, 14.6], 'trim'), C('mf_r', [12.8, 17.4, 13.6], [13.6, 25.6, 14.6], 'trim'),
              C('hookrail', [1.6, 26.6, 13.8], [14.4, 28.4, 14.6], 'trim'), C('crown', [-0.2, 29.6, 12], [16.2, 31, 16], 'trim'),
              C('crown2', [1, 31, 12.6], [15, 31.6, 15.6], 'body')]
        c += [C(f'bead{i}', [2.2 + i * 1.6, 9, 14.4], [2.6 + i * 1.6, 15.6, 14.6], 'trim') for i in range(8)]
        spots = []
        for i, x in enumerate((4, 8, 12)):
            c += [C(f'hk{i}', [x - 0.35, 26.8, 11.8], [x + 0.35, 27.5, 13.8], 'hook'), C(f'hkt{i}', [x - 0.35, 26.8, 11.4], [x + 0.35, 28.4, 12.1], 'hook')]
            spots.append(hang(x, 27.0, 11.7, 5.5))
        spec(f'hall_tree_{f}', mats, c, 15)
        piece(f'hall_tree_{f}', f'{FNAME[f]} Hall Tree', 'HALLTREE', 't', 'Entryway',
              ('shaped', ['NGN', 'PDP', 'PCP'], 1, dict(fd(f), N={'item': 'minecraft:gold_nugget'}, G={'item': 'minecraft:glass_pane'})),
              spots, secs(3, (18, 'Bench storage', [0, 0, -1, 16, 9.5, 16])))
    # coat rack
    m = {'wood': M('#5a3b26', 'wood'), 'hook': BRASS, 'dark': DARK}
    c = [C('foot_a', [1, 0, 7.2], [15, 1.2, 8.8], 'wood'), C('foot_b', [7.2, 0, 1], [8.8, 1.2, 15], 'wood'),
         C('base', [6.4, 1.2, 6.4], [9.6, 3, 9.6], 'wood'), C('pole', [7.2, 3, 7.2], [8.8, 29, 8.8], 'wood'),
         C('ring', [6.8, 16, 6.8], [9.2, 16.8, 9.2], 'hook'), C('cap', [6.6, 29, 6.6], [9.4, 30.4, 9.4], 'wood'),
         C('ball', [7.2, 30.4, 7.2], [8.8, 32, 8.8], 'hook')]
    spots = []
    for i, (dx, dz, yaw) in enumerate(((0, -1, 0), (1, 0, 270), (0, 1, 180), (-1, 0, 90))):
        x, z = 8 + dx * 1.6, 8 + dz * 1.6
        c += [C(f'arm{i}', [min(8, x + dx * 3) - 0.35 + (0 if dx else 0), 25.6, min(8, z + dz * 3) - 0.35],
                [max(8, x + dx * 3) + 0.35, 26.4, max(8, z + dz * 3) + 0.35], 'hook'),
              C(f'tip{i}', [8 + dx * 4.6 - 0.4, 26.4, 8 + dz * 4.6 - 0.4], [8 + dx * 4.6 + 0.4, 28, 8 + dz * 4.6 + 0.4], 'hook')]
        spots.append(hang(8 + dx * 4.4, 25.8, 8 + dz * 4.4, 6, yaw))
    spec('coat_rack', m, c, 15)
    piece('coat_rack', 'Coat Rack', 'SHELF', 'tn', 'Entryway', ('shaped', ['N N', ' P ', 'PPP'], 1, {'N': {'item': 'minecraft:gold_nugget'}}),
          spots)
    # umbrella stand
    m = {'brass': BRASS, 'dark': DARK, 'band': M('#8a6f30', 'metal')}
    c = [C('body', [4, 0.6, 4], [12, 10, 12], 'brass'), C('body45', [4, 0.6, 4], [12, 10, 12], 'brass', r=['y', 45, [8, 5, 8]]),
         C('rim', [3.6, 9.6, 3.6], [12.4, 10.4, 12.4], 'band'), C('base', [3.6, 0, 3.6], [12.4, 0.6, 12.4], 'band'),
         C('band', [3.9, 4, 3.9], [12.1, 4.8, 12.1], 'band'), C('inside', [4.6, 9.8, 4.6], [11.4, 10.05, 11.4], 'dark')]
    spec('umbrella_stand', m, c, 6)
    piece('umbrella_stand', 'Umbrella Stand', 'SHELF', '', 'Entryway', ('shaped', ['N N', 'N N', 'NNN'], 1, {'N': {'item': 'minecraft:gold_ingot'}}),
          [[6.4, 9.6, 7, 10, 5, 20], [9.6, 9.6, 9, 10, 5, -15], [8.2, 9.6, 10.2, 10, 5, 70]])
    # shoe rack
    for f in ('oak', 'white'):
        mats = wood(f)
        c = [C('side_l', [0.5, 0, 2], [1.5, 10, 14], 'body'), C('side_r', [14.5, 0, 2], [15.5, 10, 14], 'body'),
             C('top', [0, 9, 1.6], [16, 10.2, 14.4], 'trim'), C('foot_l', [0.3, 0, 1.8], [1.7, 0.6, 14.2], 'trim'),
             C('foot_r', [14.3, 0, 1.8], [15.7, 0.6, 14.2], 'trim')]
        spots = []
        for t, y in enumerate((1.2, 5.2)):
            c += [C(f'slat{t}{k}', [1.5, y, z], [14.5, y + 0.6, z + 1.6], 'body') for k, z in enumerate((3, 6.4, 9.8))]
            c.append(C(f'stop{t}', [1.5, y + 0.6, 12.8], [14.5, y + 1.6, 13.4], 'trim'))
            spots += [st(x, y + 0.6, 8, 4.6) for x in (4, 8, 12)]
        spec(f'shoe_rack_{f}', mats, c, 6)
        piece(f'shoe_rack_{f}', f'{FNAME[f]} Shoe Rack', 'SHELF', '', 'Entryway', ('shaped', ['PPP', 'SDS', 'PPP'], 1, dict(fd(f), S={'item': 'minecraft:stick'})),
              spots)


def items():
    spec('furniture_key', {'brass': BRASS, 'ribbon': M('#ef7fbf', 'fabric'), 'dark': M('#8a6f30', 'metal')},
         [C('bow_t', [5.5, 12, 7.5], [10.5, 13, 8.5], 'brass'), C('bow_b', [5.5, 8, 7.5], [10.5, 9, 8.5], 'brass'),
          C('bow_l', [5, 9, 7.5], [6, 12, 8.5], 'brass'), C('bow_r', [10, 9, 7.5], [11, 12, 8.5], 'brass'),
          C('shaft', [7.5, 1.5, 7.6], [8.5, 8, 8.4], 'brass'), C('bit1', [8.5, 1.5, 7.6], [10.2, 2.6, 8.4], 'brass'),
          C('bit2', [8.5, 3.4, 7.6], [9.6, 4.4, 8.4], 'brass'), C('collar', [7.2, 7.4, 7.4], [8.8, 8, 8.6], 'dark'),
          C('ribbon', [7.4, 13, 7.6], [8.6, 15, 8.4], 'ribbon')], 8)


# ------------------------------------------------------------------ build everything (pure, no IO)
for fn in (floating, corner, ladder, cubbies, victorian, curio, library, honeycomb, racks, plant_stand, records, trophy, weapons,
           tables, chairs, hutch, sideboard, bar_cart, seating, chandeliers, clock, pianos, entry, items):
    fn()

TIPS = {'shelf': 'Right-click with an item to put one on show (click it again to stock the rest of your stack). Empty hand takes it back. Sneak + empty hand: list.',
        'case': 'Shows what you put inside. Sneak + empty hand: LED lights. Lock it with a Furniture Key: only the key holder opens it.',
        'cubby': 'Open cubbies show an item. Right-click with a Fabric Bin to slot it in: each bin holds 9 stacks. Sneak + empty hand pulls a bin out (it keeps its items).',
        'library': 'Books show as real spines. Sneak + empty hand: roll the ladder here (it slides along joined sections). Climb it!',
        'records': 'Files your music discs (spines show). Right-click with a disc to file it, empty hand to pull one.',
        'turntable': 'Right-click with a music disc to play it. Empty hand stops it and gives the disc back.',
        'mannequin': 'Right-click to swap armour with it. Hold one piece to swap just that. Sneak + empty hand: its slots.',
        'planter': 'Shows plants and flowers. Saplings, seeds and flowers grow on it slowly and multiply.',
        'table': 'Put plates, food and decorations on it (they lie on the table). Extendable: right-click its side with planks to add the leaf, sneak + empty hand to take it out.',
        'hutch': 'Glass top shows your dishes. Drawers and the cupboard below are separate storage.',
        'sideboard': 'Put things on top to show them. Each door and drawer is its own storage.',
        'recliner': 'Right-click to sit. Right-click again while sitting to recline.',
        'rocker': 'Right-click to sit. It rocks while you sit in it.',
        'grandfather': 'Real game time, swinging pendulum. Chimes on the hour (sneak + empty hand to toggle). The base is a cupboard.',
        'piano': 'Right-click to play: click keys or use your keyboard. 2 octaves of real note-block pitches.',
        'halltree': 'Sit on the bench (sneak: its storage). Hang hats and helmets on the hooks. Check yourself in the mirror.',
        'furniture_key': 'Right-click a curio cabinet or trophy case to lock it. Only someone carrying this key can open it.',
        'fabric_bin': 'Slot it into a cube storage cubby: 9 stacks of storage. Keeps its items when you pull it out.'}

CATEGORY.update({'furniture_key': 'Shelves & Display', 'fabric_bin': 'Shelves & Display'})
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def recipes(shaped, shapeless):
    for bid, r in RECIPES:
        if r[0] == 'shaped': shaped(bid, r[1], r[2], r[3])
        else: shapeless(bid, r[1], r[2] if len(r) > 2 else 1)
    shaped('furniture_key', [' N', 'NN', ' N'], 2, {'N': {'item': 'minecraft:gold_nugget'}})
    shaped('fabric_bin', ['W W', 'WTW'], 2, {'W': {'item': 'minecraft:wool', 'data': 12}, 'T': {'item': 'minecraft:string'}})


def after(A, w):
    """gen_assets.py calls this once its own files are written: blockstate tweaks, part item models, the display layout"""
    rot = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
    for bid, how in STATE.items():
        parts = []
        for fac, y in rot.items():
            if how == 'recline':
                parts += [{"when": {"facing": fac, "on": "false"}, "apply": {"model": f"pridefurniture:{bid}", "y": y}},
                          {"when": {"facing": fac, "on": "true"}, "apply": {"model": f"pridefurniture:{bid}_reclined", "y": y}}]
            elif how == 'ext':
                parts += [{"when": {"facing": fac, "on": "false"}, "apply": {"model": f"pridefurniture:{bid}", "y": y}},
                          {"when": {"facing": fac, "on": "true"}, "apply": {"model": f"pridefurniture:{bid}_open", "y": y}}]
            elif how == 'rock':      # while someone sits, the renderer draws it rocking instead
                parts += [{"when": {"facing": fac, "on": "false"}, "apply": {"model": f"pridefurniture:{bid}", "y": y}},
                          {"when": {"facing": fac, "on": "true"}, "apply": {"model": "pridefurniture:empty"}}]
            elif how == 'lit':
                parts += [{"when": {"facing": fac}, "apply": {"model": f"pridefurniture:{bid}", "y": y}},
                          {"when": {"facing": fac, "on": "true"}, "apply": {"model": f"pridefurniture:{bid}_lit", "y": y}}]
        w(f'{A}/blockstates/{bid}.json', {"multipart": parts})
    for p in PARTS:
        w(f'{A}/models/item/part_{p}.json', {"parent": f"pridefurniture:block/{p}"})
    w(f'{A}/displays.json', LAYOUT)
    with open(f'{A}/parts.txt', 'w') as fh: fh.write('\n'.join(PARTS) + '\n')


if __name__ == '__main__':
    print(len(B), 'blocks', len(SPECS), 'specs', len(PARTS), 'parts')
