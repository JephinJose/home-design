"""Are the toilets, basins and the kitchen sink inside their rooms, clear of doors and windows, with room to move? Exit code 1 if something fails."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = sys.argv[:1]
import fittings as FT, rooms as R
from shapely.geometry import box, Point as P_
from shapely.ops import unary_union as U
bad = 0
def ck(n, ok, info=''):
    global bad; bad += not ok; print('%-4s %-58s %s' % ('ok' if ok else 'BAD', n, info))
fp = lambda o: box(min(v[0] for v in o['v']), min(-v[1] for v in o['v']), max(v[0] for v in o['v']), max(-v[1] for v in o['v']))
DOOR = {'Rear toilet': (1.23, 1.77, 2.03, 2.37), 'Front toilet': (10.30, 6.91, 11.10, 7.51), 'Kitchen': (10.50, .23, 11.10, 1.23)}      # free space inside each door
for room, key in (('Rear toilet', 'rear toilet'), ('Front toilet', 'front toilet'), ('Kitchen', 'Kitchen')):
    its = [o for o in FT.GROUND if key in o['n']]; g = U([fp(o) for o in its if 'Shower' not in o['n']]); r = R.GROUND[room]
    ck(room.lower() + ': fittings inside the room', r.buffer(.001).covers(g), '%d parts' % len(its)); ck(room.lower() + ': door side free', g.intersection(box(*DOOR[room])).area < 1e-6)
    f = r.difference(g).buffer(-.27); d = box(*DOOR[room]).buffer(-.27); ck(room.lower() + ': 54 cm wide way in from the door', any(q.intersects(d) for q in getattr(f, 'geoms', [f])) and max(q.area for q in getattr(f, 'geoms', [f])) > .1)
old = [o for o in json.load(open(os.path.join(R.ROOT, 'model', 'house_geometry.json'))) if o['c'][:2] == '03']
bb = lambda o: [f(v[i] for v in o['v']) for i in range(3) for f in (min, max)]
hit = [(o['n'], w['n']) for o in FT.GROUND if o['c'][:2] == '18' for w in old if all(a[0] < b[1] - .001 and b[0] < a[1] - .001 for a, b in ((bb(o)[i:i + 2], bb(w)[i:i + 2]) for i in (0, 2, 4)))]; ck('nothing touches a door or window', not hit, hit)
# furniture: inside its room, clear of the doors, nothing standing in something else, room to walk
import furniture as FU, first_floor_model as F
IN = {'Living': ('Sofa', 'Wooden bench', 'Tea table'), 'Dining': ('Dining',), 'Rear bedroom': ('Bed ground rear',), 'Rear dressing': ('Old wardrobe',), 'Front bedroom': ('Bed ground front', 'Wardrobe front')}; own = {}
for r, keys in IN.items():
    for o in FU.PARTS:
        if o['n'].startswith(keys): own.setdefault((r, next(k for k in ('Bed ground front', 'Bed ground rear', *(f'Dining chair {i}' for i in range(1, 7)), 'Dining table', 'Sofa', 'Wooden bench', 'Tea table', 'Old wardrobe', 'Wardrobe front') if o['n'].startswith(k))), []).append(fp(o))
own = {k: U(v).envelope for k, v in own.items()}; off = [k for k, g in own.items() if not R.GROUND[k[0]].buffer(.005).covers(g)]; ck('furniture inside its room', not off and len(own) == 14, off or '%d pieces' % len(own))
SW = dict(main=(5.47, 9.97, 6.67, 10.87), rear=(5.67, 2.57, 6.67, 3.57), kitchen=(6.90, 2.57, 7.87, 3.57), front=(6.90, 7.74, 7.90, 8.74), dressing=(1.23, .74, 2.03, 1.54), toilet=(10.30, 7.74, 11.10, 8.54), hall=(4.70, 7.51, 5.40, 7.74)); SW.update(dining_rear=(5.67, 3.80, 6.67, 4.60))
hit = [(k[1], d) for k, g in own.items() for d, b in SW.items() if g.intersection(box(*b)).area > 1e-4]; ck('door swings and ways through are free', not hit, hit)
ks = list(own); hit = [(a[1], b[1]) for i, a in enumerate(ks) for b in ks[i + 1:] if own[a].intersection(own[b]).area > 1e-4 and not (a[1][:12] + b[1][:12]).count('Dining table')]; ck('no furniture stands in other furniture', not hit, hit)
for r, a, b in (('Rear bedroom', (6.2, 3.2), (3.0, 1.0)), ('Front bedroom', (7.4, 8.2), (10.7, 8.2)), ('Living', (6.0, 10.4), (6.0, 8.0)), ('Dining', (6.2, 7.2), (6.2, 4.2))):
    f = R.GROUND[r].difference(U([g for k, g in own.items() if k[0] == r])); w = max([q for q in (x / 100 for x in range(20, 80)) if any(h.distance(P_(*a)) < .3 and h.distance(P_(*b)) < .3 for h in getattr(f.buffer(-q), 'geoms', [f.buffer(-q)]) if not h.is_empty)], default=0); ck('way through: ' + r.lower(), w >= .28, '%.2f m wide' % (2 * w))
q = [o for o in FU.PARTS if o['n'].startswith('Bed ground') and o['n'].endswith('linen')]; m = [fp(o).bounds for o in q]; ck('mattress sizes', abs(F.QL - 75 * .0254) < 1e-9 and abs(F.QW - 60 * .0254) < 1e-9 and len(q) == 2, '75 x 60 inches')
print(bad, 'failed'); sys.exit(bool(bad))
