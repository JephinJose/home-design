"""Splits the finished first floor (first_floor_geometry.json) into three building phases. The finished design is never changed.
Phase 1: bedroom 1 with dressing, bathroom and balcony under the front clay tile roof. The stair room and the rest of the terrace stay as they are, with the water tank on a 1.6 m steel stand on the stair roof.
Phase 2: the stair tower: raised stair walls, tank deck, the tank on its stand with shorter legs, fixed ladder, new stair window, and the piece of flat roof over the landing.
Phase 3: lounge, hallway, storage closet, bedroom 2 with dressing and bathroom, the drying area, and the rest of the flat roof.
Writes phase1_geometry.json and phase2_geometry.json (house at the end of that phase), phase3_geometry.json (the finished design plus beds and plain fittings), and phase1_later.json, phase2_later.json (what comes later).
Every part has a phase: 1, 2, 3, or 'only 1' / 'only 2' / 'until 3' for things that stay only for a while.
Usage: python first_floor/phases.py"""
import json, os, subprocess, sys, tempfile
import numpy as np
sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import first_floor_model as F, balcony_gable as BG
from balcony_gable import comps, pick, mid
from first_floor_model import bx, U, M, B, rod, polys, FF, W, X4, Yt, HD
from shapely.geometry import Polygon
from shapely.ops import unary_union
assert F.LC; O = F.O; BG.apply(O); FINAL = [o for o in O if ('text' in o or o['v']) and not o['n'].startswith('Bed ground')]; OLD = F.OLD      # the ground floor beds come from furniture.py
TW = bx(6.67, 4.98, 30, 7.51)      # TW = stair tower and landing
R1 = bx(2.41, 7.51, 30, 30); R2 = U(bx(1.40, 3.57, 30, 7.51), bx(1.40, 7.51, 2.41, 7.95)); R3 = bx(-30, -30, 30, 30).difference(U(R1, R2)); BACK = R3; R2, R3 = TW, U(R2, R3).difference(TW); REG = {1: R1, 2: R2, 3: R3}      # BACK = corner over the rear bedroom
ROOMS = {1: ['BEDROOM 1', 'DRESSING 1', 'BATH 1', 'BALCONY'], 2: [], 3: ['LOUNGE', 'HALLWAY', 'STORAGE', 'LADDER TO TANK', 'BEDROOM 2', 'DRESSING 2', 'BATH 2', 'DRYING AREA']}
S = []       # (stage, part)
def make(st, fn):      # run drawing code and take what it made
    n = len(O); fn(); new = O[n:]; del O[n:]; S.extend((st, o) for o in new if o['v'])
def where(x, y): return 1 if (y > 7.45 and x > 2.2) or y > 7.95 else 2 if x > 6.67 and 4.85 < y < 7.6 else 3
# ---- parts that run through more than one phase are cut on the phase lines, which follow the walls
CUT = ['First floor walls', 'First floor finish', 'Bathroom floors', 'Flat concrete roof', 'White heat reflecting coat', 'Flat roof parapet', 'Flat roof corner fillet'] + [o['n'] for o in FINAL if o['n'].startswith('First floor walls under the roof')]
def under_walls(R):
    for i, (g, z) in enumerate(F.wreg):
        m = M(); full = W.intersection(g).intersection(R); hs = [h for h in F.VH if full.buffer(1e-6).contains(h[0].centroid)]
        if full.area < 1e-5: continue
        m.solid(full.difference(U(*[h[0] for h in hs])) if hs else full, F.WT, F.under(z))
        for r, z0, z1 in hs: m.solid(r, F.WT, z0); m.solid(r, z1, F.under(z))
        m.out(f'First floor walls under the roof {i + 1}', F.W_, 'wall')
def cut_parts(R):
    M().bands([q for q in [(a, b, g.intersection(R)) for a, b, g in F.L] if q[2].area > 1e-6]).out('First floor walls', F.W_, 'wall'); under_walls(R)
    M().solid(F.fl.intersection(R), F.RF, FF).out('First floor finish', F.A, 'cement')
    b = U(F.ROOMS['BATH 1'], F.ROOMS['BATH 2']).intersection(R); b.area > .01 and M().solid(b, F.RF, 4.12).out('Bathroom floors', F.A, 'cement')
    g = F.fl_.difference(F.HX).intersection(R)
    if g.area > .01:
        M().solid(g, F.CL, F.RT).out('Flat concrete roof', F.R_, 'wall'); M().solid(F.fl_.buffer(-.10, join_style=2).difference(F.HX.buffer(.08, join_style=2)).intersection(R), F.RT, F.RT + .008).out('White heat reflecting coat', F.R_, 'coat')
        M().solid(F.rg.intersection(R), F.RT, F.RT + F.PH).out('Flat roof parapet', F.R_, 'wall')
        g = F.fillet(R); g.area > 1e-4 and M().solid(g, F.RT + .008, F.fillet_top).out('Flat roof corner fillet', F.R_, 'coat')
for st, R in REG.items(): make(st, lambda: cut_parts(R))
# ---- everything else goes whole, or piece by piece, to the phase it stands in
FORCE = {'Ridge tiles': 1, 'Ridge mortar': 1, 'Chimney pipe': 2, 'Chimney mouth': 2, 'Bird mesh work area': 3, 'FF door bedroom 2 frame': 3, 'FF door bedroom 2 leaf': 3, 'Pipes and spouts': 1, 'Front slab edge': 1, 'Balcony curb': 1, 'Balcony railing': 1, 'Balcony handrail': 1}
SPLIT = ['Sloping window canopies', 'Sloped sills', 'Bird mesh on vents', 'Vent battens', 'First floor pipes', 'Rain pipes', 'Roof gutters']
for o in FINAL:
    n = o['n']
    if n in CUT: continue
    if n in FORCE or o['c'][:2] == '18': S.append((FORCE.get(n, 1), o)); continue
    if 'text' in o: S.append((where(o['at'][0], -o['at'][1]), o)); continue
    if n in SPLIT:
        g = {}
        for ids in comps(o): g.setdefault(where(*mid([o['v'][i] for i in ids])), []).extend(ids)
        S += [(st, pick(o, ids)) for st, ids in g.items()]
    else: S.append((where(*mid(o['v'])), o))
# ---- what stays as it is today, or is made light, until a later phase
def top(o, z): P = np.array(o['v']); return unary_union([Polygon([(P[i][0], -P[i][1]) for i in f]) for f in o['f'] if abs(P[f][:, 2] - z).max() < 1e-3])
KEEP = {2: '12 Stays until phase 2', 3: '12 Stays until phase 3'}; pw = top(OLD['Parapet'], 4.7); sw = OLD['Stair room walls']
gone = U(bx(0, 7.51, 30, 30), bx(7.0, 6.55, 7.36, 7.51))      # front wall of the stair room is now the bedroom wall; the old door opening is the way through
def only1():      # goes when the stair tower is built
    K = KEEP[2]; M().bands([(4.0, 4.134, top(sw, 4.0).difference(gone)), (4.134, 6.1, top(sw, 6.1).difference(gone))]).out('Stair room walls today', K, 'wall'); B('Stair room roof today', K, 'wall', 6.67, 4.48, 6.1, 11.83, 7.51, 6.2)
    M().solid(U(bx(6.67, 6.38, 6.77, 7.51).difference(bx(6, 6.55, 7, 7.45)), bx(6.67, 6.38, 7.12, 6.48)), 4.0, 6.1).out('Light lobby wall', K, 'beige')
    M().solid(bx(6.17, 6.40, 6.67, 7.51), lambda x, y=0: 6.02 + .25 * (x - 6.17), lambda x, y=0: 6.06 + .25 * (x - 6.17)).out('Lobby door canopy', K, 'sheet')
    for k in ('frame', 'leaf'): F.moved('Door terrace ' + k, -.52, 0, 0, K); O[-1]['n'] = 'Lobby door ' + k + ' (old terrace door)'
    F.moved('Water tank', -.26, -1.26, F.TD - 6.205, K); O[-1]['n'] = 'Water tank on tall stand'; F.stand(6.2, F.TD, K, 'Tall water tank stand', True)
    w = M(); z = F.TD + .07; rod(w, (11.40, 7.42, .10), (11.40, 7.42, z + .02), .028, 14); rod(w, (11.40, 7.42, z), (10.2, 7.42, z), .022, 12); rod(w, (10.2, 7.42, z), (10.2, 6.60, z), .022, 12); w.out('Tank pipe', K, 'pipe')
    O.append(dict(OLD['Chimney pipe'], n='Chimney pipe today', c=K)); O.append(dict(OLD['Chimney mouth'], n='Chimney mouth today', c=K))
def only2():      # a light wall closes the landing where the hallway will go on later; kerb and spout on the open roof edges
    K = KEEP[3]; M().bands([(4.0, 6.1, U(bx(6.67, 4.98, 6.77, 7.51).difference(bx(6, 6.55, 7, 7.45)), bx(6.67, 4.98, 7.12, 5.08))), (6.1, F.CL, U(bx(6.67, 4.98, 6.77, 7.51), bx(6.67, 4.98, 7.12, 5.08)))]).out('Light landing wall', K, 'beige')
    M().solid(bx(6.17, 6.40, 6.67, 7.51), lambda x, y=0: 6.22 + .25 * (x - 6.17), lambda x, y=0: 6.26 + .25 * (x - 6.17)).out('Landing door canopy', K, 'sheet')
    for k in ('frame', 'leaf'): F.moved('Door terrace ' + k, -.52, 0, 0, K); O[-1]['n'] = 'Landing door ' + k + ' (old terrace door)'
    M().solid(U(bx(6.67, 4.98, 6.77, 7.51), bx(6.67, 4.98, 8.95, 5.08)), F.RT, F.RT + .15).out('Roof edge kerb, landing', K, 'wall'); w = M(); rod(w, (6.80, 5.30, F.RT + .05), (6.35, 5.30, F.RT + .02), .035, 12); w.out('Roof spout, landing', K, 'pipe')
def until3():      # what is left of the terrace of today
    K = KEEP[3]; M().solid(pw.difference(bx(2.23, 7.45, 30, 30)).difference(BACK.intersection(bx(-30, -30, 30, 3.57))), 4.0, 4.7).out('Terrace wall, middle', K, 'wall')
    M().solid(bx(1.52, 7.82, 2.23, 7.94), 4.0, 4.19).out('Terrace curb', K, 'wall'); r = M(); r.solid(bx(1.52, 7.86, 2.23, 7.90), 4.63, 4.67); [r.solid(bx(1.55 + .11 * i, 7.87, 1.57 + .11 * i, 7.89), 4.19, 4.63) for i in range(7)]; r.out('Terrace railing, short piece', K, 'rail')
    M().solid(pw.intersection(bx(-30, -30, 30, 3.57)), 4.0, 4.7).out('Terrace wall, back', K, 'wall'); g = pw.intersection(BACK).intersection(bx(-30, 3.57, 1.40, 4.2)); g.area > .01 and M().solid(g, 4.0, 4.7).out('Terrace wall, back left', K, 'wall')
    o = OLD['Pipes and spouts']; ids = [i for c in comps(o) for i in c if mid([o['v'][j] for j in c])[1] < 0 and min(o['v'][j][2] for j in c) > 3.8]; O.append(dict(pick(o, ids, 'Terrace spouts'), c=K))
make('only 1', only1); make('only 2', only2); make('until 3', until3)
# ---- beds and plain bathroom fittings, same places as in v5. Extra to first_floor_geometry.json, which has bare rooms: bed 1 and bathroom 1 in phase 1, the others in phase 3
def extras():
    f = os.path.join(tempfile.mkdtemp(), 'v5.json'); subprocess.run([sys.executable, os.path.join(HERE, 'first_floor_model.py'), 'blend'], env=dict(os.environ, FF_OUT=f), check=True, capture_output=True); out = []
    for o in json.load(open(f))['parts']:
        n = o['n']
        if n == 'Showers':
            g = {}
            for ids in comps(o): g.setdefault(where(*mid([o['v'][i] for i in ids])), []).extend(ids)
            out += [(st, pick(o, ids, 'Shower bath %d' % (1 if st == 1 else 2))) for st, ids in g.items()]
        elif n.startswith(('Bed 1 ', 'Bed 2 ', 'WC ', 'Basin bath', 'Mirror ')): out.append((1 if '1' in n else 3, dict(o, m='bedsheet') if n.endswith((' blanket', ' mattress')) else o))      # beds in one plain colour, as downstairs
    return out
import fittings as FT
EXTRA = extras() + [(1 if '1' in o['n'] else 3, o) for o in FT.EXTRA_UP]; S += EXTRA
def base(n): v = next(o for s, o in EXTRA if o['n'] == n)['v']; return [min(q[0] for q in v), min(-q[1] for q in v), max(q[0] for q in v), max(-q[1] for q in v)]
BED1, BED2 = base('Bed 1 base'), base('Bed 2 base')
def house(st):      # all parts standing at the end of a phase
    if st == 3: return FINAL + [o for s, o in EXTRA] + FT.GROUND      # the finished design in whole pieces
    out = [o for s, o in S if s in range(1, st + 1) or s in ('only %d' % st, 'until 3')] + FT.GROUND; k = {}
    for i, o in enumerate(out):      # a part built in pieces: later pieces get their own name
        c = k.get(o['n'], 0); k[o['n']] = c + 1
        if c: out[i] = dict(o, n='%s, part %d' % (o['n'], c + 1))
    return out
def remove(st): return [n for n in F.REMOVE if st > 1 or n != 'Stair tower slot glass']
if __name__ == '__main__':
    wr = lambda f, d: json.dump(d, open(os.path.join(HERE, f), 'w'), separators=(',', ':'))
    for st in (1, 2, 3):
        rm = {n: [round(q, 2) for q in F.ROOMS[n].bounds] + [round(F.ROOMS[n].area, 2)] for s in range(1, st + 1) for n in ROOMS[s]}
        wr(f'phase{st}_geometry.json', dict(remove=remove(st), parts=house(st), rooms=rm, stage=st)); print('phase', st, len(house(st)), 'parts standing,', sum(s == st for s, o in S), 'new')
        if st < 3: wr(f'phase{st}_later.json', [dict(o, n='Phase %d: %s' % (s, o['n']), c='%d Later, phase %d' % (18 + s, s)) for s, o in S if s in (2, 3) and s > st])
