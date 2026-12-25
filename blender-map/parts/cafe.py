"""Cafe area pass: counter service, vending, carved arch panel, rugs, banquettes, seating and customers."""
import math, random, re


def build(g):
    bpy, Vector = g['bpy'], g['Vector']
    A, M, MB, asset, one, pl = g['A'], g['M'], g['MB'], g['asset'], g['one'], g['pl']
    face, arch_small, inside, bars, grid_pattern = g['face'], g['arch_small'], g['inside'], g['bars'], g['grid_pattern']
    PI = math.pi
    C = "Cafe"
    X0, X1, Y0, Y1 = -40.5, -18.0, -22.6, .2

    before = {m.name for m in bpy.data.meshes}

    # ------------------------------------------------------------ materials
    for name, col, rough in (('red', '#A8323A', .85), ('cream', '#EBDDBE', .85), ('teal', '#1F6F70', .85),
                             ('saffron', '#D4912A', .85), ('navy', '#27365C', .85), ('pink', '#C45C72', .85),
                             ('choc', '#5B3018', .55), ('crust', '#C77F2E', .55), ('sugar', '#F6EBD3', .6),
                             ('pistachio', '#8DA44A', .6), ('berry', '#B22340', .45), ('lemon', '#F0C63A', .5),
                             ('soda_red', '#E0232E', .35), ('soda_blue', '#1F6FE0', .35), ('soda_green', '#23A452', .35),
                             ('soda_orange', '#FF8A1E', .35), ('soda_yellow', '#FFD21F', .35), ('soda_white', '#F2F4F5', .35),
                             ('soda_purple', '#8A3FC0', .35)):
        M('cafe_' + name, col, rough)
    M('cafe_vend_back', '#DCEFF5', .5, emit='#CFEAF5', emit_strength=.35)

    # ------------------------------------------------------------ clear version 1 pieces we replace
    gone = ('cafe_table', 'cafe_chair', 'cafe_pastry_case', 'cafe_vending', 'cafe_carved_arch_screen', 'cafe_planter_dividers')
    plant_gone = {'cafe_plant_palm4', 'cafe_plant_palm6'}
    barista = None
    for o in list(bpy.data.objects):
        x, y = o.location.x, o.location.y
        if o.name.startswith(gone) or o.name in plant_gone:
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith('person_') and X0 < x < X1 and Y0 < y < Y1:
            if 'barista' in o.name:
                barista = o
            else:
                bpy.data.objects.remove(o, do_unlink=True)

    # ------------------------------------------------------------ floor: zellige border, star, rugs
    def flat(mb, cx, cy, w, d, top, mat):
        mb.box(cx, cy, top - .01, w, d, .02, mat, 0)

    def star(cx, cy, r, top, mat, n=8, inner=.76):
        pts = []
        for i in range(n * 2):
            a = PI * i / n
            rr = r if i % 2 == 0 else r * inner
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        return pts, top, mat

    def floor_art(mb):
        # border band round the room
        ix0, ix1, iy0, iy1 = X0 + .3, X1 - .3, Y0 + .3, Y1 - 1.3
        w = .55
        for cx, cy, sx, sy in (((ix0 + ix1) / 2, iy0 + w / 2, ix1 - ix0, w), (ix0 + w / 2, (iy0 + w + Y1 - 5.8) / 2, w, Y1 - 5.8 - iy0 - w),
                               (ix1 - w / 2, (iy0 + w + iy1) / 2, w, iy1 - iy0 - w)):
            flat(mb, cx, cy, sx, sy, .023, 'zellige')
        # band in front of the counter
        flat(mb, -34.3, -5.75, 9.0, .5, .023, 'zellige')
        # star medallion where the lanes cross
        for r, top, mat in ((2.5, .023, 'cap'), (2.2, .027, 'zellige_fine'), (1.35, .031, 'cafe_cream'),
                            (1.05, .035, 'zellige'), (.42, .039, 'cafe_saffron')):
            pts, t, m = star(-29.7, -11.9, r, top, mat)
            mb.prism_xy(pts, t - .012, t, m)
    one("cafe_floor_zellige", C, floor_art)

    def rug(mb, cx, cy, w, d, field, border, accent):
        flat(mb, cx, cy, w, d, .024, border)
        flat(mb, cx, cy, w - .24, d - .24, .028, 'cafe_cream')
        flat(mb, cx, cy, w - .44, d - .44, .032, field)
        for k in (-1, 0, 1):
            px = cx + k * (w - .9) / 3
            for r, top, mat in ((min(w, d) * .23, .036, accent), (min(w, d) * .14, .040, 'cafe_cream'), (min(w, d) * .07, .044, border)):
                pts = [(px + r, cy), (px, cy + r * 1.35), (px - r, cy), (px, cy - r * 1.35)]
                mb.prism_xy(pts, top - .012, top, mat)
        for s in (-1, 1):       # fringe
            n = int(d / .16)
            for i in range(n):
                mb.box(cx + s * (w / 2 + .09), cy - d / 2 + (i + .5) * d / n, .02, .18, .05, .006, 'cafe_cream', 0)

    def rugs(mb):
        rug(mb, -33.5, -14.5, 5.0, 3.7, 'cafe_red', 'cafe_navy', 'cafe_saffron')
        rug(mb, -25.0, -14.4, 4.4, 4.0, 'cafe_teal', 'cafe_red', 'cafe_navy')
        rug(mb, -35.6, -19.0, 3.6, 3.0, 'cafe_navy', 'cafe_saffron', 'cafe_red')
        rug(mb, -26.6, -18.8, 3.6, 3.0, 'cafe_red', 'cafe_teal', 'cafe_navy')
    one("cafe_floor_rugs", C, rugs)

    # ------------------------------------------------------------ small props
    def teapot_mesh(mb):
        mb.lathe(0, 0, [(.001, 0), (.07, 0), (.075, .025), (.05, .045), (.11, .1), (.1, .17), (.055, .21), (.07, .225),
                        (.045, .27), (.012, .3), (.022, .325), (.001, .345)], 'brass', 12)
        mb.tube([(.09, 0, .1), (.16, 0, .14), (.19, 0, .23), (.23, 0, .26)], [.022, .017, .012, .009], 'brass', 6)
        mb.tube([(-.08, 0, .18), (-.16, 0, .17), (-.17, 0, .09), (-.09, 0, .08)], .012, 'brass', 6)
    teapot = asset("cafe_teapot", teapot_mesh)

    def tray_mesh(mb):
        mb.cyl(0, 0, 0, .02, .34, 'brass', 20, smooth=False)
        mb.lathe(0, 0, [(.34, .02), (.37, .05), (.35, .05), (.32, .022)], 'gold', 20)
        for k, c in enumerate(('cafe_soda_green', 'cafe_soda_red', 'cafe_saffron', 'cafe_soda_blue', 'cafe_soda_green')):
            a = -.3 + k * .72
            x, y = .23 * math.cos(a), .23 * math.sin(a)
            mb.cyl(x, y, .02, .065, .034, c, 8)
            mb.cyl(x, y, .065, .12, .038, 'glass', 8)
    tray = asset("cafe_tray", tray_mesh)

    def tea_set(name, x, y, z, rz=0.0, s=1.0):
        pl(name + "_tray", tray, C, x, y, z, rz, s)
        pl(name + "_pot", teapot, C, x - .06 * s, y + .02, z + .021 * s, rz + 2.4, s)

    def lantern_mesh(mb):
        mb.cyl(0, 0, 0, .09, .24, 'brass', 8, smooth=False)
        mb.cyl(0, 0, .09, .68, .17, 'glow', 8, smooth=False)
        for k in range(8):
            a = PI / 4 * k
            mb.box(.19 * math.cos(a), .19 * math.sin(a), .385, .035, .045, .6, 'brass', 0, rz=a)
        for z in (.1, .39, .67):
            mb.lathe(0, 0, [(.19, z), (.225, z + .025), (.19, z + .05)], 'brass', 8, False)
        mb.lathe(0, 0, [(.26, .71), (.2, .84), (.07, .96), (.03, 1.0), (.06, 1.04), (.001, 1.09)], 'brass', 8, False)
    lantern = asset("cafe_lantern", lantern_mesh)
    for i, (x, y, s) in enumerate(((-39.6, -10.7, 1.1), (-39.6, -5.95, 1.1), (-39.7, -14.6, .95),
                                   (-18.95, -5.9, 1.15), (-18.85, -11.0, .95), (-27.5, -.75, 1.0), (-24.25, -.75, .9))):
        pl(f"cafe_lantern{i}", lantern, C, x, y, .018, i * .7, s)

    # ------------------------------------------------------------ pastry displays and counter top
    def display_mesh(mb):
        r = random.Random(11)
        mb.box(0, 0, .03, 2.2, .84, .06, 'brass', .012)
        steps = ((-.27, .09), (0.0, .24), (.27, .39))           # front (-y) low, back high: all visible from above
        for row, (y, z) in enumerate(steps):
            mb.box(0, y, z / 2 + .03, 2.12, .265, z - .03, 'cafe_sugar', .01)
            mb.box(0, y, z + .016, 2.06, .24, .012, 'wood_dark', 0)
            for i in range(9):
                x = -.9 + i * .225
                kind = (i // 2 + row * 2) % 5
                zz = z + .022
                if kind == 0:       # croissant-like
                    mb.ball((x, y, zz + .045), .095, 'cafe_crust', 8, 4, (1.05, .75, .65))
                elif kind == 1:     # tart with fruit
                    mb.cyl(x, y, zz, zz + .05, .095, 'cafe_crust', 10, .105, False)
                    mb.cyl(x, y, zz + .05, zz + .065, .075, 'cafe_berry' if i % 2 else 'cafe_lemon', 10, smooth=False)
                elif kind == 2:     # cake slices
                    mb.box(x, y, zz + .05, .17, .17, .09, 'cafe_choc', .012)
                    mb.box(x, y, zz + .11, .17, .17, .03, 'cafe_pink', .006)
                elif kind == 3:     # makroud / pistachio
                    for dx, dy in ((-.04, -.04), (.045, .0), (-.02, .055)):
                        mb.box(x + dx, y + dy, zz + .03, .08, .08, .055, 'cafe_pistachio' if dx > 0 else 'cafe_saffron', 0, rz=.78)
                else:               # sugared gazelle horns
                    for dy in (-.05, .05):
                        mb.tube([(x - .08, y + dy - .025, zz + .02), (x, y + dy + .02, zz + .045), (x + .08, y + dy - .025, zz + .02)],
                                [.018, .04, .018], 'cafe_sugar', 6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box(sx * 1.08, sy * .4, .3, .04, .04, .55, 'brass', 0)
        for sy in (-1, 1):
            mb.box(0, sy * .4, .56 if sy > 0 else .26, 2.2, .04, .04, 'brass', 0)
        mb.box(0, -.42, .15, 2.12, .008, .2, 'glass', 0)
    display = asset("cafe_display", display_mesh)
    pl("cafe_display0", display, C, -36.55, -4.68, 1.12)
    pl("cafe_display1", display, C, -34.0, -4.68, 1.12)

    def stand_mesh(mb):
        mb.cyl(0, 0, 0, .025, .12, 'brass', 12)
        mb.cyl(0, 0, .02, .2, .025, 'brass', 8)
        mb.cyl(0, 0, .2, .225, .24, 'cafe_sugar', 16, smooth=False)
        for k in range(7):
            a = 2 * PI * k / 7
            mb.ball((.155 * math.cos(a), .155 * math.sin(a), .265), .065, ('cafe_crust', 'cafe_pink', 'cafe_choc')[k % 3], 8, 4, (1, 1, .7))
        mb.ball((0, 0, .265), .075, 'cafe_lemon', 8, 4, (1, 1, .75))
    stand = asset("cafe_cakestand", stand_mesh)
    for i, (x, y, z) in enumerate(((-32.45, -4.68, 1.12), (-29.55, -3.85, 1.12), (-28.35, -1.75, 1.12))):
        pl(f"cafe_cakestand{i}", stand, C, x, y, z)

    def cups_mesh(mb):
        for i in range(4):
            for j in range(2):
                for k in range(2 + (i + j) % 2):
                    mb.cyl(i * .13 - .2, j * .14 - .07, k * .075, k * .075 + .07, .045, 'white', 8, .055)
    cups = asset("cafe_cupstack", cups_mesh)
    for i, (x, y, z) in enumerate(((-38.0, -4.7, 1.12), (-30.95, -4.45, 1.12), (-37.3, -.62, 1.0), (-33.0, -.62, 1.0), (-29.8, -.62, 1.0))):
        pl(f"cafe_cups{i}", cups, C, x, y, z, i * .2)
    tea_set("cafe_counter_tea0", -30.15, -4.3, 1.12)
    tea_set("cafe_counter_tea1", -36.3, -.6, 1.0, .5)
    tea_set("cafe_counter_tea2", -30.6, -.6, 1.0, 2.0)

    def bar_bits(mb):
        r = random.Random(21)
        for x in (-34.15, -33.75, -28.75):       # coffee grinders
            mb.box(x, -.55, 1.13, .26, .3, .26, 'cafe_red', .03)
            mb.cyl(x, -.55, 1.26, 1.5, .07, 'cafe_choc', 10, .14)
            mb.cyl(x, -.55, 1.5, 1.53, .15, 'dark', 10)
        for i in range(9):                        # sweets jars
            x = -38.2 + (i % 3) * .28 + (i // 3) * 5.3
            if x > -28.2:
                continue
            c = r.choice(['cafe_pistachio', 'cafe_saffron', 'cafe_berry', 'cafe_choc'])
            mb.cyl(x, -.3, 1.0, 1.24, .1, c, 8)
            mb.cyl(x, -.3, 1.24, 1.32, .105, 'glass', 8)
            mb.cyl(x, -.3, 1.32, 1.36, .085, 'brass', 8)
        # till on the counter
        mb.box(-31.9, -4.55, 1.19, .42, .36, .14, 'dark', .02)
        mb.box(-31.9, -4.45, 1.4, .36, .05, .24, 'dark', .012, rx=-.25)
        mb.box(-31.9, -4.42, 1.4, .3, .012, .18, 'screen', 0, rx=-.25)
    one("cafe_bar_bits", C, bar_bits)

    # extra pendant lamps between the version-1 ones
    for i, x in enumerate((-35.1, -31.4)):
        pl(f"cafe_pendant_extra{i}", A.pendant(), C, x, -2.6, 2.25)
        one(f"cafe_pendant_extra_arm{i}", C, lambda mb, x=x: mb.tube([(x, Y1 - .3, 2.8), (x, Y1 - .8, 3.6), (x, -2.6, 3.55)], .03, 'brass', 6))

    # ------------------------------------------------------------ vending machines with bold contents
    def vending_mesh(kind):
        def fn(mb):
            r = random.Random(40 + kind)
            head = ('cafe_soda_red', 'cafe_soda_blue', 'cafe_soda_green')[kind]
            mb.box(0, -.06, 1.05, 1.18, .76, 2.1, 'dark', .035)
            for s in (-1, 1):
                mb.box(s * .545, .36, 1.05, .09, .1, 2.06, 'dark', .012)
            mb.box(0, .36, 1.97, 1.0, .1, .24, head, .012)
            mb.box(0, .36, .3, 1.0, .1, .5, 'dark', .012)
            mb.box(0, .325, 1.2, 1.0, .012, 1.3, 'cafe_vend_back', 0)
            cols = (['cafe_soda_red', 'cafe_soda_white', 'cafe_soda_orange', 'cafe_soda_red'],
                    ['cafe_soda_blue', 'cafe_soda_green', 'cafe_soda_purple', 'cafe_soda_blue'],
                    ['cafe_soda_yellow', 'cafe_soda_green', 'cafe_soda_orange', 'cafe_soda_red', 'cafe_soda_purple'])[kind]
            for row, z in enumerate((.6, .93, 1.26, 1.59)):
                mb.box(0, .385, z - .018, 1.0, .12, .03, 'steel', 0)
                for i in range(5):
                    x = -.38 + i * .19
                    c = cols[(row + (i // 2 if kind == 2 else 0)) % len(cols)]
                    if kind == 2 and row % 2 == 0:
                        mb.box(x, .39, z + .12, .14, .08, .23, c, .015)
                    else:
                        mb.cyl(x, .39, z, z + .2, .062, c, 8)
                        mb.cyl(x, .39, z + .2, z + .25, .025, 'cafe_soda_white', 6)
            mb.box(-.12, .42, .28, .56, .02, .18, 'black', .006)
            mb.box(.34, .42, .34, .18, .02, .22, 'steel', .006)
            mb.box(0, .42, 1.97, .76, .012, .09, 'cafe_soda_white', 0)
        return asset(f"cafe_vend_{kind}", fn)
    for i in range(3):
        pl(f"cafe_vendor{i}", vending_mesh(i), C, -23.0 + i * 1.3, Y1 - .75, 0, PI)

    # ------------------------------------------------------------ carved wooden arch panel
    def arch_panel(mb):
        x, yb = -25.55, Y1 - .27
        mb.box(x, yb - .12, .09, 2.95, .34, .18, 'cap', .03)
        mb.box(x, yb - .03, 1.75, 2.7, .08, 3.15, 'wood_dark', .01)
        for s in (-1, 1):
            mb.box(x + s * 1.26, yb - .13, 1.75, .24, .16, 3.15, 'wood', .03)
        for z, w, h, m in ((3.38, 2.95, .16, 'wood'), (3.52, 3.1, .12, 'wood_light'), (2.98, 2.3, .08, 'brass')):
            mb.box(x, yb - .14, z, w, .22, h, m, .02)
        for i in range(8):          # merlons
            mb.box(x - 1.26 + i * .36, yb - .14, 3.68, .2, .16, .2, 'wood', .06)
        pts, _ = arch_small(x, 1.85, 2.0)
        poly = pts + [(x - .925, .3), (x + .925, .3)]
        outline = [(x - .925, .22)] if pts[0][0] < x else [(x + .925, .22)]
        outline += list(pts) + ([(x + .925, .22)] if pts[0][0] < x else [(x - .925, .22)])
        for p, q in zip(outline, outline[1:]):
            mb.tube([(p[0], yb - .19, p[1]), (q[0], yb - .19, q[1])], .08, 'wood_light', 8, caps=False)
        bars(mb, grid_pattern(1.9, 2.8, .62), 1.9, 2.8, .055, yb - .1, .07, 'wood_light',
             lambda px, pz: pz < 2.0 or inside(pts + [(x - .925, 2.0), (x + .925, 2.0)], px, pz), x, 1.65)
        for s in (-1, 1):           # carved corner rosettes above the arch
            for r, d, m in ((.2, .17, 'brass'), (.12, .2, 'wood_light'), (.05, .23, 'brass')):
                mb.tube([(x + s * .86, yb - .08, 2.72), (x + s * .86, yb - d, 2.72)], r, m, 8, False)
    one("cafe_arch_panel", C, arch_panel)

    # ------------------------------------------------------------ banquettes
    def banquette(mb, wall_x, s, y0, y1, seat_mat):
        """s: direction from wall into the room."""
        L, cy = y1 - y0, (y0 + y1) / 2
        mb.box(wall_x + s * .55, cy, .19, 1.1, L, .34, 'zellige_fine', .02)
        mb.box(wall_x + s * .56, cy, .365, 1.12, L + .02, .03, 'wood_light', 0)
        mb.box(wall_x + s * .14, cy, .78, .26, L, .9, 'wood', .03)
        mb.box(wall_x + s * .16, cy, 1.26, .34, L + .08, .08, 'cap', .02)
        n = int(L / 1.1)
        cols = ('cafe_saffron', 'cafe_teal', 'cafe_pink', 'cafe_navy', 'cafe_cream')
        for i in range(n):
            y = y0 + (i + .5) * L / n
            mb.box(wall_x + s * .71, y, .425, .78, L / n - .03, .09, seat_mat, .035)
            mb.box(wall_x + s * .39, y, .78, .24, L / n - .08, .56, seat_mat, .07)
            mb.box(wall_x + s * .55, y + (L / n) * .42, .66, .16, .36, .38, cols[(i + int(seat_mat[-1] == 'l')) % 5], .07, ry=-s * .2)
        for y in (y0 + .07, y1 - .07):
            mb.box(wall_x + s * .58, y, .58, 1.05, .16, .48, 'wood', .04)
    one("cafe_banquette_left", C, lambda mb: banquette(mb, X0 + .25, 1, -20.7, -14.95, 'cafe_red'))
    one("cafe_banquette_right", C, lambda mb: banquette(mb, X1 - .25, -1, -20.7, -11.5, 'cafe_teal'))

    # ------------------------------------------------------------ tables, chairs, customers
    table, chair = A.round_table(), A.cafe_chair()
    n = [0, 0, 0]

    # reuse the people version 1 already built (no new triangles), a different one each time where possible
    used = {}

    def person(pose):
        def pool(p):
            return sorted((m for m in bpy.data.meshes if re.match(r"person_%s_s\d" % p, m.name)
                           and (p in ('stand', 'chat') or m.name.endswith('_None'))), key=lambda m: m.name)
        opts = pool(pose) or pool('sit_type' if pose.startswith('sit') else 'stand')
        # prefer looks not yet in the room, keyed by the style id in the mesh name
        look = lambda m: re.search(r"_s(\d+)_", m.name).group(1)
        m = min(opts, key=lambda m: (used.get(look(m), 0), (int(look(m)) * 7) % 23))
        used[look(m)] = used.get(look(m), 0) + 1
        return m

    def put(pose, x, y, rz, tag="customer"):
        pl(f"person_cafe{n[2]:02d}_{tag}_{pose}", person(pose), "People", x, y, 0, rz)
        n[2] += 1

    def seat(x, y, tx, ty, who=None, ch=True):
        rz = face(tx - x, ty - y)
        if ch:
            pl(f"cafe_chair{n[1]:02d}", chair, C, x, y, 0, rz)
            n[1] += 1
        if who:
            put(who, x, y, rz)

    def rtable(x, y, angles, who={}, pot=False):
        i = n[0]; n[0] += 1
        pl(f"cafe_table{i:02d}", table, C, x, y, 0, i * 1.3)
        for k, a in enumerate(angles):
            r = math.radians(a)
            seat(x + .95 * math.cos(r), y + .95 * math.sin(r), x, y, who.get(k))
        if pot:
            c, s_ = math.cos(i * 1.3), math.sin(i * 1.3)
            pl(f"cafe_table{i:02d}_pot", teapot, C, x - .14 * c - .24 * s_, y - .14 * s_ + .24 * c, .76, i)

    # row in front of the counter lane
    rtable(-36.7, -9.7, (10, 190, 270), {0: 'sit_read'})
    rtable(-32.8, -9.7, (0, 90, 180, 270), {0: 'sit', 2: 'sit_type'}, True)
    rtable(-26.3, -9.9, (30, 150, 270), {1: 'sit', 0: 'sit_read'})
    rtable(-22.6, -10.0, (0, 180), pot=True)
    # front row
    rtable(-35.6, -19.0, (20, 110, 200, 290), {0: 'sit'}, True)
    rtable(-31.9, -19.2, (60, 180, 300), {1: 'sit_type'})
    rtable(-26.6, -18.8, (45, 135, 225, 315), {0: 'sit_type', 1: 'sit'}, True)
    rtable(-23.3, -18.0, (90, 210, 330))

    # banquette tables: sitter on the bench, a chair opposite
    for i, (y, a, b) in enumerate(((-16.4, 'sit_type', None), (-19.2, None, None))):
        pl(f"cafe_btable_l{i}", table, C, -38.5, y, 0, i * 2.1)
        seat(-39.45, y, -38.5, y, a, ch=False)
        seat(-37.55, y, -38.5, y, b)
    for i, (y, a, b) in enumerate(((-13.1, 'sit', None), (-16.1, None, None), (-19.1, None, None))):
        pl(f"cafe_btable_r{i}", table, C, -20.0, y, 0, i * 1.7 + 1)
        seat(-19.05, y, -20.0, y, a, ch=False)
        seat(-20.95, y, -20.0, y, b)

    # long shared table with six chairs
    def long_table(mb):
        mb.box(0, 0, .73, 3.3, 1.2, .06, 'wood_light', .02)
        mb.box(0, 0, .675, 3.0, .95, .06, 'wood_dark', .01)
        for x in (-1.3, 1.3):
            mb.box(x, 0, .36, .14, .7, .66, 'wood_dark', .03)
            mb.box(x, 0, .04, .3, .9, .08, 'wood_dark', .02)
        mb.box(0, 0, .762, 2.7, .34, .008, 'cafe_red', 0)
        mb.box(0, 0, .768, 2.5, .16, .006, 'cafe_saffron', 0)
        for x in (-1.05, 0.0, 1.05):
            for s in (-1, 1):
                mb.cyl(x + .2, s * .34, .76, .775, .085, 'white', 10)
                mb.cyl(x + .2, s * .34, .775, .86, .045, 'white', 10, .055)
                mb.cyl(x - .12, s * .4, .76, .775, .13, 'white', 12)
                mb.ball((x - .12, s * .4, .8), .075, 'bread', 8, 4, (1.1, .9, .55))
    one("cafe_long_table", C, long_table, (-33.5, -14.5, 0))
    tea_set("cafe_long_tea0", -34.05, -14.5, .772, 0, .85)
    tea_set("cafe_long_tea1", -32.95, -14.5, .772, 1.6, .85)
    for i, dx in enumerate((-1.05, 0.0, 1.05)):
        for s, who in ((1, ('sit', None, None)), (-1, (None, 'sit_type', None))):
            seat(-33.5 + dx, -14.5 + s * .95, -33.5 + dx, -14.5, who[i])

    # lounge group round a big brass tea table
    def tea_table(mb):
        for k in range(8):
            a = PI / 4 * k + PI / 8
            mb.box(.42 * math.cos(a), .42 * math.sin(a), .3, .34, .05, .58, 'wood', .012, rz=a + PI / 2)
            mb.box(.45 * math.cos(a), .45 * math.sin(a), .3, .18, .03, .32, 'brass', .01, rz=a + PI / 2)
        mb.cyl(0, 0, .58, .63, .72, 'brass', 24, smooth=False)
        mb.lathe(0, 0, [(.72, .6), (.76, .66), (.73, .66), (.69, .632)], 'gold', 24)
        for r, z, m in ((.5, .633, 'gold'), (.46, .635, 'brass'), (.2, .637, 'gold'), (.16, .639, 'brass')):
            mb.cyl(0, 0, .62, z, r, m, 16, smooth=False)
        for k in range(6):
            a = PI / 3 * k
            x, y = .54 * math.cos(a), .54 * math.sin(a)
            mb.cyl(x, y, .63, .69, .045, ('cafe_soda_green', 'cafe_soda_red', 'cafe_saffron')[k % 3], 8)
            mb.cyl(x, y, .69, .75, .05, 'glass', 8)
    one("cafe_tea_table", C, tea_table, (-25.0, -14.4, 0))
    pl("cafe_lounge_pot0", teapot, C, -25.15, -14.3, .63, .5, 1.25)
    pl("cafe_lounge_pot1", teapot, C, -24.82, -14.55, .63, 3.4, 1.0)
    for a, who in ((0, 'sit'), (72, None), (144, 'sit'), (216, None), (288, None)):
        r = math.radians(a + 18)
        seat(-25.0 + 1.35 * math.cos(r), -14.4 + 1.35 * math.sin(r), -25.0, -14.4, who)

    # leather poufs beside the arch panel wall and vending
    def pouf(mb):
        mb.lathe(0, 0, [(.001, 0), (.35, 0), (.42, .06), (.43, .28), (.37, .35), (.001, .37)], 'cafe_red', 8, False)
        mb.lathe(0, 0, [(.433, .15), (.445, .17), (.433, .19)], 'gold', 8, False)
        mb.cyl(0, 0, .36, .385, .24, 'cafe_saffron', 8, smooth=False)
        mb.cyl(0, 0, .37, .392, .16, 'cafe_navy', 8, smooth=False)
        mb.cyl(0, 0, .38, .399, .07, 'gold', 8, smooth=False)
    pm = asset("cafe_pouf", pouf)
    for i, (x, y) in enumerate(((-19.4, -1.3), (-20.3, -2.15), (-39.5, -9.95))):
        pl(f"cafe_pouf{i}", pm, C, x, y, .018, i)
    for o in list(bpy.data.objects):
        if o.name == 'cafe_plant_palm3':        # make room for the pouf corner
            o.location = (-19.1, -3.3, 0)

    # ------------------------------------------------------------ queue and staff
    put('stand', -34.0, -6.25, face(0, 1), "queue")
    put('chat', -35.05, -6.4, face(1, .15), "queue")
    put('stand', -36.05, -6.4, face(1, 0), "queue")
    put('stand', -37.05, -6.45, face(1, .1), "queue")
    put('chat', -30.3, -6.15, face(-.2, 1), "buyer")
    if barista:
        barista.location = (-34.0, -3.2, 0)
        second = barista.copy()
        second.name = "person_cafe_barista2"
        second.location = (-30.9, -3.0, 0)
        second.rotation_euler = (0, 0, face(.3, -1))
        g['coll']("People").objects.link(second)

    new = [m for m in bpy.data.meshes if m.name not in before and m.users]
    tris = lambda m: sum(len(p.vertices) - 2 for p in m.polygons)
    bpy.context.view_layer.update()
    inside_area = lambda o: X0 < o.matrix_world.translation.x < X1 and Y0 < o.matrix_world.translation.y < Y1
    v1 = ('cafe_wall', 'cafe_counter', 'cafe_backbar', 'cafe_espresso', 'cafe_plant', 'cafe_pendant0', 'cafe_pendant1', 'cafe_pendant2', 'cafe_pendant_arm')
    placed = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('cafe_', 'person_cafe'))
              and (not o.name.startswith(v1) or o.name.startswith(('cafe_counter_tea',)))]
    print("PART cafe new_unique_tris=%d new_meshes=%d added_instanced_tris=%d seated=%d" % (
        sum(map(tris, new)), len(new), sum(tris(o.data) for o in placed),
        sum(1 for o in bpy.data.objects if o.name.startswith('person_cafe') and 'customer' in o.name)))
