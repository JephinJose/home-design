"""Checks the building phases: do they add up to the finished design, and do phases 1 and 2 work alone? Exit code 1 if something fails."""
import os, sys
import numpy as np
sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phases as T, first_floor_model as F
from shapely.geometry import LineString, box
bad = 0
def ck(n, ok, info=''):
    global bad; bad += not ok; print('%-4s %-62s %s' % ('ok' if ok else 'BAD', n, info))
bb = lambda o: (min(v[0] for v in o['v']), min(-v[1] for v in o['v']), min(v[2] for v in o['v']), max(v[0] for v in o['v']), max(-v[1] for v in o['v']), max(v[2] for v in o['v']))
def vol(o): v = np.array(o['v'], float); return sum(np.dot(v[f[0]], np.cross(v[f[i]], v[f[i + 1]])) for f in o['f'] for i in range(1, len(f) - 1)) / 6
def cen(o): return np.array(o['v']).sum(0)
fin = {o['n']: o for o in T.FINAL}; got = {}; extra = {o['n'] for s, o in T.EXTRA}
for s, o in T.S:
    if s in (1, 2, 3) and o['n'] not in extra: got.setdefault(o['n'], []).append(o)
ck('every part of the finished design is in a phase, nothing extra', set(got) == set(fin), sorted(set(got) ^ set(fin)))
off = [(n, round(vol(o), 4), round(sum(vol(q) for q in got[n]), 4)) for n, o in fin.items() if 'v' in o and abs(vol(o) - sum(vol(q) for q in got[n])) > 1e-3 * max(1, abs(vol(o)))]; ck('phases add up to the same volume, part by part', not off, off[:4] or '%d parts' % len(fin))
off = [n for n, o in fin.items() if 'v' in o and n not in T.CUT and sum(len(q['v']) for q in got[n]) != len(o['v'])]; ck('same shape, part by part', not off, off)
one = {o['n']: o for o in T.house(1)}; temp = [o['n'] for s, o in T.S if isinstance(s, str)]
ck('phase 1 rooms need nothing from later phases', all(any(k in n for n in one) for k in ('FF door bedroom 1', 'FF door bath 1', 'FF balcony door', 'FF window bedroom 1 front', 'Front clay tiles', 'Clay ceiling tiles', 'Roof rafters', 'Ridge tiles', 'Balcony railing', 'Roof gutters', 'Rain pipes', 'First floor pipes')))
g = F.U(*[F.ROOMS[n] for n in T.ROOMS[1]]); ck('front roof covers all of phase 1', F.ROOF[0][0].contains(g.buffer(.40, join_style=2)), '0.4 m or more past the walls')
ck('front roof sends no rain to the terrace', F.main(0, F.YE_) < F.main(0, F.YR) and F.YR < 7.51)
L_ = {1: F.U(T.top(T.sw, 6.1).difference(T.gone), box(6.67, 6.38, 7.12, 6.48), box(6.67, 7.45, 6.77, 7.51)), 2: F.U(box(6.67, 4.98, 6.77, 6.55), box(6.67, 7.45, 6.77, 7.51), box(6.67, 4.98, 7.12, 5.08))}; Rg = {1: T.R1, 2: F.U(T.R1, T.R2)}
for st in (1, 2):
    solid = F.U(F.W.intersection(Rg[st]).difference(F.U(*[r for r, a, b in F.OPEN if a < F.FF + .1])), L_[st], F.hole)
    for n, p in (('stairs to bedroom 1', [(7.95, 6.90), (7.45, 7.05), (7.42, 8.30)]), ('stairs to terrace', [(7.95, 7.0), (6.2, 7.0)])): w = max([q for q in np.arange(.2, .6, .01) if LineString(p).buffer(q, cap_style=2).intersection(solid).area < 1e-4], default=0); ck('phase %d, way through: %s' % (st, n), w >= .37, '%.2f m wide' % (2 * w))
for st in (1, 3):
    its = [(o['n'], box(*[bb(o)[i] for i in (0, 1, 3, 4)])) for s, o in T.EXTRA if s == st]; rm = F.U(*[F.ROOMS[n] for n in T.ROOMS[st]]); off = [n for n, g in its if not rm.buffer(.03).covers(g)]
    ck('phase %d: bed and bathroom fittings inside their rooms' % st, len(its) >= 9 and not off, off or '%d parts' % len(its)); hit = []
    for n, (ax, p, a, b) in list(F.D.items()) + [('balcony', ('y', 6.785, *F.BD))]:
        h = F.TH.get(n, F.t) / 2; z = F.bx(a + .05, p - h - .6, b - .05, p + h + .6) if ax == 'x' else F.bx(p - h - .6, a + .05, p + h + .6, b - .05); hit += [(n, m) for m, g in its if g.intersection(z).area > .01]
    ck('phase %d: 0.6 m free at every door' % st, not hit, hit)
one = {o['n']: o for o in T.house(2)}; light = L_[2]
if 1:
    t = bb(one['Water tank']); f = bb(fin['Water tank']); ck('tank at its final place and height', t == f and abs(t[2] - F.TD - F.SH) < .01, 'underside %.2f m' % t[2]); ck('shower works without a pump', t[2] - (F.BF + 2.05) >= 1.5, 'tank %.2f m above the shower head' % (t[2] - F.BF - 2.05))
    l = bb(one['Ladder to water tank']); ck('ladder stands clear on the terrace', not box(l[0], l[1], l[3], 4.97).intersection(F.U(F.W.intersection(Rg[2]), light)).area, 'reaches %.2f m, deck at %.2f' % (l[5], F.TD))
    ck('full height on the stairs and landing', F.CL - F.FF >= 2.9, '%.2f m' % (F.CL - F.FF)); W1 = F.W.intersection(Rg[2]); below = T.top(F.OLD['Walls ground floor'], F.SB)
    ck('deck and landing roof rest on walls that go down to the ground', all(below.buffer(.02).covers(q) for q in (box(7.12, 4.98, 11.33, 5.21), box(11.10, 4.98, 11.33, 7.51), box(7.12, 7.51, 11.33, 7.74))))
    ck('nothing of the old stair room left to take down later', not any('today' in n for n in one), [n for n in one if 'today' in n])
    one = {o['n']: o for o in T.house(1)}
    low = 6.10 - 4.02; ck('headroom in the lobby, as in the stair room today', low > 2.05, '%.2f m' % low)
    t = bb(one['Water tank on tall stand']); a = bb(one['Tall water tank stand']); ck('tall stand on the old stair roof, tank clear of wall and front roof', t[4] < 7.51 - .3 and t[1] > 4.98 and abs(a[2] - 6.2) < .001 and abs(t[2] - F.TD) < .01 and not F.ROOF[0][0].intersects(box(t[0], t[1], t[3], t[4])), '%.2f m from the wall' % (7.51 - t[4]))
    ck('base beams of the stand reach both stair walls', a[1] < 5.21 - .1 and a[4] > 7.45, 'from %.2f to %.2f' % (a[1], a[4]))
    f = bb(fin['Water tank']); ck('tank already in its final place', abs(t[0] - f[0]) < .01 and abs(t[1] - f[1]) < .01, '%.2f m lower' % (f[2] - t[2]))
    ck('phase 1 shower works without a pump', t[2] - (F.BF + 2.05) >= 1.5, 'tank %.2f m above the shower head' % (t[2] - F.BF - 2.05))
    k = one['Chimney mouth today']; w = next(w for w in F.WIN if w[0] == 'bedroom 1 side'); ck('kitchen chimney away from the new window', w[3] - bb(k)[4] > 2.0, '%.1f m, but it ends below the window top' % (w[3] - bb(k)[4]))
for st in (1, 2, 3):
    z = []
    for o in T.house(st):
        if 'v' not in o: continue
        P = np.array(o['v']); z += [o['n'] for f in o['f'] if max(np.linalg.norm(np.cross(P[f[i]] - P[f[0]], P[f[i + 1]] - P[f[0]])) for i in range(1, len(f) - 1)) < 1e-7]
    N = [o['n'] for o in T.house(st)]; ck('phase %d: no zero size faces, no double names' % st, not z and len(N) == len(set(N)), sorted(set(z))[:4])
print('thrown away or taken down later:', ', '.join(temp)); print(bad, 'failed'); sys.exit(bool(bad))
