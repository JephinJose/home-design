"""Makes First_Floor_Phase_1.pdf and First_Floor_Phase_2.pdf (A3): what to build in each phase, and what it costs. Drawings only, no render. sheet.py makes the one for phase 3."""
import math, os, sys, pymupdf
from concurrent.futures import ProcessPoolExecutor
sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sheet as SH, elevations as E, cv2
from sheet import page, WD, HT, pic
G = lambda st: os.path.join(HERE, f'phase{st}_geometry.json')
def front(path): return cv2.imencode('.png', E.draw(E.merged(path), 'front', 110)[:, :, ::-1])[1].tobytes()
def text(p, x, y, s, z=10.5, b=False, w=470):
    if b: p.insert_text((x, y), s, fontsize=z, fontname='hebo'); return y + z * 1.5
    r = pymupdf.Rect(x, y - z, x + w, y + 200); left = p.insert_textbox(r, s, fontsize=z, lineheight=1.25); return y - z + (200 + z - left) + z * 1.35
def plan(p, ph):
    import first_floor_model as F, phases as T
    k = 50; ox, oy = 90, 120; P = lambda x, y: (ox + x * k, oy + y * k); K = (0, 0, 0)
    def poly(g, c, f=None, **a):
        for q in F.polys(g):
            s = p.new_shape(); [s.draw_polyline([P(*v) for v in r.coords]) for r in [q.exterior] + list(q.interiors)]; s.finish(even_odd=True, closePath=True, color=c, fill=f, **a); s.commit()
    def t(x, y, s, z=9, b=True, c=K): f_ = 'hebo' if b else 'helv'; X, Y = P(x, y); p.insert_text((X - pymupdf.get_text_length(s, f_, z) / 2, Y), s, fontsize=z, fontname=f_, color=c)
    fill = {1: (.99, .82, .62), 2: (.84, .91, .97), 3: (.89, .94, .84)}; dark = {1: (.13, .13, .15), 2: (.55, .66, .76), 3: (.62, .74, .56)}
    poly(F.bx(6.77, 4.98, 11.33, 7.51), None, fill[2])
    for st, names in T.ROOMS.items():
        for n in names: poly(F.ROOMS[n], None, fill[st])
    poly(F.ROOF[0][0], (.7, .3, .1), width=1, dashes='[5 4] 0')
    cut = F.U(*[r for r, a, b in F.OPEN if a < F.FF + 1.19 and b > F.FF + 1.2])
    for st in (3, 2, 1): poly(F.W.difference(cut).intersection(T.REG[st]), dark[st], dark[st], width=.3)
    poly(F.bx(F.X2, F.Y3 - F.t, F.X2 + F.t, F.Y3), K, dark[1])
    if ph == 2: poly(F.TB, (.2, .4, .6), width=1, dashes='[3 3] 0'); p.draw_rect(pymupdf.Rect(*P(9.55, 4.80), *P(9.97, 4.98)), color=K, fill=(.6, .6, .65), width=.6)
    else: poly(T.top(T.sw, 6.1).union(T.top(T.sw, 4.134)).difference(T.gone), K, (.45, .45, .48), width=.4)
    poly(F.U(F.bx(6.67, 4.98, 6.77, 7.51).difference(F.bx(6, 6.55, 7, 7.45)), F.bx(6.67, 4.98, 7.12, 5.08)) if ph == 2 else F.U(F.bx(6.67, 6.38, 6.77, 7.51).difference(F.bx(6, 6.55, 7, 7.45)), F.bx(6.67, 6.38, 7.12, 6.48)), (.8, .1, .1), (.95, .5, .45), width=.8)
    for i in range(12): p.draw_line(P(7.45 + .24 * i, 5.21), P(7.45 + .24 * i, 6.36), color=(.6, .6, .6), width=.6)
    for n, ax, q, a, b, z0, m, c, sd in F.WIN:
        if n in ('bedroom 1 side', 'bedroom 1 front', 'dressing 1', 'bath 1') + (('stairs',) if ph == 2 else ()):
            for e in (-.05, .05): p.draw_line(*((P(a, q + e), P(b, q + e)) if ax == 'x' else (P(q + e, a), P(q + e, b))), width=.9, color=(.1, .3, .5))
    for st, o in T.EXTRA:      # beds and bathroom fittings, outline from above
        if any(w in o['n'] for w in ('headboard', 'mattress', 'Shower', 'pedestal', 'tap')): continue
        xs = [v[0] for v in o['v']]; ys = [-v[1] for v in o['v']]; p.draw_rect(pymupdf.Rect(*P(min(xs), min(ys)), *P(max(xs), max(ys))), color=(.4, .35, .3), width=.7)
    for a, b in (((2.29, 11.24), (6.67, 11.24)), ((2.29, 9.49), (2.29, 11.24))): p.draw_line(P(*a), P(*b), width=1.8, color=(.35, .2, .1))
    for n, (x, y, z) in {'BEDROOM 1': (7.75, 10.0, 9.5), 'DRESSING 1': (5.86, 8.55, 8), 'BATH 1': (3.6, 8.85, 9), 'BALCONY': (4.6, 10.3, 11), 'LOUNGE': (3.5, 5.7, 9), 'HALLWAY': (6.1, 5.0, 8.5), 'STORAGE': (8.54, 4.42, 6), 'LADDER': (10.15, 4.3 if ph == 1 else 4.2, 7), 'BEDROOM 2': (5.4, 2.3, 9), 'DRESSING 2': (1.13, .8, 7), 'BATH 2': (1.13, 3.0, 8), 'DRYING AREA': (9.0, 1.9, 9)}.items():
        st = next(s for s, q in T.ROOMS.items() if any(r.startswith(n) for r in q)); t(x, y, n, z)
        if st == 1: g = F.ROOMS[n].bounds; t(x, y + .26, '%.2f x %.2f m' % (g[2] - g[0], g[3] - g[1]), 8, False)
    t(10.1 if ph == 2 else 9.3, 7.1, 'stairs, tank deck above' if ph == 2 else 'stair room of today, tank stand on its roof', 8, False); t(5.2, 7.05, 'light landing wall' if ph == 2 else 'lobby (light walls)', 8, False, (.7, .1, .1)); p.draw_line(P(5.95, 7.0), P(6.66, 7.0), color=(.8, .1, .1), width=.7)
    p.draw_rect(pymupdf.Rect(*P(9.50, 5.65), *P(10.91, 6.69)), color=(.2, .4, .6), width=.9); t(10.2, 6.22, 'TANK', 7.5, True, (.2, .4, .6))
    p.insert_text(P(-.1, 12.75), 'Front of the house is at the bottom. Dashed line: front roof, built complete in phase 1. Red: light walls taken away in phase %d. Blue: water tank above.' % (ph + 1), fontsize=9)
    x, y = 760, 120
    for st, h, s in ((1, 'Phase 1', 'Bedroom 1 with dressing, bathroom and balcony, and the whole front roof. From the road the house already has its new face. The water tank goes up on a 1.6 m steel stand on the stair roof, so the shower works without a pump. You walk in from the stairs through a small lobby. The rest of the terrace stays open, as today.'),
                     (2, 'Phase 2', 'The stair tower is finished: full height, a new window, a concrete deck for the tank with railing, and a fixed ladder. The same tank stand goes on the deck with its legs cut to 40 cm.'),
                     (3, 'Phase 3', 'Lounge, hallway, storage closet, the room around the ladder with the roof hatch, bedroom 2 with dressing and bathroom, the drying area, and the flat roof over them. The stairs are not touched again.')):
        p.draw_rect(pymupdf.Rect(x, y - 10, x + 14, y + 4), color=K, fill=fill[st], width=.6); y = text(p, x + 22, y + 1, h + (', this one' if st == ph else ''), 12.5, True) + 3; y = text(p, x + 22, y, s, 10, w=370) + 10
    y = text(p, x, y, 'What is used only for a while', 12.5, True) + 3; text(p, x, y, 'The light landing wall (about 3 m, with the old terrace door reused), a low roof edge and a spout. Everything else in phase 2 is final.' if ph == 2 else 'The lobby walls (about 1.6 m of light wall, with the old terrace door reused), the long legs and base beams of the tank stand, and some pipes. Everything else in phase 1 is final. The stair roof, terrace walls and railing of today would go in any case.', 10, w=390)
def money(p, ph):
    import cost_phases as C
    y = 95; w = lambda x, s, b=False, z=11: p.insert_text((x, y), s, fontsize=z, fontname='hebo' if b else 'helv'); LIST, SM, TOT = ((C.ONE, C.SUM, C.S1), (C.TWO, C.SUM2, C.S2))[ph - 1]
    w(50, 'Phase %d' % ph, True); w(520, 'Size', True); w(620, 'Lakh rupees', True); y += 8; p.draw_line((50, y), (710, y), width=1); y += 18
    for n, a, (lo, hi) in LIST: w(50, n, z=10); w(520, a, z=10); w(620, '%.1f to %.1f' % (lo, hi), z=10); y += 19.5
    w(50, '10% spare', z=10); w(620, '%.1f to %.1f' % tuple(.1 * q for q in SM), z=10); y += 10; p.draw_line((50, y), (710, y), width=.6); y += 22; w(50, 'Phase %d together' % ph, True, 13); w(620, ('%.0f to %.0f' if ph == 1 else '%.1f to %.1f') % tuple(TOT), True, 13); y += 22
    w(50, 'Working figure: %.0f lakh.%s' % (sum(TOT) / 2, ' The top of the range is over your 10 to 12 lakh, so fix the price before you start.' if ph == 1 else ' Cheaper if done together with phase 1, because the crew and scaffolding come only once.'), z=10); y += 34
    if ph == 1:
        w(50, 'If the quotes come out too high, these can wait', True, 12); y += 20
        for n, (lo, hi) in C.WAIT: w(50, n, z=10); w(620, '%.1f to %.1f' % (lo, hi), z=10); y += 19
        y += 14
    w(50, 'All phases, at prices of today', True, 12); y += 20
    for n, q in (('Phase 1: bedroom 1, bathroom, balcony, front roof, tank stand', C.S1), ('Phase 2: stair tower, tank deck, ladder', C.S2), ('Phase 3: lounge, hallway, storage, bedroom 2, bathroom 2, drying area', C.S3), ('Together', C.ALL)): w(50, n, n == 'Together', z=10); w(620, '%.0f to %.0f' % tuple(q), n == 'Together', z=10); y += 19
    y += 10; w(50, 'Rough figures from online and judged rates, not quotes. Not included: strengthening the foundation or walls, the bed and other furniture, wardrobes, AC.', z=9.5)
    x, y = 760, 95; y = text(p, x, y, 'Leave these ready in phase %d' % ph, 12.5, True) + 4
    one = ('Have the engineer design the whole finished floor now, not just phase 1, and ask the panchayat for one permit for all of it. Ask how long the permit stays valid.', 'In the back wall of the new rooms, cast the concrete band where the flat roof will sit later (3 m above the floor). Leave the steel rods for it sticking out, painted and capped.', 'Leave the block ends stepped at the left corner of the back wall, where the lounge wall will join.', 'Paint the back wall with outside waterproof paint. It stays in the rain until phase 3.',
           'Bring one capped water pipe, one capped waste pipe and an empty wire pipe to the back wall, and choose a fuse box big enough for the whole floor.', 'Raise the lobby door sill about 5 cm so that rain on the terrace stays out.', 'Keep the old stair roof and terrace walls. They keep the stairs dry.', 'Do not store heavy things on the open terrace or build anything else there.')
    two = ('Leave roof steel sticking out on the two open edges of the landing roof, where the hallway roof will join.', 'Raise the landing door sill about 5 cm so that rain on the terrace stays out.', 'Plan the stair roof work for the dry months, and cover the stairs while they are open.', 'Do not store heavy things on the open terrace or build anything else there.')
    for s in (one, two)[ph - 1]: y = text(p, x, y, s, 10, w=390) + 2
    y += 8; y = text(p, x, y, 'The tank stand', 12.5, True) + 4
    for s in (('The tank holds about 1,000 litres by its size, so more than 1 tonne when full. The two long base beams carry it to the stair walls, not to the middle of the old roof slab. The engineer must check the stand, its fixing against wind, and the old roof under it.', 'Weld it from square steel tube, galvanised or with two coats of rust paint. Bolt the legs, so they can be cut shorter in phase 2.', 'The tank is 1.6 m above the shower head. That works without a pump, but the pressure is modest.') if ph == 1 else ('Same stand, legs cut to 40 cm, bolted to the new deck. Steel mesh closes the space below so no pigeon can nest there.', 'The tank is 2 m above the shower heads. From far down the road the top 10 to 20 cm of the tank may show above the front roof.', 'Water is off for a while when the tank moves. Fill some drums first.')): y = text(p, x, y, s, 10, w=390) + 2
    if ph == 1: y += 8; y = text(p, x, y, 'Check first, and good to know', 12.5, True) + 4; y = text(p, x, y, 'Your photos of the hall downstairs show only a shallow beam between living and dining, where the paper plan has a wall. The back wall of bathroom 1 and dressing 1 stands on that beam, over about 4 m. The engineer must check this first.', 10, w=390) + 2; text(p, x, y, 'The kitchen chimney ends about 2.7 m from the bedroom side window. If smoke comes in, make it taller early.', 10, w=390)
if __name__ == '__main__':
    with ProcessPoolExecutor(5) as ex:
        a = ex.map(pic, [(G(s), v) for s in (1, 2, 3) for v in ('left', 'rear')]); b = ex.map(front, [None, G(1), G(2), G(3)]); A = list(a); B = list(b)
    m = (WD - 60) / 2; t3 = (WD - 70) / 3
    for ph in (1, 2):
        d = pymupdf.open(); I = 2 * (ph - 1)
        p = page(d, 'JOSE VARGHESE HOUSE: FIRST FLOOR, PHASE %d' % ph); p.insert_image((30, 70, WD - 30, HT - 60), stream=A[I])
        p = page(d, 'PHASE %d FROM BEHIND' % ph); p.insert_image((30, 70, WD - 30, HT - 60), stream=A[I + 1])
        plan(page(d, 'WHAT IS BUILT WHEN'), ph); money(page(d, 'WHAT PHASE %d COSTS, AND WHAT TO LEAVE READY' % ph), ph)
        p = page(d, 'THE THREE PHASES')
        for i, h in enumerate(('Phase 1', 'Phase 2', 'Phase 3, finished')):
            x = 30 + i * (t3 + 5); p.insert_text((x + 6, 105), h, fontsize=12.5, fontname='hebo'); p.insert_image((x, 115, x + t3, 380), stream=A[2 * i]); p.insert_image((x, 390, x + t3, 655), stream=A[2 * i + 1])
        p = page(d, 'FRONT: TODAY, AFTER PHASE %d, AND FINISHED' % ph)
        for i, (h, q) in enumerate((('Today', B[0]), ('After phase %d' % ph, B[ph]), ('Finished', B[3]))): x = 30 + i * (t3 + 5); p.insert_text((x + 6, 175), h, fontsize=12.5, fontname='hebo'); p.insert_image((x, 185, x + t3, 620), stream=q)
        d.save(os.path.join(HERE, f'First_Floor_Phase_{ph}.pdf'), deflate=True)
    print('sheets written')
