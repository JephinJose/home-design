"""Rough saving of the low cost version against version 5, line by line. Sizes come from the model.
Rates are rupees per square foot unless a lump sum is given. They are online or judged rates, not quotes: replace them with local ones.
Usage: python first_floor/cost.py"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A_ = sys.argv; sys.argv = sys.argv[:1]
import first_floor_model as F
Q = 10.764; L = 1e5
slope = F.ROOF[0][0].area * math.sqrt(1 + F.SM ** 2) * Q; floors = sum(g.area for g in F.ROOMS.values()) * Q
baths = [F.ROOMS['BATH 1'], F.ROOMS['BATH 2']]; bw = sum(g.length - .8 for g in baths) * 2.1 * Q
dry = ((F.X4 - F.t - F.X3) * 1.25 + 3.34 * 1.49) * Q; par = F.rg.area / .10 * .30 * Q
inside = [g for n, g in F.ROOMS.items() if n not in ('BALCONY', 'DRYING AREA', 'LADDER TO TANK', 'STORAGE')]; paint = sum(g.length * 3.0 + g.area for g in inside) * Q
slide = sum((w[4] - w[3]) * (F.HD - w[5]) for w in F.WIN if w[0] in F.SLIDE) * Q
TILE = (220, 450); CEIL = (40, 80); METAL = (135, 265)      # front roof per square foot: clay tiles on steel, the clay layer below them, and the metal sheet it was before
import balcony_gable as BG; A_ROOF = BG.costs(TILE, CEIL)['roof']; gap = 1.10 * (F.HD - F.V0) * Q
WAS = (23.5, 31.6)      # earlier estimate in lakh, 10% spare included
def d(area, old, new): return tuple(area * (o - n) / L for o, n in zip(old, new))
SAVE = [
 ('Polished cement floors instead of floor tiles', '%.0f sq ft' % floors, d(floors, (100, 170), (40, 70))),
 ('Waterproof cement plaster in bathrooms instead of wall tiles', '%.0f sq ft' % bw, d(bw, (100, 170), (50, 70))),
 ('No toilets, basins, taps, showers or mirrors (pipes stay)', '2 bathrooms', (.5, 1.1)),
 ('No fans or lights (wiring and points stay)', 'whole floor', (.25, .5)),
 ('Primer and two coats of paint, no wall putty', '%.0f sq ft' % paint, tuple(paint * r / L for r in (10, 16))),
 ('No bars in the drying area, light bird net instead of steel mesh', '%.0f sq ft' % dry, d(dry, (190, 300), (15, 25))),
 ('Lower wall around the flat roof, 40 cm instead of 70', '%.0f sq ft' % par, tuple(par * r / L for r in (120, 180))),
 ('Reuse the old terrace railing and the old terrace door', '', (.2, .4)),
 ('Sliding windows: bedroom 1 front, dressing 1 and stairs', '%.0f sq ft' % slide, d(slide, (450, 700), (350, 500))),
 ('Extra: flat clay tiles on show from inside, rain sheet between', '%.0f sq ft' % slope, tuple(-slope * r / L for r in CEIL)),
 ('Extra: steel stand for the water tank, bird mesh around it', '', (-.10, -.18)),
 ('No window between bedroom 2 and the drying area, wall instead', '%.0f sq ft' % gap, d(gap, (550, 800), (185, 245))),
 ('Extra: A roof over the balcony, joined into the front roof', '', tuple(-sum(x[i] for x in A_ROOF) / L for i in (1, 2)))]
S_ = [sum(s[2][i] for s in SAVE) for i in (0, 1)]; NOW = [WAS[i] - 1.1 * S_[i] for i in (0, 1)]
back = F.fl_.area * Q; MORE = d(back, (275, 520), (135, 265)); TON = F.fl_.area * (.12 * 2.5 + .03 * 2.2)
if __name__ == '__main__':
    for n, a, (x, y) in SAVE: print('%-66s %-12s %.2f to %.2f lakh' % (n, a, x, y))
    print('clay instead of metal sheet on the front roof: %.2f to %.2f lakh more, with contractor and spare %.1f to %.1f' % (*[slope * (TILE[i] + CEIL[i] - METAL[i]) / L for i in (0, 1)], *[slope * (TILE[i] + CEIL[i] - METAL[i]) / L * 1.1 * (1.10, 1.15)[i] for i in (0, 1)]))
    print('saving %.1f to %.1f lakh, with the 10%% spare %.1f to %.1f' % (*S_, *[1.1 * s for s in S_])); print('new total %.1f to %.1f lakh (was %.1f to %.1f)' % (*NOW, *WAS))
    print('not done, optional: sheet instead of concrete over the back rooms (%.0f sq ft) saves another %.1f to %.1f lakh and about %.0f tonnes' % (back, *MORE, TON))
