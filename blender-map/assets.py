"""Furniture, plants, tree and stylised people. Local forward is +Y."""
import math, random
from mathutils import Vector, Matrix
from mapkit import *

SEAT = 0.47

# ------------------------------------------------------------------ seating / tables
def cafe_chair(colour='mustard'):
    def fn(mb):
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.tube([(sx * .25, sy * .23, 0), (sx * .2, sy * .18, .4)], [.022, .032], 'wood_dark', 6)
        mb.box(0, 0, .43, .56, .52, .09, colour, .035)
        for i in range(9):      # curved tub back, sitter faces +Y
            a = math.radians(180 + i * 22.5)
            r = .29
            h = .42 if 1 < i < 7 else .27
            mb.box(r * math.cos(a), r * math.sin(a) * .95 + .02, .45 + h / 2, .13, .085, h, colour, .035, rz=a + math.pi / 2)
    return asset("cafe_chair_" + colour, fn)

def wood_chair():
    def fn(mb):
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box(sx * .21, sy * .21, .22, .05, .05, .44, 'wood_dark', .008)
            mb.box(sx * .21, -.23, .68, .05, .05, .5, 'wood_dark', .008)
        mb.box(0, 0, .45, .5, .5, .05, 'wood_light', .015)
        mb.box(0, -.23, .84, .46, .045, .18, 'wood_light', .012)
        mb.box(0, -.23, .64, .4, .035, .07, 'wood_light', .01)
    return asset("wood_chair", fn)

def stool():
    def fn(mb):
        mb.cyl(0, 0, .48, .55, .2, 'teal_light', 16)
        mb.cyl(0, 0, .03, .48, .03, 'steel', 8)
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 4
            mb.tube([(0, 0, .18), (.22 * math.cos(a), .22 * math.sin(a), .0)], .018, 'steel', 6)
    return asset("lab_stool", fn)

def round_table():
    def fn(mb):
        mb.cyl(0, 0, .72, .76, .55, 'wood_light', 28, smooth=False)
        mb.cyl(0, 0, .04, .72, .045, 'wood_dark', 10)
        mb.cyl(0, 0, 0, .045, .3, 'dark', 20, smooth=False)
        for x, y in ((.2, .1), (-.18, -.14)):
            mb.cyl(x, y, .76, .775, .085, 'white', 14)
            mb.cyl(x, y, .775, .86, .045, 'white', 12, .055)
        mb.cyl(-.02, .02, .76, .9, .03, 'glass_blue', 8)
    return asset("cafe_table", fn)

def banker_lamp(mb, x, y, z):
    mb.cyl(x, y, z, z + .04, .13, 'brass', 14)
    mb.tube([(x, y, z + .03), (x, y, z + .34)], .022, 'brass', 8)
    mb.tube([(x - .22, y, z + .4), (x + .22, y, z + .4)], .1, 'lamp_green', 12)
    mb.box(x, y, z + .32, .34, .11, .015, 'glow', 0)

def study_table(lamp=True, w=3.0):
    def fn(mb):
        mb.box(0, 0, .745, w, 1.2, .07, 'wood_light', .02)
        mb.box(0, 0, .665, w - .2, 1.0, .09, 'wood', .01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box(sx * (w / 2 - .12), sy * .5, .355, .09, .09, .71, 'wood_dark', .012)
        if lamp:
            banker_lamp(mb, -w * .27, 0, .78)
        # open book, papers, stacked books
        for s in (-1, 1):
            mb.box(w * .12 + s * .12, -.18, .795, .23, .3, .018, 'paper', .004, ry=s * .08)
        mb.box(w * .12, -.18, .783, .5, .32, .012, 'maroon', .003)
        for i, (c, d) in enumerate((('blue', 0), ('green', .15), ('red', -.1))):
            mb.box(w * .36, .2, .805 + i * .055, .3, .22, .05, c, .006, rz=d)
        mb.box(w * .2, .3, .782, .22, .3, .005, 'paper', 0, rz=.3)
    return asset(f"study_table_{lamp}_{w}", fn)

def laptop():
    def fn(mb):
        mb.box(0, 0, .012, .36, .25, .022, 'grey_light', .006)
        mb.box(0, .15, .13, .36, .018, .25, 'dark', .006, rx=-.25)
        mb.box(0, .139, .132, .32, .006, .21, 'screen', 0, rx=-.25)
    return asset("laptop", fn)

BOOKCOL = ['red', 'blue', 'green', 'teal', 'yellow', 'orange', 'maroon', 'purple', 'cream_cloth', 'navy', 'teal_light']

def books_row(mb, r, x, y0, y1, z, depth, hmax, axis='y'):
    y = y0
    while y < y1 - .05:
        t = r.uniform(.045, .09)
        h = r.uniform(hmax * .65, hmax)
        c = r.choice(BOOKCOL)
        if r.random() > .04:
            if axis == 'y':
                mb.box(x, y + t / 2, z + h / 2, depth, t * .9, h, c, 0)
            else:
                mb.box(y + t / 2, x, z + h / 2, t * .9, depth, h, c, 0)
        y += t

def bookcase(seed, L=2.0):
    """double sided case, long axis Y, 1.0 wide, 1.75 tall."""
    def fn(mb):
        r = random.Random(seed)
        mb.box(0, 0, .06, 1.0, L, .12, 'wood_dark', .012)
        mb.box(0, 0, .9, .08, L - .1, 1.6, 'wood_dark', 0)
        for z in (.12, .64, 1.16):
            mb.box(0, 0, z + .02, .98, L - .06, .045, 'wood', .006)
            for s in (-1, 1):
                books_row(mb, r, s * .3, -L / 2 + .07, L / 2 - .07, z + .042, .3, .42)
        for s in (-1, 1):
            mb.box(0, s * (L / 2 - .035), .9, 1.02, .07, 1.62, 'wood', .012)
        mb.box(0, 0, 1.73, 1.1, L + .06, .08, 'wood_light', .02)
        for i in range(int(L / .45)):
            for s in (-1, 1):
                if r.random() < .85:
                    y = -L / 2 + .3 + i * .45
                    rz = r.uniform(-.12, .12)
                    mb.box(s * .26, y, 1.79, .36, .3, .045, r.choice(BOOKCOL), .006, rz=rz)
                    mb.box(s * .26, y, 1.818, .24, .2, .006, 'paper', 0, rz=rz)
    return asset(f"bookcase_{seed}_{L}", fn)

def case_end(seed):
    """book shelves closing the near end of a bookcase run, facing -Y."""
    def fn(mb):
        r = random.Random(50 + seed)
        mb.box(0, .16, .9, 1.0, .06, 1.66, 'wood_dark', 0)
        for z in (.1, .64, 1.18, 1.72):
            mb.box(0, 0, z, 1.04, .4, .06, 'wood', .008)
            if z < 1.7:
                books_row(mb, r, -.04, -.43, .43, z + .03, .3, .46, 'x')
        for s in (-1, 1):
            mb.box(s * .49, 0, .91, .08, .41, 1.7, 'wood', .012)
    return asset(f"case_end_{seed}", fn)

def wall_shelf(seed, w=1.4):
    """single sided, back at -Y, front +Y."""
    def fn(mb):
        r = random.Random(seed)
        mb.box(0, -.18, 1.15, w, .04, 2.3, 'wood_dark', 0)
        for z in (.08, .62, 1.16, 1.70, 2.24):
            mb.box(0, 0, z, w, .4, .05, 'wood', .008)
            if z < 2:
                books_row(mb, r, .02, -w / 2 + .08, w / 2 - .08, z + .025, .28, .44, 'x')
        for s in (-1, 1):
            mb.box(s * (w / 2 - .03), 0, 1.15, .06, .42, 2.3, 'wood', .012)
    return asset(f"wall_shelf_{seed}_{w}", fn)

# ------------------------------------------------------------------ lab
def cabinet_run(kind, w=2.0):
    """back at -Y."""
    def fn(mb):
        mb.box(0, 0, .46, w, .75, .84, 'teal', .02)
        mb.box(0, 0, .91, w + .04, .82, .07, 'white', .015)
        n = max(2, int(w / .6))
        for i in range(n):
            x = -w / 2 + (i + .5) * w / n
            mb.box(x, .38, .46, w / n - .05, .025, .72, 'teal', .012)
            mb.box(x + w / n * .3, .4, .62, .025, .03, .16, 'steel', .005)
        if kind == 'sink':
            mb.box(0, .03, .948, .8, .5, .012, 'grey', .004)
            mb.box(0, .03, .955, .68, .4, .008, 'steel', .003)
            mb.tube([(0, -.26, .94), (0, -.26, 1.3), (0, -.18, 1.38), (0, -.02, 1.36), (0, 0, 1.26)], .028, 'steel', 8)
            for s in (-1, 1):
                mb.cyl(s * .2, -.26, .94, 1.04, .03, 'steel', 8)
        elif kind == 'glass':
            r = random.Random(int(w * 7))
            mb.box(0, -.3, 1.22, w - .2, .22, .03, 'wood_light', .005)
            for s in (-1, 1):
                mb.box(s * (w / 2 - .14), -.3, 1.08, .04, .2, .28, 'steel', .004)
            for z, y in ((.945, .02), (1.235, -.3)):
                x = -w / 2 + .2
                while x < w / 2 - .2:
                    liq = r.choice(['glass_blue', 'glass_blue', 'green', 'orange', 'pink', 'yellow'])
                    if r.random() < .5:   # flask
                        mb.lathe(x, y, [(0.001, z), (.1, z), (.1, z + .02), (.03, z + .14), (.03, z + .22), (.04, z + .23)], 'glass', 12)
                        mb.lathe(x, y, [(0.001, z + .005), (.088, z + .006), (.055, z + .08), (.001, z + .08)], liq, 12)
                    else:
                        mb.cyl(x, y, z, z + .1, .045, liq, 10)
                        mb.cyl(x, y, z + .1, z + .2, .048, 'glass', 10)
                    x += r.uniform(.2, .3)
    return asset(f"cabinet_{kind}_{w}", fn)

def lab_fridge():
    def fn(mb):
        mb.box(0, 0, 1.05, 1.5, .8, 2.1, 'teal', .03)
        for s in (-1, 1):
            mb.box(s * .37, .41, 1.05, .7, .03, 1.98, 'teal', .012)
            mb.box(s * .07, .44, 1.2, .04, .04, .7, 'steel', .008)
        mb.box(0, .43, 1.95, 1.3, .02, .08, 'dark', 0)
    return asset("lab_fridge", fn)

def microscope():
    def fn(mb):
        mb.box(0, 0, .03, .24, .32, .06, 'white', .015)
        mb.box(0, -.1, .2, .09, .09, .32, 'white', .02, rx=-.15)
        mb.box(0, .03, .17, .2, .17, .03, 'black', .006)
        mb.tube([(0, -.13, .38), (0, -.02, .4), (0, .03, .34)], .05, 'white', 10)
        mb.tube([(0, .03, .34), (0, .03, .22)], .032, 'black', 10)
        mb.tube([(0, -.06, .39), (0, -.12, .5)], .034, 'black', 10)
        for s in (-1, 1):
            mb.tube([(s * .03, -.1, .2), (s * .12, -.1, .2)], .04, 'black', 10)
    return asset("microscope", fn)

def island_bench(L=8.0):
    def fn(mb):
        mb.box(0, 0, .46, L - .15, 1.1, .84, 'teal', .02)
        mb.box(0, 0, .92, L, 1.35, .08, 'white', .02)
        n = int(L / .9)
        for i in range(n):
            x = -L / 2 + (i + .5) * L / n
            for s in (-1, 1):
                mb.box(x, s * .555, .46, L / n - .09, .025, .7, 'teal_dark' if i % 3 == 1 else 'teal', .012)
                mb.box(x, s * .575, .7, .2, .02, .03, 'steel', 0)
    return asset(f"island_{L}", fn)

# ------------------------------------------------------------------ cafe
def espresso():
    def fn(mb):
        mb.box(0, 0, .28, 1.1, .5, .5, 'steel', .05)
        mb.box(0, .02, .56, 1.14, .54, .06, 'dark', .015)
        for i in range(5):
            mb.cyl(-.4 + i * .2, -.05, .59, .69, .055, 'white', 10, .07)
        for s in (-.28, .28):
            mb.cyl(s, .29, .28, .36, .07, 'dark', 12)
            mb.box(s, .37, .3, .04, .17, .035, 'black', .008)
            mb.cyl(s, .3, .04, .13, .045, 'white', 10, .055)
        mb.box(0, .28, .02, 1.0, .18, .03, 'dark', .005)
        mb.box(0, .26, .45, .9, .02, .06, 'teal_dark', 0)
    return asset("espresso_machine", fn)

def pastry_case():
    def fn(mb):
        r = random.Random(4)
        mb.box(0, 0, .04, 2.2, .75, .08, 'steel', .015)
        for z in (.08, .34, .6):
            mb.box(0, 0, z + .01, 2.1, .66, .025, 'grey_light', .004)
            for i in range(7):
                for j in (-.15, .17):
                    mb.ball((-.9 + i * .3 + r.uniform(-.02, .02), j, z + .075), .11, 'bread', 10, 6, (1.1, .9, .55))
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box(sx * 1.08, sy * .35, .45, .04, .04, .84, 'steel', .008)
        mb.box(0, 0, .9, 2.2, .74, .02, 'glass', 0)
        for s in (-1, 1):
            mb.box(0, s * .36, .9, 2.22, .05, .05, 'steel', .01)
            mb.box(s * 1.08, 0, .9, .05, .72, .05, 'steel', .01)
        mb.box(0, .36, .47, 2.14, .012, .8, 'glass', 0)
    return asset("pastry_case", fn)

def pendant():
    def fn(mb):
        mb.tube([(0, 0, .3), (0, 0, 1.3)], .012, 'dark', 6)
        mb.lathe(0, 0, [(.34, 0), (.32, .12), (.2, .28), (.07, .34), (.04, .42)], 'brass', 20)
        mb.ball((0, 0, .06), .1, 'glow', 10, 6)
    return asset("pendant", fn)

def vending(kind):
    """front +Y."""
    def fn(mb):
        r = random.Random(kind)
        mb.box(0, -.06, 1.05, 1.15, .76, 2.1, 'dark', .035)
        for s in (-1, 1):
            mb.box(s * .53, .36, 1.05, .09, .1, 2.06, 'dark', .012)
        mb.box(0, .36, 2.02, .97, .1, .14, 'dark', .012)
        mb.box(0, .36, .35, .97, .1, .6, 'dark', .012)
        mb.box(0, .324, 1.33, .97, .01, 1.22, 'screen', 0)
        cols = [['red', 'white', 'orange'], ['blue', 'white', 'teal_light'], ['yellow', 'teal_light', 'green', 'orange']][kind]
        for z in (.74, 1.05, 1.36, 1.67):
            mb.box(0, .37, z - .02, .96, .09, .025, 'steel', 0)
            for i in range(6):
                mb.cyl(-.38 + i * .152, .37, z, z + .23, .048, r.choice(cols), 8)
        mb.box(0, .418, 1.33, .97, .008, 1.26, 'glass', 0)
        mb.box(-.1, .42, .3, .55, .02, .2, 'black', .006)
        mb.box(.36, .42, .42, .16, .02, .24, 'steel', .006)
        mb.box(0, .42, 2.02, .8, .012, .07, 'white', 0)
    return asset(f"vending_{kind}", fn)

# ------------------------------------------------------------------ lecture
def lecture_seat():
    def fn(mb):
        mb.box(0, -.03, .28, .12, .2, .5, 'dark', .012)
        mb.box(0, .04, SEAT - .05, .62, .5, .12, 'burgundy', .045)
        mb.box(0, -.25, .72, .66, .14, .68, 'burgundy', .06, rx=.1)
        mb.box(0, -.335, .7, .66, .04, .66, 'burgundy_dark', .012, rx=.1)
        for s in (-1, 1):
            mb.box(s * .35, -.02, .57, .07, .5, .08, 'burgundy_dark', .02)
            mb.box(s * .35, -.02, .34, .06, .3, .4, 'dark', .012)
    return asset("lecture_seat", fn)

def lectern():
    def fn(mb):
        mb.box(0, 0, .06, 1.15, .8, .12, 'wood_dark', .02)
        mb.box(0, 0, .65, .95, .62, 1.08, 'wood', .025)
        for s in (-1, 1):
            mb.box(0, s * .315, .65, .68, .015, .82, 'wood_light', .01)
        mb.box(0, 0, 1.23, 1.12, .76, .09, 'wood_light', .025)
        mb.box(0, .05, 1.29, .5, .34, .03, 'paper', .004)
        mb.tube([(.3, .1, 1.27), (.3, .02, 1.5), (.24, -.06, 1.55)], .012, 'dark', 6)
        mb.ball((.23, -.07, 1.55), .035, 'black', 8, 6)
    return asset("lectern", fn)

# ------------------------------------------------------------------ games / sport
def pingpong():
    def fn(mb):
        mb.box(0, 0, .74, 2.74, 1.53, .05, 'blue_table', .008)
        for y in (-.745, 0, .745):
            mb.box(0, y, .767, 2.72, .03 if y else .014, .004, 'white', 0)
        for x in (-1.355, 1.355):
            mb.box(x, 0, .767, .03, 1.52, .004, 'white', 0)
        mb.box(0, 0, .69, 2.6, 1.4, .06, 'black', 0)
        for x in (-1.0, 1.0):
            for y in (-.62, .62):
                mb.box(x, y, .34, .07, .07, .68, 'black', .008)
            mb.box(x, 0, .18, .05, 1.24, .05, 'black', 0)
        for i in range(18):
            mb.box(0, -.8 + i * .0941, .845, .006, .006, .15, 'white', 0)
        for z in (.8, .845, .92):
            mb.box(0, 0, z, .012, 1.66, .02 if z > .9 else .006, 'white', 0)
        for x, y, c in ((-1.0, .3, 'red'), (.95, -.35, 'red'), (-.9, -.45, 'black'), (1.05, .4, 'black')):
            mb.cyl(x, y, .769, .79, .085, c, 14)
            mb.box(x + .13, y, .78, .13, .035, .022, 'wood_light', .005)
        mb.ball((.4, .2, .79), .022, 'white', 10, 6)
    return asset("pingpong", fn)

def ball(colour='orange'):
    def fn(mb):
        mb.ball((0, 0, .12), .12, colour, 16, 10)
        for rz in (0, math.pi / 2):
            pts = [(.121 * math.cos(a) * math.cos(rz), .121 * math.cos(a) * math.sin(rz), .12 + .121 * math.sin(a)) for a in [i * math.pi / 8 for i in range(17)]]
            mb.tube(pts, .004, 'black', 4, caps=False)
    return asset("ball_" + colour, fn)

def hoop():
    """post at origin, board extends toward -X (players side)."""
    def fn(mb):
        mb.box(.0, 0, .12, .8, .9, .24, 'navy', .05)
        mb.box(0, 0, 1.1, .28, .28, 1.9, 'navy', .05)
        mb.tube([(0, 0, 1.9), (0, 0, 3.0), (-.3, 0, 3.4), (-1.0, 0, 3.45)], .09, 'dark', 10)
        x = -1.08
        mb.box(x, 0, 3.55, .05, 1.8, 1.1, 'board', 0)
        for z in (3.01, 4.09):
            mb.box(x, 0, z, .08, 1.86, .07, 'white', .01)
        for y in (-.9, .9):
            mb.box(x, y, 3.55, .082, .07, 1.08, 'white', .01)
        for z in (3.15, 3.6):
            mb.box(x - .032, 0, z, .012, .62, .045, 'white', 0)
        for y in (-.31, .31):
            mb.box(x - .032, y, 3.375, .012, .045, .45, 'white', 0)
        mb.box(x - .12, 0, 3.1, .22, .14, .06, 'orange', .01)
        cx = x - .45
        rim = [(cx + .24 * math.cos(a), .24 * math.sin(a), 3.1) for a in [i * math.pi / 10 for i in range(21)]]
        mb.tube(rim, .022, 'orange', 8, caps=False)
        for k in range(14):
            a = 2 * math.pi * k / 14
            for d in (-1, 1):
                a2 = a + d * 2 * math.pi * 2 / 14
                mb.tube([(cx + .23 * math.cos(a), .23 * math.sin(a), 3.09), (cx + .13 * math.cos(a2), .13 * math.sin(a2), 2.65)], .006, 'white', 4, caps=False)
    return asset("hoop", fn)

# ------------------------------------------------------------------ plants
def pot_profile(s=1.0):
    return [(.001, 0), (.24 * s, 0), (.28 * s, .05 * s), (.42 * s, .36 * s), (.43 * s, .52 * s), (.34 * s, .74 * s), (.29 * s, .78 * s), (.35 * s, .84 * s), (.35 * s, .9 * s), (.28 * s, .9 * s)]

def palm(seed=0):
    def fn(mb):
        r = random.Random(seed + 5)
        mb.lathe(0, 0, pot_profile(), 'terracotta', 20)
        mb.lathe(0, 0, [(.425, .38), (.445, .44), (.432, .52), (.405, .59)], 'sand', 20)
        for k in range(14):
            a = 2 * math.pi * k / 14
            mb.box(.445 * math.cos(a), .445 * math.sin(a), .48, .02, .08, .08, 'terracotta_light', 0, rz=a)
        mb.cyl(0, 0, .83, .87, .29, 'soil', 14)
        mb.tube([(0, 0, .85), (.02, .01, 1.25)], [.07, .05], 'trunk', 8)
        n = 13
        for i in range(n):
            a = 2 * math.pi * i / n + r.uniform(-.2, .2)
            lean = r.uniform(.25, 1.15)
            L = r.uniform(.75, 1.05)
            d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
            pts = []
            for t in [j / 9 for j in range(10)]:
                out = math.sin(lean) * L * t + .12 * t * t
                up = math.cos(lean) * L * t - .42 * t * t * math.sin(lean)
                pts.append(Vector((0, 0, 1.2)) + d * out + Vector((0, 0, up + .05 * (i % 3))))
            mb.tube(pts, [.018 * (1 - j / 11) for j in range(10)], 'palm', 4, caps=False)
            col = 'palm' if i % 2 else 'palm2'
            for j in range(1, 10):
                p = pts[j]; prev = pts[j - 1]
                tang = (p - prev).normalized()
                ll = .34 * (1 - abs(j - 4.5) / 8)
                for s in (-1, 1):
                    tip = p + side * s * ll * .75 + tang * ll * .7 - Vector((0, 0, ll * .22))
                    w = tang * .05
                    mb.add([p - w * .5, p + w * .5, tip], [(0, 1, 2)], col)
    return asset(f"palm_{seed}", fn)

def bush(seed=0):
    def fn(mb):
        r = random.Random(seed + 77)
        mb.lathe(0, 0, pot_profile(.75), 'terracotta_light', 16)
        mb.cyl(0, 0, .6, .65, .22, 'soil', 12)
        for i in range(90):
            a = r.uniform(0, 6.283); e = r.uniform(-.2, 1.4); rr = r.uniform(.12, .38)
            p = Vector((rr * math.cos(a) * math.cos(e), rr * math.sin(a) * math.cos(e), .85 + rr * math.sin(e)))
            leaf(mb, r, p, .17, .075, r.choice(['palm', 'palm2', 'leaf_olive3']))
    return asset(f"bush_{seed}", fn)

def leaf(mb, r, p, L, W, mat):
    d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .7))).normalized()
    s = d.orthogonal().normalized()
    s.rotate(Matrix.Rotation(r.uniform(0, 6.28), 3, d))
    mb.add([p - d * L / 2, p + s * W / 2, p + d * L / 2, p - s * W / 2], [(0, 1, 2, 3)], mat)

def leaf_cluster(seed):
    def fn(mb):
        r = random.Random(seed)
        for t in range(9):
            tip = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8))).normalized() * r.uniform(.45, .9)
            mb.tube([(0, 0, 0), tip * .55 + Vector((0, 0, .08)), tip], [.022, .014, .006], 'trunk', 4, caps=False)
            for j in range(13):
                p = tip * (.45 + .62 * j / 13) + Vector((r.gauss(0, .1), r.gauss(0, .1), r.gauss(0, .1)))
                leaf(mb, r, p, r.uniform(.2, .32), r.uniform(.07, .11), r.choice(['leaf_olive', 'leaf_olive', 'leaf_olive2', 'leaf_olive3']))
    return asset(f"leafcluster_{seed}", fn)

def olive_trunk(mb, base_z):
    r = random.Random(12)
    z = base_z
    def strand(pts, r0, r1, wob=.12):
        fine = []
        for i in range(len(pts) - 1):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
            for j in range(4):
                t = j / 4
                fine.append(a.lerp(b, t) + Vector((r.uniform(-wob, wob), r.uniform(-wob, wob), 0)) * (j > 0))
        fine.append(Vector(pts[-1]))
        n = len(fine)
        mb.tube(fine, [(r0 + (r1 - r0) * i / (n - 1)) * r.uniform(.88, 1.14) for i in range(n)],
                r.choice(['trunk', 'trunk', 'trunk_dark']), 9)
    for k in range(7):         # twisted strands fused into one trunk
        a = 2 * math.pi * k / 7
        strand([(1.15 * math.cos(a), 1.15 * math.sin(a), z - .1), (.55 * math.cos(a + .6), .55 * math.sin(a + .6), z + .8),
                (.5 * math.cos(a + 1.5), .5 * math.sin(a + 1.5), z + 2.4), (.5 * math.cos(a + 2.2), .5 * math.sin(a + 2.2), z + 3.6)], .46, .26, .09)
    for k in range(6):         # limbs
        a = 2 * math.pi * k / 6 + .3
        e = r.uniform(.8, 1.15)
        p0 = (.3 * math.cos(a), .3 * math.sin(a), z + 3.3)
        p1 = (1.6 * e * math.cos(a), 1.6 * e * math.sin(a), z + 4.9 + r.uniform(-.3, .5))
        p2 = (3.2 * e * math.cos(a + .25), 3.2 * e * math.sin(a + .25), z + 6.0 + r.uniform(-.4, .8))
        strand([p0, p1, p2], .32, .07, .14)
        for s in (-1, 1):
            strand([p1, (2.4 * math.cos(a + s * .6), 2.4 * math.sin(a + s * .6), z + 6.4 + r.uniform(-.5, 1.0))], .15, .04, .12)
    strand([(0, 0, z + 3.2), (.2, .2, z + 5.4), (-.2, .4, z + 7.2)], .34, .08, .14)
    for k in range(22):        # bark ridges and roots
        a = 2 * math.pi * k / 22
        tw = r.uniform(1.4, 2.0)
        pts = [(1.35 * math.cos(a), 1.35 * math.sin(a), z - .08)]
        for h, rad in ((.45, .85), (1.3, .72), (2.2, .68), (3.0, .66), (3.6, .55)):
            aa = a + tw * h / 2.4 + r.uniform(-.12, .12)
            pts.append((rad * math.cos(aa), rad * math.sin(aa), z + h))
        mb.tube(pts, [.13, .11, .085, .08, .07, .03], r.choice(['trunk_dark', 'trunk', 'trunk_dark']), 6, caps=False)

# ------------------------------------------------------------------ people
TOPS = ['blue', 'maroon', 'cream_cloth', 'mustard', 'teal', 'grey', 'red', 'navy', 'khaki', 'pink', 'white', 'green', 'purple', 'orange']
PANTS = ['denim', 'navy', 'dark', 'khaki', 'denim']

def style(i, female=None, guard=False):
    r = random.Random(1000 + i)
    if guard:
        return dict(top='navy', pants='navy', skin='skin2', hair='hair_black', head='cap', pack=None, shoe='black', female=False, key="guard")
    if female is None:
        female = r.random() < .45
    return dict(top=TOPS[i % len(TOPS)], pants=r.choice(PANTS), skin=r.choice(['skin1', 'skin1', 'skin2', 'skin3']),
                hair=r.choice(['hair_black', 'hair_brown', 'hair_black']),
                head=('hijab' if female and r.random() < .65 else ('long' if female else r.choice(['short', 'curly', 'short']))),
                hijab=r.choice(['pink', 'maroon', 'cream_cloth', 'teal', 'navy', 'grey']),
                pack=r.choice(['dark', 'bag_brown', 'navy', 'maroon', 'dark']),
                shoe=r.choice(['white', 'white', 'dark', 'bag_brown']), female=female, key=f"s{i}_{female}")

def person(pose, st):
    """pose: stand, walk, walk2, chat, sit, sit_type, sit_read. Seated: seat top at z=SEAT."""
    key = f"person_{pose}_{st['key']}_{st.get('pack')}"
    def fn(mb):
        sit = pose.startswith('sit')
        top, pants, skin, shoe = st['top'], st['pants'], st['skin'], st['shoe']
        hip_z = SEAT + .11 if sit else .92
        legs = {}
        for s in (-1, 1):
            hip = Vector((s * .1, 0, hip_z))
            if sit:
                knee = Vector((s * .14, .43, hip_z - .01)); foot = Vector((s * .15, .48, .09))
            elif pose.startswith('walk'):
                d = s if pose == 'walk' else -s
                knee = Vector((s * .1, d * .2, .5 + (.02 if d < 0 else 0))); foot = Vector((s * .1, d * .36 - (.06 if d < 0 else 0), .09 + (.07 if d < 0 else 0)))
            else:
                knee = Vector((s * .11, .02, .5)); foot = Vector((s * .12, 0, .09))
            mb.tube([hip, knee], [.095, .068], pants, 9, caps=False)
            mb.ball(knee, .068, pants, 8, 6)
            mb.tube([knee, foot], [.068, .05], pants, 9, caps=False)
            mb.box(foot.x, foot.y + .055, foot.z - .045, .12, .26, .09, shoe, .035)
        # pelvis + torso
        mb.box(0, 0, hip_z + .01, .31, .2, .18, pants, .07)
        lean = .05 if pose in ('sit_type', 'sit_read', 'walk', 'walk2') else 0
        sh_z = hip_z + .53
        def ell(z, rx, ry, y):
            return [(rx * math.cos(2 * math.pi * k / 14), y + ry * math.sin(2 * math.pi * k / 14), z) for k in range(14)]
        long_top = st['female'] and st['head'] == 'hijab' and not sit
        rings = [ell(hip_z - (.22 if long_top else -.03), .2 if long_top else .165, .14 if long_top else .11, 0),
                 ell(hip_z + .2, .15, .105, lean * .3), ell(hip_z + .42, .2, .125, lean * .8),
                 ell(sh_z + .02, .19, .11, lean), ell(sh_z + .09, .08, .065, lean)]
        verts = [p for rr in rings for p in rr]
        faces = []
        for i in range(len(rings) - 1):
            for k in range(14):
                a = i * 14 + k; b = i * 14 + (k + 1) % 14
                faces.append((a, b, b + 14, a + 14))
        mb.add(verts, faces, top, True)
        mb.add(rings[0], [tuple(range(13, -1, -1))], top)
        mb.add(rings[-1], [tuple(range(14))], top)
        # arms
        for s in (-1, 1):
            sh = Vector((s * .215, lean, sh_z - .02))
            if pose == 'sit_type':
                el = Vector((s * .27, lean + .12, hip_z + .22)); hand = Vector((s * .13, lean + .4, hip_z + .24))
            elif pose == 'sit_read':
                el = Vector((s * .27, lean + .05, hip_z + .2)); hand = Vector((s * .1, lean + .3, hip_z + .26))
            elif pose == 'sit':
                el = Vector((s * .27, lean + .03, hip_z + .22)); hand = Vector((s * .15, lean + .28, hip_z + .09))
            elif pose == 'chat' and s == 1:
                el = Vector((.29, .03, sh_z - .29)); hand = Vector((.19, .27, sh_z - .17))
            elif pose.startswith('walk'):
                d = -s if pose == 'walk' else s
                el = Vector((s * .28, d * .11, sh_z - .29)); hand = Vector((s * .29, d * .23 + .04, sh_z - .52))
            else:
                el = Vector((s * .28, -.01, sh_z - .3)); hand = Vector((s * .285, .04, sh_z - .56))
            mb.ball(sh, .075, top, 9, 6)
            mb.tube([sh, el], [.07, .052], top, 9, caps=False)
            mb.ball(el, .052, top, 8, 5)
            mb.tube([el, hand], [.05, .037], top, 9, caps=False)
            mb.ball(hand + (hand - el).normalized() * .035, .043, skin, 8, 6)
        if pose == 'sit_read':
            for s in (-1, 1):
                mb.box(s * .09, .35, hip_z + .3, .17, .02, .24, 'paper', 0, rz=-s * .15, rx=-.35)
                mb.box(s * .09, .36, hip_z + .298, .18, .012, .25, 'maroon', 0, rz=-s * .15, rx=-.35)
        # head
        hz = sh_z + .27
        hy = lean * 1.2
        mb.cyl(0, hy, sh_z + .07, sh_z + .17, .048, skin, 10)
        mb.ball((0, hy, hz), .128, skin, 16, 12, (.96, 1, 1.08))
        for s in (-1, 1):
            mb.ball((s * .045, hy + .122, hz + .012), .014, 'hair_black', 6, 4)
        mb.ball((0, hy + .128, hz - .022), .018, skin, 6, 4)
        head = st['head']
        def cap_(mat, r, back, t0, tilt, dz=0.0):
            m = Matrix.Translation((0, hy - back, hz + dz)) @ Matrix.Rotation(tilt, 4, 'X')
            sub = MB(); sub.ball((0, 0, 0), r, mat, 16, 8, (1, 1.04, 1.06), True, t0, 1.0)
            mb.add(sub.v, sub.f, mat, True, m)
        if head == 'hijab':
            h = st['hijab']
            cap_(h, .158, .028, .0, .12, .01)
            mb.ball((0, hy - .06, hz - .01), .14, h, 14, 10)
            mb.lathe(0, hy - .015, [(.21, sh_z - .09), (.17, sh_z + .04), (.11, sh_z + .15), (.105, hz - .04)], h, 16)
            cap_(h, .15, .0, .72, .35, .006)
        elif head == 'cap':
            cap_(st['hair'], .136, .012, .42, .35)
            mb.cyl(0, hy, hz + .075, hz + .17, .136, 'navy', 18, .148, False)
            mb.box(0, hy + .14, hz + .08, .19, .12, .02, 'black', .008)
            mb.box(0, hy + .14, hz + .115, .07, .01, .03, 'gold', 0)
        else:
            cap_(st['hair'], .139, .014, .45 if head != 'long' else .36, .42, .006)
            if head == 'long':
                mb.ball((0, hy - .065, hz - .09), .12, st['hair'], 14, 10, (1.12, .75, 1.55))
            if head == 'curly':
                r = random.Random(3)
                for i in range(40):
                    a = r.uniform(0, 6.28); e = r.uniform(.3, 1.5)
                    mb.ball((.13 * math.cos(a) * math.cos(e), hy - .02 + .13 * math.sin(a) * math.cos(e) - .015, hz + .01 + .135 * math.sin(e)), .038, st['hair'], 7, 5)
        if st['key'] == 'guard':
            mb.box(0, 0, hip_z + .08, .36, .24, .06, 'black', .02)
            mb.box(.08, .125, sh_z - .12, .06, .02, .07, 'gold', .006)
            for s in (-1, 1):
                mb.box(s * .15, .0, sh_z + .065, .11, .08, .025, 'dark', .006)
        if st.get('pack') and not (pose == 'sit_type'):
            p = st['pack']
            mb.box(0, lean - .2, hip_z + .34, .28, .17, .38, p, .07)
            mb.box(0, lean - .29, hip_z + .27, .2, .06, .18, p, .025)
            for s in (-1, 1):
                mb.tube([(s * .11, lean - .14, sh_z + .01), (s * .125, lean, sh_z + .09), (s * .12, lean + .115, sh_z - .05), (s * .13, lean + .1, hip_z + .24)], .018, p, 6, caps=False)
    return asset(key, fn)
