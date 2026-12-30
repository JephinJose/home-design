"""Toilets, basins and the kitchen sink. Upstairs: pedestals and taps for the basins of the design. Ground floor: the two toilets and the kitchen.
The ground floor places are GUESSED: neither the paper plans nor the photos show them. The basin by the stairs is already in the as-built model, from a photo.
Used by phases.py and all_phases.py. The as-built model and the drawings are not changed."""
from first_floor_model import M, O, bx, rod
GF, BF = .60, 4.12; UP, DN = '15 First floor fittings', '18 Ground floor furniture'
def made(fn): n = len(O); fn(); new = O[n:]; del O[n:]; return new
def wc(n, x, y, dx, dy, f, c):      # x, y = middle of the wall side, dx dy = direction into the room, f = floor
    m = M(); P = lambda a, b, c_, d: bx(*((x + a * dx - b * dy, y + a * dy + b * dx) + (x + c_ * dx - d * dy, y + c_ * dy + d * dx)))
    m.solid(P(.002, -.19, .17, .19), f, f + .78); m.solid(P(.17, -.12, .50, .12), f, f + .36); m.solid(P(.17, -.18, .64, .18).buffer(-.08).buffer(.08), f + .36, f + .43); m.out('WC ' + n, c, 'ceramic')
def stand(n, x0, y0, x1, y1, dx, dy, f, c):      # pedestal and tap. dx dy = direction from the wall into the room
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; m = M(); m.solid(bx(cx - .09, cy - .09, cx + .09, cy + .09).buffer(-.03).buffer(.03), f, f + .70); m.out('Basin pedestal ' + n, c, 'ceramic')
    wx, wy = cx - dx * (x1 - x0) / 2, cy - dy * (y1 - y0) / 2; t = M(); a = (wx + dx * .035, wy + dy * .035); b = (wx + dx * .16, wy + dy * .16); rod(t, (*a, f + .85), (*a, f + 1.0), .013, 10); rod(t, (*a, f + .99), (*b, f + .99), .011, 10); rod(t, (*b, f + .955), (*b, f + .99), .011, 10); t.out('Basin tap ' + n, c, 'chrome')
def basin(n, x0, y0, x1, y1, dx, dy, f, c):
    b = bx(x0, y0, x1, y1); i = b.buffer(-.05, join_style=2); m = M(); m.solid(b.difference(i), f + .70, f + .85); m.solid(i, f + .70, f + .74); m.out('Basin ' + n, c, 'ceramic'); stand(n, x0, y0, x1, y1, dx, dy, f, c)
def box(n, c, mat, x0, y0, z0, x1, y1, z1): M().solid(bx(x0, y0, x1, y1), z0, z1).out(n, c, mat)
def upstairs(): stand('bath 1', 4.33, 7.74, 4.88, 8.16, 0, 1, BF, UP); stand('bath 2', 1.61, 2.08, 2.03, 2.62, -1, 0, BF, UP)
def ground():
    wc('ground rear toilet', .23, 2.15, 1, 0, GF, DN); basin('ground rear toilet', 1.63, 2.55, 2.028, 3.03, -1, 0, GF, DN); box('Mirror ground rear toilet', DN, 'chrome', 2.015, 2.57, 1.75, 2.028, 3.01, 2.40)
    s = M(); rod(s, (.70, 3.54, GF + 1.0), (.70, 3.54, GF + 2.05), .012); rod(s, (.70, 3.54, GF + 2.05), (.70, 3.24, GF + 2.05), .012); rod(s, (.70, 3.24, GF + 2.0), (.70, 3.24, GF + 2.05), .10, 20); s.out('Shower ground rear toilet', DN, 'chrome')
    wc('ground front toilet', 10.61, 5.21, 0, 1, GF, DN); basin('ground front toilet', 10.78, 6.36, 11.098, 6.78, -1, 0, GF, DN); box('Mirror ground front toilet', DN, 'chrome', 11.085, 6.38, 1.70, 11.098, 6.76, 2.20)
    x0, x1, y0, y1 = 10.50, 11.098, 1.55, 3.568; bowl = bx(10.60, 2.20, 10.98, 2.80); z = GF + .82; top = bx(x0 - .02, y0 - .02, x1, y1)      # kitchen: a counter 2 m long on the wall to the work area, clear of the window and the doors
    box('Kitchen counter', DN, 'wall', x0, y0, GF, x1, y1, z - .16); m = M(); m.solid(bx(x0, y0, x1, y1).difference(bowl), z - .16, z); m.out('Kitchen counter rim', DN, 'wall'); m = M(); m.solid(top.difference(bowl), z, z + .03); m.out('Kitchen counter top', DN, 'granite')
    m = M(); m.solid(bowl.difference(bowl.buffer(-.012, join_style=2)), z - .15, z + .034); m.solid(bowl.buffer(-.012, join_style=2), z - .15, z - .14); m.out('Kitchen sink', DN, 'chrome')
    t = M(); rod(t, (11.03, 2.5, z + .03), (11.03, 2.5, z + .30), .014, 10); rod(t, (11.03, 2.5, z + .29), (10.82, 2.5, z + .29), .012, 10); rod(t, (10.82, 2.5, z + .23), (10.82, 2.5, z + .29), .012, 10); t.out('Kitchen tap', DN, 'chrome')
    d = M(); [d.solid(bx(x0 - .012, y0 + .04 + i * .49, x0 - .001, y0 + .50 + i * .49), GF + .08, z - .05) for i in range(4)]; d.out('Kitchen counter doors', DN, 'redwood')
import furniture as FU
EXTRA_UP, GROUND = made(upstairs), made(ground) + FU.PARTS
SHOW = ('WC ', 'Basin ground', 'Basin bath', 'Kitchen counter top', 'Kitchen sink') + FU.SHOW      # outlines on the small plan
