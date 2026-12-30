"""Shaded line sketch of the house from a corner. Drawn by this script, not a Blender render.
Usage: python first_floor/sketch.py geometry.json out.png [left|right|rear]"""
import sys, cv2, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elevations import merged, COL
import roof_textures as RT_
def sketch(parts, side='left', W=1500, H=900, ss=2):
    W *= ss; H *= ss; eye = np.array([-3.5, -27., 4.2] if side == 'left' else [25., 15., 16.] if side == 'rear' else [18.5, -26., 4.2]); at = np.array([6.3, -5.5, 4.3]) if side != 'rear' else np.array([7.4, -4.6, 3.9]); f = .93 * W
    d = at - eye; d /= np.linalg.norm(d); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d); R = np.stack([r, -u, d]); L = np.array([-.45, -.70, .75]) if side == 'left' else np.array([.55, .45, .75]) if side == 'rear' else np.array([.35, -.75, .75]); L /= np.linalg.norm(L)
    img = np.zeros((H, W, 3), np.float32); t_ = np.linspace(0, 1, H)[:, None]; img[:] = (np.array([214, 228, 240]) * (1 - t_) + np.array([246, 247, 245]) * t_)[:, None, :]; Z = np.full((H, W), 1e9, np.float32); ids = np.full((H, W), -1, np.int32); nr = np.zeros((H, W, 3), np.float32)
    ground = dict(n='ground', m='ground', v=[[-60, 40, -.01], [70, 40, -.01], [70, -22, -.01], [-60, -22, -.01]], f=[[3, 2, 1, 0]]); col = dict(COL, ground=(176, 186, 150))
    for oi, o in enumerate([ground] + parts):
        P = np.array(o['v'], float); C = (P - eye) @ R.T; c = np.array(col[o['m']], float)
        for fc in o['f']:
            q = P[fc]; n = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(n)
            if l < 1e-9: continue
            n /= l
            if n @ (eye - q[0]) <= 0: continue
            k = C[fc]
            if k[:, 2].min() < .5: continue
            uv = np.stack([W / 2 + f * k[:, 0] / k[:, 2], H * .5 + f * k[:, 1] / k[:, 2]], 1); lo = np.clip(np.floor(uv.min(0)).astype(int), 0, [W, H]); hi = np.clip(np.ceil(uv.max(0)).astype(int) + 1, 0, [W, H])
            if (hi <= lo).any(): continue
            m = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), np.uint8); cv2.fillPoly(m, [np.round((np.clip(uv, -1e4, 1e4) - lo) * 16).astype(np.int32)], 1, shift=4)
            nc = R @ n; X = (np.arange(lo[0], hi[0]) - W / 2)[None] / f; Y = (np.arange(lo[1], hi[1]) - H * .5)[:, None] / f; z = (nc @ k[0]) / (nc[0] * X + nc[1] * Y + nc[2])
            S_ = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); h = (m > 0) & (z > 0) & (z < Z[S_] - 2e-3); Z[S_][h] = z[h]; ids[S_][h] = oi; nr[S_][h] = n
            if o['m'] in RT_.AREA and h.any():
                p3 = np.stack([X.repeat(h.shape[0], 0)[h] * z[h], Y.repeat(h.shape[1], 1)[h] * z[h], z[h]], 1) @ R + eye; c_ = RT_.lookup(o['m'], p3[:, 0], -p3[:, 1])
            else: c_ = c
            img[S_][h] = c_ * (.60 + .42 * max(0, n @ L)) * (.82 if n[2] < -.5 else 1)
    e = np.zeros((H, W), bool)
    for ax in (0, 1): e |= (np.abs(nr - np.roll(nr, 1, ax)).sum(2) > .25) | (np.abs(Z - np.roll(Z, 1, ax)) > .12) & (ids > 0)
    e = cv2.dilate(e.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0; soft = np.isin(ids, [i + 1 for i, o in enumerate(parts) if o['m'] in ('rtile', 'gtile', 'gsheet') or 'screws' in o['n']]); img[e & (ids >= 0) & ~soft] *= .45; img[e & soft] *= .78
    return cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (W // ss, H // ss), interpolation=cv2.INTER_AREA)
if __name__ == '__main__': cv2.imwrite(sys.argv[2], sketch(merged(sys.argv[1]), sys.argv[3] if len(sys.argv) > 3 else 'left')[:, :, ::-1])
