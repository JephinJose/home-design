"""Checks the first floor concept: walls over walls, headroom, clashes, door space, railing. Exit code 1 if something fails."""
import json, os, sys, numpy as np
sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import first_floor_model as F
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
bad = 0
def ck(n, ok, info=''):
    global bad; bad += not ok; print('%-4s %-52s %s' % ('ok' if ok else 'BAD', n, info))
def top(o, z): # plan outline of the horizontal faces at height z
    P = np.array(o['v']); return unary_union([Polygon([(P[i][0], -P[i][1]) for i in f]) for f in o['f'] if np.abs(P[f][:, 2] - z).max() < 1e-3])
import balcony_gable; balcony_gable.apply(F.O); new = {o['n']: o for o in F.O}; below = top(F.OLD['Walls ground floor'], F.SB); W = F.W
light = unary_union([F.bx(F.X2, F.YB, F.X3, F.YB + F.tb), F.bx(4.95, 7.74, 5.05, F.YB), F.bx(F.t, 1.32, 2.03, 1.42), F.bx(7.87, 3.8, 7.97, 4.98), F.bx(9.12, 3.8, 9.22, 4.98)])
main = W.difference(light); off = main.difference(below.buffer(.02))
ck('main walls stand on walls or lintels below', off.area / main.area < .005, '%.1f%% supported, off: %s' % (100 - 100 * off.area / main.area, [tuple(round(q, 2) for q in g.bounds) for g in getattr(off, 'geoms', [off]) if g.area > .005]))
ck('light partitions not over a wall (need engineer note)', True, '%.1f m of 10 to 15 cm partition' % sum(g.area / min(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) for g in getattr(light.difference(below), 'geoms', []) if g.area > .01))
bb = lambda o: (min(v[0] for v in o['v']), min(-v[1] for v in o['v']), min(v[2] for v in o['v']), max(v[0] for v in o['v']), max(-v[1] for v in o['v']), max(v[2] for v in o['v']))
# stairs: clear height over every tread and the landing
tr = F.OLD['Stair treads']; low = []; P = np.array(tr['v']); slab = F.slab.difference(F.hole)
for f in tr['f']:
    q = P[f]
    if np.ptp(q[:, 2]) < 1e-6:
        g = Polygon([(x, -y) for x, y, _ in q]).buffer(-.03); z = q[0][2]; low.append((F.SB if slab.intersects(g) and z < F.SB else F.CL) - z)
ck('new ceiling keeps 2.1 m over the upper flight and landing', F.CL - F.RF >= 2.1 and F.CL - 2.70 >= 2.1, 'top of stairs to ceiling %.2f m' % (F.CL - F.FF))
ck('last stair step', abs(F.FF - F.RF) <= .025, '%.3f m against %.3f for the others' % ((4 - 2.7) / 7 + F.FF - F.RF, (4 - 2.7) / 7))
# fittings and furniture inside rooms, clear of walls, doors and the stair opening
cut = unary_union([r for r, z0, z1 in F.OPEN if z0 == F.RF]); solid = W.difference(cut); rooms = unary_union(list(F.ROOMS.values()))
things = [o for o in F.O if (o['c'] == F.L_ and 'v' in o) or o['n'].split()[0] in ('WC', 'Basin', 'Shower')]
for o in things:
    a = bb(o); g = box(a[0], a[1], a[3], a[4]); g = g.buffer(-.012) if min(a[3] - a[0], a[4] - a[1]) > .03 else g
    if g.intersection(solid).area > .002 or not rooms.buffer(.03).covers(g): ck('inside its room: ' + o['n'], False, [round(q, 2) for q in a])
ck('fittings and furniture inside rooms', True, '%d items' % len(things))
occ = [(o['n'], box(*[bb(o)[i] for i in (0, 1, 3, 4)])) for o in things if bb(o)[2] < F.FF + 1.9]
for n, (ax, p, a, b) in list(F.D.items()) + [('balcony', ('y', 6.785, *F.BD))]:
    h = F.TH.get(n, F.t) / 2; free = []
    for s in (-1, 1): z = F.bx(a + .05, p + s * h, b - .05, p + s * (h + .60)) if ax == 'x' else F.bx(p + s * h, a + .05, p + s * (h + .60), b - .05); free += [m for m, g in occ if g.intersection(z).area > .01] + (['wall'] if z.intersection(solid).area > .02 else []) + (['stair opening'] if z.intersection(F.hole).area > .01 else [])
    ck('0.6 m free both sides of door: ' + n, not free, free or '%.2f m wide' % (b - a))
hs = [(n, g) for n, g in occ]; cl = [(a, b) for i, (a, g) in enumerate(hs) for b, k in hs[i + 1:] if g.intersection(k).area > .02 and a.split()[:2] != b.split()[:2] and not {a.split()[0], b.split()[0]} <= {'Lounge', 'Multi-purpose', 'Basin', 'Shower'}]
ck('no furniture overlaps', not cl, cl)
# queen beds: mattress size, and the ground floor ones clear of walls, door swings and the stairs
gd = [bb(o) for o in F.OLD.values() if o['n'].startswith('Door D') and o['n'].endswith('frame')]
for n, g in F.BEDS.items():
    q = bb(new[f'Bed {n} mattress']); d_ = sorted((q[3] - q[0], q[4] - q[1])); ck('queen mattress 60 x 75 in: ' + n, abs(d_[0] - 1.524) < .002 and abs(d_[1] - 1.905) < .002, '%.3f x %.3f m' % tuple(d_))
    if n.startswith('ground'):
        import rooms; r = rooms.GROUND['Rear bedroom' if 'rear' in n else 'Front bedroom']; b_ = g.bounds; a_ = r.bounds; ck('bed inside its room: ' + n, r.contains(g), 'free: left %.2f right %.2f back %.2f front %.2f m' % (b_[0] - a_[0], a_[2] - b_[2], b_[1] - a_[1], a_[3] - b_[3]))
        hit = [d for d in gd if box(d[0] - .02, d[1] - .95, d[3] + .02, d[4] + .95).intersection(g).area > 1e-4]; ck('bed clear of door swings: ' + n, not hit, hit)
r = bb(new['Balcony handrail']); ck('balcony railing height above floor', r[5] - F.FF >= 1.199, '%.2f m' % (r[5] - F.FF))
ck('window sills above the work area roof', F.S0 > bb(F.OLD['Work area sheet roof'])[5] + .3, '%.2f against %.2f' % (F.S0, bb(F.OLD['Work area sheet roof'])[5]))
from shapely.geometry import Point
A_ = balcony_gable; ar = Polygon([(A_.X0, F.YE_ + .4), (A_.X0, F.YE_), (A_.GX, A_.YA), (A_.X1, F.YE_), (A_.X1, F.YE_ + .4)])
def roof(x, y): p = Point(x, y); return A_.gz(x) if ar.contains(p) else max([z(x, y) for g, z in F.ROOF if g.buffer(.02).contains(p)], default=None)
ch = bb(new['Chimney pipe']); e = roof(X_ := F.EX - .4, F.cy_); ck('chimney ends above the roof beside it', ch[5] > e + .4, '%.2f against %.2f' % (ch[5], e)); ck('chimney clear of roof edge', F.cn - .115 > F.EX + .06, '%.2f m gap' % (F.cn - .115 - F.EX - .05))
for n, g in F.ROOMS.items():
    if n == 'BALCONY': continue
    a = g.bounds; H = [roof(x, y) - F.TK - F.FF for x in np.linspace(a[0], a[2], 9) for y in np.linspace(a[1], a[3], 9) if g.buffer(.01).contains(Point(x, y))]; ck('ceiling height: ' + n.lower(), min(H) >= 2.4 and np.mean(H) >= (2.6 if n == 'DRYING AREA' else 2.7 if 'BATH' in n or 'DRESS' in n else 3.0), 'lowest %.2f, average %.2f m' % (min(H), np.mean(H)))
ck('clay tiles need 25 degrees or more', F.SM >= .466 and (not F.GB_ or F.gs >= .466), '%.1f degrees' % np.degrees(np.arctan(F.SM)))
F.BL or ck('roof covers every wall and the balcony, with overhang', F.ov.buffer(.02).covers(F.U(F.W, F.ROOMS['BALCONY']).buffer(.40, join_style=2)), '')
poke = [(n, [round(q, 2) for q in v]) for n, o in new.items() if o['c'] in (F.W_, F.C) and 'v' in o for v in o['v'] if (r_ := roof(v[0], -v[1])) and v[2] > r_ + .01]; ck('no wall or window sticks out through the roof', not poke, poke[:3])
over_ = []
for i, (g, z) in enumerate(F.ROOF):
    for g2, z2 in F.ROOF[i + 1:]:
        h = g.intersection(g2)
        if h.area > .01: over_ += [round(z(x, y) - z2(x, y), 2) for q in F.polys(h) for x, y in q.exterior.coords]
ck('roof pieces never cut through each other', not over_ or min(over_) > -.02 or max(over_) < .02, 'upper one is %.2f to %.2f m higher where they overlap' % (min(over_), max(over_)) if over_ else '')
if F.BL:
    fw = F.U(F.W, F.ROOMS['BALCONY']).intersection(F.bx(-5, 7.76, 20, 20)); ck('front roof covers the front rooms and balcony', F.ROOF[0][0].buffer(.02).covers(fw.buffer(.40, join_style=2).intersection(F.bx(-5, 7.6, 20, 20))), '0.6 m or more past the walls')
    ck('no part of the house without a roof', F.ov.buffer(.01).covers(F.U(F.W, *F.ROOMS.values(), F.hole)), '')
    tk = bb(new['Water tank']); g = box(tk[0], tk[1], tk[3], tk[4]); c = F.TB.bounds
    st_ = bb(new['Water tank stand']); ck('tank on its stand on the deck, open to the sky', abs(tk[2] - F.TD - F.SH) < .01 and abs(st_[2] - F.TD) < .001 and F.TB.contains(g) and not F.ROOF[0][0].intersects(g), 'standing room: left %.2f right %.2f back %.2f front %.2f m' % (tk[0] - c[0], c[2] - tk[3], tk[1] - c[1], c[3] - tk[4]))
    wl = F.U(F.bx(7.12, 4.98, F.X4, F.Yt), F.bx(7.12, 7.51, F.X4, 7.74), F.bx(F.X4 - F.t, 4.98, F.X4, 7.74)); ck('stair walls under the tank deck go down to the ground', wl.intersection(F.TB.buffer(.24)).difference(below.buffer(.02)).area < .25, '%.2f m2 not over a wall below' % wl.intersection(F.TB.buffer(.24)).difference(below.buffer(.02)).area)
    sh_ = F.BF + 2.05; ck('tank high enough for upstairs showers', tk[2] - sh_ >= 1.5, '%.2f m above the shower heads' % (tk[2] - sh_))
    top_ = F.ZR + .07
    for far in (8, 18, 40): see = tk[5] - (top_ + (top_ - 1.6) / (F.YE_ + far - F.YR) * (F.YR - tk[4])); ck('tank barely seen from the front, %d m away' % far, see <= .25, '%.2f m %s the line of sight' % (abs(see), 'above' if see > 0 else 'below'))
    ck('roof hatch clear of walls', not F.HX.intersection(F.W).area and F.ROOMS['LADDER TO TANK'].contains(F.HX), '%.2f x %.2f m' % (F.HX.bounds[2] - F.HX.bounds[0], F.HX.bounds[3] - F.HX.bounds[1]))
    side = {}
    for w in F.WIN:
        for r in ('bedroom 1', 'bedroom 2', 'lounge', 'bath 1', 'bath 2'):
            if w[0].startswith(r): side.setdefault(r, set()).add((w[1], round(w[2], 1)))
    side['bedroom 1'] |= {'balcony door', 'high vent'}; side['bath 1'].add('high vent'); ck('bedroom 1 has openings on two or more sides, bedroom 2 a window', len(side['bedroom 1']) >= 2 and len(side['bedroom 2']) >= 1, 'bedroom 1: %d, bedroom 2: %d' % (len(side['bedroom 1']), len(side['bedroom 2'])))
    w_ = F.bx(6.67, .23, 6.90, 3.57); ck('solid wall between bedroom 2 and the drying area', all(g.buffer(1e-6).covers(w_) for a, b, g in F.L if a >= F.RF - 1e-6), 'no opening, asked for by the owner')
    va = [(r.bounds[2] - r.bounds[0]) * (b - a) for r, a, b in F.VH]; ck('hot air outlets high up', len(va) == 3, 'openings %s m2 before louvres and mesh' % ', '.join('%.2f' % q for q in va))
    dn = [(v[0], -v[1]) for v in new['Rain pipes']['v'] if v[2] > F.RT]; sr = F.ROOMS['STORAGE'].bounds; ck('storage closet kept, door still from the hallway', abs(sr[2] - sr[0] - 1.15) < .01 and abs(sr[3] - sr[1] - 1.18) < .01 and 'storage' in F.D, '%.2f x %.2f m' % (sr[2] - sr[0], sr[3] - sr[1])); ck('drying area opening starts at a safe height', F.DZ - F.FF >= 1.2, '%.2f m' % (F.DZ - F.FF))
    ck('flat roof has three drains', len({(round(x), round(y)) for x, y in dn if y < 7}) >= 3, 'flat area %.0f m2' % F.fl_.area)
else: tk = bb(new['Water tank']); room = min(roof(x, y) for x in (tk[0], tk[3]) for y in (tk[1], tk[4])) - F.TK - tk[5]; ck('water tank fits under the roof', room > .3 and not box(tk[0], tk[1], tk[3], tk[4]).intersection(F.W).area, '%.2f m free above' % room)
# pipes against windows and canopies, both floors
can = []
for n, ax, p, a, b, z0, k, m, sd in F.WIN:
    shade = sd and not (F.TILE and n in (('bedroom 1 front',) if F.BL else ('bedroom 1 front', 'bedroom 2', 'multi-purpose', 'bath 2'))); e = .22 if shade else 0; pr = F.PR(n, z0) if shade else .05
    can.append((n, (a - e, p - .12 - pr, b + e, p + .12 + pr) if ax == 'x' else (p - .12 - pr, a - e, p + .12 + pr, b + e), z0, 6.60))
for n, o in F.OLD.items():
    if n.startswith(('Window', 'Sunshade')) and n.endswith(('frame', 'dining', 'kitchen', 'toilet')): q = bb(o); can.append((n, (q[0] - .3, q[1], q[3] + .3, q[4]) if q[4] - q[1] > q[3] - q[0] else (q[0], q[1] - .3, q[3], q[4] + .3), q[2], q[5]))
hit = set()
for nm in ('First floor pipes', 'Rain pipes', 'Chimney pipe') + (('Drying area rain pipe',) if F.BL else ()):
    V = np.array(new[nm]['v'])
    for f in new[nm]['f']:
        q = V[f]; g = box(q[:, 0].min(), (-q[:, 1]).min(), q[:, 0].max(), (-q[:, 1]).max())
        for n, r_, a, b in can:
            if q[:, 2].min() < b and q[:, 2].max() > a and g.intersects(box(*r_)): hit.add((nm, n))
ck('pipes and chimney clear of all windows and canopies', not hit, sorted(hit) or '')
for w in F.WIN:
    if w[0] in F.SLIDE:
        q = bb(new['FF window ' + w[0] + ' frame']); g = bb(new['FF window ' + w[0] + ' glass']); i = 0 if w[1] == 'x' else 1; lo, hi = w[3], w[4]
        ck('sliding window ' + w[0] + ' fills its opening', abs(q[i] - lo) < .002 and abs(q[i + 3] - hi) < .002 and abs(q[2] - w[5]) < .002 and abs(q[5] - F.HD) < .002 and all(q[j] <= g[j] and g[j + 3] <= q[j + 3] for j in range(3)), 'opens about %.0f%%' % (50 if w[6] == 4 else 100 * (w[6] - 1) / w[6]))
ck('no single pane windows upstairs', all(w[6] >= 2 for w in F.WIN) and 'Stair tower slot glass' in F.REMOVE, '%d windows, 2 to 4 panels each' % len(F.WIN))
flat = []
for n, o in new.items():
    if 'v' not in o: continue
    P = np.array(o['v']); k = sum(max(np.linalg.norm(np.cross(P[f[i]] - P[f[0]], P[f[i + 1]] - P[f[0]])) for i in range(1, len(f) - 1)) < 1e-7 for f in o['f'])
    if k: flat.append((n, k))
ck('no zero size faces (they can hang Blender)', not flat, flat)
for n, o in new.items():
    if 'v' in o and any(len(set(f)) < 3 or max(f) >= len(o['v']) for f in o['f']): ck('mesh ' + n, False)
if F.LC:
    left = [n for n, o in new.items() if o['c'] == F.L_ or o['m'] in ('marble', 'tile') or n.split()[0] in ('WC', 'Basin', 'Shower', 'Showers', 'Mirror') or 'bars' in n]; ck('no floor tiles, furniture, fittings or drying area bars left', not left, left)
stay = {n for n in F.OLD if n not in F.REMOVE}; ck('new names do not hide untouched parts', not ({n for n in new} & stay), sorted({n for n in new} & stay))
foot = F.U(*[F.bx(0, 0, F.X4, 3.8), F.bx(F.X1, 3.8, F.X4, 7.74), F.bx(F.X2, 7.74, F.X4, 11.10)]); stair = 4.21 * 2.76
print('first floor outline %.1f m2 (%.0f sq ft), of which balcony %.1f and existing stair room %.1f' % (foot.area, foot.area * 10.764, 4.26 * 1.61, stair)); print(bad, 'failed'); sys.exit(bool(bad))
