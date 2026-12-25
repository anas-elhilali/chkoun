"""Plaza, front portal area and ring corridors: paths, furniture, people, fuller olive tree."""
import math, random


def build(g):
    bpy, Vector, MB, obj, one, asset, A, face = (g[k] for k in ('bpy', 'Vector', 'MB', 'obj', 'one', 'asset', 'A', 'face'))
    PI = math.pi
    TX, TY = g['TREE']
    r = random.Random(71)
    before = set(bpy.data.objects.keys())
    meshes_before = set(bpy.data.meshes.keys())
    D = bpy.data.objects

    def tris(o):
        return sum(len(p.vertices) - 2 for p in o.data.polygons)

    # ------------------------------------------------------------ olive tree: broad rounded crown
    old = [o for o in D if o.name.startswith('olive_foliage_')]
    removed = sum(tris(o) for o in old)
    for o in old:
        D.remove(o)
    clusters = [A.leaf_cluster(i) for i in range(5)]
    lobes = [((0, 0, 8.4), 3.0, 46)]
    for i in range(8):
        a = 2 * PI * i / 8 + .2
        lobes.append(((4.3 * math.cos(a), 4.3 * math.sin(a), 7.2 + (.45 if i % 2 else -.15)), 1.95, 18))
    for i in range(5):
        a = 2 * PI * i / 5 + .7
        lobes.append(((2.4 * math.cos(a), 2.4 * math.sin(a), 9.7 + (.3 if i % 2 else 0)), 1.85, 15))
    lobes.append(((.2, .1, 10.9), 1.5, 9))
    n = 0
    for c, rad, count in lobes:
        for k in range(count):
            v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * rad * r.uniform(.55, 1.0)
            p = Vector(c) + Vector((v.x, v.y, v.z * .72))
            p = Vector((p.x * 1.12, p.y * 1.12, p.z + .9))
            o = obj(f"plaza_olive_foliage_{n:03d}", r.choice(clusters), "Plaza", (TX + p.x, TY + p.y, p.z), 0, r.uniform(1.05, 1.42))
            o.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6.28))
            n += 1
    D['olive_trunk'].scale = (1.18, 1.18, 1.12)

    # gnarls: knots on the bole, twisting ribs and surface roots
    def gnarls(mb):
        rr = random.Random(5)
        for i in range(34):
            a = rr.uniform(0, 6.28); h = rr.uniform(.9, 3.9)
            rad = 1.22 - .2 * h if h < 2 else .82
            mb.ball((rad * math.cos(a), rad * math.sin(a), h), rr.uniform(.13, .27), rr.choice(['trunk', 'trunk_dark', 'trunk']),
                    7, 5, (1, 1, rr.uniform(.9, 1.6)))
        for i in range(7):
            a = 2 * PI * i / 7 + .25
            pts = [(rad * math.cos(a + tw), rad * math.sin(a + tw), h) for rad, tw, h in
                   ((2.2, -.35, .8), (1.55, .0, 1.0), (1.05, .25, 1.6), (.9, .85, 2.5), (.82, 1.5, 3.3), (.74, 2.0, 4.1))]
            mb.tube(pts, [.05, .2, .19, .14, .13, .1], 'trunk' if i % 2 else 'trunk_dark', 6, caps=False)
    one("plaza_olive_gnarls", "Plaza", gnarls, (TX, TY, 0))

    # ------------------------------------------------------------ inlaid zellige paths / borders
    def strip(mb, x0, x1, y0, y1):
        """border running along the longer side; three side-by-side boxes, no overlap."""
        along_y = (y1 - y0) > (x1 - x0)
        w = (x1 - x0) if along_y else (y1 - y0)
        e = .11
        for lo, hi, top, mat in ((0, e, .012, 'teal_dark'), (e, w - e, .009, 'zellige_fine'), (w - e, w, .012, 'teal_dark')):
            if along_y:
                mb.box(x0 + (lo + hi) / 2, (y0 + y1) / 2, top / 2, hi - lo, y1 - y0, top, mat, 0)
            else:
                mb.box((x0 + x1) / 2, y0 + (lo + hi) / 2, top / 2, x1 - x0, hi - lo, top, mat, 0)

    def paths(mb):
        for cx, y0, y1 in ((-.8, -32.9, -12.8), (-.4, 11.7, 20.2)):
            for s in (-1, 1):
                strip(mb, cx + s * 3.1 - .35, cx + s * 3.1 + .35, y0, y1)
            y = y0 + 1.4
            while y < y1 - .8:          # small stars down the middle
                for rad, z, mat, rot in ((.55, .006, 'teal', 0), (.55, .008, 'teal', PI / 4), (.26, .011, 'sand', PI / 8)):
                    mb.prism_xy([(cx + rad * math.cos(rot + PI / 2 * k), y + rad * math.sin(rot + PI / 2 * k)) for k in range(4)], 0, z, mat)
                y += 2.6
        # front border, joining the entrance path
        strip(mb, -39.0, -4.25, -27.3, -26.65)
        strip(mb, 2.65, 39.0, -27.3, -26.65)
    one("plaza_inlay_paths", "Plaza", paths)

    # ------------------------------------------------------------ lanterns and planters
    def lantern(mb):
        mb.cyl(0, 0, 0, .12, .28, 'cap', 8, smooth=False)
        mb.cyl(0, 0, .12, .26, .18, 'zellige', 8, smooth=False)
        mb.cyl(0, 0, .26, 1.75, .045, 'dark', 8)
        mb.cyl(0, 0, 1.73, 1.83, .2, 'brass', 8, smooth=False)
        mb.cyl(0, 0, 1.83, 2.28, .15, 'glow', 8, .21, False)
        for k in range(8):
            a = 2 * PI * k / 8
            mb.tube([(.165 * math.cos(a), .165 * math.sin(a), 1.82), (.225 * math.cos(a), .225 * math.sin(a), 2.29)], .016, 'dark', 4, caps=False)
        mb.lathe(0, 0, [(.27, 2.28), (.25, 2.36), (.11, 2.52), (.03, 2.66), (.001, 2.68)], 'brass', 8, False)
        mb.ball((0, 0, 2.74), .055, 'brass', 8, 5)
    lm = asset("plaza_lantern", lantern)

    def planter(mb):
        rr = random.Random(3)
        mb.box(0, 0, .28, 2.6, .9, .56, 'zellige_fine', .03)
        mb.box(0, 0, .6, 2.76, 1.06, .09, 'cap', .03)
        mb.box(0, 0, .04, 2.72, 1.02, .08, 'cap', .02)
        mb.box(0, 0, .66, 2.4, .72, .03, 'soil', 0)
        for i in range(95):
            p = Vector((rr.uniform(-1.15, 1.15), rr.uniform(-.34, .34), rr.uniform(.72, 1.0)))
            A.leaf(mb, rr, p, .3, .14, rr.choice(['palm', 'palm2', 'leaf_olive3']))
        for i in range(26):
            mb.ball((rr.uniform(-1.1, 1.1), rr.uniform(-.3, .3), rr.uniform(.92, 1.08)), .055, rr.choice(['terracotta_light', 'yellow', 'white', 'pink']), 6, 3)
    pm = asset("plaza_planter", planter)

    for i, (x, y) in enumerate([(s * 4.7 - .8, y) for s in (-1, 1) for y in (-30.5, -23.0, -15.5)] +
                               [(-5.6, 14.0), (4.8, 14.0), (-5.6, 17.0), (4.8, 17.0),
                                (-44.0, 11.0), (-44.0, -16.0), (44.0, 22.0), (-22.0, 34.0), (26.0, 34.0)]):
        obj(f"plaza_lantern_{i:02d}", lm, "Plaza", (x, y, 0))
    for i, (x, y, rz) in enumerate([(-21.0, -28.5, 0), (19.4, -28.5, 0), (-13.5, -18.6, 0), (12.3, -18.6, 0),
                                    (-12.8, 16.6, 0), (12.0, 16.6, 0), (-43.75, -28.0, PI / 2), (43.75, 18.0, PI / 2),
                                    (-9.0, -30.4, 0), (7.4, -30.4, 0)]):
        obj(f"plaza_planter_{i:02d}", pm, "Plaza", (x, y, 0), rz)

    # ------------------------------------------------------------ benches, palms, noticeboards
    bm = D['plaza_bench'].data
    benches = [(-25.5, -30.4, 0), (-16.0, -30.4, 0), (15.0, -30.4, 0), (24.5, -30.4, 0), (36.0, -30.4, 0), (-36.5, -30.4, 0),
               (-29.0, -23.6, 0), (27.5, -23.6, 0), (-13.5, -20.2, 0), (12.3, -20.2, 0),
               (-44.0, 0.0, PI / 2), (-44.0, 22.0, PI / 2), (44.0, 2.0, PI / 2),
               (-32.0, 34.05, 0), (-20.0, 30.3, 0), (27.0, 34.05, 0), (22.0, 29.2, 0)]
    for i, (x, y, rz) in enumerate(benches):
        obj(f"plaza_bench_{i:02d}", bm, "Plaza", (x, y, 0), rz)

    palms = [(-31.6, -23.8), (-38.5, -23.8), (20.0, -23.8), (40.5, -23.8),
             (-20.5, -30.4), (-31.2, -30.4), (19.5, -30.4), (30.2, -30.4), (-7.4, -23.0), (5.8, -23.0),
             (-16.2, -13.0), (15.6, -13.2), (-43.7, 14.5), (-43.7, -20.5), (43.7, 25.5),
             (-35.5, 33.7), (-8.0, 33.7), (8.0, 33.7)]
    for i, (x, y) in enumerate(palms):
        obj(f"plaza_palm_{i:02d}", A.palm(i % 3), "Plaza", (x, y, 0), r.uniform(0, 6.28), r.uniform(1.4, 1.65))

    nm = D['plaza_noticeboard'].data
    for i, (x, y, rz) in enumerate([(-34.5, -23.45, 0), (36.5, -23.45, 0), (-43.85, -11.0, PI / 2), (-16.0, 34.0, 0)]):
        obj(f"plaza_board_{i}", nm, "Plaza", (x, y, 0), rz)

    # ------------------------------------------------------------ people: a few low-poly styles, instanced
    def low_poly_students():
        """same body builder as assets.person, with fewer segments and no chamfers, so meshes stay closed."""
        saved = MB.ball, MB.tube, MB.box

        def ball(self, c, rad, mat, seg=12, rings=8, *a, **kw):
            saved[0](self, c, rad, mat, max(5, int(seg * .6)), max(4, int(rings * .6)), *a, **kw)

        def tube(self, pts, radii, mat, seg=10, *a, **kw):
            saved[1](self, pts, radii, mat, max(4, int(seg * .65)), *a, **kw)

        def box(self, x, y, z, sx, sy, sz, mat, b=0.02, *a, **kw):
            saved[2](self, x, y, z, sx, sy, sz, mat, 0 if max(sx, sy, sz) < .3 else b, *a, **kw)

        MB.ball, MB.tube, MB.box = ball, tube, box
        out = {}
        try:
            for pose, looks in (('walk', ((2, False), (7, True), (11, False))), ('walk2', ((4, True), (9, False))),
                                ('chat', ((13, False),)), ('stand', ((15, True), (8, False))), ('sit', ((3, True),))):
                for i, female in looks:
                    st = dict(A.style(i, female))
                    st['key'] = f"plaza{i}"
                    out.setdefault(pose, []).append(A.person(pose, st))
        finally:
            MB.ball, MB.tube, MB.box = saved
        return out

    pool = low_poly_students()
    used = {}

    def take(pose):
        k = used.get(pose, 0)
        used[pose] = k + 1
        return pool[pose][k % len(pool[pose])]

    count = [0]

    def put(pose, x, y, dx, dy, z=0.0):
        i = count[0]; count[0] += 1
        obj(f"plaza_person_{i:02d}_{pose}", take(pose), "People", (x, y, z), face(dx, dy), r.uniform(.96, 1.04) if z == 0 else 1.0)

    def pair(x, y, dx, dy):
        """two walking side by side."""
        d = Vector((dx, dy, 0)).normalized()
        s = Vector((-d.y, d.x, 0)) * .42
        put('walk', x + s.x, y + s.y, d.x, d.y)
        put('walk2', x - s.x + d.x * .15, y - s.y + d.y * .15, d.x, d.y)

    def chat(x, y, n, a0):
        for k in range(n):
            a = a0 + 2 * PI * k / n
            put('chat' if k == 0 else 'stand', x + .72 * math.cos(a), y + .72 * math.sin(a), -math.cos(a), -math.sin(a))

    # front area
    pair(-1.6, -27.0, 0, 1)
    chat(-12.0, -27.0, 3, .5)
    pair(-27.0, -28.0, 1, .1)
    chat(-35.0, -27.5, 2, .2)
    pair(11.0, -29.5, -1, .25)
    chat(24.0, -27.0, 3, 1.6)
    pair(36.0, -28.0, -1, -.15)
    # plaza
    pair(8.5, -15.5, -.6, 1)
    chat(-12.8, -8.0, 2, 1.0)
    pair(13.2, -1.5, .1, 1)
    chat(9.0, 15.0, 2, -.4)
    # corridors
    pair(-42.4, -19.0, 0, 1)
    chat(-42.6, 26.5, 2, 1.57)
    pair(42.6, 14.0, 0, -1)
    pair(-16.0, 31.8, 1, -.05)
    pair(29.0, 31.6, -1, 0)
    # seated on benches, facing away from the wall behind
    for x, y, dx, dy in ((-16.6, -30.4, 0, 1), (-15.3, -30.4, 0, 1), (27.0, -23.6, 0, -1), (-44.0, .5, 1, 0)):
        put('sit', x, y, dx, dy, z=.01)

    # guards: keep the existing two, moved where the high camera can see them
    guards = sorted((o for o in D if '_guard_' in o.name), key=lambda o: o.location.y)
    guards[0].location = (33.0, -29.5, 0)
    guards[0].rotation_euler.z = face(-1, .2)
    guards[-1].location = (-27.0, 32.6, 0)
    guards[-1].rotation_euler.z = face(1, 0)

    new = [o for o in D if o.name not in before and o.type == 'MESH']
    uniq = {o.data.name: tris(o) for o in new if o.data.name not in meshes_before}
    by = {}
    for o in new:
        k = "person" if "person" in o.name else o.name.rsplit("_", 1)[0]
        v = by.setdefault(k, [0, 0]); v[0] += 1; v[1] += tris(o)
    print("PART plaza breakdown", by)
    print("PART plaza new_objects=%d students=%d new_unique_tris=%d added_instanced_tris=%d removed_tris=%d" % (
        len(new), count[0], sum(uniq.values()), sum(tris(o) for o in new), removed), flush=True)
