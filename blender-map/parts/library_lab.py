"""Area pass: science lab (middle left) and library (back left)."""
import math, random

P = "library_lab_"
PI = math.pi


def build(g):
    MB, M, obj, one, asset, A = (g[k] for k in ('MB', 'M', 'obj', 'one', 'asset', 'A'))
    bpy, Vector, face = g['bpy'], g['Vector'], g['face']

    for n, c, r in (('grey_cab', '#B9B6AE', .6), ('rug_red', '#8E3B34', .9), ('rug_teal', '#1F6E6C', .9),
                    ('rug_sand', '#E3CFA4', .9), ('bone', '#EDE6D2', .6), ('chrome', '#8F969E', .3),
                    ('coat', '#F7F7F4', .7), ('liq_blue', '#1F8FD6', .25), ('liq_green', '#35B06A', .25),
                    ('liq_orange', '#F08A24', .25), ('liq_pink', '#D9467A', .25), ('liq_purple', '#7A4FC0', .25),
                    ('clear', '#CDEAF2', .08), ('ocean', '#2F86B8', .4)):
        M(P + n, c, r, alpha=.5 if n == 'clear' else 1.0)
    LIQ = [P + 'liq_' + c for c in ('blue', 'green', 'orange', 'pink', 'purple', 'blue')]
    CLEAR = P + 'clear'

    def find(name):
        return bpy.data.objects.get(name)

    def drop(name):
        o = find(name)
        if o:
            bpy.data.objects.remove(o)

    def put(name, key, fn, coll, x, y, z=0.0, rz=0.0, s=None):
        return obj(P + name, asset(P + key, fn), coll, (x, y, z), rz, s)

    def swap(name, key, fn):
        o = find(name)
        if o:
            o.data = asset(P + key, fn)
        return o

    # ================================================================ glassware
    def flask(mb, x, y, z, liq, k=1.0):
        mb.lathe(x, y, [(.001, z), (.13 * k, z), (.13 * k, z + .03 * k), (.04 * k, z + .19 * k), (.04 * k, z + .29 * k),
                        (.055 * k, z + .31 * k)], CLEAR, 8)
        mb.lathe(x, y, [(.001, z + .006), (.118 * k, z + .008), (.07 * k, z + .11 * k), (.001, z + .11 * k)], liq, 8)

    def beaker(mb, x, y, z, liq, k=1.0):
        mb.cyl(x, y, z, z + .09 * k, .075 * k, liq, 8)
        mb.cyl(x, y, z + .09 * k, z + .17 * k, .08 * k, CLEAR, 8)

    def bottle(mb, x, y, z, liq, k=1.0):
        mb.cyl(x, y, z, z + .2 * k, .065 * k, liq, 8)
        mb.cyl(x, y, z + .2 * k, z + .27 * k, .03 * k, CLEAR, 8)
        mb.cyl(x, y, z + .27 * k, z + .3 * k, .038 * k, 'white', 8)

    def tube_rack(mb, x, y, z):
        mb.box(x, y, z + .02, .52, .17, .04, 'wood_light', .008)
        for s in (-1, 1):
            mb.box(x + s * .24, y, z + .09, .03, .15, .14, 'wood_light', .005)
        mb.box(x, y - .06, z + .17, .52, .03, .025, 'wood_light', .004)
        for i in range(5):
            xx = x - .18 + i * .09
            mb.cyl(xx, y, z + .05, z + .17, .028, LIQ[i % 5], 8)
            mb.cyl(xx, y, z + .17, z + .27, .03, CLEAR, 8)

    # ================================================================ back wall cabinets
    def base_cab(mb, w, body='teal'):
        mb.box(0, 0, .46, w, .75, .84, body, .02)
        mb.box(0, 0, .91, w + .04, .82, .07, 'white', .015)
        n = max(2, int(w / .65))
        for i in range(n):
            x = -w / 2 + (i + .5) * w / n
            mb.box(x, .38, .34, w / n - .07, .025, .5, body, .012)
            mb.box(x, .38, .72, w / n - .07, .025, .18, body, .012)
            mb.box(x, .4, .73, .2, .025, .03, 'steel', .004)
            mb.box(x + w / n * .3 * (1 if i % 2 == 0 else -1), .4, .44, .025, .03, .18, 'steel', .004)

    def rack(w, seed):
        def fn(mb):
            r = random.Random(seed)
            base_cab(mb, w)
            for x in (-w / 2 + .06, 0, w / 2 - .06):
                mb.box(x, -.32, 1.33, .05, .08, .78, P + 'chrome', .006)
            mb.box(0, -.32, 1.74, w - .06, .3, .045, 'white', .008)
            mb.box(0, -.3, 1.36, w - .1, .26, .03, 'white', .005)
            for z, y in ((.945, -.13), (1.375, -.28), (1.763, -.3)):
                x = -w / 2 + .22
                i = r.randrange(6)
                while x < w / 2 - .18:
                    f = r.choice((flask, flask, beaker, bottle))
                    f(mb, x, y, z, LIQ[i % 6], r.uniform(.85, 1.1))
                    x += r.uniform(.27, .33)
                    i += 1
            tube_rack(mb, w * .22, .2, .945)
        return fn

    def sink(w, body='teal', kit=0):
        def fn(mb):
            base_cab(mb, w, body)
            mb.box(-.1, .05, .952, 1.2, .56, .016, P + 'chrome', .006)
            mb.box(-.1, .05, .962, 1.04, .42, .008, 'dark', .003)
            mb.box(-.1, .05, .968, .9, .3, .004, P + 'chrome', 0)
            mb.cyl(-.1, .05, .97, .975, .045, 'black', 10)
            mb.tube([(-.1, -.3, .94), (-.1, -.3, 1.42), (-.1, -.24, 1.53), (-.1, -.12, 1.56), (-.1, -.02, 1.5), (-.1, 0, 1.36)],
                    .036, 'dark', 8)
            for s in (-1, 1):
                mb.cyl(-.1 + s * .24, -.28, .94, 1.06, .035, 'dark', 8)
                mb.box(-.1 + s * .24, -.28, 1.07, .14, .035, .03, 'red' if s < 0 else 'blue', .008)
            x = w / 2 - .3
            bottle(mb, x, -.12, .945, LIQ[kit], 1.15)
            flask(mb, x - .2, .18, .945, LIQ[(kit + 2) % 5], .9)
            # drying board with upturned glassware
            mb.box(-w / 2 + .38, -.02, .96, .52, .5, .03, 'wood_light', .008)
            for i in range(3):
                for j in range(2):
                    mb.cyl(-w / 2 + .22 + i * .16, -.14 + j * .22, .975, 1.1 + .03 * i, .055, CLEAR, 8, .04)
        return fn

    def prep(w):
        def fn(mb):
            base_cab(mb, w, P + 'grey_cab')
            # balance with glass draught shield
            mb.box(-.55, .02, .985, .44, .46, .08, 'white', .025)
            mb.cyl(-.55, -.02, 1.02, 1.045, .14, P + 'chrome', 16)
            mb.box(-.55, .26, 1.0, .2, .02, .06, 'screen', 0)
            for sx in (-1, 1):
                mb.box(-.55 + sx * .19, -.15, 1.17, .02, .02, .3, P + 'chrome', 0)
            mb.box(-.55, -.02, 1.33, .42, .3, .015, CLEAR, 0)
            # centrifuge, lid and dial
            mb.cyl(.12, -.05, .945, 1.19, .24, 'white', 20, .22)
            mb.cyl(.12, -.05, 1.19, 1.24, .19, P + 'liq_blue', 20, .14)
            mb.cyl(.12, -.05, 1.24, 1.27, .05, 'dark', 10)
            mb.box(.12, .18, 1.06, .17, .03, .09, 'dark', .006)
            # hot plate with flask
            mb.box(.7, .02, .98, .38, .38, .07, 'dark', .015)
            mb.cyl(.7, .02, 1.015, 1.025, .15, P + 'chrome', 14)
            flask(mb, .7, .02, 1.025, P + 'liq_orange', 1.1)
        return fn

    def fridge(mb):
        mb.box(0, 0, 1.17, 1.5, .8, 2.34, 'teal', .045)
        mb.box(0, 0, 2.37, 1.54, .84, .08, P + 'chrome', .02)
        mb.box(0, .405, 1.2, 1.4, .012, 2.12, 'teal_dark', 0)
        for s in (-1, 1):
            for z, h in ((.6, .9), (1.68, 1.18)):
                mb.box(s * .36, .42, z, .68, .035, h, 'teal', .014)
                mb.box(s * .075, .46, z + (.22 if z < 1 else -.3), .045, .05, .42, 'white', .012)
            mb.box(s * .36, .443, 1.82, .46, .008, .66, P + 'clear', 0)
            for z in (1.55, 1.85):
                mb.box(s * .36, .441, z - .02, .46, .006, .025, 'white', 0)
                for i in range(3):
                    mb.box(s * .36 - .14 + i * .14, .442, z + .08, .08, .004, .16, LIQ[(i + s) % 5], 0)
        mb.box(0, .43, 2.24, .5, .02, .1, 'dark', .004)
        mb.box(-.1, .442, 2.24, .16, .004, .05, 'screen', 0)

    for name, key, fn in (("lab_glass1", "rack_a", rack(2.8, 3)), ("lab_glass2", "rack_a", rack(2.8, 3)),
                          ("lab_sink1", "sink_a", sink(2.8, 'teal', 0)), ("lab_sink2", "sink_b", sink(2.8, 'teal', 2)),
                          ("lab_plain", "prep", prep(2.2)), ("lab_fridge", "fridge", fridge),
                          ("lab_side_cabinet_L", "rack_a", rack(2.8, 3))):
        swap(name, key, fn)
    swap("lab_side_cabinet_R", "prep_side", prep(3.0))
    swap("lab_side_cabinet_R2", "sink_side", sink(2.0, 'teal', 1))

    # ================================================================ posters
    def posters(mb):
        r = random.Random(6)
        yw = 11.72

        def frame(x, w, m):
            mb.box(x, yw, 1.82, w, .06, 1.0, 'wood', .012)
            mb.box(x, yw - .035, 1.82, w - .1, .02, .9, m, 0)

        def mark(x, z, sx, sz, m, rot=0.0):
            mb.box(x, yw - .05, z, sx, .006, sz, m, 0, ry=rot)
        # chalkboard with formulas
        frame(-35.0, 2.3, 'chalk')
        for row in range(4):
            x = -36.0
            while x < -34.7:
                w = r.uniform(.07, .2)
                mark(x + w / 2, 2.13 - row * .19, w, .035, 'chalkline')
                x += w + .06
        for k in range(6):   # benzene ring
            a = PI / 3 * k
            mark(-34.3 + .24 * math.cos(a + PI / 6), 1.82 + .24 * math.sin(a + PI / 6), .03, .25, 'chalkline', -(a + PI / 6))
        # periodic table
        frame(-31.9, 2.5, 'white')
        cols = [P + 'liq_pink', P + 'liq_orange', 'yellow', P + 'liq_green', 'teal_light', P + 'liq_blue', P + 'liq_purple']
        for i in range(18):
            top = 0 if i in (0, 17) else (1 if i in (1, 12, 13, 14, 15, 16) else 3)
            for j in range(top, 6):
                c = cols[0 if i == 0 else 1 if i == 1 else 2 if i < 12 else 3 + (i + j) % 4]
                mark(-31.9 - 1.08 + i * .127, 2.17 - j * .128, .11, .11, c)
        # DNA
        frame(-28.9, 1.5, 'navy')
        for i in range(17):
            x = -29.5 + i * .075
            a = i * .55
            for s, m in ((1, 'white'), (-1, P + 'liq_orange')):
                mark(x, 1.82 + s * .27 * math.sin(a), .07, .07, m)
            if i % 2:
                mark(x, 1.82, .025, abs(.5 * math.sin(a)), 'teal_light')
    drop("lab_wall_posters")
    one(P + "posters", "Lab", posters)

    # ================================================================ island benches
    def micro(mb):
        mb.box(0, .02, .03, .28, .42, .06, 'white', .02)
        mb.box(0, .02, .075, .22, .32, .03, 'black', .008)
        mb.tube([(0, .15, .07), (0, .2, .22), (0, .18, .36), (0, .08, .46), (0, 0, .46)], .055, 'white', 10)
        mb.box(0, -.02, .23, .27, .25, .035, 'black', .008)
        mb.box(0, -.03, .252, .09, .05, .006, 'clear' if False else CLEAR, 0)
        mb.cyl(0, -.01, .39, .46, .075, 'black', 12)
        for dx, dy in ((-.04, -.02), (.04, -.02), (0, .03)):
            mb.cyl(dx, dy - .01, .29, .39, .022, P + 'chrome', 8)
        mb.tube([(0, .01, .45), (0, -.02, .55)], .06, 'white', 10)
        mb.tube([(0, -.02, .54), (0, -.17, .68)], .042, 'white', 10)
        mb.tube([(0, -.15, .66), (0, -.22, .73)], .05, 'black', 10)
        for s in (-1, 1):
            mb.tube([(s * .03, .17, .2), (s * .14, .17, .2)], .05, 'black', 10)

    def slides(mb):
        mb.box(0, 0, .012, .42, .26, .024, 'wood_light', .006)
        for i in range(4):
            mb.box(-.14 + i * .095, 0, .027, .065, .19, .008, CLEAR, 0)
            mb.cyl(-.14 + i * .095, 0, .03, .034, .022, LIQ[i % 5], 8)

    def notes(mb):
        mb.box(0, 0, .006, .34, .44, .012, 'paper', 0)
        for i in range(6):
            mb.box(-.02, .15 - i * .055, .014, .26 - .05 * (i % 3 == 2), .014, .002, 'dark', 0)
        mb.tube([(.21, -.13, .02), (.24, .12, .02)], .012, 'blue', 6)

    def chem(mb):
        # retort stand holding a burette over a flask
        mb.box(0, .1, .02, .34, .34, .04, 'dark', .01)
        mb.tube([(0, .2, .03), (0, .2, .86)], .018, P + 'chrome', 8)
        mb.box(0, .1, .66, .05, .22, .03, 'dark', .005)
        mb.cyl(0, 0, .42, .84, .028, CLEAR, 10)
        mb.cyl(0, 0, .43, .68, .022, P + 'liq_blue', 10)
        mb.tube([(-.05, 0, .42), (.06, 0, .42)], .012, 'red', 6)
        mb.cyl(0, 0, .34, .42, .01, P + 'chrome', 6)
        flask(mb, 0, 0, .042, P + 'liq_pink', 1.05)

    def burner(mb):
        mb.cyl(0, 0, 0, .04, .11, 'dark', 14)
        mb.cyl(0, 0, .04, .2, .03, P + 'chrome', 8)
        mb.lathe(0, 0, [(.001, .2), (.035, .23), (.018, .29), (.001, .33)], P + 'liq_blue', 8)
        mb.lathe(0, 0, [(.001, .21), (.018, .235), (.001, .28)], 'glow', 8)
        mb.tube([(0, 0, .06), (.14, .04, .02), (.24, .18, .015)], .016, 'orange', 6)
        beaker(mb, .22, -.12, 0, P + 'liq_green', 1.1)
        beaker(mb, -.2, -.06, 0, P + 'liq_orange', .9)

    def racks(mb):
        tube_rack(mb, 0, 0, 0)
        flask(mb, -.16, .25, 0, P + 'liq_purple', 1.0)
        flask(mb, .16, .24, 0, P + 'liq_green', 1.2)

    def scope_screen(mb):
        A_ = g['A']
        mb.box(0, -.05, .012, .46, .3, .022, 'grey', .006)
        mb.box(0, .14, .17, .46, .02, .31, 'dark', .006, rx=-.22)
        mb.box(0, .125, .172, .41, .008, .26, 'screen', 0, rx=-.22)
        for i, (x, z, rad) in enumerate(((-.09, .19, .045), (.06, .14, .06), (.1, .23, .028))):
            mb.ball((x, .113 + (z - .17) * .22, z), rad, LIQ[i + 1], 10, 6, (1, .1, 1))

    drop("lab_glassware0")
    drop("lab_glassware1")
    for k in (0, 1):
        for i in range(5):
            drop(f"lab_microscope{k}{i}")
    TOP = .96
    BEN = [7.7, 4.5]

    def station(name, fn, x, k, dy=0.0, rz=0.0, s=1.2):
        put(f"bench{k}_{name}_{x:.1f}", name, fn, "Lab", x, BEN[k] + dy, TOP, rz, s)

    # back bench (students on its far side, facing the camera)
    station('micro', micro, -35.6, 0, -.02, PI + .65, 1.2)
    station('slides', slides, -34.85, 0, .1, .2)
    station('notes', notes, -36.2, 0, .05, -.15)
    station('chem', chem, -33.5, 0, 0, 0)
    station('racks', racks, -32.4, 0, -.1)
    station('micro', micro, -31.0, 0, -.05, PI / 2 - .2, 1.2)
    station('notes', notes, -30.35, 0, .12, .2)
    station('burner', burner, -29.0, 0, -.05)
    station('micro', micro, -27.6, 0, 0, PI - .65, 1.2)
    station('slides', slides, -28.25, 0, -.28, -.3)
    # front bench (students on the near side)
    station('burner', burner, -36.0, 1, .1, .4)
    station('micro', micro, -34.4, 1, .05, .7, 1.2)
    station('notes', notes, -33.75, 1, -.25, -.25)
    station('slides', slides, -33.4, 1, .25, .1)
    station('screen', scope_screen, -32.2, 1, .08, 0)
    station('micro', micro, -31.35, 1, .1, -PI / 2 + .3, 1.2)
    station('chem', chem, -29.9, 1, .05)
    station('notes', notes, -29.2, 1, -.3, .3)
    station('racks', racks, -28.0, 1, -.05)
    station('micro', micro, -27.0, 1, 0, -.7, 1.2)

    # stools: keep the near side of each bench, slightly untidy; clear of the standing students
    stool = find("lab_stool00").data if find("lab_stool00") else A.stool()
    for k in (0, 1):
        for i in range(5):
            drop(f"lab_stool{k}{i}")
    for i, (x, y) in enumerate(((-35.4, 6.55), (-33.1, 6.7), (-31.3, 6.5), (-28.7, 6.6), (-27.3, 6.75),
                                (-35.4, 3.3), (-32.9, 3.4), (-30.9, 3.25), (-28.9, 3.3), (-27.9, 3.45))):
        obj(f"{P}stool{i}", stool, "Lab", (x, y, 0))

    # ================================================================ lab floor pieces
    def hood(mb):   # fume cupboard, front +Y
        mb.box(0, 0, .46, 2.0, .85, .9, 'teal', .02)
        for s in (-1, 1):
            mb.box(s * .46, .44, .46, .86, .025, .74, 'teal', .012)
            mb.box(s * .08, .46, .6, .03, .03, .2, 'steel', .004)
            mb.box(s * .95, .0, 1.53, .03, .72, 1.18, CLEAR, 0)
            for yy in (-.39, .39):
                mb.box(s * .94, yy, 1.53, .1, .08, 1.24, 'white', .012)
        mb.box(0, 0, .94, 2.02, .87, .06, 'dark', .012)
        mb.box(0, -.39, 1.53, 1.76, .07, 1.18, 'grey_light', 0)
        mb.box(0, 0, 2.2, 2.0, .85, .18, 'teal', .025)
        mb.box(0, .405, 1.95, 1.76, .02, .3, CLEAR, 0)
        mb.box(0, .42, 1.8, 1.8, .045, .05, P + 'chrome', .006)
        mb.cyl(0, -.15, 2.29, 2.6, .17, P + 'chrome', 14)
        flask(mb, -.5, 0, .97, P + 'liq_green', 1.3)
        beaker(mb, -.1, .12, .97, P + 'liq_purple', 1.3)
        flask(mb, .3, -.05, .97, P + 'liq_orange', 1.0)
        bottle(mb, .65, -.1, .97, P + 'liq_blue', 1.2)

    def skeleton(mb):
        b = P + 'bone'
        mb.cyl(0, 0, 0, .06, .3, 'dark', 20)
        mb.tube([(0, -.1, .05), (0, -.1, 1.72)], .016, P + 'chrome', 8)
        for s in (-1, 1):
            mb.tube([(s * .09, 0, .9), (s * .11, .01, .5)], .032, b, 8)
            mb.tube([(s * .11, .01, .5), (s * .12, 0, .12)], .025, b, 8)
            mb.ball((s * .11, .01, .5), .042, b, 8, 6)
            mb.box(s * .12, .06, .085, .08, .18, .045, b, .015)
            mb.tube([(s * .2, 0, 1.45), (s * .27, 0, 1.14)], .026, b, 8)
            mb.tube([(s * .27, 0, 1.14), (s * .3, .05, .84)], .02, b, 8)
            mb.ball((s * .3, .055, .79), .042, b, 8, 6, (.8, .6, 1.3))
            mb.ball((s * .085, 0, .93), .085, b, 10, 8, (1.05, .65, .9))
        mb.tube([(0, -.04, .95), (0, -.05, 1.5)], .028, b, 8)
        for i in range(6):
            z = 1.14 + i * .062
            rx = .15 - .012 * abs(i - 3)
            pts = [(rx * math.sin(a), .01 - .1 * math.cos(a), z - .035 * (1 - math.cos(a)) / 2)
                   for a in [-2.75 + 5.5 * j / 12 for j in range(13)]]
            mb.tube(pts, .012, b, 5, caps=False)
        mb.tube([(-.21, 0, 1.48), (0, .03, 1.5), (.21, 0, 1.48)], .02, b, 8)
        mb.ball((0, 0, 1.68), .12, b, 16, 12, (.95, 1, 1.05))
        mb.box(0, .045, 1.57, .12, .1, .07, b, .025)
        for s in (-1, 1):
            mb.ball((s * .043, .105, 1.685), .03, 'black', 8, 6)

    def cart(mb):   # demonstration trolley with a molecule model and globe-like atom
        for z in (.3, .82):
            mb.box(0, 0, z, 1.1, .65, .04, 'white', .01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.tube([(sx * .52, sy * .29, .08), (sx * .52, sy * .29, .9)], .022, P + 'chrome', 8)
                mb.ball((sx * .52, sy * .29, .055), .055, 'dark', 8, 6)
        c = Vector((-.22, 0, 1.12))
        for i, d in enumerate(((.24, 0, .1), (-.22, .1, .12), (0, -.2, .14), (.02, .12, .28), (0, 0, -.22))):
            p = c + Vector(d)
            mb.tube([c, p], .022, P + 'chrome', 6)
            mb.ball(p, .075, LIQ[i % 5], 10, 8)
        mb.ball(c, .11, 'dark', 12, 8)
        flask(mb, .32, .08, .84, P + 'liq_blue', 1.2)
        for i in range(3):
            mb.box(.2, -.1, .345 + i * .06, .5, .36, .055, ('maroon', 'navy', 'green')[i], .008)

    drop("lab_plant_palm0")
    put("hood", "hood", hood, "Lab", -39.3, 9.3, 0, face(1, 0))
    put("skeleton", "skeleton", skeleton, "Lab", -37.75, 9.55, 0, face(.45, -1), 1.05)
    put("cart", "cart", cart, "Lab", -25.6, 3.0, 0, PI / 2 + .12)
    g['pl'](P + "lab_plant_a", A.palm(1), "Lab", -26.0, 9.9, 0, 1.0, .85)

    # ================================================================ lab students
    def coat_tail(mb):
        n = 16
        rings = [(1.02, .175, .122), (.86, .205, .15), (.6, .23, .168)]
        V = []
        for z, rx, ry in rings:
            for i in range(n + 1):
                a = PI / 2 + .2 + (2 * PI - .4) * i / n     # open at the front
                V.append((rx * math.cos(a), ry * math.sin(a), z))
        F = []
        for j in range(len(rings) - 1):
            for i in range(n):
                a = j * (n + 1) + i
                F.append((a, a + 1, a + n + 2, a + n + 1))
        mb.add(V, F, P + 'coat', True)
        # collar, lapels, pocket and pen
        for s in (-1, 1):
            mb.box(s * .045, .158, 1.37, .03, .012, .17, 'teal', 0, ry=s * .4)
        mb.box(.09, .14, 1.25, .07, .012, .012, 'blue', 0)

    # remove the old student without a coat
    for o in list(bpy.data.collections['People'].objects):
        if o.type == 'MESH' and o.location.x < -23.5 and .2 < o.location.y < 12:
            bpy.data.objects.remove(o)
    who = []
    for k, (skin, hair, head, female, hj) in enumerate((
            ('skin1', 'hair_black', 'short', False, 'teal'),
            ('skin2', 'hair_brown', 'hijab', True, 'pink'),
            ('skin3', 'hair_black', 'short', False, 'navy'))):
        who.append(dict(top=P + 'coat', pants=('denim', 'dark', 'khaki')[k], skin=skin, hair=hair, head=head, hijab=hj,
                        pack=None, shoe=('dark', 'white', 'bag_brown')[k], female=False, key=f"libcoat{k}"))

    def coated(i, k, pose, x, y, dx, dy):
        me = A.person(pose, who[k])
        rz = face(dx, dy)
        obj(f"{P}student{i}", me, "People", (x, y, 0), rz)
        put(f"coat{i}", "coat_tail", coat_tail, "People", x, y, 0, rz)

    coated(0, 1, 'chat', -35.45, 8.66, -.1, -1)      # at the left microscope
    coated(1, 0, 'stand', -33.1, 8.66, -.35, -1)     # titrating
    coated(2, 2, 'chat', -28.85, 8.66, .1, -1)       # at the burner
    coated(3, 2, 'chat', -34.45, 3.6, .05, 1)        # at a microscope, near side
    coated(4, 1, 'stand', -30.0, 3.62, .1, 1)        # at the titration stand
    coated(5, 0, 'stand', -35.1, 10.5, 0, 1)         # washing up at the sink
    coated(6, 0, 'chat', -26.0, 6.9, -1, -.35)       # demonstrator by the benches

    # ================================================================ library
    def rug(name, x, y, sx, sy, main, border, rz=0.0):
        def fn(mb):
            mb.box(0, 0, .022, sx, sy, .012, P + border, 0)
            mb.box(0, 0, .029, sx - .24, sy - .24, .004, P + main, 0)
            mb.box(0, 0, .0325, sx - .5, sy - .5, .003, P + border, 0)
            mb.box(0, 0, .035, sx - .6, sy - .6, .002, P + main, 0)
            n = int(max(sx, sy) / .9)
            for i in range(n):
                t = -max(sx, sy) / 2 + (i + .5) * max(sx, sy) / n
                px, py = (t, 0) if sx > sy else (0, t)
                mb.box(px, py, .037, .3, .3, .002, P + 'rug_sand', 0, rz=PI / 4)
        one("floor_" + P + name, "Floor", fn, (x, y, 0), rz)

    rug("rug_reading", -38.0, 25.1, 2.7, 4.4, 'rug_teal', 'rug_sand')
    rug("rug_aisle", -29.4, 24.55, 14.2, 1.0, 'rug_red', 'rug_sand')
    rug("rug_left", -37.9, 19.6, 1.3, 4.6, 'rug_red', 'rug_sand')
    rug("rug_right", -21.35, 19.4, 1.3, 5.4, 'rug_red', 'rug_sand')
    rug("rug_front_mid", -29.6, 15.0, 4.3, 3.3, 'rug_teal', 'rug_sand')

    def armchair(col):
        def fn(mb):   # front +Y, seat top .47
            for sx in (-1, 1):
                for sy in (-1, 1):
                    mb.cyl(sx * .32, sy * .28, 0, .18, .035, 'wood_dark', 8)
                mb.box(sx * .39, 0, .47, .16, .74, .34, col, .06)
            mb.box(0, .03, .3, .66, .7, .2, col, .04)
            mb.box(0, .06, .43, .6, .6, .08, col, .035)
            mb.box(0, -.34, .66, .94, .18, .66, col, .08, rx=.12)
        return fn

    def low_table(mb):
        mb.cyl(0, 0, .42, .47, .45, 'wood_light', 24, smooth=False)
        mb.cyl(0, 0, 0, .42, .07, 'wood_dark', 10)
        mb.cyl(0, 0, 0, .05, .26, 'wood_dark', 18)
        for i, c in enumerate(('navy', 'red', 'green')):
            mb.box(-.14, .08, .49 + i * .045, .28, .21, .042, c, .006, rz=i * .25)
        mb.box(.16, -.08, .478, .34, .25, .012, 'paper', 0, rz=-.4)
        mb.cyl(.2, .18, .47, .56, .045, 'teal', 10)

    def floor_lamp(mb):
        mb.cyl(0, 0, 0, .05, .24, 'brass', 18)
        mb.tube([(0, 0, .04), (0, 0, 1.55)], .022, 'brass', 8)
        mb.lathe(0, 0, [(.32, 1.45), (.19, 1.75), (.03, 1.77)], 'lamp_green', 18)
        mb.lathe(0, 0, [(.001, 1.46), (.29, 1.46)], 'glow', 18)

    put("armchair_a", "armchair_teal", armchair('teal'), "Library", -38.2, 26.35, 0, face(.15, -1))
    put("armchair_b", "armchair_must", armchair('mustard'), "Library", -38.2, 23.85, 0, face(.15, 1))
    put("low_table", "low_table", low_table, "Library", -37.75, 25.1)
    put("floor_lamp", "floor_lamp", floor_lamp, "Library", -39.05, 24.85)

    def desk(mb):   # librarian counter, patrons at local +Y
        mb.box(0, .36, .55, 2.3, .14, 1.1, 'wood', .025)
        for i in range(3):
            mb.box(-.72 + i * .72, .435, .55, .6, .02, .82, 'wood_light', .01)
        mb.box(0, .38, 1.13, 2.45, .34, .06, 'wood_light', .018)
        mb.box(0, -.02, .74, 2.2, .66, .06, 'wood_light', .012)
        for s in (-1, 1):
            mb.box(s * 1.1, .0, .55, .1, .72, 1.1, 'wood', .02)
        # monitor facing the librarian, keyboard, stamped books
        mb.box(-.45, .12, 1.03, .62, .05, .4, 'dark', .01)
        mb.box(-.45, .09, 1.03, .55, .008, .33, 'screen', 0)
        mb.box(-.45, .14, .82, .08, .07, .12, 'dark', .008)
        mb.box(-.45, -.17, .782, .46, .17, .022, 'grey_light', .005)
        for i, c in enumerate(('red', 'blue', 'teal', 'mustard', 'green')):
            mb.box(.55 + .02 * (i % 2), -.05, .8 + i * .055, .34, .25, .052, c, .006, rz=(i % 3 - 1) * .12)
        mb.cyl(.1, .38, 1.16, 1.19, .09, 'brass', 14)
        mb.ball((.1, .38, 1.19), .07, 'brass', 12, 6, (1, 1, .7), t0=.5)
        g['A'].banker_lamp(mb, .8, .38, 1.16)

    put("desk", "desk", desk, "Library", -21.55, 26.75, 0, face(-1, 0))
    obj(P + "desk_chair", A.wood_chair(), "Library", (-20.75, 26.95, 0), face(-1, 0))

    def trolley(mb):
        for sx in (-1, 1):
            mb.box(sx * .5, 0, .62, .05, .46, 1.0, 'wood_dark', .01)
            for sy in (-1, 1):
                mb.ball((sx * .46, sy * .18, .07), .07, 'dark', 10, 6, (1, .7, 1))
        r = random.Random(31)
        for z in (.22, .62):
            mb.box(0, 0, z, 1.0, .46, .04, 'wood', .006)
            x = -.45
            while x < .4:
                t = r.uniform(.05, .09); h = r.uniform(.22, .33)
                mb.box(x + t / 2, 0, z + .02 + h / 2, t * .9, .3, h, r.choice(['red', 'blue', 'green', 'teal', 'yellow', 'maroon', 'purple']), 0,
                       ry=.18 if r.random() < .12 else 0)
                x += t + .004
        mb.box(0, 0, 1.02, 1.0, .46, .04, 'wood', .006)
        for i in range(5):
            mb.box(-.25 + .03 * (i % 2), 0, 1.07 + i * .055, .34, .25, .052, ('navy', 'orange', 'green', 'red', 'teal')[i], .006, rz=(i % 3 - 1) * .2)
        mb.box(.25, 0, 1.055, .3, .24, .03, 'maroon', .004, rz=.2)

    put("trolley", "trolley", trolley, "Library", -21.55, 17.9, 0, PI / 2 - .25)

    def globe(mb):
        mb.cyl(0, 0, 0, .04, .2, 'brass', 16)
        mb.cyl(0, 0, .04, .14, .03, 'brass', 8)
        mb.ball((0, 0, .36), .24, P + 'ocean', 18, 12)
        r = random.Random(9)
        for i in range(11):
            a, e = r.uniform(0, 6.28), r.uniform(-.7, .9)
            d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
            mb.ball(Vector((0, 0, .36)) + d * .2, r.uniform(.06, .1), 'moss', 8, 6)
        mb.tube([(.28 * math.sin(a), 0, .36 - .28 * math.cos(a)) for a in [i * PI / 10 for i in range(11)]], .014, 'brass', 6)

    def stacks(mb):
        for x, y, n, o in ((0, 0, 4, 0), (.38, .1, 2, 3)):
            for i in range(n):
                mb.box(x, y, .028 + i * .056, .32, .24, .052, ('teal', 'mustard', 'maroon', 'navy', 'green', 'red')[(i + o) % 6], .006, rz=(i % 3 - 1) * .18)

    def spread(mb):   # large open atlas and loose notes
        for s in (-1, 1):
            mb.box(s * .2, 0, .02, .39, .5, .02, 'paper', .004, ry=s * .06)
            for i in range(5):
                mb.box(s * .2, .17 - i * .085, .032 - .004, .3, .018, .012, 'grey' if i else 'teal', 0, ry=s * .06)
        mb.box(.62, -.08, .004, .24, .32, .008, 'paper', 0, rz=.35)
        mb.tube([(.55, -.22, .015), (.72, -.02, .015)], .011, 'red', 6)

    def backpack(mb):
        mb.box(0, 0, .22, .34, .22, .44, 'maroon', .09)
        mb.box(0, .12, .15, .25, .07, .2, 'dark', .03)
        mb.tube([(-.07, -.02, .42), (0, -.02, .5), (.07, -.02, .42)], .018, 'dark', 6)

    TT = .78
    put("globe_back", "globe", globe, "Library", -30.55, 26.65, TT)
    put("stacks_back", "stacks", stacks, "Library", -34.0, 26.8, TT, .3)
    put("stacks_back2", "stacks", stacks, "Library", -23.45, 26.75, TT, -.4)
    put("spread_front", "spread", spread, "Library", -23.5, 14.95, TT + .005)
    put("stacks_front", "stacks", stacks, "Library", -24.7, 15.3, TT, .5)
    put("stacks_front2", "stacks", stacks, "Library", -28.45, 14.6, TT, -.3)
    put("pack_a", "backpack", backpack, "Library", -37.0, 14.0, 0, .5)
    put("pack_b", "backpack", backpack, "Library", -22.0, 15.9, 0, -.8)
    put("pack_c", "backpack", backpack, "Library", -26.0, 27.3, 0, 1.2)

    lap = find("library_laptop1")
    if lap:
        lap.location = (-30.4, 14.67, .78)
    lap = find("library_laptop2")
    if lap:
        lap.location = (-34.8, 15.35, .78)
        lap.rotation_euler.z = PI
    lap = A.laptop()
    obj(P + "laptop_desk", lap, "Library", (-35.9, 26.25, TT), 0)

    # more readers and browsers: instance student meshes that already exist
    def meshes(pose):
        seen = []
        for o in sorted(bpy.data.objects, key=lambda o: o.name):
            n = o.name
            if n.startswith("person_") and n.endswith("_student_" + pose) and o.data not in seen:
                seen.append(o.data)
        return seen

    pools = {p: meshes(p) for p in ('sit', 'sit_read', 'sit_type', 'stand', 'chat', 'walk')}
    used = {p: 1 for p in pools}

    def reader(i, pose, x, y, dx, dy, z=0.0):
        pool = pools[pose] or pools['stand']
        me = pool[used[pose] % len(pool)]
        used[pose] += 1
        obj(f"{P}reader{i:02d}_{pose}", me, "People", (x, y, z), face(dx, dy))

    reader(0, 'sit_type', -34.8, 15.95, 0, -1)
    reader(1, 'sit_read', -36.4, 14.05, 0, 1)
    reader(2, 'sit_read', -24.4, 15.95, 0, -1)
    reader(3, 'sit_type', -22.8, 14.05, 0, 1)
    reader(4, 'sit_read', -35.9, 25.65, 0, 1)
    reader(5, 'sit_type', -30.5, 27.55, 0, -1)
    reader(6, 'sit_read', -29.1, 25.65, 0, 1)
    reader(7, 'sit_read', -38.2, 26.31, .15, -1)          # armchair
    reader(8, 'sit_read', -38.2, 23.89, .15, 1)
    reader(9, 'sit_type', -20.77, 26.95, -1, 0)            # librarian
    reader(10, 'stand', -22.45, 26.55, 1, .15)              # borrower at the counter
    reader(11, 'chat', -31.55, 21.4, -1, .05)             # browsers reaching for shelves
    reader(12, 'chat', -28.2, 19.3, -1, .1)
    reader(13, 'chat', -24.8, 22.5, -1, 0)
    reader(14, 'chat', -38.85, 20.2, -1, 0)
    reader(15, 'stand', -21.35, 19.0, -.15, -1)           # pushing the returns trolley
    reader(16, 'walk', -33.0, 24.55, 1, 0)

    mine = [m for m in bpy.data.meshes if m.users and (m.name.startswith(P) or m.name.startswith('person_') and '_libcoat' in m.name)]
    tris = lambda m: sum(len(p.vertices) - 2 for p in m.polygons)
    inst = sum(tris(o.data) for o in bpy.data.objects if o.type == 'MESH' and o.data in mine)
    reused = sum(tris(o.data) for o in bpy.data.objects if o.name.startswith(P + 'reader'))
    print("PART_STATS library_lab new_unique_tris", sum(map(tris, mine)), "new_instanced_tris", inst, "reused_reader_tris", reused)
