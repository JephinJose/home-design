"""Makes the roof pictures used by the Blender files, the 360 viewer and the drawings. Each one covers its whole roof once, seen straight from above, so nothing repeats.
<name>_colour.jpg = colour, <name>_data.jpg = red: how dull the surface is, green: height for fine relief.
Usage: python first_floor/roof_textures.py      after first_floor_model.py"""
import cv2, json, numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'textures')
# area covered: x from, y from, x to, y to (plan metres), and dots per metre
# rtile = clay roof tiles, ctile = flat clay tiles seen from below, gtile = roof tiles of the A shape idea over the balcony, gsheet = metal sheet over the drying area, coat = white coat on the flat roof
AREA = dict(rtile=(1.60, 7.20, 12.00, 12.20, 300), ctile=(1.60, 7.20, 12.00, 12.20, 260), gtile=(1.50, 9.40, 6.90, 12.70, 220), gsheet=(6.80, -.80, 12.00, 3.60, 200), coat=(-.30, -.50, 11.80, 8.00, 160), gfloor=(0, 0, 13.42, 12.72, 130))      # gfloor = grey marble tiles of the ground floor, after the photos
def noise(rng, h, w, cx, cy, seed=0):      # soft random pattern, cx and cy = size of the patches in dots
    a = rng.standard_normal((max(2, int(h / cy) + 3), max(2, int(w / cx) + 3))).astype(np.float32); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); return a / (a.std() + 1e-6)
def sheet(k, base, ribs, laps, rows, down, rng):
    x0, y0, x1, y1, d = AREA[k]; w, h = round((x1 - x0) * d), round((y1 - y0) * d); X = x0 + (np.arange(w) + .5) / d; Y = y0 + (np.arange(h) + .5) / d; t = (Y - y0) / (y1 - y0); t = t if down else 1 - t
    tone = np.ones((h, w), np.float32); edges = [x0] + laps + [x1]
    for a, b in zip(edges, edges[1:]): tone[:, (X >= a) & (X < b)] *= 1 + rng.normal(0, .018)      # every sheet is a touch different
    tone *= 1 + .022 * noise(rng, h, w, 160, 200) + .010 * noise(rng, h, w, 30, 45) + .012 * noise(rng, h, w, 1.5, 1.5)
    dirt = np.clip(.10 + .11 * noise(rng, h, w, 7, 260) + .08 * noise(rng, h, w, 3, 90), 0, 1) * (.35 + .65 * t[:, None])      # rain marks running down the slope
    foot = np.zeros(w, np.float32)
    for r in ribs: foot += np.exp(-((np.abs(X - r) - .036) / .012) ** 2)      # dust collects at the foot of the ribs
    dirt += .22 * foot[None] * (.6 + .4 * np.clip(noise(rng, h, w, 12, 120), -1, 1)); dirt += .30 * np.clip((t[:, None] - .90) / .10, 0, 1) * np.clip(.6 + .4 * noise(rng, h, w, 25, 25), 0, 1)
    height = .5 + .05 * noise(rng, h, w, 45, 140) + .02 * noise(rng, h, w, 1.5, 1.5)      # sheets are never perfectly flat
    for r in ribs:
        for y in rows:      # a faint trail below every screw
            L = rng.uniform(.12, .40); s = (Y - y) if down else (y - Y); m = np.where((s > 0) & (s < L), 1 - s / L, 0); dirt += (.28 * m[:, None] * np.exp(-((X - r) / .011) ** 2)[None]).astype(np.float32)
    for l in laps: height[:, np.abs(X - l - .047) < .004] -= .25; tone[:, np.abs(X - l - .047) < .004] *= .72
    dirt = np.clip(dirt, 0, .65)[..., None]; c = np.array(base, np.float32) * tone[..., None]; c = c * (1 - dirt * .55) + np.array([150, 128, 104], np.float32) * dirt * .40
    return c, np.clip(.38 + .45 * dirt[..., 0] + .03 * noise(rng, h, w, 60, 60), 0, 1), np.clip(height, 0, 1)
CLAY = np.array([(186, 92, 58), (176, 82, 50), (200, 110, 74), (150, 70, 46), (164, 82, 56), (192, 100, 62)], np.float32)
def tiles(k, cell, rng, below=False):      # cell(X, Y) gives the position across and down the slope, counted in tiles
    x0, y0, x1, y1, d = AREA[k]; w, h = round((x1 - x0) * d), round((y1 - y0) * d); X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / d, y0 + (np.arange(h) + .5) / d); u, v = (q.astype(np.float32) for q in cell(X, Y)); iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - iu, v - iv
    iu -= iu.min(); iv -= iv.min(); sh = (iv.max() + 1, iu.max() + 1); g = lambda a: a[iv, iu]      # one random value for every tile
    pal = CLAY if not below else np.array([(190, 108, 68), (178, 92, 56), (204, 128, 88), (158, 82, 52), (186, 100, 60)], np.float32); w_ = rng.dirichlet(np.ones(len(pal)) * .7, sh).astype(np.float32); c = g(w_ @ pal) * g(rng.normal(1, .045, sh).astype(np.float32))[..., None]
    N = lambda cx, cy: noise(rng, h, w, cx, cy); s = d / 300; cloud = .55 * N(26 * s, 30 * s) + .45 * N(9 * s, 10 * s); grain = N(1.4, 1.4)
    tone = 1 + (.075 if below else .045) * cloud + .035 * grain; ht = .5 + .05 * cloud + .05 * grain
    pits = N(2.2 * s, 2.2 * s) > 2.6; tone[pits] *= .80; ht[pits] -= .12
    burn = np.clip(g(rng.normal(-.25, .5, sh).astype(np.float32)) + .35 * cloud, 0, 1)      # patches that came out darker from the kiln
    c = c * tone[..., None]; c = c * (1 - .38 * burn[..., None]) + np.array([92, 50, 40], np.float32) * (.38 * burn[..., None])
    if below:
        pale = np.clip(.5 * N(70 * s, 60 * s) + .5 * cloud - .75, 0, 1)[..., None] * .55; c = c * (1 - pale) + np.array([214, 172, 140], np.float32) * pale      # chalky marks
        e = np.minimum(np.minimum(fu, 1 - fu) * .26, np.minimum(fv, 1 - fv) * .29); j = np.clip(1 - e / .0035, 0, 1); c *= (1 - .72 * j)[..., None]; c *= (1 - .16 * np.exp(-e / .012))[..., None]; ht -= .4 * j; rough = .74 + .05 * cloud
    else:
        moss = np.clip(.5 * N(120 * s, 150 * s) + .35 * N(20 * s, 40 * s) - .55, 0, 1); trough = np.exp(-((fu - .29) / .10) ** 2) + np.exp(-((fu - .70) / .10) ** 2); run = np.clip(.4 + .5 * N(5 * s, 160 * s), 0, 1)
        dirt = np.clip(.34 * moss + .16 * trough * run + .26 * np.exp(-fv / .07) + .10 * np.exp(-np.minimum(fu, 1 - fu) / .03), 0, .7)[..., None]      # weather: dark in the channels and just below the row above
        c = c * (1 - dirt) + np.array([74, 60, 50], np.float32) * dirt; worn = (np.exp(-(1 - fv) / .035) * np.clip(.5 + .4 * cloud, 0, 1) * .30)[..., None]; c = c * (1 - worn) + np.array([214, 142, 106], np.float32) * worn; rough = .80 + .12 * dirt[..., 0]
    return c, np.clip(rough, 0, 1), np.clip(ht, 0, 1)
def coat(rg, drains, rng):
    from shapely.geometry import Point
    x0, y0, x1, y1, d = AREA['coat']; w, h = round((x1 - x0) * d), round((y1 - y0) * d); X = x0 + (np.arange(w) + .5) / d; Y = y0 + (np.arange(h) + .5) / d
    tone = 1 + .010 * noise(rng, h, w, 4, 90) + .010 * noise(rng, h, w, 90, 4) + .012 * noise(rng, h, w, 130, 130) + .012 * noise(rng, h, w, 1.5, 1.5)      # roller marks both ways, slightly uneven coat
    m = np.zeros((h, w), np.uint8); [cv2.fillPoly(m, [np.round((np.array(g.exterior.coords) - [x0, y0]) * d).astype(np.int32)], 1) for g in rg]
    far = cv2.distanceTransform((1 - m).astype(np.uint8), cv2.DIST_L2, 5) / d; dirt = .16 * np.exp(-far / .16) * np.clip(.7 + .5 * noise(rng, h, w, 40, 40), 0, 1.6)      # dust along the low walls
    for a, b in drains: r = np.hypot(X[None] - a, Y[:, None] - b); dirt = dirt + .26 * np.exp(-r / .38) * np.clip(.7 + .5 * noise(rng, h, w, 22, 22), 0, 1.6)
    p = noise(rng, h, w, 190, 190) + .25 * noise(rng, h, w, 35, 35); dirt = dirt + .055 * np.exp(-((p - .9) / .05) ** 2) + .03 * (p > .9)      # rings left by drying puddles
    dirt = np.clip(dirt, 0, .5)[..., None].astype(np.float32); c = np.array([240, 239, 234], np.float32) * tone[..., None]; c = c * (1 - dirt) + np.array([142, 132, 108], np.float32) * dirt
    return c, np.clip(.62 + .3 * dirt[..., 0], 0, 1), np.clip(.5 + .06 * noise(rng, h, w, 4, 90) + .06 * noise(rng, h, w, 90, 4) + .04 * noise(rng, h, w, 1.5, 1.5), 0, 1)
def marble(rng):      # tiles of 1.6 x 0.8 m, long side along the front. Joints where the photos show them: x = 5.08, y = 5.40
    x0, y0, x1, y1, d = AREA['gfloor']; w, h = round((x1 - x0) * d), round((y1 - y0) * d); X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / d, y0 + (np.arange(h) + .5) / d); u, v = (X - 5.08) / 1.6, (Y - 5.40) / .8; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - iu, v - iv
    n = 1024; N = lambda a, b: noise(rng, n, n, a, b)      # patterns to cut the tiles from
    warp, warp2 = 9 * N(60, 45) + 3 * N(9, 8), 9 * N(60, 45) + 3 * N(9, 8); g = np.arange(n, dtype=np.float32); gx, gy = np.meshgrid(g, g); W = lambda a: cv2.remap(a.astype(np.float32), gx + warp, gy + warp2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ridge = lambda a, b, w: np.exp(-np.abs(W(N(a, b))) / w); cloud = W(.5 * N(60, 26) + .5 * N(22, 11)); fine = W(.5 * N(7, 4) + .3 * N(3, 2) + .4 * N(1.4, 1.4)); c = np.array([150, 151, 146], np.float32) + (cloud * 15 + fine * 11)[..., None] * np.array([1, 1.02, 1.03], np.float32)
    def mix(c, k, col): k = np.clip(k, 0, 1)[..., None]; return c * (1 - k) + np.array(col, np.float32) * k
    c = mix(c, np.clip(W(N(48, 22)) - .3, 0, 1) * .42, (104, 114, 116)); c = mix(c, np.clip(W(N(40, 16)) - .7, 0, 1) * np.clip(.4 + .35 * fine, 0, 1) * .55, (168, 150, 122)); c = mix(c, ridge(46, 20, .05) * np.clip(.35 + .4 * N(40, 40), 0, 1) * .6, (150, 118, 84)); c = mix(c, ridge(30, 15, .06) * np.clip(.3 + .4 * N(50, 50), 0, 1) * .6, (98, 104, 104)); c = mix(c, ridge(22, 12, .06) * np.clip(.2 + .5 * N(36, 36), 0, 1) * .6, (208, 206, 198))
    iu -= iu.min(); iv -= iv.min(); sh = (iv.max() + 1, iu.max() + 1); ox, oy = rng.integers(0, n - 220, sh), rng.integers(0, n - 110, sh); flip = rng.random(sh) < .5; tone = rng.normal(1, .02, sh); px = (np.where(flip[iv, iu], 1 - fu, fu) * 1.6 * d).astype(int); py = (np.where(flip[iv, iu], 1 - fv, fv) * .8 * d).astype(int)
    out = c[np.clip(oy[iv, iu] + py, 0, n - 1), np.clip(ox[iv, iu] + px, 0, n - 1)] * tone[iv, iu][..., None]; e = np.minimum(np.minimum(fu, 1 - fu) * 1.6, np.minimum(fv, 1 - fv) * .8); j = e < .0042; out[j] = out[j] * .62; ht = np.where(j, .2, .5)
    return out, np.where(j, .6, .16), ht
_c = {}
def lookup(k, x, y):      # colour of the roof at these plan positions, for the drawings
    if k not in _c: _c[k] = cv2.imread(os.path.join(OUT, k + '_colour.jpg'))[:, :, ::-1]
    x0, y0, x1, y1, d = AREA[k]; im = _c[k]; return im[np.clip(((y - y0) * d).astype(int), 0, im.shape[0] - 1), np.clip(((x - x0) * d).astype(int), 0, im.shape[1] - 1)].astype(np.float32)
if __name__ == '__main__':
    sys.argv = sys.argv[:1]; sys.path.insert(0, HERE); import first_floor_model as F; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(6)
    GX = 4.20; R = dict(rtile=tiles('rtile', lambda x, y: ((x - 1.72) / F.TW_, (y - F.YR - .03) / F.TS), rng), ctile=tiles('ctile', lambda x, y: ((x - 1.98) / .26, (y - F.YR - .131) / .29), rng, True),
             gtile=tiles('gtile', lambda x, y: ((y - 9.40) / F.TW_ + 40 * (x > GX), np.abs(x - GX) / F.TS), rng), gsheet=sheet('gsheet', (72, 82, 92), F.solid_, [], F.DY, False, rng), coat=coat(F.polys(F.rg), ((-.045, .30), (F.X1 - .05, 4.10), (F.X4 + .07, 4.30)), rng))
    R['gfloor'] = marble(np.random.default_rng(11))
    for k, (c, r, h) in R.items():
        cv2.imwrite(os.path.join(OUT, k + '_colour.jpg'), np.clip(c, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); z = np.zeros_like(r); cv2.imwrite(os.path.join(OUT, k + '_data.jpg'), (np.stack([z + .5, h, r], 2) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(k, c.shape[1], 'x', c.shape[0])
    json.dump({k: v[:4] for k, v in AREA.items()}, open(os.path.join(OUT, 'areas.json'), 'w'))
