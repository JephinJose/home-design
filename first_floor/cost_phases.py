"""Rough price of each building phase, in lakh rupees. Sizes come from the model, rates are rupees per square foot unless said otherwise.
Rates are online or judged rates for labour and material together, not quotes: replace them with local ones.
Usage: python first_floor/cost_phases.py"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = sys.argv[:1]
import first_floor_model as F, phases as T, cost as C
Q = 10.764; L = 1e5
def volume(o):
    v = np.array(o['v'], float); return abs(sum(np.dot(v[f[0]], np.cross(v[f[i]], v[f[i + 1]])) for f in o['f'] for i in range(1, len(f) - 1)) / 6)
now = {o['n']: o for s, o in T.S if s == 1 and 'v' in o}
old = 4.21 * .23 * 2.10 - .78 * .23 * 2.10                                          # front wall of the stair room is there already
FRONT = F.bx(2.41, 7.51, 30, 30); wall = (sum(g.intersection(FRONT).area * (b - a) for a, b, g in F.L) + volume(now['First floor walls under the roof 1']) - old) / .215 * Q      # wall area, seen from one side
rooms = sum(F.ROOMS[n].area for n in ('BEDROOM 1', 'DRESSING 1', 'BATH 1')) * Q; balc = F.ROOMS['BALCONY'].area * Q; bath = (F.ROOMS['BATH 1'].length - .8) * 2.1 * Q
win = sum((b - a) * (F.HD - z0) for n, ax, p, a, b, z0, k, m, sd in F.WIN if n in ('bedroom 1 side', 'bedroom 1 front', 'dressing 1', 'bath 1')) * Q
slid = sum((w[4] - w[3]) * (F.HD - w[5]) for w in F.WIN if w[0] in ('bedroom 1 front', 'dressing 1') and w[0] in F.SLIDE) * Q
r = lambda q, lo, hi: (q * lo / L, q * hi / L)
ONE = [
 ('Take down the front slanted roof, front terrace wall and roof edge; move the tank', '', (.55, .90)),
 ('Block walls with plaster and paint on both sides', '%.0f sq ft' % wall, r(wall, 185, 245)),
 ('Concrete band on top of the walls, lintels, balcony post and beams', 'about 4 m3', (.45, .65)),
 ('Clay tile front roof on a steel frame', '%.0f sq ft' % C.slope, r(C.slope, *C.TILE)),
 ('Flat clay tiles below it, with a rain sheet between', '%.0f sq ft' % C.slope, r(C.slope, *C.CEIL)),
 ('A roof over the balcony, extra to the plain front roof', '', tuple(sum(x[i] for x in C.A_ROOF) / L for i in (1, 2))),
 ('Gutters and rain pipes', '', (.12, .20)),
 ('Cement floors, waterproof bathroom floor and walls', '%.0f sq ft' % (rooms + balc + bath), tuple(a + b for a, b in zip(r(rooms + balc, 40, 70), r(bath, 60, 90)))),
 ('Windows, 2 sliding and 2 hinged, with glass and rain shades', '%.0f sq ft' % win, tuple(x + y for x, y in zip(r(win - slid, 550, 800), r(slid, 450, 600)))),
 ('Bedroom, bathroom and balcony doors', '3 doors', (.40, .60)),
 ('Balcony railing, old terrace railing reused', '%.0f ft' % (6.1 * 3.28), (.15, .30)),
 ('Water and waste pipes, plain toilet, basin, taps and shower', '1 bathroom', (.60, .90)),
 ('Wiring, switches, 2 fans, plain lights', '', (.35, .55)),
 ('Steel stand for the water tank, 1.6 m high, about 150 kg, and longer pipes', '', (.20, .32)),
 ('Light lobby wall', 'until phase 2', (.12, .18)),
 ('Scaffolding, lifting, transport', '', (.30, .45)),
 ('Engineer, drawings and permit for the whole floor', '', (.50, .90))]
charge = lambda L_: ('Contractor\'s charge, 10 to 15%', '', (.10 * sum(x[2][0] for x in L_), .15 * sum(x[2][1] for x in L_)))
ONE.insert(len(ONE) - 1, charge(ONE[:-1])); total = lambda L_: [sum(x[2][i] for x in L_) for i in (0, 1)]; SUM = total(ONE); S1 = [1.1 * s for s in SUM]          # 10% spare
roof = F.fl_.union(F.TB).intersection(T.TW).area * Q; sw_ = 21 * 1.0; up = (4.21 * 1.55 + 2.30 * 1.55 + 2.30 * .5) * Q; lw = (2.53 + .45) * 3.0 * Q
TWO = [('Start work again: transport, lifting, scaffolding', '', (.20, .40)), ('Take down the old stair roof and the light lobby wall', '', (.28, .45)), ('Raise the stair walls, close the old slits', '%.0f sq ft' % up, r(up, 185, 245)),
       ('Concrete landing roof and tank deck, waterproofed', '%.0f sq ft' % roof, tuple(a + b for a, b in zip(r(roof, 290, 520), (.05, .10)))), ('New sliding window with rain shade, hot air outlet', '%.0f sq ft' % sw_, (.18, .28)),
       ('Tank stand moved to the deck with shorter legs, bird mesh around it', '', (.05, .10)), ('Fixed ladder, deck railing, tank pipes', '', (.27, .48)), ('Kitchen chimney made taller', '', (.08, .15)),
       ('Light landing wall, old terrace door reused', 'until phase 3', r(lw, 110, 160)), ('Cover over the stairs while open', '', (.05, .10))]
TWO.append(charge(TWO)); SUM2 = total(TWO); S2 = [1.1 * s for s in SUM2]
# phase 3 is what is left of the whole floor, plus what it costs to start work again, and the second bathroom and lights left out of the whole floor price
only = (.12 + .10 + .25 + .15 + .20 + .11 + .05, .18 + .14 + .45 + .25 + .40 + .15 + .10)      # in phases 1 and 2 but not in the price of the whole floor: light walls, taller stand legs, fittings, fans and lights, second start, stand moved
left = [C.NOW[i] - (S1[i] + S2[i] - 1.1 * only[i]) for i in (0, 1)]; S3 = [(left[0] + .4 + .40) * .9, (left[1] + .7 + .70) * 1.1]      # later prices are less certain
ALL = [S1[i] + S2[i] + S3[i] for i in (0, 1)]; MID = [sum(q) / 2 for q in (S1, S2, S3)]
# what can wait if the quotes come out too high
WAIT = [('Paint outside (plaster stays, one coat of white cement for now)', (.15, .25)), ('Glass balcony door: use a plain door', (.10, .20)), ('Dressing window: close with blocks for now, lintel in place', (.08, .12)), ('Paint inside: one coat of primer only', (.12, .20))]
if __name__ == '__main__':
    for n, a, (x, y) in ONE: print('%-80s %-14s %.2f to %.2f' % (n, a, x, y))
    print('  phase 2'); [print('%-80s %-14s %.2f to %.2f' % (n, a, x, y)) for n, a, (x, y) in TWO]
    for n, q in (('phase 1', S1), ('phase 2', S2), ('phase 3', S3), ('all', ALL)): print('%s: %.1f to %.1f, middle %.1f' % (n, *q, sum(q) / 2))
    print('in one go %.1f to %.1f (leaves out fittings, fans and lights)' % tuple(C.NOW)); print('can wait: %.2f to %.2f' % tuple(sum(w[1][i] for w in WAIT) for i in (0, 1)))
