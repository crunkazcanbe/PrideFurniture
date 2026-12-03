"""Batch 2, sections C (bedroom) + D (office, garage, misc): model specs AND the use-layout of every piece.

Called from specs.py (specs_cd.build(globals())). Besides the usual specs it writes models-src/home-layout.json:
for each block its compartments (every drawer/door is its own storage, with the box you click), the moving parts
(drawers slide, doors/lids swing, the roll-top tambour rolls, the mirror tilts), beds, seats, item display spots.
tools/cd_home.py turns that into assets/pridefurniture/home.json + the extra part models.

Cube extras (ignored by Blockbench/pfbuild): p='<part>' = a moving part (drawn by the renderer when it moves),
v='on'/'off' = only shown when the block is switched on / off (lamp glow, closed curtains, open umbrella).
Front faces NORTH (z=0); 'w' pieces run x 0..32, 'l' pieces z 0..32 (the far end is the head of a bed), 't' y 0..32."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAYOUT_OUT = ROOT + '/models-src/home-layout.json'

FAB = {'pink': '#e98fb6', 'gray': '#8d8f96', 'navy': '#33456b', 'sage': '#94ab8f'}
PRIDE = ['#e40303', '#ff8c00', '#ffed00', '#008026', '#004dff', '#750787']
BRASS = {'c': '#c9a24a', 's': 'metal'}
CHROME = {'c': '#e2e6ea', 's': 'metal'}
STEEL = {'c': '#b8bec5', 's': 'metal'}
DARK = {'c': '#202022', 's': 'dark'}
INSIDE = {'c': '#3c3630', 's': 'paint'}
WHITE = {'c': '#f6f5f1', 's': 'fabric'}
GLOW = {'c': '#ffe7a8', 's': 'glow'}
BULB_OFF = {'c': '#e9e2cf', 's': 'porcelain'}


def build(g):
    C, _spec = g['C'], g['spec']

    def spec(name, mats, cubes, camH=None):
        # keep every cube inside the legal model range and only paint the materials actually used (max 16)
        for c in cubes:
            c['f'] = [max(-16, min(32, v)) for v in c['f']]
            c['t'] = [max(-16, min(32, v)) for v in c['t']]
        used = {c['m'] for c in cubes}
        _spec(name, {k: v for k, v in mats.items() if k in used}, cubes, camH)
    FIN = dict(g['FINISH'])
    FIN['cherry'] = ({'c': '#7a2f22', 's': 'wood'}, {'c': '#8b3a2a', 's': 'wood'})
    FIN['black'] = ({'c': '#262628', 's': 'paint'}, {'c': '#303034', 's': 'paint'})
    FIN['shabby'] = ({'c': '#e6e0d2', 's': 'granite', 'c2': '#b9a98c', 'c3': '#fbf9f3'}, {'c': '#efeadf', 's': 'granite', 'c2': '#c4b496', 'c3': '#ffffff'})
    CASE = ['white', 'oak', 'walnut', 'sage', 'navy', 'cherry', 'black', 'shabby']
    LAY = {}

    def P(n, f, t, m, p=None, v=None, r=None, hide=None):
        kw = {}
        if p: kw['p'] = p
        if v: kw['v'] = v
        if r: kw['r'] = r
        if hide: kw['hide'] = hide
        return C(n, f, t, m, **kw)

    def box(n, x0, y0, z0, x1, y1, z1, m, **kw):
        return P(n, [x0, y0, z0], [x1, y1, z1], m, **kw)

    # ------------------------------------------------------------------ shared builders
    def drawer(n, x0, x1, y0, y1, z0, depth, front='door', boxm='body', pull='bar', p=None, inner='inside', label=False):
        """drawer front (raised panel) + the drawer box behind it (inside the carcass until it slides out)"""
        p = p or n
        c = [box(n, x0, y0, z0 + 0.25, x1, y1, z0 + 0.9, front, p=p),
             box(n + '_rt', x0 + 0.5, y1 - 0.8, z0, x1 - 0.5, y1 - 0.4, z0 + 0.25, front, p=p),
             box(n + '_rb', x0 + 0.5, y0 + 0.4, z0, x1 - 0.5, y0 + 0.8, z0 + 0.25, front, p=p),
             box(n + '_bl', x0 + 0.6, y0 + 0.3, z0 + 0.9, x0 + 1.0, y1 - 0.6, z0 + 0.9 + depth, boxm, p=p),
             box(n + '_br', x1 - 1.0, y0 + 0.3, z0 + 0.9, x1 - 0.6, y1 - 0.6, z0 + 0.9 + depth, boxm, p=p),
             box(n + '_bk', x0 + 1.0, y0 + 0.3, z0 + depth + 0.5, x1 - 1.0, y1 - 0.6, z0 + depth + 0.9, boxm, p=p),
             box(n + '_bt', x0 + 1.0, y0 + 0.3, z0 + 0.9, x1 - 1.0, y0 + 0.6, z0 + depth + 0.5, inner, p=p),
             # the dark opening in the carcass behind it (hidden while the drawer is shut)
             box(n + '_hole', x0 + 0.3, y0 + 0.2, z0 + 0.86, x1 - 0.3, y1 - 0.2, z0 + 0.9, 'dark')]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if pull == 'bar':
            w = min(4, (x1 - x0) * 0.35)
            c += [box(n + '_pull', cx - w / 2, cy - 0.3, z0 - 0.75, cx + w / 2, cy + 0.3, z0 - 0.3, 'handle', p=p),
                  box(n + '_pa', cx - w / 2, cy - 0.25, z0 - 0.3, cx - w / 2 + 0.5, cy + 0.25, z0 + 0.1, 'handle', p=p),
                  box(n + '_pb', cx + w / 2 - 0.5, cy - 0.25, z0 - 0.3, cx + w / 2, cy + 0.25, z0 + 0.1, 'handle', p=p)]
        elif pull == 'knobs':
            for i, kx in enumerate((x0 + (x1 - x0) * 0.25, x1 - (x1 - x0) * 0.25)):
                c += [box(f'{n}_k{i}', kx - 0.45, cy - 0.45, z0 - 0.6, kx + 0.45, cy + 0.45, z0 + 0.1, 'handle', p=p)]
        elif pull == 'cup':                                   # filing-cabinet style recessed cup pull
            c += [box(n + '_cup', cx - 1.6, y0 + (y1 - y0) * 0.3, z0 - 0.4, cx + 1.6, y0 + (y1 - y0) * 0.3 + 0.9, z0 + 0.1, 'handle', p=p),
                  box(n + '_cupl', cx - 1.6, y0 + (y1 - y0) * 0.3 + 0.9, z0 - 0.4, cx - 1.2, y0 + (y1 - y0) * 0.3 + 1.6, z0 + 0.1, 'handle', p=p),
                  box(n + '_cupr', cx + 1.2, y0 + (y1 - y0) * 0.3 + 0.9, z0 - 0.4, cx + 1.6, y0 + (y1 - y0) * 0.3 + 1.6, z0 + 0.1, 'handle', p=p)]
        elif pull == 'knob':
            c += [box(n + '_k', cx - 0.5, cy - 0.5, z0 - 0.7, cx + 0.5, cy + 0.5, z0 + 0.1, 'handle', p=p)]
        if label:                                             # brass card holder (the label text is drawn by the renderer)
            ly = y1 - (y1 - y0) * 0.28
            c += [box(n + '_lbl', cx - 2.2, ly - 0.9, z0 - 0.15, cx + 2.2, ly + 0.9, z0 + 0.1, 'handle', p=p),
                  box(n + '_card', cx - 1.9, ly - 0.65, z0 - 0.2, cx + 1.9, ly + 0.65, z0 - 0.1, 'card', p=p)]
        return c

    def comp(name, slots, hit, part=None, **kw):
        d = {'name': name, 'slots': slots, 'hit': [round(v, 2) for v in hit]}
        if part: d['part'] = part
        d.update(kw)
        return d

    def slide(dz):
        return {'slide': [0, 0, -dz], 'drive': 'comp'}

    def legs4(n, x0, x1, z0, z1, y1, m, s=1.4, y0=0):
        return [box(f'{n}{i}', x - s / 2, y0, z - s / 2, x + s / 2, y1, z + s / 2, m) for i, (x, z) in
                enumerate(((x0, z0), (x1, z0), (x0, z1), (x1, z1)))]

    def bun_feet(n, x0, x1, z0, z1, m):
        c = []
        for i, (x, z) in enumerate(((x0, z0), (x1, z0), (x0, z1), (x1, z1))):
            c += [box(f'{n}{i}', x - 1, 0, z - 1, x + 1, 1.2, z + 1, m), box(f'{n}{i}c', x - 0.7, 1.2, z - 0.7, x + 0.7, 2, z + 0.7, m)]
        return c

    # ------------------------------------------------------------------ bedding
    def bedding(x0, x1, zf, zh, ytop, colkey, pillows=1, stripes=None):
        """mattress + duvet (one colour or pride stripes) + turned-down sheet + pillows; the head is at zh"""
        c = [box('mattress', x0 + 0.4, ytop - 5, zf + 0.4, x1 - 0.4, ytop - 1.8, zh, 'sheet'),
             box('piping', x0 + 0.3, ytop - 3.6, zf + 0.3, x1 - 0.3, ytop - 3.3, zh, 'sheet2')]
        dz1 = zh - 8.5
        if stripes:
            n = len(stripes); seg = (dz1 - zf) / n
            for i, s in enumerate(stripes):
                c += [box(f'duvet{i}', x0, ytop - 2, zf + i * seg, x1, ytop, zf + (i + 1) * seg, s),
                      box(f'drapeL{i}', x0 - 0.5, ytop - 6, zf + i * seg, x0, ytop - 0.3, zf + (i + 1) * seg, s),
                      box(f'drapeR{i}', x1, ytop - 6, zf + i * seg, x1 + 0.5, ytop - 0.3, zf + (i + 1) * seg, s)]
            c += [box('drapeF', x0 - 0.5, ytop - 6, zf - 0.5, x1 + 0.5, ytop - 0.3, zf, stripes[0])]
        else:
            c += [box('duvet', x0, ytop - 2, zf, x1, ytop, dz1, colkey),
                  box('quilt1', x0 + 0.2, ytop, zf + (dz1 - zf) * 0.33, x1 - 0.2, ytop + 0.15, zf + (dz1 - zf) * 0.33 + 0.4, colkey + '2'),
                  box('quilt2', x0 + 0.2, ytop, zf + (dz1 - zf) * 0.66, x1 - 0.2, ytop + 0.15, zf + (dz1 - zf) * 0.66 + 0.4, colkey + '2'),
                  box('drapeL', x0 - 0.5, ytop - 6, zf - 0.5, x0, ytop - 0.3, dz1, colkey),
                  box('drapeR', x1, ytop - 6, zf - 0.5, x1 + 0.5, ytop - 0.3, dz1, colkey),
                  box('drapeF', x0, ytop - 6, zf - 0.5, x1, ytop - 0.3, zf, colkey)]
        c += [box('fold', x0 - 0.1, ytop - 2, dz1, x1 + 0.1, ytop + 0.35, dz1 + 2.6, 'sheet2'),
              box('sheet', x0 + 0.1, ytop - 2.2, dz1 + 2.6, x1 - 0.1, ytop - 1.8, zh - 0.3, 'sheet')]
        w = (x1 - x0 - 2) / pillows
        for i in range(pillows):
            px0 = x0 + 1 + i * w
            c += [box(f'pillow{i}', px0 + 0.3, ytop - 1.8, zh - 5.6, px0 + w - 0.3, ytop + 1.4, zh - 0.6, 'sheet', r=['x', -22.5, [8, ytop, zh - 3]]),
                  box(f'pillowc{i}', px0 + 0.8, ytop - 1.4, zh - 5.2, px0 + w - 0.8, ytop + 1.8, zh - 1.0, 'sheet2', r=['x', -22.5, [8, ytop, zh - 3]])]
        cw = min(6, (x1 - x0) / 3)
        c += [box('accent', (x0 + x1) / 2 - cw / 2, ytop - 0.6, zh - 8.4, (x0 + x1) / 2 + cw / 2, ytop + 3.2, zh - 6.2, 'accent', r=['x', -22.5, [8, ytop, zh - 7]])]
        return c

    def bed_mats(fab, frame, frame2):
        m = {'frame': frame, 'frame2': frame2, 'sheet': WHITE, 'sheet2': {'c': '#e6e2da', 's': 'fabric'}, 'dark': DARK, 'handle': BRASS,
             'body': frame, 'door': frame2, 'inside': INSIDE}
        if fab == 'pride':
            for i, c in enumerate(PRIDE): m[f's{i}'] = {'c': c, 's': 'fabric'}
            m['accent'] = {'c': '#f5a9b8', 's': 'fabric'}
        else:
            m['duv'] = {'c': FAB[fab], 's': 'fabric'}
            m['duv2'] = {'c': FAB[fab], 's': 'paint'}
            m['accent'] = {'c': '#f2d16b' if fab != 'sage' else '#e98fb6', 's': 'fabric'}
        return m

    def bedding_for(fab, x0, x1, zf, zh, ytop, pillows):
        return bedding(x0, x1, zf, zh, ytop, 'duv', pillows, [f's{i}' for i in range(6)] if fab == 'pride' else None)

    def sleeper(col=0, up=0):
        return {'col': col, 'up': up}

    BED_COLS = list(FAB) + ['pride']

    # --- single bed: white painted frame, slatted headboard, panel footboard
    for fab in BED_COLS:
        m = bed_mats(fab, {'c': '#f2f0ea', 's': 'paint'}, {'c': '#e4e1d8', 's': 'paint'})
        c = legs4('leg', 0.8, 15.2, 0.8, 31.2, 4, 'frame', 1.6)
        c += [box('rail_l', 0, 3, 0.8, 1, 6, 31.2, 'frame'), box('rail_r', 15, 3, 0.8, 16, 6, 31.2, 'frame'),
              box('base', 1, 4, 1, 15, 6, 30.6, 'dark'),
              box('foot', 0, 0, 0, 16, 9, 1.2, 'frame'), box('foot_cap', -0.2, 9, -0.2, 16.2, 9.8, 1.4, 'frame2'),
              box('foot_inset', 2, 2, -0.15, 14, 7.5, 0.05, 'frame2'),
              box('head', 0, 0, 30.6, 16, 6, 32, 'frame'), box('head_cap', -0.3, 22, 30.3, 16.3, 23, 32.2, 'frame2'),
              box('post_l', 0, 6, 30.6, 1.6, 22, 32, 'frame'), box('post_r', 14.4, 6, 30.6, 16, 22, 32, 'frame'),
              box('head_rail', 1.6, 18.5, 30.9, 14.4, 20, 31.8, 'frame'), box('head_rail2', 1.6, 6, 30.9, 14.4, 7.5, 31.8, 'frame')]
        for i in range(5):
            x = 2.6 + i * 2.6
            c.append(box(f'slat{i}', x, 7.5, 31.0, x + 1.2, 18.5, 31.6, 'frame2'))
        c += [box('fin_l', 0.2, 23, 30.8, 1.4, 24.2, 32, 'frame2'), box('fin_r', 14.6, 23, 30.8, 15.8, 24.2, 32, 'frame2')]
        c += bedding_for(fab, 1, 15, 1.2, 30.4, 11, 1)
        spec(f'bed_single_{fab}', m, c, 10)
        LAY[f'bed_single_{fab}'] = {'beds': [sleeper()]}

    # --- double bed: oak platform bed with 2 under-bed drawers at the foot, upholstered headboard
    for fab in BED_COLS:
        m = bed_mats(fab, {'c': '#b9874f', 's': 'wood'}, {'c': '#c9965c', 's': 'wood'})
        m['uph'] = {'c': '#d9d4cc', 's': 'fabric'}
        c = [box('plinth', 0.5, 0, 0.5, 31.5, 1, 31.5, 'dark'),
             box('base', 0, 1, 1.4, 32, 6, 31, 'frame'), box('base_top', -0.3, 5.6, -0.3, 32.3, 6.4, 31, 'frame2'),
             box('base_front_l', 0, 1, 0.5, 1.2, 6, 1.4, 'frame'), box('base_front_m', 15.4, 1, 0.5, 16.6, 6, 1.4, 'frame'),
             box('base_front_r', 30.8, 1, 0.5, 32, 6, 1.4, 'frame'),
             box('head', 0, 0, 30.4, 32, 25, 32, 'frame'), box('head_pad', 1.5, 9, 29.6, 30.5, 23.5, 30.4, 'uph'),
             box('head_cap', -0.4, 25, 30.0, 32.4, 26, 32.2, 'frame2')]
        for i in range(4):                                   # piped channels on the headboard
            x = 1.5 + 5.8 * (i + 1)
            c.append(box(f'chan{i}', x - 0.2, 9.2, 29.4, x + 0.2, 23.3, 29.6, 'sheet2'))
        c += drawer('d0', 1.2, 15.4, 1.2, 5.5, 0.5, 11, front='frame2', boxm='frame', pull='bar')
        c += drawer('d1', 16.6, 30.8, 1.2, 5.5, 0.5, 11, front='frame2', boxm='frame', pull='bar')
        c += bedding_for(fab, 0.6, 31.4, 1.0, 29.4, 11.4, 2)
        spec(f'bed_double_{fab}', m, c, 12)
        LAY[f'bed_double_{fab}'] = {'beds': [sleeper(0), sleeper(1)],
                                    'comps': [comp('Left Under-Bed Drawer', 18, [1, 0, -1, 15.5, 6, 3], 'd0'),
                                              comp('Right Under-Bed Drawer', 18, [16.5, 0, -1, 31, 6, 3], 'd1')],
                                    'parts': {'d0': slide(9), 'd1': slide(9)}, 'sneak_gui': True}

    # --- queen bed: walnut sleigh base, tall tufted velvet headboard, 2 big drawers
    for fab in BED_COLS:
        m = bed_mats(fab, {'c': '#5a3b26', 's': 'wood'}, {'c': '#6b4730', 's': 'wood'})
        m['uph'] = {'c': '#8c8aa0' if fab != 'gray' else '#c7bfb3', 's': 'fabric'}
        m['btn'] = {'c': '#5e5c70' if fab != 'gray' else '#a0968a', 's': 'paint'}
        c = [box('plinth', 0.3, 0, 0.3, 31.7, 1.2, 31.7, 'dark'),
             box('base', -0.2, 1.2, 1.4, 32.2, 6.6, 31, 'frame'), box('base_lip', -0.5, 6.2, -0.5, 32.5, 7, 31, 'frame2'),
             box('base_fl', -0.2, 1.2, 0.5, 1.2, 6.6, 1.4, 'frame'), box('base_fm', 15.3, 1.2, 0.5, 16.7, 6.6, 1.4, 'frame'),
             box('base_fr', 30.8, 1.2, 0.5, 32.2, 6.6, 1.4, 'frame'),
             box('head', -0.5, 0, 30.3, 32.5, 31, 32, 'uph'), box('head_wing_l', -1, 0, 29.5, 0.6, 30, 32, 'uph'),
             box('head_wing_r', 31.4, 0, 29.5, 32, 30, 32, 'uph'), box('head_top', -0.8, 30.5, 29.8, 32.8, 31.6, 32.1, 'uph'),
             box('nail_strip', -0.6, 0.5, 29.4, 32.6, 1, 29.6, 'handle')]
        for row in range(4):                                 # diamond tufting
            for col in range(8 if row % 2 == 0 else 7):
                x = 2.5 + col * 3.85 + (0 if row % 2 == 0 else 1.9)
                y = 14 + row * 4
                c.append(box(f'tuft{row}_{col}', x - 0.35, y - 0.35, 30.0, x + 0.35, y + 0.35, 30.35, 'btn'))
        c += drawer('d0', 1.2, 15.3, 1.4, 6.0, 0.5, 11, front='frame2', boxm='frame', pull='knobs')
        c += drawer('d1', 16.7, 30.8, 1.4, 6.0, 0.5, 11, front='frame2', boxm='frame', pull='knobs')
        c += bedding_for(fab, 0.4, 31.6, 0.9, 30.0, 12, 2)
        spec(f'bed_queen_{fab}', m, c, 12)
        LAY[f'bed_queen_{fab}'] = {'beds': [sleeper(0), sleeper(1)],
                                   'comps': [comp('Left Under-Bed Drawer', 27, [1, 0, -1, 15.5, 7, 3], 'd0'),
                                             comp('Right Under-Bed Drawer', 27, [16.5, 0, -1, 31, 7, 3], 'd1')],
                                   'parts': {'d0': slide(9), 'd1': slide(9)}, 'sneak_gui': True}

    # --- bunk bed (1 wide, 2 long, 2 tall): two sleepers, ladder, guard rail
    for wood, (fr, fr2) in (('oak', ({'c': '#b9874f', 's': 'wood'}, {'c': '#c9965c', 's': 'wood'})),
                            ('white', ({'c': '#f2f0ea', 's': 'paint'}, {'c': '#e4e1d8', 's': 'paint'}))):
        for fab in ('navy', 'pink'):
            m = bed_mats(fab, fr, fr2)
            c = [box(f'post{i}', x, 0, z, x + 1.6, 31.5, z + 1.6, 'frame') for i, (x, z) in enumerate(((0, 0), (14.4, 0), (0, 30.4), (14.4, 30.4)))]
            c += [box(f'cap{i}', x - 0.2, 31.5, z - 0.2, x + 1.8, 32, z + 1.8, 'frame2') for i, (x, z) in enumerate(((0, 0), (14.4, 0), (0, 30.4), (14.4, 30.4)))]
            for lvl, yb in (('lo', 4), ('hi', 20)):
                c += [box(f'{lvl}_rail_l', 0.2, yb, 1.6, 1.4, yb + 2.4, 30.4, 'frame'), box(f'{lvl}_rail_r', 14.6, yb, 1.6, 15.8, yb + 2.4, 30.4, 'frame'),
                      box(f'{lvl}_end_f', 1.6, yb, 0.2, 14.4, yb + 2.4, 1.4, 'frame'), box(f'{lvl}_end_h', 1.6, yb, 30.6, 14.4, yb + 6, 31.8, 'frame'),
                      box(f'{lvl}_deck', 1.4, yb + 0.6, 1.4, 14.6, yb + 1.2, 30.6, 'dark')]
            c += [box('hi_guard', 0.2, 28, 1.6, 1.4, 29.4, 30.4, 'frame2'), box('hi_guard_f', 1.6, 28, 0.2, 14.4, 29.4, 1.4, 'frame2'),
                  box('hi_guard_h', 1.6, 28, 30.6, 14.4, 29.4, 31.8, 'frame2'),
                  box('hi_gp', 0.4, 26.4, 15.5, 1.2, 28, 16.5, 'frame2'), box('lo_head_top', 1.6, 12, 30.6, 14.4, 13.4, 31.8, 'frame2')]
            # ladder on the right side near the foot
            c += [box('lad_a', 15.8, 0, 3, 16.8, 30, 4, 'frame2'), box('lad_b', 15.8, 0, 9, 16.8, 30, 10, 'frame2')]
            c += [box(f'rung{i}', 15.9, 3 + i * 4.5, 4, 16.7, 3.8 + i * 4.5, 9, 'frame') for i in range(6)]
            lo = bedding_for(fab, 1.6, 14.4, 1.6, 30.4, 11, 1)
            hi = bedding_for('gray' if fab != 'gray' else 'sage', 1.6, 14.4, 1.6, 30.4, 27, 1)
            for cc in hi: cc['n'] = 'u_' + cc['n']
            c += lo
            # top bedding re-uses the same fabric so the material count stays low
            c += hi
            spec(f'bunk_bed_{wood}_{fab}', m, c, 15)
            LAY[f'bunk_bed_{wood}_{fab}'] = {'beds': [sleeper(0, 0), sleeper(0, 1)]}

    # --- loft bed: sleeper on top, desk + drawer + shelf underneath
    for wood, (fr, fr2) in (('oak', ({'c': '#b9874f', 's': 'wood'}, {'c': '#c9965c', 's': 'wood'})),
                            ('white', ({'c': '#f2f0ea', 's': 'paint'}, {'c': '#e4e1d8', 's': 'paint'}))):
        m = bed_mats('sage' if wood == 'oak' else 'pink', fr, fr2)
        m['top'] = {'c': '#e8e4dc', 's': 'paint'}
        m['book1'] = {'c': '#c0392b', 's': 'paint'}
        m['book2'] = {'c': '#2e86c1', 's': 'paint'}
        c = [box(f'post{i}', x, 0, z, x + 1.6, 31.5, z + 1.6, 'frame') for i, (x, z) in enumerate(((0, 0), (14.4, 0), (0, 30.4), (14.4, 30.4)))]
        c += [box('rail_l', 0.2, 20, 1.6, 1.4, 22.4, 30.4, 'frame'), box('rail_r', 14.6, 20, 1.6, 15.8, 22.4, 30.4, 'frame'),
              box('end_f', 1.6, 20, 0.2, 14.4, 22.4, 1.4, 'frame'), box('end_h', 1.6, 20, 30.6, 14.4, 26, 31.8, 'frame'),
              box('deck', 1.4, 20.6, 1.4, 14.6, 21.2, 30.6, 'frame2'),
              box('guard', 0.2, 28, 1.6, 1.4, 29.4, 30.4, 'frame2'), box('guard_f', 1.6, 28, 0.2, 14.4, 29.4, 1.4, 'frame2'),
              box('guard_r', 14.6, 28, 12, 15.8, 29.4, 30.4, 'frame2')]
        c += [box('lad_a', 12, 0, -1.2, 12.8, 30, -0.4, 'frame2'), box('lad_b', 15.2, 0, -1.2, 16, 30, -0.4, 'frame2')]
        c += [box(f'rung{i}', 12.8, 3 + i * 4.5, -1.1, 15.2, 3.8 + i * 4.5, -0.5, 'frame') for i in range(6)]
        # desk underneath (back half), drawer on the left, books on a shelf at the back
        c += [box('desk_top', 1.6, 11.5, 14, 14.4, 12.5, 30.4, 'top'), box('desk_edge', 1.6, 11.2, 13.8, 14.4, 12.5, 14.2, 'frame'),
              box('desk_leg_l', 1.6, 0, 14, 2.6, 11.5, 15, 'frame'), box('desk_leg_r', 13.4, 0, 14, 14.4, 11.5, 15, 'frame'),
              box('drawer_case', 1.8, 8.6, 14.2, 8.4, 11.2, 30, 'frame'),
              box('shelf', 1.6, 16, 27.5, 14.4, 16.6, 30.4, 'frame'), box('shelf_back', 1.6, 12.5, 30, 14.4, 19, 30.6, 'frame2')]
        for i in range(7):
            c.append(box(f'book{i}', 2.2 + i * 1.3, 16.6, 28, 3.2 + i * 1.3, 19 - (i % 3) * 0.6, 30, 'book1' if i % 2 else 'book2'))
        c += [box('lamp_base', 11, 12.5, 26, 13, 13, 28, 'handle'), box('lamp_arm', 11.8, 13, 26.8, 12.2, 17, 27.2, 'handle'),
              box('lamp_head', 10.5, 16.5, 25, 12.6, 17.5, 27.6, 'handle')]
        c += drawer('d0', 2.0, 8.2, 8.8, 11.2, 13.4, 13, front='frame2', boxm='frame', pull='knob')
        top = bedding_for('sage' if wood == 'oak' else 'pink', 1.6, 14.4, 1.6, 30.4, 27, 1)
        c += top
        spec(f'loft_bed_{wood}', m, c, 15)
        LAY[f'loft_bed_{wood}'] = {'beds': [sleeper(0, 1)],
                                   'comps': [comp('Desk Drawer', 18, [1.5, 8, 12, 8.6, 11.8, 16], 'd0')],
                                   'parts': {'d0': slide(10)}}

    # --- canopy (four-poster) bed: 2x2x2, curtains you can close (v=on)
    for wood, fr, fr2, cur in (('walnut', {'c': '#5a3b26', 's': 'wood'}, {'c': '#6b4730', 's': 'wood'}, '#f3eee6'),
                               ('white', {'c': '#f2f0ea', 's': 'paint'}, {'c': '#e4e1d8', 's': 'paint'}, '#f4c6d9')):
        fab = 'navy' if wood == 'walnut' else 'pink'
        m = bed_mats(fab, fr, fr2)
        m['cur'] = {'c': cur, 's': 'fabric'}
        m['cur2'] = {'c': cur, 's': 'paint'}
        m['tie'] = BRASS
        posts = ((0, 0), (30.2, 0), (0, 30.2), (30.2, 30.2))
        c = []
        for i, (x, z) in enumerate(posts):           # turned posts: base block, slim shaft with rings, finial
            c += [box(f'pb{i}', x, 0, z, x + 1.8, 7, z + 1.8, 'frame'), box(f'ps{i}', x + 0.3, 7, z + 0.3, x + 1.5, 30, z + 1.5, 'frame'),
                  box(f'pr{i}', x + 0.1, 12, z + 0.1, x + 1.7, 12.8, z + 1.7, 'frame2'), box(f'pr2{i}', x + 0.1, 20, z + 0.1, x + 1.7, 20.8, z + 1.7, 'frame2'),
                  box(f'pf{i}', x + 0.4, 31.2, z + 0.4, x + 1.4, 32, z + 1.4, 'frame2')]
        c += [box('top_f', 0, 30, 0, 32, 31.2, 1.8, 'frame'), box('top_b', 0, 30, 30.2, 32, 31.2, 32, 'frame'),
              box('top_l', 0, 30, 1.8, 1.8, 31.2, 30.2, 'frame'), box('top_r', 30.2, 30, 1.8, 32, 31.2, 30.2, 'frame'),
              box('canopy', 1.8, 30.6, 1.8, 30.2, 31, 30.2, 'cur'),
              box('val_f', 0, 28, -0.3, 32, 30.2, 0, 'cur2'), box('val_l', -0.3, 28, 0, 0, 30.2, 32, 'cur2'), box('val_r', 31.7, 28, 0, 32, 30.2, 32, 'cur2'),
              box('rail_l', 0, 3.5, 1.8, 1.4, 6.5, 30.2, 'frame'), box('rail_r', 30.6, 3.5, 1.8, 32, 6.5, 30.2, 'frame'),
              box('foot', 1.8, 2, 0.2, 30.2, 9, 1.6, 'frame'), box('foot_cap', 1.8, 9, 0, 30.2, 9.8, 1.8, 'frame2'),
              box('head', 1.8, 2, 30.4, 30.2, 22, 31.8, 'frame'), box('head_panel', 3.5, 10, 30.1, 28.5, 20.5, 30.4, 'frame2'),
              box('base', 1.4, 4, 1.6, 30.6, 6, 30.4, 'dark')]
        # tied-back curtains at each post (shown while open) and full closed curtains (v=on)
        for i, (x, z) in enumerate(posts):
            cx, cz = x + 0.9, z + 0.9
            c += [box(f'tied{i}', cx - 1.4, 6, cz - 1.4, cx + 1.4, 29.5, cz + 1.4, 'cur', v='off'),
                  box(f'tie{i}', cx - 1.6, 16, cz - 1.6, cx + 1.6, 16.8, cz + 1.6, 'tie', v='off')]
        for i in range(4):
            c.append(box(f'cf{i}', 1.8 + i * 7.1, 3, -0.6, 1.8 + (i + 1) * 7.1, 29.6, -0.1 - (i % 2) * 0.3, 'cur' if i % 2 else 'cur2', v='on'))
            c.append(box(f'cl{i}', -0.6 + (i % 2) * 0.3 * 0, 3, 1.8 + i * 7.1, -0.1, 29.6, 1.8 + (i + 1) * 7.1, 'cur' if i % 2 else 'cur2', v='on'))
            c.append(box(f'cr{i}', 31.6, 3, 1.8 + i * 7.1, 32.0, 29.6, 1.8 + (i + 1) * 7.1, 'cur' if i % 2 else 'cur2', v='on'))
        c += bedding_for(fab, 1.4, 30.6, 1.8, 30.2, 11, 2)
        spec(f'canopy_bed_{wood}', m, c, 15)
        LAY[f'canopy_bed_{wood}'] = {'beds': [sleeper(0), sleeper(1)], 'sneak_toggle': 'on'}

    # ------------------------------------------------------------------ nightstand (drawer + lamp)
    for fin in CASE:
        body, door = FIN[fin]
        m = {'body': body, 'door': door, 'handle': BRASS, 'inside': INSIDE, 'dark': DARK,
             'lampb': {'c': '#7fb8a0' if fin != 'sage' else '#e8e2d6', 's': 'porcelain'}, 'shade': {'c': '#f6ead2', 's': 'fabric'},
             'glow': GLOW, 'bulb': BULB_OFF, 'book': {'c': '#9b59b6', 's': 'paint'}, 'book2': {'c': '#f2c94c', 's': 'paint'}}
        c = legs4('leg', 2, 14, 3, 14, 3, 'body', 1.2)
        c += [box('side_l', 1, 3, 2.3, 2, 12, 15, 'body'), box('side_r', 14, 3, 2.3, 15, 12, 15, 'body'),
              box('back', 2, 3, 14, 14, 12, 15, 'body'), box('bottom', 2, 3, 2.3, 14, 3.8, 14, 'body'),
              box('shelf', 2, 7, 2.3, 14, 7.6, 14, 'body'), box('cubby', 2, 3.8, 13.6, 14, 7, 14, 'inside'),
              box('top', 0.5, 12, 1.5, 15.5, 13, 15.5, 'door'), box('top_edge', 0.5, 11.6, 1.5, 15.5, 12, 1.9, 'body'),
              box('book_a', 3, 3.8, 5, 9, 4.8, 12, 'book'), box('book_b', 3.5, 4.8, 5.5, 8.5, 5.5, 11, 'book2')]
        c += drawer('d0', 1.6, 14.4, 7.6, 11.6, 1.4, 11, pull='knob')
        c += [box('lamp_base', 4.5, 13, 8, 8.5, 14, 12, 'lampb'), box('lamp_body', 5.2, 14, 8.7, 7.8, 17.5, 11.3, 'lampb'),
              box('lamp_neck', 6.2, 17.5, 9.7, 6.8, 19, 10.3, 'handle'), box('shade', 3.6, 19, 7.1, 9.4, 23, 12.9, 'shade'),
              box('shade_top', 4.2, 23, 7.7, 8.8, 23.3, 12.3, 'shade'),
              box('bulb_off', 5.6, 18.4, 9.1, 7.4, 19.6, 10.9, 'bulb', v='off'),
              box('bulb_on', 5.5, 18.3, 9.0, 7.5, 19.7, 11.0, 'glow', v='on'), box('glow_rim', 3.7, 19.05, 7.2, 9.3, 19.25, 12.8, 'glow', v='on'),
              box('clock', 10, 13, 9, 13, 15, 10.5, 'dark'), box('clock_face', 10.3, 13.3, 8.8, 12.7, 14.7, 9.0, 'glow')]
        spec(f'nightstand_{fin}', m, c, 8)
        LAY[f'nightstand_{fin}'] = {'comps': [comp('Drawer', 18, [1, 7, -1, 15, 12, 4], 'd0')], 'parts': {'d0': slide(9)},
                                    'toggle_hit': [3, 12.5, 6, 10, 24, 14], 'toggle': 'on', 'light': 12}

    # ------------------------------------------------------------------ dresser (6 drawers) + mirror-top variant
    def dresser(fin, mirror):
        body, door = FIN[fin]
        m = {'body': body, 'door': door, 'handle': BRASS, 'inside': INSIDE, 'dark': DARK, 'top': door}
        if mirror:
            m['glass'] = {'c': '#cfe3ea', 's': 'glass'}
            m['perf'] = {'c': '#f4b6d2', 's': 'glass', 'a': 0.8}
        c = bun_feet('foot', 1.5, 30.5, 2.5, 13.5, 'body')
        c += [box('carcass', 0.5, 2, 2.2, 31.5, 15, 15, 'body'), box('top', 0, 15, 1.2, 32, 16, 15.8, 'top'),
              box('top_edge', 0, 14.6, 1.2, 32, 15, 1.6, 'body'), box('apron', 0.5, 2, 1.6, 31.5, 2.6, 2.2, 'body'),
              box('stile', 15.6, 2.6, 1.6, 16.4, 15, 2.2, 'body'), box('side_l', 0.3, 2, 1.6, 0.9, 15, 15, 'body'), box('side_r', 31.1, 2, 1.6, 31.7, 15, 15, 'body')]
        rows = ((2.7, 6.7), (6.9, 10.8), (11.0, 14.8))
        comps, parts = [], {}
        k = 0
        names = ('Bottom', 'Middle', 'Top')
        for r, (y0, y1) in enumerate(rows):
            for side, (x0, x1) in enumerate(((0.9, 15.6), (16.4, 31.1))):
                c += drawer(f'd{k}', x0, x1, y0, y1, 1.2, 11, pull='bar' if fin not in ('shabby', 'white') else 'knobs')
                comps.append(comp(f'{names[r]} {"Left" if side == 0 else "Right"} Drawer', 18, [x0, y0, -1, x1, y1, 4], f'd{k}'))
                parts[f'd{k}'] = slide(9)
                k += 1
        if mirror:   # tilting oval-ish mirror on posts, little trinket shelf
            c += [box('post_l', 4, 16, 11, 5.5, 31, 12.5, 'body'), box('post_r', 26.5, 16, 11, 28, 31, 12.5, 'body'),
                  box('fin_l', 4.1, 31, 11.1, 5.4, 32, 12.4, 'handle'), box('fin_r', 26.6, 31, 11.1, 27.9, 32, 12.4, 'handle'),
                  box('frame_b', 6.5, 17, 11.2, 25.5, 18.2, 12.3, 'door'), box('frame_t', 8, 29.4, 11.2, 24, 30.6, 12.3, 'door'),
                  box('frame_l', 5.5, 18.2, 11.2, 6.7, 27, 12.3, 'door'), box('frame_r', 25.3, 18.2, 11.2, 26.5, 27, 12.3, 'door'),
                  box('frame_tl', 6.5, 27, 11.2, 8, 29.4, 12.3, 'door'), box('frame_tr', 24, 27, 11.2, 25.5, 29.4, 12.3, 'door'),
                  box('glass', 6.7, 18.2, 11.6, 25.3, 27, 11.8, 'glass'), box('glass_t', 8, 27, 11.6, 24, 29.4, 11.8, 'glass'),
                  box('crest', 13, 30.6, 11.3, 19, 31.6, 12.2, 'handle'),
                  box('perfume', 2, 16, 5, 3.6, 18.2, 6.6, 'perf'), box('perfume_cap', 2.4, 18.2, 5.4, 3.2, 18.9, 6.2, 'handle'),
                  box('tray', 27.5, 16, 4, 31, 16.4, 7.5, 'handle')]
        nm = f'dresser_mirror_{fin}' if mirror else f'dresser_{fin}'
        spec(nm, m, c, 15 if mirror else 9)
        LAY[nm] = {'comps': comps, 'parts': parts}

    for fin in CASE:
        dresser(fin, False)
        dresser(fin, True)

    # ------------------------------------------------------------------ wardrobe / armoire: doors open to hanging armour, 2 drawers
    for fin in CASE:
        body, door = FIN[fin]
        m = {'body': body, 'door': door, 'handle': BRASS, 'inside': INSIDE, 'dark': DARK, 'rod': CHROME,
             'hanger': {'c': '#d7b98a', 's': 'wood'}, 'mirror': {'c': '#cfe3ea', 's': 'glass'}}
        c = [box('plinth', 0.5, 0, 1.5, 31.5, 1, 15.5, 'dark'),
             box('side_l', 0, 1, 1.5, 1, 30, 16, 'body'), box('side_r', 31, 1, 1.5, 32, 30, 16, 'body'),
             box('back', 1, 1, 15, 31, 30, 16, 'inside'), box('bottom', 1, 1, 1.5, 31, 2, 15, 'body'),
             box('divider', 1, 11.4, 1.5, 31, 12.2, 15, 'body'), box('top', 0.6, 29.2, 1.5, 31.4, 30, 15, 'body'),
             box('crown', -0.6, 30, 0.4, 32.6, 31, 16.2, 'door'), box('crown2', -0.3, 31, 0.8, 32.3, 31.8, 16, 'body'),
             box('mid_stile', 15.7, 2, 1.0, 16.3, 11.4, 1.5, 'body'),
             box('shelf', 1, 26.6, 2.5, 31, 27.1, 15, 'body'), box('rod', 1, 24.6, 8.1, 31, 25.2, 8.7, 'rod'),
             box('floor', 1, 12.2, 1.5, 31, 12.3, 15, 'inside')]
        for i in range(6):                                  # hangers on the rod
            x = 3.4 + i * 5.04
            c += [box(f'hook{i}', x - 0.15, 24.2, 8.25, x + 0.15, 25.6, 8.55, 'rod'), box(f'hgr{i}', x - 2.2, 23.4, 8.2, x + 2.2, 23.9, 8.6, 'hanger')]
        c += drawer('d0', 1, 15.7, 2.2, 11.2, 1.0, 12, pull='bar')
        c += drawer('d1', 16.3, 31, 2.2, 11.2, 1.0, 12, pull='bar')
        # doors (hinged at the outer edges), raised panels, mirror on the right door
        for side, (x0, x1, hx, sgn) in (('l', (1, 16, 1, 1)), ('r', (16, 31, 31, -1))):
            p = 'door_' + side
            c += [box(f'{p}', x0, 12.3, 0.6, x1, 29.2, 1.4, 'door', p=p),
                  box(f'{p}_pt', x0 + 1.2, 27.2, 0.3, x1 - 1.2, 28.0, 0.6, 'body', p=p), box(f'{p}_pb', x0 + 1.2, 13.4, 0.3, x1 - 1.2, 14.2, 0.6, 'body', p=p),
                  box(f'{p}_pl', x0 + 1.2, 14.2, 0.3, x0 + 2.0, 27.2, 0.6, 'body', p=p), box(f'{p}_pr', x1 - 2.0, 14.2, 0.3, x1 - 1.2, 27.2, 0.6, 'body', p=p)]
            hxp = x1 - 1.6 if side == 'l' else x0 + 1.6
            c += [box(f'{p}_h', hxp - 0.35, 18, -0.4, hxp + 0.35, 22, 0.05, 'handle', p=p),
                  box(f'{p}_ha', hxp - 0.3, 18, 0.05, hxp + 0.3, 18.6, 0.6, 'handle', p=p), box(f'{p}_hb', hxp - 0.3, 21.4, 0.05, hxp + 0.3, 22, 0.6, 'handle', p=p)]
        c.append(box('door_r_mirror', 18.2, 14.4, 0.25, 28.8, 27.0, 0.35, 'mirror', p='door_r'))
        c += [box('hinge_l1', 0.6, 14, 0.4, 1.2, 16, 1.2, 'handle'), box('hinge_l2', 0.6, 25.5, 0.4, 1.2, 27.5, 1.2, 'handle'),
              box('hinge_r1', 30.8, 14, 0.4, 31.4, 16, 1.2, 'handle'), box('hinge_r2', 30.8, 25.5, 0.4, 31.4, 27.5, 1.2, 'handle')]
        spec(f'wardrobe_{fin}', m, c, 16)
        hang = {'rod': [[3.4 + i * 5.04, 23.6, 8.4] for i in range(6)], 'floor': 12.3, 'shelf': 27.1, 'yaw': 60, 'scale': 0.6}
        LAY[f'wardrobe_{fin}'] = {
            'comps': [comp('Hanging Rail', 6, [1, 12.3, -2, 31, 29.2, 15], None, filter='armor', needs='doors', show='hang', hang=hang),
                      comp('Left Drawer', 18, [1, 2, -2, 15.7, 11.4, 4], 'd0'), comp('Right Drawer', 18, [16.3, 2, -2, 31, 11.4, 4], 'd1')],
            'parts': {'d0': slide(10), 'd1': slide(10),
                      'door_l': {'rot': ['y', 100, [1, 0, 1.0]], 'drive': 'toggle'}, 'door_r': {'rot': ['y', -100, [31, 0, 1.0]], 'drive': 'toggle'}},
            'toggle_name': 'doors'}

    # ------------------------------------------------------------------ dressing table (Hollywood mirror) + stool
    for fin, bc, dc in (('white', '#f4f2ee', '#fbfaf7'), ('black', '#262628', '#303034'), ('pink', '#f2b8cf', '#f7c9dc')):
        m = {'body': {'c': bc, 's': 'paint'}, 'door': {'c': dc, 's': 'paint'}, 'handle': BRASS, 'inside': INSIDE, 'dark': DARK,
             'glass': {'c': '#d6e8ee', 's': 'glass'}, 'bulb': BULB_OFF, 'glow': {'c': '#fff3cf', 's': 'glow'},
             'jbox': {'c': '#e98fb6' if fin != 'pink' else '#9b59b6', 's': 'fabric'}, 'lip': {'c': '#c0392b', 's': 'paint'},
             'perf': {'c': '#bfe3ef', 's': 'glass', 'a': 0.75}, 'velvet': {'c': '#5b1a3a', 's': 'fabric'}}
        c = [box('leg_l', 1, 0, 3, 2.4, 12, 4.4, 'body'), box('leg_r', 29.6, 0, 3, 31, 12, 4.4, 'body'),
             box('leg_bl', 1, 0, 11.6, 2.4, 12, 13, 'body'), box('leg_br', 29.6, 0, 11.6, 31, 12, 13, 'body'),
             box('apron_l', 0.8, 8.6, 3.4, 10.4, 12, 13, 'body'), box('apron_r', 21.6, 8.6, 3.4, 31.2, 12, 13, 'body'),
             box('apron_m', 10.4, 10.6, 3.4, 21.6, 12, 13, 'body'),
             box('top', 0, 12, 2.4, 32, 13, 13.6, 'door'), box('top_lip', 0, 11.7, 2.4, 32, 12, 2.8, 'body'),
             # Hollywood mirror: frame + glass + bulbs all round
             box('mframe', 5, 13, 11, 27, 30, 12.6, 'body'), box('mglass', 7, 15, 10.8, 25, 28, 11.0, 'glass'),
             box('mstand', 5.5, 13, 12.6, 26.5, 14.4, 13.4, 'body')]
        bulbs = [(6, 14 + i * 3.4) for i in range(5)] + [(26, 14 + i * 3.4) for i in range(5)] + [(9 + i * 3.5, 29.2) for i in range(5)]
        for i, (bx, by) in enumerate(bulbs):
            c.append(box(f'b{i}', bx - 0.6, by - 0.6, 10.2, bx + 0.6, by + 0.6, 11.0, 'bulb', v='off'))
            c.append(box(f'g{i}', bx - 0.75, by - 0.75, 10.0, bx + 0.75, by + 0.75, 11.0, 'glow', v='on'))
        c += drawer('d0', 1.2, 10.2, 8.8, 11.8, 2.0, 9, pull='knob')
        c += drawer('d1', 21.8, 30.8, 8.8, 11.8, 2.0, 9, pull='knob')
        # jewellery box (lid opens), lipstick, perfume, brush cup
        c += [box('jb', 22, 13, 4.5, 27, 15.2, 8.5, 'jbox'), box('jb_band', 21.9, 14.2, 4.4, 27.1, 14.5, 8.6, 'handle'),
              box('jb_in', 22.4, 15.0, 4.9, 26.6, 15.2, 8.1, 'velvet'),
              box('jb_lid', 22, 15.2, 4.5, 27, 16.4, 8.5, 'jbox', p='lid'), box('jb_clasp', 24.2, 15.0, 4.2, 24.8, 15.8, 4.5, 'handle', p='lid'),
              box('lip_b', 3, 13, 5, 3.8, 14.6, 5.8, 'handle'), box('lip_t', 3.1, 14.6, 5.1, 3.7, 15.4, 5.7, 'lip'),
              box('perf', 5, 13, 6, 6.8, 15.2, 7.8, 'perf'), box('perf_cap', 5.5, 15.2, 6.5, 6.3, 16, 7.3, 'handle'),
              box('cup', 28, 13, 6, 29.8, 15.4, 7.8, 'body'), box('brush1', 28.4, 15.4, 6.6, 28.8, 18, 7.0, 'dark'), box('brush2', 29, 15.4, 6.9, 29.4, 17.4, 7.3, 'velvet')]
        spec(f'dressing_table_{fin}', m, c, 15)
        LAY[f'dressing_table_{fin}'] = {
            'comps': [comp('Left Drawer', 18, [1, 8.5, 0, 10.5, 12, 4], 'd0'), comp('Right Drawer', 18, [21.5, 8.5, 0, 31, 12, 4], 'd1'),
                      comp('Jewellery Box', 5, [21.5, 12.8, 4, 27.5, 17, 9], 'lid')],
            'parts': {'d0': slide(7), 'd1': slide(7), 'lid': {'rot': ['x', 105, [24.5, 15.2, 8.5]], 'drive': 'comp'}},
            'toggle_hit': [4.5, 13.5, 9, 27.5, 31, 13], 'toggle': 'on', 'light': 14}

    for col in list(FAB) + ['white']:
        fc = FAB.get(col, '#f3f1ec')
        m = {'seat': {'c': fc, 's': 'fabric'}, 'seat2': {'c': fc, 's': 'paint'}, 'leg': BRASS, 'btn': {'c': '#ffffff' if col != 'white' else '#d9c48a', 's': 'porcelain'}}
        c = [box('seat_a', 3, 7, 4, 13, 10, 12, 'seat'), box('seat_b', 4, 7, 3, 12, 10, 13, 'seat'),
             box('top_a', 3.5, 10, 4.5, 12.5, 10.8, 11.5, 'seat2'), box('top_b', 4.5, 10, 3.5, 11.5, 10.8, 12.5, 'seat2'),
             box('skirt', 3.2, 6.2, 3.8, 12.8, 7, 12.2, 'seat2'), box('btn', 7.6, 10.8, 7.6, 8.4, 11.1, 8.4, 'btn')]
        for i, (x, z) in enumerate(((5, 5), (11, 5), (5, 11), (11, 11))):
            c.append(box(f'leg{i}', x - 0.5, 0, z - 0.5, x + 0.5, 6.2, z + 0.5, 'leg'))
        c += [box('ring_f', 5, 2.5, 4.8, 11, 3, 5.2, 'leg'), box('ring_b', 5, 2.5, 10.8, 11, 3, 11.2, 'leg')]
        spec(f'vanity_stool_{col}', m, c, 6)
        LAY[f'vanity_stool_{col}'] = {'seat': 0.62}

    # ------------------------------------------------------------------ hope chest (2 wide), storage ottoman, toy chest
    for fin in ('oak', 'walnut', 'cherry', 'shabby'):
        body, door = FIN[fin]
        m = {'body': body, 'door': door, 'handle': BRASS, 'inside': {'c': '#5b1a3a', 's': 'fabric'}, 'dark': DARK, 'cedar': {'c': '#b5653d', 's': 'wood'}}
        c = bun_feet('foot', 2, 30, 5.5, 13, 'body')
        c += [box('base', 0.6, 2, 4.4, 31.4, 3, 14.6, 'door'), box('front', 1, 3, 4.6, 31, 10, 5.4, 'body'),
              box('back', 1, 3, 13.6, 31, 10, 14.4, 'body'), box('left', 1, 3, 5.4, 1.8, 10, 13.6, 'body'), box('right', 30.2, 3, 5.4, 31, 10, 13.6, 'body'),
              box('floor', 1.8, 3, 5.4, 30.2, 3.4, 13.6, 'cedar'), box('lining', 1.8, 3.4, 13.2, 30.2, 9.8, 13.6, 'cedar'),
              box('panel1', 3, 4.5, 4.3, 14.5, 8.6, 4.6, 'door'), box('panel2', 17.5, 4.5, 4.3, 29, 8.6, 4.6, 'door'),
              box('carve1', 4, 5.4, 4.15, 13.5, 7.7, 4.3, 'body'), box('carve2', 18.5, 5.4, 4.15, 28, 7.7, 4.3, 'body'),
              box('lockplate', 15.2, 7.2, 4.2, 16.8, 9.4, 4.6, 'handle'), box('keyhole', 15.8, 7.8, 4.1, 16.2, 8.6, 4.2, 'dark'),
              box('corner_l', 0.8, 3, 4.4, 2, 4.2, 5.6, 'handle'), box('corner_r', 30, 3, 4.4, 31.2, 4.2, 5.6, 'handle'),
              box('grip_l', 0.4, 7, 8.4, 1, 7.6, 10.6, 'handle'), box('grip_r', 31, 7, 8.4, 31.6, 7.6, 10.6, 'handle'),
              box('lid', 0.6, 10, 4.2, 31.4, 11.4, 14.6, 'door', p='lid'), box('lid_mould', 0.9, 11.4, 4.5, 31.1, 11.9, 14.3, 'body', p='lid'),
              box('lid_lip', 0.6, 9.6, 4.0, 31.4, 10, 4.6, 'body', p='lid'), box('lid_clasp', 15.4, 9.0, 3.8, 16.6, 10.2, 4.2, 'handle', p='lid')]
        spec(f'hope_chest_{fin}', m, c, 7)
        LAY[f'hope_chest_{fin}'] = {'comps': [comp('Hope Chest', 36, [0, 0, 0, 32, 12, 16], 'lid')],
                                    'parts': {'lid': {'rot': ['x', 95, [16, 10.2, 14.6]], 'drive': 'comp'}}, 'seat': 0.72, 'sneak_seat': True}

    for col in list(FAB) + ['cream']:
        fc = FAB.get(col, '#efe6d6')
        m = {'fab': {'c': fc, 's': 'fabric'}, 'fab2': {'c': fc, 's': 'paint'}, 'leg': {'c': '#6b4730', 's': 'wood'}, 'btn': BRASS,
             'inside': {'c': '#3c3630', 's': 'fabric'}, 'piping': {'c': '#ffffff' if col not in ('cream', 'gray') else '#c9a24a', 's': 'paint'}}
        c = [box(f'leg{i}', x, 0, z, x + 1.4, 2, z + 1.4, 'leg') for i, (x, z) in enumerate(((1.5, 1.5), (13.1, 1.5), (1.5, 13.1), (13.1, 13.1)))]
        c += [box('front', 1, 2, 1, 15, 9, 1.8, 'fab'), box('back', 1, 2, 14.2, 15, 9, 15, 'fab'), box('left', 1, 2, 1.8, 1.8, 9, 14.2, 'fab'),
              box('right', 14.2, 2, 1.8, 15, 9, 14.2, 'fab'), box('floor', 1.8, 2, 1.8, 14.2, 2.6, 14.2, 'inside'),
              box('pipe', 0.9, 8.8, 0.9, 15.1, 9.1, 15.1, 'piping'),
              box('lid', 0.8, 9.1, 0.8, 15.2, 11, 15.2, 'fab', p='lid'), box('lid_top', 1.4, 11, 1.4, 14.6, 11.6, 14.6, 'fab2', p='lid')]
        for i, (x, z) in enumerate(((5, 5), (11, 5), (8, 8), (5, 11), (11, 11))):
            c.append(box(f'btn{i}', x - 0.35, 11.6, z - 0.35, x + 0.35, 11.8, z + 0.35, 'btn', p='lid'))
        spec(f'storage_ottoman_{col}', m, c, 6)
        LAY[f'storage_ottoman_{col}'] = {'comps': [comp('Ottoman Storage', 18, [0, 0, 0, 16, 12, 16], 'lid')],
                                         'parts': {'lid': {'rot': ['x', 80, [8, 9.2, 15.1]], 'drive': 'comp'}}, 'seat': 0.68, 'sneak_gui': True}

    for col, cols in (('pink', ['#f4a6c8', '#fbd3e3']), ('blue', ['#7fb2e5', '#c7def5']), ('pride', PRIDE)):
        m = {'body': {'c': cols[0], 's': 'paint'}, 'trim': {'c': '#ffffff', 's': 'paint'}, 'rope': {'c': '#c8a46e', 's': 'fabric'},
             'inside': {'c': '#f6e7c8', 's': 'wood'}, 'a': {'c': '#e74c3c', 's': 'paint'}, 'b': {'c': '#3498db', 's': 'paint'},
             'c': {'c': '#2ecc71', 's': 'paint'}, 'star': {'c': '#ffd34a', 's': 'paint'}}
        if col == 'pride':
            for i, cc in enumerate(PRIDE): m[f's{i}'] = {'c': cc, 's': 'paint'}
        c = [box('base', 0.6, 0, 2, 15.4, 1, 14.4, 'trim'),
             box('front', 1, 1, 2.2, 15, 10, 3, 'body'), box('back', 1, 1, 13.4, 15, 10, 14.2, 'body'),
             box('left', 1, 1, 3, 1.8, 10, 13.4, 'body'), box('right', 14.2, 1, 3, 15, 10, 13.4, 'body'),
             box('floor', 1.8, 1, 3, 14.2, 1.4, 13.4, 'inside'),
             box('rope_l', 0.4, 6, 6.5, 1, 6.8, 9.5, 'rope'), box('rope_r', 15, 6, 6.5, 15.6, 6.8, 9.5, 'rope'),
             box('blockA', 2.5, 3, 1.7, 5.5, 6, 2.2, 'a'), box('blockB', 6.5, 4, 1.7, 9.5, 7, 2.2, 'b'), box('blockC', 10.5, 3, 1.7, 13.5, 6, 2.2, 'c'),
             box('star', 7.3, 8, 1.8, 8.7, 9.4, 2.2, 'star')]
        if col == 'pride':
            for i in range(6):
                c.append(box(f'stripe{i}', 1, 1 + i * 1.5, 2.1, 15, 2.5 + i * 1.5, 2.2, f's{i}'))
        c += [box('lid', 0.6, 10, 1.8, 15.4, 11.4, 14.6, 'body', p='lid'), box('lid_t', 1.6, 11.4, 2.8, 14.4, 12.6, 13.6, 'body', p='lid'),
              box('lid_trim', 0.5, 9.8, 1.7, 15.5, 10.2, 14.7, 'trim', p='lid'), box('lid_crown', 3.2, 12.6, 4.4, 12.8, 13.2, 12.0, 'trim', p='lid')]
        spec(f'toy_chest_{col}', m, c, 6)
        LAY[f'toy_chest_{col}'] = {'comps': [comp('Toy Chest', 27, [0, 0, 0, 16, 13, 16], 'lid')],
                                   'parts': {'lid': {'rot': ['x', 100, [8, 10.2, 14.6]], 'drive': 'comp'}}}

    # ------------------------------------------------------------------ bean bags
    for col in list(FAB) + ['pride']:
        m = {'fab': {'c': FAB.get(col, '#e98fb6'), 's': 'fabric'}, 'fab2': {'c': FAB.get(col, '#f5a9b8'), 's': 'paint'}, 'seam': {'c': '#ffffff', 's': 'paint'}}
        if col == 'pride':
            for i, cc in enumerate(PRIDE): m[f's{i}'] = {'c': cc, 's': 'fabric'}
        k = (lambda i: f's{i % 6}') if col == 'pride' else (lambda i: 'fab' if i % 2 == 0 else 'fab2')
        c = [box('base', 1.5, 0, 1.5, 14.5, 3, 14.5, k(0)), box('mid', 1, 2, 2, 15, 6, 14, k(1)), box('mid2', 2, 2, 1, 14, 6, 15, k(2)),
             box('seat_dip', 3, 5.5, 2.5, 13, 6.5, 10, k(3)), box('back', 2, 6, 9.5, 14, 12, 15, k(4), r=['x', -22.5, [8, 6, 12]]),
             box('back_top', 3, 11, 10.5, 13, 13.5, 14.5, k(5), r=['x', -22.5, [8, 6, 12]]),
             box('arm_l', 1, 5, 3, 3.5, 8.5, 12, k(2)), box('arm_r', 12.5, 5, 3, 15, 8.5, 12, k(3)),
             box('seam', 1.4, 2.9, 1.4, 14.6, 3.1, 14.6, 'seam')]
        spec(f'bean_bag_{col}', m, c, 6)
        LAY[f'bean_bag_{col}'] = {'seat': 0.3}

    # ------------------------------------------------------------------ standing full-length mirror (tilts, reflects you)
    for fin, fr in (('oak', {'c': '#b9874f', 's': 'wood'}), ('walnut', {'c': '#5a3b26', 's': 'wood'}), ('gold', {'c': '#d4af5a', 's': 'metal'})):
        m = {'frame': fr, 'glass': {'c': '#cfe3ea', 's': 'glass'}, 'dark': DARK, 'handle': BRASS}
        c = [box('foot_l', 1, 0, 3, 3, 1.2, 13, 'frame'), box('foot_r', 13, 0, 3, 15, 1.2, 13, 'frame'),
             box('post_l', 1.4, 1.2, 7.2, 2.6, 28, 8.8, 'frame'), box('post_r', 13.4, 1.2, 7.2, 14.6, 28, 8.8, 'frame'),
             box('fin_l', 1.3, 28, 7.1, 2.7, 29.2, 8.9, 'handle'), box('fin_r', 13.3, 28, 7.1, 14.7, 29.2, 8.9, 'handle'),
             box('stretcher', 2.6, 3, 7.6, 13.4, 4, 8.4, 'frame'), box('knob_l', 0.6, 17.4, 7.5, 1.4, 18.6, 8.5, 'handle'),
             box('knob_r', 14.6, 17.4, 7.5, 15.4, 18.6, 8.5, 'handle')]
        # the tilting frame (part 'frame', pivots on the side posts at y 18)
        c += [box('fb', 3.4, 4.5, 7.4, 12.6, 5.6, 8.6, 'frame', p='frame'), box('ft', 4.4, 30.2, 7.4, 11.6, 31.3, 8.6, 'frame', p='frame'),
              box('fl', 2.6, 5.6, 7.4, 3.8, 28.4, 8.6, 'frame', p='frame'), box('fr', 12.2, 5.6, 7.4, 13.4, 28.4, 8.6, 'frame', p='frame'),
              box('ftl', 3.4, 28.4, 7.4, 4.8, 30.2, 8.6, 'frame', p='frame'), box('ftr', 11.2, 28.4, 7.4, 12.6, 30.2, 8.6, 'frame', p='frame'),
              box('glass', 3.8, 5.6, 7.7, 12.2, 28.4, 7.9, 'glass', p='frame'), box('glass_t', 4.8, 28.4, 7.7, 11.2, 30.2, 7.9, 'glass', p='frame'),
              box('backing', 3.8, 5.6, 8.3, 12.2, 30.2, 8.5, 'dark', p='frame')]
        spec(f'standing_mirror_{fin}', m, c, 15)
        LAY[f'standing_mirror_{fin}'] = {'parts': {'frame': {'rot': ['x', 1, [8, 18, 8]], 'drive': 'tilt'}},
                                         'mirror': [3.8, 5.6, 12.2, 30.2, 7.65]}

    # ------------------------------------------------------------------ garment rack: shows armour on hangers
    for kind, rail, wood in (('chrome', CHROME, {'c': '#2a2a2c', 's': 'dark'}), ('wood', {'c': '#b9874f', 's': 'wood'}, {'c': '#c9965c', 's': 'wood'})):
        m = {'rail': rail, 'base': wood, 'hanger': {'c': '#d7b98a', 's': 'wood'}, 'dark': DARK, 'wheel': DARK}
        c = [box('up_l', 1, 2, 7.4, 2.2, 28, 8.6, 'rail'), box('up_r', 29.8, 2, 7.4, 31, 28, 8.6, 'rail'),
             box('rod', 1, 27, 7.5, 31, 28, 8.5, 'rail'), box('foot_l', 0.5, 1, 2, 2.7, 2, 14, 'rail'), box('foot_r', 29.3, 1, 2, 31.5, 2, 14, 'rail'),
             box('shelf', 2.2, 3.4, 3, 29.8, 4, 13, 'base'), box('shelf_rail', 2.2, 4, 2.6, 29.8, 4.6, 3.2, 'rail'),
             box('w0', 0.9, 0, 2.2, 2.3, 1, 3.6, 'wheel'), box('w1', 0.9, 0, 12.4, 2.3, 1, 13.8, 'wheel'),
             box('w2', 29.7, 0, 2.2, 31.1, 1, 3.6, 'wheel'), box('w3', 29.7, 0, 12.4, 31.1, 1, 13.8, 'wheel'),
             box('hat_shelf', 1, 30, 4, 31, 30.6, 12, 'base'), box('hat_post_l', 1.2, 28, 7.6, 2, 30, 8.4, 'rail'), box('hat_post_r', 30, 28, 7.6, 30.8, 30, 8.4, 'rail')]
        for i in range(8):
            x = 3.6 + i * 3.54
            c += [box(f'hook{i}', x - 0.15, 26.4, 7.85, x + 0.15, 27.6, 8.15, 'rail'), box(f'hgr{i}', x - 1.9, 25.7, 7.8, x + 1.9, 26.2, 8.2, 'hanger')]
        spec(f'garment_rack_{kind}', m, c, 15)
        LAY[f'garment_rack_{kind}'] = {'comps': [comp('Garment Rack', 8, [0, 0, -2, 32, 32, 16], None, filter='armor', show='hang',
                                                      hang={'rod': [[3.6 + i * 3.54, 25.9, 8.0] for i in range(8)], 'floor': 4.0, 'shelf': 30.6, 'yaw': 35, 'scale': 0.65})]}

    # ------------------------------------------------------------------ filing cabinets (2 and 4 drawers, each labelled)
    for fin, body, front in (('steel', {'c': '#9aa1a8', 's': 'metal'}, {'c': '#aab1b8', 's': 'metal'}),
                             ('oak', {'c': '#b9874f', 's': 'wood'}, {'c': '#c9965c', 's': 'wood'}),
                             ('black', {'c': '#2a2b2e', 's': 'metal'}, {'c': '#34363a', 's': 'metal'})):
        for n in (2, 4):
            h = 14.5 if n == 2 else 30.5
            m = {'body': body, 'door': front, 'handle': CHROME if fin != 'oak' else BRASS, 'inside': INSIDE, 'dark': DARK,
                 'card': {'c': '#fbf8ef', 's': 'paint'}, 'file': {'c': '#e9c46a', 's': 'paint'}}
            c = [box('carcass', 1.5, 0.5, 1.6, 14.5, h, 15.5, 'body'), box('kick', 1.8, 0, 2, 14.2, 0.5, 15, 'dark'),
                 box('top', 1.3, h, 1.4, 14.7, h + 0.5, 15.7, 'body')]
            dh = (h - 1) / n
            comps, parts = [], {}
            for i in range(n):
                y0 = 0.8 + i * dh
                c += drawer(f'd{i}', 1.6, 14.4, y0 + 0.15, y0 + dh - 0.15, 1.0, 13, pull='cup', label=True)
                c += [box(f'd{i}_f1', 3, y0 + 1.2, 3, 3.3, y0 + dh - 1.0, 13.5, 'file', p=f'd{i}'),
                      box(f'd{i}_f2', 5, y0 + 1.2, 3, 5.3, y0 + dh - 1.4, 13.5, 'file', p=f'd{i}'),
                      box(f'd{i}_f3', 7, y0 + 1.2, 3, 7.3, y0 + dh - 0.8, 13.5, 'file', p=f'd{i}')]
                comps.append(comp(['Bottom', 'Lower', 'Upper', 'Top'][i if n == 4 else i * 3] + ' Drawer', 18, [1, y0, -1, 15, y0 + dh, 4], f'd{i}',
                                  label=[8, y0 + dh - 0.15 - (dh - 0.3) * 0.28, 0.75, 3.6]))
                parts[f'd{i}'] = slide(11)
            nm = f'filing_cabinet_{n}_{fin}'
            spec(nm, m, c, 8 if n == 2 else 15)
            LAY[nm] = {'comps': comps, 'parts': parts}

    # ------------------------------------------------------------------ roll-top desk (2 wide, 2 tall)
    for fin in ('oak', 'walnut', 'cherry'):
        body, door = FIN[fin]
        m = {'body': body, 'door': door, 'handle': BRASS, 'inside': INSIDE, 'dark': DARK, 'leather': {'c': '#2f5a3c', 's': 'fabric'},
             'slat': door, 'paper': {'c': '#fbf8ef', 's': 'paint'}}
        c = [box('ped_l', 0, 0.5, 2, 9, 12, 15.5, 'body'), box('ped_r', 23, 0.5, 2, 32, 12, 15.5, 'body'),
             box('kick_l', 0.3, 0, 2.4, 8.7, 0.5, 15.2, 'dark'), box('kick_r', 23.3, 0, 2.4, 31.7, 0.5, 15.2, 'dark'),
             box('modesty', 9, 2, 14.5, 23, 12, 15.5, 'body'), box('top', -0.3, 12, 1.4, 32.3, 13, 15.8, 'door'),
             box('blotter', 9.5, 13, 3, 22.5, 13.15, 10, 'leather'),
             box('pen_drawer', 9.2, 10.2, 2.2, 22.8, 12, 2.6, 'door'), box('pen_k', 15.6, 10.8, 1.6, 16.4, 11.4, 2.2, 'handle'),
             # top housing: sides, back, cubby rack
             box('hs_l', 0, 13, 6, 1.2, 25, 15.8, 'body'), box('hs_r', 30.8, 13, 6, 32, 25, 15.8, 'body'),
             box('hs_back', 1.2, 13, 14.8, 30.8, 25, 15.8, 'body'), box('hs_top', 0, 24, 9, 32, 25.2, 15.8, 'door'),
             box('hs_l_front', 0, 13, 2, 1.2, 15.5, 6, 'body'), box('hs_r_front', 30.8, 13, 2, 32, 15.5, 6, 'body'),
             box('hs_l_arc', 0, 15.5, 3, 1.2, 19.5, 6, 'body'), box('hs_r_arc', 30.8, 15.5, 3, 32, 19.5, 6, 'body'),
             box('hs_l_arc2', 0, 19.5, 4.5, 1.2, 22.5, 9, 'body'), box('hs_r_arc2', 30.8, 19.5, 4.5, 32, 22.5, 9, 'body'),
             box('cub_back', 1.2, 13, 13.8, 30.8, 22.5, 14.8, 'inside'), box('cub_shelf', 1.2, 17.6, 10, 30.8, 18, 14.8, 'body')]
        for i in range(7):
            x = 1.2 + i * 4.93
            c.append(box(f'cub_div{i}', x - 0.2, 13, 10, x + 0.2, 22.5, 14.8, 'body'))
        c += [box('cub_top', 1.2, 22.2, 10, 30.8, 22.6, 14.8, 'body'), box('letters', 2.2, 18, 11, 5.2, 21, 13.5, 'paper')]
        for side, x0 in (('l', 0.5), ('r', 23.5)):
            for i, (y0, y1) in enumerate(((1, 4.6), (4.8, 8.4), (8.6, 11.8))):
                c += drawer(f'{side}{i}', x0, x0 + 8, y0, y1, 1.2, 12, pull='knob')
        # tambour (part): stepped quarter-roll from the desk front up to the housing top
        tb = [box('tb0', 1.2, 13.2, 2.6, 30.8, 16.2, 3.4, 'slat', p='tambour'),
              box('tb1', 1.2, 16.0, 2.4, 30.8, 18.6, 3.2, 'slat', p='tambour', r=['x', 22.5, [16, 16.0, 2.8]]),
              box('tb2', 1.2, 18.2, 3.4, 30.8, 20.6, 4.2, 'slat', p='tambour', r=['x', 45, [16, 18.2, 3.8]]),
              box('tb3', 1.2, 20.3, 5.0, 30.8, 22.4, 5.8, 'slat', p='tambour', r=['x', -22.5, [16, 21.3, 5.4]]),
              box('tb4', 1.2, 23.2, 6.6, 30.8, 24.0, 9.4, 'slat', p='tambour'),
              box('tb_pull_l', 6, 13.6, 2.0, 8, 14.4, 2.6, 'handle', p='tambour'), box('tb_pull_r', 24, 13.6, 2.0, 26, 14.4, 2.6, 'handle', p='tambour'),
              box('tb_lock', 15.4, 13.6, 2.2, 16.6, 14.8, 2.6, 'handle', p='tambour')]
        for i in range(6):   # slat lines on the front roll
            tb.append(box(f'tbl{i}', 1.2, 13.6 + i * 0.5, 2.5, 30.8, 13.7 + i * 0.5, 2.6, 'dark', p='tambour'))
        c += tb
        spec(f'roll_top_desk_{fin}', m, c, 13)
        cubbies = [[3.66 + i * 4.93, 13.2 if r == 0 else 18.1, 12.2] for r in range(2) for i in range(6)]
        comps = [comp('Cubbies', 12, [1.2, 13, 6, 30.8, 23, 15], None, needs='tambour', show='items',
                      spots=[[x, y, z, 0, 0.32] for x, y, z in cubbies]),
                 comp('Writing Surface', 1, [9, 12, 0, 23, 14, 6], None, needs='tambour', show='items', spots=[[16, 13.2, 6.5, 90, 0.55]])]
        parts = {'tambour': {'rot': ['x', 72, [16, 13.2, 13.5]], 'drive': 'toggle'}}
        for side, x0 in (('l', 0.5), ('r', 23.5)):
            for i, (y0, y1) in enumerate(((1, 4.6), (4.8, 8.4), (8.6, 11.8))):
                comps.append(comp(f'{"Left" if side == "l" else "Right"} Drawer {3 - i}', 9, [x0, y0, -1, x0 + 8, y1, 4], f'{side}{i}'))
                parts[f'{side}{i}'] = slide(9)
        LAY[f'roll_top_desk_{fin}'] = {'comps': comps, 'parts': parts, 'toggle_name': 'tambour', 'toggle_hit': [1, 13, -1, 31, 25, 9]}

    # ------------------------------------------------------------------ safe (combination lock)
    for fin, col, col2 in (('gray', '#5d636b', '#6c727a'), ('black', '#232427', '#2d2f33'), ('pink', '#d77aa6', '#e38db4')):
        m = {'body': {'c': col, 's': 'metal'}, 'door': {'c': col2, 's': 'metal'}, 'chrome': CHROME, 'dark': DARK, 'gold': {'c': '#ffd34a', 's': 'metal'},
             'inside': {'c': '#3a3d42', 's': 'paint'}, 'felt': {'c': '#5b1a3a', 's': 'fabric'}, 'ring': {'c': '#e8e8e8', 's': 'porcelain'}, 'cash': {'c': '#7fbf7f', 's': 'paint'}}
        c = [box('foot0', 1.5, 0, 2, 3, 1, 3.5, 'dark'), box('foot1', 13, 0, 2, 14.5, 1, 3.5, 'dark'),
             box('foot2', 1.5, 0, 13, 3, 1, 14.5, 'dark'), box('foot3', 13, 0, 13, 14.5, 1, 14.5, 'dark'),
             box('wall_l', 1, 1, 1.6, 2.4, 15, 15, 'body'), box('wall_r', 13.6, 1, 1.6, 15, 15, 15, 'body'),
             box('wall_b', 2.4, 1, 13.6, 13.6, 15, 15, 'body'), box('floor', 2.4, 1, 1.6, 13.6, 2.4, 13.6, 'body'),
             box('roof', 2.4, 13.6, 1.6, 13.6, 15, 13.6, 'body'), box('bevel_t', 1.4, 15, 2, 14.6, 15.4, 14.6, 'body'),
             box('bevel_l', 0.6, 1.4, 2, 1, 14.6, 14.6, 'body'), box('bevel_r', 15, 1.4, 2, 15.4, 14.6, 14.6, 'body'),
             box('lining', 2.4, 2.4, 13.2, 13.6, 13.6, 13.6, 'felt'), box('shelf', 2.4, 7.6, 3, 13.6, 8.0, 13.6, 'inside'),
             box('bar1', 3.5, 2.4, 6, 7, 3.6, 8, 'gold'), box('bar2', 7.5, 2.4, 6, 11, 3.6, 8, 'gold'), box('bar3', 5.5, 3.6, 6, 9, 4.8, 8, 'gold'),
             box('cash', 4, 8, 6, 9, 9.2, 9, 'cash'), box('cash_band', 6.2, 8, 5.9, 6.8, 9.3, 9.1, 'ring'),
             box('hinge1', 1.6, 3, 0.6, 2.6, 5.5, 1.8, 'chrome'), box('hinge2', 1.6, 10.5, 0.6, 2.6, 13, 1.8, 'chrome')]
        d = 'door'
        c += [box('door', 2.4, 2.2, 0.8, 13.6, 13.8, 1.8, 'door', p=d), box('door_rim', 2.6, 2.4, 0.6, 13.4, 13.6, 0.8, 'body', p=d),
              box('door_in', 2.6, 2.4, 1.8, 13.4, 13.6, 2.4, 'inside', p=d),
              box('dial_ring', 5.6, 8.6, 0.2, 9.4, 12.4, 0.6, 'ring', p=d), box('dial', 6.2, 9.2, -0.4, 8.8, 11.8, 0.2, 'chrome', p=d),
              box('dial_knob', 7.0, 10.0, -0.9, 8.0, 11.0, -0.4, 'dark', p=d), box('dial_mark', 7.35, 12.4, 0.3, 7.65, 12.9, 0.6, 'dark', p=d),
              box('hub', 6.9, 4.4, -0.3, 8.1, 5.6, 0.6, 'chrome', p=d),
              box('spoke_h', 5.0, 4.75, -0.6, 10.0, 5.25, -0.1, 'chrome', p=d), box('spoke_v', 7.25, 2.5, -0.6, 7.75, 7.5, -0.1, 'chrome', p=d),
              box('spoke_d', 5.0, 4.75, -0.65, 10.0, 5.25, -0.15, 'chrome', p=d, r=['z', 45, [7.5, 5, -0.4]]),
              box('ball0', 4.6, 4.6, -0.8, 5.4, 5.4, 0, 'dark', p=d), box('ball1', 9.6, 4.6, -0.8, 10.4, 5.4, 0, 'dark', p=d),
              box('ball2', 7.1, 2.1, -0.8, 7.9, 2.9, 0, 'dark', p=d), box('ball3', 7.1, 7.1, -0.8, 7.9, 7.9, 0, 'dark', p=d),
              box('plate', 10.2, 11.6, 0.5, 12.8, 12.8, 0.8, 'gold', p=d)]
        spec(f'safe_{fin}', m, c, 8)
        LAY[f'safe_{fin}'] = {'comps': [comp('Safe', 27, [0, 0, -2, 16, 16, 16], 'door')],
                              'parts': {'door': {'rot': ['y', 105, [2.4, 0, 1.3]], 'drive': 'comp'}}, 'machine': 'safe'}

    # ------------------------------------------------------------------ rolling tool chest (castors, top tray + 5 drawers)
    for fin, col, col2 in (('red', '#c0392b', '#d24a3c'), ('black', '#232427', '#2e3034'), ('pink', '#e27aa9', '#ec8fb8')):
        m = {'body': {'c': col, 's': 'metal'}, 'door': {'c': col2, 's': 'metal'}, 'handle': CHROME, 'inside': {'c': '#1c1c1e', 's': 'fabric'},
             'dark': DARK, 'rubber': {'c': '#141416', 's': 'dark'}, 'mat': {'c': '#3a3d42', 's': 'fabric'}, 'tool': {'c': '#e74c3c', 's': 'paint'}}
        c = [box('carcass', 1, 2.5, 2.4, 15, 13, 15, 'body'), box('top_box', 1, 13, 2.4, 15, 15, 15, 'body'),
             box('bump_l', 0.4, 2.5, 2, 1, 13, 15.4, 'dark'), box('bump_r', 15, 2.5, 2, 15.6, 13, 15.4, 'dark'),
             box('grip', 15.6, 10, 5, 16.2, 10.6, 12.5, 'handle'), box('grip_a', 15, 10, 5, 15.6, 10.6, 5.6, 'handle'), box('grip_b', 15, 10, 11.9, 15.6, 10.6, 12.5, 'handle'),
             box('tray_in', 1.6, 13.2, 3, 14.4, 13.4, 14.4, 'mat'), box('wrench', 3, 13.4, 5, 9, 13.8, 6, 'handle'), box('screwdriver', 4, 13.4, 9, 11, 13.9, 9.8, 'tool')]
        for i, (x, z) in enumerate(((2.5, 3.8), (13.5, 3.8), (2.5, 13.6), (13.5, 13.6))):    # castors
            c += [box(f'cfork{i}', x - 0.9, 1.6, z - 0.9, x + 0.9, 2.5, z + 0.9, 'handle'), box(f'cwheel{i}', x - 0.5, 0, z - 1.0, x + 0.5, 1.8, z + 1.0, 'rubber')]
        c += [box('lid', 1, 15, 2.4, 15, 16, 15, 'door', p='lid'), box('lid_h', 5, 14.6, 1.8, 11, 15.4, 2.4, 'handle', p='lid')]
        ys = ((2.8, 4.8), (5.0, 6.8), (7.0, 8.8), (9.0, 10.8), (11.0, 12.8))
        comps = [comp('Top Tray', 9, [1, 13, -1, 15, 16.5, 16], 'lid')]
        parts = {'lid': {'rot': ['x', 100, [8, 15, 15]], 'drive': 'comp'}}
        for i, (y0, y1) in enumerate(ys):
            c += drawer(f'd{i}', 1.2, 14.8, y0, y1, 1.6, 12, pull='bar', inner='mat')
            comps.append(comp(f'Drawer {5 - i}', 9, [1, y0, -1, 15, y1, 4], f'd{i}'))
            parts[f'd{i}'] = slide(10)
        spec(f'tool_chest_{fin}', m, c, 8)
        LAY[f'tool_chest_{fin}'] = {'comps': comps, 'parts': parts}

    # ------------------------------------------------------------------ workbench with vise + pegboard (2 wide, 2 tall)
    m = {'top': {'c': '#c08a52', 's': 'wood'}, 'wood': {'c': '#9a6a40', 's': 'wood'}, 'peg': {'c': '#d9b98a', 's': 'tile', 'c2': '#8a6a44'},
         'iron': {'c': '#3d4f5c', 's': 'metal'}, 'steel': STEEL, 'dark': DARK, 'red': {'c': '#c0392b', 's': 'paint'}, 'hook': CHROME,
         'saw': {'c': '#d6dade', 's': 'metal'}}
    c = [box('top', 0, 12.5, 1, 32, 15, 13, 'top'), box('apron', 0.5, 10.5, 1.4, 31.5, 12.5, 12.6, 'wood'),
         box('shelf', 1.2, 3, 2, 30.8, 4, 12, 'wood')]
    c += legs4('leg', 1.6, 30.4, 2.2, 11.8, 12.5, 'wood', 2)
    c += [box('peg_board', 0, 15, 13, 32, 31.5, 14.4, 'peg'), box('peg_frame_t', 0, 31.5, 12.8, 32, 32, 14.6, 'wood'),
          box('peg_post_l', 0, 12.5, 13, 1, 31.5, 15, 'wood'), box('peg_post_r', 31, 12.5, 13, 32, 31.5, 15, 'wood'),
          box('lamp_arm', 26, 31.5, 8, 27, 32, 13, 'iron'), box('lamp', 24.5, 29.5, 6.5, 28.5, 31.5, 9.5, 'iron')]
    pegs = [[3.5 + i * 5, 28.5 - r * 4.6, 12.9] for r in range(3) for i in range(6)][:12]
    for i, (x, y, z) in enumerate(pegs):
        c += [box(f'peg{i}', x - 0.25, y - 0.25, z - 1.2, x + 0.25, y + 0.25, z, 'hook')]
    # the vise on the front-left corner
    c += [box('vise_base', 1.5, 15, 1.5, 7.5, 16, 6, 'iron'), box('vise_body', 2.5, 16, 2, 6.5, 18.6, 5.5, 'iron'),
          box('vise_jaw_b', 2, 18.6, 4.2, 7, 21, 5.4, 'iron'), box('vise_jaw_f', 2, 18.6, 1.4, 7, 21, 2.6, 'iron'),
          box('jaw_plate_b', 2.2, 19, 4.0, 6.8, 20.8, 4.2, 'steel'), box('jaw_plate_f', 2.2, 19, 2.6, 6.8, 20.8, 2.8, 'steel'),
          box('vise_screw', 4.2, 17.4, -1.5, 4.8, 18, 1.4, 'steel'), box('vise_bar', 2.3, 17.4, -1.6, 6.7, 18, -1.0, 'steel'),
          box('vise_ball_l', 1.8, 17.2, -1.8, 2.4, 18.2, -0.8, 'red'), box('vise_ball_r', 6.6, 17.2, -1.8, 7.2, 18.2, -0.8, 'red'),
          box('saw_blade', 18, 15, 3, 26, 15.3, 7, 'saw'), box('saw_handle', 26, 15, 4, 28.5, 15.6, 6.4, 'red')]
    spec('workbench_vise', m, c, 15)
    LAY['workbench_vise'] = {'machine': 'vise',
                             'comps': [comp('Pegboard', 12, [0, 15, 10, 32, 32, 15], None, show='items', spots=[[x, y - 1.6, z - 1.1, 0, 0.42] for x, y, z in pegs]),
                                       comp('Vise', 1, [1, 15, -2, 8, 22, 7], None, show='items', spots=[[4.5, 21.2, 3.4, 0, 0.5]])]}

    # ------------------------------------------------------------------ sewing table (treadle machine)
    m = {'top': {'c': '#7a4a2a', 's': 'wood'}, 'iron': {'c': '#2a2a2c', 's': 'dark'}, 'body': {'c': '#f2f0ea', 's': 'porcelain'},
         'pink': {'c': '#ef7fbf', 's': 'paint'}, 'chrome': CHROME, 'thread': {'c': '#e74c3c', 's': 'fabric'}, 'gold': BRASS,
         'fabric': {'c': '#7fd6ff', 's': 'fabric'}, 'tape': {'c': '#f2c94c', 's': 'paint'}}
    c = [box('top', 0, 12, 2, 16, 13, 14, 'top'), box('drawer_l', 0.5, 9.5, 3, 4, 12, 13, 'top'), box('dk', 1.8, 10.4, 2.6, 2.6, 11.2, 3, 'gold'),
         box('leg_l', 1, 0, 4, 2, 12, 12, 'iron'), box('leg_r', 14, 0, 4, 15, 12, 12, 'iron'),
         box('treadle', 2, 1.5, 4, 14, 2.1, 10, 'iron', r=['x', -22.5, [8, 1.8, 7]]), box('wheel', 13, 3, 6, 13.6, 9, 12, 'iron'),
         box('bar', 2, 3, 7.6, 14, 3.6, 8.4, 'iron'),
         box('m_base', 2.5, 13, 5, 13, 13.8, 11, 'body'), box('m_pillar', 10, 13.8, 6, 12.5, 20, 10, 'body'),
         box('m_arm', 3, 18, 6.5, 12.5, 20.6, 9.5, 'body'), box('m_head', 2.5, 15.5, 6.3, 5, 20.6, 9.7, 'body'),
         box('m_stripe', 3, 19.1, 6.4, 12.5, 19.5, 6.5, 'pink'), box('needle_bar', 3.4, 14, 7.7, 3.8, 15.6, 8.1, 'chrome'),
         box('foot', 3, 13.8, 7, 4.4, 14.1, 8.8, 'chrome'), box('hand_wheel', 12.5, 17, 7, 13.4, 20.4, 9, 'chrome'),
         box('spool_pin', 7.8, 20.6, 7.8, 8.2, 22.5, 8.2, 'chrome'), box('spool', 7.2, 20.8, 7.2, 8.8, 22.2, 8.8, 'thread'),
         box('cloth', 1, 13, 3, 8, 13.2, 12, 'fabric'), box('tape', 13.5, 13, 3, 15.5, 13.6, 5, 'tape')]
    spec('sewing_table', m, c, 8)
    LAY['sewing_table'] = {'machine': 'sewing'}

    # ------------------------------------------------------------------ patio: table + umbrella (v=on open), lounger
    for fin, wood, stripe in (('teak', {'c': '#a86f3c', 's': 'wood'}, '#e98fb6'), ('white', {'c': '#f2f0ea', 's': 'paint'}, '#7fb2e5')):
        m = {'wood': wood, 'glass': {'c': '#d6eef6', 's': 'glass', 'a': 0.6}, 'pole': {'c': '#e6e2da', 's': 'paint'}, 'can': {'c': '#fbfaf6', 's': 'fabric'},
             'can2': {'c': stripe, 's': 'fabric'}, 'chrome': CHROME, 'dark': DARK}
        c = [box('top', 1, 11.5, 1, 15, 12.3, 15, 'wood'), box('top_glass', 2, 12.3, 2, 14, 12.4, 14, 'glass'),
             box('rim_f', 0.6, 11.2, 0.6, 15.4, 12.4, 1.2, 'wood'), box('rim_b', 0.6, 11.2, 14.8, 15.4, 12.4, 15.4, 'wood'),
             box('rim_l', 0.6, 11.2, 1.2, 1.2, 12.4, 14.8, 'wood'), box('rim_r', 14.8, 11.2, 1.2, 15.4, 12.4, 14.8, 'wood'),
             box('pole', 7.5, 0, 7.5, 8.5, 31, 8.5, 'pole'), box('stand', 5, 0, 5, 11, 1, 11, 'dark'), box('crank', 8.5, 16, 7.8, 9.8, 16.6, 8.2, 'chrome')]
        c += legs4('leg', 2, 14, 2, 14, 11.5, 'wood', 1.2)
        c += [box('stretch_x', 2, 3, 7.6, 14, 3.6, 8.4, 'wood'), box('stretch_z', 7.6, 3, 2, 8.4, 3.6, 14, 'wood')]
        # furled umbrella (off) and the open canopy (on)
        c += [box('furl', 6.4, 17, 6.4, 9.6, 29, 9.6, 'can2', v='off'), box('furl_tie', 6.2, 22, 6.2, 9.8, 22.8, 9.8, 'can', v='off'),
              box('finial', 7.2, 31, 7.2, 8.8, 32, 8.8, 'pole')]
        for i, (r, y) in enumerate(((22, 26.0), (18, 27.4), (13, 28.6), (8, 29.6), (3.5, 30.4))):
            c.append(box(f'can{i}', 8 - r, y, 8 - r, 8 + r, y + 1.4, 8 + r, 'can' if i % 2 else 'can2', v='on'))
        c += [box('val_f', -14, 24.6, -14.4, 30, 26.0, -14, 'can', v='on'), box('val_b', -14, 24.6, 30, 30, 26.0, 30.4, 'can', v='on'),
              box('val_l', -14.4, 24.6, -14, -14, 26.0, 30, 'can2', v='on'), box('val_r', 30, 24.6, -14, 30.4, 26.0, 30, 'can2', v='on')]
        spec(f'patio_table_{fin}', m, c, 15)
        LAY[f'patio_table_{fin}'] = {'toggle_hit': [-16, 13, -16, 32, 32, 32], 'toggle': 'on'}

        m = {'wood': wood, 'cush': {'c': '#fbfaf6', 's': 'fabric'}, 'cush2': {'c': stripe, 's': 'fabric'}, 'dark': DARK, 'chrome': CHROME}
        c = legs4('leg', 1.5, 14.5, 1.5, 30.5, 3, 'wood', 1.4)
        c += [box('frame_l', 0.6, 3, 0.6, 1.8, 5, 31.4, 'wood'), box('frame_r', 14.2, 3, 0.6, 15.4, 5, 31.4, 'wood'),
              box('frame_f', 1.8, 3, 0.6, 14.2, 5, 1.8, 'wood'), box('frame_b', 1.8, 3, 30.2, 14.2, 5, 31.4, 'wood')]
        for i in range(8):
            c.append(box(f'slat{i}', 1.8, 4.4, 2.2 + i * 2.6, 14.2, 5, 3.8 + i * 2.6, 'wood'))
        c += [box('wheel_l', 0, 0.5, 29, 0.6, 3, 31.5, 'dark'), box('wheel_r', 15.4, 0.5, 29, 16, 3, 31.5, 'dark'),
              box('cush_seat', 2, 5, 1.6, 14, 7, 21, 'cush'), box('cush_stripe', 2, 7, 6, 14, 7.1, 7.5, 'cush2'), box('cush_stripe2', 2, 7, 13, 14, 7.1, 14.5, 'cush2'),
              box('back', 1.8, 5, 20, 14.2, 6.2, 31.4, 'wood', r=['x', -45, [8, 5, 21]]),
              box('back_cush', 2, 6.2, 20, 14, 8.2, 31, 'cush', r=['x', -45, [8, 5, 21]]),
              box('back_stripe', 2, 8.2, 24, 14, 8.3, 25.5, 'cush2', r=['x', -45, [8, 5, 21]]),
              box('pillow', 3, 13.5, 22.5, 13, 16.5, 25.5, 'cush2', r=['x', -45, [8, 15, 24]]),
              box('arm_l', 0.4, 8.4, 6, 2.2, 9.2, 18, 'wood'), box('arm_r', 13.8, 8.4, 6, 15.6, 9.2, 18, 'wood'),
              box('arm_lp', 0.8, 5, 6.5, 1.8, 8.4, 7.5, 'wood'), box('arm_rp', 14.2, 5, 6.5, 15.2, 8.4, 7.5, 'wood'),
              box('arm_lp2', 0.8, 5, 16.5, 1.8, 8.4, 17.5, 'wood'), box('arm_rp2', 14.2, 5, 16.5, 15.2, 8.4, 17.5, 'wood')]
        spec(f'patio_lounger_{fin}', m, c, 10)
        LAY[f'patio_lounger_{fin}'] = {'seat': 0.5}

    # ------------------------------------------------------------------ BBQ grill (lid opens, coals glow while cooking)
    m = {'body': {'c': '#1e1f22', 's': 'metal'}, 'lid': {'c': '#262a2e', 's': 'metal'}, 'steel': STEEL, 'grate': {'c': '#3a3b3d', 's': 'dark'},
         'coal': {'c': '#3b3634', 's': 'granite', 'c2': '#1a1716', 'c3': '#6a625e'}, 'ember': {'c': '#ff6a2a', 's': 'glow'},
         'wood': {'c': '#9a6a40', 's': 'wood'}, 'dark': DARK, 'red': {'c': '#c0392b', 's': 'paint'}, 'chrome': CHROME, 'rubber': {'c': '#141416', 's': 'dark'}}
    c = [box('cart_l', 3, 0, 4, 4, 9, 12, 'steel'), box('cart_r', 12, 0, 4, 13, 9, 12, 'steel'), box('cart_shelf', 4, 2.5, 4, 12, 3, 12, 'steel'),
         box('wheel_l', 2.2, 0, 9.5, 3, 2.6, 12.1, 'rubber'), box('wheel_r', 13, 0, 9.5, 13.8, 2.6, 12.1, 'rubber'),
         box('bin_f', 3, 9, 3, 13, 13, 3.6, 'body'), box('bin_b', 3, 9, 12.4, 13, 13, 13, 'body'), box('bin_l', 3, 9, 3.6, 3.6, 13, 12.4, 'body'),
         box('bin_r', 12.4, 9, 3.6, 13, 13, 12.4, 'body'), box('bin_floor', 3.6, 9, 3.6, 12.4, 9.5, 12.4, 'body'),
         box('ash', 5, 8, 5, 11, 9, 11, 'steel'), box('knob0', 5, 10, 2.4, 6, 11, 3, 'chrome'), box('knob1', 10, 10, 2.4, 11, 11, 3, 'chrome'),
         box('shelf_l', 0, 11.6, 4.5, 3, 12.2, 11.5, 'wood'), box('shelf_r', 13, 11.6, 4.5, 16, 12.2, 11.5, 'wood'),
         box('shelf_lb', 0.5, 9, 7.5, 3, 11.6, 8.3, 'steel'), box('shelf_rb', 13, 9, 7.5, 15.5, 11.6, 8.3, 'steel'),
         box('spatula', 14.5, 7, 4.2, 15.1, 11.6, 4.6, 'chrome'), box('spatula_h', 14.4, 9, 4.1, 15.2, 11.6, 4.7, 'wood'),
         box('tongs', 0.8, 7, 4.2, 1.4, 11.6, 4.6, 'chrome'), box('sauce', 13.6, 12.2, 9, 14.8, 14.4, 10.2, 'red'),
         box('coals_off', 4, 9.5, 4, 12, 10.6, 12, 'coal', v='off'), box('coals_on', 4, 9.5, 4, 12, 10.6, 12, 'ember', v='on'),
         box('ember_bits', 5, 10.6, 5, 11, 10.9, 11, 'coal', v='on')]
    for i in range(7):
        c.append(box(f'grate{i}', 3.6, 12, 4.2 + i * 1.2, 12.4, 12.4, 4.6 + i * 1.2, 'grate'))
    c += [box('lid', 3, 13, 3, 13, 15, 13, 'lid', p='lid'), box('lid_dome', 3.8, 15, 3.8, 12.2, 16.6, 12.2, 'lid', p='lid'),
          box('lid_dome2', 5, 16.6, 5, 11, 17.4, 11, 'lid', p='lid'), box('vent', 7.2, 17.4, 9, 8.8, 18, 10.6, 'chrome', p='lid'),
          box('thermo', 7.3, 14, 2.6, 8.7, 15.4, 3, 'chrome', p='lid'), box('lid_handle', 5, 14.6, 1.4, 11, 15.4, 2, 'wood', p='lid'),
          box('lid_ha', 5.3, 14.7, 2, 5.9, 15.3, 3, 'chrome', p='lid'), box('lid_hb', 10.1, 14.7, 2, 10.7, 15.3, 3, 'chrome', p='lid')]
    spec('bbq_grill', m, c, 7)
    LAY['bbq_grill'] = {'machine': 'grill', 'parts': {'lid': {'rot': ['x', 95, [8, 13, 13]], 'drive': 'toggle'}}, 'toggle_name': 'lid',
                        'grill_spots': [[5.6, 12.4, 6, 90, 0.28], [10.4, 12.4, 6, 90, 0.28], [5.6, 12.4, 10, 90, 0.28], [10.4, 12.4, 10, 90, 0.28]],
                        'light': 6}

    # ------------------------------------------------------------------ wall sconces + pendant lamps
    lights = {}
    # brass twin-candle sconce
    m = {'brass': BRASS, 'candle': {'c': '#f6f1e4', 's': 'porcelain'}, 'flame_off': BULB_OFF, 'glow': GLOW, 'plate': {'c': '#a8853a', 's': 'metal'}}
    c = [box('plate', 6, 4, 15, 10, 12, 16, 'plate'), box('plate_b', 6.5, 4.5, 14.6, 9.5, 11.5, 15, 'brass'),
         box('arm_c', 7.5, 6.5, 11, 8.5, 7.5, 14.6, 'brass'), box('arm_x', 3, 6.5, 10.5, 13, 7.5, 11.5, 'brass')]
    for i, x in enumerate((3.5, 12.5)):
        c += [box(f'up{i}', x - 0.5, 7.5, 10.5, x + 0.5, 9, 11.5, 'brass'), box(f'cup{i}', x - 1.2, 9, 9.8, x + 1.2, 9.8, 12.2, 'brass'),
              box(f'candle{i}', x - 0.7, 9.8, 10.3, x + 0.7, 13.5, 11.7, 'candle'),
              box(f'fo{i}', x - 0.25, 13.5, 10.75, x + 0.25, 14.4, 11.25, 'flame_off', v='off'),
              box(f'fl{i}', x - 0.4, 13.5, 10.6, x + 0.4, 15, 11.4, 'glow', v='on')]
    lights['wall_sconce_brass'] = (m, c)
    # black industrial cage lantern
    m = {'iron': {'c': '#2a2a2c', 's': 'dark'}, 'glass': {'c': '#e8d9a8', 's': 'glass', 'a': 0.5}, 'bulb': BULB_OFF, 'glow': GLOW}
    c = [box('plate', 6.5, 5, 15, 9.5, 11, 16, 'iron'), box('arm', 7.5, 9, 8, 8.5, 10, 15, 'iron'), box('cap', 5.5, 10, 5.5, 10.5, 11, 10.5, 'iron'),
         box('glass', 6, 4, 6, 10, 10, 10, 'glass'), box('base', 5.5, 3, 5.5, 10.5, 4, 10.5, 'iron'),
         box('bulb', 7.2, 5, 7.2, 8.8, 8.5, 8.8, 'bulb', v='off'), box('bulb_on', 7.1, 4.9, 7.1, 8.9, 8.6, 8.9, 'glow', v='on')]
    for i, (x, z) in enumerate(((5.6, 5.6), (10.4, 5.6), (5.6, 10.4), (10.4, 10.4))):
        c.append(box(f'cage{i}', x - 0.25, 4, z - 0.25, x + 0.25, 10, z + 0.25, 'iron'))
    c += [box('cage_m', 5.6, 6.8, 5.5, 10.4, 7.2, 10.5, 'iron')]
    lights['wall_sconce_black'] = (m, c)
    # crystal sconce
    m = {'chrome': CHROME, 'crystal': {'c': '#e9f6fb', 's': 'glass', 'a': 0.6}, 'bulb': BULB_OFF, 'glow': {'c': '#fff6dc', 's': 'glow'}}
    c = [box('plate', 6, 3, 15, 10, 13, 16, 'chrome'), box('arm', 7.5, 7.5, 10, 8.5, 8.5, 15, 'chrome'), box('bobeche', 5, 8.5, 7.5, 11, 9.2, 13.5, 'chrome'),
         box('shade', 5.5, 9.2, 8, 10.5, 13.5, 13, 'crystal'), box('bulb', 7.2, 9.4, 9.7, 8.8, 12, 11.3, 'bulb', v='off'),
         box('bulb_on', 6.6, 9.3, 9.1, 9.4, 12.6, 11.9, 'glow', v='on')]
    for i, (x, z, h) in enumerate(((5.4, 8, 6), (10.6, 8, 5.5), (8, 7.6, 5), (5.4, 13, 6.4), (10.6, 13, 5.8))):
        c.append(box(f'drop{i}', x - 0.4, h, z - 0.4, x + 0.4, 8.5, z + 0.4, 'crystal'))
    lights['wall_sconce_crystal'] = (m, c)
    # pendants (hang from the ceiling block above)
    m = {'iron': {'c': '#232427', 's': 'metal'}, 'cord': DARK, 'inside': {'c': '#f2f2ef', 's': 'paint'}, 'bulb': BULB_OFF, 'glow': GLOW, 'brass': BRASS}
    c = [box('canopy', 6, 15.4, 6, 10, 16, 10, 'iron'), box('cord', 7.8, 8, 7.8, 8.2, 15.4, 8.2, 'cord'), box('cap', 7, 7.5, 7, 9, 8.5, 9, 'brass'),
         box('dome', 5, 6, 5, 11, 7.5, 11, 'iron'), box('dome2', 3.5, 4.5, 3.5, 12.5, 6, 12.5, 'iron'), box('rim', 2.5, 3.5, 2.5, 13.5, 4.5, 13.5, 'iron'),
         box('lining', 3.6, 4.4, 3.6, 12.4, 4.5, 12.4, 'inside'),
         box('bulb', 7, 2.5, 7, 9, 5, 9, 'bulb', v='off'), box('bulb_on', 6.8, 2.3, 6.8, 9.2, 5.2, 9.2, 'glow', v='on'),
         box('lining_on', 3.6, 4.35, 3.6, 12.4, 4.45, 12.4, 'glow', v='on')]
    lights['pendant_industrial'] = (m, c)
    m = {'brass': BRASS, 'cord': {'c': '#c9a24a', 's': 'metal'}, 'glass': {'c': '#f4e6c4', 's': 'glass', 'a': 0.5}, 'bulb': BULB_OFF, 'glow': GLOW}
    c = [box('canopy', 6.5, 15.4, 6.5, 9.5, 16, 9.5, 'brass'), box('cord', 7.8, 10.5, 7.8, 8.2, 15.4, 8.2, 'cord'), box('cap', 6.8, 9.8, 6.8, 9.2, 10.6, 9.2, 'brass'),
         box('globe_a', 4.5, 4, 5.5, 11.5, 9.8, 10.5, 'glass'), box('globe_b', 5.5, 4, 4.5, 10.5, 9.8, 11.5, 'glass'), box('globe_c', 5.5, 3, 5.5, 10.5, 10.4, 10.5, 'glass'),
         box('fil', 7.5, 5, 7.5, 8.5, 8.5, 8.5, 'bulb', v='off'), box('fil_on', 7.2, 4.8, 7.2, 8.8, 8.8, 8.8, 'glow', v='on')]
    lights['pendant_globe'] = (m, c)
    m = {'rattan': {'c': '#c8a46e', 's': 'wood'}, 'rattan2': {'c': '#b08a54', 's': 'fabric'}, 'cord': {'c': '#f2f0ea', 's': 'fabric'}, 'bulb': BULB_OFF, 'glow': GLOW}
    c = [box('canopy', 6.5, 15.4, 6.5, 9.5, 16, 9.5, 'rattan2'), box('cord', 7.8, 9, 7.8, 8.2, 15.4, 8.2, 'cord'),
         box('top', 5.5, 8, 5.5, 10.5, 9, 10.5, 'rattan'), box('mid', 3.5, 5, 3.5, 12.5, 8, 12.5, 'rattan2'), box('mid2', 3, 4, 4, 13, 7, 12, 'rattan'),
         box('mid3', 4, 4, 3, 12, 7, 13, 'rattan'), box('bot', 4.5, 2, 4.5, 11.5, 4, 11.5, 'rattan2'),
         box('bulb', 7, 3, 7, 9, 6, 9, 'bulb', v='off'), box('bulb_on', 6.8, 1.9, 6.8, 9.2, 2.05, 9.2, 'glow', v='on')]
    lights['pendant_rattan'] = (m, c)
    for nm, (m, c) in lights.items():
        spec(nm, m, c, 8)
        LAY[nm] = {'toggle_hit': [-1, -1, -1, 17, 17, 17], 'toggle': 'on', 'light': 15, 'redstone': True}

    # write the use-layout (cd_home.py ships it as assets/pridefurniture/home.json)
    with open(LAYOUT_OUT, 'w') as fh:
        json.dump(LAY, fh, indent=0, sort_keys=True)
    return LAY
