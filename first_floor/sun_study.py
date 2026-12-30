"""Which walls, windows and roofs of the first floor get the most direct sun? Clear sky, nearby trees not counted (they only help).
Shade from the house itself (eaves, canopies, neighbouring parts) is worked out from the finished geometry.
Usage: python first_floor/sun_study.py [geometry.json] [direction the front faces, degrees from north, default 84, from the aerial photo]"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); LAT = 11.25
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'first_floor_geometry.json'); FRONT = float(sys.argv[2]) if len(sys.argv) > 2 else 84
d = json.load(open(path)); gone = set(d['remove']) | {o['n'] for o in d['parts']}
P = [o for o in json.load(open(os.path.join(ROOT, 'model', 'house_geometry.json'))) if o['n'] not in gone] + [o for o in d['parts'] if 'v' in o]
skip = ('mesh', 'Bird net', 'glass', 'lines', 'bars', 'pipe', 'Showers', 'clear strips', 'rows')
T = []
for o in P:
    if o['m'] == 'glass' or any(s in o['n'] for s in skip) or o['c'][:2] in ('16', '17', '18'): continue
    v = np.array(o['v'], float)
    if v[:, 2].max() < 4: continue
    T += [v[[f[0], f[i], f[i + 1]]] for f in o['f'] for i in range(1, len(f) - 1)]
T = np.array(T); A, E1, E2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
def shaded(p, s):
    h = np.cross(s, E2); a = (E1 * h).sum(1); ok = np.abs(a) > 1e-12; f = np.where(ok, 1 / np.where(ok, a, 1), 0); q = p - A; u = f * (q * h).sum(1); r = np.cross(q, E1); w = f * (r @ s); t = f * (E2 * r).sum(1)
    return bool((ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > .02)).any())
def sun(day, hour):      # direction to the sun in model axes, and strength in kW/m2
    dec = math.radians(23.45 * math.sin(2 * math.pi * (284 + day) / 365)); H = math.radians(15 * (hour - 12)); L = math.radians(LAT)
    e, n, z = -math.cos(dec) * math.sin(H), math.sin(dec) * math.cos(L) - math.cos(dec) * math.sin(L) * math.cos(H), math.sin(L) * math.sin(dec) + math.cos(L) * math.cos(dec) * math.cos(H)
    if z < .05: return None, 0
    a = math.radians(FRONT); front = e * math.sin(a) + n * math.cos(a); left = e * math.cos(a) - n * math.sin(a)          # left side of the house (-x) is clockwise from the front (90 degrees to the right on a map)
    return np.array([-left, -front, z]), 1.1 * .72 ** ((1 / z) ** .678)
DAYS = (('March to May', (80, 105, 135)), ('June to Sep', (172, 205, 240)), ('Oct to Feb', (300, 355, 45)))
def gain(pts, n):
    out = []
    for _, ds in DAYS:
        g = 0; am = 0
        for dy in ds:
            for h in np.arange(6.5, 18, 1):
                s, k = sun(dy, h)
                if k and s @ n > 0:
                    e = k * (s @ n) * np.mean([not shaded(p + n * .01, s) for p in pts]) / len(ds); g += e; am += e * (h < 12)
        out.append((g, am / g if g > 1e-6 else 0))
    return out
if __name__ == '__main__':
    sys.argv = sys.argv[:1]; sys.path.insert(0, HERE); import first_floor_model as F
    print('front faces %.0f degrees from north; direct sun in kWh per m2 per day (share before noon)' % FRONT); print('%-26s %s' % ('', '   '.join('%-14s' % n for n, _ in DAYS)))
    def row(n, g): print('%-26s %s' % (n, '   '.join('%.2f (%3.0f%%)    ' % (a, b * 100) for a, b in g)))
    NN = {('x', 1): (0, -1, 0), ('x', -1): (0, 1, 0), ('y', 1): (1, 0, 0), ('y', -1): (-1, 0, 0)}
    print('bare surfaces, nothing shading them'); far = np.array([[200., 200., 50.]])
    for n, v in (('flat roof', (0, 0, 1)), ('tiled roof', (0, -math.sin(math.atan(F.SM)), math.cos(math.atan(F.SM)))), ('front wall', (0, -1, 0)), ('back wall', (0, 1, 0)), ('left wall', (-1, 0, 0)), ('right wall', (1, 0, 0))): row('  ' + n, gain(far, np.array(v, float)))
    print('windows, with the shade of the house')
    for n, ax, p, a, b, z0, k, m, sd in F.WIN:
        if n in ('dressing 1',): sg = 1
        elif not sd: continue
        else: sg = 1 if sd > 0 else -1
        nv = np.array(NN[(ax, sg)], float); pts = [np.array([u, -(p + sg * .02), z] if ax == 'x' else [p + sg * .02, -u, z]) for u in np.linspace(a + .15, b - .15, 4) for z in np.linspace(z0 + .12, F.HD - .12, 3)]; row('  ' + n, gain(pts, nv))
