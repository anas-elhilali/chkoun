"""Moroccan university campus, 90 x 70 m, 1 unit = 1 m.

blender -b --factory-startup --python build_map.py -- [--render overview,library|all]
        [--draft] [--save] [--export] [--check]
"""
import bpy, math, os, sys, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from mapkit import *
import assets as A

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PI = math.pi

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)
make_materials()

def face(dx, dy):
    """z rotation that turns local +Y toward (dx, dy)."""
    return math.atan2(-dx, dy)

# ================================================================== walls
def pillar(mb, x, y, w, h, t_band=True):
    mb.box(x, y, h / 2, w, w, h, 'stone', .06)
    mb.box(x, y, .39, w + .08, w + .08, .78, 'zellige', .02)
    mb.box(x, y, .83, w + .1, w + .1, .1, 'cap', .02)
    mb.box(x, y, h + .09, w + .26, w + .26, .2, 'cap', .06)
    mb.box(x, y, h + .25, w * .7, w * .7, .14, 'cap', .06)

def arch_small(cx, w, zs, n=20):
    """pointed window head, from right spring to left spring."""
    a = w / 2
    e = a * .35; R = a + e
    top = math.acos(e / R)
    pts = [(cx - e + R * math.cos(t), zs + R * math.sin(t)) for t in [top * i / n for i in range(n + 1)]]
    pts += [(cx + e - R * math.cos(t), zs + R * math.sin(t)) for t in [top * (n - i) / n for i in range(1, n + 1)]]
    return pts, zs + R * math.sin(top)

def wall(name, collection, p0, p1, h=3.0, t=.5, openings=(), mat='plaster', door_out=1, band=True):
    """straight wall p0->p1. openings: (s_start, s_end, kind) with kind door|win|arch.
    door_out: +1 leaves swing to the left of p0->p1, -1 to the right."""
    p0, p1 = Vector((*p0, 0)), Vector((*p1, 0))
    L = (p1 - p0).length
    d = (p1 - p0) / L
    ang = math.atan2(d.y, d.x)
    mb = MB()

    def seg(a, b, z0, z1, th, m, bev=.03):
        if b - a > .01:
            mb.box((a + b) / 2, 0, (z0 + z1) / 2, b - a, th, z1 - z0, m, bev)

    ops = sorted(openings)
    doors = [o for o in ops if o[2] == 'door']
    # continuous runs between doors
    runs = []; s = 0
    for a, b, _ in doors:
        runs.append((s, a)); s = b
    runs.append((s, L))
    for ra, rb in runs:
        seg(ra, rb, h, h + .2, t + .2, 'cap', .06)
    solids = []; s = 0
    for a, b, k in ops:
        solids.append((s, a)); s = b
    solids.append((s, L))
    for a, b in solids:
        seg(a, b, 0, h, t, mat)
        if band:
            seg(a, b, 0, .75, t + .08, 'zellige', .012)
            seg(a, b, .75, .85, t + .14, 'cap')
    for a, b, k in ops:
        w = b - a; c = (a + b) / 2
        if k == 'door':
            continue
        sill = 1.05 if h < 3.5 else 1.2
        seg(a, b, 0, sill, t - .02, mat, .0)
        if band:
            seg(a, b, 0, .75, t + .08, 'zellige', .012)
            seg(a, b, .75, .85, t + .14, 'cap')
        seg(a - .06, b + .06, sill, sill + .09, t + .1, 'cap')
        if k == 'win':
            top = h - .35
            seg(a, b, top, h, t - .02, mat, 0)
            seg(a - .06, b + .06, top - .02, top + .08, t + .08, 'cap')
        else:
            zs = min(h - .35 - w * .48, h - 1.0)
            pts, apex = arch_small(c, w, zs)
            top = min(apex, h - .12)
            pts = [(x, min(z, h - .12)) for x, z in pts]
            mb.prism_xz(pts + [(a, h), (b, h)], -(t - .02) / 2, (t - .02) / 2, mat)
            for side in (-1, 1):
                y = side * t / 2
                for i in range(len(pts) - 1):
                    q0, q1 = pts[i], pts[i + 1]
                    mb.tube([(q0[0], y, q0[1]), (q1[0], y, q1[1])], .055, 'wood', 6, caps=False)
    ob = obj(name, mb.mesh(name), collection, p0, ang)
    nrm = Vector((-d.y, d.x, 0))
    for i, (a, b, k) in enumerate(ops):
        w = b - a
        c = p0 + d * (a + b) / 2
        if k in ('win', 'arch'):
            sill = 1.05 if h < 3.5 else 1.2
            top = h - .35 if k == 'win' else h - .12
            me = lattice_panel(w, top - sill, cell=(top - sill) / 2, bar=.075, depth=.12, frame=.1)
            obj(f"{name}_lattice{i}", me, collection, (c.x, c.y, (sill + top) / 2), ang)
        else:
            def jamb(mb):
                mb.box(0, 0, 1.3, .2, t + .12, 2.6, 'wood', .025)
                mb.box(0, 0, 2.66, .28, t + .2, .14, 'cap', .03)
            jm = asset(f"jamb_{t}", jamb)
            obj(f"{name}_jamb{i}a", jm, collection, p0 + d * a, ang)
            obj(f"{name}_jamb{i}b", jm, collection, p0 + d * b, ang)
            lw = min(w / 2 - .1, 1.45)
            for side, s0 in ((1, a), (-1, b)):
                out = nrm * door_out
                base = p0 + d * (s0 + side * .02) + out * (t / 2 + .06)
                base = base - d * side * .1
                obj(f"{name}_door{i}{'ab'[side < 0]}", door_leaf(lw), collection, base, math.atan2(out.y, out.x))
    return ob

def door_leaf(w):
    def fn(mb):
        H = 2.4
        for x in (.06, w - .06):
            mb.box(x, 0, H / 2 + .03, .12, .08, H, 'wood', .012)
        for z in (.12, .85, H - .04):
            mb.box(w / 2, 0, z + .0, w - .2, .075, .14, 'wood', .012)
        mb.box(w / 2, 0, .48, w - .22, .035, .62, 'wood_light', .008)
        mb.box(w / 2, 0, 1.62, w - .22, .016, 1.42, 'glass', 0)
        mb.box(w / 2, 0, 1.62, .04, .05, 1.42, 'wood', .004)
        for s in (-1, 1):
            mb.box(w - .15, s * .065, 1.1, .05, .05, .2, 'brass', .012)
    return asset(f"door_leaf_{w:.2f}", fn)

def posts(name, collection, pts, h, w=.8):
    for i, (x, y) in enumerate(pts):
        def fn(mb, h=h, w=w):
            pillar(mb, 0, 0, w, h)
        obj(f"{name}_post{i}", asset(f"post_{w}_{h}", fn), collection, (x, y, 0))

# ================================================================== ground, floors
OUT = [(-45, -31), (-43, -31), (-43, -33), (-41, -33), (-41, -35), (41, -35), (41, -33), (43, -33), (43, -31), (45, -31),
       (45, 31), (43, 31), (43, 33), (41, 33), (41, 35), (-41, 35), (-41, 33), (-43, 33), (-43, 31), (-45, 31)]

def build_ground():
    M('surround', '#000000', 1.0, emit='#0C4650', emit_strength=1.0)
    one("ground_surround", "Floor", lambda mb: mb.box(0, 0, -1.0, 260, 220, .4, 'surround', 0))
    def plinth(mb):
        mb.prism_xy([(x * 1.012, y * 1.014) for x, y in OUT], -.8, -.3, 'teal_dark')
        mb.prism_xy(OUT, -.3, 0, 'floor')
    one("floor_campus", "Floor", plinth)
    one("floor_entrance_step", "Floor", lambda mb: (mb.box(-.8, -36.3, -.14, 22, 3.6, .29, 'floor', .05),
                                                   mb.box(-.8, -38.3, -.3, 22.6, .5, .3, 'cap', .06)))

def room_floor(name, x0, x1, y0, y1, mat):
    one("floor_" + name, "Floor", lambda mb: mb.box((x0 + x1) / 2, (y0 + y1) / 2, .004, x1 - x0, y1 - y0, .028, mat, 0))

# ================================================================== outer shell
def outer_shell():
    H, T = 4.0, .9
    edges = list(zip(OUT, OUT[1:] + OUT[:1]))
    for i, (a, b) in enumerate(edges):
        if a == (-41, -35):      # front: split around the portal
            outer_run(f"wall_front_L", a, (-10.3, -35), H, T)
            outer_run(f"wall_front_R", (8.7, -35), b, H, T)
        else:
            outer_run(f"wall_outer_{i:02d}", a, b, H, T)
    def corners(mb):
        for x, y in OUT:
            pillar(mb, x, y, 1.15, H + .35)
        pillar(mb, -10.3, -35, 1.2, H + .5)
        pillar(mb, 8.7, -35, 1.2, H + .5)
    one("shell_corner_pillars", "Shell", corners)

def outer_run(name, a, b, H, T):
    A_, B_ = Vector((*a, 0)), Vector((*b, 0))
    L = (B_ - A_).length
    d = (B_ - A_) / L
    n = max(1, round(L / 6.4))
    step = L / n
    ops = []
    if L > 4:
        for i in range(n):
            c = (i + .5) * step
            ops.append((c - 1.55, c + 1.55, 'arch' if i % 3 == 1 else 'win'))
    wall(name, "Shell", a, b, H, T, ops, 'stone')
    def pil(mb):
        mb.box(0, 0, 2.2, .85, T + .4, 4.4, 'stone', .07)
        mb.box(0, 0, .39, .93, T + .5, .78, 'zellige', .02)
        mb.box(0, 0, .83, .97, T + .54, .1, 'cap', .02)
        mb.box(0, 0, 4.49, 1.1, T + .62, .2, 'cap', .06)
        mb.box(0, 0, 4.66, .75, T + .28, .15, 'cap', .06)
    me = asset("shell_pilaster", pil)
    for i in range(1, n):
        p = A_ + d * (i * step)
        obj(f"{name}_pilaster{i}", me, "Shell", p, math.atan2(d.y, d.x))

# ================================================================== arches
def horseshoe(cx, a, hs, n=22):
    """pointed horseshoe outline from left jamb foot to right jamb foot; returns pts, apex."""
    e = .2 * a; R = a + e
    hc = hs + R * math.sin(math.radians(25))
    t0 = math.radians(205); t1 = math.acos(-e / R)
    left = [(cx + e + R * math.cos(t0 + (t1 - t0) * i / n), hc + R * math.sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
    j = -(left[0][0] - cx)
    right = [(2 * cx - x, z) for x, z in left[::-1]][1:]
    return [(cx - j, 0), (cx - j, hs * .5)] + left + right + [(cx + j, hs * .5), (cx + j, 0)], left[-1][1]

def offset(pts, d):
    out = []
    n = len(pts)
    for i in range(n):
        a = Vector(pts[max(i - 1, 0)]); b = Vector(pts[min(i + 1, n - 1)])
        t = (b - a).normalized()
        out.append((pts[i][0] - t.y * d, pts[i][1] + t.x * d))
    out[0] = (out[0][0], 0); out[-1] = (out[-1][0], 0)
    return out

def band_strip(mb, pts, d0, d1, y0, y1, mat):
    a = offset(pts, d0) if d0 else pts
    b = offset(pts, d1)
    for i in range(len(pts) - 1):
        quad = [a[i], a[i + 1], b[i + 1], b[i]]
        clean = [q for k, q in enumerate(quad) if (Vector(q) - Vector(quad[k - 1])).length > 1e-4]
        if len(clean) >= 3:
            mb.prism_xz(clean, y0, y1, mat)

def inside(poly, x, z):
    hit = False
    for i in range(len(poly)):
        (x0, z0), (x1, z1) = poly[i], poly[i - 1]
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) / (z1 - z0) * (x1 - x0):
            hit = not hit
    return hit

# ================================================================== back gate
def gate():
    y0, y1 = 20.8, 23.0
    arches = [horseshoe(-9.4, 2.7, 2.4), horseshoe(0, 3.9, 2.6), horseshoe(9.4, 2.7, 2.4)]
    outline = [(-14, 0)]
    for pts, _ in arches:
        outline += pts
    outline += [(14, 0), (14, 16), (7, 16), (7, 17.8), (-7, 17.8), (-7, 16), (-14, 16)]
    one("gate_body", "Gate", lambda mb: mb.prism_xz(outline, y0, y1, 'carved', 'cap'))

    def trim(mb):
        for pts, _ in arches:
            for yy, s in ((y0, -1), (y1, 1)):
                f = lambda dep: (yy - dep, yy) if s < 0 else (yy, yy + dep)
                band_strip(mb, pts, 0, .16, *f(.26), 'cap')
                band_strip(mb, pts, .16, .86, *f(.16), 'zellige_fine')
                band_strip(mb, pts, .86, 1.08, *f(.24), 'cap')
            j = pts[0][0]; k = pts[-1][0]
            for x, side in ((j, -1), (k, 1)):     # capitals
                mb.box(x + side * .45, y0 - .2, 2.45, 1.15, .42, .28, 'cap', .06)
        # cornices and parapet
        for x0_, x1_, z in ((-14.3, -7.0, 16), (7.0, 14.3, 16), (-7.3, 7.3, 17.8)):
            mb.box((x0_ + x1_) / 2, (y0 + y1) / 2, z + .14, x1_ - x0_, y1 - y0 + .5, .3, 'cap', .09)
            mb.box((x0_ + x1_) / 2, (y0 + y1) / 2, z + .4, x1_ - x0_ - .5, y1 - y0 + .15, .22, 'cap', .08)
        for s in (-1, 1):
            # end piers with tall zellige panels
            mb.box(s * 13.55, y0 - .12, 8.0, 1.25, .28, 16.0, 'cap', .05)
            mb.box(s * 13.55, y0 - .29, 11.0, .75, .08, 7.6, 'zellige_fine', .01)
            mb.box(s * 13.55, y0 - .29, 3.3, .75, .08, 5.0, 'zellige_fine', .01)
            mb.box(s * 13.55, y0 - .2, .4, 1.35, .45, .8, 'zellige', .03)
            # frames around lattice panels
            for dx, dz, w, h in ((0, 2.85, 6.0, .3), (0, -2.85, 6.0, .3), (2.85, 0, .3, 5.4), (-2.85, 0, .3, 5.4)):
                mb.box(s * 10.0 + dx, y0 - .14, 12.3 + dz, w, .3, h, 'cap', .07)
            mb.box(s * 10.0, y0 - .02, 12.3, 5.4, .08, 5.4, 'sand', 0)
            # raised centre frame
            mb.box(s * 6.6, y0 - .12, 13.3, .45, .26, 7.6, 'cap', .08)
        mb.box(0, y0 - .12, 17.3, 13.6, .26, .4, 'cap', .08)
        mb.box(0, y0 - .12, 9.95 + .55, 13.6, .2, .22, 'cap', .06)
    one("gate_trim", "Gate", trim)

    outer = [offset(p, 1.15) for p, _ in arches]
    def keep(x, z):
        if z < 1.0 or (x * x + (z - 13.6) ** 2) < 3.55 ** 2:
            return False
        if any(inside(p, x, z) for p in outer):
            return False
        if abs(abs(x) - 10.0) < 3.2 and abs(z - 12.3) < 3.2:
            return False
        if abs(x) > 12.75 or 6.3 < abs(x) < 6.95 and z > 9.3:
            return False
        if 10.2 < z < 10.75 and abs(x) < 7:
            return False
        if abs(x) < 6.95:
            return z < 17.0
        return z < 15.8
    def relief(mb):
        bars(mb, grid_pattern(28, 18, 1.5), 28, 18, .07, y0 - .045, .09, 'relief', keep, 0, 9.0)
    one("gate_relief", "Gate", relief)
    me = lattice_panel(5.4, 5.4, bar=.13, depth=.2, rosette=True, frame=.22)
    for s in (-1, 1):
        obj(f"gate_star_lattice_{'LR'[s > 0]}", me, "Gate", (s * 10.0, y0 - .18, 12.3))

    def clock(mb):
        def disc(r, ya, yb, m, n=72):
            mb.prism_xz([(r * math.cos(2 * PI * i / n), 13.6 + r * math.sin(2 * PI * i / n)) for i in range(n)], ya, yb, m)
        disc(3.3, y0 - .22, y0, 'cap')
        disc(3.05, y0 - .36, y0 - .22, 'wood')
        disc(2.66, y0 - .42, y0 - .36, 'white')
        def radial(angle, r0, r1, w, yy, m):
            a = math.radians(angle)      # clockwise from 12
            rm = (r0 + r1) / 2
            mb.box(rm * math.sin(a), yy, 13.6 + rm * math.cos(a), w, .03, r1 - r0, m, 0, ry=a)
        for i in range(60):
            if i % 5 == 0:
                radial(i * 6, 1.95, 2.48, .17, y0 - .44, 'black')
            else:
                radial(i * 6, 2.38, 2.48, .035, y0 - .44, 'black')
        radial(304.5, -.3, 1.55, .2, y0 - .49, 'black')
        radial(54, -.4, 2.25, .14, y0 - .53, 'black')
        disc(.18, y0 - .57, y0 - .5, 'brass', 20)
    one("gate_clock_1009", "Gate", clock)

# ================================================================== front portal
def portal():
    cx, y0, y1 = -.8, -36.2, -33.6
    pts, apex = horseshoe(cx, 4.5, 2.1)
    outline = [(cx - 9.3, 0)] + pts + [(cx + 9.3, 0), (cx + 9.3, 9.6), (cx + 6.6, 9.6), (cx + 6.6, 11.4), (cx - 6.6, 11.4), (cx - 6.6, 9.6), (cx - 9.3, 9.6)]
    one("portal_body", "Portal", lambda mb: mb.prism_xz(outline, y0, y1, 'stone', 'cap'))
    def trim(mb):
        for yy, s in ((y0, -1), (y1, 1)):
            f = lambda dep: (yy - dep, yy) if s < 0 else (yy, yy + dep)
            band_strip(mb, pts, 0, .7, *f(.3), 'cap')
            band_strip(mb, pts, .7, .9, *f(.38), 'stone')
        out = offset(pts, .9)
        top = [(x, z) for x, z in out if z >= 4.2]
        panel = [(cx - 5.9, 4.2)] + top + [(cx + 5.9, 4.2), (cx + 5.9, 10.6), (cx - 5.9, 10.6)]
        mb.prism_xz(panel, y0 - .1, y0, 'carved')
        for x in (-6.25, 6.25):
            mb.box(cx + x, y0 - .2, 7.4, .5, .42, 7.0, 'cap', .1)
        mb.box(cx, y0 - .2, 10.85, 13.0, .42, .45, 'cap', .1)
        for a_, b_, z in ((-9.6, -6.6, 9.6), (6.6, 9.6, 9.6), (-6.9, 6.9, 11.4)):
            mb.box(cx + (a_ + b_) / 2, (y0 + y1) / 2, z + .16, b_ - a_, y1 - y0 + .6, .34, 'cap', .1)
            mb.box(cx + (a_ + b_) / 2, (y0 + y1) / 2, z + .44, b_ - a_ - .6, y1 - y0 + .2, .24, 'cap', .09)
        for s in (-1, 1):
            mb.box(cx + s * 9.0, y0 - .15, 4.8, .7, .3, 9.6, 'cap', .07)
            mb.box(cx + s * 9.0, y0 - .12, .4, .9, .4, .8, 'zellige', .03)
            mb.box(cx + s * 5.3, y0 - .3, 2.2, 1.5, .5, .3, 'cap', .07)
        inner = offset(pts, .9)
        def keep(x, z):
            return z > 4.35 and abs(x - cx) < 5.8 and z < 10.45 and not inside(inner, x, z)
        bars(mb, grid_pattern(12, 7, 1.15), 12, 7, .085, y0 - .15, .11, 'relief', keep, cx, 7.3)
    one("portal_trim", "Portal", trim)
    def glazing(mb):
        y = -34.3
        arch = offset(pts, -.05)
        def half(z):
            xs = [abs(x - cx) for i, (x, zz) in enumerate(pts) if abs(zz - z) < .45]
            return min(xs) if xs else 0
        mb.box(cx, y, 3.35, 2 * half(3.35), .16, .2, 'teal_dark', .02)
        mb.box(cx, y, 6.2, 2 * half(6.2), .12, .1, 'teal_dark', .01)
        for dx in (-2.4, 0, 2.4):
            zt = max(z for x, z in pts if abs(x - cx - dx) < .55) - .15
            mb.box(cx + dx, y, (3.45 + zt) / 2, .1, .12, zt - 3.45, 'teal_dark', .01)
        for i in range(len(pts) - 1):
            mb.tube([(arch[i][0], y, arch[i][1]), (arch[i + 1][0], y, arch[i + 1][1])], .08, 'teal_dark', 6, caps=False)
        for s in (-1, 1):
            a, b = 2.45, half(1.5) - .05
            for x in (a, b):
                mb.box(cx + s * x, y, 1.68, .14, .16, 3.35, 'teal_dark', .02)
            mb.box(cx + s * (a + b) / 2, y, .1, b - a, .14, .2, 'teal_dark', .02)
            mb.box(cx + s * (a + b) / 2, y, 1.75, b - a, .02, 3.1, 'glass', 0)
    one("portal_glazing", "Portal", glazing)
    def leaf_(mb):
        for x in (.06, 1.74):
            mb.box(x, 0, 1.58, .12, .1, 3.1, 'teal_dark', .015)
        for z in (.14, 1.1, 3.06):
            mb.box(.9, 0, z, 1.6, .09, .15, 'teal_dark', .015)
        mb.box(.9, 0, 1.6, 1.6, .02, 2.85, 'glass', 0)
        for s in (-1, 1):
            mb.tube([(1.55, s * .1, .95), (1.55, s * .1, 1.45)], .03, 'steel', 8)
    me = asset("portal_door_leaf", leaf_)
    for s in (-1, 1):
        obj(f"portal_door_{'LR'[s > 0]}", me, "Portal", (cx + s * 2.45, -34.3, 0), face(0, 1) if False else math.radians(90 + s * 8))

def flag():
    px, py = 10.7, -36.6
    def fn(mb):
        mb.cyl(px, py, 0, .3, .35, 'cap', 16, smooth=False)
        mb.cyl(px, py, .2, 12.2, .085, 'steel', 12)
        mb.ball((px, py, 12.35), .18, 'gold', 14, 10)
        W, H, z0 = 4.2, 2.8, 9.2
        wave = lambda u: .28 * math.sin(u * 2.6) * (u / W)
        droop = lambda u: -.12 * (u / W) ** 2
        n = 26
        for i in range(n):
            u0, u1 = W * i / n, W * (i + 1) / n
            q = [(px + .08 + u0, py + wave(u0), z0 + droop(u0)), (px + .08 + u1, py + wave(u1), z0 + droop(u1)),
                 (px + .08 + u1, py + wave(u1), z0 + H + droop(u1)), (px + .08 + u0, py + wave(u0), z0 + H + droop(u0))]
            mb.add(q, [(0, 1, 2, 3)], 'red')
        cu, cz, R = W * .47, H * .5, .8
        P = [(cu + R * math.sin(2 * PI * k / 5), cz + R * math.cos(2 * PI * k / 5)) for k in range(5)]
        for k in range(5):
            a, b = P[k], P[(k + 2) % 5]
            m = 14
            for i in range(m):
                q0 = (a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m)
                q1 = (a[0] + (b[0] - a[0]) * (i + 1) / m, a[1] + (b[1] - a[1]) * (i + 1) / m)
                for s in (-1, 1):
                    mb.tube([(px + .08 + q0[0], py + wave(q0[0]) + s * .03, z0 + q0[1] + droop(q0[0])),
                             (px + .08 + q1[0], py + wave(q1[0]) + s * .03, z0 + q1[1] + droop(q1[0]))], .065, 'green', 6, caps=False)
    one("flag_of_morocco", "Portal", fn)

# ================================================================== plaza
TREE = (-.8, -.6)

def star_poly(R, r, n=12):
    return [(TREE[0] + (R if i % 2 == 0 else r) * math.cos(PI * i / n), TREE[1] + (R if i % 2 == 0 else r) * math.sin(PI * i / n)) for i in range(2 * n)]

def star_mosaic():
    R, r = 11.8, 9.9
    mb = MB()
    def band(s0, s1, mats, z, div):
        a = star_poly(R * s0, r * s0); b = star_poly(R * s1, r * s1)
        k = 0
        for i in range(24):
            j = (i + 1) % 24
            for t in range(div):
                u0, u1 = t / div, (t + 1) / div
                q = [Vector(a[i]).lerp(Vector(a[j]), u0), Vector(a[i]).lerp(Vector(a[j]), u1),
                     Vector(b[i]).lerp(Vector(b[j]), u1), Vector(b[i]).lerp(Vector(b[j]), u0)]
                mb.add([(p.x, p.y, z) for p in q], [(3, 2, 1, 0)], mats[k % len(mats)])
                k += 1
    mb.prism_xy(star_poly(R * 1.0, r * 1.0), .001, .008, 'sand')
    band(1.0, .945, ['teal', 'teal', 'teal_dark'], .012, 6)
    band(.945, .915, ['white'], .014, 1)
    band(.915, .865, ['teal_light', 'white', 'teal', 'sand'], .016, 8)
    band(.865, .835, ['white'], .018, 1)
    band(.835, .795, ['teal', 'teal_dark'], .020, 5)
    band(.795, .735, ['sand', 'white'], .022, 6)
    band(.735, .70, ['teal', 'white'], .024, 7)
    def star8_tile(x, y, rr, m, z, a0=0):
        pts = [(x + (rr if i % 2 == 0 else rr * .62) * math.cos(a0 + PI * i / 8), y + (rr if i % 2 == 0 else rr * .62) * math.sin(a0 + PI * i / 8)) for i in range(16)]
        mb.add([(p[0], p[1], z) for p in pts], [tuple(range(16))], m)
    for ring, (rad, n, size) in enumerate(((7.55, 36, .52), (6.45, 30, .50))):
        for i in range(n):
            a = 2 * PI * i / n + ring * PI / n
            x, y = TREE[0] + rad * math.cos(a), TREE[1] + rad * math.sin(a)
            star8_tile(x, y, size, ['teal', 'teal_light'][i % 2] if ring == 0 else 'teal', .027, a)
            star8_tile(x, y, size * .38, 'white', .030, a)
            a2 = a + PI / n
            x, y = TREE[0] + (rad) * math.cos(a2), TREE[1] + rad * math.sin(a2)
            d = .2
            mb.add([(x + d * math.cos(a2 + k * PI / 2) * (2 if k % 2 == 0 else 1), y + d * math.sin(a2 + k * PI / 2) * (2 if k % 2 == 0 else 1), .027) for k in range(4)], [(0, 1, 2, 3)], 'teal_dark')
    obj("star_zellige_mosaic", mb.mesh("star_zellige_mosaic"), "Plaza")

def ring_wedges(mb, r0, r1, z0, z1, n, mat, gap=.012, bev=True):
    for i in range(n):
        a0 = 2 * PI * i / n + gap / r1; a1 = 2 * PI * (i + 1) / n - gap / r1
        am = (a0 + a1) / 2
        pts = [(TREE[0] + r * math.cos(a), TREE[1] + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, am), (r1, a1), (r0, a1), (r0, am))]
        mb.prism_xy(pts, z0, z1, mat)

def tree():
    def planter(mb):
        ring_wedges(mb, 3.55, 5.25, 0, .36, 32, 'terracotta')
        ring_wedges(mb, 3.5, 5.42, .36, .47, 32, 'terracotta_light')
        ring_wedges(mb, 2.65, 3.55, 0, .9, 24, 'terracotta')
        ring_wedges(mb, 2.55, 3.66, .9, 1.04, 24, 'terracotta_light')
        for i in range(32):
            a = 2 * PI * (i + .5) / 32
            for rr, z, s in ((4.45, .472, .5), (3.1, 1.042, .34)):
                if rr < 4 and i % 4:
                    continue
                x, y = TREE[0] + rr * math.cos(a), TREE[1] + rr * math.sin(a)
                mb.box(x, y, z, s, s, .006, 'sand', 0, rz=a)
                mb.box(x, y, z + .006, s * .55, s * .55, .006, 'terracotta', 0, rz=a + PI / 4)
        mb.cyl(TREE[0], TREE[1], 0, .8, 2.68, 'soil', 40, smooth=False)
        r = random.Random(9)
        for i in range(900):
            a = r.uniform(0, 6.283); rr = 2.55 * math.sqrt(r.random())
            mb.ball((TREE[0] + rr * math.cos(a), TREE[1] + rr * math.sin(a), .79), r.uniform(.07, .17), r.choice(['moss', 'moss', 'leaf_olive3']), 6, 3, (1, 1, .55))
    one("tree_planter_bench", "Plaza", planter)
    mb = MB(); A.olive_trunk(mb, .78)
    obj("olive_trunk", mb.mesh("olive_trunk"), "Plaza", (TREE[0], TREE[1], 0))
    r = random.Random(33)
    clusters = [A.leaf_cluster(i) for i in range(5)]
    lobes = [((0, 0, 8.3), 2.8)] + [((3.2 * math.cos(a), 3.2 * math.sin(a), 7.0 + r.uniform(-.4, .9)), 1.9) for a in [2 * PI * i / 7 for i in range(7)]] \
        + [((1.6 * math.cos(a + .4), 1.6 * math.sin(a + .4), 9.0 + r.uniform(-.3, .5)), 1.6) for a in [2 * PI * i / 4 for i in range(4)]]
    i = 0
    for c, rad in lobes:
        for k in range(int(rad * rad * 6.2)):
            v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * rad * r.uniform(.45, 1.0)
            p = Vector(c) + Vector((v.x, v.y, v.z * .65))
            o = obj(f"olive_foliage_{i:03d}", r.choice(clusters), "Plaza", (TREE[0] + p.x, TREE[1] + p.y, p.z), 0, r.uniform(.75, 1.1))
            o.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6.28))
            i += 1

def noticeboard(name, x, y, collection="Plaza", w=3.6, freestanding=True, rz=0.0):
    def fn(mb):
        r = random.Random(int(w * 10))
        if freestanding:
            for s in (-1, 1):
                mb.box(s * (w / 2 - .15), 0, 1.0, .14, .14, 2.0, 'wood_dark', .02)
                mb.box(s * (w / 2 - .15), 0, .04, .2, .8, .09, 'wood_dark', .02)
        mb.box(0, 0, 1.9, w, .12, 1.7, 'wood', .03)
        mb.box(0, -.055, 1.9, w - .22, .04, 1.48, 'cork', 0)
        nx = int((w - .3) / .55)
        for i in range(nx):
            for j in range(2):
                pw, ph = r.uniform(.3, .46), r.uniform(.4, .58)
                xx = -w / 2 + .42 + i * (w - .6) / nx
                zz = 1.55 + j * .68
                mb.box(xx, -.08, zz, pw, .012, ph, r.choice(['paper', 'paper', 'teal_light', 'yellow', 'pink', 'white']), 0, ry=r.uniform(-.08, .08))
                for q in range(3):
                    mb.box(xx, -.088, zz - .08 + q * .09, pw * .65, .004, .025, 'grey', 0)
                mb.ball((xx, -.09, zz + ph / 2 - .05), .025, 'red', 8, 5)
    one(name, collection, fn, (x, y, 0), rz)

def bench(name, x, y, rz=0.0, w=3.2, collection="Plaza"):
    def fn(mb):
        for i in range(4):
            mb.box(0, -.22 + i * .145, .45, w, .125, .06, 'wood', .015)
        for s in (-1, 1):
            mb.box(s * (w / 2 - .25), 0, .21, .12, .52, .42, 'wood_dark', .02)
    obj(name, asset(f"bench_{w}", fn), collection, (x, y, 0), rz)

def reception():
    cx, cy = 15.2, 9.4
    def fn(mb):
        def arc(r0, r1, z0, z1, mat, a0=205, a1=335, n=18):
            for i in range(n):
                t0 = math.radians(a0 + (a1 - a0) * i / n); t1 = math.radians(a0 + (a1 - a0) * (i + 1) / n)
                mb.prism_xy([(cx + r * math.cos(t), cy + r * math.sin(t)) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))], z0, z1, mat)
        arc(3.35, 4.0, 0, .14, 'cap')
        arc(3.4, 3.9, .14, .98, 'zellige_fine')
        arc(3.3, 4.05, .98, 1.12, 'wood_light')
        arc(2.9, 3.4, .70, .76, 'wood')
        for a in (240, 300):
            t = math.radians(a)
            x, y = cx + 3.25 * math.cos(t), cy + 3.25 * math.sin(t)
            rz = face(x - cx, y - cy)       # screen faces the receptionist
            mb.box(x, y, 1.37, .75, .06, .48, 'dark', .012, rz=rz)
            mb.box(x, y, 1.14, .1, .1, .05, 'dark', .008, rz=rz)
        banker_x, banker_y = cx + 3.65 * math.cos(math.radians(325)), cy + 3.65 * math.sin(math.radians(325))
        A.banker_lamp(mb, banker_x, banker_y, 1.12)
        mb.box(cx, cy - 3.65, 1.145, .5, .35, .03, 'paper', .004)
    one("reception_desk", "Plaza", fn)
    obj("reception_chair", A.wood_chair(), "Plaza", (cx, cy - .9, 0), PI)
    noticeboard("reception_noticeboard", cx, 10.6, w=5.0)

# ================================================================== rooms
def pl(name, mesh, collection, x, y, z=0.0, rz=0.0, s=None):
    return obj(name, mesh, collection, (x, y, z), rz, s)

def plants(collection, pts, scale=1.25, kind='palm'):
    r = random.Random(hash(collection) % 1000 if False else len(pts) * 7 + len(collection))
    for i, p in enumerate(pts):
        me = A.palm(i % 3) if kind == 'palm' else A.bush(i % 2)
        pl(f"{collection.lower()}_plant_{kind}{i}", me, collection, p[0], p[1], p[2] if len(p) > 2 else 0, r.uniform(0, 6.28), scale * r.uniform(.92, 1.08))

def library():
    C = "Library"
    x0, x1, y0, y1 = -40.0, -19.5, 12.0, 29.6
    room_floor("library_parquet", x0, x1, y0, y1, 'parquet')
    wall("library_wall_back", C, (x0, y1), (x1, y1), 3.1, .5, [(1.4, 4.4, 'arch'), (5.3, 8.3, 'arch'), (12.2, 15.2, 'arch'), (16.1, 19.1, 'arch')])
    wall("library_wall_left", C, (x0, y0), (x0, y1), 3.0, .5, [(2.4, 5.6, 'door')], door_out=1)
    wall("library_wall_right", C, (x1, y0), (x1, y1), 3.0, .5, [(10.4, 13.6, 'door')], door_out=-1)
    posts("library", C, [(x0, y1), (x1, y1), (x0, y0), (x1, y0)], 3.35)
    for i, x in enumerate((-35.2, -29.8, -24.4)):
        pl(f"library_table_back{i}", A.study_table(True), C, x, 26.6)
        for j, dx in enumerate((-.7, .7)):
            pl(f"library_chair_back{i}{j}a", A.wood_chair(), C, x + dx, 27.55, 0, PI)
            pl(f"library_chair_back{i}{j}b", A.wood_chair(), C, x + dx, 25.65)
    for i, x in enumerate((-35.6, -29.6, -23.6)):
        pl(f"library_table_front{i}", A.study_table(i != 1, 3.2), C, x, 15.0)
        for j, dx in enumerate((-.8, .8)):
            pl(f"library_chair_front{i}{j}a", A.wood_chair(), C, x + dx, 15.95, 0, PI)
            pl(f"library_chair_front{i}{j}b", A.wood_chair(), C, x + dx, 14.05)
    for i, x in enumerate((-36.0, -32.6, -29.2, -25.8, -22.8)):
        for j in range(3):
            pl(f"library_bookcase_{i}{j}", A.bookcase((i * 3 + j) % 6), C, x, 18.75 + j * 2.03)
        pl(f"library_bookcase_end{i}", A.case_end(i), C, x, 17.53)
    for i, y in enumerate((19.6, 21.1, 22.6, 24.1, 25.6, 27.1)):
        pl(f"library_wallshelf_L{i}", A.wall_shelf(i % 3), C, x0 + .5, y, 0, face(1, 0))
    for i, y in enumerate((13.2, 14.7, 16.2, 17.7, 19.2, 20.7)):
        pl(f"library_wallshelf_R{i}", A.wall_shelf((i + 1) % 3), C, x1 - .5, y, 0, face(-1, 0))
    plants(C, [(-38.9, 28.5), (-20.8, 28.5), (-38.8, 13.0), (-20.8, 22.2), (-32.5, 28.6), (-27.1, 28.6)])

def lab():
    C = "Lab"
    x0, x1, y0, y1 = -40.0, -23.5, .2, 12.0
    room_floor("lab", x0, x1, y0, y1, 'floor_lab')
    wall("lab_wall_back", C, (x0, y1), (x1, y1), 2.5, .5)
    wall("lab_wall_left", C, (x0, y0), (x0, y1), 2.9, .5, [(4.2, 7.4, 'door')], door_out=1)
    wall("lab_wall_right", C, (x1, y0), (x1, y1), 2.9, .5, [(4.2, 7.4, 'door')], door_out=-1)
    wall("wall_library_lab_link", C, (x1, 12.0), (-19.5, 12.0), 2.5, .5)
    posts("lab", C, [(x1, y0)], 3.2, .72)
    y = y1 - .7
    for name, kind, x, w in (("glass1", 'glass', -38.0, 2.8), ("sink1", 'sink', -35.0, 2.8), ("plain", 'plain', -32.4, 2.2),
                             ("sink2", 'sink', -29.8, 2.8), ("glass2", 'glass', -26.8, 2.8)):
        pl("lab_" + name, A.cabinet_run(kind, w), C, x, y, 0, PI)
    pl("lab_fridge", A.lab_fridge(), C, -24.6, y, 0, PI)
    for k, yy in enumerate((7.7, 4.5)):
        pl(f"lab_island{k}", A.island_bench(9.6), C, -31.7, yy)
        for i in range(5):
            x = -35.5 + i * 1.9
            pl(f"lab_microscope{k}{i}", A.microscope(), C, x, yy + .1, .96, PI if k else 0)
            pl(f"lab_stool{k}{i}", A.stool(), C, x, yy - 1.15)
        def glassware(mb, yy=yy):
            r = random.Random(int(yy))
            for i in range(4):
                for j in range(3):
                    x = -34.55 + i * 1.9 + j * .16
                    liq = r.choice(['glass_blue', 'green', 'orange', 'pink'])
                    mb.cyl(x, yy + r.uniform(-.1, .2), .96, 1.1, .045, liq, 10)
                    mb.cyl(x, yy, .96, 1.0, .02, 'glass', 8)
                mb.box(-34.3 + i * 1.9, yy - .35, .975, .4, .28, .02, 'paper', 0, rz=r.uniform(-.3, .3))
        one(f"lab_glassware{k}", C, glassware)
    pl("lab_side_cabinet_L", A.cabinet_run('glass', 3.0), C, x0 + .65, 2.3, 0, face(1, 0))
    pl("lab_side_cabinet_R", A.cabinet_run('plain', 3.0), C, x1 - .65, 2.3, 0, face(-1, 0))
    pl("lab_side_cabinet_R2", A.cabinet_run('sink', 2.0), C, x1 - .65, 9.3, 0, face(-1, 0))
    def posters(mb):
        r = random.Random(6)
        yw = y1 - .28
        for x, w, m in ((-37.8, 1.7, 'white'), (-35.0, 2.2, 'chalk'), (-32.4, 1.3, 'white'), (-29.8, 2.2, 'white'), (-26.9, 1.6, 'white')):
            mb.box(x, yw, 1.8, w, .06, .95, 'wood', .012)
            mb.box(x, yw - .035, 1.8, w - .12, .02, .83, m, 0)
            for i in range(int(w * 3)):
                mb.box(x - w / 2 + .25 + i * .3, yw - .05, 1.55 + r.uniform(0, .45), .18, .006, r.uniform(.04, .2),
                       'chalkline' if m == 'chalk' else r.choice(['teal', 'blue', 'red', 'green', 'orange']), 0)
    one("lab_wall_posters", C, posters)
    plants(C, [(-39.0, 9.2)], 1.0)
    plants(C, [(-39.0, .99)], .9, 'bush')

def cafe():
    C = "Cafe"
    x0, x1, y0, y1 = -40.5, -18.0, -22.6, .2
    room_floor("cafe", x0, x1, y0, y1, 'floor_room')
    wall("cafe_wall_back", C, (x0, y1), (x1, y1), 2.6, .5)
    wall("cafe_wall_front", C, (x0, y0), (x1, y0), 2.5, .5, [(2.0, 5.0, 'arch'), (6.6, 9.6, 'arch'), (11.2, 14.2, 'arch'), (15.8, 18.8, 'arch')])
    wall("cafe_wall_left", C, (x0, y0), (x0, y1), 3.0, .5, [(8.4, 11.6, 'door'), (17.0, 20.4, 'arch')], door_out=1)
    wall("cafe_wall_right", C, (x1, y0), (x1, y1), 3.0, .5, [(12.6, 15.8, 'door')], door_out=-1)
    posts("cafe", C, [(x0, y1), (x1, y1), (x0, y0), (x1, y0)], 3.3)
    # counter
    path = [(-38.4, -5.2), (-35, -5.2), (-31.4, -5.2)]
    path += [(-31.4 + 3.4 * math.cos(a), -1.8 + 3.4 * math.sin(a)) for a in [-PI / 2 + PI / 2 * i / 12 for i in range(1, 13)]]
    inner = [(-38.4, -4.15), (-35, -4.15), (-31.4, -4.15)]
    inner += [(-31.4 + 2.35 * math.cos(a), -1.8 + 2.35 * math.sin(a)) for a in [-PI / 2 + PI / 2 * i / 12 for i in range(1, 13)]]
    def counter(mb):
        for i in range(len(path) - 1):
            q = [path[i], path[i + 1], inner[i + 1], inner[i]]
            mb.prism_xy(q, 0, .14, 'cap')
            mb.prism_xy(q, .14, 1.0, 'zellige_fine')
            grow = lambda p, c, k: (p[0] + (p[0] - c[0]) * k, p[1] + (p[1] - c[1]) * k)
            top = [grow(path[i], inner[i], .1), grow(path[i + 1], inner[i + 1], .1), grow(inner[i + 1], path[i + 1], .06), grow(inner[i], path[i], .06)]
            mb.prism_xy(top, 1.0, 1.12, 'wood_light')
        mb.box(-38.4, -4.67, .56, .18, 1.2, 1.12, 'wood', .03)
        for x, y in ((-33.0, -4.7), (-32.3, -4.6), (-29.3, -3.5), (-28.6, -2.3)):
            mb.cyl(x, y, 1.12, 1.15, .16, 'white', 16)
            mb.cyl(x, y, 1.15, 1.25, .08, 'white', 12, .1)
        mb.cyl(-31.6, -4.6, 1.12, 1.42, .14, 'steel', 14)
    one("cafe_counter", C, counter)
    def backbar(mb):
        r = random.Random(8)
        mb.box(-33.2, y1 - .28, 1.7, 11.2, .08, 2.0, 'zellige', 0)
        for s in (-1, 1):
            mb.box(-33.2 + s * 5.68, y1 - .36, 1.65, .16, .22, 2.1, 'wood', .02)
        mb.box(-33.2, y1 - .36, 2.72, 11.5, .22, .14, 'wood', .02)
        for z in (1.55, 2.1):
            mb.box(-33.2, y1 - .5, z, 10.6, .36, .06, 'wood_light', .01)
            x = -38.3
            while x < -28.2:
                h = r.uniform(.16, .42)
                mb.cyl(x, y1 - .5, z + .03, z + .03 + h, r.uniform(.07, .13), r.choice(['white', 'cream_cloth', 'terracotta', 'brass', 'glass_blue', 'wood_dark']), 10)
                x += r.uniform(.28, .5)
        mb.box(-33.2, y1 - .72, .46, 11.0, .9, .92, 'wood', .02)
        mb.box(-33.2, y1 - .74, .96, 11.2, 1.0, .08, 'wood_light', .015)
        for i in range(12):
            mb.box(-38.2 + i * .91, y1 - 1.18, .46, .8, .025, .74, 'teal_dark', .012)
    one("cafe_backbar", C, backbar)
    pl("cafe_espresso", A.espresso(), C, -35.2, y1 - .75, 1.0, PI)
    pl("cafe_espresso2", A.espresso(), C, -31.8, y1 - .75, 1.0, PI)
    pl("cafe_pastry_case", A.pastry_case(), C, -35.8, -4.7, 1.12, PI)
    for i, x in enumerate((-37.0, -33.2, -29.6)):
        pl(f"cafe_pendant{i}", A.pendant(), C, x, -2.3, 2.45)
        one(f"cafe_pendant_arm{i}", C, lambda mb, x=x: mb.tube([(x, y1 - .3, 2.8), (x, y1 - .7, 3.8), (x, -2.3, 3.75)], .035, 'brass', 8))
    for i in range(3):
        pl(f"cafe_vending{i}", A.vending(i), C, -23.6 + i * 1.3, y1 - .75, 0, PI)
    SEATED = (0, 5, 9)
    tables = [(-35.8, -9.8), (-30.6, -9.0), (-25.4, -9.6), (-21.2, -6.0), (-33.2, -13.4), (-27.8, -13.0), (-22.0, -13.8),
              (-35.8, -17.2), (-30.4, -17.0), (-25.0, -17.4), (-33.0, -20.3), (-21.4, -19.6)]
    for i, (x, y) in enumerate(tables):
        pl(f"cafe_table{i}", A.round_table(), C, x, y)
        for k in range(3 if i % 3 else 2):
            a = [0, PI, PI / 2][k] + (0 if i in SEATED else (i % 5) * .3)
            cx_, cy_ = x + .98 * math.cos(a), y + .98 * math.sin(a)
            pl(f"cafe_chair{i}_{k}", A.cafe_chair(), C, cx_, cy_, 0, face(x - cx_, y - cy_))
    plants(C, [(-39.3, -1.2), (-39.3, -21.3), (-19.3, -21.3), (-19.3, -3.2), (-26.3, -.9), (-39.3, -9.5), (-39.3, -17.5)])
    def screen(mb):
        x = -26.0
        mb.box(x, y1 - .34, .45, 2.3, .2, .9, 'zellige', .03)
        mb.box(x, y1 - .36, .95, 2.45, .28, .12, 'cap', .04)
        for s in (-1, 1):
            mb.box(x + s * 1.05, y1 - .36, 2.0, .22, .24, 2.0, 'cap', .05)
        pts, apex = arch_small(x, 1.9, 2.25)
        for p, q in zip(pts, pts[1:]):
            mb.tube([(p[0], y1 - .4, p[1]), (q[0], y1 - .4, q[1])], .11, 'cap', 8, caps=False)
        bars(mb, grid_pattern(1.9, 2.6, .95), 1.9, 2.6, .075, y1 - .36, .1, 'lattice',
             lambda px, pz: pz < 2.3 or inside(pts + [(x - .95, 2.25), (x + .95, 2.25)], px, pz), x, 2.3)
    one("cafe_carved_arch_screen", C, screen)
    def dividers(mb):
        r = random.Random(3)
        for x, y in ((-33.0, -11.5), (-25.0, -15.4), (-32.8, -18.7)):
            mb.box(x, y, .3, 3.0, .5, .6, 'zellige_fine', .04)
            mb.box(x, y, .62, 3.15, .62, .08, 'cap', .03)
            for i in range(130):
                p = Vector((x + r.uniform(-1.4, 1.4), y + r.uniform(-.2, .2), r.uniform(.68, 1.05)))
                A.leaf(mb, r, p, .28, .12, r.choice(['palm', 'palm2', 'leaf_olive3']))
    one("cafe_planter_dividers", C, dividers)

def lecture():
    C = "LectureHall"
    x0, x1, y0, y1 = 19.7, 40.5, 12.0, 28.4
    mid = (x0 + x1) / 2
    room_floor("lecture", x0, x1, y0, y1, 'floor_room')
    wall("lecture_wall_back", C, (x0, y1), (x1, y1), 3.9, .5)
    wall("lecture_wall_left", C, (x0, y0), (x0, y1), 3.0, .5, [(9.8, 13.0, 'door')], door_out=1)
    wall("lecture_wall_right", C, (x1, y0), (x1, y1), 3.0, .5, [(9.8, 13.0, 'door')], door_out=-1)
    wall("lecture_wall_front", C, (x0, y0), (x1, y0), 2.6, .5)
    posts("lecture", C, [(x0, y0), (x1, y0)], 3.2)
    posts("lecture", C, [(x0, y1), (x1, y1)], 4.0, .82)
    def board(mb):
        yb = y1 - .3
        mb.box(mid, yb, 2.35, 12.4, .08, 2.9, 'wood', .02)
        mb.box(mid, yb - .045, 2.35, 12.0, .03, 2.55, 'chalk', 0)
        mb.box(mid, yb - .14, .93, 12.2, .22, .07, 'wood_light', .012)
        y = yb - .072
        def line(a, b, r=.028):
            mb.tube([(a[0], y, a[1]), (b[0], y, b[1])], r, 'chalkline', 5, caps=True)
        # right triangle
        line((mid - 5.0, 1.55), (mid - 2.5, 1.55)); line((mid - 5.0, 1.55), (mid - 5.0, 3.25)); line((mid - 5.0, 3.25), (mid - 2.5, 1.55))
        line((mid - 5.0, 1.8), (mid - 4.75, 1.8), .018); line((mid - 4.75, 1.8), (mid - 4.75, 1.55), .018)
        # cube
        f = [(mid - 1.0, 1.55), (mid + .45, 1.55), (mid + .45, 2.85), (mid - 1.0, 2.85)]
        b = [(p[0] + .6, p[1] + .42) for p in f]
        for i in range(4):
            line(f[i], f[(i + 1) % 4]); line(b[i], b[(i + 1) % 4]); line(f[i], b[i])
        # sphere
        c = (mid + 3.9, 2.4)
        for rx, rz in ((.95, .95), (.95, .3), (.3, .95)):
            pts = [(c[0] + rx * math.cos(2 * PI * i / 40), c[1] + rz * math.sin(2 * PI * i / 40)) for i in range(41)]
            for i in range(40):
                line(pts[i], pts[i + 1], .022)
        line((c[0] - 1.1, c[1]), (c[0] + 1.1, c[1]), .018); line((c[0], c[1] - 1.1), (c[0], c[1] + 1.1), .018)
    one("lecture_chalkboard", C, board)
    def stage(mb):
        pts = [(mid + 7.6 * math.cos(a), y1 - .25 + 4.1 * math.sin(a)) for a in [PI + PI * i / 32 for i in range(33)]]
        mb.prism_xy(pts, 0, .2, 'wood_light')
    one("stage_lecture", C, stage)
    pl("lecture_lectern", A.lectern(), C, mid, 25.6, .2, PI)
    cy = 35.6
    half = 8.0
    seat_i = 0
    sitters = {(0, 4), (1, 15), (1, 3), (2, 8), (4, 13)}
    seats = []
    for k in range(5):
        R = 13.6 + k * 1.75
        z = k * .22
        a = math.asin(half / R)
        if k:
            def step(mb, R=R, z=z):
                n = 30
                aa = math.asin((half + .55) / R)
                for i in range(n):
                    t0 = -aa + 2 * aa * i / n; t1 = -aa + 2 * aa * (i + 1) / n
                    mb.prism_xy([(mid + r * math.sin(t), max(cy - r * math.cos(t), y0 + .28)) for r, t in ((R - .8, t0), (R + .9, t0), (R + .9, t1), (R - .8, t1))], 0, z, 'wood' if i % 1 else 'floor_room')
                    mb.prism_xy([(mid + r * math.sin(t), cy - r * math.cos(t)) for r, t in ((R - .83, t0), (R - .74, t0), (R - .74, t1), (R - .83, t1))], z - .03, z + .004, 'wood_light')
            one(f"step_lecture_row{k}", C, step)
        n = int(2 * a * R / .74)
        for i in range(n):
            t = -a + 2 * a * (i + .5) / n
            x, y = mid + R * math.sin(t), cy - R * math.cos(t)
            rz = face(mid - x, cy - y)
            pl(f"lecture_seat_{k}_{i:02d}", A.lecture_seat(), C, x, y, z, rz)
            if (k, i) in sitters:
                seats.append((x, y, z, rz))
    plants(C, [(21.1, 27.2), (22.6, 27.4), (37.6, 27.4), (39.1, 27.2), (20.9, 13.2), (39.3, 13.2)])
    return seats

def games():
    C = "GamesRoom"
    x0, x1, y0, y1 = 26.5, 41.0, 1.0, 12.0
    room_floor("games", x0, x1, y0, y1, 'floor_room')
    wall("games_wall_left", C, (x0, y0), (x0, y1), 2.9, .5, [(2.0, 5.2, 'door')], door_out=1)
    wall("games_wall_right", C, (x1, y0), (x1, y1), 2.9, .5, [(2.0, 5.2, 'door')], door_out=-1)
    wall("games_wall_front", C, (x0, y0), (x1, y0), 2.5, .5)
    wall("games_wall_link", C, (40.5, 12.0), (x1, 12.0), 2.9, .5, band=False)
    posts("games", C, [(x0, y0), (x1, y0), (x0, y1)], 3.15, .72)
    pl("games_pingpong_1", A.pingpong(), C, 30.6, 6.1)
    pl("games_pingpong_2", A.pingpong(), C, 36.4, 6.1)
    bench("games_bench1", 30.6, 11.1, 0, 3.6, C)
    bench("games_bench2", 36.4, 11.1, 0, 3.6, C)
    def extras(mb):
        for x in (30.6, 36.4):       # scoreboards
            mb.box(x, 11.7, 2.0, 1.6, .08, .8, 'wood', .02)
            for s in (-1, 1):
                mb.box(x + s * .38, 11.65, 2.0, .6, .03, .62, 'dark', 0)
                mb.box(x + s * .38, 11.63, 2.0, .16, .012, .36, 'white', 0)
        mb.box(33.5, 11.3, .5, 1.4, .55, 1.0, 'wood', .03)      # bat shelf
        for i in range(4):
            mb.cyl(33.0 + i * .33, 11.3, 1.0, 1.03, .11, 'red' if i % 2 else 'black', 14)
            mb.box(33.0 + i * .33, 11.12, 1.015, .035, .13, .02, 'wood_light', .004)
        mb.ball((34.1, 11.35, 1.04), .035, 'orange', 10, 6)
    one("games_extras", C, extras)
    plants(C, [(27.7, 10.8), (39.8, 10.8), (27.7, 1.9), (39.8, 1.9)])
    def foosball(mb):
        for x in (31.6, 35.4):
            y = 9.4
            mb.box(x, y, .76, 1.5, .85, .22, 'wood', .03)
            mb.box(x, y, .875, 1.34, .7, .012, 'green', 0)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    mb.box(x + sx * .65, y + sy * .33, .33, .1, .1, .66, 'wood_dark', .015)
            for i in range(5):
                xx = x - .52 + i * .26
                mb.tube([(xx, y - .6, .97), (xx, y + .6, .97)], .016, 'steel', 6)
                mb.box(xx, y + (.62 if i % 2 else -.62), .97, .05, .12, .05, 'black', .01)
                for yy in (-.2, 0, .2):
                    mb.box(xx, y + yy, .94, .045, .06, .12, 'red' if i % 2 else 'blue', .01)
    one("games_foosball", C, foosball)

def court():
    C = "Court"
    x0, x1, y0, y1 = 17.5, 43.0, -22.6, -3.2
    room_floor("court_surround", x0, x1, y0, y1, 'floor_room')
    wall("court_wall_back", C, (x0, y1), (x1, y1), 3.2, .5)
    wall("court_wall_front", C, (x0, y0), (x1, y0), 2.5, .5, [(2.6, 5.6, 'arch'), (8.4, 11.4, 'arch'), (14.2, 17.2, 'arch'), (20.0, 23.0, 'arch')])
    wall("court_wall_left", C, (x0, y0), (x0, y1), 3.0, .5, [(12.6, 15.8, 'door')], door_out=1)
    wall("court_wall_right", C, (x1, y0), (x1, y1), 3.0, .5, [(2.0, 5.2, 'door')], door_out=-1)
    posts("court", C, [(x0, y0), (x1, y0), (x0, y1), (x1, y1)], 3.35)
    one("court_tiled_wall", C, lambda mb: (mb.box(32.8, y1 - .28, 1.75, 18.0, .08, 1.9, 'zellige', 0),
                                            mb.box(32.8, y1 - .3, 2.78, 18.2, .1, .14, 'cap', .02)))
    def surface(mb):
        def rect(ax, bx, ay, by, m, z):
            mb.add([(ax, ay, z), (bx, ay, z), (bx, by, z), (ax, by, z)], [(0, 1, 2, 3)], m)
        rect(23.6, 42.4, -22.1, -3.75, 'teal', .022)
        rect(24.4, 40.9, -21.3, -4.6, 'courtwood', .026)
        def line(pts, w=.13, z=.032):
            P = [Vector(p) for p in pts]
            closed = (P[0] - P[-1]).length < 1e-3
            if closed:
                P.pop()
            n = len(P)
            verts = []
            for i, p in enumerate(P):
                d0 = (p - P[i - 1]).normalized() if (i > 0 or closed) else (P[1] - p).normalized()
                d1 = (P[(i + 1) % n] - p).normalized() if (i < n - 1 or closed) else d0
                n0 = Vector((-d0.y, d0.x)); n1 = Vector((-d1.y, d1.x))
                m = (n0 + n1).normalized()
                off = m * (w / 2) / max(.3, m.dot(n0))
                verts += [(p.x - off.x, p.y - off.y, z), (p.x + off.x, p.y + off.y, z)]
            faces = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n if closed else n - 1)]
            mb.add(verts, faces, 'white')
        def arc(c, r, a0, a1, n=40):
            return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        cy = -12.9
        line([(25.0, -20.7), (40.4, -20.7), (40.4, -5.2), (25.0, -5.2), (25.0, -20.7)])
        rect(35.0, 40.34, cy - 2.6, cy + 2.6, 'teal', .029)
        line([(40.4, cy - 2.6), (35.0, cy - 2.6), (35.0, cy + 2.6), (40.4, cy + 2.6)])
        line(arc((35.0, cy), 2.6, 90, 270))
        line([(40.4, cy + 6.9)] + arc((37.6, cy), 6.9, 90, 270) + [(40.4, cy - 6.9)])
        line(arc((25.0, cy), 2.2, -90, 90), z=.036)
    one("court_floor_markings", C, surface)
    pl("court_hoop", A.hoop(), C, 41.55, -12.9)
    def bleachers(mb):
        for i in range(3):
            h = .42 * (i + 1)
            xa, xb = 23.2 - 1.25 * (i + 1), 23.2 - 1.25 * i
            mb.box((xa + xb) / 2, -16.9, h / 2, xb - xa, 9.8, h, 'grey_light', .04)
            for k in range(3):
                mb.box(xb - .42, -16.9 + (k - 1) * 3.2, h + .03, .72, 3.0, .07, 'teal', .025)
    one("court_bleachers", C, bleachers)
    pl("court_ball1", A.ball(), C, 33.0, -11.4)
    for i in range(3):
        pl(f"court_ball_rack{i}", A.ball(), C, 24.2 + i * .34, -4.3)
    bench("court_bench", 29.0, -3.95, 0, 3.6, C)
    plants(C, [(18.8, -4.6), (42.0, -4.4), (18.8, -21.4)], 1.25)

# ================================================================== plaza dressing
def dressing():
    bench("plaza_bench", -15.4, 2.4, 0)
    noticeboard("plaza_noticeboard", -15.4, 4.4)
    plants("Plaza", [(-18.4, 2.2), (-13.0, 4.9), (10.4, 6.4), (19.2, 9.6), (-12.6, -31.6), (10.8, -31.6),
                     (-21.6, 8.0), (21.6, -1.0)], 1.5)
    plants("Gate", [(-13.2, 19.3), (-5.3, 19.0), (5.3, 19.0), (13.2, 19.3)], 1.7)
    plants("Portal", [(-9.3, -37.0), (7.7, -37.0)], 1.9)
    plants("Shell", [(-43.3, 29.8), (-39.6, 33.1), (-15.6, 33.4), (15.6, 33.4), (39.6, 33.1), (43.3, 29.8),
                     (-43.3, 6.0), (43.3, -1.6), (43.3, 14), (-43.3, -24), (43.3, -27), (-39, -33.2), (39, -33.2), (-43.4, -6)], 1.5)

# ================================================================== people
def people(lecture_seats):
    C = "People"
    n = [0]
    def put(pose, x, y, dx=0, dy=-1, z=0.0, st=None, female=None, pack=True, tag="student"):
        i = n[0]; n[0] += 1
        st = dict(st or A.style((i * 5) % 37, female))
        if not pack:
            st['pack'] = None
        o = pl(f"person_{i:02d}_{tag}_{pose}", A.person(pose, st), C, x, y, z, face(dx, dy))
        return o
    # tree bench (facing outward)
    for k, (a, pose) in enumerate(((200, 'sit_type'), (245, 'sit_read'), (300, 'sit_read'), (15, 'sit_type'))):
        t = math.radians(a)
        put(pose, TREE[0] + 5.22 * math.cos(t), TREE[1] + 5.22 * math.sin(t), math.cos(t), math.sin(t), female=k in (0, 2), pack=pose != 'sit_type')
    # library
    put('sit_read', -34.5, 27.5, 0, -1, female=True, pack=False)
    put('sit_type', -23.7, 27.5, 0, -1, female=False, pack=False)
    pl("library_laptop1", A.laptop(), "Library", -28.8, 15.45, .78, 0)
    pl("library_laptop2", A.laptop(), "Library", -34.8, 15.35, .78, 0)
    put('sit_type', -30.4, 14.1, 0, 1, female=False, pack=False)
    put('sit_read', -28.8, 15.9, 0, -1, female=True, pack=False)
    put('stand', -34.3, 20.0, 1, 0)
    # lab
    put('stand', -33.6, 10.0, 0, 1, female=True, pack=False)
    # cafe
    put('stand', -33.6, -3.0, 0, -1, female=False, pack=False, st=dict(A.style(40, False), top='white', pants='dark', key='barista'), tag="barista")
    for x, y, fem in ((-35.8, -9.8, None), (-27.8, -13.0, None)):
        put('sit_type', x - .98, y, 1, 0, female=fem, pack=False)
        put('sit', x + .98, y, -1, 0, female=True if x < -26 else False, pack=False)
    # lecture
    for (x, y, z, rz) in lecture_seats:
        o = put('sit_type', x, y, z=z, pack=False)
        o.rotation_euler.z = rz
    put('chat', 33.0, 25.6, -.4, -1, z=.2, pack=False, female=False, tag="lecturer")
    # games
    put('chat', 28.6, 6.1, 1, 0)
    put('chat', 32.6, 6.1, -1, 0)
    # court: two on bleachers, three on the floor
    put('sit', 21.75, -15.6, 1, .1, z=.42 * 2 + .06 - .47, female=False, pack=False)
    put('sit', 21.75, -14.3, 1, -.1, z=.42 * 2 + .06 - .47, female=True, pack=False)
    put('walk', 34.0, -17.8, 1, .25)
    # plaza
    for x, y, dx, dy in ((-15.6, 11.3, 1, .2), (-14.2, 11.5, -1, -.2)):
        put('chat', x, y, dx, dy)
    for x, y, dx, dy, pose in ((-12.0, -12.0, 1, .4, 'walk'), (-10.7, -11.5, 1, .4, 'walk2'), (12.5, -12.5, -1, .3, 'walk'),
                               (-3.0, -19.0, .8, -.6, 'walk2'), (6.0, 13.5, -1, -.2, 'walk'),
                               (19.0, -27.0, -1, .1, 'walk')):
        put(pose, x, y, dx, dy)
    put('stand', 14.4, 4.6, .3, 1)
    put('stand', 15.2, 7.55, 0, -1, female=True, pack=False, tag="receptionist")
    put('walk', -2.0, -34.2, 0, 1, female=False)
    put('walk2', .7, -34.8, 0, 1, female=True)
    # gate passage
    for x, y, dx, dy, pose in ((-9.6, 24.5, 0, -1, 'walk'), (1.8, 24.0, -.3, 1, 'walk2'), (9.6, 25.5, 0, -1, 'stand')):
        put(pose, x, y, dx, dy)
    # corridors
    for x, y, dx, dy, pose in ((-43.0, 17.5, 0, -1, 'walk'), (-42.1, 17.7, 0, -1, 'walk2'), (-42.6, -3.0, .05, 1, 'walk'),
                               (42.6, 19.0, 0, -1, 'walk2'), (42.9, -7.5, 0, 1, 'walk'), (24.0, 32.5, -1, 0, 'walk')):
        put(pose, x, y, dx, dy)
    for x, y, dx, dy in ((-24.5, 32.4, 1, -.1), (29.0, -28.6, -.6, 1)):
        put('walk', x, y, dx, dy, st=A.style(0, guard=True), tag="guard")
    return n[0]

# ================================================================== camera & light
CAM_TH, CAM_D, CAM_F, CAM_TY, CAM_CX, CAM_CY = math.radians(43.7258), 909.72, 15547.25, 1.5365, 834.84, 469.13

def main_camera():
    cam = bpy.data.cameras.new("Cam_Overview")
    cam.sensor_width = 36
    cam.lens = CAM_F * 36 / 1672 * .955
    cam.shift_x = (836 - CAM_CX) / 1672
    cam.shift_y = (CAM_CY - 470.5 - 6) / 1672
    cam.clip_start, cam.clip_end = 20, 3000
    o = bpy.data.objects.new("Cam_Overview", cam)
    o.location = (0, CAM_TY - CAM_D * math.cos(CAM_TH), CAM_D * math.sin(CAM_TH))
    o.rotation_euler = (PI / 2 - CAM_TH, 0, 0)
    coll("Lights_Camera").objects.link(o)
    bpy.context.scene.camera = o
    return o

def close_camera(name, target, dist, pitch, yaw=0.0, lens=70):
    cam = bpy.data.cameras.new("Cam_" + name)
    cam.lens = lens
    cam.clip_start, cam.clip_end = 1, 2000
    o = bpy.data.objects.new("Cam_" + name, cam)
    p, yw = math.radians(pitch), math.radians(yaw)
    fwd = Vector((math.sin(yw) * math.cos(p), math.cos(yw) * math.cos(p), -math.sin(p)))
    o.location = Vector(target) - fwd * dist
    o.rotation_euler = fwd.to_track_quat('-Z', 'Y').to_euler()
    coll("Lights_Camera").objects.link(o)
    return o

VIEWS = dict(
    library=((-29.8, 20.0, .8), 62, 47, 0, 80),
    lab=((-31.7, 6.0, .8), 46, 47, 0, 80),
    cafe=((-29.3, -10.8, .8), 70, 47, 0, 80),
    lecture=((30.1, 20.5, 1.0), 58, 43, 0, 80),
    games=((33.6, 6.2, .8), 40, 45, 0, 80),
    court=((30.3, -12.8, .8), 74, 47, -8, 80),
    plaza_tree=((-.8, -.6, 3.0), 62, 32, 0, 72),
    front_gate=((-.6, -35, 5.0), 52, 17, 0, 52),
    back_gate=((0, 21, 8.0), 62, 8, 0, 55),
    eye_level=((3.0, 12.0, 2.8), 34, 3, 8, 26))

def lighting():
    def sun(name, towards, energy, color, angle):
        l = bpy.data.lights.new(name, 'SUN')
        l.energy, l.color, l.angle = energy, color, math.radians(angle)
        o = bpy.data.objects.new(name, l)
        o.rotation_euler = Vector(towards).normalized().to_track_quat('Z', 'Y').to_euler()
        coll("Lights_Camera").objects.link(o)
        return o
    sundir = Vector((-.68, .28, .56)).normalized()
    sun("Sun_low_warm", sundir, 3.9, (1.0, .76, .48), 2.2)
    sun("Sun_soft_fill", (.3, -.85, .6), .75, (1.0, .88, .78), 40)
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (.80, .70, .66, 1)
    bg.inputs['Strength'].default_value = .55
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    sky = nt.nodes.new('ShaderNodeBackground')
    sky.inputs['Color'].default_value = (.36, .55, .76, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    mix_ = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix_.inputs['Fac'])
    nt.links.new(bg.outputs['Background'], mix_.inputs[1])
    nt.links.new(sky.outputs['Background'], mix_.inputs[2])
    nt.links.new(mix_.outputs['Shader'], out.inputs['Surface'])
    # high invisible slats: soft diagonal light streaks across the floor (render only)
    M('gobo', '#000000', 1.0, alpha=.42)
    mb = MB()
    flat = Vector((sundir.x, sundir.y, 0)).normalized()
    across = Vector((-flat.y, flat.x, 0))
    ang = math.atan2(flat.y, flat.x)
    r = random.Random(2)
    H = 45.0
    shift = sundir * (H / sundir.z)
    s = -75.0
    while s < 75:
        w_ = r.uniform(.7, 1.8)
        c = across * s + Vector((shift.x, shift.y, H))
        mb.box(c.x, c.y, c.z, 170, w_, .05, 'gobo', 0, rz=ang)
        s += w_ + r.uniform(1.6, 4.2)
    g = obj("gobo_light_streaks", mb.mesh("gobo_light_streaks"), "Lights_Camera")
    for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
        setattr(g, a, False)
    g.hide_viewport = True

# ================================================================== walkability
def walk_check():
    lc = bpy.context.view_layer.layer_collection.children
    lc['People'].exclude = True
    gob = bpy.data.objects['gobo_light_streaks']
    gob.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    res = .25
    nx, ny = int(90 / res), int(75 / res)
    blocked = bytearray(nx * ny)
    who = {}
    walkable = ('floor', 'star_', 'step_', 'stage_', 'court_floor', 'ground')
    for j in range(ny):
        for i in range(nx):
            x, y = -45 + (i + .5) * res, -39 + (j + .5) * res
            hit, loc, _, _, ob, _ = sc.ray_cast(dg, (x, y, 1.9), (0, 0, -1), distance=1.6)
            if hit and not ob.name.startswith(walkable):
                blocked[j * nx + i] = 1; who[(i, j)] = ob.name
    fat = bytearray(blocked)
    for j in range(1, ny - 1):
        for i in range(1, nx - 1):
            if blocked[j * nx + i]:
                for dj in (-1, 0, 1):
                    for di in (-1, 0, 1):
                        fat[(j + dj) * nx + i + di] = 1
    cell = lambda x, y: (int((x + 45) / res), int((y + 39) / res))
    seen = bytearray(nx * ny)
    s = cell(-.8, -37.0)
    stack = [s]; seen[s[1] * nx + s[0]] = 1
    while stack:
        i, j = stack.pop()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < nx and 0 <= b < ny and not seen[b * nx + a] and not fat[b * nx + a]:
                seen[b * nx + a] = 1; stack.append((a, b))
    targets = dict(entrance_hall=(-.8, -33), plaza=(8, -15), gate_passage_c=(0, 28), gate_arch_c=(0, 21.8), gate_arch_L=(-9.4, 21.8),
                   gate_arch_R=(9.4, 21.8), corridor_W=(-42.4, 8), corridor_E=(43.6, 8), corridor_N=(-30, 32), corridor_S=(30, -29),
                   library_in=(-38, 16), library_door_R=(-20.8, 24), lab_door_L=(-38.3, 5.8), lab_door_R=(-25.2, 5.8), cafe_L=(-38.8, -12.5),
                   cafe_R=(-20.0, -8.4), lecture_L=(21.0, 23.4), lecture_R=(39.2, 23.4), games_L=(27.8, 4.6), games_R=(39.7, 4.6),
                   court_L=(19.0, -8.4), court_R=(41.8, -18.9))
    bad = []
    for k, (x, y) in targets.items():
        i, j = cell(x, y)
        ok = any(seen[(j + b) * nx + i + a] for a in range(-2, 3) for b in range(-2, 3))
        if not ok:
            names = sorted({who.get((i + a, j + b)) for a in range(-4, 5) for b in range(-4, 5)} - {None})
            bad.append((k, names[:6]))
    print("WALK_CHECK reached %d/%d" % (len(targets) - len(bad), len(targets)))
    for b in bad:
        print("WALK_BLOCKED", b)
    lc['People'].exclude = False

# ================================================================== render / export
def setup_render(samples, w, h):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == kind
                    sc.cycles.device = 'GPU'
                    print("RENDER_DEVICE", kind)
                    break
            except TypeError:
                pass
    except Exception as e:
        print("GPU setup failed", e)
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .02
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 24
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = .08
    sc.render.image_settings.file_format = 'PNG'

def render(names, draft):
    sc = bpy.context.scene
    main = bpy.data.objects['Cam_Overview']
    os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)
    for n in names:
        if n == 'overview':
            sc.camera = main
            w, h = (1672, 941) if draft else (2560, 1440)
        else:
            sc.camera = bpy.data.objects['Cam_' + n]
            w, h = (1280, 720) if draft else (1920, 1080)
        setup_render(24 if draft else 96, w, h)
        sc.render.filepath = os.path.join(HERE, "_work" if draft else "renders", n + ".png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            print("GPU render failed, retrying on CPU:", e)
            sc.cycles.device = 'CPU'
            bpy.ops.render.render(write_still=True)
        print("RENDERED", n, flush=True)
    sc.camera = main

def stats():
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.startswith('gobo')]
    tri = {}
    for o in obs:
        me = o.data
        if me.name not in tri:
            tri[me.name] = sum(len(p.vertices) - 2 for p in me.polygons)
    print("STATS objects=%d unique_meshes=%d unique_tris=%d instanced_tris=%d materials=%d" % (
        len(obs), len(tri), sum(tri.values()), sum(tri[o.data.name] for o in obs), len(bpy.data.materials) - 1))
    mn = [1e9] * 3; mx = [-1e9] * 3
    for o in obs:
        if o.name.startswith(('ground', 'gobo')):
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    print("BOUNDS", [round(v, 2) for v in mn], [round(v, 2) for v in mx])

# ================================================================== build
build_ground()
outer_shell()
gate()
portal()
flag()
star_mosaic()
tree()
reception()
library()
lab()
cafe()
seats = lecture()
games()
court()
dressing()
count = people(seats)
print("PEOPLE", count)
main_camera()
for k, v in VIEWS.items():
    close_camera(k, *v)
lighting()
setup_render(96, 2560, 1440)
bpy.context.view_layer.update()
stats()

if '--check' in ARGS:
    walk_check()

def viewport():
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type == 'VIEW_3D':
                sp = area.spaces.active
                sp.shading.type = 'MATERIAL'
                sp.clip_start, sp.clip_end = 2, 3000
                sp.region_3d.view_perspective = 'CAMERA'
                sp.overlay.show_overlays = False

if '--save' in ARGS:
    viewport()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "campus_map.blend"), compress=True)
    print("SAVED blend")

if '--render' in ARGS:
    which = ARGS[ARGS.index('--render') + 1]
    render(['overview'] + list(VIEWS) if which == 'all' else which.split(','), '--draft' in ARGS)

if '--export' in ARGS:
    bpy.data.objects.remove(bpy.data.objects['gobo_light_streaks'])
    bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "campus_map.glb"), export_format='GLB',
                              export_cameras=True, export_lights=False, export_yup=True)
    print("EXPORTED glb")
