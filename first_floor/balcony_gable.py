"""The A roof over the balcony. roof = a real small roof joined into the front roof: the owner's choice, part of the design from phase 1 on. apply() puts it into a list of parts.
frame = a light A frame at the front edge, and plain = the straight front roof: kept only to compare on the page.
Usage: python first_floor/balcony_gable.py      writes Balcony_A_shape_options.png"""
import cv2, json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = sys.argv[:1]
import numpy as np, first_floor_model as F, elevations as E, sketch as K
from first_floor_model import bx, U, M, O, main, YR, YE_, EX, TK, SM, R_, clay, ridge, TW_, TS
from shapely.geometry import Polygon
X0, X1 = 1.72, 6.68; GX = (X0 + X1) / 2; ZE = main(0, YE_); GS = .50; ZT = ZE + GS * (GX - X0); gz = lambda x, y=0: ZT - GS * abs(x - GX); YA = YE_ - (ZT - ZE) / SM      # YA: where the ridge runs into the front roof
def made(fn): n = len(O); fn(); new = O[n:]; del O[n:]; return new
KEEP_ = []
def comps(o):      # separate bodies of a part, as lists of point numbers
    p = list(range(len(o['v'])))
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for f in o['f']:
        for i in f[1:]: p[r(i)] = r(f[0])
    c = {}
    for i in range(len(p)): c.setdefault(r(i), []).append(i)
    return list(c.values())
def pick(o, ids, name=None):
    ids = sorted(ids); k = {i: j for j, i in enumerate(ids)}; return dict(o, n=name or o['n'], v=[o['v'][i] for i in ids], f=[[k[i] for i in f] for f in o['f'] if f[0] in k])
def mid(v): v = np.array(v); return (v[:, 0].min() + v[:, 0].max()) / 2, -(v[:, 1].min() + v[:, 1].max()) / 2
def slats(m, y, z0):
    for i in range(1, 33):
        x = X0 + .10 + (X1 - X0 - .2) * i / 33; z1 = gz(x) - TK - .02
        if z1 > z0 + .05: m.solid(bx(x - .02, y, x + .02, y + .04), z0, z1)
def frame():
    y = YE_ + .13; f = M(); s = M(); c = M()
    for a, b in ((X0 - .06, GX), (GX, X1 + .06)): f.solid(bx(a, y, b, y + .06), lambda x, y_=0: gz(x) - .15, lambda x, y_=0: gz(x) + .02); c.solid(bx(a, y - .06, b, y + .16), lambda x, y_=0: gz(x) + .02, lambda x, y_=0: gz(x) + .035)
    f.solid(bx(X0, y, X1, y + .06), ZE + .06, ZE + .12)
    slats(s, y + .01, ZE + .12); f.out('A frame', R_, 'navy'); s.out('A frame slats', R_, 'teak'); c.out('A frame cover strip', R_, 'sheet')
def roof():
    from shapely.geometry import Point
    tri = Polygon([(X0, YE_ + .05), (X0, YE_), (GX, YA), (X1, YE_), (X1, YE_ + .05)]); g = F.ROOF[0][0].difference(tri); YF = YE_ + .40; c = M(); fr = M(); bt = M(); r = M()
    c.solid(g, F.under(main), lambda x, y=0: main(x, y) - TK + .02); r.solid(g, lambda x, y=0: main(x, y) - TK + .02, main); r.solid(bx(X1, YE_, EX, YE_ + .04), lambda x, y=0: main(x, y) - .012, main); far = tri.buffer(.02)
    clay(r, main, lambda u, w: (1.72 + u, YR + .03 + w), 43, 17, lambda x, y: not far.contains(Point(x, y)), (0, 1))
    for x in [1.98 + 1.04 * k for k in range(10)]: e = YE_ - .02 if x > X1 else YE_ - (gz(x) - ZE) / SM; fr.solid(bx(x - .025, YR + .01, x + .025, e), lambda a, b=0: main(a, b) - TK - .10, lambda a, b=0: main(a, b) - TK)
    for k in range(16): [bt.solid(q, lambda a, b=0: main(a, b) - TK - .022, lambda a, b=0: main(a, b) - TK) for q in F.polys(bx(1.72, YR + .12 + .29 * k, EX, YR + .142 + .29 * k).difference(tri))]
    for a, b, sg in ((X0, GX, -1), (GX, X1, 1)):
        h = Polygon([(X0, YE_), (GX, YA), (X1, YE_), (X1, YF), (X0, YF)]).intersection(bx(a, 0, b, 30)); m = M(); m.solid(h, lambda x, y=0: gz(x) - .10, lambda x, y=0: gz(x) - .08); m.out('A roof ceiling ' + str(a), R_, 'ctile'); m = M(); m.solid(h, lambda x, y=0: gz(x) - .08, gz)
        clay(m, gz, lambda u, w, sg=sg: (GX + sg * w, YF - u), 14, 9, lambda x, y, h=h: h.buffer(.02).contains(Point(x, y)), (sg, 0)); m.out('A roof tiles ' + str(a), R_, 'gtile')
    g = F.W.intersection(tri); w = M()      # the wall behind the balcony goes up to the new ceiling, or there would be a gap into the room
    for q in F.polys(g): w.solid(q, F.under(main), lambda x, y=0: max(gz(x) - .09, F.under(main)(x, y) + .001))
    w.out('A roof wall top', R_, 'wall'); c.out('Clay ceiling tiles', R_, 'ctile'); r.out('Front clay tiles', R_, 'rtile'); fr.out('Roof rafters', R_, 'steel'); bt.out('Roof battens', R_, 'steel'); m = M(); ridge(m, (GX, YF + .04), (GX, YA - .12), ZT + .01, 8); m.out('A roof ridge tiles', R_, 'gtile')
    f = M(); s = M(); v = M()
    for a, b in ((X0 - .05, GX), (GX, X1 + .05)): f.solid(bx(a, YF, b, YF + .03), lambda x, y=0: gz(x) - .17, lambda x, y=0: gz(x) + .04)
    f.solid(bx(X0, YE_ - .02, X1, YE_ + .06), ZE - .15, ZE - .03); slats(s, YE_, ZE - .03); f.out('A roof boards', R_, 'navy'); s.out('A roof slats', R_, 'teak')
    for xe, sg in ((X0, -1), (X1, 1)):
        n = 12; pts = [(xe + (GX - xe) * i / n, YE_ + (YA - YE_) * i / n) for i in range(n + 1)]      # gutters in the two inner corners
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]): v.solid(Polygon([(xa - .05, ya), (xb - .05, yb), (xb + .05, yb), (xa + .05, ya)]).buffer(0), lambda x, y=0: main(x, y) + .004, lambda x, y=0: main(x, y) + .010)
        v.solid(bx(xe, YE_ + .06, xe + sg * .10, YF), ZE - .16, ZE - .06)
    v.out('Corner gutters', R_, 'steel'); bf = M(); fb = U(bx(F.X2, F.YB + F.tb, F.X2 + F.t, F.Y3), bx(F.X2, F.Y3 - F.t, 6.67, F.Y3)); cp = bx(3.0, F.Y3 - F.t, 5.4, 30); yc = F.Y3 - F.t / 2      # top of the balcony beam: filled up to the ceiling at the ends, a steep cap in the middle where the A roof leaves room above it, so no bird can sit there
    for q in F.polys(fb.difference(tri).difference(cp)): bf.solid(q, F.BM, lambda x, y=0: max(main(x, y) - TK, F.BM + .001))
    for q in F.polys(fb.intersection(tri).difference(cp)): bf.solid(q, F.BM, lambda x, y=0: max(gz(x) - .09, F.BM + .001))
    for a, b in ((F.Y3 - F.t, yc), (yc, F.Y3)): bf.solid(bx(3.0, a, 5.4, b), F.BM, lambda x, y=0: F.BM + .002 + 1.25 * (F.t / 2 - abs(y - yc)))
    bf.out('Balcony beam infill', F.W_, 'wall'); old = next((o for o in O if o['n'] == 'Roof gutters'), None)
    for ids in comps(old) if old else []:      # roof drains at the back stay as they are
        if mid([old['v'][i] for i in ids])[1] < 7.6: q = pick(old, ids); k = len(KEEP_); KEEP_.append(q)
    gt = M(); ze = ZE - TK; h = bx(X1 + .1, YE_, EX, YE_ + .11); gt.solid(h, ze - .02, ze); gt.solid(h.difference(h.buffer(-.02, join_style=2)), ze, ze + .10); gt.out('Roof gutters', R_, 'steel')
    for q in KEEP_: n = len(O[-1]['v']); O[-1]['v'] += q['v']; O[-1]['f'] += [[i + n for i in f] for f in q['f']]
    KEEP_.clear()
    b = M(); b.solid(bx(X0 - .05, YR - .05, EX + .05, YR), main(0, YR) - TK - .05, main(0, YR) + .07); [b.solid(bx(q, YR, q + .05, YE_), lambda x, y=0: main(x, y) - TK - .12, lambda x, y=0: main(x, y) + .05) for q in (EX, X0 - .05)]; b.solid(bx(X1, YE_, EX, YE_ + .012), lambda x, y=0: main(x, y) - TK - .12, lambda x, y=0: main(x, y) - .014); b.out('Roof edge boards', R_, 'navy')
# rough prices in rupees: low, high. Judged rates, no quotes
NEW, PLAIN = [], []      # parts of the A roof, and the parts of the straight roof they replace
def apply(L):
    if any(o['n'] == 'A roof boards' for o in L): return L
    if not NEW: NEW.extend(made(roof))
    names = {o['n'] for o in NEW} | {'Gutter straps'}; PLAIN[:] = [o for o in L if o['n'] in names]; L[:] = [o for o in L if o['n'] not in names] + NEW; return L
Q = 10.764; run = math.hypot(math.hypot(GX - X0, YE_ - YA), ZT - ZE) * 2; raf = 2 * math.hypot(GX - X0, ZT - ZE)
gross = 2 * (.5 * (GX - X0) * (YE_ - YA) + (GX - X0) * .40) * math.hypot(1, GS); cut_ = (GX - X0) * (YE_ - YA) * math.hypot(1, SM)
def costs(TILE, CEIL): return dict(frame=[('Steel frame, about %.0f kg, painted and fitted' % (4.0 * (raf + 2 * (GX - X0))), 4.0 * (raf + 2 * (GX - X0)) * 120, 4.0 * (raf + 2 * (GX - X0)) * 160), ('Slats and cover strip', 4000, 7000)],
            roof=[('Extra clay tiles, both layers, and cutting waste, %.0f sq ft' % ((gross - .6 * cut_) * Q), (gross - .6 * cut_) * Q * (TILE[0] + CEIL[0]), (gross - .6 * cut_) * Q * (TILE[1] + CEIL[1])), ('Two corner gutters, %.0f ft' % (run * 3.28), run * 3.28 * 250, run * 3.28 * 450), ('Extra steel, about 70 kg', 70 * 110, 70 * 150), ('Slats, boards and extra labour', 8000, 14000)])
def tot(COST): return {k: tuple(sum(x[i] for x in v) * m for i, m in ((1, 1.1 * 1.1), (2, 1.15 * 1.1))) for k, v in COST.items()}      # contractor's charge and 10% spare
def shot(a): p, view = a; return K.sketch(p, view, 1000, 640) if view == 'left' else E.draw(p, 'front')
if __name__ == '__main__':
    import cost as C; COST = costs(C.TILE, C.CEIL); TOT = tot(COST)
    for k in COST: print(k, *['\n   %-70s %6.0f to %6.0f' % x for x in COST[k]], '\n   together %.0f to %.0f' % TOT[k])
    print('peak %.2f m, front roof top %.2f m, corner gutters %.1f m' % (ZT, main(0, YR), run)); A_ = E.merged(os.path.join(HERE, 'first_floor_geometry.json')); apply(O); names = {o['n'] for o in NEW}; base = [o for o in A_ if o['n'] not in names] + PLAIN; P = [base, base + made(frame), A_]
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(shot, [(p, v) for v in ('left', 'front') for p in P]))
    col = []
    for i, t in enumerate(('Plain', 'Light A frame, main roof untouched', 'A roof joined in, chosen')):
        c = '' if i == 0 else '+ about Rs %.0f,000 to %.0f,000' % tuple(round(q / 1000) for q in TOT[('frame', 'roof')[i - 1]]); f = R[3 + i]; f = cv2.resize(f, (1000, round(f.shape[0] * 1000 / f.shape[1])), interpolation=cv2.INTER_AREA); im = np.full((130 + 640 + f.shape[0], 1000, 3), 255, np.uint8); im[110:750] = R[i]; im[770:770 + f.shape[0]] = f
        cv2.putText(im, t, (16, 46), cv2.FONT_HERSHEY_DUPLEX, 1.05, (30, 30, 30), 2, cv2.LINE_AA); cv2.putText(im, c, (16, 90), cv2.FONT_HERSHEY_DUPLEX, .9, (60, 60, 60), 1, cv2.LINE_AA); col.append(im); col.append(np.full((im.shape[0], 20, 3), 255, np.uint8))
    im = np.concatenate(col[:-1], 1); im = np.concatenate([im, np.full((60, im.shape[1], 3), 255, np.uint8)]); cv2.putText(im, 'Design idea. Rough prices, not quotes. An engineer must check the fixings against wind.', (16, im.shape[0] - 14), cv2.FONT_HERSHEY_DUPLEX, .8, (90, 90, 90), 1, cv2.LINE_AA); cv2.imwrite(os.path.join(HERE, 'Balcony_A_shape_options.png'), im[:, :, ::-1])
