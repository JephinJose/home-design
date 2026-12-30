"""First floor concept on top of the as-built house. A design proposal, not a record of the house.

Reads model/house_geometry.json (never changes it) and writes first_floor_geometry.json:
  remove : parts of the as-built model that go or get rebuilt
  parts  : new and moved parts
All heights here are final heights in metres. Plan axes as in house_model.py: x right, y towards the front.
Usage: python first_floor/first_floor_model.py [budget|blend|long|balcony|bedroom|sweep|split|single]     budget = blend at the lowest cost: metal sheet for tiles, cement floors, bare rooms, no bars in the drying area (current); blend = tiles sloping to the front, flat concrete behind with the water tank; long = all tiled, ridge side to side; balcony or bedroom = the same with a front gable there; the last three are earlier ideas the owner did not like
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, os.path.join(ROOT, 'model'))
import geom
from geom import *
O = geom.O
VAR = sys.argv[1] if len(sys.argv) > 1 else 'budget'
OLD = {o['n']: o for o in json.load(open(os.path.join(ROOT, 'model', 'house_geometry.json')))}
t = .23; X1, X2, X3, X4 = 1.58, 2.41, 6.90, 11.33; Y1, Yt, Y2, Y3 = 3.80, 5.21, 7.74, 11.10
SB, RF = 3.90, 4.00            # existing slab
FF, HD = 4.02, 6.12            # new floor finish, door and window heads (2.1 m above floor, as downstairs)
CL, R2 = 7.02, 7.14             # lowest clear height is 3.0 m; the only flat slab is the one over the stairs, under the roof, for the water tank
YF = Y3                         # front face of the front bedroom, on the wall below
YB = 9.34; tb = .15                 # wall between bathroom 1 / dressing and the balcony
A, W_, C, R_, F_, L_ = '11 First floor base', '12 First floor walls', '13 First floor doors and windows', '14 First floor roof', '15 First floor fittings', '16 First floor furniture'
LB = '17 First floor room names'
REMOVE = ['Parapet', 'Front curb', 'Terrace railing', 'Stair room walls', 'Stair room roof', 'Door terrace frame', 'Door terrace leaf', 'Water tank', 'Pipes and spouts', 'Chimney pipe', 'Chimney mouth', 'Stair tower slot glass']
GABLE = [n for n in OLD if n.startswith('Gable')]
REMOVE += GABLE

def moved(n, dx, dy, dz, coll): o = OLD[n]; O.append(dict(n=n, c=coll, m=o['m'], v=[[round(a + dx, 4), round(b - dy, 4), round(c + dz, 4)] for a, b, c in o['v']], f=o['f']))

# ---- roof shape: regions in plan, each one plane. No valleys anywhere, so water always runs straight to a gutter
EX, TK = 11.93, .15             # right eave, roof thickness
ov = U(bx(-.75, -.75, EX, 4.35), bx(.85, -.75, EX, 8.30), bx(1.66, -.75, EX, 12.10))     # follows the steps of the house, deep overhangs
if VAR == 'sweep':
    AX, AZ, SL, SR = 8.60, 9.60, .28, .60
    ROOF = [(ov.intersection(bx(-5, -5, AX, 20)), lambda x, y=0: AZ - SL * (AX - x)), (ov.intersection(bx(AX, -5, 20, 20)), lambda x, y=0: AZ - SR * (x - AX))]
elif VAR == 'split': ROOF = [(ov.intersection(bx(-5, -5, 20, 5.10)), lambda x, y=0: 7.25 + .22 * y), (ov.intersection(bx(-5, 5.10, 20, 20)), lambda x, y=0: 9.45 - .36 * (y - 5.10))]
else: ROOF = [(ov, lambda x, y=0: 7.19 + .20 * x)]
def under(z): return lambda x, y=0: z(x, y) - TK

# tiled roofs after recent Kerala homes: ridge runs side to side, slope faces the front. Styles: long = no gable, balcony = open gable over the balcony, bedroom = gable over bedroom 1
LC = VAR == 'budget'; BL = VAR in ('blend', 'budget'); TILE = BL or VAR in ('long', 'balcony', 'bedroom'); WT = 6.58 if TILE else CL     # top of the straight part of the walls
if TILE:
    SM, YR, YE_ = (.53, 7.30, 12.05) if BL else (.47, 5.55, 12.05); ZR = 6.85 + SM * (Y3 - YR)               # 25 degrees, the least that clay tiles need
    main = lambda x, y=0: ZR - SM * abs(y - YR); mo_ = U(bx(1.05, -.75, EX, 8.30), bx(1.72, -.75, EX, YE_))
    wing = bx(-.75, -.75, 2.03, 4.35); wz = lambda x, y=0: 6.77 + SM * x      # small lower roof over bathroom 2, leans on the main wall
    HP = (6.77 - main(0, 0)) / SM             # the two roofs meet on the line y = x + HP, an outward corner (hip), so no water collects there
    hip = Polygon([(-.75, -.75), (1.05, -.75), (1.05, 1.05 + HP), (-.75 - HP, -.75)]) if -.75 - HP > -.75 else Polygon([(-.75, -.75), (1.05, -.75), (1.05, 1.05 + HP), (-.75, -.75 + HP)])
    low = wing.intersection(Polygon([(-9, -9 + HP), (9, 9 + HP), (-9, 9 + HP)]))
    GB_ = None
    if VAR == 'balcony': GB_ = (4.44, 8.25, .52, 1.62, 7.26)                  # ridge x, ridge height, slope, left and right edge
    if VAR == 'bedroom': GB_ = (9.00, 8.72, .60, 6.07, EX)
    ROOF = []; front = mo_.intersection(bx(-5, YR, 20, 20)); ROOF.append((U(mo_.intersection(bx(-5, -5, 20, YR)), hip), main))
    if GB_:
        gx, gz, gs, g0, g1 = GB_; yv = lambda x: YR + (ZR - (gz - gs * abs(x - gx))) / SM     # where the gable meets the long slope
        gl = Polygon([(g0, YE_ + .25), (g0, min(yv(g0), YE_ + .25)), (gx, yv(gx)), (gx, YE_ + .25)]); gr = Polygon([(g1, YE_ + .25), (gx, YE_ + .25), (gx, yv(gx)), (g1, min(yv(g1), YE_ + .25))])
        gf = lambda x, y=0: gz - gs * abs(x - gx); front = front.difference(U(gl, gr)); ROOF += [(gl, gf), (gr, gf)]
    ROOF.append((front, main)); ROOF.append((low.difference(bx(1.05, 3.80, 9, 9)), wz)); ov = U(*[g for g, z in ROOF])
if BL:       # tiles slope to the front; flat concrete behind them; the stair walls go up a little higher and carry the water tank, as on the house today
    RT, TD, PH = CL + TK, 7.80, .40 if LC else .70                                            # top of flat roof, top of tank deck, parapet height
    TB = bx(8.95, 4.98, X4, 7.51); HX = bx(9.41, 4.20, 10.11, 4.94)            # tank deck on the stair walls; roof hatch above the ladder, right beside the deck
    DR = bx(X3, -.70, EX, 3.57); zd_ = lambda x, y=0: 7.10 - .14 * (3.57 - y)     # drying area: light sheet roof falling to the back, 8 degrees
    FR = U(bx(-.18, -.35, 11.68, 3.98), bx(1.40, -.35, 11.68, 7.51), bx(1.40, 7.4, 1.72, 7.92)).difference(bx(X3, -5, 20, 3.57)); fl_ = FR.difference(TB)
    ROOF = [(bx(1.72, YR, EX, YE_), main), (fl_, lambda x, y=0: RT), (TB, lambda x, y=0: TD), (DR, zd_)]; ov = U(*[g for g, z in ROOF])

# ---- rooms (clear sizes), used for floors, names, areas and the plan drawing
ROOMS = {
 'BEDROOM 1': bx(X3, Y2, X4 - t, YF - t), 'DRESSING 1': bx(5.05, Y2, 6.67, YB), 'BATH 1': bx(X2 + t, Y2, 4.95, YB),
 'BALCONY': bx(X2 + t, YB + tb, 6.67, 11.12),
 'BEDROOM 2': bx(2.26, t, 6.67, 3.57), 'DRESSING 2': bx(t, t, 2.03, 1.32), 'BATH 2': bx(t, 1.42, 2.03, 3.57),
 'MULTI-PURPOSE ROOM': bx(X3, t, X4 - t, 3.57), 'ALCOVE': bx(9.22, 3.57, X4 - t, 4.98), 'STORAGE': bx(7.97, Y1, 9.12, 4.98),
 'LOUNGE': bx(X1 + t, Y1, 5.40, Y2 - t), 'HALLWAY': U(bx(5.40, Y1, 7.12, Y2 - t), bx(7.12, Y1, 7.87, 4.98), bx(7.12, 6.385, 8.42, Y2 - t))}
if BL: ROOMS = {{'MULTI-PURPOSE ROOM': 'DRYING AREA', 'ALCOVE': 'LADDER TO TANK'}.get(n, n): g for n, g in ROOMS.items()}
hole = U(bx(7.35, Yt, X4 - t, 6.385), bx(8.42, 6.30, X4 - t, Y2 - t))     # stair opening, unchanged

# ---- walls: (outline) and openings (plan rectangle, bottom, top)
W = U(bx(0, 0, X4, t), bx(0, 0, t, Y1), bx(0, 3.57, 9.22, Y1), bx(X1, 3.57, X1 + t, Y2), bx(X1, Y2 - t, X4, Y2), bx(X2, Y2 - t, X2 + t, YB + tb),
      bx(2.03, 0, 2.26, Y1), bx(6.67, 0, X3, Y1), bx(X4 - t, 0, X4, YF), bx(6.67, Y2 - t, X3, YF), bx(6.67, YF - t, X4, YF), bx(7.12, 4.98, X4, Yt),
      bx(X2, YB, X3, YB + tb), bx(4.95, Y2 - .01, 5.05, YB + .01), bx(t - .01, 1.32, 2.04, 1.42), bx(7.87, 3.79, 7.97, 4.99), bx(9.12, 3.79, 9.22, 4.99))
OPEN = []
FL_ = RF
def dr(r, top=HD): OPEN.append((r, FL_, top))
D = {'bedroom 2': ('x', 3.685, 5.67, 6.67), 'multi-purpose': ('x', 3.685, X3, 7.87), 'bedroom 1': ('x', Y2 - .115, 6.95, 7.90), 'bath 2': ('x', 1.37, 1.17, 1.97), 'bath 1': ('y', 5.0, 8.30, 9.10), 'storage': ('y', 7.92, 4.02, 4.77)}
if BL: D = {'drying area' if n == 'multi-purpose' else n: v for n, v in D.items()}
TH = {'bath 2': .10, 'bath 1': .10, 'storage': .10}
for n, (ax, p, a, b) in D.items():
    h = TH.get(n, t) / 2; dr(bx(a, p - h, b, p + h) if ax == 'x' else bx(p - h, a, p + h, b))
dr(bx(2.03, .33, 2.26, 1.23)); dr(bx(6.67, 7.84, X3, 9.24), 6.62); BD = (9.60, YF - t - .07); dr(bx(6.67, BD[0], X3, BD[1]))   # openings to dressings, balcony door
ALC = bx(9.22, 3.57, X4 - t, Y1)                                                    # alcove opens fully to the multi-purpose room, beam above
S0, V0 = 4.62, 5.67                                                                 # sill of big windows and of ventilators, as downstairs
# name, wall direction, wall middle, from, to, sill, panels, colour, outward side. All windows have two or more panels and a cross bar
FW = (7.75, 10.25)
WIN = [('bedroom 2', 'x', .115, 4.55, 6.55, S0, 3, 'dark', -1), ('multi-purpose', 'x', .115, 7.71, 9.71, S0, 3, 'dark', -1), ('multi-purpose side', 'y', X4 - .115, 1.00, 2.80, S0, 3, 'dark', 1),
       ('stairs', 'y', X4 - .115, 5.70, 7.00, S0, 3, 'dark', 1), ('lounge', 'y', X1 + .115, 4.65, 6.65, S0, 3, 'dark', -1), ('bedroom 1 side', 'y', X4 - .115, 8.25, 10.05, S0, 3, 'dark', 1),
       ('bedroom 1 front', 'x', YF - .10, *FW, S0, 4, 'teak', 2), ('dressing 1', 'x', YB + .075, 5.20, 6.50, 4.92, 3, 'teak', 0),
       ('bath 2', 'y', .115, 1.70, 2.60, V0, 2, 'dark', -1), ('bath 1', 'y', X2 + .115, 8.30, 9.10, V0, 2, 'dark', -1), ('alcove', 'y', X4 - .115, 3.92, 4.82, V0, 2, 'dark', 1)]
if BL:       # drying area: solid to 1.2 m, open above it behind bars and mesh
    WIN = [w for w in WIN if w[0] not in ('multi-purpose', 'multi-purpose side', 'alcove')] + ([] if LC else [('bedroom 2 high', 'y', 6.785, 1.55, 2.65, V0, 2, 'dark', 0)]); DZ = 5.22; DW = U(bx(X3, 0, X4, t), bx(X4 - t, 0, X4, 3.57)); OPEN.append((DW, DZ, WT))
for n, ax, p, a, b, z0, k, m, sd in WIN: OPEN.append((bx(a, p - .14, b, p + .14) if ax == 'x' else bx(p - .14, a, p + .14, b), z0, HD))
zs = sorted({SB, RF, WT} | {z for _, a, b in OPEN for z in (a, b) if z <= WT}); L = []
slab = U(bx(-.18, -.35, 11.68, 4.0), bx(1.40, -.35, 11.68, 7.94), bx(2.23, -.35, 11.68, 11.30)).difference(bx(6.67, Y3 - t, 20, 20))
for a, b in zip(zs, zs[1:]):
    if a < RF: g = W.difference(slab)      # the front wall has no slab under it once the old slanted roof is gone
    else:
        cut = [r for r, z0, z1 in OPEN if z0 <= a + 1e-6 and z1 >= b - 1e-6]; g = W.difference(U(*cut)) if cut else W
    L.append((a, b, g))
L = [q for q in L if not q[2].is_empty]; M().bands(L).out('First floor walls', W_, 'wall')
B('Alcove beam', W_, 'wall', 9.22, 3.57, 6.40, X4 - t, Y1, CL if BL else WT)
wreg = [(g, z) for g, z in ROOF]
if TILE:      # the main wall rises behind the small lower roof
    wreg = [(ROOF[0][0].intersection(bx(-5, 7.51, 20, 20)), main)] + ROOF[1:3] if BL else wreg[:-1] + [(low.intersection(bx(-1, -1, 1.05, 4.4)), wz)]
VH = [(bx(3.30, 7.51, 4.50, 7.74), 7.75, 8.30), (bx(7.45, 7.51, 8.65, 7.74), 7.75, 8.30), (bx(10.20, 4.98, 11.05, Yt), 7.33, 7.62)] if BL else []      # real openings that let hot air out: bath 1, bedroom 1, top of the stairs
for i, (g, z) in enumerate(wreg):
    m = M(); full = W.intersection(g).difference(bx(1.0, .23, 2.03, 3.57) if TILE and not BL else Polygon()); hs = [h for h in VH if full.contains(h[0].centroid)]
    m.solid(full.difference(U(*[h[0] for h in hs])) if hs else full, WT, under(z))
    for r, z0, z1 in hs: m.solid(r, WT, z0); m.solid(r, z1, under(z))
    m.out(f'First floor walls under the roof {i + 1}', W_, 'wall')
if VAR == 'split':
    e = M(); e.solid(bx(X1, 4.98, X4, Yt), 8.30, 8.55); e.solid(U(*[bx(X1 + i * (X4 - X1 - .12) / 8, 4.98, X1 + i * (X4 - X1 - .12) / 8 + .12, Yt) for i in range(9)]), 8.55, 9.30); e.out('Window band wall', W_, 'wall'); B('Window band glass', C, 'glass', X1, 5.08, 8.55, X4, 5.10, 9.28)
# balcony: corner post, one beam, open timber battens above it up to the slope, and an upright timber screen at the rainy end
def each(g, f):
    for q, z in ROOF:
        h = g.intersection(q)
        if h.area > 1e-5: f(h, z)
bat = M(); BM = 6.70 if TILE else 6.72
B('Balcony post', W_, 'wall', X2, Y3 - t, RF, X2 + t, Y3, BM - .25); B('Balcony beam', W_, 'wall', X2, Y3 - t, BM - .25, 6.67, Y3, BM); B('Balcony side beam', W_, 'wall', X2, YB + tb, BM - .25, X2 + t, Y3 - t, BM)
x = X2 + .02
while x < 6.60 and not TILE: each(bx(x, Y3 - .14, x + .05, Y3 - .06), lambda h, z: bat.solid(h, BM, under(z))); x += .16
y = YB + tb + .08
while y < Y3 - .30 and not TILE: each(bx(X2 + .08, y, X2 + .16, y + .05), lambda h, z: bat.solid(h, BM, under(z))); y += .16
y = 10.02
while y < Y3 - t - .04 and not TILE: bat.solid(bx(X2 + .05, y, X2 + .18, y + .04), FF, BM - .25); y += .115
# the same battens run from the bedroom window up into the roof, in front of a vent that lets hot air out
x = FW[0]
while x < FW[1] - .02 and not TILE: each(bx(x, Y3, x + .05, Y3 + .06), lambda h, z: bat.solid(h, 6.62, lambda a, b=0, z=z: z(a, b) - TK - .22)); x += .1225
bat.out('Timber battens', W_, 'teak')
v = M()
if VAR == 'bedroom':      # plain louvred vent in the gable
    B('Gable vent', W_, 'dark', 8.45, Y3, 7.10, 9.55, Y3 + .012, 7.60)
    for i in range(6): bat.solid(bx(8.45, Y3 + .012, 9.55, Y3 + .05), 7.12 + i * .08, 7.15 + i * .08)
if not TILE: each(bx(*[FW[0], Y3, FW[1], Y3 + .012]), lambda h, z: v.solid(h, 6.62, lambda a, b=0, z=z: z(a, b) - TK - .22)); v.out('Vent behind battens', W_, 'dark')
# laterite, the local red stone, on the balcony wall: the one warm surface of the new floor
lat = M(); jt = M(); wn = bx(5.14, 0, 6.56, 20); row = 0; z = FF
while z < BM - .02 and not TILE:
    zt = min(z + .19, BM); x = X2 + t - (row % 2) * .20
    while x < 6.67:
        g = bx(max(x, X2 + t) + .004, YB + tb, min(x + .392, 6.666), YB + tb + .035)
        if z < HD + .05 and zt > 4.87: g = g.difference(wn)
        if g.area > 1e-4: lat.solid(g, z, zt - .012)
        x += .40
    z += .20; row += 1
lat.out('Laterite wall', W_, 'laterite')
if TILE: M().solid(bx(X2 + t, YB + tb, 6.67, YB + tb + .008).difference(bx(5.20, 0, 6.50, 20)), FF, WT).out('Painted balcony wall', W_, 'warm'); M().bands([(FF, 4.92, bx(5.20, YB + tb, 6.50, YB + tb + .008)), (HD, WT, bx(5.20, YB + tb, 6.50, YB + tb + .008))][:1]).out('Painted wall below window', W_, 'warm'); B('Painted wall above window', W_, 'warm', 5.20, YB + tb, HD, 6.50, YB + tb + .008, WT)
# second hot air vent high in the back wall, so air moves through under the roof
k = M(); TILE or B('Back vent', W_, 'dark', 7.95, -.012, 7.55, 9.25, 0, 8.35); x = 7.95
while x < 9.24 and not TILE: k.solid(bx(x, -.06, x + .05, -.012), 7.55, 8.35); x += .125
if BL:        # hot air outlets: sloping louvres that shed rain, mesh in front (added below)
    for r, z0, z1 in VH:
        x0, yo, x1, yi = r.bounds; z = z0 + .012
        while z + .10 < z1: k.solid(bx(x0, yo + .02, x1, yo + .16), lambda x, y=0, z=z, yo=yo: z + (y - yo - .02) * .6, lambda x, y=0, z=z, yo=yo: z + .012 + (y - yo - .02) * .6); z += .07
        k.solid(U(bx(x0, yo, x0 + .03, yo + .17), bx(x1 - .03, yo, x1, yo + .17)), z0, z1)
elif TILE:      # hot air vents high in the two end walls
    for q, sg, n, v0 in ((X4, 1, 'right', 5.75), (X1, -1, 'left', 4.85)):
        B('Vent ' + n + ' end wall', W_, 'dark', q, v0, 7.75, q + sg * .012, v0 + 1.4, 8.45); y = v0
        while y < v0 + 1.39: k.solid(bx(q + sg * .012, y, q + sg * .06, y + .05), 7.75, 8.45); y += .125
k.out('Vent battens', W_, 'steel' if TILE else 'teak')

# ---- nowhere for pigeons to get in or nest
if TILE:
    if not BL:   # the main roof hangs over the small lower roof: a light wall under its edge closes the pocket between the two
      xa, xb = 1.055, 1.135; yo = HP + TK / SM + .02; M().solid(Polygon([(xa, xa + yo), (xb, xb + yo), (xb, Y1), (xa, Y1)]), lambda x, y=0: wz(x) - .02, lambda x, y=0: main(x, y) - TK).out('Pocket wall between roofs', W_, 'wall')
    if VAR != 'balcony':      # no open ledge on top of the balcony beams
        bf = M(); each(U(bx(X2, YB + tb, X2 + t, Y3), bx(X2, Y3 - t, 6.67, Y3)), lambda h, z: bf.solid(h, BM, lambda a, b=0, z=z: max(z(a, b) - TK, BM + .001))); bf.out('Balcony beam infill', W_, 'wall')
    ms_ = M()                 # stainless steel mesh over both attic vents, 25 mm squares
    for r, z0, z1 in VH:
        x0, yo, x1, yi = r.bounds; ms_.solid(U(*[bx(x0 + i * .025 - .001, yo - .003, x0 + i * .025 + .001, yo - .001) for i in range(int((x1 - x0) / .025) + 1)]), z0, z1)
        for i in range(int((z1 - z0) / .025) + 1): z = z0 + i * .025; ms_.solid(bx(x0, yo - .003, x1, yo - .001), z - .001, z + .001)
    for q, sg, v0 in () if BL else ((X4, 1, 5.75), (X1, -1, 4.85)):
        x0, x1 = q + sg * .060, q + sg * .062
        for i in range(57): y = v0 + i * .025; ms_.solid(bx(x0, y - .001, x1, y + .001), 7.75, 8.45)
        for i in range(29): z = 7.75 + i * .025; ms_.solid(bx(x0, v0, x1, v0 + 1.4), z - .001, z + .001)
    ms_.out('Bird mesh on vents', W_, 'steel')
    wm = M(); us = lambda x, y=0: 3.302 - (x - X4) * .58 / 2.84      # same mesh on the existing work area, from the wall top (2.70) to the underside of its sheet roof
    for y in (.155, 5.055):
        for i in range(78): x = X4 + .01 + i * .025; wm.solid(bx(x - .001, y - .001, x + .001, y + .001), 2.69, us(x))
        for i in range(25): z = 2.70 + i * .025; wm.solid(bx(X4, y - .001, min(13.25, X4 + (3.302 - z) * 2.84 / .58), y + .001), z - .001, z + .001)
    for i in range(197): y = .155 + i * .025; wm.solid(bx(13.249, y - .001, 13.251, y + .001), 2.69, us(13.25))
    for i in range(9): z = 2.70 + i * .025; wm.solid(bx(13.249, .155, 13.251, 5.055), z - .001, z + .001)
    wm.out('Bird mesh work area', W_, 'steel')
    ss = M()                  # steep sills on the small high windows, nothing can sit there
    for n, ax, p, a, b, z0, k_, m_, sd in WIN:
        if z0 == V0 and sd: i_, o_ = p + sd * .05, p + sd * .115; ss.solid(bx(i_, a, o_, b), V0, lambda x, y=0, i_=i_, o_=o_: V0 + .001 + .08 * abs(x - o_) / abs(i_ - o_))
    ss.out('Sloped sills', W_, 'wall')

# ---- floors
fl = U(*[g for n, g in ROOMS.items() if n not in ('BATH 1', 'BATH 2', 'BALCONY')], *[r for r, z0, z1 in OPEN if z0 == RF], ALC).difference(hole).difference(U(ROOMS['BATH 1'], ROOMS['BATH 2'], ROOMS['BALCONY']))
fl = fl.union(bx(7.12, Yt, 7.35, 6.385)).union(bx(7.12, 6.385, 7.36, 7.51))
M().solid(fl, RF, FF).out('First floor finish', A, 'cement' if LC else 'marble')
M().solid(U(ROOMS['BATH 1'], ROOMS['BATH 2']), RF, 4.12).out('Bathroom floors', A, 'cement' if LC else 'tile')     # raised 10 cm: waste pipes run above the slab, nothing hangs below
M().solid(bx(2.35, YB + tb, 6.67, 11.12).difference(U(bx(X2, Y3 - t, X2 + t, Y3), bx(6.67, 0, 20, 20))), RF, 4.015).out('Balcony floor', A, 'cement' if LC else 'tile')
M().solid(U(bx(6.67, Y3, 11.68, 11.30), bx(X4, 10.22, 11.68, 11.30)), SB, RF).out('Front slab edge', A, 'wall')
# railing: same bars as today, but 1.2 m high for safety
M().solid(U(bx(2.23, 11.18, 6.67, 11.30), bx(2.23, YB + tb, 2.35, 11.18)), RF, 4.19).out('Balcony curb', A, 'wall')
r = M(); zt = FF + 1.2
zt -= .04; r.solid(bx(2.265, 11.215, 6.67, 11.265), zt - .04, zt); r.solid(bx(2.265, YB + tb, 2.315, 11.215), zt - .04, zt)
n = round((6.67 - 2.29) / .11)
for i in range(n + 1): x = 2.29 + (6.65 - 2.29) * i / n; r.solid(bx(x - .01, 11.23, x + .01, 11.25), 4.19, zt - .04)
n = round((11.24 - 9.52) / .11)
for i in range(n): y = 9.52 + (11.24 - 9.52) * i / n; r.solid(bx(2.28, y - .01, 2.30, y + .01), 4.19, zt - .04)
r.out('Balcony railing', A, 'steel'); M().solid(U(bx(2.25, 11.20, 6.67, 11.28), bx(2.25, YB + tb, 2.33, 11.20)), zt, zt + .04).out('Balcony handrail', A, 'steel' if TILE else 'teak')
# stair guard: floor to ceiling tubes on the hallway side, like the screen downstairs
g = M()
for i in range(10): y = 5.27 + i * .117; g.solid(bx(7.275, y - .02, 7.315, y + .02), FF, CL)
g.out('Stair guard tubes', F_, 'steel')

# ---- windows and doors
SLIDE = ('bedroom 1 front', 'dressing 1', 'stairs') if LC else ()      # cheaper sliding windows, powder coated aluminium. The others are hinged
def sliding(n, ax, p, a, b, z0, z1, panes, mat):
    d, f, s, h = .05, .05, .05, .011; fr = M(); gl = M(); W = b - a - 2 * f
    def R(m, u0, u1, w0, w1, q0, q1): m.solid(bx(u0, p + q0, u1, p + q1) if ax == 'x' else bx(p + q0, u0, p + q1, u1), w0, w1)
    R(fr, a, b, z0, z0 + f, -d, d); R(fr, a, b, z1 - f, z1, -d, d); R(fr, a, a + f, z0 + f, z1 - f, -d, d); R(fr, b - f, b, z0 + f, z1 - f, -d, d)
    if panes == 4: w = (W / 2 + s) / 2; X = [(0, -.015), (w - s, .015), (W / 2, .015), (W - w, -.015)]      # two tracks: outer panels fixed, the two in the middle slide over them
    else: w = (W + (panes - 1) * s) / panes; X = [(i * (w - s), (i - (panes - 1) / 2) * .03) for i in range(panes)]      # one track for each panel
    for u, q in X:
        u0, u1 = a + f + u, a + f + u + w; lo, hi = z0 + f, z1 - f
        R(fr, u0, u0 + s, lo, hi, q - h, q + h); R(fr, u1 - s, u1, lo, hi, q - h, q + h); R(fr, u0 + s, u1 - s, lo, lo + s, q - h, q + h); R(fr, u0 + s, u1 - s, hi - s, hi, q - h, q + h); R(gl, u0 + s, u1 - s, lo + s, hi - s, q - .003, q + .003)
    fr.out('FF window ' + n + ' frame', C, mat); gl.out('FF window ' + n + ' glass', C, 'glass')
def window(n, ax, p, a, b, z0, z1, panes, tr, mat):
    if n in SLIDE: return sliding(n, ax, p, a, b, z0, z1, panes, mat)
    d, f = .05, .07; fr = M(); gl = M()
    def R(m, u0, u1, w0, w1, q0, q1): m.solid(bx(u0, p + q0, u1, p + q1) if ax == 'x' else bx(p + q0, u0, p + q1, u1), w0, w1)
    R(fr, a, b, z0, z0 + f, -d, d); R(fr, a, b, z1 - f, z1, -d, d); w = (b - a - f) / panes
    for i in range(panes + 1): R(fr, a + i * w, a + i * w + f, z0 + f, z1 - f, -d, d)
    for i in range(panes):
        u0, u1 = a + i * w + f, a + (i + 1) * w; s = .045
        R(fr, u0, u0 + s, z0 + f, z1 - f, -.03, .03); R(fr, u1 - s, u1, z0 + f, z1 - f, -.03, .03); R(fr, u0 + s, u1 - s, z0 + f, z0 + f + s, -.03, .03); R(fr, u0 + s, u1 - s, z1 - f - s, z1 - f, -.03, .03)
        if tr: zm = z0 + (z1 - z0) * tr; R(fr, u0 + s, u1 - s, zm - .03, zm + .03, -.03, .03)
        R(gl, u0 + s, u1 - s, z0 + f + s, z1 - f - s, -.005, .005)
    fr.out('FF window ' + n + ' frame', C, mat); gl.out('FF window ' + n + ' glass', C, 'glass')
PR = lambda n, z0: 1.05 if BL and n == 'bedroom 2' else .70 if HD - z0 > 1 else .50      # deeper shade where the afternoon sun comes in
sh = M()
for n, ax, p, a, b, z0, k, m, sd in WIN:
    window(n, ax, p, a, b, z0, HD, k, .72 if HD - z0 > 1 else 0, m)
    if sd and not (TILE and n in (('bedroom 1 front',) if BL else ('bedroom 1 front', 'bedroom 2', 'multi-purpose', 'bath 2')) and not (VAR == 'bedroom' and n == 'bedroom 1 front')):   # sloping metal canopy instead of a flat concrete shade: rain runs off
        q = {('x', -1): 0, ('y', -1): p - .115, ('y', 1): X4, ('x', 2): Y3}[(ax, sd)]; sg = 1 if sd > 0 else -1; e = .22; pr = PR(n, z0)
        zz = (lambda x, y=0, q=q: (6.42 if BL else 6.56) - .45 * abs((y if ax == 'x' else x) - q)); g_ = bx(a - e, q, b + e, q + sg * pr) if ax == 'x' else bx(q, a - e, q + sg * pr, b + e)
        sh.solid(g_, lambda x, y=0, z=zz: z(x, y) - .05, zz)
        for u in (a - e + .05, b + e - .09): sh.solid(bx(u, q, u + .04, q + sg * pr * .85) if ax == 'x' else bx(q, u, q + sg * pr * .85, u + .04), lambda x, y=0, z=zz: z(x, y) - .11, lambda x, y=0, z=zz: z(x, y) - .05)
sh.out('Sloping window canopies', W_, 'sheet')
def door(n, ax, p, a, b, h=.06, mat='wood', z0=FF):
    f = M(); l = M()
    def R(m, u0, u1, w0, w1, q0, q1): m.solid(bx(u0, p + q0, u1, p + q1) if ax == 'x' else bx(p + q0, u0, p + q1, u1), w0, w1)
    R(f, a, a + .06, z0, HD, -h, h); R(f, b - .06, b, z0, HD, -h, h); R(f, a + .06, b - .06, HD - .06, HD, -h, h); R(l, a + .06, b - .06, z0 + .01, HD - .06, -.02, .02); R(l, a + .18, b - .18, z0 + .25, z0 + .95, -.03, .03); R(l, a + .18, b - .18, z0 + 1.15, HD - .25, -.03, .03)
    f.out('FF door ' + n + ' frame', C, 'dark'); l.out('FF door ' + n + ' leaf', C, mat)
for n, (ax, p, a, b) in D.items(): door(n, ax, p, a, b)
f = M(); g = M(); a, b = BD; m_ = (a + b) / 2; q = lambda m, y0, y1, z0, z1, h=.05: m.solid(bx(6.785 - h, y0, 6.785 + h, y1), z0, z1)   # glazed teak balcony door, two leaves
q(f, a, a + .07, FF, HD); q(f, b - .07, b, FF, HD); q(f, a + .07, b - .07, HD - .07, HD)
for u0, u1 in ((a + .07, m_ - .003), (m_ + .003, b - .07)):
    q(f, u0, u0 + .09, FF + .01, HD - .07, .025); q(f, u1 - .09, u1, FF + .01, HD - .07, .025); q(f, u0 + .09, u1 - .09, FF + .01, FF + .31, .025); q(f, u0 + .09, u1 - .09, HD - .17, HD - .07, .025); q(f, u0 + .09, u1 - .09, FF + 1.45, FF + 1.51, .025); q(g, u0 + .09, u1 - .09, FF + .31, HD - .17, .005)
f.out('FF balcony door frame', C, 'teak'); g.out('FF balcony door glass', C, 'glass')
# ---- roof
# parts of a metal sheet roof: ribs, small stiffening lines between them, screws. All sizes in metres
def along(m, prof, x, y0, y1, z):      # a bar with this cross-section running down the slope; the profile goes anticlockwise as seen from the front
    q = [(x + a, b) for a, b in prof]; A1, A0 = ([(a, y, z(a, y) + b) for a, b in q] for y in (y1, y0)); m.f(*A1); m.f(*A0[::-1])
    for i in range(len(q)): j = (i + 1) % len(q); m.f(A1[i], A0[i], A0[j], A1[j])
RIB = [(-.030, -.002), (.030, -.002), (.014, .028), (-.014, .028)]
# clay roof tiles, Mangalore type: a tile covers 24 x 32 cm, two shallow channels, each row lies on the one below
TW_, TS, TP = .2374, .28, [(0, .012), (.10, .022), (.19, .008), (.40, .005), (.50, .015), (.60, .005), (.81, .008), (.90, .020), (1, .012)]
def face(m, pts, out):      # adds a face that looks towards out (Blender axes)
    a, b, c = ([q[0], -q[1], q[2]] for q in pts[:3]); u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); m.f(*(pts if sum(p * q for p, q in zip(n, out)) > 0 else pts[::-1]))
def clay(m, z, at, nu, nv, keep, down, w=TW_, st=TS):      # at(u, v) gives the plan position, u across and v down the slope; keep(x, y) says whether a tile stands there; down = plan direction of the slope
    for j in range(nv):
        for i in range(nu):
            if not keep(*at((i + .5) * w, (j + .5) * st)): continue
            hi, lo = [], []; fl = []
            for q, h in TP:
                x, y = at((i + q) * w, j * st); hi.append((x, y, z(x, y) + h * .8)); x, y = at((i + q) * w, (j + 1) * st + .012); lo.append((x, y, z(x, y) + h + .022)); fl.append((x, y, z(x, y) - .002))
            for k in range(len(TP) - 1): face(m, [hi[k], lo[k], lo[k + 1], hi[k + 1]], (0, 0, 1)); face(m, [lo[k], fl[k], fl[k + 1], lo[k + 1]], (down[0], -down[1], 0))
def ridge(m, a, b, z, n, r=.112):      # half round tiles from a to b (plan points) on height z, each one slips over the next
    d = ((b[0] - a[0]) / n, (b[1] - a[1]) / n); L = math.hypot(*d); s = (-d[1] / L, d[0] / L)
    for i in range(n):
        E = []
        for t, q in ((i, r - .010), (i + 1.10 if i < n - 1 else i + 1, r + .004)): E.append([(a[0] + d[0] * t + s[0] * q * math.cos(math.pi * k / 8), a[1] + d[1] * t + s[1] * q * math.cos(math.pi * k / 8), z + q * math.sin(math.pi * k / 8)) for k in range(9)])
        for k in range(8): c = math.pi * (k + .5) / 8; face(m, [E[0][k], E[1][k], E[1][k + 1], E[0][k + 1]], (s[0] * math.cos(c), -s[1] * math.cos(c), math.sin(c)))
        face(m, E[0], (-d[0], d[1], 0)); face(m, E[1], (d[0], -d[1], 0)); face(m, [E[0][0], E[1][0], E[1][8], E[0][8]], (0, 0, -1))
def screw(m, x, y, z0, tilt):      # washer with a low head
    a = [(math.cos(math.pi * i / 3 + .3), math.sin(math.pi * i / 3 + .3)) for i in range(6)]; r0, r1, r2 = ([(x + r * c, y + r * s, z0 + h + tilt * r * s) for c, s in a] for r, h in ((.013, -.001), (.011, .004), (.006, .010)))
    for p, q in ((r0, r1), (r1, r2)):
        for i in range(6): j = (i + 1) % 6; m.f(p[j], p[i], q[i], q[j])
    m.f(*r0); m.f(*r2[::-1])
def fillet(R): return rg.buffer(.08, join_style=2).intersection(fl_).difference(U(rg, HX.buffer(.08, join_style=2))).intersection(R)      # sloped cement corner where the flat roof meets its low wall, so water does not stand there
def fillet_top(x, y=0): return RT + .012 + max(0, .08 - rg.distance(__import__('shapely.geometry').geometry.Point(x, y)))
if not TILE:
  for i, (g, z) in enumerate(ROOF):
      gi = g.intersection(bx(-5, -5, 20, 12.02)); M().solid(gi, under(z), lambda x, y=0, z=z: z(x, y) - .05).out(f'Roof lining {i + 1}', R_, 'wall'); M().solid(gi, lambda x, y=0, z=z: z(x, y) - .05, z).out(f'Roof sheet {i + 1}', R_, 'sheet')
      rb = M(); y = -.5
      while y < 12.1 and VAR != 'split': [rb.solid(h, z, lambda a, b=0: z(a, b) + .025) for h in polys(g.intersection(bx(-5, y, 20, y + .03)))]; y += .45
      rb.out(f'Roof sheet ribs {i + 1}', R_, 'sheet') if rb.F else None
      # blue edge along the front, the one detail carried up from the old slanted roof
      M().solid(g.intersection(bx(-5, 12.02, 20, 12.2)).buffer(0), lambda x, y=0, z=z: z(x, y) - TK - .03, lambda x, y=0, z=z: z(x, y) + .06).out(f'Roof blue edge {i + 1}', R_, 'blue')

else:
    for i, (g, z) in enumerate(ROOF[:1] if BL else ROOF):
        if LC:      # flat clay tiles on show from below, on black steel; rain sheet and roof tiles above
            M().solid(g, under(z), lambda x, y=0, z=z: z(x, y) - TK + .02).out('Clay ceiling tiles', R_, 'ctile'); fr = M(); bt = M(); RF_ = [1.98 + 1.04 * k for k in range(10)]
            [fr.solid(bx(x - .025, YR + .01, x + .025, YE_ - .02), lambda a, b=0: main(a, b) - TK - .10, lambda a, b=0: main(a, b) - TK) for x in RF_]; fr.out('Roof rafters', R_, 'steel')
            [bt.solid(bx(1.72, YR + .12 + .29 * k, EX, YR + .142 + .29 * k), lambda a, b=0: main(a, b) - TK - .022, lambda a, b=0: main(a, b) - TK) for k in range(16)]; bt.out('Roof battens', R_, 'steel')
        else: M().solid(g, under(z), lambda x, y=0, z=z: z(x, y) - .06).out(f'Roof lining {i + 1}', R_, 'wall'); M().solid(g, lambda x, y=0, z=z: z(x, y) - .06, z).out(f'Clay tiles {i + 1}', R_, 'clay')
        nx, ny = (0, 1) if z in (main,) else (1, 0); rb = M(); a0, b0, a1, b1 = g.bounds       # raised tile rows, across the slope
        q = b0 if ny else a0
        if LC:
            rb.solid(g, lambda x, y=0, z=z: z(x, y) - TK + .02, z); rb.solid(bx(1.72, YE_, EX, YE_ + .04), lambda x, y=0: main(x, y) - .012, main)
            clay(rb, main, lambda u, v: (1.72 + u, YR + .03 + v), 43, 17, lambda x, y: True, (0, 1)); co = M(); px_, py_ = 2.33, 7.82; co.solid(bx(px_ - .16, py_ - .16, px_ + .16, py_ + .16), z, lambda x, y=0, z=z: z(x, y) + .052)      # flat metal piece and collar where the vent pipe comes through
            ring = lambda r, h: [(px_ + r * math.cos(math.pi * i / 8), py_ + r * math.sin(math.pi * i / 8), z(px_, py_ + r * math.sin(math.pi * i / 8)) + h if h < .1 else z(px_, py_) + h) for i in range(16)]; r0, r1 = ring(.105, .050), ring(.062, .15)
            [co.f(r0[(i + 1) % 16], r0[i], r1[i], r1[(i + 1) % 16]) for i in range(16)]; co.f(*r0); co.f(*r1[::-1]); co.out('Vent pipe collar', R_, 'steel')
        while not LC and q < (b1 if ny else a1):
            for h in polys(g.intersection(bx(-5, q, 20, q + .035) if ny else bx(q, -5, q + .035, 20))): rb.solid(h, z, lambda x, y=0, z=z: z(x, y) + .018)
            q += .30
        rb.out('Front clay tiles' if LC else f'Clay tile rows {i + 1}', R_, 'rtile' if LC else 'clay')
    rc = M(); rc.solid(bx(1.72, YR, EX, YR + .15) if BL else bx(1.05, YR - .13, EX, YR + .13), lambda x, y=0: main(x, y) - .02, lambda x, y=0: main(x, y) + .07)
    if GB_: rc.solid(bx(gx - .13, yv(gx) - .1, gx + .13, YE_ + .25), lambda x, y=0: gf(x) - .02, lambda x, y=0: gf(x) + .07)
    if LC:      # half round ridge tiles in mortar, closed down to the roof tiles
        rc = M(); ridge(rc, (1.72 - .05, YR + .04), (EX + .05, YR + .04), ZR + .02, 27); mo = M(); mo.solid(bx(1.72, YR, EX, YR + .135), main, lambda x, y=0: main(x, y) + .075); mo.out('Ridge mortar', R_, 'block')
    rc.out('Ridge tiles', R_, 'rtile' if LC else 'clay')
    # dark blue boards along every open roof edge, same colour as the base of the house
    fb = M(); D_ = .05
    def board(g, z): fb.solid(g, lambda x, y=0: z(x, y) - TK - (.12 if LC else .05), lambda x, y=0: z(x, y) + (.05 if LC else .03))
    if BL: fb.solid(bx(1.72 - D_, YR - D_, EX + D_, YR), ZR - TK - .05, ZR + .07)
    for q, a, b in ((EX, YR, YE_), (1.72 - D_, YR, YE_)) if BL else ((EX, -.75, YE_), (1.05 - D_, 1.05 + HP, 8.30), (1.72 - D_, 8.30, YE_)):
        e = bx(q, a, q + D_, b)
        if GB_ and VAR == 'bedroom' and q == EX: e = bx(q, a, q + D_, yv(EX))
        if GB_ and VAR == 'balcony' and q < 1.72 and q > 1.1: e = bx(q, a, q + D_, yv(g0))
        for h in (e.intersection(bx(-5, -5, 20, YR)), e.intersection(bx(-5, YR, 20, 20))): h.is_empty or board(h, main)
    if GB_:
        for h in (bx(g0, YE_ + .25, gx, YE_ + .30), bx(gx, YE_ + .25, g1, YE_ + .30)): fb.solid(h, lambda x, y=0: gf(x) - TK - .05, lambda x, y=0: gf(x) + .05)
        for q in (g0 - D_, g1): board(bx(q, max(yv(min(max(q, g0), g1)), YR), q + D_, YE_ + .30), gf)
    for a in () if BL else (4.35,): fb.solid(bx(-.75, a, 1.05, a + D_), lambda x, y=0: wz(x) - TK - .05, lambda x, y=0: wz(x) + .03)
    if LC: fb.solid(bx(1.72, YE_, EX, YE_ + .012), lambda x, y=0: main(x, y) - TK - .12, lambda x, y=0: main(x, y) - .014)      # board behind the gutter
    fb.out('Roof edge boards', R_, 'navy')
    # gutters and rain pipes
    gt = M(); dp = M()
    def gut(x0, y0, x1, y1, z): h = bx(x0, y0, x1, y1); gt.solid(h, z - .02, z); gt.solid(h.difference(h.buffer(-.02, join_style=2)), z, z + .10)
    ze = main(0, YE_) - TK; zb = main(0, -.75) - TK; BL or gut(-.75, -.86, EX, -.75, zb); BL or gut(-.86, -.75, -.75, 4.35, wz(-.75) - TK)
    for a, b in ([(1.72, EX)] if not GB_ else [(q, w) for q, w in ((1.72, g0 - .06), (g1 + .06, EX)) if w - q > .2]): gut(a, YE_, b, YE_ + .11, ze)
    if GB_:
        for q, sg in ((g0, -1), (g1, 1)): y0 = max(yv(q) - .05, YR); zz = gf(q) - TK; (YE_ + .2 - y0 > .4) and gut(min(q, q + sg * .11), y0, max(q, q + sg * .11), YE_ + .2, zz)
    fx = 1.80 if VAR != 'balcony' else g0 - .055; fz = ze if VAR != 'balcony' else gf(g0) - TK
    for (a, b, z), (wx, wy), zd in (((fx, YE_ - .3 if VAR == 'balcony' else YE_ + .05, fz), (X2 - .07, 10.98), .10), ((11.80, YE_ + .05 if VAR != 'bedroom' else YE_ - .4, ze if VAR != 'bedroom' else gf(EX) - TK), (X4 + .07, 10.95), .10), ((11.60, -.80, zb), (X4 + .07, .15), 3.45), ((-.80, .30, wz(-.75) - TK), (-.07, .30), .10))[:2 if BL else 4]:
        rod(dp, (a, b, z), (a, b, z - .12), .04, 12); rod(dp, (a, b, z - .10), (wx, wy, z - .55), .04, 12); rod(dp, (wx, wy, z - .53), (wx, wy, zd), .04, 12)
    for x, y, zd in ((-.045, .30, .10), (X1 - .05, 4.10, .10), (X4 + .07, 4.30, 3.45)) if BL else ():       # drains of the flat roof, straight down outside the walls
        rod(dp, (x, y, RT + .005), (x, y, zd), .04, 12); rod(gt, (x, y, RT), (x, y, RT + .012), .07, 16)
    if LC:
        for x, y in ((-.045, .30), (X1 - .05, 4.10), (X4 + .07, 4.30)): rod(gt, (x, y, RT + .012), (x, y, RT + .05), .045, 12); rod(gt, (x, y, RT + .05), (x, y, RT + .075), .028, 12)      # raised leaf guards on the drains
        gb_ = M()      # straps that hold the gutter, every 60 cm
        for x in [1.90 + .6 * i for i in range(17)]: gb_.solid(bx(x, YE_, x + .025, YE_ + .116), ze - .026, ze - .020); gb_.solid(bx(x, YE_ + .110, x + .025, YE_ + .116), ze - .020, ze + .104); gb_.solid(bx(x, YE_ + .012, x + .025, YE_ + .110), ze + .100, ze + .104)
        gb_.out('Gutter straps', R_, 'steel')
    gt.out('Roof gutters', R_, 'steel'); dp.out('Rain pipes', F_, 'pipe')
    if BL:
        M().solid(fl_.difference(HX), CL, RT).out('Flat concrete roof', R_, 'wall'); M().solid(TB, TD - TK, TD).out('Water tank deck', R_, 'wall')
        M().solid(fl_.buffer(-.10, join_style=2).difference(HX.buffer(.08, join_style=2)), RT, RT + .008).out('White heat reflecting coat', R_, 'coat' if LC else 'ceramic')
        B('Tank deck edge beam', R_, 'wall', 8.95, 5.21, CL, 9.18, 7.51, TD - TK)       # carries the open side of the deck, from one stair wall to the other
        rg = FR.difference(FR.buffer(-.10, join_style=2)).difference(bx(1.5, 7.35, 20, 7.6)); rg = U(*[q.simplify(1e-6) for q in polys(rg)]); M().solid(rg, RT, RT + PH).out('Flat roof parapet', R_, 'wall')
        if LC: M().solid(fillet(bx(-30, -30, 30, 30)), RT + .008, fillet_top).out('Flat roof corner fillet', R_, 'coat')
        hk = HX.buffer(.08, join_style=2); M().solid(hk.difference(U(HX, TB)), RT, RT + .20).out('Roof hatch kerb', R_, 'wall'); M().solid(hk.buffer(.03, join_style=2).difference(TB), RT + .20, RT + .24).out('Roof hatch cover', R_, 'sheet')
        ld = M(); la, lb = 9.55, 9.97; [rod(ld, (x, 4.90, FF), (x, 4.90, RT + .12), .02, 10) for x in (la, lb)]; [rod(ld, (la, 4.90, FF + .28 * i), (lb, 4.90, FF + .28 * i), .013, 8) for i in range(1, 12)]
        [rod(ld, (x, 4.90, z), (x, 4.98, z), .012, 8) for x in (la, lb) for z in (4.6, 5.8, 6.8)]
        for x in (la, lb): rod(ld, (x, 4.92, 7.50), (x, 4.98, 7.50), .013, 8); rod(ld, (x, 5.03, TD), (x, 5.03, TD + .95), .02, 10); rod(ld, (x, 5.03, TD + .95), (x, 5.45, TD + .95), .02, 10); rod(ld, (x, 5.45, TD), (x, 5.45, TD + .95), .02, 10)
        rod(ld, (la, 4.92, 7.50), (lb, 4.92, 7.50), .013, 8); ld.out('Ladder to water tank', F_, 'steel')      # fixed ladder, one step on the deck wall, two hand rails to hold on to
        rl = M(); [rod(rl, (11.26, y, TD), (11.26, y, TD + 1.0), .02, 10) for y in (5.05, 5.85, 6.65, 7.40)]; [rod(rl, (11.26, 5.05, TD + z), (11.26, 7.40, TD + z), .018, 10) for z in (.35, .67, 1.0)]; rl.out('Tank deck railing', R_, 'steel')
        LC or M().solid(U(bx(9.50, 5.58, 10.91, 5.735), bx(9.50, 6.605, 10.91, 6.76)), TD, TD + .20).out('Tank side kerbs', R_, 'wall')      # keep the round tank from moving, no hollow under it
        # ---- drying area
        zu = under(zd_); cs = [(7.60, 8.10), (9.15, 9.65), (10.45, 10.95)]; clear = U(*[bx(a, -.70, b, 3.57) for a, b in cs])
        M().solid(DR.difference(clear), lambda x, y=0: zd_(x, y) - .03, zd_).out('Drying area sheet roof', R_, 'gsheet' if LC else 'sheet'); M().solid(clear, lambda x, y=0: zd_(x, y) - .03, zd_).out('Drying area clear strips', R_, 'glass')
        fr = M(); [fr.solid(bx(x - .025, -.62, x + .025, 3.57), lambda x_, y=0: zd_(x_, y) - .11, lambda x_, y=0: zd_(x_, y) - .03) for x in (6.93, 8.35, 9.80, 11.215)]
        fr.solid(U(bx(X3, .08, X4, .15), bx(X4 - .15, .08, X4 - .08, 3.57)), lambda x, y=0: zu(x, y), lambda x, y=0: zd_(x, y) - .11); fr.solid(bx(X4 - .15, .08, X4 - .08, .15), DZ, lambda x, y=0: zu(x, y)); fr.solid(bx(8.95, .08, 9.02, .15), DZ, lambda x, y=0: zu(x, y)); fr.solid(bx(X4 - .15, 1.85, X4 - .08, 1.92), DZ, lambda x, y=0: zu(x, y))
        if LC:      # ribs, screws and the strip against the house wall
            DX = [X3 + .10 + .25 * i for i in range(20)]; rb = M(); sc = M(); DY = (-.55, .20, 1.00, 1.80, 2.60, 3.30); solid_ = [x for x in DX if not clear.buffer(.035).contains(__import__('shapely.geometry').geometry.Point(x, 1))]
            for x in solid_: along(rb, RIB, x, -.74, 3.57, zd_); [screw(sc, x, y, zd_(x, y) + .028, .14) for y in DY]
            for a, b in cs: rb.solid(U(bx(a - .03, -.74, a + .03, 3.57), bx(b - .03, -.74, b + .03, 3.57)), zd_, lambda x, y=0: zd_(x, y) + .006)      # flat strips over the joints with the clear sheets
            rb.solid(bx(X3, 3.45, EX, 3.57), lambda x, y=0: zd_(x, y) + .001, lambda x, y=0: zd_(x, y) + .036); rb.out('Drying area sheet ribs', R_, 'gsheet'); sc.out('Drying area sheet screws', R_, 'steel')
        fr.out('Drying area roof frame', R_, 'steel')
        gb = M(); n = 38; [gb.solid(bx(x - .008, .107, x + .008, .123), DZ, zu) for x in [X3 + (X4 - .15 - X3) * i / n for i in range(1, n)]]; n = 31; [gb.solid(bx(X4 - .123, y - .008, X4 - .107, y + .008), DZ, zu) for y in [.15 + 3.42 * i / n for i in range(1, n)]]; LC or gb.out('Drying area bars', W_, 'steel')
        wm = M(); x = X3 + .0125
        while x < X4 - .12: wm.solid(bx(x - .001, .139, x + .001, .141), DZ, zu); x += .025
        y = .15
        while y < 3.57: wm.solid(bx(X4 - .141, y - .001, X4 - .139, y + .001), DZ, zu); y += .025
        z = DZ + .0125
        while z < zu(0, 3.57):
            if z < zu(0, .14): wm.solid(bx(X3, .139, X4 - .14, .141), z - .001, z + .001)
            y0 = max(.14, 3.57 - (7.10 - TK - z) / .14)
            if y0 < 3.5: wm.solid(bx(X4 - .141, y0, X4 - .139, 3.57), z - .001, z + .001)
            z += .025
        wm.out('Bird net drying area' if LC else 'Bird mesh drying area', W_, 'chrome' if LC else 'steel')
        cl_ = M(); [rod(cl_, (7.15, y, 5.95), (11.0, y, 5.95), .006, 6) for y in (.75, 1.25, 1.75, 2.25, 2.75)]; [rod(cl_, (x, .60, 5.95), (x, 2.90, 5.95), .02, 10) for x in (7.15, 11.0)]; [rod(cl_, (x, y, FF), (x, y, 5.95), .02, 10) for x in (7.15, 11.0) for y in (.60, 2.90)]; LC or cl_.out('Clothes lines', F_, 'chrome')
        gt = M(); zg = zd_(0, -.70) - .03; h = bx(X3, -.81, EX, -.70); gt.solid(h, zg - .10, zg - .08); gt.solid(h.difference(h.buffer(-.02, join_style=2)), zg - .08, zg); gt.out('Drying area gutter', R_, 'steel')
        dp = M(); rod(dp, (11.60, -.755, zg - .09), (11.60, -.755, zg - .20), .04, 12); rod(dp, (11.60, -.755, zg - .18), (X4 + .07, .15, zg - .60), .04, 12); rod(dp, (X4 + .07, .15, zg - .58), (X4 + .07, .15, 3.45), .04, 12); dp.out('Drying area rain pipe', F_, 'pipe')
    if GB_:   # dark steel truss in the front of the gable, open to the air over the balcony
        tr_ = M(); yt = YE_ - .05; und = lambda x: gf(x) - TK - .02
        def bar(p, q, h=.05): rod(tr_, (p[0], yt, p[1]), (q[0], yt, q[1]), h, 4)
        if VAR == 'balcony':
            zt_ = 6.78; bar((g0 + .25, zt_), (g1 - .25, zt_)); bar((gx, zt_), (gx, und(gx)))
            for k_ in (-1, 1): bar((gx, zt_), (gx + k_ * 1.25, und(gx + 1.25))); bar((gx + k_ * 1.25, zt_), (gx + k_ * 1.25, und(gx + 1.25)))
            for q in (X2 + .115, 6.785): rod(tr_, (q, Y3 - .1, BM), (q, yt, zt_), .05, 4)
            y = 9.6
            while y < YE_ + .1: [rod(tr_, (gx, y, und(gx) - .03), (q, y, und(q) - .03), .035, 4) for q in (g0 + .05, g1 - .05)]; y += .6
        tr_.out('Gable truss', R_, 'steel')
if VAR == 'sweep':
    M().solid(bx(AX - .16, -.75, AX + .16, 12.02), lambda x, y=0: AZ - .30 * abs(x - AX) - .03, lambda x, y=0: AZ - .30 * abs(x - AX) + .07).out('Roof ridge cap', R_, 'sheet')
    gt = M(); dp = M(); zf = lambda x: AZ - SL * (AX - x) if x < AX else AZ - SR * (x - AX)
    for x, sg, y0, y1, wx, wy in ((-.75, -1, -.75, 4.35, -.07, .30), (.85, -1, 4.35, 8.30, X1 - .07, 4.15), (1.66, -1, 8.30, 12.10, X2 - .07, 8.02), (EX, 1, -.75, 12.10, X4 + .07, 10.75), (EX, 1, None, None, X4 + .07, .60)):
        z = zf(x) - TK
        if y0 is not None: gt.solid(bx(x, y0, x + sg * .11, y1), z - .02, z); gt.solid(bx(x + sg * .09, y0, x + sg * .11, y1), z, z + .10); gt.solid(bx(x, y0, x + sg * .11, y0 + .02), z, z + .10); gt.solid(bx(x, y1 - .02, x + sg * .11, y1), z, z + .10)
        gx = x + sg * .055; gy = max(wy, 8.36) if x == 1.66 else wy; rod(dp, (gx, gy, z), (gx, gy, z - .12), .04, 12); rod(dp, (gx, gy, z - .10), (wx, wy, z - .45), .04, 12); rod(dp, (wx, wy, z - .43), (wx, wy, .10 if not (x == EX and y0 is None) else 3.45), .04, 12)
    gt.out('Roof gutters', R_, 'steel'); dp.out('Rain pipes', F_, 'pipe')
SH = .40 if LC else 0      # height of the steel stand on the tank deck
def stand(z0, zt, col, name, tall=False):      # steel stand under the water tank, from z0 to zt. tall: long base beams that carry the weight to the stair walls, and bracing
    x0, x1, y0, y1 = 9.49, 10.92, 5.70, 6.64; m = M(); e = .05; zb = z0 + (.10 if tall else .012); ring = bx(x0, y0, x1, y1); ring = ring.difference(ring.buffer(-e, join_style=2)); cs = [(a, b) for a in (x0, x1 - e) for b in (y0, y1 - e)]
    for a, b in cs: m.solid(bx(a, b, a + e, b + e), zb, zt - e); tall or m.solid(bx(a - .04, b - .04, a + e + .04, b + e + .04), z0, zb)
    m.solid(ring, zt - e, zt); [m.solid(bx(x, y0 + e, x + .04, y1 - e), zt - .045, zt - .001) for x in (9.86, 10.185, 10.51)]; [m.solid(bx(x0, a, x1, a + .035), zt, zt + .15) for a in (y0, y1 - .035)]      # two side bars keep the round tank from rolling
    if tall:
        [m.solid(bx(x - .025, 5.02, x + .075, 7.49), z0, zb) for x in (x0, x1 - e)]; h = e / 2
        for (a, b), (c, d) in ((cs[0], cs[1]), (cs[2], cs[3]), (cs[0], cs[2]), (cs[1], cs[3])):
            for p, q in ((zb + .06, zt - .10), (zt - .10, zb + .06)): rod(m, (a + h, b + h, p), (c + h, d + h, q), .010, 8)
    m.out(name, col, 'steel')
    if not tall:      # fine steel mesh all round, so that no pigeon gets under the tank
        n = M(); w = .002; za, zc = zb + .002, zt - e - .002
        for a, b, c, d in ((x0 + e, y0 + .02, x1 - e, 0), (x0 + e, y1 - .02, x1 - e, 0), (x0 + .02, y0 + e, 0, y1 - e), (x1 - .02, y0 + e, 0, y1 - e)):
            L_ = (c - a) if c else (d - b); k = int(L_ / .025)
            for i in range(1, k): t_ = i * L_ / k; n.solid(bx(a + t_, b, a + t_ + w, b + w) if c else bx(a, b + t_, a + w, b + t_ + w), za, zc)
            for i in range(int((zc - za) / .025) + 1): n.solid(bx(a, b, c, b + w) if c else bx(a, b, a + w, d), za + .025 * i, za + .025 * i + w)
        n.out('Bird mesh, tank stand', col, 'steel')
if LC: stand(TD, TD + SH, R_, 'Water tank stand')
# small flat slab over the stairs, inside the roof, carries the water tank
hatch = bx(7.45, 5.30, 8.15, 6.00); BL or M().solid(bx(7.12, 4.98, X4, Y2).difference(U(W, hatch)), CL, R2).out('Tank slab over stairs', R_, 'wall')
moved('Water tank', *((-.26, -1.26, TD + SH - 6.205) if BL else (-1.76, -1.02, R2 + .10 - 6.205)), F_); BL or B('Water tank stand', F_, 'wall', 8.02, 5.92, R2, 9.40, 6.90, R2 + .10)

# ---- pipes: keep what is still useful, extend the rest
o = OLD['Pipes and spouts']; par = list(range(len(o['v'])))
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for f in o['f']:
    for i in f[1:]: par[root(i)] = root(f[0])
comp = {}
for i in range(len(par)): comp.setdefault(root(i), []).append(i)
keep = []
for ids in comp.values():
    v = [o['v'][i] for i in ids]; zt_ = max(q[2] for q in v); zb = min(q[2] for q in v); cx = sum(q[0] for q in v) / len(v); cy = -sum(q[1] for q in v) / len(v)
    gone = (zt_ > 5) or (zb > 3.8 and cy < 0) or (zb > 3.8 and cx > 11.5) or (abs(cx - 11.37) < .03 and abs(cy - 7.475) < .02)
    if not gone: keep += ids
idx = {i: j for j, i in enumerate(sorted(keep))}
O.append(dict(n='Pipes and spouts', c='09 Fittings', m='pipe', v=[o['v'][i] for i in sorted(keep)], f=[[idx[i] for i in f] for f in o['f'] if f[0] in idx]))
w = M(); px, py = 11.40, 7.42; pz, qx, qy = (TD + SH + (.12 if LC else .07), 10.2, 6.60) if BL else (7.30, 9.30, 6.80); rod(w, (px, py, .10), (px, py, pz + .02), .028, 14); rod(w, (px, py, pz), (qx, py, pz), .022, 12); rod(w, (qx, py, pz), (qx, qy, pz), .022, 12)
from shapely.geometry import Point
zr = lambda x, y: next(z(x, y) for g, z in ROOF if g.buffer(.01).contains(Point(x, y)))
for x, y0 in ((-.07, 3.05), (2.33, 7.82)): zv = zr(x, y0) + (1.0 if BL and y0 < 7.3 else .45); rod(w, (x, y0, .12), (x, y0, zv), .055, 16); rod(w, (x, y0, zv), (x, y0, zv + .08), .065, 16)   # waste and vent stacks of the new bathrooms
w.out('First floor pipes', F_, 'pipe')
ch = M(); cx_, cy_ = 12.0, Yt + .115; zc = 9.10 if BL else 9.65 if TILE else 8.25; cn = 12.26                   # kitchen chimney taken above the new roof so smoke stays away from the windows
rod(ch, (cx_, cy_, 1.22), (cx_, cy_, 5.0), .095, 24); rod(ch, (cx_, cy_, 4.97), (cn, cy_, 5.40), .095, 24); cx_ = cn; rod(ch, (cx_, cy_, 5.37), (cx_, cy_, zc), .095, 24); rod(ch, (cx_, cy_, zc - .04), (cx_, cy_, zc + .02), .115, 24)
el = [(cy_ + .17 * (1 - math.cos(q)), zc + .17 * math.sin(q)) for q in [k_ * math.pi / 12 for k_ in range(6)]]
for (y0_, z0_), (y1_, z1_) in zip(el, el[1:]): rod(ch, (cx_, y0_, z0_), (cx_, y1_, z1_), .095, 24)
rod(ch, (cx_, el[-1][0] - .01, el[-1][1]), (cx_, cy_ + .24, zc + .20), .10, 24)
for z in ((5.6, 6.6, 7.5) if BL else (5.6, 6.8, 8.2) if TILE else (5.6, 6.8)): rod(ch, (X4, cy_, z), (cx_, cy_, z), .012, 8)
ch.out('Chimney pipe', F_, 'pipe'); rod(mo := M(), (cx_, cy_ + .235, zc + .199), (cx_, cy_ + .245, zc + .201), .082, 24); mo.out('Chimney mouth', F_, 'steel')

# ---- bathroom fittings
BF = 4.12
def wc(n, x, y, dx, dy):   # x, y = middle of the wall side, dx dy = direction into the room
    m = M(); P = lambda a, b, c, d: bx(*((x + a * dx - b * dy, y + a * dy + b * dx) + (x + c * dx - d * dy, y + c * dy + d * dx)))
    m.solid(P(0, -.19, .17, .19), BF, BF + .78); m.solid(P(.17, -.12, .50, .12), BF, BF + .36); m.solid(P(.17, -.18, .64, .18).buffer(-.08).buffer(.08), BF + .36, BF + .43); m.out('WC ' + n, F_, 'ceramic')
def basin(n, x0, y0, x1, y1):
    b_ = bx(x0, y0, x1, y1); i_ = b_.buffer(-.05, join_style=2); m = M(); m.solid(b_.difference(i_), BF + .70, BF + .85); m.solid(i_, BF + .70, BF + .74); m.out('Basin ' + n, F_, 'ceramic'); B('Basin unit ' + n, F_, 'redwood', x0 + .02, y0 + .02, BF + .25, x1 - .02, y1 - .02, BF + .70)
if not LC:      # the low cost version leaves pipes ready at the wall, fittings are bought later
    wc('bath 1', 3.95, Y2, 0, 1); basin('bath 1', 4.33, Y2, 4.88, Y2 + .42); B('Mirror bath 1', F_, 'chrome', 4.35, Y2, 5.25, 4.86, Y2 + .015, 5.95)
    B('Shower screen bath 1', F_, 'glass', 3.58, Y2, BF, 3.59, Y2 + .95, BF + 1.95); wc('bath 2', t, 2.15, 1, 0); basin('bath 2', 1.61, 2.08, 2.03, 2.62); B('Mirror bath 2', F_, 'chrome', 2.015, 2.10, 5.25, 2.03, 2.60, 5.95)
    B('Shower screen bath 2', F_, 'glass', t, 2.64, BF, 1.18, 2.65, BF + 1.95)
    sr = M(); rod(sr, (X2 + t + .03, 8.0, BF + 1.0), (X2 + t + .03, 8.0, BF + 2.05), .012); rod(sr, (X2 + t + .03, 8.0, BF + 2.05), (X2 + t + .33, 8.0, BF + 2.05), .012); rod(sr, (X2 + t + .33, 8.0, BF + 2.0), (X2 + t + .33, 8.0, BF + 2.05), .10, 20)
    rod(sr, (.70, 3.54, BF + 1.0), (.70, 3.54, BF + 2.05), .012); rod(sr, (.70, 3.54, BF + 2.05), (.70, 3.24, BF + 2.05), .012); rod(sr, (.70, 3.24, BF + 2.0), (.70, 3.24, BF + 2.05), .10, 20); sr.out('Showers', F_, 'chrome')
# ---- simple furniture, only to show that the rooms work. Own collection, one click to hide
# queen beds: mattress 75 x 60 inches (1.905 x 1.524 m), wooden base 4 cm wider all round. x, y = corner of the base nearest the plan origin, head = wall behind the pillows
QL, QW, QE = 75 * .0254, 60 * .0254, .04; G_ = '18 Ground floor furniture'; GF = .60
BEDS = {}
def bed(n, x, y, head, f=FF, c=L_):
    dx, dy = (QW, QL) if head == 'y0' else (QL, QW); mx, my = x + QE, y + QE; x1, y1 = mx + dx, my + dy; BEDS[n] = bx(x, y, x1 + QE, y1 + QE)
    B(f'Bed {n} base', c, 'teak', x, y, f, x1 + QE, y1 + QE, f + .28); B(f'Bed {n} mattress', c, 'ceramic', mx, my, f + .28, x1, y1, f + .50)
    if head == 'y0': B(f'Bed {n} headboard', c, 'teak', x, y - .05, f, x1 + QE, y, f + 1.0); xm = (mx + x1) / 2; p = [(mx + .08, my + .06, xm - .05, my + .46), (xm + .05, my + .06, x1 - .08, my + .46)]; r = (mx, my + .95, x1, y1)
    else: B(f'Bed {n} headboard', c, 'teak', x - .05, y, f, x, y1 + QE, f + 1.0); ym = (my + y1) / 2; p = [(mx + .06, my + .08, mx + .46, ym - .05), (mx + .06, ym + .05, mx + .46, y1 - .08)]; r = (mx + .95, my, x1, y1)
    M().solid(U(*[bx(*k) for k in p]), f + .50, f + .60).out(f'Bed {n} pillows', c, 'wall'); B(f'Bed {n} blanket', c, 'warm', r[0], r[1], f + .50, r[2], r[3], f + .52)
if not LC: bed('1', 8.65, Y2 + .06, 'y0'); bed('2', 2.32, 1.42, 'x0')
bed('ground rear', 2.32, 1.62, 'x0', GF, G_); bed('ground front', 8.30, Y2 + .06, 'y0', GF, G_)
def cupboard(n, x0, y0, x1, y1, h=2.1): B(n, L_, 'wood', x0, y0, FF, x1, y1, FF + h)
LC or (cupboard('Wardrobe dressing 1', 5.07, Y2 + .02, 6.60, Y2 + .55), cupboard('Wardrobe dressing 2', t + .02, t + .02, t + .57, 1.30))
if not BL:
    B('Multi-purpose desk', L_, 'teak', 7.85, t + .02, FF + .71, 9.55, t + .62, FF + .75); M().solid(U(bx(7.87, t + .04, 7.92, t + .60), bx(9.48, t + .04, 9.53, t + .60)), FF, FF + .71).out('Multi-purpose desk legs', L_, 'steel')
    B('Multi-purpose day bed', L_, 'teak', 10.20, 1.35, FF, X4 - t, 3.35, FF + .25); B('Multi-purpose day bed mattress', L_, 'ceramic', 10.22, 1.37, FF + .25, X4 - t - .02, 3.33, FF + .43)
if not LC:
    B('Lounge sofa seat', L_, 'redwood', 2.35, Y1 + .05, FF + .10, 4.45, Y1 + .90, FF + .42); B('Lounge sofa back', L_, 'redwood', 2.35, Y1 + .05, FF + .42, 4.45, Y1 + .27, FF + .85); B('Lounge table', L_, 'teak', 2.95, 5.20, FF + .36, 3.85, 5.70, FF + .40); B('Lounge table legs', L_, 'steel', 3.15, 5.33, FF, 3.65, 5.57, FF + .36)
    s = M()
    for z in (4.50, 5.00, 5.50, 6.00): s.solid(bx(8.70, Y1 + .02, 9.10, 4.96), z, z + .03)      # shelves at one end, ladders stand beside them
    s.out('Storage shelves', L_, 'wood')
# ---- room names on the floor, readable from above when the roof is hidden
for n, (x, y, sz, rot) in {'BEDROOM 1': (7.72, 9.95, .20, 0), 'DRESSING 1': (5.86, 8.85, .15, 0), 'BATH 1': (3.2, 9.05, .16, 0), 'BALCONY': (4.6, 10.25, .24, 0), 'BEDROOM 2': (5.45, 2.55, .22, 0), 'DRESSING 2': (1.42, .75, .13, 0), 'BATH 2': (.80, 2.95, .16, 0),
                             ('DRYING AREA' if BL else 'MULTI-PURPOSE ROOM'): (8.6, 2.2, .20, 0), ('LADDER TO TANK' if BL else 'ALCOVE'): (10.15, 4.4, .16, 0), 'STORAGE': (8.33, 4.4, .13, 90), 'LOUNGE': (3.5, 6.6, .24, 0), 'HALLWAY': (6.2, 5.0, .20, 0)}.items():
    O.append(dict(n='Name ' + n.lower(), c=LB, m='steel', text=n, size=sz, at=[x, -y, {'BATH 1': BF, 'BATH 2': BF}.get(n, FF) + .006], rot=rot))

if __name__ == '__main__':
    out = os.path.join(HERE, 'first_floor_geometry.json') if VAR == 'budget' and 'FF_OUT' not in os.environ else os.environ['FF_OUT']
    if LC: P_ = list(O); import balcony_gable; O[:] = P_; balcony_gable.apply(O)      # the A roof over the balcony. Its import runs this file once more, on the same list
    O[:] = [o for o in O if 'text' in o or o['v']]
    size = {n: [round(q, 2) for q in g.bounds] + [round(g.area, 2)] for n, g in ROOMS.items()}
    json.dump(dict(remove=REMOVE, parts=O, rooms=size), open(out, 'w'), separators=(',', ':'))
    names = [o['n'] for o in O]; assert len(names) == len(set(names)), 'duplicate names'
    for n, g in ROOMS.items(): a = g.bounds; print('%-20s %.2f x %.2f  %5.2f m2' % (n, a[2] - a[0], a[3] - a[1], g.area))
    print(len(O), 'parts,', len(REMOVE), 'old parts replaced')
