"""Ground floor furniture, curtains, skirting and marble floor, after the owner's photos of 30 December 2026.
Living and dining: places and sizes measured from two photos (camera worked out from the walls, good to about 5 cm). Bedrooms: which wall each piece stands on is from the photos, sizes partly judged. Beds keep the 75 x 60 inch mattress the owner asked for.
Left out on purpose: fans, lights, pictures, router, bowls and other small things. The kitchen and the toilets are in fittings.py. The as-built model and the drawings are not changed."""
import math, os, sys
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely import set_precision
import first_floor_model as F
from first_floor_model import M, O, bx, rod
G = .60; C = '18 Ground floor furniture'; HD = 2.70      # floor, collection, door and window heads
def made(fn): n = len(O); fn(); new = O[n:]; del O[n:]; return new
class Set:      # one piece of furniture: boxes sorted by colour, heights above the floor
    def __init__(s, n): s.n = n; s.m = {}
    def b(s, mat, x0, y0, z0, x1, y1, z1): s.m.setdefault(mat, M()).solid(bx(x0, y0, x1, y1), G + z0, G + z1); return s
    def g(s, mat, g, z0, z1): s.m.setdefault(mat, M()).solid(g, G + z0, G + z1); return s
    def out(s):
        for i, (k, m) in enumerate(s.m.items()): m.out(s.n + ('' if i == 0 else ' ' + k), C, k)
def sofa():
    x0, x1, y0, y1 = 3.33, 5.22, 9.97, 10.74; s = Set('Sofa')
    for a, sg in ((x0, 1), (x1, -1)):
        b = a + sg * .15; s.b('mahogany', a, y0, .54, b, y1, .58); s.b('mahogany', a, y0, 0, b, y0 + .06, .54); s.b('mahogany', a, y1 - .06, 0, b, y1, .54); s.b('mahogany', a, y0 + .06, .27, b, y1 - .06, .29); s.b('mahogany', a, y0 + .06, .06, b, y1 - .06, .08); s.b('mahogany', b - sg * .02, y0 + .06, .08, b, y1 - .06, .54)
    s.b('mahogany', x0 + .15, y0 + .03, .14, x1 - .15, y0 + .06, .30); s.b('mahogany', x0 + .15, y0 + .06, .26, x1 - .15, y1 - .02, .30); s.b('mahogany', x0 + .15, y1 - .04, .30, x1 - .15, y1 - .01, .70); w = (x1 - x0 - .30) / 3
    for i in range(3): a = x0 + .15 + i * w; s.g('cream', bx(a + .004, y0 + .02, a + w - .004, y1 - .06).buffer(-.02).buffer(.02), .30, .44); s.g('cream', bx(a + .004, y1 - .24, a + w - .004, y1 - .045).buffer(-.03).buffer(.03), .441, .86)
    s.out()
def bench():
    x0, x1, y0, y1 = 2.90, 3.50, 7.84, 9.57; s = Set('Wooden bench'); k = 'mahogany'
    for y in (y0, y1 - .07): s.b(k, x1 - .07, y, 0, x1, y + .07, .58); s.b(k, x0, y, 0, x0 + .06, y + .07, .62); s.b(k, x0, y - .01, .58, x1 + .04, y + .08, .61); s.b(k, x0 + .06, y + .02, .26, x1 - .07, y + .05, .38)
    s.b(k, x1 - .05, y0 + .07, .28, x1 - .01, y1 - .07, .38); s.b(k, x0 + .03, y0 + .07, .28, x0 + .06, y1 - .07, .38)
    for i in range(8): s.b(k, x0 + .05 + i * .068, y0 + .07, .385, x0 + .05 + i * .068 + .055, y1 - .07, .41)
    n = 24; w = (y1 - y0 - .02) / n; s.b(k, x0 + .005, y0 + .01, .46, x0 + .02, y1 - .01, .52); s.b(k, x0 + .005, y0 + .01, .74, x0 + .02, y1 - .01, .80)
    for i in range(n): s.b(k, x0 + .02, y0 + .01 + i * w, .42, x0 + .04, y0 + .01 + i * w + w - .012, .84)
    s.out()
def tea_table():
    x0, x1, y0, y1 = 3.92, 4.77, 8.93, 9.50; s = Set('Tea table'); k = 'mahogany'; o = bx(x0, y0, x1, y1); i = o.buffer(-.09, join_style=2); s.g(k, o.difference(i), .43, .47); s.g('glass', i, .455, .465); p = bx(x0 + .02, y0 + .02, x1 - .02, y1 - .02); s.g(k, p.difference(p.buffer(-.025, join_style=2)), .35, .43)
    for x in (x0 + .02, x1 - .10):
        for y in (y0 + .02, y1 - .10): s.b(k, x, y, 0, x + .08, y + .08, .35)
    for j in range(6): s.b(k, x0 + .06, y0 + .06 + j * .077, .12, x1 - .06, y0 + .06 + j * .077 + .062, .14)
    s.b(k, x0 + .06, y0 + .10, .08, x0 + .09, y1 - .10, .12); s.b(k, x1 - .09, y0 + .10, .08, x1 - .06, y1 - .10, .12); s.out()
TX0, TX1, TY0, TY1 = 2.68, 3.56, 5.08, 6.78
def dining_table():
    s = Set('Dining table'); o = bx(TX0, TY0, TX1, TY1); s.g('walnut', o.buffer(-.04, join_style=2).difference(o.buffer(-.07, join_style=2)), .65, .735); s.g('quartz', o.buffer(-.02).buffer(.02), .735, .76)
    for x in (TX0 + .03, TX1 - .12):
        for y in (TY0 + .03, TY1 - .12): s.b('walnut', x, y, 0, x + .09, y + .09, .735)
    s.out()
def chair(n, cx, cy, dx, dy):      # cx, cy = middle of the back's outer face, dx dy = direction the sitter faces
    s = Set('Dining chair %d' % n); k = 'oak'
    def p(a, b, z0, c, d, z1): s.b(k, cx + a * dx - b * dy, cy + a * dy + b * dx, z0, cx + c * dx - d * dy, cy + c * dy + d * dx, z1)
    for b in (-.21, .165): p(0, b, 0, .04, b + .045, .96); p(.38, b, 0, .42, b + .045, .42); p(.04, b + .01, .17, .38, b + .035, .20); p(.04, b + .01, .36, .38, b + .035, .42)
    p(.385, -.165, .36, .41, .165, .42); p(.01, -.165, .36, .035, .165, .42)
    for i in range(6): p(.04 if i else .005, -.21 + i * .0705, .42, .43, -.21 + i * .0705 + .062, .445) if 0 < i < 5 else p(.045, -.21 + i * .0705, .42, .43, -.21 + i * .0705 + .062, .445)
    for z0, z1 in ((.89, .96), (.79, .815), (.68, .705), (.55, .60)): p(.008, -.165, z0, .032, .165, z1)
    for b in (-.07, .035): p(.012, b, .60, .028, b + .035, .89)
    s.out()
def cloth(m, ax, c, a, b, z0, z1, per=.11, amp=.032):      # hanging cloth in even folds
    k = max(8, int(abs(b - a) / per * 8)); P = [(a + (b - a) * i / k, c + amp * math.sin(2 * math.pi * abs(b - a) * i / k / per)) for i in range(k + 1)]; m.solid(LineString(P if ax == 'x' else [(y, x) for x, y in P]).buffer(.004, cap_style=2, join_style=2), G + z0, G + z1)
def curtain(n, ax, c, ends, drops):
    r = M(); z = HD + .055; q = lambda t: (t, c, z) if ax == 'x' else (c, t, z); rod(r, q(ends[0]), q(ends[1]), .013, 10); [rod(r, q(e), q(e + (.05 if e == max(ends) else -.05)), .024, 10) for e in ends]; r.out('Curtain rod ' + n, C, 'ivory')
    for k in ('curtain', 'lace'):
        m = M(); [cloth(m, ax, c, a, b, .05, z - G + .035) for a, b, w in drops if w == k]; m.V and m.out('Curtain ' + n + (' lace' if k == 'lace' else ''), C, k)
def bed(n, x, y, head, w, kind):      # frame corner x, y; head = 'x0' or 'x1'; same mattress size as upstairs
    L, W = F.QL + .08, F.QW + .08; s = Set('Bed ground ' + n); X = (lambda a: x + a) if head == 'x0' else (lambda a: x + L - a)      # a = distance from the head end
    def b(mat, a, c, z0, d, e, z1): s.b(mat, X(a), y + c, z0, X(d), y + e, z1)
    def board(a, d, h, lo):      # frame, level slats at both sides, upright boards in the middle
        for c in (0, W - .07): b(w, a, c, 0, d, c + .07, h)
        b(w, a, .07, h - .08, d, W - .07, h); b(w, a, .07, lo, d, W - .07, lo + .07); u = W * .27; v = W * .73; e = a + (d - a) * .25; f = a + (d - a) * .75; z = h - .08 - lo - .07; ns = max(3, int(z / .075))
        for c in (u - .03, v - .03): b(w, a, c, lo + .07, d, c + .06, h - .08)
        for i in range(ns): q = lo + .07 + z * (i + .5) / ns; b(w, e, .07, q - .018, f, u - .03, q + .018); b(w, e, v + .03, q - .018, f, W - .07, q + .018)
        nb = 9; t = (v - u - .06) / nb
        for i in range(nb): b(w, e, u + .03 + i * t, lo + .07, f, u + .03 + i * t + t - .008, h - .08)
    if kind == 'boards': board(-.05, 0, .95, .30); board(L, L + .05, .46, .08)
    else: b(w, -.05, 0, 0, 0, W, .59); b(w, L, 0, 0, L + .05, W, .08 + .42)
    b(w, 0, 0, .14, L, W, .28); b('linen', .04, .04, .28, L - .04, W - .04, .50); b('bedsheet', .02, .02, .32, L - .02, W - .02, .515); top = .51      # one plain colour
    for i in (0, 1): c = .12 + i * (W / 2 - .02); s.g('linen', bx(X(.10), y + c, X(.52), y + c + W / 2 - .20).buffer(-.05).buffer(.05), top + .005, .63)
    s.out(); return s
def old_wardrobe():      # carved wooden one with a mirror, under the loft of the rear dressing room, front towards the bed
    x0, x1, y0, y1, h = .24, .74, .42, 1.42, 1.86; s = Set('Old wardrobe'); k = 'oak'; s.b(k, x0, y0, .08, x1, y1, h); s.b(k, x0, y0 - .03, h, x1 + .03, y1 + .03, h + .06); s.b(k, x0, y0 + .08, h + .06, x1 + .01, y1 - .08, h + .12); ym = (y0 + y1) / 2
    for y in (y0, y1 - .07):
        for x in (x0, x1 - .07): s.b(k, x, y, 0, x + .07, y + .07, .08)
    for a, b in ((y0 + .04, ym - .004), (ym + .004, y1 - .04)): s.b(k, x1, a, .66, x1 + .015, b, h - .06); s.b(k, x1, a, .14, x1 + .015, b, .60)
    s.b('chrome', x1 + .015, y0 + .15, .76, x1 + .018, ym - .11, h - .16); s.b(k, x1 + .015, ym + .11, .76, x1 + .025, y1 - .15, h - .16); s.b('steel', x1 + .015, ym - .04, 1.24, x1 + .04, ym - .02, 1.26); s.b('steel', x1 + .015, ym + .02, 1.24, x1 + .04, ym + .04, 1.26); s.out()
def new_wardrobe():      # dark red frame, three glossy doors, long handles
    x0, x1, y0, y1, h = 6.905, 7.49, 9.47, 10.85, 1.90; s = Set('Wardrobe front bedroom'); s.b('mahogany', x0, y0, 0, x1, y1, h); w = (y1 - y0 - .16) / 3
    for i in range(3): a = y0 + .08 + i * w; s.b('panel', x1, a + .003, .08, x1 + .012, a + w - .003, h - .08)
    for y in (y0 + .08 + w - .06, y0 + .08 + w + .04, y0 + .08 + 2 * w + .04): s.b('chrome', x1 + .012, y, .86, x1 + .035, y + .018, 1.20)
    s.out()
def loft(): M().solid(bx(.23, .23, 2.10, 1.54), HD, HD + .08).out('Loft rear dressing', C, 'wall')
def wall_layers():      # the ground floor walls as built: living and dining are one open hall, with only a shallow beam where the paper plan has a wall. Seen in two photos, beam measured from them
    import numpy as np; w = F.OLD['Walls ground floor']; P = np.array(w['v']); zs = sorted({round(float(z), 4) for z in P[:, 2]}); out = []; g = Polygon(); HALL = bx(2.64, 7.51, 6.67, 7.74); BEAM = 3.67
    def flat(z, up):      # level faces at this height that look up or down
        q = []
        for f in w['f']:
            if abs(P[f][:, 2] - z).max() < 1e-3:
                p = Polygon([(P[i][0], P[i][1]) for i in f])
                if p.exterior.is_ccw == up: q.append(Polygon([(x, -y) for x, y in p.exterior.coords]))
        return unary_union(q)
    for a, b in zip(zs, zs[1:]):
        g = g.difference(flat(a, True).buffer(1e-6)).union(flat(a, False)).buffer(1e-5, join_style=2).buffer(-1e-5, join_style=2)
        for c, d in ((a, min(b, BEAM)), (max(a, BEAM), b)):
            if d - c > 1e-6: out.append((c, d, set_precision(g.difference(HALL) if d <= BEAM + 1e-6 else g, 1e-3)))
    return out, w
def walls(): L, w = wall_layers(); M().bands(L).out(w['n'], w['c'], w['m'])
def skirting():
    foot = wall_layers()[0][0][2]
    import rooms; ring = foot.buffer(.012, join_style=2).difference(foot)
    for n in ('Living', 'Dining', 'Rear bedroom', 'Rear dressing', 'Front bedroom', 'Store'): M().solid(ring.intersection(rooms.GROUND[n].buffer(.001)), G, G + .10).out('Skirting ' + n.lower(), C, 'marble')
def floor(): o = next(q for q in F.OLD.values() if q['n'] == 'Floor finish'); O.append(dict(o, m='gfloor'))      # same shape as built, with the marble picture on it
def everything():
    floor(); walls(); skirting(); sofa(); bench(); tea_table(); dining_table(); xm = 3.06; ya, yb = 6.26, 5.60
    for i, a in enumerate(((3.61, ya, -1, 0), (3.61, yb, -1, 0), (2.61, ya, 1, 0), (2.61, yb, 1, 0), (xm, 6.99, 0, -1), (xm, 4.87, 0, 1))): chair(i + 1, *a)
    curtain('dining', 'y', 1.90, (4.62, 6.70), [(5.79, 6.46, 'curtain'), (5.48, 5.77, 'lace'), (4.93, 5.46, 'curtain')])
    curtain('living side', 'y', 2.73, (8.52, 10.34), [(9.66, 10.26, 'curtain'), (9.36, 9.64, 'lace'), (8.78, 9.34, 'curtain')])
    curtain('sitout window 1', 'x', 10.80, (2.98, 3.80), [(3.28, 3.72, 'lace')]); curtain('sitout window 2', 'x', 10.80, (4.13, 4.97), [(4.48, 4.92, 'lace')])
    curtain('front bedroom', 'x', 10.80, (8.05, 9.98), [(9.31, 9.80, 'curtain'), (8.83, 9.29, 'lace'), (8.25, 8.81, 'curtain')])
    bed('rear', 2.32, 3.555 - F.QW - .08, 'x0', 'mahogany', 'boards'); bed('front', 11.03 - F.QL - .08, 9.08, 'x1', 'oak', 'plain'); old_wardrobe(); new_wardrobe(); loft()
PARTS = made(everything)
SHOW = ('Sofa', 'Wooden bench', 'Tea table', 'Dining table', 'Bed ground', 'Old wardrobe', 'Wardrobe front')      # outlines on the small plan
