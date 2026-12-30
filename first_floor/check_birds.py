"""Can a pigeon get in or settle under the new roof? Works on the finished geometry, not on the design intent.
1. Fills the outside air in small cubes and sees whether it reaches the inside (doors and windows count as closed).
2. Lists sheltered ledges: level surfaces outdoors, 7 cm or deeper, with a roof or canopy close above.
Usage: python first_floor/check_birds.py [geometry.json]     exit code 1 if something is found"""
import json, os, sys
import numpy as np
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'first_floor_geometry.json'))); gone = set(d['remove']) | {o['n'] for o in d['parts']}
P = [o for o in json.load(open(os.path.join(ROOT, 'model', 'house_geometry.json'))) if o['n'] not in gone] + [o for o in d['parts'] if 'v' in o]
C = .04; names = [o['n'] for o in P]
def fill(lo, hi, seeds):      # returns grids: solid, level surfaces, which part, outside air
    lo, hi = np.array(lo), np.array(hi); N = np.ceil((hi - lo) / C).astype(int); solid = np.zeros(N, bool); flat = np.zeros(N, bool); who = np.full(N, -1, np.int16)
    for k, o in enumerate(P):
        v = np.array(o['v'], float)
        if (v.max(0) < lo).any() or (v.min(0) > hi).any() or o['c'][:2] in ('16', '17', '18'): continue
        for f in o['f']:
            for i in range(1, len(f) - 1):
                a, b, c = v[f[0]], v[f[i]], v[f[i + 1]]; nr = np.cross(b - a, c - a); L = np.linalg.norm(nr)
                n = int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / (C * .45))) + 1
                s = np.arange(n + 1) / n; u, w = np.meshgrid(s, s); m = u + w <= 1 + 1e-9; q = a + u[m][:, None] * (b - a) + w[m][:, None] * (c - a)
                j = np.floor((q - lo) / C).astype(int); j = j[((j >= 0) & (j < N)).all(1)]; t = tuple(j.T); solid[t] = True; who[t] = k
                if L > 1e-12 and abs(nr[2]) / L > .766: flat[t] = True      # flatter than 40 degrees: a bird can settle on it
    free = ~solid; out = np.zeros_like(free)
    for ax, e in seeds: np.moveaxis(out, ax, 0)[e] = np.moveaxis(free, ax, 0)[e]
    while True:      # flood fill, six directions, sweeping along whole rows
        before = out.sum()
        for ax in range(3):
            for sg in (1, -1):
                A = np.moveaxis(out, ax, 0)[::sg]; B = np.moveaxis(free, ax, 0)[::sg]
                for i in range(1, A.shape[0]): A[i] |= A[i - 1] & B[i]
        if out.sum() == before: return lo, N, solid, flat, who, out
lo, N, solid, flat, who, out = fill([-1.4, -13.2, 3.7], [13.2, 1.4, 10.2], [(2, -1), (0, 0), (0, -1), (1, 0), (1, -1)])
sys.path.insert(0, HERE); sys.argv = sys.argv[:1]
import first_floor_model as F
bad = 0; T_ = {o['n']: o for o in P}
mesh = 'Bird mesh on vents' in T_
l2, N2, s2, f2, w2, o2 = fill([10.9, -7.0, .5], [14.6, 1.0, 3.7], [(0, -1), (1, 0), (1, -1)]); wa = [bool(o2[tuple(np.floor((np.array([x, -y, z]) - l2) / C).astype(int))]) for x, y in ((12.3, 2.6), (12.0, 1.0), (12.0, 4.5)) for z in (1.0, 2.0, 2.6)]
def ck(n, ok, info=''):
    global bad; bad += not ok; print('%-4s %-46s %s' % ('ok' if ok else 'BAD', n, info))
def at(x, y, z): return tuple(np.floor((np.array([x, -y, z]) - lo) / C).astype(int))
for n, g in F.ROOMS.items():
    if n == 'BALCONY' or ('stage' in d and n not in d['rooms']): continue
    p = g.representative_point(); hit = [round(float(z), 2) for z in np.arange(4.2, 9.4, .1) if out[at(p.x, p.y, z)] and any(q.buffer(.01).contains(p) and z < r(p.x, p.y) - F.TK - .05 for q, r in F.ROOF)]
    ck('closed to birds: ' + n.lower(), not hit, 'open air reaches it at heights %s' % hit[:3] if hit else '')
p = (10.2, 6.4) if F.BL else (9.0, 6.4); hit = [round(z, 2) for z in np.arange(4.2, 6.0 if d.get('stage') == 1 else 7.6 if F.BL else 9.0, .1) if out[at(*p, z)]]; ck('closed to birds: stairs and tank space', not hit, [float(q) for q in hit[:4]] or '')
ck('attic vents covered with mesh', mesh)
d.get('stage') in (1, 2) or ck('closed to birds: work area (existing roof)', not any(wa))
# ledges: solid cell with open outdoor air above it, and a cover less than 45 cm above
X = np.arange(N[2]); K = int(.45 / C); led = np.zeros(N, bool); top = out[:, :, 1:] & flat[:, :, :-1]
cov = np.zeros_like(out)
for h in range(2, K): cov[:, :, :-h] |= solid[:, :, h:]
led[:, :, :-1] = top & cov[:, :, 1:]; room = np.ones_like(out)
for h in range(1, 4): led[:, :, :-h] &= out[:, :, h:]      # at least 12 cm of clear height
i = np.argwhere(led); seen = set(map(tuple, i)); res = []
while seen:
    s0 = seen.pop(); q = deque([s0]); grp = [s0]
    while q:
        a = q.popleft()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    b = (a[0] + dx, a[1] + dy, a[2] + dz)
                    if b in seen: seen.remove(b); q.append(b); grp.append(b)
    g = np.array(grp); pl = {(a, b) for a, b, c in grp}
    wide = [a for a in pl if all((a[0] + i_, a[1] + j_) in pl for i_ in (0, 1) for j_ in (0, 1))]
    if len(wide) * C * C > .02:
        l = lo + g.min(0) * C; h = lo + (g.max(0) + 1) * C; w = who[g[:, 0], g[:, 1], g[:, 2]]; nm = [names[t] for t in np.unique(w) if t >= 0]
        if nm and all(t in ('Rain pipes', 'First floor pipes', 'Pipes and spouts', 'Chimney pipe') for t in nm): continue      # round sloping pipes: nothing can nest there
        res.append((len(pl) * C * C, 'x %.2f to %.2f, y %.2f to %.2f, height %.2f to %.2f' % (l[0], h[0], -h[1], -l[1], l[2], h[2]), nm[:4]))
res.sort(reverse=True); ck('no sheltered ledges outside', not res, '%d found' % len(res))
for a, t, nm in res: print('       %.2f m2  %s  %s' % (a, t, nm))
print(bad, 'failed'); sys.exit(bool(bad))
