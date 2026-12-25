"""Lecture hall (back right) and games room (middle right): richer, readable from the high camera."""
import math


def build(g):
    bpy, A, M, MB, obj, pl, one, asset = (g[k] for k in ('bpy', 'A', 'M', 'MB', 'obj', 'pl', 'one', 'asset'))
    Vector, Matrix, face = g['Vector'], g['A'].Matrix, g['face']
    PI = math.pi
    P = 'lecture_games_'
    L, G, PP = "LectureHall", "GamesRoom", "People"
    before = {m.name for m in bpy.data.meshes}
    before_obj = {o.name for o in bpy.data.objects}

    def reuse(tag, pose, x, y, z, dx, dy, i=0):
        """instance a person mesh version 1 already built: no new triangles."""
        have = sorted((m for m in bpy.data.meshes if m.name in before and m.name.startswith(f"person_{pose}_s")), key=lambda m: m.name)
        small = [m for m in have if len(m.polygons) < 2600] or have
        return pl(f"{P}person_{tag}", small[i % len(small)], PP, x, y, z, face(dx, dy))

    for k, c, r in (('tier', '#B48566', .7), ('riser', '#7E4F33', .6), ('nose', '#F3D9AA', .5),
                    ('seat', '#96203C', .55), ('seat_hi', '#C4485F', .5), ('seat_lo', '#5E1527', .6),
                    ('table', '#1766D8', .35), ('mat', '#8C6F62', .8), ('barrier', '#1D4E8F', .5),
                    ('water', '#8FD0F0', .15)):
        M(P + k, c, r)
    M(P + 'net', '#F4F6F8', .6, alpha=.6)

    # ------------------------------------------------------------ remove what is being replaced
    for o in list(bpy.data.objects):
        n = o.name
        x, y = o.location.x, o.location.y
        sitter = n.startswith('person_') and 19.7 < x < 40.5 and 12 < y < 24
        player = n.startswith('person_') and 26.5 < x < 41 and 1 < y < 12
        if (n.startswith(('lecture_seat_', 'step_lecture_row', 'games_pingpong_')) or n == 'games_extras'
                or sitter or player):
            bpy.data.objects.remove(o)

    def person(tag, pose, st, x, y, z, dx, dy):
        st = dict(st, pack=None)
        return pl(f"{P}person_{tag}", A.person(pose, st), PP, x, y, z, face(dx, dy))

    # ============================================================ LECTURE HALL
    mid, cy, y1 = 30.1, 35.6, 28.4
    radii = [12.9 + 1.8 * k for k in range(5)]
    rise = .3
    AISLE_C, BLOCK, EDGE = .68, 7.5, 8.75

    def arc_quad(mb, r0, r1, x0, x1, z0, z1, mat, n):
        """annular piece between radii, between lateral offsets x0..x1 (measured at radius r0)."""
        a0, a1 = math.asin(x0 / r0), math.asin(x1 / r0)
        for i in range(n):
            t0 = a0 + (a1 - a0) * i / n; t1 = a0 + (a1 - a0) * (i + 1) / n
            pts = [(mid + r * math.sin(t), max(cy - r * math.cos(t), 12.3)) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
            mb.prism_xy(pts, z0, z1, mat)

    def tiers(mb):
        for k, R in enumerate(radii):
            z = k * rise
            r0, r1 = R - .78, R + (1.02 if k < 4 else 1.2)
            if k:
                arc_quad(mb, r0, r1, -EDGE, EDGE, 0, z - .03, P + 'riser', 22)
                arc_quad(mb, r0, r1, -EDGE, EDGE, z - .03, z, P + 'tier', 22)
                arc_quad(mb, r0 - .03, r0 + .13, -EDGE, EDGE, z - .06, z + .008, P + 'nose', 22)
                # aisle half-steps, centre and both sides
                for x0, x1 in ((-AISLE_C, AISLE_C), (-EDGE, -BLOCK - .12), (BLOCK + .12, EDGE)):
                    arc_quad(mb, r0 - .46, r0 - .03, x0, x1, z - rise, z - rise / 2, P + 'tier', 3)
                    arc_quad(mb, r0 - .49, r0 - .36, x0, x1, z - rise / 2 - .03, z - rise / 2 + .008, P + 'nose', 3)
    one("step_lecture_games_tiers", L, tiers)

    def rail(mb):
        R, z = radii[4] + 1.12, 4 * rise
        arc_quad(mb, R - .08, R + .11, -EDGE, EDGE, z + .42, z + .5, "wood_light", 22)
        arc_quad(mb, R + .08, R + .13, -EDGE, EDGE, z - .06, z + .008, P + "nose", 22)
        a = math.asin(EDGE / R)
        for i in range(23):
            t = -a + 2 * a * i / 22
            x, y = mid + R * math.sin(t), cy - R * math.cos(t)
            mb.box(x, y, z + .22, .07, .07, .44, "wood_dark", .012, rz=t)
            if i < 22:
                t += a / 22
                mb.box(mid + (R + .1) * math.sin(t), cy - (R + .1) * math.cos(t), z * .48, .8, .04, z * .62, "wood", .012, rz=t)
    one(P + "back_rail", L, rail)

    def seat_fn(mb):
        mb.box(0, -.04, .2, .16, .22, .4, 'dark', .012)
        mb.box(0, .05, .41, .66, .5, .14, P + 'seat', .055)
        mb.box(0, -.27, .7, .68, .17, .54, P + 'seat', .075, rx=.12)
        mb.box(0, -.31, .97, .7, .2, .12, P + 'seat_hi', .06, rx=.12)
        mb.box(0, -.37, .66, .62, .035, .46, P + 'seat_lo', .012, rx=.12)
        for s in (-1, 1):
            mb.box(s * .385, -.02, .45, .08, .52, .34, P + 'seat_lo', .025)
            mb.box(s * .385, .01, .645, .095, .54, .05, 'wood_light', .015)
    seat = asset(P + "seat", seat_fn)

    rows = []
    for k, R in enumerate(radii):
        z = k * rise
        row = []
        a0, a1 = math.asin(AISLE_C / R), math.asin(BLOCK / R)
        n = int(R * (a1 - a0) / .95)
        angles = [-a1 + (a1 - a0) * (i + .5) / n for i in range(n)] + [a0 + (a1 - a0) * (i + .5) / n for i in range(n)]
        for i, t in enumerate(angles):
            x, y = mid + R * math.sin(t), cy - R * math.cos(t)
            rz = face(mid - x, cy - y)
            pl(f"{P}seat_{k}_{i:02d}", seat, L, x, y, z, rz)
            row.append((x, y, z, rz))
        rows.append(row)

    # students: (row, position along the row as a fraction)
    who = {0: (.06, .36, .62, .93), 1: (.2, .45, .55, .8), 2: (.04, .3, .68, .9),
           3: (.14, .4, .6, .85), 4: (.27, .73)}
    looks = [(1, False, 'sit'), (7, True, 'sit_read'), (18, True, 'sit'), (3, False, 'sit_read'),
             (9, False, 'sit')]
    i = 0
    for k, fr in who.items():
        for f in fr:
            x, y, z, rz = rows[k][int(f * len(rows[k]))]
            sid, fem, pose = looks[(i * 3) % len(looks)]
            tops = ('white', 'yellow', 'teal_light', 'orange', 'cream_cloth')
            j = (i * 3) % len(looks)
            st = dict(A.style(sid, fem), top=tops[j], key=f"{P}{j}")
            o = person(f"student_{i:02d}", pose, st, x, y, z, 0, 1)
            o.rotation_euler.z = rz
            i += 1

    # curved stage: a lower step and a pale front lip around the existing stage
    def stage(mb):
        def band(a, b, a2, b2, z0, z1, mat, n=40):
            for i in range(n):
                t0 = PI + PI * i / n; t1 = PI + PI * (i + 1) / n
                q = [(mid + p * math.cos(t), y1 - .25 + s * math.sin(t)) for p, s, t in
                     ((a, b, t0), (a2, b2, t0), (a2, b2, t1), (a, b, t1))]
                mb.prism_xy(q, z0, z1, mat)
        band(7.6, 4.1, 8.05, 4.5, 0, .1, P + 'tier')
        band(7.97, 4.42, 8.07, 4.52, .02, .108, P + 'nose')
        band(7.42, 3.92, 7.62, 4.12, .14, .212, P + 'nose')
    one("stage_lecture_games", L, stage)

    def front_extras(mb):
        yb = y1 - .3
        for i, c in enumerate(('white', 'yellow', 'white', 'pink')):      # chalk on the tray
            mb.box(mid + 1.6 + i * .22, yb - .17, .985, .14, .035, .035, c, .006)
        mb.box(mid - 2.2, yb - .17, 1.0, .3, .09, .07, 'wood_dark', .012)
        for s in (-1, 1):                                                 # speakers beside the board
            x = mid + s * 7.0
            mb.box(x, yb - .02, 2.75, .55, .26, .85, 'dark', .05)
            for z, r in ((2.55, .18), (2.98, .1)):
                mb.tube([(x, yb - .15, z), (x, yb - .175, z)], r, 'grey', 14)
        mb.box(mid, y1 - .34, 3.91 - .06, 12.7, .12, .1, 'brass', .02)     # board lamp rail
    one(P + "board_extras", L, front_extras)

    pl(P + "plant_hall_0", A.palm(1), L, 20.8, 18.2, 0, 1.1, 1.2)
    pl(P + "plant_hall_1", A.palm(2), L, 39.4, 18.2, 0, 4.0, 1.2)

    # ============================================================ GAMES ROOM
    TX, TY = (30.75, 36.45), 5.95

    def floor_mats(mb):
        for x in TX:
            mb.box(x, TY, .022, 4.9, 3.3, .012, 'white', 0)
            mb.box(x, TY, .027, 4.74, 3.14, .012, P + 'mat', 0)
    one("floor_" + P + "mats", G, floor_mats)

    def table_fn(mb):
        mb.box(0, 0, .735, 2.74, 1.53, .06, P + 'table', .01)
        for y in (-.735, 0, .735):
            mb.box(0, y, .769, 2.74, .05 if y else .022, .006, 'white', 0)
        for x in (-1.345, 1.345):
            mb.box(x, 0, .769, .05, 1.47, .006, 'white', 0)
        mb.box(0, 0, .675, 2.6, 1.4, .06, 'black', 0)
        for x in (-1.05, 1.05):
            for y in (-.6, .6):
                mb.box(x, y, .325, .09, .09, .65, 'dark', .012)
            mb.box(x, 0, .18, .06, 1.2, .06, 'dark', 0)
        mb.box(0, 0, .85, .012, 1.72, .14, P + 'net', 0)
        mb.box(0, 0, .93, .04, 1.74, .035, 'white', .006)
        for s in (-1, 1):
            mb.box(0, s * .875, .86, .06, .05, .2, 'black', .008)
            mb.box(0, s * .82, .745, .09, .16, .05, 'black', .008)
    table = asset(P + "table", table_fn)
    for i, x in enumerate(TX):
        pl(f"{P}table_{i}", table, G, x, TY)
    ball = asset(P + "ball", lambda mb: mb.ball((0, 0, 0), .045, 'orange', 10, 6))
    pl(P + "ball_0", ball, G, TX[0] + .55, TY + .12, 1.12)
    pl(P + "ball_1", ball, G, TX[1] - .8, TY - .2, 1.05)

    # ---- posed figures (local forward +Y, right hand +X)
    def figure(name, pose, top, pants, skin, hair, bat=None):
        def fn(mb):
            if pose == 'rally':
                hip_z, lean, stance = .83, .2, .25
            else:
                hip_z, lean, stance = .9, .12, .16
            for s in (-1, 1):
                hip = Vector((s * .1, -.03, hip_z))
                fy = (.12 if s < 0 else -.1) if pose == 'rally' else 0
                knee = Vector((s * (stance - .06), fy + .1, .47)); foot = Vector((s * stance, fy, .09))
                mb.tube([hip, knee], [.095, .068], pants, 8, caps=False)
                mb.ball(knee, .068, pants, 8, 5)
                mb.tube([knee, foot], [.068, .05], pants, 8, caps=False)
                mb.box(foot.x, foot.y + .055, .045, .13, .27, .09, 'white', .035)
            mb.box(0, -.03, hip_z + .01, .31, .21, .18, pants, .07)
            sh_z = hip_z + .5
            mb.tube([(0, -.03, hip_z + .05), (0, lean * .3, hip_z + .24), (0, lean * .8, hip_z + .43),
                     (0, lean, sh_z + .05)], [.15, .14, .17, .1], top, 12)
            if pose == 'rally':
                arms = {1: (Vector((.34, lean + .1, sh_z - .25)), Vector((.36, lean + .4, sh_z - .2))),
                        -1: (Vector((-.36, lean - .02, sh_z - .22)), Vector((-.4, lean + .24, sh_z - .26)))}
            else:
                arms = {s: (Vector((s * .29, lean + .06, sh_z - .27)), Vector((s * .22, lean + .34, .99))) for s in (-1, 1)}
            for s, (el, hand) in arms.items():
                sh = Vector((s * .215, lean, sh_z - .02))
                mb.ball(sh, .078, top, 9, 6)
                mb.tube([sh, el], [.07, .052], top, 8, caps=False)
                mb.ball(el, .052, skin, 8, 5)
                mb.tube([el, hand], [.046, .036], skin, 8, caps=False)
                mb.ball(hand, .05, skin, 8, 6)
            if bat:
                h = arms[1][1]
                mb.tube([h, h + Vector((.03, .04, .09))], .022, 'wood_light', 6)
                c = h + Vector((.06, .07, .2))
                ax = Vector((0, .5, .87)) * .014
                mb.tube([c - ax, c + ax], .14, bat, 14, False)
            hz, hy = sh_z + .27, lean * 1.2
            mb.cyl(0, hy, sh_z + .05, sh_z + .17, .048, skin, 8)
            mb.ball((0, hy, hz), .132, skin, 14, 10, (.96, 1, 1.08))
            for s in (-1, 1):
                mb.ball((s * .045, hy + .126, hz + .012), .015, 'hair_black', 6, 4)
            sub = MB(); sub.ball((0, 0, 0), .144, hair, 14, 8, (1, 1.04, 1.06), True, .45, 1.0)
            mb.add(sub.v, sub.f, hair, True,
                   Matrix.Translation((0, hy - .014, hz + .006)) @ Matrix.Rotation(.42, 4, 'X'))
        return asset(P + name, fn)

    a = figure('player_a', 'rally', 'red', 'denim', 'skin1', 'hair_black', bat='black')
    b = figure('player_b', 'rally', 'yellow', 'dark', 'skin2', 'hair_brown', bat='red')
    for i, (mesh, tx, side, off) in enumerate(((a, TX[0], -1, -.4), (b, TX[0], 1, .4), (b, TX[1], -1, .3), (a, TX[1], 1, -.35))):
        pl(f"{P}person_player_{i}", mesh, PP, tx + side * 1.86, TY + off, 0, face(-side, 0))

    # foosball players, one each side of each table
    f1 = figure('foos_a', 'foos', 'orange', 'dark', 'skin2', 'hair_black')
    f2 = figure('foos_b', 'foos', 'purple', 'denim', 'skin1', 'hair_brown')
    for i, (mesh, x, y) in enumerate(((f1, 31.45, 8.7), (f2, 31.75, 10.12), (f2, 35.25, 8.7), (f1, 35.55, 10.12))):
        pl(f"{P}person_foos_{i}", mesh, PP, x, y, 0, face(0, 9.4 - y))

    # spectators: standing between the tables' far side, and on the benches
    reuse("watch_0", 'chat', 29.15, 7.95, 0, .6, -1, 0)
    reuse("watch_1", 'stand', 29.85, 8.2, 0, .3, -1, 0)
    reuse("watch_2", 'chat', 37.55, 8.05, 0, -.5, -1, 1)
    reuse("watch_3", 'stand', 38.3, 7.9, 0, -.7, -1, 1)
    for i, x in enumerate((29.6, 37.0, 37.75)):
        reuse(f"bench_{i}", 'sit', x, 11.08, .01, 0, -1, i)

    def umpire(mb):
        mb.box(33.6, 6.3, .74, .62, .8, .06, "wood_light", .015)
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box(33.6 + sx * .25, 6.3 + sy * .34, .36, .06, .06, .72, "dark", .008)
        for s, c in ((-1, "red"), (1, "navy")):
            mb.box(33.6 + s * .15, 6.3, .93, .27, .05, .32, c, .012, rx=-.5)
            mb.box(33.6 + s * .15, 6.262, .93, .05, .012, .19, "white", 0, rx=-.5)
        mb.box(33.6, 6.02, .79, .22, .14, .04, "white", .006)
    one(P + "umpire", G, umpire)
    pl(P + "umpire_chair", A.wood_chair(), G, 33.6, 7.05, 0, PI)
    person("umpire", "sit", A.style(22, True), 33.6, 7.05, 0, 0, -1)

    # ---- back wall: scoreboards, bat rack, ball basket (wall face at y = 11.75)
    seg7 = dict(zip('0123456789', ('abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcfgd')))

    def digit(mb, ch, x, z, y, mat):
        w, h, t = .22, .42, .055
        pos = dict(a=(0, h / 2, w, t), g=(0, 0, w, t), d=(0, -h / 2, w, t), b=(w / 2, h / 4, t, h / 2),
                   c=(w / 2, -h / 4, t, h / 2), f=(-w / 2, h / 4, t, h / 2), e=(-w / 2, -h / 4, t, h / 2))
        for s in seg7[ch]:
            dx, dz, sx, sz = pos[s]
            mb.box(x + dx, y, z + dz, sx, .012, sz, mat, 0)

    def wall_stuff(mb):
        for x, sc in ((30.7, '07'), (36.5, '11')):
            mb.box(x, 11.72, 1.95, 1.9, .07, .92, 'wood', .02)
            mb.box(x, 11.675, 1.95, 1.72, .025, .74, 'dark', 0)
            for i, ch in enumerate(sc):
                s = -1 if i == 0 else 1
                for j, dg in enumerate(ch):
                    digit(mb, dg, x + s * .47 + (j - .5) * .33, 1.92, 11.655, 'yellow' if i == 0 else 'white')
            mb.box(x, 11.655, 1.92, .05, .012, .05, 'red', 0)
            mb.box(x, 11.655, 2.06, .05, .012, .05, 'red', 0)
        mb.box(33.6, 11.72, 1.75, 2.0, .06, 1.25, 'cork', .02)           # bat rack
        for r, z in enumerate((2.05, 1.52)):
            mb.box(33.6, 11.66, z - .25, 1.9, .09, .05, 'wood_dark', .008)
            for i in range(4):
                x = 32.93 + i * .45
                col = 'red' if (i + r) % 2 else 'black'
                mb.tube([(x, 11.67, z + .03), (x, 11.64, z + .03)], .15, col, 14, False)
                mb.box(x, 11.66, z - .16, .05, .035, .16, 'wood_light', .006)
        mb.box(33.6, 11.35, .3, 1.0, .5, .6, 'wood', .03)               # ball basket cabinet
        mb.box(33.6, 11.35, .62, .7, .36, .05, 'dark', .012)
        for i in range(10):
            mb.ball((33.34 + (i % 5) * .13, 11.29 + (i // 5) * .13, .69), .055,
                    'orange' if i % 3 else 'white', 8, 5)
    one(P + "wall_stuff", G, wall_stuff)

    def side_stuff(mb):
        x = 26.95                                                        # trophy shelf, left wall
        mb.box(x, 8.5, .45, .36, 2.0, .9, 'wood', .03)
        for i, y in enumerate((7.85, 8.5, 9.15)):
            mb.box(x, y, .94, .18, .18, .08, 'wood_dark', .012)
            s = 1.3 if i == 1 else 1.0
            mb.lathe(x, y, [(.04, .98), (.025, .98 + .1 * s), (.11 * s, .98 + .2 * s), (.13 * s, .98 + .34 * s)],
                     'gold' if i == 1 else 'steel', 12)
        x = 40.45                                                        # water cooler, right wall
        mb.box(x, 8.5, .5, .42, .42, 1.0, 'white', .04)
        mb.cyl(x, 8.5, 1.0, 1.08, .09, 'grey', 10)
        mb.cyl(x, 8.5, 1.08, 1.52, .17, g_water, 14)
        mb.cyl(x, 8.5, 1.52, 1.58, .1, g_water, 12)
        mb.box(x - .22, 8.5, .78, .03, .14, .09, 'blue', .008)
    g_water = P + 'water'
    one(P + "side_stuff", G, side_stuff)

    pl(P + "plant_games_1", A.palm(1), G, 40.3, 9.7, 0, .7, 1.05)

    used = {}
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and o.name not in before_obj:
            used.setdefault(o.data, []).append(o)
    tris = {m: sum(len(p.vertices) - 2 for p in m.polygons) for m in used}
    print("PART_TRIS new_unique=%d instanced=%d" % (sum(t for m, t in tris.items() if m.name not in before), sum(tris[m] * len(v) for m, v in used.items())))
