"""Makes First_Floor_Phase_3.pdf (A3), the finished first floor: views, floor plan, roof plan with a cut, sun and wind, all sides. Drawings only, no render."""
import json, os, sys, cv2, math, pymupdf, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import elevations as E, sketch as K
ROOT = os.path.dirname(HERE); GEO = os.path.join(HERE, 'first_floor_geometry.json'); MM = 72 / 25.4; WD, HT = 420 * MM, 297 * MM
def png(v): return cv2.imencode('.png', E.draw(E.merged(None if v == 'before' else GEO), 'front' if v == 'before' else v, 110)[:, :, ::-1])[1].tobytes()
NOTE = 'Design proposal. Not an approved or structural drawing. A structural engineer and the panchayat must approve it before any work.'
def page(d, title):
    p = d.new_page(width=WD, height=HT); p.draw_rect((20, 20, WD - 20, HT - 20), width=1); p.insert_text((36, 48), title, fontsize=17, fontname='hebo'); p.insert_text((36, HT - 30), NOTE, fontsize=8.5, color=(.35, .35, .35)); return p
def plan(p):
    import first_floor_model as F
    k = 52; ox, oy = 95, 125; P = lambda x, y: (ox + x * k, oy + y * k)
    def poly(g, **a):
        for q in F.polys(g):
            s = p.new_shape()
            for r in [q.exterior] + list(q.interiors): s.draw_polyline([P(*c) for c in r.coords])
            s.finish(even_odd=True, closePath=True, **a); s.commit()
    poly(F.ov, color=(.55, .55, .6), width=.7, dashes='[5 4] 0')
    fills = {'BALCONY': (.97, .90, .82), 'BATH 1': (.86, .93, .96), 'BATH 2': (.86, .93, .96), 'STORAGE': (.93, .90, .97), 'LOUNGE': (.96, .97, .90), 'HALLWAY': (.96, .97, .90)}
    for n, g in F.ROOMS.items(): poly(g, color=None, fill=fills.get(n, (.99, .97, .93)))
    import phases
    for st, o in phases.EXTRA:      # beds and bathroom fittings, outline from above
        if any(q in o['n'] for q in ('headboard', 'mattress', 'Shower', 'pedestal', 'tap')): continue
        xs = [v[0] for v in o['v']]; ys = [-v[1] for v in o['v']]; p.draw_rect(pymupdf.Rect(*P(min(xs), min(ys)), *P(max(xs), max(ys))), color=(.4, .35, .3), width=.7)
    for i in range(12): p.draw_line(P(7.35 + .24 * i, 5.21), P(7.35 + .24 * i, 6.36), color=(.6, .6, .6), width=.6)
    for i in range(7): p.draw_line(P(8.42 + .26 * i, 6.72), P(8.42 + .26 * i, 7.51), color=(.6, .6, .6), width=.6)
    p.draw_line(P(7.35, 6.36), P(9.98, 6.36), width=1.2); p.draw_line(P(7.30, 5.21), P(7.30, 6.38), width=2.2)
    for o in F.O:      # furniture and fittings, outline from above
        if 'v' in o and (o['c'] == F.L_ or o['n'].split()[0] in ('WC', 'Basin', 'Shower')) and not any(w in o['n'] for w in ('unit', 'legs', 'headboard', 'mattress', 'Showers')):
            xs = [v[0] for v in o['v']]; ys = [-v[1] for v in o['v']]; p.draw_rect(pymupdf.Rect(*P(min(xs), min(ys)), *P(max(xs), max(ys))), color=(.5, .45, .4), width=.7)
    cut = F.U(*[r for r, a, b in F.OPEN if a < F.FF + 1.19 and b > F.FF + 1.2]); hi = F.U(*[r for r, a, b in F.OPEN if a >= F.FF + 1.19])
    poly(F.W.difference(cut).difference(hi), color=(0, 0, 0), fill=(.13, .13, .15), width=.4); poly(F.W.intersection(hi), color=(0, 0, 0), fill=(1, 1, 1), width=.7)
    poly(F.bx(F.X2, F.Y3 - F.t, F.X2 + F.t, F.Y3), color=(0, 0, 0), fill=(.13, .13, .15))
    for n, ax, q, a, b, z0, m, c, sd in F.WIN:
        for e in (-.05, .05): p.draw_line(*((P(a, q + e), P(b, q + e)) if ax == 'x' else (P(q + e, a), P(q + e, b))), width=.8, color=(.1, .3, .5))
    for a, b in (((2.29, 11.24), (6.67, 11.24)), ((2.29, 9.49), (2.29, 11.24))): p.draw_line(P(*a), P(*b), width=1.8, color=(.35, .2, .1))
    sw = {'bedroom 2': (5.67, 3.57, 0, -1, 1), 'drying area': (6.90, 3.57, 0, -1, 1), 'bedroom 1': (6.95, 7.74, 0, 1, 1), 'bath 2': (1.17, 1.42, 0, 1, 1), 'bath 1': (4.95, 8.30, -1, 0, 1), 'storage': (7.87, 4.02, -1, 0, 1)}
    for n, (hx, hy, dx, dy, s) in sw.items():
        ax, q, a, b = F.D[n]; w = b - a; tip = (hx + dx * w, hy + dy * w); end = (hx + w, hy) if ax == 'x' else (hx, hy + w); p.draw_line(P(hx, hy), P(*tip), width=1)
        a0, a1 = math.atan2(dy, dx), math.atan2(end[1] - hy, end[0] - hx); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; p.draw_polyline([P(hx + w * math.cos(a0 + da * i / 14), hy + w * math.sin(a0 + da * i / 14)) for i in range(15)], width=.5, color=(.4, .4, .4))
    def t(x, y, s, z=9, b=True, rot=0):
        w = pymupdf.get_text_length(s, 'hebo' if b else 'helv', z); X, Y = P(x, y); p.insert_text((X - w / 2, Y) if not rot else (X, Y + w / 2), s, fontsize=z, fontname='hebo' if b else 'helv', rotate=rot)
    pos = {'BEDROOM 1': (7.72, 9.95, 9), 'DRESSING 1': (5.86, 8.72, 7.5), 'BATH 1': (3.25, 9.02, 8), 'BALCONY': (4.6, 10.3, 10), 'BEDROOM 2': (5.45, 2.0, 9), 'DRESSING 2': (1.42, .70, 7), 'BATH 2': (1.10, 3.0, 8), 'DRYING AREA': (8.9, 1.9, 9), 'LADDER TO TANK': (10.15, 4.2, 7), 'STORAGE': (8.35, 4.32, 6.5), 'LOUNGE': (3.5, 6.5, 10), 'HALLWAY': (6.25, 5.3, 9)}
    for n, (x, y, z) in pos.items():
        g = F.ROOMS[n]; q = g.bounds; t(x, y, n, z)
        t(x, y + .24, {'HALLWAY': '1.72 wide', 'LADDER TO TANK': '1.88 x 1.18', 'LOUNGE': '3.59 x 3.71'}.get(n, '%.2f x %.2f' % (q[2] - q[0], q[3] - q[1])), z - 1.5, False)
    t(9.3, 5.85, 'STAIRS (existing)', 7.5, False); p.draw_rect(pymupdf.Rect(*P(9.55, 4.80), *P(9.97, 4.98)), color=(0, 0, 0), fill=(.6, .6, .65), width=.6)
    for y in (.75, 1.25, 1.75, 2.25, 2.75): p.draw_line(P(6.92, y), P(11.06, y), width=.4, color=(.5, .6, .7))
    def dim(a, b, c, v=False):
        A, B_ = (P(a, c), P(b, c)) if not v else (P(c, a), P(c, b)); p.draw_line(A, B_, width=.6)
        for q in (A, B_): p.draw_line((q[0] - 3, q[1] + 3), (q[0] + 3, q[1] - 3), width=.9)
        t(*(((a + b) / 2, c - .08) if not v else (c - .08, (a + b) / 2)), '%.2f' % (b - a), 8, False, 90 if v else 0)
    dim(0, 11.33, -1.05); [dim(a, b, 12.5) for a, b in ((0, 1.58), (1.58, 2.41), (2.41, 6.90), (6.90, 11.33))]; [dim(a, b, -1.1, True) for a, b in ((0, 3.80), (3.80, 7.74), (7.74, 11.10))]
    p.insert_text(P(-.7, 13.0), 'FRONT OF THE HOUSE IS AT THE BOTTOM.   Dashed line: edge of the new roof.   Sizes in metres, inside the walls.', fontsize=9)
    X = 800; y = 100
    def para(head, lines):
        nonlocal y; p.insert_text((X, y), head, fontsize=12, fontname='hebo'); y += 6
        for s in lines: r = pymupdf.Rect(X, y, WD - 40, y + 90); left = p.insert_textbox(r, s, fontsize=9.5, lineheight=1.25); y += 90 - left + 3
        y += 16
    foot = F.U(F.bx(0, 0, F.X4, 3.8), F.bx(F.X1, 3.8, F.X4, 7.74), F.bx(F.X2, 7.74, F.X4, 11.10)).area
    para('What is new', ['Two bedrooms, each with its own dressing area and bathroom. Bedroom 1 opens to the balcony.', 'Drying area with a fixed ladder up to the water tank. Shared storage closet off the hallway, as before, plus a family lounge.', 'Floor outline %.0f m2 (%.0f sq ft), including the balcony and the stairs that already exist.' % (foot, foot * 10.764)])
    para('Drying area', ['Solid to 1.2 m, then open behind a light bird net, no bars. Rope lines on wall hooks. Light sheet roof with clear strips for sun.', 'Needs a floor drain. The hallway door must lock like an outside door, since the openings have no bars. The old terrace door can be reused here.'])
    para('Made for rain', ['Clay tiles at 28 degrees shed water to the front gutter. A rain sheet between the two tile layers stops what the wind drives in. The flat roof behind needs a fall of 1 in 100, proper waterproofing turned up the walls, and its three drains kept clear of leaves.'])
    para('No place for pigeons', ['No gaps or sheltered ledges under the roofs. Steel mesh (25 mm) on the vents, bird net on the drying area.', 'On site: close the open ends of the roof tiles at the eave and the ridge with mortar or mesh, line the underside of the eaves, and fit mesh over the gutters.'])
    para('Kept affordable', ['All main walls stand on walls or lintels below. No floor tiles: cement floors, plain toilets, basins and showers. The beds are drawn only to show the size. Light blocks for the walls.'])
    para('An engineer must check', ['Your photos of the hall downstairs show only a shallow beam between living and dining, where the paper plan has a wall. The back wall of bathroom 1 and dressing 1 stands on that beam, over about 4 m. The engineer must check this first.', 'Foundation and soil, now also for the weight of the flat concrete roof; the 10 cm terrace slab as a floor; the stair walls, deck and steel stand under the water tank; the lintels under new walls; the roof frame and its wind fixing; and the 3.4 m of light partitions that do not stand on a wall.', 'The old slanted front roof has to be taken down for this design.'])
def roofplan(p):
    import first_floor_model as F
    k = 40; P = lambda x, y: (75 + (x + .75) * k, 120 + (y + .85) * k)
    def poly(g, c, f=None, **a):
        for q in F.polys(g):
            s = p.new_shape(); [s.draw_polyline([P(*v) for v in r.coords]) for r in [q.exterior] + list(q.interiors)]; s.finish(even_odd=True, closePath=True, color=c, fill=f, **a); s.commit()
    def t(x, y, s, z=9, b=False): f_ = 'hebo' if b else 'helv'; X, Y = P(x, y); p.insert_text((X - pymupdf.get_text_length(s, f_, z) / 2, Y), s, fontsize=z, fontname=f_)
    def arrow(x, y, dx, dy): a, b = P(x, y), P(x + dx, y + dy); p.draw_line(a, b, width=1.2, color=(.1, .3, .6)); n = math.hypot(dx, dy); u, v = dx / n * 6, dy / n * 6; p.draw_polyline([(b[0] - u - v * .6, b[1] - v + u * .6), b, (b[0] - u + v * .6, b[1] - v - u * .6)], width=1.2, color=(.1, .3, .6))
    K_ = (0, 0, 0); poly(F.fl_, K_, (.93, .93, .91), width=.8); poly(F.rg, K_, (.75, .75, .73), width=.5); poly(F.ROOF[0][0], K_, (.86, .56, .44), width=1); import balcony_gable as BG; poly(F.Polygon([(BG.X0, F.YE_), (BG.GX, BG.YA), (BG.X1, F.YE_), (BG.X1, F.YE_ + .4), (BG.X0, F.YE_ + .4)]), K_, (.90, .62, .50), width=1); p.draw_line(P(BG.GX, BG.YA), P(BG.GX, F.YE_ + .4), width=1); arrow(3.9, 11.6, -1.2, 0); arrow(4.5, 11.6, 1.2, 0); t(BG.GX, 10.6, 'A ROOF', 8, True); poly(F.DR, K_, (.70, .74, .78), width=1); poly(F.clear, None, (.86, .93, .96)); poly(F.TB, K_, (.99, .95, .80), width=1); poly(F.HX, K_, (1, 1, 1), width=1)
    poly(F.bx(9.50, 5.65, 10.91, 6.69), K_, (.80, .86, .92), width=.8); t(10.2, 6.22, 'TANK', 8, True); t(10.15, 7.2, 'tank deck', 7.5); t(9.76, 4.62, 'hatch', 7.5)
    t(6.8, 9.2, 'CLAY TILES', 12, True); t(6.8, 9.6, 'slope to the front, 28 degrees', 9); t(9.4, 1.2, 'DRYING AREA', 10, True); t(9.4, 1.55, 'sheet roof with clear strips', 8.5); t(4.2, 3.0, 'FLAT CONCRETE ROOF', 11, True); t(4.2, 3.35, '%.0f m2, reached by the hatch' % F.fl_.area, 9)
    arrow(2.3, 8.2, 0, 1.6); arrow(10.6, 8.6, 0, 1.6); arrow(9.4, .75, 0, -.8); arrow(2.2, 1.9, -1.6, -1.1); arrow(3.4, 4.6, -1.3, -.3); arrow(10.7, 4.15, .55, .1)
    for x, y in ((-.045, .30), (1.53, 4.10), (11.40, 4.30)): p.draw_circle(P(x, y), 4, color=(.1, .3, .6), fill=(.1, .3, .6))
    p.insert_text(P(-.7, 12.75), 'Blue arrows: which way rain runs. Blue dots: drains. Front of the house is at the bottom.', fontsize=9)
def section(p, x0=9.76):      # true cut through the finished geometry, from the back (left) to the front (right)
    from shapely.geometry import LineString
    from shapely.ops import polygonize, unary_union
    import first_floor_model as F
    k = 34; ox, base = 655, 520; P = lambda y, z: (ox + (y + 1.0) * k, base - z * k)
    old = json.load(open(os.path.join(ROOT, 'model', 'house_geometry.json'))); d = json.load(open(GEO)); gone = set(d['remove']) | {o['n'] for o in d['parts']}
    p.draw_line(P(-1, 0), P(13.6, 0), width=1.2)
    for o in [o for o in old if o['n'] not in gone] + [o for o in d['parts'] if 'v' in o and o['c'][:2] not in ('17',)]:
        v = np.array(o['v']); sg = []
        if v[:, 0].min() > x0 or v[:, 0].max() < x0: continue
        for f in o['f']:
            c = []
            for a, b in zip(f, f[1:] + f[:1]):
                a, b = v[a], v[b]
                if (a[0] - x0) * (b[0] - x0) < 0: s = (x0 - a[0]) / (b[0] - a[0]); q = a + s * (b - a); c.append((round(-q[1], 3), round(q[2], 3)))
            if len(c) == 2 and c[0] != c[1]: sg.append(LineString(c))
        if not sg: continue
        col = tuple(q / 255 for q in E.COL.get(o['m'], (200, 200, 200))); g = [q for q in polygonize(unary_union(sg))]
        if o['m'] == 'wall': col = (.35, .35, .37)
        for q in g: p.draw_polyline([P(*c) for c in q.exterior.coords], color=(.1, .1, .1), fill=col, width=.35, closePath=True)
    for q in (9.55,): p.draw_line(P(4.90, F.FF), P(4.90, F.RT + .12), width=2, color=(.15, .15, .2))
    def t(y, z, s, sz=9, b=False): f_ = 'hebo' if b else 'helv'; X, Y = P(y, z); p.insert_text((X - pymupdf.get_text_length(s, f_, sz) / 2, Y), s, fontsize=sz, fontname=f_)
    t(1.9, 4.6, 'DRYING AREA', 8.5, True); t(9.3, 5.0, 'BEDROOM 1', 8.5, True); t(6.45, 5.2, 'STAIRS', 8, True); t(1.9, 2.1, 'KITCHEN', 8.5, True); t(9.3, 2.4, 'BEDROOM', 8.5, True); t(10.3, 8.35, 'clay tiles', 9)
    for a, b, s in (((6.2, 8.85), (5.2, 10.0), 'water tank on its steel stand'), ((4.6, 7.42), (2.3, 9.2), 'hatch'), ((4.88, 6.3), (.9, 8.3), 'ladder')):
        p.draw_line(P(*a), P(*b), width=.7, color=(.7, .2, .1)); t(b[0] - .3, b[1] + .08, s, 9, True)
def climate(p):
    import first_floor_model as F
    k = 41; ox, oy = 125, 185; P = lambda x, y: (ox + x * k, oy + y * k); red, blu, org = (.75, .25, .1), (.1, .35, .65), (.9, .55, .1)
    def poly(g, c, f=None, w=.6):
        for q in F.polys(g):
            s = p.new_shape(); [s.draw_polyline([P(*v) for v in r.coords]) for r in [q.exterior] + list(q.interiors)]; s.finish(even_odd=True, closePath=True, color=c, fill=f, width=w); s.commit()
    def t(x, y, s, sz=9, b=False, c=(0, 0, 0)): f_ = 'hebo' if b else 'helv'; X, Y = P(x, y); p.insert_text((X - pymupdf.get_text_length(s, f_, sz) / 2, Y), s, fontsize=sz, fontname=f_, color=c)
    def arrow(pts, c, w=1.6):
        q = [P(*a) for a in pts]; p.draw_polyline(q, width=w, color=c); a, b = q[-2:]; n = math.dist(a, b); u, v = (b[0] - a[0]) / n * 8, (b[1] - a[1]) / n * 8; p.draw_polyline([(b[0] - u - v * .5, b[1] - v + u * .5), b, (b[0] - u + v * .5, b[1] - v - u * .5)], width=w, color=c)
    for n, g in F.ROOMS.items(): poly(g, None, (.99, .97, .92))
    cut = F.U(*[r for r, a, b in F.OPEN]); poly(F.W.difference(cut), (0, 0, 0), (.2, .2, .22)); poly(F.W.intersection(cut), (.4, .4, .4), (1, 1, 1))
    for n, (x, y) in {'BEDROOM 1': (9.0, 10.2), 'BEDROOM 2': (4.1, 2.9), 'DRYING AREA': (9.0, 3.1), 'LOUNGE': (3.2, 6.9), 'STAIRS': (10.2, 6.95), 'BALCONY': (4.6, 10.3)}.items(): t(x, y, n, 8, True)
    arrow([(5.4, -1.2), (5.4, 1.2), (6.1, 2.4), (6.17, 4.5)], blu); arrow([(.3, 5.6), (4.6, 5.6), (6.9, 5.6), (9.0, 5.75), (12.3, 6.2)], blu); arrow([(12.4, 9.2), (9.7, 9.2), (8.9, 9.6), (8.9, 12.2)], blu); arrow([(9.4, -1.2), (9.4, 1.6), (12.4, 1.6)], blu)
    for r, a, b in F.VH: x0, y0, x1, y1 = r.bounds; poly(r, red, (1, .75, .65), 1); arrow([((x0 + x1) / 2, y1 + .5), ((x0 + x1) / 2, y0 - .55)], red, 2)
    t(5.6, 13.0, 'MORNING SUN (front, east)', 11, True, org); t(5.6, -2.2, 'AFTERNOON SUN (back, west)', 11, True, org); t(5.6, -1.75, 'tall trees on this side already help', 9)
    for x in (3.0, 5.6, 8.2): arrow([(x, 12.75), (x, 12.3)], org, 2.4)
    for x in (1.6, 3.2, 10.9): arrow([(x, -1.6), (x, -.75)], org, 2.4)
    a = math.radians(6); arrow([(12.0, 3.6), (12.0 + 1.4 * math.cos(a), 3.6 + 1.4 * math.sin(a))], (0, 0, 0), 2); t(13.75, 3.85, 'N', 13, True); t(-1.6, 7.6, 'S', 13, True); t(-1.6, 7.95, 'trees', 9)
    X = 735; y = 110
    def para(head, lines):
        nonlocal y; p.insert_text((X, y), head, fontsize=12, fontname='hebo'); y += 6
        for s in lines: r = pymupdf.Rect(X, y, WD - 40, y + 90); left = p.insert_textbox(r, s, fontsize=9.5, lineheight=1.25); y += 90 - left + 3
        y += 16
    para('Where the heat comes from', ['On a clear day from March to May the flat roof gets about 5.6 kWh of direct sun per m2, the sloping front roof 5.1, and the front and back walls about 2.2 each. So the roof comes first.'])
    para('What the design does', ['White heat reflecting coat on the flat roof. It should take in roughly 60 percent less sun heat than bare aged concrete.', 'Three high outlets (red) let hot air out of bedroom 1, bath 1 and the top of the stairs. The stairs draw warm air up from the ground floor too.', 'Openings on two or more sides of bedroom 1, so a breeze can pass through (blue). Bedroom 2 has one wide window at the back, so air moves best with its door open.', 'Deeper shade over the back window of bedroom 2, the one that gets the most sun.', 'The open drying area shields the hot back corner of the house.'])
    para('Do this when building', ['Leave a small gap between the two layers of clay tiles, so hot air under the roof tiles can get out. Use light coloured paint outside and light blocks for the walls.', 'Keep the trees on the south and west sides, but trim branches that hang over the roof. Wash the white roof once a year.'])
    para('Limits', ['Sun figures are calculated for a clear sky and do not count the trees. Wind is the usual regional pattern, mostly from the west and south-west, not measured at the house. A humid still night will still need a fan.'])
def costs(p):
    import cost as K_
    y = 110; w = lambda x, s, b=False, z=12: p.insert_text((x, y), s, fontsize=z, fontname='hebo' if b else 'helv')
    w(60, 'Change', True); w(620, 'Size', True); w(780, 'Saving, lakh rupees', True); y += 10; p.draw_line((60, y), (980, y), width=1); y += 22
    for n, a, (lo, hi) in K_.SAVE: w(60, n); w(620, a); w(780, '%.1f to %.1f' % (lo, hi)); y += 26
    p.draw_line((60, y - 12), (980, y - 12), width=.6); y += 10; w(60, 'All together, with the 10% spare', True); w(780, '%.1f to %.1f' % tuple(1.1 * q for q in K_.S_), True); y += 34
    w(60, 'Whole floor, earlier plan with floor tiles and fittings', False, 13); w(780, '%.0f to %.0f' % K_.WAS, False, 13); y += 28; w(60, 'Whole floor now, built in one go', True, 15); w(780, '%.0f to %.0f' % tuple(K_.NOW), True, 15); y += 34
    import cost_phases as C
    for n, q in (('Phase 1: bedroom 1, bathroom, balcony, front roof, tank stand', C.S1), ('Phase 2: stair tower, tank deck, ladder', C.S2), ('Phase 3: lounge, hallway, storage, bedroom 2, bathroom 2, drying area', C.S3), ('Built in three phases, together', C.ALL)): w(60, n, n[0] == 'B'); w(780, '%.0f to %.0f' % tuple(q), n[0] == 'B'); y += 24
    y += 22
    for q in ('Rough figures from online and judged rates, not quotes. Ask local contractors for prices item by item.', 'The whole floor prices above leave out toilets, basins, taps, fans and lights. The phase prices include plain ones.', 'Not included: strengthening the foundation or walls, furniture, wardrobes, air conditioning, solar.',
              'Not done, but possible: metal sheet over the back rooms too, keeping concrete only under the tank. Saves another %.1f to %.1f lakh and about %.0f tonnes.' % (*K_.MORE, K_.TON)): w(60, q, False, 11); y += 22
def pic(a):
    path, side = a; return cv2.imencode('.png', K.sketch(E.merged(path), side)[:, :, ::-1])[1].tobytes()
if __name__ == '__main__':
    vs = ('before', 'front', 'back', 'left', 'right')
    with ProcessPoolExecutor(5) as ex:
        a = ex.map(png, vs); b = ex.map(pic, [(GEO, 'left'), (GEO, 'right'), (GEO, 'rear')]); im = dict(zip(vs, a)); L, Rr, Re = b
    d = pymupdf.open(); m = (WD - 60) / 2
    p = page(d, 'JOSE VARGHESE HOUSE: FIRST FLOOR, PHASE 3, FINISHED'); p.insert_image((30, 70, WD - 30, HT - 60), stream=L)
    p = page(d, 'PHASE 3 FROM BEHIND: FLAT ROOF, WATER TANK AND DRYING AREA'); p.insert_image((30, 70, WD - 30, HT - 60), stream=Re)
    plan(page(d, 'FLOOR PLAN'))
    p = page(d, 'ROOF PLAN AND CUT THROUGH THE HOUSE'); roofplan(p); section(p); p.insert_text((655, 90), 'Cut through the drying area, ladder and tank. Back of the house on the left.', fontsize=10)
    costs(page(d, 'WHAT IT COSTS, AND WHERE MONEY IS SAVED')); climate(page(d, 'SUN, WIND AND COOLING'))
    p = page(d, 'FRONT: TODAY AND WITH THE FIRST FLOOR'); p.insert_image((30, 130, 30 + m, 700), stream=im['before']); p.insert_image((30 + m, 130, 30 + 2 * m, 700), stream=im['front']); p.insert_text((40, 90), 'Today', fontsize=13); p.insert_text((40 + m, 90), 'Proposed', fontsize=13)
    p = page(d, 'BACK, LEFT AND RIGHT SIDES, PROPOSED')
    for v, r, s in (('back', (30, 80, 30 + m, 420), 'Back'), ('left', (30 + m, 80, 30 + 2 * m, 420), 'Left'), ('right', (30 + m / 2, 450, 30 + 1.5 * m, 795), 'Right')): p.insert_image(r, stream=im[v]); p.insert_text((r[0] + 14, r[1] + 4), s, fontsize=13)
    d.save(os.path.join(HERE, 'First_Floor_Phase_3.pdf'), deflate=True); print('sheet written')
