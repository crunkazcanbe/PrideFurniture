#!/usr/bin/env python3
"""Pride Furniture batch 3 (2026-12-03): "Decocraft-style" deco that WORKS — blinds/curtains, fans, dimmable lights,
radios, retro screens, small kitchen machines, plushies, store/medical/gym/garden/holiday pieces.
Ideas list: ~/mc-mods/research/decocraft-inspired-wishlist.md. Every model below is our own cube design.

Rides on batch2a: spec() / piece() / B / SPECS / RECIPES / CATEGORY / TIPS / PARTS / ITEMS, so gen_assets.py and
specs.py pick everything up by importing this module before they read batch2a. Own blockstates: after(A, w).

State bits a piece can use: ON (+4 meta) and DIM (+8 meta).
  BLIND: ON = raised, DIM = slats tilted open.   FAN: ON = spinning, DIM = its light.   GROWPOT: stage = ON + 2*DIM.
  LIGHT / RADIO / XTREE / anything with LIT materials: ON draws the <id>_lit overlay (glowing copies of the bulb cubes)."""
import math
import batch2a as b2
from batch2a import C, M, spec, piece, st, flat, hang, secs, F8, FNAME, BRASS, GOLD, CHROME, IRON, DARK, GLASS, PRIDE

KINDS = ['BLIND', 'FAN', 'LIGHT', 'RADIO', 'DISPENSER', 'VENDOR', 'MAILBOX', 'PLUSH', 'BOUNCE', 'GYM', 'BAG', 'GROWPOT',
         'XTREE', 'PRESENT', 'HEAL', 'BOARD', 'DIGICLOCK', 'REGISTER',
         'FRYER', 'POPCORN', 'JUICER', 'ICEMAKER', 'WAFFLE', 'SLOWCOOKER', 'MIXER']
STATES = {}       # id -> 'blind' | 'roller' | 'curtain' | 'fan' | 'lit' | 'grow' | 'mail'
LIT = {}          # id -> {bulb material: lit colour}
OURS = []         # every block id of this batch (for the test house / screenshots)
CAT = {}


def mats_ok(m):
    assert len(m) <= 16, m.keys()
    return m


def add(bid, name, kind, flags, cat, recipe, mats, cubes, slots=0, spots=(), lit=None, state=None, camH=8):
    """one block: model spec + table row (through batch2a.piece) + optional lit overlay"""
    spec(bid, mats_ok(mats), cubes, camH)
    piece(bid, name, kind, flags, cat, recipe, spots, secs(len(spots), (slots, '', None)) if slots else ())
    OURS.append(bid)
    if lit:
        LIT[bid] = lit
        litmats = {k: M(v, 'glow') for k, v in lit.items()}
        g = []
        for c in cubes:
            if c['m'] in lit:
                d = dict(c, f=[v - 0.06 for v in c['f']], t=[v + 0.06 for v in c['t']])
                g.append(d)
        spec(bid + '_lit', litmats, g, camH)
        STATES.setdefault(bid, 'lit')
    if state: STATES[bid] = state


def part(name, mats, cubes):
    spec(name, mats_ok(mats), cubes, 8)
    b2.PARTS.append(name)


def cyl(n, cx, cz, r, y0, y1, m, axis='y', cy=None):
    """a round-ish post: a square plus the same square turned 45°"""
    if axis == 'y':
        return [C(n, [cx - r, y0, cz - r], [cx + r, y1, cz + r], m),
                C(n + '_45', [cx - r, y0, cz - r], [cx + r, y1, cz + r], m, r=['y', 45, [cx, (y0 + y1) / 2, cz]])]
    # along z (y0..y1 are the z range here), centred on (cx, cy)
    return [C(n, [cx - r, cy - r, y0], [cx + r, cy + r, y1], m),
            C(n + '_45', [cx - r, cy - r, y0], [cx + r, cy + r, y1], m, r=['z', 45, [cx, cy, (y0 + y1) / 2]])]


def I(item, data=None):
    return dict({'item': item}, **({'data': data} if data is not None else {}))


def rec(pattern, extra=None, count=1):
    return ('shaped', pattern, count, extra or {})


def shapeless(items, count=1):
    return ('shapeless', items, count)


WHITE, CREAM = M('#f1f0ea'), M('#efe6d2')
STEEL = M('#c9ced4', 'metal')
RUBBER = M('#26262a', 'dark')
WOODL, WOODD = M('#c29a63', 'wood'), M('#6b4730', 'wood')
POT = M('#b8643c', 'paint')
SOIL = M('#4a3322', 'granite', c2='#2e1f14', c3='#6b5038')
LEAF, LEAF2 = M('#3f8a3a', 'fabric'), M('#57a64a', 'fabric')
WATER = M('#4f9fe0', 'glass', a=0.6)
STONE = M('#9c9a94', 'granite', c2='#77756f', c3='#b9b7b0')
PINK = M('#ef7fbf')
WARM = '#ffe6a6'

# ================================================================== window treatments (her must-have)
BL_REC = {'white': ['TTT', 'WWW', 'WWW'], 'oak': ['TTT', 'PPP', 'PPP'], 'walnut': ['TTT', 'PPP', 'PPP']}
# stacked blinds join: COUNTER (unused by blinds) carries the role from getActualState:
# none = alone, granite = bottom piece (blind above), marble = top piece (blind below), butcher = middle
ROLES = {'': (True, True), '_b': (False, True), '_t': (True, False), '_m': (False, False)}   # role -> (has head, has bottom)


def blind_set(bid, mats, head, body, bottom, cords, up, up_body=None):
    """writes <bid><role> (lowered) for every role + <bid>_up (raised, drawn by alone/top pieces) [+ <bid>_up_m]"""
    for role, (h, b) in ROLES.items():
        cubes = (head + cords if h else []) + body + (bottom if b else [])
        if role == '': continue
        spec(bid + role, mats, cubes, 8)
    spec(bid + '_up', mats, up, 8)
    if up_body is not None: spec(bid + '_up_m', mats, up_body, 8)
    return head + cords + body + bottom


def blinds():
    for f, nm, slat in (('white', 'White Vinyl', M('#f4f3ee')), ('oak', 'Oak', M('#c9965c', 'wood')), ('walnut', 'Walnut', M('#6b4730', 'wood'))):
        mats = {'slat': slat, 'rail': M('#e9e8e2') if f == 'white' else F8[f][0], 'cord': M('#d9d4c4', 'fabric'),
                'wand': M('#dcdcd6'), 'bracket': M('#bfbfba', 'metal')}
        head = [C('head', [0, 14.6, 12.6], [16, 16, 15.6], 'rail'), C('brk_l', [0.4, 14.4, 15.2], [1.4, 16, 16], 'bracket'),
                C('brk_r', [14.6, 14.4, 15.2], [15.6, 16, 16], 'bracket')]
        cords = [C('cord', [1.5, 4, 14.4], [1.7, 14.6, 14.6], 'cord'), C('tassel', [1.3, 3.2, 14.2], [1.9, 4, 14.8], 'rail'),
                 C('wand', [14.4, 6, 12.0], [14.8, 14.6, 12.4], 'wand')]
        ladders = [C('lad_l', [3.4, 0, 13.9], [3.6, 16, 14.3], 'cord'), C('lad_r', [12.4, 0, 13.9], [12.6, 16, 14.3], 'cord')]
        bottom = [C('bottom', [0, 0.2, 13.2], [16, 0.8, 15.0], 'rail')]
        closed, tilt = list(ladders), list(ladders)
        for i in range(16):          # slats cover the whole block height, so stacked pieces close without a gap
            y = i * 1.0
            closed.append(C(f's{i}', [0, y, 13.9], [16, min(16, y + 1.1), 14.3], 'slat'))      # flat wall of slats
            tilt.append(C(f's{i}', [0, y + 0.4, 13.2], [16, y + 0.65, 15.0], 'slat'))         # level slats, gaps between
        up = head + [C(f'stack{i}', [0, 12.4 + i * 0.36, 13.2], [16, 12.7 + i * 0.36, 15.0], 'slat') for i in range(6)] + \
            [C('bottom', [0, 11.8, 13.2], [16, 12.4, 15.0], 'rail'), C('cord', [1.5, 2, 14.4], [1.7, 14.6, 14.6], 'cord'),
             C('tassel', [1.3, 1.2, 14.2], [1.9, 2, 14.8], 'rail'), C('wand', [14.4, 6, 12.0], [14.8, 14.6, 12.4], 'wand')]
        bid = f'blinds_{f}'
        full = blind_set(bid, mats, head, closed, bottom, cords, up)
        add(bid, f'{nm} Venetian Blinds', 'BLIND', 'n', 'Windows', rec(BL_REC[f], {'W': I('minecraft:wool', 0)} if f == 'white' else {}, 2),
            mats, full, state='blind')
        spec(bid + '_tilt', mats, blind_set(bid + '_tilt', mats, head, tilt, bottom, cords, up), 8)
    for f, nm, col, wool in (('cream', 'Cream', '#efe4cc', 0), ('navy', 'Navy', '#2f3f5e', 11), ('pink', 'Pink', '#ef9cc4', 6)):
        mats = {'cloth': M(col, 'fabric'), 'tube': M('#e7e6e0'), 'bar': M('#d0d0cb', 'metal'), 'chain': M('#b9b9b4', 'metal')}
        head = [C('tube', [0, 14.2, 13.2], [16, 15.6, 14.6], 'tube'), C('cap_l', [0, 14, 13], [0.6, 15.8, 16], 'bar'),
                C('cap_r', [15.4, 14, 13], [16, 15.8, 16], 'bar')]
        cords = [C('chain', [15.0, 3, 13.4], [15.2, 14.2, 13.6], 'chain')]
        body = [C('cloth', [0.4, 0, 14.1], [15.6, 16, 14.4], 'cloth')]
        bottom = [C('bar', [0.2, 0.4, 13.8], [15.8, 1.1, 14.7], 'bar'), C('pull', [7.6, -0.6, 14.0], [8.4, 0.4, 14.5], 'bar')]
        up = head + [C('roll', [0.3, 13.6, 13.0], [15.7, 15.8, 14.9], 'cloth'), C('bar', [0.2, 13.0, 13.6], [15.8, 13.7, 14.6], 'bar'),
                     C('chain', [15.0, 3, 13.4], [15.2, 14.2, 13.6], 'chain')]
        bid = f'roller_blind_{f}'
        full = blind_set(bid, mats, head, [C('cloth', [0.4, 1.0, 14.1], [15.6, 14.4, 14.4], 'cloth')], bottom, cords, up)
        for role in ('_b', '_m'):    # lower pieces: cloth runs the full height of the block
            h, b = ROLES[role]
            spec(bid + role, mats, body + (bottom if b else []), 8)
        add(bid, f'{nm} Roller Blind', 'BLIND', 'n', 'Windows', rec(['TTT', 'WWW', 'WWW'], {'W': I('minecraft:wool', wool)}, 2),
            mats, full, state='roller')
    for f, nm, col, wool in (('pink', 'Pink', ('#e98bb8', '#d9709f'), 6), ('sage', 'Sage', ('#9fb39a', '#8aa085'), 13),
                             ('navy', 'Navy', ('#34456a', '#273452'), 11), ('gray', 'Gray', ('#9a9da3', '#83868c'), 7)):
        mats = {'cloth': M(col[0], 'fabric'), 'fold': M(col[1], 'fabric'), 'rod': BRASS, 'tie': M('#f3e3b0', 'fabric')}
        rod = [C('rod', [-0.5, 15.0, 12.2], [16.5, 15.6, 12.8], 'rod'), C('fin_l', [-1.0, 14.8, 12.0], [0, 15.8, 13.0], 'rod'),
               C('fin_r', [16, 14.8, 12.0], [17, 15.8, 13.0], 'rod'), C('brk_l', [0.6, 15.0, 12.8], [1.2, 15.6, 16], 'rod'),
               C('brk_r', [14.8, 15.0, 12.8], [15.4, 15.6, 16], 'rod')]
        closed = []
        for i in range(8):           # pleats: alternating depth strips, full width
            x = i * 2
            closed.append(C(f'p{i}', [x, 0, 12.4 if i % 2 else 13.0], [x + 2, 16, 13.0 if i % 2 else 13.6], 'cloth' if i % 2 else 'fold'))
        opened = []
        for side, x0 in (('l', 0), ('r', 12.5)):
            for i in range(3):
                x = x0 + i * 1.2
                opened.append(C(f'{side}{i}', [x, 0, 12.2 + (i % 2) * 0.4], [x + 1.3, 16, 13.6 - (i % 2) * 0.3], 'cloth' if i % 2 else 'fold'))
        ties = [C(f'tie_{side}', [x0 - 0.2, 5.5, 11.9], [x0 + 3.8, 6.3, 13.9], 'tie') for side, x0 in (('l', 0), ('r', 12.5))]
        bid = f'curtains_{f}'
        for role, (h, b) in ROLES.items():
            if role: spec(bid + role, mats, (rod if h else []) + closed, 8)
        spec(bid + '_up', mats, rod + opened + ties, 8)
        spec(bid + '_up_m', mats, opened, 8)
        add(bid, f'{nm} Curtains', 'BLIND', 'n', 'Windows', rec(['N N', 'W W', 'W W'], {'W': I('minecraft:wool', wool)}, 2),
            mats, rod + closed, state='curtain')


# ================================================================== fans (blades are parts the renderer spins)
def fans():
    for f, nm, body, blade in (('white', 'White', WHITE, M('#f6f5f1')), ('oak', 'Oak', BRASS, M('#b9874f', 'wood'))):
        mats = {'body': body, 'rod': body, 'bulb': M('#efe7d2', 'glass'), 'trim': BRASS}
        c = [C('canopy', [5.5, 15, 5.5], [10.5, 16, 10.5], 'body'), C('rod', [7.5, 12, 7.5], [8.5, 15, 8.5], 'rod')]
        c += cyl('motor', 8, 8, 2.6, 10.2, 12.2, 'body') + [C('ring', [5.6, 10.0, 5.6], [10.4, 10.3, 10.4], 'trim')]
        c += cyl('bowl', 8, 8, 1.9, 8.4, 10.0, 'bulb') + [C('finial', [7.6, 7.8, 7.6], [8.4, 8.4, 8.4], 'trim')]
        add(f'ceiling_fan_{f}', f'{nm} Ceiling Fan', 'FAN', 'n', 'Fans & Lights', rec([' I ', 'PLP', ' R '], {}), mats, c,
            lit={'bulb': WARM}, state='fan')
        pm = {'blade': blade, 'iron': body}
        pc = []
        for k in range(4):
            a = k * 90
            # every blade built pointing +x, then the 4 copies are turned by 0/90/180/270 (y rotation via swapped axes)
            if k == 0: pc += [C('b0', [10.5, 11.0, 6.6], [21.5, 11.35, 9.4], 'blade'), C('i0', [9.5, 11.1, 7.5], [11.5, 11.5, 8.5], 'iron')]
            if k == 1: pc += [C('b1', [6.6, 11.0, 10.5], [9.4, 11.35, 21.5], 'blade'), C('i1', [7.5, 11.1, 9.5], [8.5, 11.5, 11.5], 'iron')]
            if k == 2: pc += [C('b2', [-5.5, 11.0, 6.6], [5.5, 11.35, 9.4], 'blade'), C('i2', [4.5, 11.1, 7.5], [6.5, 11.5, 8.5], 'iron')]
            if k == 3: pc += [C('b3', [6.6, 11.0, -5.5], [9.4, 11.35, 5.5], 'blade'), C('i3', [7.5, 11.1, 4.5], [8.5, 11.5, 6.5], 'iron')]
        part(f'ceiling_fan_{f}_blades', pm, pc)
    # desk fan (blows forward, toward the side facing you when placed)
    mats = {'body': M('#9fd3c7'), 'cage': CHROME, 'hub': M('#e9f5f1'), 'btn': M('#e46a8c')}
    c = cyl('base', 8, 9, 3.2, 0, 1.0, 'body') + [C('stem', [7.4, 1, 8.4], [8.6, 7, 9.6], 'body'), C('btn', [6.0, 0.9, 6.4], [7.0, 1.3, 7.2], 'btn'),
                                                 C('motor', [6.5, 6.6, 9.0], [9.5, 9.6, 12.0], 'body')]
    for k, (dx, dy) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        if dx == 0: c.append(C(f'rim{k}', [4.5, 8.1 + dy * 3.5 - 0.2, 6.0], [11.5, 8.1 + dy * 3.5 + 0.2, 8.8], 'cage'))
        else: c.append(C(f'rim{k}', [8 + dx * 3.5 - 0.2, 4.6, 6.0], [8 + dx * 3.5 + 0.2, 11.6, 8.8], 'cage'))
    c += [C('grill_v', [7.9, 4.6, 6.0], [8.1, 11.6, 6.2], 'cage'), C('grill_h', [4.5, 8.0, 6.0], [11.5, 8.2, 6.2], 'cage'),
          C('hubc', [7.3, 7.4, 5.8], [8.7, 8.8, 6.1], 'hub')]
    add('desk_fan', 'Mint Desk Fan', 'FAN', '', 'Fans & Lights', rec([' I ', 'IRI', ' I '], {}), mats, c, state='fan')
    part('desk_fan_blades', {'blade': M('#e9f5f1', 'glass', a=0.85)},
         [C('b0', [7.4, 8.4, 7.2], [8.6, 11.3, 7.5], 'blade', r=['z', 22.5, [8, 8.1, 7.35]]),
          C('b1', [7.4, 4.9, 7.2], [8.6, 7.8, 7.5], 'blade', r=['z', 22.5, [8, 8.1, 7.35]]),
          C('b2', [4.8, 7.5, 7.2], [7.7, 8.7, 7.5], 'blade', r=['z', 22.5, [8, 8.1, 7.35]]),
          C('b3', [8.3, 7.5, 7.2], [11.2, 8.7, 7.5], 'blade', r=['z', 22.5, [8, 8.1, 7.35]])])
    mats = {'frame': M('#e8e8e4'), 'grill': M('#bdbdb8', 'metal'), 'knob': M('#5d8ec7'), 'foot': RUBBER}
    c = [C('top', [1, 14.4, 5.5], [15, 15.4, 10.5], 'frame'), C('bot', [1, 0.6, 5.5], [15, 1.6, 10.5], 'frame'),
         C('l', [1, 1.6, 5.5], [2, 14.4, 10.5], 'frame'), C('r', [14, 1.6, 5.5], [15, 14.4, 10.5], 'frame'),
         C('foot_l', [2, 0, 5], [5, 0.6, 11], 'foot'), C('foot_r', [11, 0, 5], [14, 0.6, 11], 'foot'),
         C('handle', [6, 15.4, 7.4], [10, 16, 8.6], 'frame'), C('knob', [12.4, 14.9, 6.6], [13.4, 15.9, 7.6], 'knob')]
    for i in range(6):
        y = 2.6 + i * 2.1
        c.append(C(f'gf{i}', [2, y, 5.6], [14, y + 0.25, 5.9], 'grill'))
        c.append(C(f'gb{i}', [2, y, 10.1], [14, y + 0.25, 10.4], 'grill'))
    add('box_fan', 'Box Fan', 'FAN', '', 'Fans & Lights', rec(['III', 'IRI', 'III'], {}), mats, c, state='fan')
    part('box_fan_blades', {'blade': M('#7fb2e0', 'paint')},
         [C('b0', [7.2, 8.6, 7.9], [8.8, 13.6, 8.2], 'blade', r=['z', 22.5, [8, 8, 8]]),
          C('b1', [7.2, 2.4, 7.9], [8.8, 7.4, 8.2], 'blade', r=['z', 22.5, [8, 8, 8]]),
          C('b2', [2.4, 7.2, 7.9], [7.4, 8.8, 8.2], 'blade', r=['z', 22.5, [8, 8, 8]]),
          C('b3', [8.6, 7.2, 7.9], [13.6, 8.8, 8.2], 'blade', r=['z', 22.5, [8, 8, 8]]),
          C('hub', [7, 7, 7.7], [9, 9, 8.4], 'blade')])
    # baby mobile: hangs from the ceiling, spins slowly, music-box lullaby
    add('baby_mobile', 'Baby Mobile', 'FAN', 'n', 'Kids & Toys', rec([' T ', 'WTW', 'N N'], {'W': I('minecraft:wool', 6)}),
        {'rod': WHITE, 'hook': BRASS}, [C('hook', [7.4, 15.4, 7.4], [8.6, 16, 8.6], 'hook'), C('rod', [7.8, 11.5, 7.8], [8.2, 15.4, 8.2], 'rod')], state='fan')
    pm = {'arm': WHITE, 'string': M('#e9e4d6', 'fabric'), 'star': M('#ffd95a'), 'moon': M('#f1e9c8'), 'cloud': M('#d8ecff'), 'heart': PINK}
    pc = [C('arm_x', [2, 11.2, 7.7], [14, 11.6, 8.3], 'arm'), C('arm_z', [7.7, 11.2, 2], [8.3, 11.6, 14], 'arm')]
    for k, (x, z, m) in enumerate(((2.5, 8, 'star'), (13.5, 8, 'moon'), (8, 2.5, 'cloud'), (8, 13.5, 'heart'))):
        pc += [C(f's{k}', [x - 0.1, 7.6, z - 0.1], [x + 0.1, 11.2, z + 0.1], 'string'), C(f't{k}', [x - 1.2, 5.4, z - 0.5], [x + 1.2, 7.6, z + 0.5], m)]
    part('baby_mobile_spin', pm, pc)


# ================================================================== lights (all dimmable + redstone)
def lights():
    mats = {'plate': WHITE, 'bulb': M('#f1ece0', 'glass'), 'trim': CHROME}
    c = [C('plate', [4, 15.4, 4], [12, 16, 12], 'plate'), C('trim', [4.6, 15.0, 4.6], [11.4, 15.4, 11.4], 'trim')] + cyl('dome', 8, 8, 2.9, 13.2, 15.0, 'bulb') + \
        [C('tip', [7.2, 12.8, 7.2], [8.8, 13.2, 8.8], 'trim')]
    add('ceiling_light_dome', 'Dome Ceiling Light', 'LIGHT', 'n', 'Fans & Lights', rec([' I ', 'GLG'], {}), mats, c, lit={'bulb': '#fff3d6'})
    mats = {'frame': M('#e6e6e2'), 'bulb': M('#e9eef2', 'glass')}
    add('ceiling_panel_led', 'LED Ceiling Panel', 'LIGHT', 'n', 'Fans & Lights', rec(['III', 'GLG'], {}, 2), mats,
        [C('frame', [0.5, 15.2, 0.5], [15.5, 16, 15.5], 'frame'), C('panel', [1.3, 14.9, 1.3], [14.7, 15.2, 14.7], 'bulb')], lit={'bulb': '#f4fbff'})
    mats = {'brass': BRASS, 'shade': M('#2f7a4c', 'glass', a=0.85), 'bulb': M('#e7dcc0', 'glass'), 'chain': GOLD}
    c = [C('base', [3.5, 0, 6], [12.5, 0.8, 10], 'brass'), C('stem', [7.5, 0.8, 7.5], [8.5, 6.5, 8.5], 'brass'),
         C('arm', [4.5, 6.5, 7.5], [11.5, 7.0, 8.5], 'brass'), C('shade', [3, 7.0, 5.5], [13, 9.2, 10.5], 'shade', r=['x', -22.5, [8, 8, 8]]),
         C('bulb', [4.5, 6.6, 7], [11.5, 7.4, 9], 'bulb'), C('pull', [11.6, 4.8, 7.9], [11.9, 6.6, 8.2], 'chain')]
    add('desk_lamp_banker', "Banker's Desk Lamp", 'LIGHT', '', 'Fans & Lights', rec(['GGG', ' L ', 'NNN'], {'G': I('minecraft:stained_glass_pane', 13)}),
        mats, c, lit={'bulb': '#fff0c0'})
    mats = {'stem': CREAM, 'bulb': M('#e0463e'), 'dot': M('#fbf6ee')}
    c = cyl('stem', 8, 8, 1.6, 0, 6, 'stem') + cyl('cap', 8, 8, 4.4, 6, 9.5, 'bulb') + cyl('cap2', 8, 8, 2.8, 9.5, 11, 'bulb')
    c += [C('d1', [5, 9.4, 3.5], [6.5, 9.7, 5], 'dot'), C('d2', [10, 9.4, 9], [11.5, 9.7, 10.5], 'dot'), C('d3', [7.3, 11, 7.3], [8.7, 11.2, 8.7], 'dot'),
          C('d4', [3.4, 7.5, 7.2], [3.7, 8.8, 8.6], 'dot'), C('d5', [12.3, 7.4, 6], [12.6, 8.6, 7.3], 'dot')]
    add('mushroom_lamp', 'Mushroom Lamp', 'LIGHT', '', 'Fans & Lights', shapeless([I('minecraft:red_mushroom'), I('minecraft:glowstone_dust'), I('minecraft:quartz')]),
        mats, c, lit={'bulb': '#ff6a5c'})
    # Pride neon heart (wall)
    mats = {'board': M('#1d1b24', 'dark'), 'screw': CHROME}
    lit = {}
    c = [C('board', [1, 1, 15.2], [15, 15, 16], 'board')] + [C(f'sc{i}', [x, y, 14.9], [x + 0.6, y + 0.6, 15.2], 'screw') for i, (x, y) in enumerate(((1.6, 1.6), (13.8, 1.6), (1.6, 13.8), (13.8, 13.8)))]
    heart = ['..XX...XX..', '.XXXX.XXXX.', 'XXXXXXXXXXX', 'XXXXXXXXXXX', '.XXXXXXXXX.', '..XXXXXXX..', '...XXXXX...', '....XXX....', '.....X.....']
    for j, row in enumerate(heart):
        band = min(5, j * 6 // len(heart))
        for i, ch in enumerate(row):
            if ch == 'X' and (j in (0, len(heart) - 1) or i in (0, 10) or row[max(0, i - 1)] == '.' or row[min(10, i + 1)] == '.' or heart[max(0, j - 1)][i] == '.' or heart[min(8, j + 1)][i] == '.'):
                mn = f'bulb{band}'
                mats[mn] = M(PRIDE[band]); lit[mn] = PRIDE[band]
                x, y = 2.5 + i, 12.5 - j
                c.append(C(f'n{i}_{j}', [x, y, 14.4], [x + 1, y + 1, 15.2], mn))
    add('neon_heart_pride', 'Pride Neon Heart Sign', 'LIGHT', 'n', 'Fans & Lights', shapeless([I('minecraft:glowstone_dust'), I('minecraft:dye', 1), I('minecraft:dye', 14), I('minecraft:dye', 11), I('minecraft:dye', 2), I('minecraft:dye', 4), I('minecraft:dye', 5)]),
        mats, c, lit=lit)
    # fairy string lights (wall, joins visually side by side)
    mats = {'wire': M('#3b4a2f', 'dark')}
    lit = {}
    c = []
    for i in range(8):
        x = i * 2
        y = 12.5 - 1.4 * math.sin(math.pi * (x + 1) / 16)
        c.append(C(f'w{i}', [x, y, 15.3], [x + 2, y + 0.3, 15.6], 'wire'))
        if i % 2 == 0 or True:
            col = ['#ff7aa8', '#ffd35c', '#7fd6ff', '#9dff8a'][i % 4]
            mn = f'bulb{i % 4}'
            mats[mn] = M(col, 'glass'); lit[mn] = col
            c.append(C(f'b{i}', [x + 0.6, y - 1.1, 14.9], [x + 1.4, y, 15.7], mn))
    add('string_lights', 'Fairy String Lights', 'LIGHT', 'n', 'Fans & Lights', shapeless([I('minecraft:string'), I('minecraft:string'), I('minecraft:glowstone_dust')], 4),
        mats, c, lit=lit)
    # street lamp (2 tall)
    mats = {'iron': M('#23272b', 'dark'), 'glass': M('#f6e9c4', 'glass', a=0.55), 'bulb': M('#efe2bd', 'glass'), 'cap': M('#2d3238', 'metal')}
    c = [C('foot', [5, 0, 5], [11, 1.5, 11], 'iron'), C('foot2', [6, 1.5, 6], [10, 3, 10], 'iron')] + cyl('post', 8, 8, 0.9, 3, 25, 'iron') + \
        [C('ring', [6.6, 12, 6.6], [9.4, 12.6, 9.4], 'cap'), C('lbase', [5.5, 25, 5.5], [10.5, 25.8, 10.5], 'cap'),
         C('glass', [6, 25.8, 6], [10, 30, 10], 'glass'), C('bulb', [7.2, 26.2, 7.2], [8.8, 29, 8.8], 'bulb'),
         C('roof', [5, 30, 5], [11, 30.8, 11], 'cap'), C('roof2', [6.4, 30.8, 6.4], [9.6, 31.6, 9.6], 'cap')]
    for k, (x0, z0, x1, z1) in enumerate(((6, 6, 6.4, 6.4), (9.6, 6, 10, 6.4), (6, 9.6, 6.4, 10), (9.6, 9.6, 10, 10))):
        c.append(C(f'mul{k}', [x0, 25.8, z0], [x1, 30, z1], 'cap'))
    add('street_lamp', 'Street Lamp', 'LIGHT', 't', 'Garden & Outdoor', rec([' G ', ' I ', ' I '], {'G': I('minecraft:glowstone')}), mats, c, lit={'bulb': '#ffe6a0', 'glass': '#fff1c9'})
    for f, nm, glass, blob in (('pink', 'Pink', '#f9c5e1', '#ff4fa3'), ('blue', 'Blue', '#bfe4ff', '#2f8cff')):
        mats = {'base': M('#bfc3c9', 'metal'), 'glass': M(glass, 'glass', a=0.7), 'bulb': M(blob)}
        c = [C('b0', [5, 0, 5], [11, 1.5, 11], 'base'), C('b1', [5.6, 1.5, 5.6], [10.4, 3.5, 10.4], 'base'),
             C('glass', [6, 3.5, 6], [10, 11, 10], 'glass'), C('cap', [6.6, 11, 6.6], [9.4, 13, 9.4], 'base'),
             C('blob1', [6.8, 3.8, 6.8], [9.2, 5, 9.2], 'bulb'), C('blob2', [7.2, 6.4, 7.4], [8.6, 7.8, 8.8], 'bulb'), C('blob3', [7.6, 9, 7.0], [8.8, 10.2, 8.2], 'bulb')]
        add(f'lava_lamp_{f}', f'{nm} Lava Lamp', 'LIGHT', 'g', 'Fans & Lights', shapeless([I('minecraft:glass_bottle'), I('minecraft:magma_cream'), I('minecraft:iron_ingot'), I('minecraft:dye', 9 if f == 'pink' else 12)]),
            mats, c, lit={'bulb': blob, 'glass': glass})
    mats = {'pumpkin': M('#e8801f', 'paint'), 'rib': M('#c86512'), 'stem': M('#4b6b2a'), 'bulb': M('#3a2308', 'dark')}
    c = [C('body', [2.5, 0, 3], [13.5, 9, 13], 'pumpkin'), C('rib1', [5.3, 0.2, 2.7], [5.9, 8.8, 13.3], 'rib'), C('rib2', [10.1, 0.2, 2.7], [10.7, 8.8, 13.3], 'rib'),
         C('top', [4, 9, 4.5], [12, 9.6, 11.5], 'pumpkin'), C('stem', [7.3, 9.6, 7.3], [8.7, 11.6, 8.7], 'stem'),
         C('eye_l', [4.2, 5.2, 2.7], [6.4, 7.0, 3.0], 'bulb'), C('eye_r', [9.6, 5.2, 2.7], [11.8, 7.0, 3.0], 'bulb'),
         C('nose', [7.3, 4.0, 2.7], [8.7, 5.0, 3.0], 'bulb'), C('mouth', [4.4, 1.6, 2.7], [11.6, 3.0, 3.0], 'bulb'),
         C('tooth', [7.4, 2.4, 2.65], [8.6, 3.0, 2.75], 'pumpkin')]
    add('jack_o_lantern_lamp', "Jack-o'-Lantern Lamp", 'LIGHT', '', 'Holidays', shapeless([I('minecraft:pumpkin'), I('minecraft:glowstone_dust')]), mats, c, lit={'bulb': '#ffcc33'})
    # disco ball: ball is a spinning part
    add('disco_ball', 'Disco Ball', 'LIGHT', 'n', 'Fans & Lights', rec([' I ', 'GDG', ' G '], {'D': I('minecraft:diamond'), 'G': I('minecraft:glass_pane')}),
        {'chain': CHROME, 'bulb': M('#d6dbe2', 'metal')}, [C('mount', [7, 15.5, 7], [9, 16, 9], 'chain'), C('chain', [7.8, 11.5, 7.8], [8.2, 15.5, 8.2], 'chain'),
                                                         C('cap', [7.4, 11.0, 7.4], [8.6, 11.5, 8.6], 'bulb')], lit={'bulb': '#ffffff'})
    part('disco_ball_ball', {'m1': M('#e9edf3', 'metal'), 'm2': M('#b7c0cc', 'metal'), 'm3': M('#f7d7ff', 'metal')},
         [C('ball', [5, 5, 5], [11, 11, 11], 'm1'), C('ball45', [5, 5, 5], [11, 11, 11], 'm2', r=['y', 45, [8, 8, 8]]),
          C('ballx', [5.4, 5.4, 5.4], [10.6, 10.6, 10.6], 'm3', r=['x', 45, [8, 8, 8]])])


# ================================================================== radios + retro screens
def electronics():
    mats = {'wood': WOODD, 'grill': M('#d9c79e', 'fabric'), 'dial': M('#f3e7c4'), 'knob': M('#2a2421', 'dark'), 'bulb': M('#e8b45a')}
    c = [C('body', [2, 0, 5], [14, 8, 11], 'wood'), C('arch', [3, 8, 5], [13, 9.6, 11], 'wood'), C('arch2', [5, 9.6, 5], [11, 10.4, 11], 'wood'),
         C('grill', [3.4, 3.2, 4.7], [12.6, 8.6, 5.0], 'grill'), C('dial', [3.4, 1.0, 4.7], [9.6, 2.6, 5.0], 'dial'),
         C('needle', [6.2, 1.1, 4.6], [6.5, 2.5, 4.7], 'knob'), C('k1', [10.2, 1.0, 4.3], [11.2, 2.0, 5.0], 'knob'), C('k2', [11.6, 1.0, 4.3], [12.6, 2.0, 5.0], 'knob'),
         C('glow', [3.6, 1.2, 4.65], [4.4, 2.4, 4.7], 'bulb')]
    add('radio_retro', 'Retro Tube Radio', 'RADIO', '', 'Electronics', rec(['PPP', 'PJP', 'PRP'], {'J': I('minecraft:jukebox')}), mats, c, slots=1, lit={'bulb': '#ffb84a'})
    mats = {'body': M('#2b2b31', 'dark'), 'cone': M('#5d5d66', 'metal'), 'chrome': CHROME, 'deck': M('#8a8f96', 'metal'), 'bulb': M('#3c8cff')}
    c = [C('body', [1, 0, 5], [15, 7.5, 10], 'body'), C('h1', [3, 7.5, 7], [4, 9.5, 8], 'chrome'), C('h2', [12, 7.5, 7], [13, 9.5, 8], 'chrome'),
         C('h3', [3, 9.5, 7], [13, 10.2, 8], 'chrome'), C('deck', [6, 2, 4.7], [10, 5.6, 5], 'deck'), C('ant', [13.5, 7.5, 9], [13.8, 13, 9.3], 'chrome', r=['z', -22.5, [13.6, 7.5, 9.1]]),
         C('eq', [6.4, 6, 4.7], [9.6, 6.8, 4.9], 'bulb')] + cyl('spk_l', 3.7, 0, 2.0, 4.6, 5.0, 'cone', axis='z', cy=3.8) + cyl('spk_r', 12.3, 0, 2.0, 4.6, 5.0, 'cone', axis='z', cy=3.8) + \
        cyl('dome_l', 3.7, 0, 0.8, 4.4, 4.7, 'chrome', axis='z', cy=3.8) + cyl('dome_r', 12.3, 0, 0.8, 4.4, 4.7, 'chrome', axis='z', cy=3.8)
    add('boombox', 'Boombox', 'RADIO', '', 'Electronics', rec(['IJI', 'NRN'], {'J': I('minecraft:jukebox')}), mats, c, slots=1, lit={'bulb': '#47a8ff'})
    mats = {'wood': M('#7a2f2f', 'wood'), 'chrome': CHROME, 'grill': M('#e7c98a', 'fabric'), 'bulb1': M('#ff5f8f', 'glass'), 'bulb2': M('#ffd85c', 'glass'), 'bulb3': M('#6fd2ff', 'glass'), 'glass': M('#dde9f0', 'glass', a=0.5)}
    c = [C('body', [1, 0, 3], [15, 11, 13], 'wood'), C('top', [2, 11, 3], [14, 13.5, 13], 'wood'), C('top2', [4, 13.5, 3], [12, 15, 13], 'wood'),
         C('grill', [3, 1.5, 2.7], [13, 6.5, 3], 'grill'), C('window', [4, 8, 2.7], [12, 12.5, 3], 'glass'),
         C('t1', [1.6, 6.8, 2.4], [2.6, 13.2, 3.4], 'bulb1'), C('t2', [13.4, 6.8, 2.4], [14.4, 13.2, 3.4], 'bulb1'),
         C('arc', [3, 13.4, 2.4], [13, 14.2, 3.4], 'bulb2'), C('t3', [3.6, 6.8, 2.4], [12.4, 7.6, 3.4], 'bulb3'),
         C('trim', [1, 0, 2.6], [15, 0.8, 3.2], 'chrome'), C('sel', [6, 9, 2.6], [10, 9.6, 2.8], 'chrome')]
    add('jukebox_retro', "50s Bubble Jukebox", 'RADIO', 'g', 'Electronics', rec(['GLG', 'PJP', 'PRP'], {'J': I('minecraft:jukebox'), 'G': I('minecraft:glass')}),
        mats, c, slots=1, lit={'bulb1': '#ff7aa5', 'bulb2': '#ffe27a', 'bulb3': '#8fdfff'})
    # screens (ScreenRenderer draws the GIF on them)
    mats = {'case': M('#d8d0bd'), 'bezel': M('#3a3a3f', 'dark'), 'glass': M('#1c2630', 'dark'), 'knob': M('#4a4a50', 'dark'), 'ant': CHROME, 'grill': M('#a69d88', 'fabric')}
    c = [C('case', [1, 0, 2], [15, 12, 15], 'case'), C('back', [3, 1.5, 15], [13, 10.5, 16], 'case'), C('bezel', [2, 1.8, 1.7], [11.6, 11.2, 2], 'bezel'),
         C('glass', [2.6, 2.4, 1.6], [11.0, 10.6, 1.8], 'glass'), C('k1', [12.4, 8, 1.4], [14, 9.6, 2], 'knob'), C('k2', [12.4, 5.6, 1.4], [14, 7.2, 2], 'knob'),
         C('grill', [12.2, 1.4, 1.8], [14.2, 4.8, 2], 'grill'), C('a1', [7.8, 12, 9], [8.2, 18, 9.4], 'ant', r=['z', 22.5, [8, 12, 9.2]]),
         C('a2', [7.8, 12, 9], [8.2, 18, 9.4], 'ant', r=['z', -22.5, [8, 12, 9.2]]), C('abase', [6.8, 12, 8.4], [9.2, 12.6, 10], 'knob')]
    add('crt_tv', 'Retro CRT TV', 'SCREEN', '', 'Electronics', rec(['GGG', 'GRG', 'III'], {'G': I('minecraft:glass_pane')}), mats, c)
    mats = {'body': M('#5b2d8a'), 'side': M('#2b1846', 'dark'), 'bezel': RUBBER, 'panel': M('#20202a', 'dark'), 'stick': M('#e0303a'), 'btn1': M('#ffd23f'),
            'btn2': M('#3fb8ff'), 'bulb': M('#ff7ac0'), 'coin': CHROME}
    c = [C('side_l', [1, 0, 2], [2, 31, 16], 'side'), C('side_r', [14, 0, 2], [15, 31, 16], 'side'), C('body', [2, 0, 5], [14, 13, 16], 'body'),
         C('scrback', [2, 13, 6], [14, 26, 16], 'body'), C('bezel', [2, 15.6, 5.4], [14, 26, 6], 'bezel'), C('marq', [2, 26, 3], [14, 30, 7], 'bulb'),
         C('roof', [1, 30, 2], [15, 31, 16], 'side'), C('panel', [2, 13, 0.5], [14, 15, 6], 'panel'),
         C('stick', [4.6, 15, 2.6], [5.4, 17, 3.4], 'stick'), C('ball', [4.3, 17, 2.3], [5.7, 18, 3.7], 'stick'),
         C('b1', [8, 15, 2], [9, 15.4, 3], 'btn1'), C('b2', [9.6, 15, 2.6], [10.6, 15.4, 3.6], 'btn2'), C('b3', [11.2, 15, 2], [12.2, 15.4, 3], 'btn1'),
         C('coin', [6.5, 6, 4.7], [9.5, 9, 5], 'coin')]
    add('arcade_cabinet', 'Arcade Cabinet', 'SCREEN', 't', 'Electronics', rec(['PGP', 'RDR', 'PIP'], {'G': I('minecraft:glass_pane'), 'D': I('minecraft:diamond')}),
        mats, c, lit={'bulb': '#ff9ad2'})
    mats = {'shell': M('#c4c8ce', 'metal'), 'keys': M('#2c2d31', 'dark'), 'pad': M('#a9adb3', 'metal'), 'bezel': RUBBER, 'logo': PINK}
    c = [C('base', [2.5, 0, 4], [13.5, 0.8, 12], 'shell'), C('keys', [3.3, 0.8, 5], [12.7, 0.95, 8.4], 'keys'), C('pad', [6.3, 0.8, 9.0], [9.7, 0.9, 11.2], 'pad'),
         C('lid', [2.5, 0.8, 11.4], [13.5, 8.3, 12.2], 'shell'), C('bezel', [3.0, 1.2, 11.2], [13.0, 8.0, 11.45], 'bezel'), C('logo', [7.6, 4.2, 12.2], [8.4, 5.0, 12.3], 'logo')]
    add('laptop', 'Laptop', 'SCREEN', '', 'Electronics', rec(['GGG', 'IRI'], {'G': I('minecraft:glass_pane')}), mats, c)


# ================================================================== kitchen machines + bits
def kitchen():
    S = STEEL
    mats = {'steel': S, 'oil': M('#c9a43a', 'glass', a=0.9), 'basket': M('#8e9399', 'metal'), 'handle': RUBBER, 'knob': M('#e04a3a')}
    c = [C('body', [3, 0, 3], [13, 6.5, 13], 'steel'), C('oil', [3.6, 6.2, 3.6], [12.4, 6.4, 12.4], 'oil'), C('rim', [3, 6.5, 3], [13, 7, 4], 'steel'),
         C('rim2', [3, 6.5, 12], [13, 7, 13], 'steel'), C('bask', [5, 6.4, 5], [11, 7.8, 11], 'basket'), C('h', [7.5, 7.8, 1.0], [8.5, 8.4, 6], 'handle'),
         C('knob', [11, 2, 2.6], [12, 3, 3], 'knob'), C('feet', [3.5, 0, 3.5], [12.5, 0.4, 12.5], 'handle')]
    add('deep_fryer', 'Deep Fryer', 'FRYER', '', 'Small Appliances', rec(['I I', 'IKI', 'IRI'], {}), mats, c, slots=2)
    mats = {'red': M('#d8343a'), 'gold': GOLD, 'glass': M('#e8f4fb', 'glass', a=0.35), 'corn': M('#fbe7a1', 'granite', c2='#f7d36a', c3='#fffbe8'), 'kettle': S}
    c = [C('base', [2.5, 0, 3], [13.5, 4, 13], 'red'), C('top', [2.5, 13, 3], [13.5, 14.2, 13], 'red'), C('crest', [4.5, 14.2, 5], [11.5, 15.5, 11], 'red'),
         C('glass', [3, 4, 3.5], [13, 13, 12.5], 'glass'), C('corn', [3.3, 4, 3.8], [12.7, 6.5, 12.2], 'corn'), C('kettle', [6, 9.5, 6], [10, 12, 10], 'kettle'),
         C('rod', [7.6, 12, 7.6], [8.4, 13, 8.4], 'gold')] + [C(f'post{i}', [x, 4, z], [x + 0.6, 13, z + 0.6], 'gold') for i, (x, z) in enumerate(((2.7, 3.2), (12.7, 3.2), (2.7, 12.2), (12.7, 12.2)))]
    add('popcorn_machine', 'Popcorn Machine', 'POPCORN', 'g', 'Small Appliances', rec(['RRR', 'GFG', 'RIR'], {'R': I('minecraft:dye', 1), 'G': I('minecraft:glass_pane')}), mats, c, slots=2)
    mats = {'base': M('#7cc46a'), 'jug': M('#f2fbff', 'glass', a=0.4), 'juice': M('#ff9d2e', 'glass', a=0.8), 'cone': M('#e7e9ec', 'metal'), 'btn': M('#ffffff')}
    c = [C('base', [4.5, 0, 4.5], [11.5, 4, 11.5], 'base'), C('jug', [5.5, 4, 5.5], [10.5, 9.5, 10.5], 'jug'), C('juice', [5.8, 4.2, 5.8], [10.2, 7, 10.2], 'juice'),
         C('cone', [6.5, 9.5, 6.5], [9.5, 11, 9.5], 'cone'), C('btn', [7.4, 1.5, 4.2], [8.6, 2.5, 4.5], 'btn'), C('spout', [7.3, 7, 4.5], [8.7, 8, 5.5], 'jug')]
    add('juicer', 'Citrus Juicer', 'JUICER', 'g', 'Small Appliances', rec([' G ', 'IXI'], {'G': I('minecraft:glass_pane')}), mats, c, slots=3)
    mats = {'steel': S, 'window': M('#cfe9f7', 'glass', a=0.5), 'ice': M('#bfe6ff', 'glass', a=0.8), 'btn': M('#3fa7ff'), 'foot': RUBBER}
    c = [C('body', [2, 0.5, 3], [14, 11, 14], 'steel'), C('win', [3.5, 2.5, 2.7], [12.5, 8, 3], 'window'), C('ice', [4, 2.6, 3.2], [12, 4.5, 6], 'ice'),
         C('btn', [11.5, 9, 2.7], [12.5, 10, 3], 'btn'), C('feet', [2.5, 0, 3.5], [13.5, 0.5, 13.5], 'foot'), C('lid', [2, 11, 3], [14, 11.6, 14], 'steel')]
    add('ice_maker', 'Ice Maker', 'ICEMAKER', 'g', 'Small Appliances', rec(['III', 'ISI', 'IRI'], {}), mats, c, slots=2)
    mats = {'iron': M('#2b2d31', 'dark'), 'plate': M('#6d7178', 'metal'), 'handle': M('#d5b384', 'wood'), 'light': M('#62e36a')}
    c = [C('base', [3, 0, 3], [13, 2.4, 13], 'iron'), C('plate', [3.6, 2.4, 3.6], [12.4, 2.6, 12.4], 'plate'), C('lid', [3, 2.6, 3], [13, 4.6, 13], 'iron'),
         C('handle', [6, 3.0, 0.5], [10, 3.8, 3], 'handle'), C('led', [11, 1, 2.7], [12, 1.6, 3], 'light'), C('hinge', [5, 2.2, 13], [11, 3.2, 13.8], 'iron')]
    add('waffle_iron', 'Waffle Iron', 'WAFFLE', '', 'Small Appliances', rec(['III', 'IRI'], {}), mats, c, slots=3)
    mats = {'pot': M('#b5392f', 'paint'), 'glass': M('#e7f1f6', 'glass', a=0.5), 'knob': RUBBER, 'base': M('#2f2f34', 'dark'), 'stew': M('#8a4b22', 'granite', c2='#5e3214', c3='#c27a3a')}
    c = [C('base', [3, 0, 4], [13, 1.2, 12], 'base'), C('pot', [3, 1.2, 4], [13, 6.4, 12], 'pot'), C('pot45', [4, 1.2, 3], [12, 6.4, 13], 'pot'),
         C('stew', [3.6, 5.6, 4.6], [12.4, 6.2, 11.4], 'stew'), C('lid', [3.6, 6.4, 4.6], [12.4, 7.0, 11.4], 'glass'), C('knob', [7.2, 7.0, 7.2], [8.8, 7.8, 8.8], 'knob'),
         C('h_l', [1.8, 4.6, 7], [3, 5.4, 9], 'knob'), C('h_r', [13, 4.6, 7], [14.2, 5.4, 9], 'knob'), C('dial', [7, 0.2, 3.6], [9, 1.0, 4], 'knob')]
    add('slow_cooker', 'Slow Cooker', 'SLOWCOOKER', '', 'Small Appliances', rec(['GGG', 'KCK', 'IRI'], {'G': I('minecraft:glass_pane'), 'C': I('minecraft:cauldron')}), mats, c, slots=3)
    mats = {'body': M('#f49cc2'), 'bowl': S, 'beater': M('#d8dce1', 'metal'), 'chrome': CHROME}
    c = [C('foot', [3, 0, 4], [13, 1.5, 12], 'body'), C('col', [10, 1.5, 6], [13, 9, 10], 'body'), C('head', [3.5, 8.5, 6.2], [13, 11.5, 9.8], 'body'),
         C('nose', [2.5, 9, 6.6], [3.5, 11, 9.4], 'chrome'), C('bowl', [4, 1.5, 5], [9.5, 5.5, 11], 'bowl'), C('bowl2', [4.5, 1.5, 4.5], [9, 5.5, 11.5], 'bowl'),
         C('beat', [6.2, 4.5, 7.5], [7.2, 8.5, 8.5], 'beater'), C('band', [3.5, 9.6, 6.1], [13, 10.0, 9.9], 'chrome')]
    add('stand_mixer', 'Stand Mixer', 'MIXER', '', 'Small Appliances', rec([' II', 'BII', 'IRI'], {'B': I('minecraft:bowl')}), mats, c, slots=3)
    mats = {'white': WHITE, 'lid': M('#f7f7f4'), 'handle': CHROME, 'seal': M('#cfd3d8'), 'vent': M('#9aa0a6', 'metal')}
    c = [C('body', [0.5, 0.6, 1.5], [15.5, 12, 15], 'white'), C('seal', [0.5, 12, 1.5], [15.5, 12.4, 15], 'seal'), C('lid', [0.5, 12.4, 1.5], [15.5, 14, 15], 'lid'),
         C('handle', [5.5, 12.2, 0.8], [10.5, 13.0, 1.5], 'handle'), C('kick', [1, 0, 2], [15, 0.6, 14.5], 'vent'), C('vent', [11, 2, 1.3], [14.5, 4, 1.5], 'vent')]
    add('chest_freezer', 'Chest Freezer', 'FRIDGE', '', 'Small Appliances', rec(['III', 'SCS', 'III'], {}), mats, c, slots=27)
    mats = {'cab': M('#eef0f2'), 'jug': M('#9fd4ff', 'glass', a=0.55), 'tap1': M('#3f8cff'), 'tap2': M('#e8423f'), 'tray': M('#9aa0a6', 'metal')}
    c = [C('cab', [4, 0, 4], [12, 9, 12], 'cab'), C('neck', [6, 9, 6], [10, 9.6, 10], 'cab')] + cyl('jug', 8, 8, 3.4, 9.6, 15.2, 'jug') + \
        [C('jugtop', [6.5, 15.2, 6.5], [9.5, 16, 9.5], 'jug'), C('t1', [5.2, 6.5, 3.2], [6.6, 7.6, 4.0], 'tap1'), C('t2', [9.4, 6.5, 3.2], [10.8, 7.6, 4.0], 'tap2'),
         C('tray', [4.6, 4.0, 2.8], [11.4, 4.4, 4.0], 'tray')]
    add('water_cooler', 'Office Water Cooler', 'DISPENSER', 'g', 'Small Appliances', rec([' G ', 'IBI', 'III'], {'G': I('minecraft:glass')}), mats, c)
    # display pieces (batch-2 SHELF logic: items show where they are put)
    mats = {'wire': M('#d8dce1', 'metal'), 'tray': M('#9fd3c7')}
    c = [C('tray', [2, 0, 4], [14, 0.8, 12], 'tray')] + [C(f'r{i}', [x, 0.8, 4.5], [x + 0.3, 5, 11.5], 'wire') for i, x in enumerate((3.4, 6.2, 9.0, 11.8))] + \
        [C('rail', [2.4, 5, 4.5], [13.6, 5.3, 4.8], 'wire'), C('rail2', [2.4, 5, 11.2], [13.6, 5.3, 11.5], 'wire')]
    add('dish_rack', 'Dish Drying Rack', 'SHELF', '', 'Small Appliances', rec(['I I', 'III'], {}), mats, c,
        spots=[st(4.8, 0.8, 8, 5, 90), st(7.6, 0.8, 8, 5, 90), st(10.4, 0.8, 8, 5, 90)])
    mats = {'glass': M('#f4fbff', 'glass', a=0.4), 'plate': M('#fbf8f2', 'porcelain'), 'stem': GOLD}
    c = [C('foot', [5, 0, 5], [11, 0.6, 11], 'plate'), C('stem', [7.5, 0.6, 7.5], [8.5, 4, 8.5], 'stem'), C('plate', [2, 4, 2], [14, 4.6, 14], 'plate'),
         C('stem2', [7.6, 4.6, 7.6], [8.4, 9.5, 8.4], 'stem'), C('plate2', [4, 9.5, 4], [12, 10, 12], 'plate'), C('knob', [7.4, 10, 7.4], [8.6, 11, 8.6], 'stem')]
    add('cake_stand', 'Two-Tier Cake Stand', 'SHELF', '', 'Small Appliances', rec(['QNQ', ' N ', 'QQQ'], {'Q': I('minecraft:quartz')}), mats, c,
        spots=[flat(5, 4.6, 5, 4.5), flat(11, 4.6, 11, 4.5), flat(8, 10, 8, 4.5)])
    mats = {'iron': M('#2f3136', 'dark'), 'chain': M('#5a5d63', 'metal'), 'hook': BRASS}
    c = [C('rail_f', [1, 12, 3], [15, 12.6, 3.6], 'iron'), C('rail_b', [1, 12, 12.4], [15, 12.6, 13], 'iron'), C('rail_l', [1, 12, 3], [1.6, 12.6, 13], 'iron'),
         C('rail_r', [14.4, 12, 3], [15, 12.6, 13], 'iron')] + [C(f'ch{i}', [x, 12.6, z], [x + 0.3, 16, z + 0.3], 'chain') for i, (x, z) in enumerate(((1.2, 3.2), (14.5, 3.2), (1.2, 12.5), (14.5, 12.5)))] + \
        [C(f'hk{i}', [x, 11.2, 3.1], [x + 0.4, 12, 3.5], 'hook') for i, x in enumerate((3, 6.5, 10, 13.2))]
    add('pot_rack', 'Hanging Pot Rack', 'SHELF', 'n', 'Small Appliances', rec(['T T', 'III'], {}), mats, c,
        spots=[hang(3.2, 11.2, 3.3, 5), hang(6.7, 11.2, 3.3, 5), hang(10.2, 11.2, 3.3, 5), hang(13.4, 11.2, 3.3, 5)])


# ================================================================== bathroom
def bathroom():
    mats = {'tub': M('#f8f7f3', 'porcelain'), 'out': M('#e8a9c6', 'paint'), 'feet': GOLD, 'tap': GOLD}
    c = [C('floor', [2, 3, 2], [14, 4, 30], 'tub'), C('wall_l', [1, 3.5, 2], [2, 10, 30], 'out'), C('wall_r', [14, 3.5, 2], [15, 10, 30], 'out'),
         C('end_f', [1, 3.5, 1], [15, 10, 2], 'out'), C('end_b', [1, 3.5, 30], [15, 11.5, 31], 'out'),
         C('in_l', [2, 4, 2], [2.5, 10, 30], 'tub'), C('in_r', [13.5, 4, 2], [14, 10, 30], 'tub'),
         C('lip_l', [0.6, 10, 1], [2.4, 10.8, 31], 'tub'), C('lip_r', [13.6, 10, 1], [15.4, 10.8, 31], 'tub'), C('lip_f', [0.6, 10, 0.6], [15.4, 10.8, 2.2], 'tub'),
         C('lip_b', [0.6, 11.5, 29.8], [15.4, 12.2, 31.4], 'tub'), C('belly', [2, 2, 4], [14, 3.5, 28], 'out')]
    for i, (x, z) in enumerate(((1.5, 2.5), (12.5, 2.5), (1.5, 27.5), (12.5, 27.5))):
        c += [C(f'leg{i}', [x + 0.4, 0.8, z + 0.4], [x + 1.6, 3, z + 1.6], 'feet'), C(f'paw{i}', [x, 0, z], [x + 2, 0.8, z + 2], 'feet')]
    c += [C('tap', [7.4, 10.8, 29.6], [8.6, 14.0, 30.8], 'tap'), C('spout', [7.4, 13.0, 27.8], [8.6, 13.8, 29.6], 'tap'),
          C('hot', [5.4, 11.5, 30.0], [6.6, 12.5, 31.0], 'tap'), C('cold', [9.4, 11.5, 30.0], [10.6, 12.5, 31.0], 'tap')]
    add('clawfoot_tub', 'Pink Clawfoot Tub', 'TUB', 'lg', 'Bath Extras', rec(['QBQ', 'QDQ', 'N N'], {'D': I('minecraft:dye', 9), 'Q': I('minecraft:quartz_block')}), mats, c)
    mats = {'p': M('#f8f7f3', 'porcelain'), 'tap': CHROME, 'water': WATER}
    c = cyl('ped', 8, 9, 1.8, 0, 9, 'p') + [C('foot', [5.5, 0, 6.5], [10.5, 0.8, 11.5], 'p'), C('bowl', [2, 9, 4], [14, 11, 14], 'p'),
                                          C('rim_f', [2, 11, 4], [14, 12, 5], 'p'), C('rim_b', [2, 11, 13], [14, 12.6, 14.6], 'p'),
                                          C('rim_l', [2, 11, 5], [3, 12, 13], 'p'), C('rim_r', [13, 11, 5], [14, 12, 13], 'p'),
                                          C('tap', [7.4, 12, 12.6], [8.6, 14.6, 13.6], 'tap'), C('spout', [7.4, 13.8, 10.6], [8.6, 14.4, 12.6], 'tap')]
    add('pedestal_sink', 'Pedestal Sink', 'SINK', '', 'Bath Extras', rec(['QKQ', ' Q ', ' Q '], {'Q': I('minecraft:quartz_block')}), mats, c)
    mats = {'chrome': CHROME, 'towel': M('#f0a3c8', 'fabric'), 'towel2': M('#e48db6', 'fabric')}
    c = [C('l', [2, 1, 14.4], [3, 15, 15.4], 'chrome'), C('r', [13, 1, 14.4], [14, 15, 15.4], 'chrome')] + \
        [C(f'bar{i}', [3, y, 14.6], [13, y + 0.6, 15.2], 'chrome') for i, y in enumerate((2.5, 5, 7.5, 10, 12.5))] + \
        [C('mount1', [2.2, 3, 15.4], [2.8, 3.6, 16], 'chrome'), C('mount2', [13.2, 13, 15.4], [13.8, 13.6, 16], 'chrome'),
         C('towel', [4, 6.5, 13.8], [12, 13.4, 14.4], 'towel'), C('towel_b', [4, 9.5, 15.3], [12, 13.4, 15.8], 'towel2')]
    add('towel_warmer', 'Heated Towel Rail', 'TOWEL', 'n', 'Bath Extras', rec(['I I', 'IWI', 'IRI'], {'W': I('minecraft:wool', 6)}), mats, c)


# ================================================================== kids, toys, plushies
PLUSHES = [('bear', 'Teddy Bear', '#a8744a', '#e8cfa8'), ('bunny', 'Bunny', '#f4f1ec', '#f7a9c8'), ('cat', 'Kitty', '#8f949c', '#f2b6c8'),
           ('axolotl', 'Axolotl', '#f7a6c9', '#e05a99'), ('dino', 'Dino', '#6cc46a', '#f2e27a'), ('pride_bear', 'Pride Bear', '#e40303', '#ffffff')]


def plushies():
    for p, nm, body, acc in PLUSHES:
        mats = {'body': M(body, 'fabric'), 'acc': M(acc, 'fabric'), 'eye': M('#1b1b1f', 'dark')}
        if p == 'pride_bear':
            for i, col in enumerate(PRIDE): mats[f'r{i}'] = M(col, 'fabric')
        bm = lambda i: f'r{i}' if p == 'pride_bear' else 'body'
        c = [C('belly', [5, 0, 6], [11, 5.5, 11], bm(3)), C('head', [5.2, 5.5, 6.2], [10.8, 10.2, 10.8], bm(0) if p == 'pride_bear' else 'body'),
             C('arm_l', [3.8, 2.6, 7.3], [5, 5, 9.3], bm(1)), C('arm_r', [11, 2.6, 7.3], [12.2, 5, 9.3], bm(5)),
             C('leg_l', [5.4, 0, 4.6], [7.4, 1.6, 7.4], bm(4)), C('leg_r', [8.6, 0, 4.6], [10.6, 1.6, 7.4], bm(2)),
             C('eye_l', [6.4, 7.8, 6.0], [7.2, 8.6, 6.2], 'eye'), C('eye_r', [8.8, 7.8, 6.0], [9.6, 8.6, 6.2], 'eye'),
             C('snout', [7.2, 6.2, 5.7], [8.8, 7.4, 6.2], 'acc' if p != 'pride_bear' else 'acc')]
        if p in ('bear', 'pride_bear'):
            c += [C('ear_l', [5, 9.6, 7.8], [6.6, 11.2, 9.2], bm(2) if p == 'pride_bear' else 'body'), C('ear_r', [9.4, 9.6, 7.8], [11, 11.2, 9.2], bm(4) if p == 'pride_bear' else 'body'),
                  C('heart', [7.2, 2.6, 5.8], [8.8, 3.8, 6.0], 'acc')]
        elif p == 'bunny':
            c += [C('ear_l', [5.8, 10.2, 8], [7, 15, 9], 'body'), C('ear_r', [9, 10.2, 8], [10.2, 15, 9], 'body'),
                  C('ein_l', [6.1, 10.6, 7.9], [6.7, 14.4, 8], 'acc'), C('ein_r', [9.3, 10.6, 7.9], [9.9, 14.4, 8], 'acc'), C('tail', [7.2, 1, 11], [8.8, 2.6, 12], 'body')]
        elif p == 'cat':
            c += [C('ear_l', [5.4, 10.2, 8], [6.8, 11.8, 9.2], 'body'), C('ear_r', [9.2, 10.2, 8], [10.6, 11.8, 9.2], 'body'),
                  C('tail', [10, 1, 10.5], [11, 6.5, 11.5], 'body', r=['z', -22.5, [10.5, 1, 11]])]
        elif p == 'axolotl':
            c += [C(f'g{i}', [x, y, 8], [x + 1, y + 2.4, 9], 'acc') for i, (x, y) in enumerate(((4.2, 7.4), (4.4, 9.2), (11, 7.4), (10.8, 9.2)))] + \
                 [C('tail', [7.2, 0.6, 11], [8.8, 3, 14], 'acc')]
        elif p == 'dino':
            c += [C(f'sp{i}', [7.4, y, 10.6], [8.6, y + 1.2, 11.8], 'acc') for i, y in enumerate((2, 4, 6, 8.5))] + [C('tail', [7, 0.4, 11], [9, 2.4, 15], 'body')]
        dye = {'bear': 3, 'bunny': 15, 'cat': 8, 'axolotl': 9, 'dino': 10, 'pride_bear': 1}[p]
        add(f'plush_{p}', f'{nm} Plushie', 'PLUSH', '', 'Kids & Toys', shapeless([I('minecraft:wool', 0), I('minecraft:wool', 0), I('minecraft:string'), I('minecraft:dye', dye)]), mats, c)
    mats = {'duck': M('#ffd83a', 'porcelain'), 'beak': M('#ff8a1e'), 'eye': M('#1b1b1f', 'dark')}
    c = [C('body', [4.5, 0, 5], [11.5, 4, 12], 'duck'), C('tail', [6.5, 2.5, 11.5], [9.5, 5, 13], 'duck'), C('head', [5.8, 4, 5.4], [10.2, 8, 9.4], 'duck'),
         C('beak', [6.8, 5, 4.2], [9.2, 6, 5.6], 'beak'), C('eye_l', [5.7, 6.4, 6.6], [5.9, 7.2, 7.4], 'eye'), C('eye_r', [10.1, 6.4, 6.6], [10.3, 7.2, 7.4], 'eye')]
    add('rubber_duck', 'Rubber Duck', 'PLUSH', '', 'Kids & Toys', shapeless([I('minecraft:dye', 11), I('minecraft:slime_ball')]), mats, c)
    mats = {'wood': M('#e9e4da', 'wood'), 'rock': M('#b9874f', 'wood'), 'mane': M('#e98bb8', 'fabric'), 'saddle': M('#6fa8dc'), 'eye': M('#1b1b1f', 'dark')}
    c = [C('rock_l', [3, 0, 0], [4, 1, 16], 'rock'), C('rock_r', [12, 0, 0], [13, 1, 16], 'rock'), C('tip_lf', [3, 1, -0.5], [4, 2, 1], 'rock'),
         C('tip_rf', [12, 1, -0.5], [13, 2, 1], 'rock'), C('tip_lb', [3, 1, 15], [4, 2, 16.5], 'rock'), C('tip_rb', [12, 1, 15], [13, 2, 16.5], 'rock')] + \
        [C(f'leg{i}', [x, 1, z], [x + 1.2, 6, z + 1.2], 'wood') for i, (x, z) in enumerate(((4, 3), (10.8, 3), (4, 11.8), (10.8, 11.8)))] + \
        [C('body', [4.5, 6, 2.5], [11.5, 10, 13.5], 'wood'), C('saddle', [4.3, 9.6, 6], [11.7, 10.4, 10], 'saddle'), C('neck', [6, 9, 1.5], [10, 13, 4.5], 'wood'),
         C('head', [6, 12, -1.5], [10, 15, 3.5], 'wood'), C('mane', [7.2, 10, 3.5], [8.8, 15.4, 5], 'mane'), C('tail', [7, 6, 13.5], [9, 9.5, 15.5], 'mane'),
         C('eye_l', [5.9, 13.4, 0], [6.1, 14.2, 0.8], 'eye'), C('eye_r', [9.9, 13.4, 0], [10.1, 14.2, 0.8], 'eye'), C('grip', [4.5, 13, 1], [11.5, 13.6, 1.6], 'rock')]
    add('rocking_horse', 'Rocking Horse', 'SEAT', '', 'Kids & Toys', rec(['  P', 'PPP', 'P P'], {'P': I('minecraft:planks', 2)}), mats, c)
    mats = {'wall': M('#fbe3ef'), 'roof': M('#e05a99'), 'trim': WHITE, 'win': M('#bfe6ff', 'glass'), 'door': M('#8f5fc0'), 'floor': M('#c9965c', 'wood')}
    c = [C('base', [1, 0, 3], [15, 1, 14], 'floor'), C('back', [1, 1, 13], [15, 11, 14], 'wall'), C('side_l', [1, 1, 3], [2, 11, 13], 'wall'),
         C('side_r', [14, 1, 3], [15, 11, 13], 'wall'), C('mid', [2, 5.6, 3], [14, 6.2, 13], 'floor'), C('wall_m', [7.6, 1, 6], [8.4, 5.6, 13], 'wall'),
         C('roof1', [0.4, 11, 2.5], [15.6, 12.2, 14.5], 'roof'), C('roof2', [2.4, 12.2, 2.5], [13.6, 13.4, 14.5], 'roof'),
         C('roof3', [4.4, 13.4, 2.5], [11.6, 14.6, 14.5], 'roof'), C('roof4', [6.4, 14.6, 2.5], [9.6, 15.6, 14.5], 'roof'), C('ceil', [1, 11, 3], [15, 11.2, 13], 'trim'),
         C('w1', [3, 7.5, 13.8], [6, 10, 14.2], 'win'), C('w2', [10, 7.5, 13.8], [13, 10, 14.2], 'win'), C('door', [3.5, 1, 12.8], [5.5, 4.4, 13], 'door'),
         C('chim', [11.5, 13, 7], [13, 16, 9], 'trim')]
    add('dollhouse', 'Dollhouse', 'STORAGE', '', 'Kids & Toys', rec([' D ', 'PCP', 'PPP'], {'D': I('minecraft:dye', 9)}), mats, c, slots=18)
    mats = {'case': M('#2a2a30', 'dark'), 'face': M('#120f12', 'dark'), 'top': M('#f49cc2')}
    c = [C('case', [3.5, 0, 6], [12.5, 5, 10.5], 'case'), C('face', [4.2, 0.8, 5.8], [11.8, 4.4, 6.0], 'face'), C('snooze', [5, 5, 7], [11, 5.5, 9.5], 'top'),
         C('foot', [4, 0, 9.5], [12, 0.5, 11], 'case')]
    add('digital_clock', 'Digital Alarm Clock', 'DIGICLOCK', '', 'Kids & Toys', rec([' R ', 'ICI'], {'C': I('minecraft:clock')}), mats, c)


# ================================================================== office / school / store
def office_store():
    mats = {'frame': M('#8a5a34', 'wood'), 'board': M('#2e4a3a', 'dark'), 'chalk': M('#f4f2ea'), 'tray': M('#7a4e2c', 'wood')}
    c = [C('board', [1, 3, 15.0], [31, 14.4, 15.6], 'board'), C('f_t', [0.4, 14.4, 14.8], [31.6, 15.4, 16], 'frame'), C('f_b', [0.4, 2.2, 14.8], [31.6, 3, 16], 'frame'),
         C('f_l', [0.4, 3, 14.8], [1, 14.4, 16], 'frame'), C('f_r', [31, 3, 14.8], [31.6, 14.4, 16], 'frame'), C('tray', [2, 2.2, 13.4], [30, 2.6, 14.8], 'tray'),
         C('chalk', [5, 2.6, 13.8], [7.4, 3.0, 14.2], 'chalk'), C('eraser', [24, 2.6, 13.6], [27, 3.4, 14.4], 'frame')]
    add('chalkboard', 'Chalkboard', 'BOARD', 'wn', 'Office & School', rec(['PPP', 'PCP', 'PPP'], {'C': I('minecraft:coal')}), mats, c)
    for col, nm, hexc, dye in (('blue', 'Blue', '#3f6fb5', 4), ('red', 'Red', '#b8393f', 1), ('gray', 'Gray', '#8b9096', 7)):
        mats = {'door': M(hexc, 'metal'), 'frame': M('#5d6168', 'metal'), 'vent': M('#2a2c30', 'dark'), 'handle': CHROME, 'tag': M('#f4f2ea')}
        c = [C('body', [1, 0, 2], [15, 31, 16], 'frame'), C('door', [1.6, 1, 1.4], [14.4, 30, 2], 'door'), C('handle', [12.2, 13, 0.8], [13, 17, 1.4], 'handle'),
             C('tag', [6.5, 25, 1.2], [9.5, 26.4, 1.4], 'tag')] + [C(f'v{i}', [4, y, 1.25], [12, y + 0.45, 1.4], 'vent') for i, y in enumerate((27.4, 28.2, 29.0, 2.0, 2.8, 3.6))]
        add(f'locker_{col}', f'{nm} School Locker', 'STORAGE', 't', 'Office & School', rec(['IDI', 'ICI', 'ICI'], {'D': I('minecraft:dye', dye)}), mats, c, slots=27)
    mats = {'seat': M('#e9a53f'), 'frame': CHROME, 'top': M('#d9b78a', 'wood'), 'book': M('#3f6fb5')}
    c = [C('seat', [3, 6, 5], [13, 7, 13], 'seat'), C('back', [3, 7, 12], [13, 14, 13], 'seat'), C('top', [1, 10, -0.5], [13, 10.8, 6.5], 'top'),
         C('arm', [12, 7, 2], [12.8, 10, 11], 'frame'), C('book', [2, 10.8, 0.5], [12, 11.2, 5.5], 'book')] + \
        [C(f'leg{i}', [x, 0, z], [x + 0.8, 6, z + 0.8], 'frame') for i, (x, z) in enumerate(((3.4, 5.4), (11.8, 5.4), (3.4, 11.8), (11.8, 11.8)))]
    add('school_desk', 'School Desk', 'SEAT', '', 'Office & School', rec(['PPP', 'III', 'I I'], {}), mats, c)
    mats = {'body': M('#d8343a'), 'glass': M('#dff2ff', 'glass', a=0.4), 'dark': M('#26262c', 'dark'), 'pad': CHROME, 's1': M('#ffcf3a'), 's2': M('#3fb8ff'),
            's3': M('#7cd65f'), 's4': M('#ff7ac0'), 'bulb': M('#f4f2ea')}
    c = [C('body', [1, 0, 2], [15, 31, 16], 'body'), C('inside', [2, 8, 2.5], [10.5, 29, 3], 'dark'), C('glass', [2, 8, 1.6], [10.5, 29, 1.9], 'glass'),
         C('pad', [11.2, 17, 1.6], [14.2, 22, 2], 'pad'), C('slot', [11.8, 14, 1.6], [13.6, 15.4, 2], 'dark'), C('tray', [2.5, 2, 1.6], [10, 5.5, 2.2], 'dark'),
         C('sign', [2, 29.2, 1.7], [14, 30.6, 2], 'bulb')]
    for r, y in enumerate((9.5, 14, 18.5, 23)):
        c.append(C(f'shelf{r}', [2.2, y - 0.4, 2.2], [10.3, y, 6], 'pad'))
        for k in range(4):
            c.append(C(f'sn{r}{k}', [2.6 + k * 2, y, 2.4], [4.0 + k * 2, y + 2.6, 4.4], f's{(r + k) % 4 + 1}'))
    add('vending_machine', 'Snack Vending Machine', 'VENDOR', 't', 'Store & Market', rec(['IGI', 'ICI', 'IRI'], {'G': I('minecraft:glass_pane')}), mats, c, lit={'bulb': '#fff7e0'})
    mats = {'red': M('#d8343a'), 'glass': M('#eef8ff', 'glass', a=0.35), 'g1': M('#ff5f8f'), 'g2': M('#ffd23f'), 'g3': M('#3fb8ff'), 'g4': M('#7cd65f'), 'chrome': CHROME}
    c = [C('foot', [4.5, 0, 4.5], [11.5, 1, 11.5], 'red')] + cyl('post', 8, 8, 1.0, 1, 5, 'red') + [C('base', [4.5, 5, 4.5], [11.5, 7.5, 11.5], 'red'),
                                                                                                  C('knob', [7, 5.6, 3.8], [9, 7, 4.5], 'chrome'), C('chute', [7, 5, 4.0], [9, 5.6, 4.8], 'chrome')]
    c += cyl('globe', 8, 8, 3.4, 7.5, 13.5, 'glass') + [C('cap', [6, 13.5, 6], [10, 14.6, 10], 'red')]
    for i in range(10):
        x, y, z = 5.6 + (i * 1.7) % 4.6, 7.8 + (i // 3) * 1.4, 5.6 + (i * 2.3) % 4.6
        c.append(C(f'b{i}', [x, y, z], [x + 1.1, y + 1.1, z + 1.1], f'g{i % 4 + 1}'))
    add('gumball_machine', 'Gumball Machine', 'VENDOR', 'g', 'Store & Market', rec([' G ', 'GDG', ' I '], {'G': I('minecraft:glass_pane'), 'D': I('minecraft:dye', 9)}), mats, c)
    mats = {'body': M('#5fb7ff'), 'glass': M('#f2fbff', 'glass', a=0.3), 'claw': CHROME, 'bulb': M('#fff0a6'), 'p1': M('#f7a9c8', 'fabric'),
            'p2': M('#a8744a', 'fabric'), 'p3': M('#6cc46a', 'fabric'), 'stick': M('#e0303a'), 'panel': M('#2b2b31', 'dark')}
    c = [C('base', [1, 0, 1], [15, 12, 15], 'body'), C('panel', [1, 12, 0.5], [15, 13.5, 4], 'panel'), C('stick', [4.6, 13.5, 1.8], [5.4, 15, 2.6], 'stick'),
         C('glass', [1.3, 13.5, 4], [14.7, 28, 14.7], 'glass'), C('roof', [1, 28, 1], [15, 30, 15], 'body'), C('sign', [2, 28.4, 0.7], [14, 29.6, 1], 'bulb'),
         C('rail', [2, 27, 8.6], [14, 27.6, 9.4], 'claw'), C('claw_r', [7.6, 22, 8.6], [8.4, 27, 9.4], 'claw'), C('claw', [6.8, 20.8, 7.8], [9.2, 22, 10.2], 'claw'),
         C('pile1', [2, 12, 5], [6, 15, 9], 'p1'), C('pile2', [6, 12, 8], [10, 15.5, 12], 'p2'), C('pile3', [10, 12, 5], [14, 14.6, 9], 'p3'),
         C('pile4', [3, 12, 10], [7, 14, 14], 'p3'), C('prize', [11, 6, 0.6], [14, 9, 1], 'panel')]
    add('claw_machine', 'Claw Machine', 'VENDOR', 'tg', 'Store & Market', rec(['GLG', 'GDG', 'IRI'], {'G': I('minecraft:glass_pane'), 'D': I('minecraft:wool', 6)}), mats, c, lit={'bulb': '#fff4b0'})
    mats = {'body': M('#cfd3d8', 'metal'), 'keys': M('#2b2b31', 'dark'), 'k2': M('#f4f2ea'), 'screen': M('#7cd6a0'), 'drawer': M('#a9adb3', 'metal')}
    c = [C('drawer', [2, 0, 3], [14, 3, 13], 'drawer'), C('body', [2.5, 3, 4], [13.5, 6, 13], 'body'), C('keys', [3, 5.4, 3.4], [13, 6.4, 8], 'keys', r=['x', -22.5, [8, 6, 5.5]]),
         C('pole', [7.4, 6, 11], [8.6, 10, 12], 'body'), C('screen', [5, 10, 10.6], [11, 13, 12.2], 'screen'), C('handle', [7, 1.2, 2.6], [9, 1.8, 3], 'k2')]
    for i in range(3):
        for j in range(3): c.append(C(f'k{i}{j}', [4 + i * 1.6, 6.3 + j * 0.0, 4.2 + j * 1.3], [5.1 + i * 1.6, 6.6, 5.1 + j * 1.3], 'k2', r=['x', -22.5, [8, 6, 5.5]]))
    add('cash_register', 'Cash Register', 'REGISTER', '', 'Store & Market', rec(['GRG', 'ICI', 'INI'], {'G': I('minecraft:glass_pane')}), mats, c, slots=9)
    mats = {'frame': M('#e9e9e6'), 'shelf': M('#cfd3d8', 'metal'), 'back': M('#9fd3c7'), 'sign': M('#ef7fbf')}
    c = [C('back', [0, 0, 14], [16, 30, 15.2], 'back'), C('base', [0, 0, 1], [16, 3, 15], 'frame'), C('l', [0, 0, 13], [1, 31, 16], 'frame'),
         C('r', [15, 0, 13], [16, 31, 16], 'frame'), C('sign', [3, 29, 13.6], [13, 31, 14.4], 'sign')]
    spots = []
    for i, y in enumerate((3, 12, 21)):
        c.append(C(f's{i}', [0, y - 0.6, 2], [16, y, 14], 'shelf'))
        c.append(C(f'lip{i}', [0, y, 2], [16, y + 0.8, 2.4], 'shelf'))
        spots += [st(x, y, 8, 5) for x in (3, 8, 13)]
    add('shop_shelf', 'Shop Shelving', 'SHELF', 't', 'Store & Market', rec(['III', 'PPP', 'III'], {}), mats, c, spots=spots)
    mats = {'wood': M('#b9874f', 'wood'), 'crate': M('#d2a86a', 'wood'), 'cloth': M('#7cc46a', 'fabric'), 'cloth2': M('#f4f2ea', 'fabric')}
    c = [C('legs_l', [0.5, 0, 0.5], [1.5, 7, 15.5], 'wood'), C('legs_r', [14.5, 0, 0.5], [15.5, 7, 15.5], 'wood'), C('back', [0.5, 7, 12], [15.5, 16, 13], 'wood'),
         C('c1', [1, 6, 1], [8, 10, 7], 'crate', r=['x', -22.5, [4.5, 8, 4]]), C('c2', [8, 6, 1], [15, 10, 7], 'crate', r=['x', -22.5, [11.5, 8, 4]]),
         C('c3', [1, 10, 6.5], [8, 13, 11.5], 'crate'), C('c4', [8, 10, 6.5], [15, 13, 11.5], 'crate')] + \
        [C(f'aw{i}', [i * 2, 15.2, 9], [i * 2 + 2, 16, 15], 'cloth' if i % 2 else 'cloth2') for i in range(8)]
    add('produce_stand', 'Produce Stand', 'SHELF', '', 'Store & Market', rec(['WWW', 'PPP', 'P P'], {'W': I('minecraft:wool', 5)}), mats, c,
        spots=[st(4.5, 9.2, 4, 5), st(11.5, 9.2, 4, 5), st(4.5, 13, 9, 5), st(11.5, 13, 9, 5)])
    mats = {'wire': M('#c9ced4', 'metal'), 'red': M('#d8343a'), 'wheel': RUBBER}
    c = [C('floor', [2, 4, 1], [14, 4.4, 13], 'wire'), C('side_l', [2, 4, 1], [2.4, 11, 13], 'wire'), C('side_r', [13.6, 4, 1], [14, 11, 13], 'wire'),
         C('front', [2, 4, 0.6], [14, 10, 1], 'wire'), C('back', [2, 4, 13], [14, 11, 13.4], 'wire'), C('handle', [1.5, 11.6, 14.4], [14.5, 12.6, 15.4], 'red'),
         C('h_l', [2, 10, 13.2], [2.6, 12, 14.8], 'wire'), C('h_r', [13.4, 10, 13.2], [14, 12, 14.8], 'wire'), C('base', [3, 1.5, 2], [13, 2, 12], 'wire')] + \
        [C(f'grid{i}', [2.4, y, 0.7], [13.6, y + 0.25, 0.9], 'wire') for i, y in enumerate((5.5, 7, 8.5))] + \
        [C(f'w{i}', [x, 0, z], [x + 1, 1.5, z + 1.5], 'wheel') for i, (x, z) in enumerate(((3, 1.5), (12, 1.5), (3, 11), (12, 11)))]
    add('shopping_cart', 'Shopping Cart', 'STORAGE', '', 'Store & Market', rec(['I I', 'III', 'R R'], {'R': I('minecraft:dye', 0)}), mats, c, slots=27)


# ================================================================== medical + gym
def medical_gym():
    mats = {'pole': CHROME, 'bag': M('#e8f4ff', 'glass', a=0.6), 'fluid': M('#bfe0ff', 'glass', a=0.8), 'wheel': RUBBER, 'tube': M('#f4f2ea')}
    c = [C('x1', [3, 0.8, 7.6], [13, 1.4, 8.4], 'pole'), C('x2', [7.6, 0.8, 3], [8.4, 1.4, 13], 'pole')] + \
        [C(f'w{i}', [x, 0, z], [x + 1.2, 0.8, z + 1.2], 'wheel') for i, (x, z) in enumerate(((2.4, 7.4), (12.4, 7.4), (7.4, 2.4), (7.4, 12.4)))] + \
        [C('pole', [7.6, 1.4, 7.6], [8.4, 15.6, 8.4], 'pole'), C('hook', [5, 15, 7.7], [11, 15.5, 8.3], 'pole'), C('bag', [4.6, 10.5, 7.2], [7.4, 14.6, 8.8], 'bag'),
         C('fluid', [4.8, 10.6, 7.3], [7.2, 12.6, 8.7], 'fluid'), C('tube', [5.8, 4, 7.9], [6.2, 10.5, 8.1], 'tube')]
    add('iv_stand', 'IV Drip Stand', 'HEAL', '', 'Medical & Gym', rec([' G ', ' I ', 'III'], {'G': I('minecraft:glass_bottle')}), mats, c)
    mats = {'box': WHITE, 'cross': M('#e03a3a'), 'latch': CHROME}
    c = [C('box', [2.5, 3, 12], [13.5, 12, 16], 'box'), C('cv', [7, 4.5, 11.8], [9, 10.5, 12], 'cross'), C('ch', [5, 6.5, 11.8], [11, 8.5, 12], 'cross'),
         C('latch', [7.2, 11.4, 11.6], [8.8, 12.2, 12], 'latch')]
    add('first_aid_kit', 'First-Aid Kit', 'HEAL', 'n', 'Medical & Gym', shapeless([I('minecraft:paper'), I('minecraft:string'), I('minecraft:dye', 1), I('minecraft:speckled_melon')]), mats, c)
    mats = {'frame': CHROME, 'seat': M('#3f6fb5', 'fabric'), 'tyre': RUBBER, 'hub': M('#9aa0a6', 'metal')}
    c = [C('seat', [3.5, 6, 4], [12.5, 7, 12], 'seat'), C('back', [3.5, 7, 12], [12.5, 15, 12.6], 'seat'), C('push', [3, 14.4, 12.6], [13, 15.0, 14], 'frame'),
         C('arm_l', [3, 9.5, 5], [3.6, 10.1, 12], 'frame'), C('arm_r', [12.4, 9.5, 5], [13, 10.1, 12], 'frame'), C('foot', [5, 2, 0.5], [11, 2.6, 3], 'frame'),
         C('fstem', [7.6, 2.6, 2], [8.4, 6, 3], 'frame')] + \
        cyl('wl', 2.4, 0, 4.8, 6.0, 9.0, 'tyre', axis='z', cy=4.8)[:0] + \
        [C('wheel_l', [1.6, 0, 6], [2.6, 10, 16], 'tyre', r=['x', 45, [2.1, 5, 11]]), C('wheel_l2', [1.6, 0, 6], [2.6, 10, 16], 'tyre'),
         C('wheel_r', [13.4, 0, 6], [14.4, 10, 16], 'tyre', r=['x', 45, [13.9, 5, 11]]), C('wheel_r2', [13.4, 0, 6], [14.4, 10, 16], 'tyre'),
         C('hub_l', [1.4, 4, 10], [2.8, 6, 12], 'hub'), C('hub_r', [13.2, 4, 10], [14.6, 6, 12], 'hub'), C('caster_l', [4, 0, 1.5], [5, 1.4, 3], 'tyre'),
         C('caster_r', [11, 0, 1.5], [12, 1.4, 3], 'tyre')]
    add('wheelchair', 'Wheelchair', 'SEAT', '', 'Medical & Gym', rec(['I W', 'IWI', 'R R'], {'W': I('minecraft:wool', 11), 'R': I('minecraft:dye', 0)}), mats, c)
    # punching bag on a stand (2 tall); the bag is a part that swings when punched
    mats = {'frame': M('#2b2d31', 'dark'), 'chain': CHROME, 'foot': RUBBER}
    c = [C('foot', [2, 0, 12], [14, 1, 16], 'foot'), C('post', [7, 1, 13.5], [9, 30, 15.5], 'frame'), C('arm', [7, 28.5, 7], [9, 30, 15.5], 'frame'),
         C('brace', [7.3, 24, 10.5], [8.7, 29, 11.5], 'frame', r=['x', 45, [8, 26.5, 12]]), C('chain', [7.8, 26, 7.8], [8.2, 28.5, 8.2], 'chain')]
    add('punching_bag', 'Punching Bag', 'BAG', 't', 'Medical & Gym', rec(['II ', 'ILW', 'II '], {'L': I('minecraft:leather'), 'W': I('minecraft:wool', 14)}), mats, c)
    part('punching_bag_bag', {'bag': M('#c8343a', 'fabric'), 'band': M('#2b2d31', 'dark'), 'cap': CHROME},
         cyl('bag', 8, 8, 3.2, 6, 25, 'bag') + [C('band1', [4.7, 9, 4.7], [11.3, 10, 11.3], 'band'), C('band2', [4.7, 21, 4.7], [11.3, 22, 11.3], 'band'),
                                               C('cap', [6.5, 25, 6.5], [9.5, 26, 9.5], 'cap')])
    mats = {'frame': M('#3a3d43', 'metal'), 'seat': RUBBER, 'accent': M('#ef7fbf'), 'screen': M('#7cd6a0'), 'pedal': CHROME}
    c = [C('base_f', [3, 0, 1], [13, 1, 3], 'frame'), C('base_b', [3, 0, 13], [13, 1, 15], 'frame'), C('spine', [7, 1, 2], [9, 3, 14], 'frame'),
         C('post_s', [7.2, 3, 10], [8.8, 9, 11.6], 'frame'), C('seat', [5.5, 9, 8.5], [10.5, 10.4, 13], 'seat'), C('flywheel', [7.0, 2, 1.5], [9.0, 9, 8.5], 'accent', r=['x', 45, [8, 5.5, 5]]),
         C('post_h', [7.2, 3, 2.5], [8.8, 13, 4.0], 'frame'), C('bars', [3.5, 13, 2.5], [12.5, 14, 3.5], 'seat'), C('screen', [6, 13.5, 3.5], [10, 15.5, 4.5], 'screen'),
         C('crank', [5, 4.5, 6.5], [11, 5.5, 7.5], 'pedal'), C('pl', [4, 4, 6], [5.4, 5, 8], 'pedal'), C('pr', [10.6, 5, 6], [12, 6, 8], 'pedal')]
    add('exercise_bike', 'Exercise Bike', 'GYM', '', 'Medical & Gym', rec(['  I', 'WII', 'IRI'], {'W': I('minecraft:wool', 15)}), mats, c)
    mats = {'deck': M('#3a3d43', 'metal'), 'belt': M('#18181b', 'dark'), 'rail': CHROME, 'console': M('#2b2d31', 'dark'), 'screen': M('#7cd6a0'), 'accent': M('#ef7fbf')}
    c = [C('deck', [2, 0, 0], [14, 2.4, 16], 'deck'), C('belt', [3, 2.4, 0.5], [13, 2.8, 14], 'belt'), C('side_l', [2, 2.4, 0], [3, 3.2, 14], 'accent'),
         C('side_r', [13, 2.4, 0], [14, 3.2, 14], 'accent'), C('up_l', [2.4, 2.4, 13.6], [3.4, 15, 14.8], 'rail'), C('up_r', [12.6, 2.4, 13.6], [13.6, 15, 14.8], 'rail'),
         C('rail_l', [2.4, 11, 6], [3.2, 11.8, 14], 'rail'), C('rail_r', [12.8, 11, 6], [13.6, 11.8, 14], 'rail'), C('console', [3.4, 13, 12.6], [12.6, 16, 15], 'console'),
         C('screen', [5, 13.6, 12.4], [11, 15.4, 12.6], 'screen')]
    add('treadmill', 'Treadmill', 'GYM', '', 'Medical & Gym', rec(['  I', 'III', 'RXR'], {}), mats, c)


# ================================================================== garden / outdoor
def growpot(bid, name, recipe, pot_cubes, mats, plant, cat='Garden & Outdoor', flags=''):
    """4 growth stages: <bid> (just planted), _s1, _s2, _s3 (ripe). plant(stage) -> cubes"""
    m = dict(mats)
    add(bid, name, 'GROWPOT', flags, cat, recipe, m, pot_cubes + plant(0), state='grow')
    for s in (1, 2, 3): spec(f'{bid}_s{s}', m, pot_cubes + plant(s), 8)


def garden():
    # trampoline
    mats = {'frame': M('#3f6fb5', 'metal'), 'mat': M('#1c1c20', 'dark'), 'pad': M('#7cc46a', 'fabric'), 'spring': CHROME}
    c = [C('pad_f', [0, 5, 0], [16, 6, 1.6], 'pad'), C('pad_b', [0, 5, 14.4], [16, 6, 16], 'pad'), C('pad_l', [0, 5, 1.6], [1.6, 6, 14.4], 'pad'),
         C('pad_r', [14.4, 5, 1.6], [16, 6, 14.4], 'pad'), C('mat', [1.6, 5.3, 1.6], [14.4, 5.6, 14.4], 'mat')] + \
        [C(f'leg{i}', [x, 0, z], [x + 1, 5, z + 1], 'frame') for i, (x, z) in enumerate(((1, 1), (14, 1), (1, 14), (14, 14)))] + \
        [C(f'sp{i}', [x, 5.2, 1.4], [x + 0.4, 5.5, 2.2], 'spring') for i, x in enumerate((4, 8, 12))]
    add('trampoline', 'Trampoline', 'BOUNCE', '', 'Garden & Outdoor', rec(['WSW', 'I I'], {'W': I('minecraft:wool', 5), 'S': I('minecraft:slime_ball')}), mats, c)
    mats = {'wood': M('#a8693c', 'wood'), 'iron': M('#2b2d31', 'dark')}
    c = [C(f'slat{i}', [0.5, 7, z], [31.5, 7.8, z + 1.6], 'wood') for i, z in enumerate((3, 5, 7, 9, 11))] + \
        [C(f'back{i}', [0.5, y, 12.6], [31.5, y + 1.6, 13.4], 'wood') for i, y in enumerate((9.5, 11.8, 14.1))] + \
        [C(f'side{k}', [x, 0, 2.5], [x + 1.2, 8, 13.5], 'iron') for k, x in enumerate((1.5, 15.4, 29.3))] + \
        [C(f'bp{k}', [x, 8, 13.4], [x + 1.2, 16, 14], 'iron') for k, x in enumerate((1.5, 15.4, 29.3))] + \
        [C(f'arm{k}', [x, 10, 3], [x + 1.2, 10.8, 13], 'iron') for k, x in enumerate((1.5, 29.3))]
    add('park_bench', 'Park Bench', 'SEAT', 'w', 'Garden & Outdoor', rec(['PPP', 'PPP', 'I I'], {}), mats, c)
    mats = {'frame': M('#f4f2ea'), 'seat': M('#c9965c', 'wood'), 'cush': M('#9fd3c7', 'fabric'), 'chain': CHROME}
    c = [C('post_l1', [0.5, 0, 0.5], [1.5, 16, 1.5], 'frame', r=['x', 22.5, [1, 0, 1]]), C('post_l2', [0.5, 0, 14.5], [1.5, 16, 15.5], 'frame', r=['x', -22.5, [1, 0, 15]]),
         C('post_r1', [30.5, 0, 0.5], [31.5, 16, 1.5], 'frame', r=['x', 22.5, [31, 0, 1]]), C('post_r2', [30.5, 0, 14.5], [31.5, 16, 15.5], 'frame', r=['x', -22.5, [31, 0, 15]]),
         C('top', [0, 15, 7.4], [32, 16, 8.6], 'frame'), C('seat', [4, 5, 3], [28, 6, 12], 'seat'), C('back', [4, 6, 11], [28, 12, 12], 'seat'),
         C('cush', [4.5, 6, 3.5], [27.5, 7, 11], 'cush'), C('ch1', [5, 6, 7.8], [5.4, 15, 8.2], 'chain'), C('ch2', [26.6, 6, 7.8], [27, 15, 8.2], 'chain')]
    add('porch_swing', 'Porch Swing', 'SEAT', 'w', 'Garden & Outdoor', rec(['III', 'PWP', 'I I'], {'W': I('minecraft:wool', 9)}), mats, c)
    mats = {'wood': M('#b9874f', 'wood'), 'wood2': M('#a37444', 'wood'), 'cloth': M('#e05a5a', 'fabric'), 'cloth2': M('#f4f2ea', 'fabric')}
    c = [C('top', [0, 10.5, 4], [32, 11.5, 12], 'wood'), C('bench_f', [0, 6, 0], [32, 7, 3], 'wood2'), C('bench_b', [0, 6, 13], [32, 7, 16], 'wood2')] + \
        [C(f'cl{i}', [i * 4, 11.5, 4], [i * 4 + 4, 11.6, 12], 'cloth' if i % 2 else 'cloth2') for i in range(8)] + \
        [C(f'leg{k}{s}', [x, 0, 1], [x + 1, 10.5, 15], 'wood', r=['x', 22.5 if s else -22.5, [x + 0.5, 5, 8]]) for k, x in enumerate((2, 29)) for s in (0, 1)]
    add('picnic_table', 'Picnic Table', 'SHELF', 'w', 'Garden & Outdoor', rec(['WWW', 'PPP', 'P P'], {'W': I('minecraft:wool', 14)}), mats, c,
        spots=[flat(6, 11.6, 8, 5), flat(13, 11.6, 8, 5), flat(19, 11.6, 8, 5), flat(26, 11.6, 8, 5)])
    mats = {'post': M('#f4f2ea', 'wood'), 'box': M('#2f3f5e', 'metal'), 'flag': M('#e03a3a')}
    c = [C('post', [7, 0, 7], [9, 9, 9], 'post'), C('plate', [5.5, 9, 3], [10.5, 9.6, 13], 'post'), C('box', [5, 9.6, 2.5], [11, 13.5, 13.5], 'box'),
         C('arch', [5.6, 13.5, 2.5], [10.4, 14.6, 13.5], 'box'), C('door', [5, 9.6, 2.2], [11, 14, 2.5], 'box'), C('knob', [7.6, 13.4, 1.8], [8.4, 14.0, 2.2], 'post'),
         C('pivot', [11, 11, 9], [11.6, 11.8, 9.8], 'flag')]
    add('mailbox', 'Mailbox', 'MAILBOX', '', 'Garden & Outdoor', rec([' I ', 'ICI', ' P '], {}), mats, c, slots=9, state='mail')
    spec('mailbox_flagup', {'flag': M('#e03a3a')}, [C('arm', [11.2, 11, 9.1], [11.6, 16.5, 9.6], 'flag'), C('flag', [11.2, 14.5, 9.6], [11.6, 16.5, 12.4], 'flag')], 8)
    spec('mailbox_flagdown', {'flag': M('#e03a3a')}, [C('arm', [11.2, 11.1, 3.5], [11.6, 11.6, 9.6], 'flag'), C('flag', [11.2, 11.1, 2.6], [11.6, 13.1, 5.4], 'flag')], 8)
    mats = {'stone': STONE, 'stone2': M('#b2b0a9', 'granite', c2='#8e8c86', c3='#cfcdc6'), 'water': WATER}
    c = [C('foot', [4, 0, 4], [12, 1.5, 12], 'stone')] + cyl('ped', 8, 8, 1.8, 1.5, 9, 'stone2') + \
        [C('bowl', [1.5, 9, 1.5], [14.5, 10.5, 14.5], 'stone'), C('rf', [1, 10.5, 1], [15, 12, 2], 'stone2'), C('rb', [1, 10.5, 14], [15, 12, 15], 'stone2'),
         C('rl', [1, 10.5, 2], [2, 12, 14], 'stone2'), C('rr', [14, 10.5, 2], [15, 12, 14], 'stone2'), C('water', [2, 10.5, 2], [14, 11.4, 14], 'water'),
         C('bird', [11, 12, 12], [12.6, 13.4, 13.8], 'stone2')]
    add('bird_bath', 'Bird Bath', 'DISPENSER', 'g', 'Garden & Outdoor', rec(['S S', 'SSS', ' S '], {'S': I('minecraft:stone')}), mats, c)
    mats = {'hat': M('#d8343a', 'fabric'), 'face': M('#f2c9a8'), 'beard': M('#f4f2ea', 'fabric'), 'coat': M('#3f6fb5', 'fabric'), 'boot': M('#4a3322', 'dark'), 'eye': M('#1b1b1f', 'dark')}
    c = [C('boots', [5, 0, 6], [11, 1.5, 11], 'boot'), C('coat', [5, 1.5, 6.5], [11, 7, 10.5], 'coat'), C('belt', [4.8, 4, 6.3], [11.2, 4.8, 10.7], 'boot'),
         C('beard', [5.6, 5, 5.8], [10.4, 9, 7.5], 'beard'), C('face', [5.6, 8, 6.4], [10.4, 10.6, 10], 'face'), C('nose', [7.4, 8.6, 5.8], [8.6, 9.8, 6.4], 'face'),
         C('hat', [5.2, 10.6, 6.2], [10.8, 12.6, 10.2], 'hat'), C('hat2', [6.2, 12.6, 7.2], [9.8, 14.6, 9.4], 'hat'), C('hat3', [7.2, 14.6, 7.8], [8.8, 16, 8.8], 'hat'),
         C('eye_l', [6.4, 9.6, 6.3], [7.2, 10.2, 6.4], 'eye'), C('eye_r', [8.8, 9.6, 6.3], [9.6, 10.2, 6.4], 'eye')]
    add('garden_gnome', 'Garden Gnome', 'PLUSH', '', 'Garden & Outdoor', shapeless([I('minecraft:clay_ball'), I('minecraft:clay_ball'), I('minecraft:dye', 1), I('minecraft:dye', 4)]), mats, c)
    mats = {'pink': M('#ff6fae', 'porcelain'), 'beak': M('#2b2b31', 'dark'), 'leg': M('#4a4d52', 'metal')}
    c = [C('leg1', [7.6, 0, 7.6], [8.0, 8, 8.0], 'leg'), C('leg2', [8.4, 0, 8.2], [8.8, 7, 8.6], 'leg'), C('body', [5, 8, 6], [11, 11.5, 12], 'pink'),
         C('tail', [7, 9.5, 12], [9, 11, 14], 'pink'), C('neck', [7.4, 11, 5.5], [8.6, 15, 6.7], 'pink', r=['x', 22.5, [8, 11, 6]]),
         C('head', [7, 14.2, 3.6], [9, 16, 5.8], 'pink'), C('beak', [7.5, 14, 2.4], [8.5, 15, 3.6], 'beak')]
    add('lawn_flamingo', 'Lawn Flamingo', 'PLUSH', '', 'Garden & Outdoor', shapeless([I('minecraft:dye', 9), I('minecraft:iron_ingot'), I('minecraft:feather')]), mats, c)
    mats = {'stone': STONE, 'log': M('#6b4730', 'wood'), 'ash': M('#3a3a3c', 'dark')}
    c = [C('ring_f', [1, 0, 1], [15, 3, 3], 'stone'), C('ring_b', [1, 0, 13], [15, 3, 15], 'stone'), C('ring_l', [1, 0, 3], [3, 3, 13], 'stone'),
         C('ring_r', [13, 0, 3], [15, 3, 13], 'stone'), C('ash', [3, 0, 3], [13, 1, 13], 'ash'), C('log1', [4, 1, 7], [12, 2.6, 9], 'log', r=['y', 45, [8, 1.8, 8]]),
         C('log2', [4, 1, 7], [12, 2.6, 9], 'log', r=['y', -45, [8, 1.8, 8]]), C('log3', [7, 2.4, 4], [9, 4, 12], 'log')]
    add('fire_pit', 'Stone Fire Pit', 'FIREPLACE', '', 'Garden & Outdoor', rec(['SLS', 'S S', 'SSS'], {'S': I('minecraft:cobblestone'), 'L': I('minecraft:log')}), mats, c)
    # growing pots
    pot = [C('pot', [4, 0, 4], [12, 6, 12], 'pot'), C('rim', [3.5, 6, 3.5], [12.5, 7, 12.5], 'pot'), C('soil', [4.5, 6, 4.5], [11.5, 6.8, 11.5], 'soil')]
    pm = {'pot': POT, 'soil': SOIL, 'leaf': LEAF, 'leaf2': LEAF2, 'stake': WOODL, 'fruit': M('#e2352f'), 'green': M('#7cc46a'), 'flower': M('#fff4fa')}

    def tomato(s):
        h = [8, 10.5, 13, 15.5][s]
        c = [C('stake', [7.6, 6.8, 9.4], [8.2, 15.8, 10.0], 'stake'), C('stem', [7.6, 6.8, 7.6], [8.4, h, 8.4], 'leaf')]
        for i in range(s + 1):
            y = 8 + i * 2.4
            c += [C(f'l{i}a', [5, y, 6.5], [11, y + 0.8, 9.5], 'leaf2' if i % 2 else 'leaf'), C(f'l{i}b', [6.5, y + 1, 5], [9.5, y + 1.8, 11], 'leaf')]
        if s >= 2:
            col = 'fruit' if s == 3 else 'green'
            c += [C('t1', [5.2, 9.5, 5.4], [6.8, 11.1, 7.0], col), C('t2', [9.4, 11, 8.6], [11, 12.6, 10.2], col), C('t3', [6.4, 12.6, 9.4], [8, 14.2, 11], col)]
        return c
    growpot('pot_tomato', 'Potted Tomato Plant', shapeless([I('minecraft:flower_pot'), I('minecraft:dirt'), I('minecraft:wheat_seeds'), I('minecraft:dye', 1)]), pot, pm, tomato)
    pm2 = dict(pm, fruit=M('#e8304a'), flower=M('#ffffff'))

    def straw(s):
        c = []
        n = [2, 4, 6, 6][s]
        for i in range(n):
            a = i * 2 * math.pi / max(1, n)
            x, z = 8 + math.cos(a) * 2.2, 8 + math.sin(a) * 2.2
            c.append(C(f'lf{i}', [x - 1.3, 6.8, z - 1.3], [x + 1.3, 7.6 + s * 0.6, z + 1.3], 'leaf' if i % 2 else 'leaf2'))
        if s == 2: c += [C('fl1', [5, 8.6, 9], [6.2, 9.2, 10.2], 'flower'), C('fl2', [10, 8.6, 6], [11.2, 9.2, 7.2], 'flower')]
        if s == 3: c += [C(f'b{i}', [x, 5.0, z], [x + 1.4, 6.6, z + 1.4], 'fruit') for i, (x, z) in enumerate(((3, 7), (11.6, 8), (7, 2.8), (8, 11.8)))]
        return c
    growpot('pot_strawberry', 'Potted Strawberries', shapeless([I('minecraft:flower_pot'), I('minecraft:dirt'), I('minecraft:wheat_seeds'), I('minecraft:sugar')]), pot, pm2, straw)
    pm3 = dict(pm, fruit=M('#ff5fa2'), flower=M('#ffd23f'), green=M('#8f6bd6'))

    def flowers(s):
        c = []
        for i, (x, z) in enumerate(((6, 6), (10, 6.5), (7.5, 10), (5.2, 9.5), (10.3, 9.8))):
            h = 7 + [0.8, 2.5, 4.5, 5.5][s] * (1 - 0.15 * (i % 2))
            c.append(C(f'st{i}', [x - 0.2, 6.8, z - 0.2], [x + 0.2, h, z + 0.2], 'leaf'))
            if s >= 1: c.append(C(f'lf{i}', [x - 0.9, 7.5, z - 0.2], [x + 0.9, 8.1, z + 0.2], 'leaf2'))
            if s >= 2: c.append(C(f'bl{i}', [x - 0.8, h, z - 0.8], [x + 0.8, h + (1.6 if s == 3 else 0.8), z + 0.8], ['fruit', 'flower', 'green'][i % 3] if s == 3 else 'leaf2'))
        return c
    growpot('pot_flowers', 'Big Flower Pot', shapeless([I('minecraft:flower_pot'), I('minecraft:dirt'), I('minecraft:red_flower'), I('minecraft:yellow_flower')]), pot, pm3, flowers)
    box = [C('box', [0, 0, 10], [16, 4, 16], 'pot'), C('lip', [0, 4, 9.6], [16, 4.6, 16], 'pot'), C('soil', [0.6, 4, 10.6], [15.4, 4.4, 15.4], 'soil'),
           C('brk_l', [2, -2, 15], [3, 0.5, 16], 'stake'), C('brk_r', [13, -2, 15], [14, 0.5, 16], 'stake')]

    def boxflowers(s):
        c = []
        for i in range(6):
            x, z = 1.5 + i * 2.5, 12.2 + (i % 2) * 1.6
            h = 4.4 + [0.6, 2, 3.6, 4.4][s]
            c.append(C(f'st{i}', [x, 4.4, z], [x + 0.4, h, z + 0.4], 'leaf'))
            if s >= 1: c.append(C(f'lf{i}', [x - 0.6, 4.4, z - 0.6], [x + 1.0, 5.4, z + 1.0], 'leaf2'))
            if s >= 2: c.append(C(f'bl{i}', [x - 0.5, h, z - 0.5], [x + 0.9, h + (1.4 if s == 3 else 0.7), z + 0.9], ['fruit', 'flower', 'green'][i % 3] if s == 3 else 'leaf2'))
        return c
    growpot('flower_box', 'Window Flower Box', shapeless([I('minecraft:planks'), I('minecraft:planks'), I('minecraft:dirt'), I('minecraft:red_flower')]), box, dict(pm3, pot=M('#f4f2ea', 'wood')), boxflowers, flags='n')


# ================================================================== holidays
def holidays():
    mats = {'pot': M('#c8343a'), 'trunk': M('#6b4730', 'wood'), 'tree': M('#2f7a3a', 'fabric'), 'tree2': M('#3d8f46', 'fabric'), 'star': M('#e7c34a'),
            'bulb1': M('#c4313a'), 'bulb2': M('#2f6fd6'), 'bulb3': M('#e7c34a'), 'bulb4': M('#d64fb0'), 'snow': M('#ffffff', 'fabric')}
    c = [C('pot', [5, 0, 5], [11, 3, 11], 'pot'), C('trunk', [7.2, 3, 7.2], [8.8, 5, 8.8], 'trunk')]
    tiers = [(5, 1.5, 10), (10, 3, 8), (15, 4.5, 6), (20, 6, 4), (24.5, 7, 2.2)]
    for i, (y, inset, h) in enumerate(tiers):
        c.append(C(f't{i}', [inset, y, inset], [16 - inset, y + h * 0.75, 16 - inset], 'tree' if i % 2 == 0 else 'tree2'))
        c.append(C(f't{i}r', [inset + 1, y + 0.5, inset + 1], [15 - inset, y + h * 0.75 - 0.3, 15 - inset], 'tree2' if i % 2 == 0 else 'tree', r=['y', 45, [8, y, 8]]))
        c.append(C(f'sn{i}', [inset + 0.6, y + h * 0.75, inset + 0.6], [16 - inset - 0.6, y + h * 0.75 + 0.3, 16 - inset - 0.6], 'snow'))
    c += [C('star', [7, 27.5, 7.6], [9, 30.5, 8.4], 'star'), C('star2', [6.4, 28.3, 7.6], [9.6, 29.5, 8.4], 'star')]
    k = 0
    for i, (y, inset, h) in enumerate(tiers[:-1]):
        for x, z in ((inset - 0.3, 8), (16 - inset - 0.5, 7), (8, inset - 0.3), (7, 16 - inset - 0.5)):
            m = f'bulb{k % 4 + 1}'; k += 1
            c.append(C(f'o{k}', [x, y + 1.2, z], [x + 0.8, y + 2.0, z + 0.8], m))
    add('christmas_tree', 'Christmas Tree', 'XTREE', 't', 'Holidays', rec([' L ', 'SSS', 'SCS'], {'S': I('minecraft:sapling', 1), 'L': I('minecraft:glowstone')}), mats, c,
        slots=27, lit={'star': '#fff27a', 'bulb1': '#ff4d5a', 'bulb2': '#4f9bff', 'bulb3': '#ffe36a', 'bulb4': '#ff6fd0'})
    for col, nm, box, rib, dye in (('red', 'Red', '#c8343a', '#f3d36a', 1), ('pink', 'Pink', '#f49cc2', '#ffffff', 9)):
        mats = {'box': M(box, 'paint'), 'rib': M(rib, 'fabric')}
        c = [C('box', [3, 0, 3], [13, 8, 13], 'box'), C('lid', [2.6, 8, 2.6], [13.4, 9.4, 13.4], 'box'), C('rv', [7.2, 0, 2.5], [8.8, 9.6, 13.5], 'rib'),
             C('rh', [2.5, 0, 7.2], [13.5, 9.6, 8.8], 'rib'), C('bow1', [5, 9.4, 7], [8, 11.4, 9], 'rib', r=['z', -22.5, [8, 9.5, 8]]),
             C('bow2', [8, 9.4, 7], [11, 11.4, 9], 'rib', r=['z', 22.5, [8, 9.5, 8]]), C('knot', [7.2, 9.4, 7.2], [8.8, 10.6, 8.8], 'rib')]
        add(f'present_{col}', f'{nm} Gift Box', 'PRESENT', '', 'Holidays', shapeless([I('minecraft:chest'), I('minecraft:paper'), I('minecraft:dye', dye), I('minecraft:string')]), mats, c, slots=9)
    mats = {'snow': M('#ffffff', 'fabric'), 'coal': M('#1b1b1f', 'dark'), 'carrot': M('#ff8a1e'), 'scarf': M('#e0303a', 'fabric'), 'hat': M('#222226', 'dark'), 'stick': M('#6b4730', 'wood')}
    c = [C('b1', [3.5, 0, 3.5], [12.5, 7, 12.5], 'snow'), C('b2', [4.8, 7, 4.8], [11.2, 12, 11.2], 'snow'), C('b3', [5.6, 12, 5.6], [10.4, 16, 10.4], 'snow'),
         C('scarf', [4.6, 11.4, 4.6], [11.4, 12.6, 11.4], 'scarf'), C('tail', [9.6, 8.6, 4.2], [11, 11.4, 4.8], 'scarf'),
         C('nose', [7.6, 13.4, 3.4], [8.4, 14.2, 5.6], 'carrot'), C('e1', [6.6, 14.4, 5.4], [7.4, 15.2, 5.6], 'coal'), C('e2', [8.6, 14.4, 5.4], [9.4, 15.2, 5.6], 'coal'),
         C('btn1', [7.6, 9, 4.6], [8.4, 9.8, 4.8], 'coal'), C('btn2', [7.6, 4.5, 3.3], [8.4, 5.3, 3.5], 'coal'),
         C('arm_l', [0.5, 9.4, 7.6], [4.8, 10, 8.2], 'stick', r=['z', 22.5, [4.8, 9.7, 7.9]]), C('arm_r', [11.2, 9.4, 7.6], [15.5, 10, 8.2], 'stick', r=['z', -22.5, [11.2, 9.7, 7.9]])]
    add('snowman', 'Snowman', 'PLUSH', '', 'Holidays', shapeless([I('minecraft:snow'), I('minecraft:snow'), I('minecraft:carrot'), I('minecraft:coal')]), mats, c)
    mats = {'g1': M('#2f7a3a', 'fabric'), 'g2': M('#3d8f46', 'fabric'), 'bow': M('#e0303a', 'fabric'), 'berry': M('#c4313a'), 'gold': GOLD}
    c = []
    for i in range(12):
        a = i * math.pi / 6
        x, y = 8 + math.cos(a) * 5, 8 + math.sin(a) * 5
        c.append(C(f'w{i}', [x - 1.6, y - 1.6, 14.4 + (i % 2) * 0.3], [x + 1.6, y + 1.6, 15.9], 'g1' if i % 2 else 'g2', r=['z', 45 if i % 2 else 22.5, [x, y, 15]]))
        if i % 3 == 0: c.append(C(f'b{i}', [x - 0.5, y - 0.5, 14.0], [x + 0.5, y + 0.5, 14.4], 'berry'))
    c += [C('bow_l', [5.4, 1.8, 13.8], [8, 3.8, 14.6], 'bow'), C('bow_r', [8, 1.8, 13.8], [10.6, 3.8, 14.6], 'bow'), C('knot', [7.3, 2.2, 13.6], [8.7, 3.4, 14.4], 'gold'),
          C('tail_l', [6.4, 0, 14.0], [7.4, 2.2, 14.4], 'bow'), C('tail_r', [8.6, 0, 14.0], [9.6, 2.2, 14.4], 'bow')]
    add('wreath', 'Holiday Wreath', 'DECOR', 'n', 'Holidays', shapeless([I('minecraft:leaves'), I('minecraft:leaves'), I('minecraft:leaves'), I('minecraft:dye', 1)]), mats, c)
    mats = {'red': M('#d8343a', 'fabric'), 'cuff': M('#ffffff', 'fabric'), 'hook': GOLD}
    c = [C('leg', [6, 3, 14], [10, 13, 15.8], 'red'), C('foot', [3, 1, 14], [10, 4.5, 15.8], 'red'), C('toe', [2.4, 1.4, 14.1], [3.2, 4, 15.7], 'red'),
         C('cuff', [5.4, 12, 13.6], [10.6, 15, 15.9], 'cuff'), C('hook', [7.6, 15, 15.4], [8.4, 16, 16], 'hook')]
    add('stocking', 'Holiday Stocking', 'STORAGE', 'n', 'Holidays', shapeless([I('minecraft:wool', 14), I('minecraft:wool', 14), I('minecraft:wool', 0)]), mats, c, slots=3)
    mats = {'wicker': M('#d9b07a', 'fabric'), 'grass': M('#8ed46a', 'fabric'), 'e1': M('#f7a9c8'), 'e2': M('#a8d8ff'), 'e3': M('#fff0a0'), 'bow': M('#b48fe0', 'fabric')}
    c = [C('base', [3.5, 0, 4.5], [12.5, 5, 11.5], 'wicker'), C('rim', [3.2, 5, 4.2], [12.8, 5.8, 11.8], 'wicker'), C('grass', [4, 5, 5], [12, 5.6, 11], 'grass'),
         C('egg1', [5, 5.3, 6], [7, 7.8, 8], 'e1'), C('egg2', [7.6, 5.3, 7.2], [9.6, 8, 9.2], 'e2'), C('egg3', [9.8, 5.3, 5.6], [11.6, 7.6, 7.6], 'e3'),
         C('h_l', [7.5, 5.8, 4.4], [8.5, 12, 5.2], 'wicker'), C('h_r', [7.5, 5.8, 10.8], [8.5, 12, 11.6], 'wicker'), C('h_t', [7.5, 12, 4.4], [8.5, 12.8, 11.6], 'wicker'),
         C('bow', [7.0, 10.6, 3.8], [9.0, 12, 4.6], 'bow')]
    add('easter_basket', 'Easter Basket', 'STORAGE', '', 'Holidays', shapeless([I('minecraft:wheat'), I('minecraft:wheat'), I('minecraft:egg'), I('minecraft:dye', 9)]), mats, c, slots=9)


# ================================================================== food items made by the new machines / pots
FOOD = [('fries', 'Fries'), ('popcorn', 'Popcorn'), ('juice', 'Fresh Juice'), ('waffle', 'Waffle'), ('tomato', 'Tomato'), ('strawberry', 'Strawberry')]


def foods():
    spec('fries', {'box': M('#e0303a'), 'fry': M('#f6cf55')}, [C('box', [5, 0, 6], [11, 6, 10], 'box')] +
         [C(f'f{i}', [5.5 + i * 1.1, 5, 7 + (i % 2)], [6.3 + i * 1.1, 9 + (i % 3), 7.8 + (i % 2)], 'fry') for i in range(5)], 6)
    spec('popcorn', {'tub': M('#ffffff'), 'str': M('#e0303a'), 'corn': M('#fff2c6', 'granite', c2='#f7d36a', c3='#ffffff')},
         [C('tub', [5, 0, 5], [11, 7, 11], 'tub'), C('s1', [6.5, 0, 4.9], [7.5, 7, 5], 'str'), C('s2', [8.5, 0, 4.9], [9.5, 7, 5], 'str'), C('corn', [5.3, 7, 5.3], [10.7, 9, 10.7], 'corn')], 6)
    spec('juice', {'glass': M('#f2fbff', 'glass', a=0.5), 'juice': M('#ff9d2e'), 'straw': M('#ef7fbf')},
         [C('glass', [6, 0, 6], [10, 8, 10], 'glass'), C('juice', [6.3, 0.2, 6.3], [9.7, 6.5, 9.7], 'juice'), C('straw', [8.2, 5, 7.6], [8.8, 11, 8.2], 'straw')], 6)
    spec('waffle', {'w': M('#e0a24a'), 'w2': M('#c9822c'), 'butter': M('#fff0a0')},
         [C('w', [3, 0, 3], [13, 1.5, 13], 'w')] + [C(f'g{i}', [3.5 + i * 2.5, 1.5, 3.5], [4.0 + i * 2.5, 1.7, 12.5], 'w2') for i in range(4)] + [C('butter', [7, 1.5, 7], [9, 2.3, 9], 'butter')], 6)
    spec('tomato', {'red': M('#e2352f'), 'green': M('#3f8a3a')}, [C('t', [4.5, 0, 4.5], [11.5, 6, 11.5], 'red'), C('t45', [5, 0.5, 5], [11, 5.5, 11], 'red', r=['y', 45, [8, 3, 8]]),
                                                               C('leaf', [6.5, 6, 6.5], [9.5, 6.6, 9.5], 'green'), C('stem', [7.6, 6.6, 7.6], [8.4, 7.6, 8.4], 'green')], 6)
    spec('strawberry', {'red': M('#e8304a'), 'seed': M('#ffe27a'), 'green': M('#3f8a3a')},
         [C('b', [5, 1, 5], [11, 7, 11], 'red'), C('tip', [6.5, 0, 6.5], [9.5, 1, 9.5], 'red'), C('s1', [6, 4, 4.9], [6.6, 4.6, 5], 'seed'), C('s2', [9, 2.5, 4.9], [9.6, 3.1, 5], 'seed'),
          C('leaf', [5, 7, 5], [11, 7.6, 11], 'green'), C('stem', [7.6, 7.6, 7.6], [8.4, 8.6, 8.4], 'green')], 6)
    b2.ITEMS.extend(FOOD)
    for i, _ in FOOD: b2.CATEGORY[i] = 'Small Appliances'


for fn in (blinds, fans, lights, electronics, kitchen, bathroom, plushies, office_store, medical_gym, garden, holidays, foods):
    fn()

b2.TIPS.update({
    'blind': 'Right-click: raise / lower (joined blinds move together). Sneak + right-click: tilt the slats or draw the curtains. Redstone: powered = raised.',
    'fan': 'Right-click: on/off (redstone works too). Sneak + right-click: its light, if it has one. Blows items and mobs around!',
    'light': 'Right-click: on/off. Sneak + right-click: dimmer (100/75/50/25%). A redstone signal sets the brightness.',
    'radio': 'Right-click with a music disc to play it, empty hand to stop and get the disc back.',
    'dispenser': 'Fills bottles and buckets with water. Empty hand: a refreshing sip.',
    'vendor': 'Pay it: vending machine takes an emerald or gold nugget, gumballs an iron nugget, the claw machine a gold nugget (win a plushie!).',
    'mailbox': 'Your mail. The red flag goes up when there is something inside. Sneak + right-click to peek.',
    'plush': 'Squeeze it! Sneak + empty hand for a hug.',
    'bounce': 'Jump on it: it keeps you bouncing and takes all fall damage away. Sneak to stop bouncing.',
    'gym': 'Exercise bike: sit and pedal. Treadmill: right-click to start, then walk on it. Workouts give Speed and Jump Boost (and make you hungry).',
    'bag': 'Punch it! 5 good hits gives you Strength.',
    'growpot': 'Grows by itself (bone meal helps). Right-click when ripe to harvest.',
    'xtree': 'Empty hand: lights on/off. Sneak or holding something: the presents underneath (27 slots).',
    'present': 'Put a gift inside, then break it: it keeps what is inside, wrapped. Place it and open it!',
    'heal': 'Patch yourself up. Each one can be used every 2 minutes.',
    'board': 'Right-click with a Book & Quill (or a signed book) to write its first page on the board. Sneak + empty hand wipes it.',
    'digiclock': 'Shows the game time. Sneak + right-click: 12 / 24 hour.',
    'register': 'Ka-ching! A 9-slot till.',
    'fryer': 'Potatoes → fries. Raw meat or fish → fried.', 'popcorn': 'Wheat seeds → popcorn.',
    'juicer': 'Fruit + a glass bottle → fresh juice (Speed + Regeneration).', 'icemaker': 'Water bucket → ice. Ice → packed ice.',
    'waffle': 'Wheat + an egg → waffle.', 'slowcooker': 'Veggies, mushrooms or meat + a bowl → stew.', 'mixer': 'Wheat + cocoa beans → 8 cookies.',
    'fries': 'Hot and salty.', 'popcorn_item': 'Movie night!', 'juice': 'Speed + Regeneration.', 'waffle_item': 'Golden and fluffy.',
})


def after(A, w):
    """blockstates for this batch (gen_assets.py calls it last)"""
    rot = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
    for bid, how in STATES.items():
        parts = []
        for fac, y in rot.items():
            def P(when, model):
                parts.append({"when": dict({"facing": fac}, **when), "apply": {"model": f"pridefurniture:{model}", "y": y}})
            if how in ('blind', 'roller', 'curtain'):
                for cnt, role in (('none', ''), ('granite', '_b'), ('marble', '_t'), ('butcher', '_m')):
                    top = role in ('', '_t')
                    if how == 'blind':
                        P({"counter": cnt, "on": "false", "dim": "false"}, bid + role)
                        P({"counter": cnt, "on": "false", "dim": "true"}, bid + '_tilt' + role)
                    else: P({"counter": cnt, "on": "false"}, bid + role)
                    if top: P({"counter": cnt, "on": "true"}, bid + '_up')
                    elif how == 'curtain': P({"counter": cnt, "on": "true"}, bid + '_up_m')
            elif how == 'grow':
                P({"on": "false", "dim": "false"}, bid); P({"on": "true", "dim": "false"}, bid + '_s1')
                P({"on": "false", "dim": "true"}, bid + '_s2'); P({"on": "true", "dim": "true"}, bid + '_s3')
            elif how == 'mail':
                P({}, bid); P({"on": "true"}, 'mailbox_flagup'); P({"on": "false"}, 'mailbox_flagdown')
            elif how == 'fan':
                P({}, bid)
                if bid in LIT: P({"dim": "true"}, bid + '_lit')
            else:   # lit
                P({}, bid); P({"on": "true"}, bid + '_lit')
        w(f'{A}/blockstates/{bid}.json', {"multipart": parts})
    with open(f'{A}/batch3.txt', 'w') as fh: fh.write('\n'.join(OURS) + '\n')


if __name__ == '__main__':
    print(len(OURS), 'blocks;', len([s for s in b2.SPECS if s in OURS or s.startswith(tuple(OURS))]), 'specs')
