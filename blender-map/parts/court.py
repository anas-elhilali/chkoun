"""Basketball court detail: half-court markings, hoop, 3-on-3 game, spectators, courtside kit."""
import math, random

CY = -12.9                       # long axis of the half court (hoop end is +X)
BASE, HALF = 40.4, 25.0          # baseline, half-court line
SIDE = 7.7                       # half width
BASKET = BASE - 1.575
FLOOR = .046                     # top of the painted lines


def build(g):
    bpy, Vector, MB, M, obj, one, A = (g[k] for k in ('bpy', 'Vector', 'MB', 'M', 'obj', 'one', 'A'))
    asset, coll, pl, face, bench = (g[k] for k in ('asset', 'coll', 'pl', 'face', 'bench'))
    from mathutils import Matrix
    PI = math.pi
    C, P = "Court", "People"
    before = set(bpy.data.meshes)

    # ---------------------------------------------------------- clear version 1 items
    for o in list(bpy.data.objects):
        n = o.name
        if n.startswith(('court_floor_markings', 'court_hoop', 'court_ball1', 'court_ball_rack', 'court_bench')) and not n.startswith('court_bleachers'):
            bpy.data.objects.remove(o)
        elif n.startswith('person_'):
            x, y = o.location.x, o.location.y
            if 17.5 < x < 43.0 and -22.6 < y < -3.2:
                bpy.data.objects.remove(o)

    M('court_line', '#FBF8EF', .45)
    M('court_rim', '#F25A12', .35)
    M('court_pad', '#1E4FA8', .55)
    M('court_glass', '#D8F1F6', .08, alpha=.38)
    M('court_net', '#FFFFFF', .7)
    M('court_led', '#FFB02A', .4, emit='#FFA014', emit_strength=1.6)
    M('court_led_red', '#FF4A32', .4, emit='#FF3018', emit_strength=1.6)

    # ---------------------------------------------------------- floor and markings
    def surface(mb):
        def rect(ax, bx, ay, by, m, z):
            mb.add([(ax, ay, z), (bx, ay, z), (bx, by, z), (ax, by, z)], [(0, 1, 2, 3)], m)

        def line(pts, w=.12, z=FLOOR):
            P_ = [Vector(p) for p in pts]
            n = len(P_)
            verts = []
            for i, p in enumerate(P_):
                d0 = (p - P_[i - 1]).normalized() if i > 0 else (P_[1] - p).normalized()
                d1 = (P_[i + 1] - p).normalized() if i < n - 1 else d0
                n0 = Vector((-d0.y, d0.x)); n1 = Vector((-d1.y, d1.x))
                mt = (n0 + n1).normalized()
                off = mt * (w / 2) / max(.3, mt.dot(n0))
                verts += [(p.x - off.x, p.y - off.y, z), (p.x + off.x, p.y + off.y, z)]
            mb.add(verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], 'court_line')

        def arc(cx, r, a0, a1, n=48):
            return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), CY + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

        rect(23.6, 42.4, -22.1, -3.75, 'teal', .030)
        rect(HALF - .55, BASE + .5, CY - SIDE - .55, CY + SIDE + .55, 'courtwood', .036)
        key, ft = 2.45, BASE - 5.8
        rect(ft, BASE, CY - key, CY + key, 'teal', .041)
        y0, y1 = CY - SIDE, CY + SIDE
        # boundary (the left edge is the half-court line)
        line([(HALF, y0), (BASE, y0), (BASE, y1), (HALF, y1), (HALF, y0), (HALF + .06, y0)])
        # key and free throw semicircle
        line([(BASE, CY - key), (ft, CY - key), (ft, CY + key), (BASE, CY + key)])
        line(arc(ft, 1.8, 90, 270))
        for d in (1.75, 2.6, 3.45, 4.3):   # lane space marks
            for s in (-1, 1):
                line([(BASE - d, CY + s * (key + .02)), (BASE - d, CY + s * (key + .42))], .11)
        # three point line: corner straights then arc about the basket
        r3, off = 6.75, 6.62
        a = math.degrees(math.asin(off / r3))
        a0, a1 = 180 - a, 180 + a
        line([(BASE, CY + off)] + arc(BASKET, r3, a0, a1, 64) + [(BASE, CY - off)])
        # restricted area under the basket
        line([(BASE - 1.2, CY + 1.25)] + arc(BASKET, 1.25, 90, 270, 24) + [(BASE - 1.2, CY - 1.25)], .08)
    one("court_floor_markings", C, surface)

    # ---------------------------------------------------------- hoop (origin = rim centre on the floor)
    def hoop(mb):
        rot = Matrix.Rotation(math.radians(12), 4, 'Z')     # board turned slightly to the front so it reads
        bx = BASE - 1.2 - BASKET                            # front face of the board
        post = BASE + 1.05 - BASKET
        # weighted base and padded post behind the baseline
        mb.box(post + .02, 0, .2, 1.05, 1.3, .34, 'dark', .08)
        mb.box(post - .52, 0, .24, .12, 1.34, .42, 'court_pad', .05)
        for s in (-1, 1):
            mb.tube([(post + .3, s * .66, .14), (post + .3, s * .74, .14)], .14, 'black', 12)
        mb.tube([(post, 0, .3), (post, 0, 2.45)], .17, 'dark', 12)
        mb.box(post, 0, 1.28, .52, .52, 1.9, 'court_pad', .16)
        mb.box(post, 0, 1.75, .54, .54, .16, 'court_line', .05)
        for s in (-1, 1):
            mb.tube([(post, s * .1, 2.3), (post - .75, s * .1, 3.35), (bx + .2, s * .28, 3.45)], .085, 'dark', 8)
        mb.tube([(post + .05, 0, 1.95), (post - .72, 0, 3.0)], .06, 'dark', 8)

        sub = MB()
        W, z0, z1 = 1.95, 2.88, 4.08
        x = bx + .06
        sub.box(x, 0, (z0 + z1) / 2, .06, W - .1, z1 - z0 - .1, 'court_glass', 0)
        for z in (z0, z1):
            sub.box(x, 0, z, .17, W + .08, .11, 'court_line', .025)
        for s in (-1, 1):
            sub.box(x, s * W / 2, (z0 + z1) / 2, .172, .11, z1 - z0 - .08, 'court_line', .025)
        sub.box(x, 0, z0 - .09, .22, W + .12, .14, 'court_pad', .05)       # bottom padding
        for z in (3.1, 3.58):                                             # target square
            sub.box(bx - .005, 0, z, .025, .68, .07, 'court_rim', 0)
        for s in (-1, 1):
            sub.box(bx - .005, s * .31, 3.34, .027, .07, .41, 'court_rim', 0)
        sub.box(x + .09, 0, 3.4, .1, .75, .3, 'dark', .02)                # rear mount
        for f, m, sm in zip(sub.f, sub.m, sub.s):
            mb.add([sub.v[i] for i in f], [tuple(range(len(f)))], m, sm, rot)

        R, zr = .3, 3.05
        neck = rot @ Vector((bx - .03, 0, zr))
        d = neck.to_2d().normalized()
        mb.box(d.x * (R + .04), d.y * (R + .04), zr - .02, .14, .2, .07, 'court_rim', .015, rz=math.atan2(d.y, d.x))
        rim = [(R * math.cos(a), R * math.sin(a), zr) for a in [i * PI / 14 for i in range(29)]]
        mb.tube(rim, .042, 'court_rim', 8, caps=False)
        for k in range(12):
            a = 2 * PI * k / 12
            for s in (-1, 1):
                am, ae = a + s * PI / 12, a + s * PI / 6
                mb.tube([(R * math.cos(a), R * math.sin(a), zr - .02), (.22 * math.cos(am), .22 * math.sin(am), zr - .26),
                         (.17 * math.cos(ae), .17 * math.sin(ae), zr - .5)], .014, 'court_net', 4, caps=False)
        for r_, z in ((.22, zr - .26), (.17, zr - .5)):
            mb.tube([(r_ * math.cos(a), r_ * math.sin(a), z) for a in [i * PI / 8 for i in range(17)]], .012, 'court_net', 4, caps=False)
    one("court_hoop", C, hoop, (BASKET, CY, 0))

    # ---------------------------------------------------------- players
    def player(key, kit, trim, skin, hair, hips, lean, feet, knees, hands, elbows, number, curly=False):
        """local +Y forward. hips height, lean = shoulder forward offset; feet/knees/hands/elbows: (left, right)."""
        def fn(mb):
            for i, s in enumerate((-1, 1)):
                hip = Vector((s * .11, 0, hips))
                knee, foot = Vector(knees[i]), Vector(feet[i])
                mid = hip.lerp(knee, .72)
                mb.tube([hip, mid], [.108, .092], kit, 8)             # shorts
                mb.tube([mid, knee, foot], [.075, .066, .045], skin, 8, caps=False)
                mb.tube([foot.lerp(knee, .22), foot], .056, 'court_line', 8)
                mb.box(foot.x, foot.y + .06, foot.z - .035, .13, .29, .1, 'court_line' if trim != 'court_line' else 'red', .035)
                mb.box(foot.x, foot.y + .06, foot.z - .075, .14, .3, .025, 'dark', 0)
            mb.box(0, 0, hips, .33, .22, .18, kit, .07)
            sh = hips + .5
            rings = [[(rx * math.cos(2 * PI * k / 12), y + ry * math.sin(2 * PI * k / 12), z) for k in range(12)]
                     for z, rx, ry, y in ((hips + .04, .165, .115, 0), (hips + .25, .165, .11, lean * .4),
                                          (hips + .42, .215, .13, lean * .8), (sh + .03, .2, .11, lean), (sh + .09, .08, .07, lean))]
            verts = [p for rr in rings for p in rr]
            mb.add(verts, [(i * 12 + k, i * 12 + (k + 1) % 12, i * 12 + (k + 1) % 12 + 12, i * 12 + k + 12) for i in range(4) for k in range(12)], kit, True)
            mb.add(rings[-1], [tuple(range(12))], kit)
            mb.box(0, 0, hips + .09, .345, .235, .05, trim, .012)
            for yy, ry in ((lean * .7 - .128, 1), (lean * .7 + .128, -1)):   # number on back and chest
                for k in range(number):
                    mb.box((k - (number - 1) / 2) * .07, yy, hips + .33, .035, .016, .14, trim, 0)
            for i, s in enumerate((-1, 1)):
                shp = Vector((s * .225, lean, sh - .02))
                el, hand = Vector(elbows[i]), Vector(hands[i])
                mb.ball(shp, .072, skin, 8, 6)
                mb.tube([shp, el, hand], [.062, .048, .036], skin, 8, caps=False)
                mb.ball(hand + (hand - el).normalized() * .035, .048, skin, 8, 5)
            hz, hy = sh + .28, lean * 1.15
            mb.cyl(0, hy, sh + .06, sh + .18, .05, skin, 8)
            mb.ball((0, hy, hz), .128, skin, 14, 10, (.96, 1, 1.08))
            for s in (-1, 1):
                mb.ball((s * .045, hy + .122, hz + .012), .014, 'hair_black', 6, 4)
            tmp = MB(); tmp.ball((0, 0, 0), .14, hair, 14, 7, (1, 1.04, 1.06), True, .46, 1.0)
            mb.add(tmp.v, tmp.f, hair, True, Matrix.Translation((0, hy - .016, hz + .006)) @ Matrix.Rotation(.42, 4, 'X'))
            if curly:
                r = random.Random(5)
                for _ in range(16):
                    a, e = r.uniform(0, 2 * PI), r.uniform(.55, 1.45)
                    mb.ball((.13 * math.cos(a) * math.cos(e), hy - .02 + .13 * math.sin(a) * math.cos(e), hz + .14 * math.sin(e)), .045, hair, 6, 4)
        return asset("court_player_" + key, fn)

    def place(name, mesh, x, y, tx, ty, z=FLOOR):
        return obj("court_" + name, mesh, P, (x, y, z), face(tx - x, ty - y))

    ball_xy = (31.3, -10.0)
    # 1: ball handler, crouched, ball under the right hand
    a1 = player("handler", 'court_line', 'navy', 'skin2', 'hair_black', .82, .2,
                feet=((-.22, -.22, .11), (.2, .3, .09)), knees=((-.19, .02, .47), (.19, .3, .5)),
                hands=((-.3, .42, 1.02), (.34, .34, .9)), elbows=((-.37, .2, 1.05), (.36, .16, 1.04)), number=2)
    o = place("player_handler", a1, *ball_xy, 36.0, -11.6)
    ball_local = Vector((.36, .42, .53))
    ball_world = Matrix.Rotation(o.rotation_euler.z, 4, 'Z') @ ball_local + o.location
    obj("court_game_ball", A.ball(), C, ball_world, scale=1.35)

    # 2: his defender, wide low stance, arms spread
    d1 = player("guard", 'navy', 'court_line', 'skin1', 'hair_brown', .76, .14,
                feet=((-.42, .04, .09), (.42, -.04, .09)), knees=((-.33, .2, .46), (.33, .16, .46)),
                hands=((-.72, .34, 1.0), (.7, .36, 1.38)), elbows=((-.48, .18, 1.02), (.48, .2, 1.2)), number=1)
    place("player_guard", d1, 32.75, -10.65, *ball_xy)

    # 3: big man posting up, calling for the ball
    a2 = player("post", 'court_line', 'navy', 'skin3', 'hair_black', .9, .06,
                feet=((-.3, 0, .09), (.3, .04, .09)), knees=((-.24, .08, .52), (.24, .1, .52)),
                hands=((-.42, .34, 1.45), (.3, .2, 2.16)), elbows=((-.42, .12, 1.17), (.4, .14, 1.77)), number=1, curly=True)
    place("player_post", a2, 36.6, -15.3, *ball_xy)

    # 4: post defender, one arm up in the passing lane
    d2 = player("post_guard", 'navy', 'court_line', 'skin2', 'hair_black', .86, .1,
                feet=((-.3, -.05, .09), (.28, .12, .09)), knees=((-.25, .08, .5), (.24, .18, .5)),
                hands=((-.34, .26, 2.02), (.55, .3, 1.02)), elbows=((-.42, .16, 1.62), (.44, .1, 1.08)), number=2)
    place("player_post_guard", d2, 37.55, -14.55, 34.8, -13.0)

    # 5: cutter running to the wing
    a3 = player("cutter", 'court_line', 'navy', 'skin1', 'hair_brown', .9, .17,
                feet=((-.11, .46, .1), (.11, -.45, .3)), knees=((-.11, .34, .52), (.11, -.18, .5)),
                hands=((-.3, -.16, 1.12), (.28, .46, 1.34)), elbows=((-.33, -.1, 1.32), (.34, .17, 1.12)), number=2, curly=True)
    place("player_cutter", a3, 31.6, -17.5, 35.5, -18.3)

    # 6: defender chasing the cutter
    d3 = player("chaser", 'navy', 'court_line', 'skin3', 'hair_black', .88, .15,
                feet=((-.11, -.42, .28), (.11, .42, .1)), knees=((-.11, -.15, .5), (.11, .33, .5)),
                hands=((-.3, .45, 1.36), (.32, -.12, 1.1)), elbows=((-.35, .18, 1.14), (.34, -.09, 1.3)), number=1)
    place("player_chaser", d3, 30.2, -16.7, 32.5, -17.6)

    # ---------------------------------------------------------- spectators on the bleachers
    def fan(i, pose, female):
        st = dict(A.style(i, female)); st['pack'] = None
        return A.person(pose, st)
    kinds = [fan(3, 'sit', False), fan(4, 'sit', True), fan(7, 'sit_type', False), fan(12, 'sit_type', True),
             fan(9, 'sit', False), fan(17, 'sit', True)]
    kinds.append(player("cheer", 'court_rim', 'court_line', 'skin2', 'hair_black', .58, .03,
                        feet=((-.16, .48, .09), (.16, .48, .09)), knees=((-.15, .43, .57), (.15, .43, .57)),
                        hands=((-.45, .12, 1.72), (.45, .12, 1.72)), elbows=((-.42, .06, 1.34), (.42, .06, 1.34)), number=0, curly=True))
    seats = [  # (tier, y, mesh, look-at y)
        (0, -20.2, 0, -16), (0, -19.4, 1, -17), (0, -15.9, 6, -13), (0, -12.9, 4, -11),
        (1, -17.5, 2, -14), (1, -16.7, 5, -15), (1, -13.6, 1, -12),
        (2, -20.6, 4, -15), (2, -15.2, 6, -12), (2, -14.4, 3, -16), (2, -12.6, 2, -13)]
    for n, (tier, y, k, ly) in enumerate(seats):
        x = 23.2 - 1.25 * tier - .39
        obj(f"court_fan{n:02d}", kinds[k], P, (x, y, .42 * tier + .018), face(9.0, (ly - y) * .5))

    # ---------------------------------------------------------- scoreboard on the tiled back wall
    def scoreboard(mb):
        y = -3.62
        mb.box(0, y, 2.2, 4.2, .16, 1.34, 'wood_dark', .05)
        mb.box(0, y - .09, 2.2, 3.96, .04, 1.12, 'black', .01)
        seg = dict(a=(0, 1), b=(.5, .5), c=(.5, -.5), d=(0, -1), e=(-.5, -.5), f=(-.5, .5), g=(0, 0))
        codes = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '6': 'afgedc', '7': 'abc', '8': 'abcdefg'}

        def digit(ch, x, z, w, h, mat):
            for s in codes[ch]:
                u, v = seg[s]
                if s in 'adg':
                    mb.box(x + u * w, y - .118, z + v * h / 2, w * .86, .016, h * .11, mat, 0)
                else:
                    mb.box(x + u * w, y - .118, z + v * h / 2, w * .19, .016, h * .42, mat, 0)
        for i, ch in enumerate('24'):
            digit(ch, -1.55 + i * .4, 2.06, .26, .56, 'court_led')
        for i, ch in enumerate('18'):
            digit(ch, 1.15 + i * .4, 2.06, .26, .56, 'court_led')
        for i, ch in enumerate('0736'):
            digit(ch, -.42 + i * .24 + (.08 if i > 1 else 0), 2.38, .14, .32, 'court_led_red')
        for dz in (-.07, .07):
            mb.box(.06, y - .118, 2.38 + dz, .045, .016, .045, 'court_led_red', 0)
        for x, m in ((-1.35, 'court_line'), (1.35, 'court_pad')):     # team name bars
            mb.box(x, y - .115, 2.6, .85, .016, .1, m, 0)
        for k in range(3):          # team fouls
            for s in (-1, 1):
                mb.box(s * (.2 + k * .17), y - .115, 1.82, .09, .016, .09, 'court_led', 0)
    one("court_scoreboard", C, scoreboard, (32.6, 0, 0))

    # ---------------------------------------------------------- courtside kit
    bench("court_bench_home", 28.3, -4.0, 0, 3.6, C)
    bench("court_bench_away", 37.0, -4.0, 0, 3.6, C)

    def table(mb):
        mb.box(0, 0, .76, 2.2, .7, .06, 'wood_light', .02)
        mb.box(0, -.31, .4, 2.16, .05, .66, 'court_pad', .012)
        mb.box(0, -.34, .45, 1.6, .012, .12, 'court_line', 0)
        for s in (-1, 1):
            mb.box(s * 1.02, .02, .37, .07, .6, .72, 'dark', .012)
        mb.box(-.45, .05, .9, .45, .2, .22, 'dark', .02)
        mb.box(-.45, -.055, .91, .36, .012, .13, 'court_led_red', 0)
        mb.box(.35, .05, .796, .42, .3, .012, 'paper', 0, rz=.15)
        mb.cyl(.85, .05, .79, .87, .09, 'court_rim', 12)
    one("court_score_table", C, table, (32.6, -4.1, 0))

    def bottle_mesh(c):
        def fn(mb):
            mb.lathe(0, 0, [(.001, 0), (.055, 0), (.058, .03), (.058, .2), (.03, .25), (.027, .28)], c, 8)
            mb.cyl(0, 0, .28, .32, .032, 'court_line', 8)
        return asset("court_bottle_" + c, fn)
    bottles = [(29.3, -3.98, .48), (29.62, -4.06, .48), (26.2, -4.25, .03), (27.1, -4.45, .03), (35.6, -3.98, .48),
               (38.2, -4.4, .03), (38.45, -4.25, .03), (23.45, -13.0, .02), (33.45, -4.05, .79)]
    for i, (x, y, z) in enumerate(bottles):
        obj(f"court_bottle{i}", bottle_mesh(['court_pad', 'red', 'teal_light'][i % 3]), C, (x, y, z))

    def bag_mesh(c):
        def fn(mb):
            mb.box(0, 0, .2, .72, .36, .34, c, .13)
            mb.box(0, -.185, .17, .42, .03, .17, 'dark', .012)
            mb.box(0, 0, .375, .56, .04, .02, 'court_line', 0)
            for s in (-1, 1):
                mb.tube([(-.16, s * .07, .34), (-.1, s * .05, .48), (.1, s * .05, .48), (.16, s * .07, .34)], .018, 'dark', 6)
        return asset("court_bag_" + c, fn)
    for i, (x, y, c, rz) in enumerate(((25.75, -4.05, 'court_pad', .2), (30.75, -4.0, 'maroon', -.3),
                                       (39.5, -4.15, 'dark', .15), (21.3, -4.3, 'maroon', .1), (22.2, -4.5, 'court_pad', -.5))):
        obj(f"court_bag{i}", bag_mesh(c), C, (x, y, .02), rz)

    def towel(mb):
        mb.box(0, 0, .497, .42, .5, .022, 'court_line', .008)
        mb.box(0, -.265, .38, .42, .022, .25, 'court_line', .006)
    one("court_towel", C, towel, (27.3, -4.02, 0))

    def rack(mb):
        for s in (-1, 1):
            for t in (-1, 1):
                mb.tube([(s * .82, t * .2, 0), (s * .82, t * .17, 1.02)], .028, 'steel', 6)
            for z in (.45, .93):
                mb.tube([(s * .82, -.19, z), (s * .82, .19, z)], .022, 'steel', 6)
        for z in (.45, .93):
            for t in (-1, 1):
                mb.tube([(-.82, t * .13, z), (.82, t * .13, z)], .022, 'steel', 6)
    one("court_ball_rack", C, rack, (23.3, -4.15, 0))
    for i, z in enumerate((.43, .91)):
        for k in range(4 - i):
            obj(f"court_rack_ball{i}{k}", A.ball(), C, (23.3 - .54 + k * .36 + i * .1, -4.15, z), k * .8, 1.35)

    def cooler(mb):
        mb.box(0, 0, .34, .7, .6, .66, 'wood', .03)
        mb.cyl(0, 0, .67, 1.2, .24, 'court_pad', 16)
        mb.cyl(0, 0, 1.2, 1.28, .26, 'court_line', 16)
        mb.box(0, -.27, .8, .07, .1, .07, 'court_line', .012)
    one("court_water_cooler", C, cooler, (19.9, -4.3, 0))

    # two friends chatting courtside by the door (clear of the doorway)
    obj("court_fan_stand_a", A.person('chat', dict(A.style(21, False), pack=None)), P, (21.0, -11.0, .02), face(1, .15))
    obj("court_fan_stand_b", A.person('stand', dict(A.style(26, True))), P, (22.1, -10.6, .02), face(-.4, -1))


    # ---------------------------------------------------------- report
    bpy.context.view_layer.update()
    new = [m for m in bpy.data.meshes if m not in before and m.users]
    tris = lambda m: sum(len(p.vertices) - 2 for p in m.polygons)
    inst = sum(tris(o.data) for o in bpy.data.objects if o.type == 'MESH' and o.data in new)
    print("PART court new_unique_tris=%d instanced_tris=%d new_meshes=%d" % (sum(map(tris, new)), inst, len(new)))
