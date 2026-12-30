"""Flat elevation drawings of the house with the first floor, straight from the geometry files. A drawing, not a render.
Usage: python first_floor/elevations.py geometry.json out.png view      view = front, back, left, right, or before (front of the house as it is)
"""
import json, os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import roof_textures as RT_
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
COL = dict(rtile=(172,88,60),ctile=(180,98,64),gtile=(172,88,60),gsheet=(70,80,90),coat=(240,240,238),block=(170,170,172),cement=(158,160,158),warm=(205,170,125),clay=(178,84,56),laterite=(176,92,62),redwood=(90,35,25),tread=(95,70,62),ceramic=(245,245,245),pebble=(240,240,238),wall=(240,238,232),navy=(35,45,65),beige=(190,180,140),teak=(150,85,40),dark=(60,40,38),glass=(120,150,155),blue=(30,75,135),steel=(40,40,45),rail=(70,50,48),marble=(165,175,175),granite=(50,55,55),tile=(200,195,185),lampoff=(230,230,220),tank=(225,222,205),pipe=(225,225,220),sheet=(70,80,90),chrome=(200,200,200),wood=(130,75,40),step=(140,130,125))
from colours import MAT
COL.update(gfloor=(150, 152, 148), **{k: v[0] for k, v in MAT.items()})
def merged(path):
    old = [o for o in json.load(open(os.path.join(ROOT, 'model', 'house_geometry.json')))]
    if not path: return old
    d = json.load(open(path)); gone = set(d['remove']) | {o['n'] for o in d['parts']}
    return [o for o in old if o['n'] not in gone] + [o for o in d['parts'] if 'v' in o and o['c'][:2] not in ('16', '18')]
# view: right-hand direction on paper, and direction towards the viewer (Blender axes)
VIEW = dict(front=((1,0,0),(0,-1,0)), back=((-1,0,0),(0,1,0)), left=((0,-1,0),(-1,0,0)), right=((0,1,0),(1,0,0)))
def draw(parts, view, sc=80, pad=.6):
    R, N = (np.array(q, float) for q in VIEW[view]); allv = np.concatenate([np.array(o['v']) for o in parts]); u = allv @ R
    u0, u1, z1 = u.min() - pad, u.max() + pad, 10.2; W, H = int((u1 - u0) * sc), int((z1 + .4) * sc)
    img = np.full((H, W, 3), 255, np.uint8); Z = np.full((H, W), -1e9, np.float32); ids = np.full((H, W), -1, np.int32); nr = np.zeros((H, W), np.float32); L = np.array(N) * .75 + np.array(R) * -.35 + np.array([0, 0, .55]); L /= np.linalg.norm(L)
    for oi, o in enumerate(parts):
        P = np.array(o['v']); U = np.stack([(P @ R - u0) * sc, (z1 - P[:, 2]) * sc], 1); Dp = P @ N; c = np.array(COL[o['m']], float)
        for f in o['f']:
            q = P[f]; n = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(n)
            if l < 1e-9: continue
            n /= l; k = n @ N
            if k < 1e-3: continue
            uv = U[f]; x0, y0 = np.maximum(np.floor(uv.min(0)).astype(int), 0); x1, y1 = np.ceil(uv.max(0)).astype(int) + 1; x1, y1 = min(x1, W), min(y1, H)
            if x1 <= x0 or y1 <= y0: continue
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round((uv - [x0, y0]) * 16).astype(np.int32)], 1, shift=4)
            X = (np.arange(x0, x1) / sc + u0)[None, :]; Y = (z1 - np.arange(y0, y1) / sc)[:, None]
            d = (n @ q[0] - (n @ R) * X - n[2] * Y) / k                # depth of the face plane at every pixel
            hit = (m > 0) & (d > Z[y0:y1, x0:x1] + 1e-4); Z[y0:y1, x0:x1][hit] = np.broadcast_to(d, m.shape)[hit]; ids[y0:y1, x0:x1][hit] = oi; nr[y0:y1, x0:x1][hit] = n @ L
            c_ = c
            if o['m'] in RT_.AREA and hit.any():
                xx = X.repeat(m.shape[0], 0)[hit]; dd = d[hit]; c_ = RT_.lookup(o['m'], xx * R[0] + dd * N[0], -(xx * R[1] + dd * N[1]))
            img[y0:y1, x0:x1][hit] = np.clip(c_ * (.62 + .38 * max(0, n @ L)), 0, 255)
    e = np.zeros((H, W), bool)
    for ax in (0, 1): e |= (np.abs(Z - np.roll(Z, 1, ax)) > .04) | (np.abs(nr - np.roll(nr, 1, ax)) > .1)
    # darken what lies further back, so the depth can be read
    s = Z > -1e8; far = np.clip((Z[s].max() - Z[s]) / 14, 0, 1)[:, None]; img[s] = (img[s] * (1 - .22 * far)).astype(np.uint8); soft = np.isin(ids, [i for i, o in enumerate(parts) if o['m'] in ('rtile', 'gtile', 'gsheet') or 'screws' in o['n']]); img[e & soft] = (img[e & soft] * .8).astype(np.uint8); img[e & ~soft] = (55, 55, 60); g = int(z1 * sc); img[g:g + 3] = (40, 40, 40)
    return img
if __name__ == '__main__':
    path, out, v = sys.argv[1:4]; cv2.imwrite(out, draw(merged(None if v == 'before' else path), 'front' if v == 'before' else v)[:, :, ::-1])
