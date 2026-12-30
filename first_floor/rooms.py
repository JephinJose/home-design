"""Where to stand in every room, on both floors. Used by the room cameras in the .blend and by the 360 viewer.
For each room: the free spot farthest from walls and furniture, at standing eye height. Plan axes, metres."""
import json, math, os, sys
import numpy as np
from shapely.geometry import Point, MultiPoint
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
ARG = sys.argv; sys.argv = sys.argv[:1]
import first_floor_model as F
sys.argv = ARG
from first_floor_model import bx, U
EYE = 1.55; G = F.GF
GROUND = {'Sitout': bx(2.64, 11.1, 6.67, 12.72), 'Living': bx(2.64, 7.74, 6.67, 10.87), 'Dining': bx(1.81, 3.80, 6.67, 7.51), 'Stairs and wash area': bx(6.90, 6.40, 9.40, 7.51),
          'Kitchen': bx(6.90, .23, 11.10, 3.57), 'Store': bx(8.10, 3.80, 9.33, 4.98), 'Work area': bx(11.33, .23, 13.19, 4.98),
          'Rear bedroom': bx(2.26, .23, 6.67, 3.57), 'Rear dressing': bx(.23, .23, 2.03, 1.54), 'Rear toilet': bx(.23, 1.77, 2.03, 3.57),
          'Front bedroom': bx(6.90, 7.74, 11.10, 10.87), 'Front toilet': bx(10.13, 5.21, 11.10, 7.51)}
ORDER = ['HALLWAY', 'LOUNGE', 'BEDROOM 1', 'DRESSING 1', 'BATH 1', 'BALCONY', 'BEDROOM 2', 'DRESSING 2', 'BATH 2', *(['DRYING AREA', 'LADDER TO TANK'] if F.BL else ['MULTI-PURPOSE ROOM', 'ALCOVE']), 'STORAGE']
def parts(geo='first_floor_geometry.json'):      # geo None = the house as it is today
    d = json.load(open(os.path.join(HERE, geo))) if geo else dict(remove=[], parts=[]); old = json.load(open(os.path.join(ROOT, 'model', 'house_geometry.json'))); gone = set(d['remove']) | {o['n'] for o in d['parts']}
    if not geo: import fittings; d['parts'] = fittings.GROUND; gone = {o['n'] for o in d['parts']}
    return [o for o in old if o['n'] not in gone] + [o for o in d['parts'] if 'v' in o]
UP = {0: [], 1: ['BEDROOM 1', 'DRESSING 1', 'BATH 1', 'BALCONY'], 2: ['BEDROOM 1', 'DRESSING 1', 'BATH 1', 'BALCONY'], 3: ORDER}      # rooms upstairs today (0) and after each phase
def views(P=None, ph=3):
    P = P or parts(); out = []
    for lv, R in (('Ground floor', GROUND), ('First floor', {n: F.ROOMS[n] for n in ORDER if n in UP[ph]})):
        for n, g in R.items():
            f = G if lv[0] == 'G' else F.FF; ob = []
            for o in P:
                if o['c'][:2] not in ('04', '09', '15', '16', '18'): continue
                v = np.array(o['v'])
                if v[:, 2].max() < f + .15 or v[:, 2].min() > f + 1.7: continue
                q = MultiPoint([(a, -b) for a, b, c in o['v']]).envelope if 'Pipes' not in o['n'] and 'pipes' not in o['n'] else None
                if q is not None and q.intersects(g) and q.intersection(g).area < .8 * g.area: ob.append(q)
            fr = g.difference(U(*ob)) if ob else g; a = g.bounds; best = None
            for x in np.arange(a[0] + .05, a[2], .05):
                for y in np.arange(a[1] + .05, a[3], .05):
                    p = Point(x, y)
                    if fr.contains(p):
                        d = fr.boundary.distance(p) - .02 * p.distance(g.centroid)
                        if best is None or d > best[0]: best = (d, x, y)
            c, x, y = best; near = g.buffer(.30); see = []       # start facing the side with the most windows, doors and furniture
            for o in P:
                if o['c'][:2] not in ('03', '04', '13', '15', '16', '18') or any(w in o['n'] for w in ('glass', 'pillows', 'handles')): continue
                v = np.array(o['v']); m = (v.max(0) + v.min(0)) / 2; e = (v.max(0) - v.min(0)); r = math.hypot(m[0] - x, -m[1] - y)
                if v[:, 2].max() < f + .15 or v[:, 2].min() > f + 2.2 or r < .3 or not near.contains(Point(m[0], -m[1])): continue
                see.append((math.atan2(m[1] + y, m[0] - x), min(1, float(np.sort(e)[1])) * min(r, 2.5)))
            best = max(range(0, 360, 5), key=lambda k: sum(w * max(0, math.cos(min(abs((t - math.radians(k) + math.pi) % (2 * math.pi) - math.pi) * 1.8, math.pi / 2))) for t, w in see))
            out.append(dict(name=n if lv[0] == 'G' else n.capitalize(), level=lv, x=round(float(x), 3), y=round(float(y), 3), floor=f, eye=round(f + EYE, 3), clear=round(float(c), 2),
                            look=best, poly=[[round(u, 2), round(w, 2)] for u, w in g.exterior.coords]))
    for v in out:      # start with the toilet and the basin in view, not the door
        if v['name'] in ('Rear toilet', 'Bath 2'): v.update(x=1.28, y=3.28, look=92)
        if v['name'] == 'Living': v.update(x=5.95, y=8.05, look=222)      # as in the owner's photos
        if v['name'] == 'Dining': v.update(x=6.0, y=6.0, look=180)
    if ph == 2:
        out.append(dict(name='Terrace', level='First floor', x=3.0, y=1.4, floor=4.0, eye=5.55, clear=1., look=318, poly=[[-.06, -.23], [11.33, -.23], [11.33, 4.98], [6.67, 4.98], [6.67, 7.51], [1.52, 7.51], [1.52, 3.88], [-.06, 3.88]]))
        out.append(dict(name='Landing', level='First floor', x=7.08, y=6.95, floor=F.FF, eye=round(F.FF + EYE, 3), clear=.3, look=25, poly=[[6.77, 5.21], [7.27, 5.21], [7.27, 6.385], [8.42, 6.385], [8.42, 7.51], [6.77, 7.51]]))
        b = F.TB.bounds; out.append(dict(name='Water tank deck', level='Roof', x=9.22, y=7.15, floor=F.TD, eye=round(F.TD + EYE, 3), clear=.3, look=45, poly=[[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]]))
    elif ph == 0:      # terrace and stair room of today
        out.append(dict(name='Terrace, back', level='First floor', x=3.0, y=1.4, floor=4.0, eye=5.55, clear=1., look=312, poly=[[-.06, -.23], [11.33, -.23], [11.33, 4.98], [7.12, 4.98], [7.12, 7.74], [1.64, 7.74], [1.64, 3.88], [-.06, 3.88]]))
        out.append(dict(name='Terrace, front', level='First floor', x=3.4, y=8.6, floor=4.0, eye=5.55, clear=1., look=335, poly=[[1.64, 7.74], [11.33, 7.74], [11.33, 10.2], [6.67, 10.2], [6.67, 11.15], [1.64, 11.15]]))
        out.append(dict(name='Stair room', level='First floor', x=7.75, y=6.95, floor=4.0, eye=5.55, clear=.3, look=25, poly=[[7.35, 5.21], [11.1, 5.21], [11.1, 7.51], [7.35, 7.51]]))
    elif ph == 1: out.append(dict(name='Terrace', level='First floor', x=3.0, y=1.4, floor=4.0, eye=5.55, clear=1., look=312, poly=[[-.06, -.23], [11.33, -.23], [11.33, 4.98], [7.12, 4.98], [7.12, 6.38], [6.67, 6.38], [6.67, 7.51], [1.52, 7.51], [1.52, 3.88], [-.06, 3.88]]))
    elif F.BL:      # up on the roof
        for v in out:
            if v['name'] == 'Drying area': v.update(x=8.2, y=.70, look=300)
            if v['name'] == 'Ladder to tank': v.update(x=9.95, y=3.85, look=255)
        for n, g, x, y, f, look in (('Flat roof', F.fl_, 5.2, 4.6, F.RT, 345), ('Water tank deck', F.TB, 9.22, 7.15, F.TD, 45)):
            out.append(dict(name=n, level='Roof', x=x, y=y, floor=f, eye=round(f + EYE, 3), clear=.3, look=look, poly=[[round(u, 2), round(w, 2)] for u, w in F.polys(g)[0].exterior.coords]))
    return out
if __name__ == '__main__':
    ph = int(sys.argv[1]) if len(sys.argv) > 1 else 3; V = views(parts(f'phase{ph}_geometry.json' if ph else None), ph); json.dump(V, open(os.path.join(HERE, f'phase{ph}_views.json'), 'w'), indent=1)      # python first_floor/rooms.py 0|1|2|3, 0 = today
    for v in V: print('%-13s %-22s stand at %.2f, %.2f  eye %.2f  space around %.2f m  look %.0f' % (v['level'], v['name'], v['x'], v['y'], v['eye'], v['clear'], v['look']))
