"""Batch 2, sections C (bedroom) + D (office, garage, misc) for gen_assets.py.

- BLOCKS: the block table rows (id, name, kind, flags, slots); slots come from models-src/home-layout.json (specs_cd.py)
- split(): cuts each built model into the pieces the game swaps or moves: <id>__base (never changes), <id>__shut
  (the moving parts at rest), <id>__on / <id>__off (lamp glow, closed curtains, open umbrella), <id>__<part>
  (one drawer / door / lid, drawn moving by HomeRenderer); <id> itself stays the whole closed + off look (item icon)
- blockstate(): multipart that stitches those together from the facing / open / on properties
- recipes(), TIPS, CATEGORY; the layout ships as assets/pridefurniture/home.json for the Java side."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = ROOT + '/src/main/resources/assets/pridefurniture'
LAYOUT = json.load(open(ROOT + '/models-src/home-layout.json')) if os.path.exists(ROOT + '/models-src/home-layout.json') else {}

FIN_NAME = {'white': 'White', 'oak': 'Oak', 'walnut': 'Walnut', 'sage': 'Sage Green', 'navy': 'Navy', 'cherry': 'Cherry',
            'black': 'Black', 'shabby': 'Shabby-Chic White'}
FAB_NAME = {'pink': 'Pink', 'gray': 'Gray', 'navy': 'Navy', 'sage': 'Sage', 'pride': 'Pride Rainbow', 'white': 'White', 'cream': 'Cream'}
CASE = list(FIN_NAME)
BEDC = ['pink', 'gray', 'navy', 'sage', 'pride']


def slots(bid):
    L = LAYOUT.get(bid, {})
    n = sum(c['slots'] for c in L.get('comps', []))
    m = L.get('machine')
    if m == 'sewing': n = 3
    if m == 'grill': n = 9
    return n


ROWS = []
def row(bid, name, kind, flags):
    ROWS.append((bid, name, kind, flags, slots(bid)))

for c in BEDC:
    row(f'bed_single_{c}', f'{FAB_NAME[c]} Single Bed', 'BED', 'l')
    row(f'bed_double_{c}', f'{FAB_NAME[c]} Double Storage Bed', 'BED', 'wl')
    row(f'bed_queen_{c}', f'{FAB_NAME[c]} Queen Tufted Bed', 'BED', 'wl')
for w in ('oak', 'white'):
    for c in ('navy', 'pink'):
        row(f'bunk_bed_{w}_{c}', f'{FIN_NAME[w]} Bunk Bed ({FAB_NAME[c]})', 'BED', 'lt')
    row(f'loft_bed_{w}', f'{FIN_NAME[w]} Loft Bed with Desk', 'BED', 'lt')
row('canopy_bed_walnut', 'Walnut Canopy Bed', 'BED', 'wlt')
row('canopy_bed_white', 'White Canopy Bed', 'BED', 'wlt')
for f in CASE:
    row(f'nightstand_{f}', f'{FIN_NAME[f]} Nightstand', 'NIGHTSTAND', '')
    row(f'dresser_{f}', f'{FIN_NAME[f]} Dresser', 'CASEGOOD', 'w')
    row(f'dresser_mirror_{f}', f'{FIN_NAME[f]} Dresser with Mirror', 'CASEGOOD', 'wt')
    row(f'wardrobe_{f}', f'{FIN_NAME[f]} Wardrobe', 'WARDROBE', 'wt')
for f, n in (('white', 'White'), ('black', 'Black'), ('pink', 'Pink')):
    row(f'dressing_table_{f}', f'{n} Hollywood Dressing Table', 'DRESSING', 'wt')
for c in ('pink', 'gray', 'navy', 'sage', 'white'):
    row(f'vanity_stool_{c}', f'{FAB_NAME[c]} Vanity Stool', 'LOUNGE', '')
for f in ('oak', 'walnut', 'cherry', 'shabby'):
    row(f'hope_chest_{f}', f'{FIN_NAME[f]} Hope Chest', 'CHEST', 'w')
for c in ('pink', 'gray', 'navy', 'sage', 'cream'):
    row(f'storage_ottoman_{c}', f'{FAB_NAME[c]} Storage Ottoman', 'CHEST', '')
for c, n in (('pink', 'Pink'), ('blue', 'Blue'), ('pride', 'Pride Rainbow')):
    row(f'toy_chest_{c}', f'{n} Toy Chest', 'CHEST', '')
for c in BEDC:
    row(f'bean_bag_{c}', f'{FAB_NAME[c]} Bean Bag', 'LOUNGE', '')
for f, n in (('oak', 'Oak'), ('walnut', 'Walnut'), ('gold', 'Gilded')):
    row(f'standing_mirror_{f}', f'{n} Standing Mirror', 'CHEVAL', 't')
row('garment_rack_chrome', 'Chrome Garment Rack', 'RACK', 'wt')
row('garment_rack_wood', 'Wooden Garment Rack', 'RACK', 'wt')
for f, n in (('steel', 'Steel'), ('oak', 'Oak'), ('black', 'Black')):
    row(f'filing_cabinet_2_{f}', f'{n} 2-Drawer Filing Cabinet', 'FILING', '')
    row(f'filing_cabinet_4_{f}', f'{n} 4-Drawer Filing Cabinet', 'FILING', 't')
for f in ('oak', 'walnut', 'cherry'):
    row(f'roll_top_desk_{f}', f'{FIN_NAME[f]} Roll-Top Desk', 'ROLLTOP', 'wt')
for f, n in (('gray', 'Gunmetal'), ('black', 'Black'), ('pink', 'Pink')):
    row(f'safe_{f}', f'{n} Combination Safe', 'SAFE', '')
for f, n in (('red', 'Red'), ('black', 'Black'), ('pink', 'Pink')):
    row(f'tool_chest_{f}', f'{n} Rolling Tool Chest', 'CASEGOOD', '')
row('workbench_vise', 'Workbench with Vise', 'VISE', 'wt')
row('sewing_table', 'Sewing Table', 'SEWING', '')
for f, n in (('teak', 'Teak'), ('white', 'White')):
    row(f'patio_table_{f}', f'{n} Patio Table & Umbrella', 'PATIO', 'tg')
    row(f'patio_lounger_{f}', f'{n} Patio Lounger', 'LOUNGE', 'l')
row('bbq_grill', 'BBQ Grill', 'GRILL', '')
row('wall_sconce_brass', 'Brass Candle Sconce', 'SCONCE', 'n')
row('wall_sconce_black', 'Black Lantern Sconce', 'SCONCE', 'ng')
row('wall_sconce_crystal', 'Crystal Sconce', 'SCONCE', 'ng')
row('pendant_industrial', 'Industrial Pendant Lamp', 'SCONCE', 'n')
row('pendant_globe', 'Glass Globe Pendant Lamp', 'SCONCE', 'ng')
row('pendant_rattan', 'Rattan Pendant Lamp', 'SCONCE', 'n')
BLOCKS = [r for r in ROWS if r[0] in LAYOUT]
IDS = {r[0] for r in BLOCKS}

CATEGORY = {}
for bid, _, kind, _, _ in BLOCKS:
    CATEGORY[bid] = ('Lighting' if kind == 'SCONCE' else 'Office & Hobby' if kind in ('FILING', 'ROLLTOP', 'SAFE', 'SEWING')
                     else 'Garage & Outdoor' if kind in ('VISE', 'GRILL', 'PATIO') or bid.startswith(('tool_chest', 'patio')) else 'Bedroom')

TIPS = {
    'bed': 'Sleep through the night and it becomes your spawn point (right-clicking it by day sets spawn too). Big beds sleep two. Sneak + right-click: the under-bed drawers / curtains.',
    'nightstand': 'Click the drawer to open it, click the lamp to switch it on.',
    'casegood': 'Every drawer is its own storage: click the one you want. Name tag on a drawer = label.',
    'wardrobe': 'Click the doors to open them; your armour hangs on the rail inside. Sneak + right-click shuts them. Drawers below.',
    'dressing': 'Click the mirror for the Hollywood lights, a drawer or the jewellery box to open it.',
    'chest': 'Storage with a lid that opens. Sit on it too (ottoman: right-click to sit, sneak to open).',
    'lounge': 'Right-click to sit.',
    'cheval': 'It reflects you! Right-click to tilt it forward, sneak + right-click to tilt it back.',
    'rack': 'Right-click with armour to hang it up. Empty hand: the rack menu.',
    'filing': 'Each drawer is its own storage. Label one with a name tag, or type a label in its menu.',
    'rolltop': 'Click the tambour to roll it open: cubbies, a writing surface and six drawers.',
    'safe': 'Set your own 3-number combination the first time you open it. Very hard to break, and only its owner can.',
    'vise': 'A crafting table with a pegboard for your tools and a vise.',
    'sewing': 'Leather armour + dye = dyed. Damaged leather armour + string or wool = repaired.',
    'patio': 'Right-click to open or close the umbrella.',
    'grill': 'Cooks 4 foods on charcoal or coal. Smoky! Sneak + right-click opens the lid.',
    'sconce': 'Right-click or a redstone signal to switch it on.',
}


# ------------------------------------------------------------------ model splitting + blockstates
def _els(bid):
    b = json.load(open(f'{ROOT}/models-src/out/{bid}.bundle.json'))
    m = b['model']; m = json.loads(m) if isinstance(m, str) else m
    return m['elements']


def _write(name, els, tex):
    out = []
    for e in els:
        e = dict(e); e.pop('name', None); out.append(e)
    json.dump({'credit': 'Pride Furniture - made in Blockbench', 'textures': {'0': tex, 'particle': tex}, 'elements': out},
              open(f'{A}/models/block/{name}.json', 'w'), separators=(',', ':'))


PIECES = {}
def split():
    for bid in sorted(IDS):
        cubes = json.load(open(f'{ROOT}/models-src/spec/{bid}.json'))['cubes']
        els = _els(bid)
        if len(els) != len(cubes): raise SystemExit(f'{bid}: bundle is stale, rebuild it (pfbuild.py {bid})')
        tex = 'pridefurniture:block/' + bid
        pick = lambda f: [e for e, c in zip(els, cubes) if f(c)]
        _write(bid, pick(lambda c: c.get('v') != 'on'), tex)
        have = []
        for key, f in (('base', lambda c: not c.get('p') and not c.get('v')), ('shut', lambda c: c.get('p')),
                       ('on', lambda c: c.get('v') == 'on'), ('off', lambda c: c.get('v') == 'off')):
            e = pick(f)
            if e and (key != 'base' or len(e) < len(els)):
                _write(f'{bid}__{key}', e, tex); have.append(key)
        for p in sorted({c['p'] for c in cubes if c.get('p')}):
            _write(f'{bid}__{p}', pick(lambda c: c.get('p') == p), tex)
        PIECES[bid] = have
    json.dump(LAYOUT, open(f'{A}/home.json', 'w'), separators=(',', ':'), sort_keys=True)


def blockstate(bid, parts, rot):
    if bid not in IDS: return parts
    have = PIECES.get(bid, [])
    out = []
    for fac, y in rot.items():
        out.append({"when": {"facing": fac}, "apply": {"model": f"pridefurniture:{bid}__base" if 'base' in have else f"pridefurniture:{bid}", "y": y}})
        if 'base' not in have: continue
        if 'shut' in have: out.append({"when": {"facing": fac, "open": "false"}, "apply": {"model": f"pridefurniture:{bid}__shut", "y": y}})
        for k, v in (('on', 'true'), ('off', 'false')):
            if k in have: out.append({"when": {"facing": fac, "on": v}, "apply": {"model": f"pridefurniture:{bid}__{k}", "y": y}})
    return out


# ------------------------------------------------------------------ workbench catalog recipes
def recipes(shaped, shapeless, I, P):
    fin_dye = {'white': I('minecraft:dye', 15), 'oak': I('minecraft:log', 0), 'walnut': I('minecraft:dye', 3), 'sage': I('minecraft:dye', 2),
               'navy': I('minecraft:dye', 4), 'cherry': I('minecraft:dye', 1), 'black': I('minecraft:dye', 0), 'shabby': I('minecraft:dye', 7)}
    wool = {'pink': 6, 'gray': 7, 'navy': 11, 'sage': 13, 'white': 0, 'cream': 4, 'blue': 3}
    W = lambda c: I('minecraft:wool', wool.get(c, 0))
    bed = I('minecraft:bed', 14)
    for c in BEDC:
        cw = {'W': W(c) if c != 'pride' else I('minecraft:wool', 10)}
        shaped(f'bed_single_{c}', ['WWW', 'PBP'], 1, dict(cw, B=bed))
        shaped(f'bed_double_{c}', ['WWW', 'BCB', 'PPP'], 1, dict(cw, B=bed))
        shaped(f'bed_queen_{c}', ['FWF', 'BCB', 'PDP'], 1, dict(cw, B=bed, F=I('minecraft:wool', 8), D=I('minecraft:dye', 3)))
    for w in ('oak', 'white'):
        d = {'D': fin_dye[w], 'B': bed, 'L': I('minecraft:ladder')}
        for c in ('navy', 'pink'):
            shaped(f'bunk_bed_{w}_{c}', ['PBP', 'LDP', 'PBP'], 1, dict(d, B=I('minecraft:bed', 11 if c == 'navy' else 6)))
        shaped(f'loft_bed_{w}', ['PBP', 'LDP', 'PCP'], 1, d)
    shaped('canopy_bed_walnut', ['TWT', 'BBB', 'PDP'], 1, {'W': I('minecraft:wool', 0), 'B': bed, 'D': fin_dye['walnut']})
    shaped('canopy_bed_white', ['TWT', 'BBB', 'PDP'], 1, {'W': I('minecraft:wool', 6), 'B': bed, 'D': fin_dye['white']})
    for f in CASE:
        e = {'D': fin_dye[f]}
        shaped(f'nightstand_{f}', ['PLP', 'PCP', 'PDP'], 1, dict(e, L=I('minecraft:torch')))
        shaped(f'dresser_{f}', ['PPP', 'CDC', 'CPC'], 1, e)
        shaped(f'dresser_mirror_{f}', ['NGN', 'CDC', 'CPC'], 1, e)
        shaped(f'wardrobe_{f}', ['PPP', 'PDP', 'CIC'], 1, e)
    for f, d in (('white', 15), ('black', 0), ('pink', 9)):
        shaped(f'dressing_table_{f}', ['LGL', 'PDP', 'CPC'], 1, {'D': I('minecraft:dye', d), 'L': I('minecraft:glowstone_dust')})
    for c in ('pink', 'gray', 'navy', 'sage', 'white'):
        shaped(f'vanity_stool_{c}', ['WWW', 'N N'], 1, {'W': W(c)})
    for f in ('oak', 'walnut', 'cherry', 'shabby'):
        shaped(f'hope_chest_{f}', ['PDP', 'CNC'], 1, {'D': fin_dye[f]})
    for c in ('pink', 'gray', 'navy', 'sage', 'cream'):
        shaped(f'storage_ottoman_{c}', ['WWW', 'PCP'], 1, {'W': W(c)})
    shaped('toy_chest_pink', ['PDP', 'PCP'], 1, {'D': I('minecraft:dye', 9)})
    shaped('toy_chest_blue', ['PDP', 'PCP'], 1, {'D': I('minecraft:dye', 12)})
    shapeless('toy_chest_pride', [P, P, P, P, I('minecraft:chest'), I('minecraft:dye', 1), I('minecraft:dye', 11), I('minecraft:dye', 2), I('minecraft:dye', 5)])
    for c in BEDC:
        if c == 'pride':
            shapeless('bean_bag_pride', [I('minecraft:wool', 14), I('minecraft:wool', 1), I('minecraft:wool', 4), I('minecraft:wool', 5),
                                         I('minecraft:wool', 11), I('minecraft:wool', 10), I('minecraft:wheat_seeds')])
        else:
            shaped(f'bean_bag_{c}', ['WWW', 'WSW', 'WWW'], 1, {'W': W(c), 'S': I('minecraft:wheat_seeds')})
    for f, m in (('oak', P), ('walnut', I('minecraft:planks', 5)), ('gold', I('minecraft:gold_ingot'))):
        shaped(f'standing_mirror_{f}', ['MGM', 'MGM', 'M M'], 1, {'M': m, 'G': I('minecraft:glass_pane')})
    shaped('garment_rack_chrome', ['III', 'I I', 'T T'])
    shaped('garment_rack_wood', ['PPP', 'P P', 'T T'])
    for f, m in (('steel', I('minecraft:iron_ingot')), ('oak', P), ('black', I('minecraft:iron_ingot'))):
        e = {'M': m, 'D': I('minecraft:dye', 0) if f == 'black' else I('minecraft:paper')}
        shaped(f'filing_cabinet_2_{f}', ['MDM', 'MCM'], 1, e)
        shaped(f'filing_cabinet_4_{f}', ['MCM', 'MDM', 'MCM'], 1, e)
    for f in ('oak', 'walnut', 'cherry'):
        shaped(f'roll_top_desk_{f}', ['PPP', 'BDB', 'CPC'], 1, {'D': fin_dye[f], 'B': I('minecraft:book')})
    for f, d in (('gray', 8), ('black', 0), ('pink', 9)):
        shaped(f'safe_{f}', ['IOI', 'ICI', 'IRI'], 1, {'O': I('minecraft:iron_block'), 'R': I('minecraft:dye', d)})
    for f, d in (('red', 1), ('black', 0), ('pink', 9)):
        shaped(f'tool_chest_{f}', ['IDI', 'ICI', 'N N'], 1, {'D': I('minecraft:dye', d), 'N': I('minecraft:iron_nugget')})
    shaped('workbench_vise', ['PPP', 'AXI', 'P P'], 1, {'A': I('minecraft:crafting_table'), 'X': I('minecraft:anvil')})
    shaped('sewing_table', ['IWS', 'PPP', 'I I'], 1, {'W': I('minecraft:wool'), 'S': I('minecraft:string')})
    for f, m in (('teak', I('minecraft:planks', 3)), ('white', I('minecraft:dye', 15))):
        shaped(f'patio_table_{f}', ['WWW', ' T ', 'PGP'], 1, {'W': I('minecraft:wool', 6 if f == 'teak' else 3), 'G': m})
        shaped(f'patio_lounger_{f}', ['  W', 'WWW', 'PMP'], 1, {'W': I('minecraft:wool'), 'M': m})
    shaped('bbq_grill', ['III', 'IFI', 'T T'], 1, {'F': I('minecraft:furnace')})
    shaped('wall_sconce_brass', ['L L', 'NNN', ' N '], 1, {'L': I('minecraft:torch'), 'N': I('minecraft:gold_nugget')})
    shaped('wall_sconce_black', ['NGN', 'NLN'], 1, {'N': I('minecraft:iron_nugget'), 'L': I('minecraft:torch')})
    shaped('wall_sconce_crystal', ['QLQ', ' Q '], 1, {'Q': I('minecraft:quartz'), 'L': I('minecraft:glowstone_dust')})
    shaped('pendant_industrial', [' S ', 'ILI'], 1, {'S': I('minecraft:string'), 'L': I('minecraft:glowstone_dust')})
    shaped('pendant_globe', [' S ', 'GLG'], 1, {'S': I('minecraft:string'), 'L': I('minecraft:glowstone_dust')})
    shaped('pendant_rattan', [' S ', 'RLR'], 1, {'S': I('minecraft:string'), 'R': I('minecraft:reeds'), 'L': I('minecraft:glowstone_dust')})
