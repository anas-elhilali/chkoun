"""Geometry builder, generated textures and materials for build_map.py."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
TEXDIR = os.path.join(HERE, "_work", "textures")

# ------------------------------------------------------------------ textures
def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)], np.float32)

def noise(n, beta, seed):
    """Tileable fractal noise in 0..1."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)))
    k = np.sqrt(np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2)
    k[0, 0] = 1
    f *= k ** (-beta)
    f[0, 0] = 0
    a = np.real(np.fft.ifft2(f))
    a = (a - a.mean()) / (a.std() + 1e-9)
    return np.clip(a * 0.22 + 0.5, 0, 1).astype(np.float32)

def save_img(name, arr, noncolor=False):
    os.makedirs(TEXDIR, exist_ok=True)
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    if noncolor:
        img.colorspace_settings.name = 'Non-Color'
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(arr, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(TEXDIR, name + ".png")
    img.file_format = 'PNG'
    img.save()
    img.pack()
    return img

def mix(a, b, t):
    return a + (b - a) * t[..., None]

def tex_stone(name, base, dark, seed, blocks=True):
    n = 512
    a = noise(n, 1.4, seed); b = noise(n, 0.3, seed + 1)
    col = mix(rgb(base), rgb(dark), np.clip((a - .5) * 1.3 + .35 + (b - .5) * .5, 0, 1))
    if blocks:
        y, x = np.mgrid[0:n, 0:n]
        row = (y // 128)
        xx = (x + (row % 2) * 128) % 256
        joint = ((y % 128) < 3) | (xx < 3)
        tone = np.random.default_rng(seed).random((4, 3))[row, ((x + (row % 2) * 128) // 256) % 3]
        col = col * (0.965 + 0.06 * tone[..., None])
        col = np.where(joint[..., None], col * 0.90, col)
    return save_img(name, col)

def tex_terrazzo(name):
    n = 768
    r = np.random.default_rng(7)
    col = mix(rgb('#E6D9CC'), rgb('#DCCBBB'), noise(n, 1.5, 3))
    y, x = np.mgrid[0:n, 0:n]
    for colr, cnt, rad in (('#C3AD9A', 2600, 3.0), ('#F6EEE4', 3200, 3.2), ('#A99283', 700, 2.4), ('#D8B9A0', 900, 3.6)):
        px = r.integers(0, n, cnt); py = r.integers(0, n, cnt)
        rr = r.uniform(.5, 1, cnt) * rad
        for i in range(cnt):
            q = int(rr[i]) + 1
            ys = np.arange(-q, q + 1); xs = np.arange(-q, q + 1)
            m = (xs[None, :] ** 2 + ys[:, None] ** 2 * 1.7) <= rr[i] ** 2
            yy = (py[i] + ys) % n; xx = (px[i] + xs) % n
            sub = col[np.ix_(yy, xx)]
            sub[m] = rgb(colr)
            col[np.ix_(yy, xx)] = sub
    joint = ((x % 384) < 2) | ((y % 384) < 2)
    col = np.where(joint[..., None], col * .93, col)
    return save_img(name, col)

def tex_parquet(name):
    n = 768; L = 4; w = n // 16   # herringbone, plank length L*w
    y, x = np.mgrid[0:n, 0:n]
    cx = x // w; cy = y // w
    t = (cx - cy) % (2 * L)
    horiz = t < L
    pid = np.where(horiz, (cx - t) * 31 + cy * 17, cx * 13 + (cy - (2 * L - 1 - t)) * 29)
    r = np.random.default_rng(11).random(4096).astype(np.float32)
    tone = r[np.mod(pid, 4096)]
    grain = noise(n, 1.0, 5)
    gr = np.where(horiz, grain, grain.T)
    col = mix(rgb('#B9763F'), rgb('#D99E62'), tone)
    col = col * (0.88 + 0.24 * gr[..., None])
    edge = np.where(horiz, ((y % w) < 2) | ((t == 0) & ((x % w) < 2)),
                    ((x % w) < 2) | ((t == L) & ((y % w) > w - 3)))
    col = np.where(edge[..., None], col * .72, col)
    return save_img(name, col)

def tex_planks(name, c1, c2, seed, rows=16):
    n = 768; w = n // rows
    y, x = np.mgrid[0:n, 0:n]
    r = np.random.default_rng(seed).random((rows, 8)).astype(np.float32)
    off = (r[:, 0] * n).astype(int)
    xs = (x + off[y // w]) % n
    tone = r[y // w, xs // (n // 4)]
    g = noise(n, 1.1, seed + 1)
    g2 = np.roll(g, 3, 1)
    col = mix(rgb(c1), rgb(c2), tone) * (0.92 + 0.16 * ((g + g2) / 2)[..., None])
    edge = ((y % w) < 2) | ((xs % (n // 4)) < 2)
    col = np.where(edge[..., None], col * .8, col)
    return save_img(name, col)

def star8(u, v, a):
    """signed distance-like value for an 8 point star, <0 inside."""
    sq = np.maximum(np.abs(u), np.abs(v)) - a
    di = (np.abs(u) + np.abs(v)) / math.sqrt(2) - a
    return np.minimum(sq, di)

def tex_zellige(name, seed=2, c_star='#E9DEC6', c_bg='#1F7A78', c_cross='#2E9A93', c_dot='#0F4C55'):
    n = 512; cells = 4; cs = n / cells
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    u = (x % cs) / cs - .5; v = (y % cs) / cs - .5
    u2 = ((x + cs / 2) % cs) / cs - .5; v2 = ((y + cs / 2) % cs) / cs - .5
    s1 = star8(u, v, .30); s2 = star8(u2, v2, .19)
    col = np.tile(rgb(c_bg), (n, n, 1))
    col[s1 < 0] = rgb(c_star)
    col[star8(u, v, .19) < 0] = rgb(c_cross)
    col[star8(u, v, .09) < 0] = rgb(c_dot)
    col[s2 < 0] = rgb(c_cross)
    col[star8(u2, v2, .08) < 0] = rgb(c_star)
    grout = (np.abs(s1) < .018) | (np.abs(s2) < .016) | (np.abs(star8(u, v, .19)) < .012)
    col[grout] = rgb('#CFC3A8')
    col *= (0.9 + 0.2 * noise(n, .6, seed))[..., None]
    return save_img(name, col)

def arabesque_height(n, cells):
    cs = n / cells
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    u = (x % cs) / cs - .5; v = (y % cs) / cs - .5
    u2 = ((x + cs / 2) % cs) / cs - .5; v2 = ((y + cs / 2) % cs) / cs - .5
    h = np.zeros((n, n), np.float32)
    for d, w in ((np.abs(star8(u, v, .36)), .035), (np.abs(star8(u, v, .20)), .028),
                 (np.abs(star8(u2, v2, .20)), .03), (np.abs(np.hypot(u, v) - .09), .025),
                 (np.abs(np.abs(u) - np.abs(v)) + (np.hypot(u, v) < .36) * 9, .025),
                 (np.minimum(np.abs(u2), np.abs(v2)) + (np.hypot(u2, v2) > .2) * 9, .022)):
        h = np.maximum(h, np.clip(1.6 - d / w, 0, 1))
    return h

def tex_carved(name, base, groove):
    n = 512
    h = arabesque_height(n, 3)
    col = mix(rgb(groove), rgb(base), h) * (0.95 + 0.1 * noise(n, 1.2, 8))[..., None]
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.6
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.6
    nrm = np.dstack([-dx, -dy, np.ones_like(h)])
    nrm /= np.linalg.norm(nrm, axis=2)[..., None]
    return save_img(name, col), save_img(name + "_n", nrm * .5 + .5, True)

# ------------------------------------------------------------------ materials
MATS = {}
TILE = {}

def lin(c):
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c)

def M(name, color='#888888', rough=.6, metal=0.0, tex=None, tile=1.0, normal=None,
      alpha=1.0, emit=None, emit_strength=0.0, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    c = lin(rgb(color).tolist())
    b.inputs['Base Color'].default_value = (*c, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*c, alpha)
    m.roughness = rough
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = tex
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = normal
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = .8
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND'
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(rgb(emit).tolist()), 1)
        b.inputs['Emission Strength'].default_value = emit_strength
    MATS[name] = m
    TILE[name] = tile
    return m

def make_materials():
    stone = tex_stone("t_sandstone", '#E9C798', '#D3A873', 1)
    cream = tex_stone("t_cream", '#F5E4C6', '#E6CCA3', 4, blocks=False)
    M('stone', '#E3BF90', .8, tex=stone, tile=4.0)
    M('cap', '#F4E3C4', .7, tex=cream, tile=3.0)
    M('plaster', '#EBCDA4', .85, tex=cream, tile=5.0)
    carved, cn = tex_carved("t_carved", '#F1D7B0', '#C79B6C')
    M('carved', '#E8C9A0', .8, tex=carved, normal=cn, tile=2.4)
    M('relief', '#F6E2BF', .75)
    M('floor', '#E2D4C6', .42, tex=tex_terrazzo("t_terrazzo"), tile=5.0)
    M('floor_room', '#CDB29C', .5, tex=tex_stone("t_roomfloor", '#D3B8A2', '#BFA08A', 9), tile=5.0)
    M('floor_lab', '#BFB0A6', .4, tex=tex_stone("t_labfloor", '#C3B5AB', '#B0A097', 12), tile=4.0)
    M('parquet', '#C98C52', .45, tex=tex_parquet("t_parquet"), tile=4.0)
    M('courtwood', '#E0A862', .3, tex=tex_planks("t_court", '#D7994F', '#EDBB74', 21), tile=4.0)
    M('zellige', '#2A827E', .25, tex=tex_zellige("t_zellige"), tile=1.6)
    M('zellige_fine', '#2A827E', .25, tex=tex_zellige("t_zellige2", 5, '#D9C79A', '#17605F', '#2E8F86', '#E8DDC0'), tile=1.0)
    wood = tex_planks("t_wood", '#9C5D2C', '#B97A40', 31, 24)
    M('wood', '#A8692F', .5, tex=wood, tile=2.0)
    M('wood_light', '#C98E55', .45, tex=tex_planks("t_woodl", '#C38A50', '#D9A66C', 41, 24), tile=2.0)
    M('wood_dark', '#7A4520', .55)
    M('lattice', '#A0602A', .5)
    flat = dict(
        teal='#1F7A78', teal_dark='#12555C', teal_light='#3FA39B', sand='#E8D8B4', white='#F4F1EA',
        ground='#0B4650', terracotta='#C46A3C', terracotta_light='#D98552', soil='#5C3B22', moss='#5E7A2E',
        trunk='#76573A', trunk_dark='#5A4029', leaf_olive='#98A86C', leaf_olive2='#B9C394', leaf_olive3='#758A50',
        palm='#3F7F33', palm2='#5C9C3C', black='#17171A', dark='#2B2D33', grey='#8A8D92', grey_light='#C9C9C6',
        burgundy='#8E2D42', burgundy_dark='#6A1F31', mustard='#D89A1E', chalk='#1E5A40', chalkline='#E8EFE6',
        blue_table='#2A62C9', red='#C4202B', green='#14663A', orange='#E8702A', yellow='#E8C24A', blue='#3367B5',
        pink='#C4607E', purple='#6E4C8C', maroon='#7E2F35', navy='#1D2A4D', denim='#3B567E', khaki='#8A7658',
        cream_cloth='#E9E2D5', skin1='#E6B08A', skin2='#C78C64', skin3='#A56B48', hair_black='#1F1714',
        hair_brown='#4A2D1C', bread='#D99A45', paper='#F1EBDD', cork='#B98652', bag_brown='#6B4126')
    for k, v in flat.items():
        M(k, v, .65)
    M('gold', '#D9A441', .28, 1.0)
    M('brass', '#C8923A', .35, 1.0)
    M('steel', '#B9BEC4', .3, 1.0)
    M('glass', '#BFE3E6', .06, alpha=.22)
    M('board', '#E4F4F6', .1, alpha=.55)
    M('glass_blue', '#4FB6D9', .08, alpha=.6)
    M('lamp_green', '#1E8A4A', .2, emit='#3CBF6A', emit_strength=.25)
    M('glow', '#FFE2AA', .5, emit='#FFD890', emit_strength=2.0)
    M('screen', '#9FD6F0', .3, emit='#8ECBEA', emit_strength=.7)

# ------------------------------------------------------------------ builder
class MB:
    def __init__(self):
        self.v = []; self.f = []; self.m = []; self.s = []

    def add(self, verts, faces, mat, smooth=False, mtx=None):
        n = len(self.v)
        if mtx is not None:
            verts = [mtx @ Vector(p) for p in verts]
        self.v.extend([tuple(p) for p in verts])
        for f in faces:
            self.f.append([i + n for i in f]); self.m.append(mat); self.s.append(smooth)

    def box(self, x, y, z, sx, sy, sz, mat, b=0.02, rz=0.0, rx=0.0, ry=0.0):
        """box centred at x,y,z with chamfer b."""
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        b = min(b, hx * .45, hy * .45, hz * .45)
        mtx = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')
        if b <= 0.004:
            v = [(i * hx, j * hy, k * hz) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
            f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
            return self.add(v, f, mat, False, mtx)
        v = []; idx = {}
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    for a in range(3):
                        p = [i * (hx - b), j * (hy - b), k * (hz - b)]
                        p[a] = (i * hx, j * hy, k * hz)[a]
                        idx[(i, j, k, a)] = len(v); v.append(p)
        f = []
        def face(ids):
            pts = [Vector(v[i]) for i in ids]
            nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            c = sum(pts, Vector()) / len(pts)
            f.append(ids if nrm.dot(c) > 0 else ids[::-1])
        sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for a in range(3):
            for s in (-1, 1):
                ids = []
                for p, q in sq:
                    k = [p, q]; k.insert(a, s)
                    ids.append(idx[(*k, a)])
                face(ids)
        for a in range(3):          # edges running along axis a
            o = [i for i in range(3) if i != a]
            for p, q in sq:
                k0 = [0, 0, 0]; k0[o[0]] = p; k0[o[1]] = q
                k1 = list(k0); k0[a] = -1; k1[a] = 1
                face([idx[(*k0, o[0])], idx[(*k1, o[0])], idx[(*k1, o[1])], idx[(*k0, o[1])]])
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    face([idx[(i, j, k, 0)], idx[(i, j, k, 1)], idx[(i, j, k, 2)]])
        self.add(v, f, mat, False, mtx)

    def tube(self, pts, radii, mat, seg=10, smooth=True, caps=True):
        pts = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(pts)
        verts = []; prev = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if prev is None:
                ref = Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 1, 0))
            else:
                ref = prev
            u = (ref - d * ref.dot(d)).normalized(); w = d.cross(u); prev = u
            for k in range(seg):
                a = 2 * math.pi * k / seg
                verts.append(p + (u * math.cos(a) + w * math.sin(a)) * radii[i])
        faces = []
        for i in range(len(pts) - 1):
            for k in range(seg):
                a = i * seg + k; b = i * seg + (k + 1) % seg
                faces.append((a, b, b + seg, a + seg))
        self.add(verts, faces, mat, smooth)
        if caps:
            self.add(verts[:seg], [tuple(range(seg - 1, -1, -1))], mat)
            self.add(verts[-seg:], [tuple(range(seg))], mat)

    def cyl(self, x, y, z0, z1, r, mat, seg=16, r1=None, smooth=True):
        self.tube([(x, y, z0), (x, y, z1)], [r, r if r1 is None else r1], mat, seg, smooth)

    def lathe(self, x, y, profile, mat, seg=18, smooth=True):
        """profile: list of (r, z)."""
        verts = []
        for r, z in profile:
            for k in range(seg):
                a = 2 * math.pi * k / seg
                verts.append((x + r * math.cos(a), y + r * math.sin(a), z))
        faces = []
        for i in range(len(profile) - 1):
            for k in range(seg):
                a = i * seg + k; b = i * seg + (k + 1) % seg
                faces.append((a, b, b + seg, a + seg))
        self.add(verts, faces, mat, smooth)

    def ball(self, c, r, mat, seg=12, rings=8, sc=(1, 1, 1), smooth=True, t0=0.0, t1=1.0):
        prof = []
        for i in range(rings + 1):
            a = -math.pi / 2 + math.pi * (t0 + (t1 - t0) * i / rings)
            prof.append((r * math.cos(a), r * math.sin(a)))
        verts = []
        for pr, pz in prof:
            for k in range(seg):
                a = 2 * math.pi * k / seg
                verts.append((c[0] + pr * math.cos(a) * sc[0], c[1] + pr * math.sin(a) * sc[1], c[2] + pz * sc[2]))
        faces = []
        for i in range(rings):
            for k in range(seg):
                a = i * seg + k; b = i * seg + (k + 1) % seg
                faces.append((a, b, b + seg, a + seg))
        self.add(verts, faces, mat, smooth)

    def prism_xz(self, poly, y0, y1, mat, side_mat=None):
        """polygon of (x,z) extruded along y from y0 (front) to y1."""
        n = len(poly)
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if area < 0:
            poly = poly[::-1]
        tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in poly]])
        front = [(p[0], y0, p[1]) for p in poly]
        back = [(p[0], y1, p[1]) for p in poly]
        ff = []; fb = []
        for t in tris:
            a, b, c = (poly[i] for i in t)
            ccw = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
            t = list(t) if ccw else list(t)[::-1]
            ff.append(t); fb.append(t[::-1])
        self.add(front, ff, mat)
        self.add(back, fb, mat)
        sides = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        self.add(front + back, sides, side_mat or mat)

    def prism_xy(self, poly, z0, z1, mat):
        n = len(poly)
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if area < 0:
            poly = poly[::-1]
        tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in poly]])
        top = [(p[0], p[1], z1) for p in poly]
        ff = []
        for t in tris:
            a, b, c = (poly[i] for i in t)
            ccw = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
            ff.append(list(t) if ccw else list(t)[::-1])
        self.add(top, ff, mat)
        bot = [(p[0], p[1], z0) for p in poly]
        self.add(bot, [f[::-1] for f in ff], mat)
        self.add(bot + top, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat)

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        names = list(dict.fromkeys(self.m))
        for n in names:
            me.materials.append(MATS[n])
        ix = {n: i for i, n in enumerate(names)}
        me.polygons.foreach_set('material_index', [ix[n] for n in self.m])
        me.polygons.foreach_set('use_smooth', self.s)
        uv = me.uv_layers.new(name="UVMap")
        data = np.zeros(len(me.loops) * 2, np.float32)
        li = 0
        V = self.v
        for f, mn in zip(self.f, self.m):
            a, b, c = Vector(V[f[0]]), Vector(V[f[1]]), Vector(V[f[2]])
            nr = (b - a).cross(c - a)
            ax, ay, az = abs(nr.x), abs(nr.y), abs(nr.z)
            t = TILE.get(mn, 1.0)
            for i in f:
                p = V[i]
                if az >= ax and az >= ay:
                    u, v = p[0], p[1]
                elif ay >= ax:
                    u, v = p[0], p[2]
                else:
                    u, v = p[1], p[2]
                data[li] = u / t; data[li + 1] = v / t; li += 2
        uv.data.foreach_set('uv', data)
        me.update()
        return me

# ------------------------------------------------------------------ objects
COLL = {}
CACHE = {}

def coll(name):
    if name not in COLL:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        COLL[name] = c
    return COLL[name]

def obj(name, mesh, collection, loc=(0, 0, 0), rz=0.0, scale=None):
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    o.rotation_euler = (0, 0, rz)
    if scale:
        o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    coll(collection).objects.link(o)
    return o

def asset(key, fn):
    """build once, instance after."""
    if key not in CACHE:
        mb = MB()
        fn(mb)
        CACHE[key] = mb.mesh(key)
    return CACHE[key]

def one(name, collection, fn, loc=(0, 0, 0), rz=0.0):
    mb = MB()
    fn(mb)
    return obj(name, mb.mesh(name), collection, loc, rz)

# ------------------------------------------------------------------ patterns
def clip(p, q, x0, z0, x1, z1):
    dx, dz = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dz, p[1] - z0), (dz, z1 - p[1])):
        if abs(pp) < 1e-9:
            if qq < 0:
                return None
        else:
            r = qq / pp
            if pp < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
    if t0 >= t1:
        return None
    return ((p[0] + dx * t0, p[1] + dz * t0), (p[0] + dx * t1, p[1] + dz * t1))

def poly_segs(cx, cz, pts):
    return [((cx + pts[i][0], cz + pts[i][1]), (cx + pts[(i + 1) % len(pts)][0], cz + pts[(i + 1) % len(pts)][1])) for i in range(len(pts))]

def ring_pts(r, n, a0=0.0, r2=None):
    out = []
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        rr = r if (r2 is None or i % 2 == 0) else r2
        out.append((rr * math.cos(a), rr * math.sin(a)))
    return out

def grid_pattern(w, h, c):
    """repeating 8 point star lattice over a w x h rectangle centred on 0."""
    segs = []
    nx, nz = max(1, round(w / c)), max(1, round(h / c))
    cw, ch = w / nx, h / nz
    r = min(cw, ch) * .5
    for i in range(nx):
        for j in range(nz):
            x = -w / 2 + (i + .5) * cw; z = -h / 2 + (j + .5) * ch
            segs += poly_segs(x, z, ring_pts(r * .96, 16, 0, r * .62))
            segs += poly_segs(x, z, ring_pts(r * .34, 8, math.pi / 8))
            for k in range(8):
                a = math.pi / 4 * k
                segs.append(((x + r * .34 * math.cos(a + math.pi / 8), z + r * .34 * math.sin(a + math.pi / 8)),
                             (x + r * .62 * math.cos(a + math.pi / 8), z + r * .62 * math.sin(a + math.pi / 8))))
            for sx in (-1, 1):
                for sz in (-1, 1):
                    segs.append(((x + sx * cw / 2, z + sz * ch / 2), (x + sx * r * .68, z + sz * r * .68)))
    return segs

def rosette_pattern(s):
    """single large rosette for a square panel of side s."""
    R = s / 2
    segs = []
    segs += poly_segs(0, 0, ring_pts(R * .13, 8))
    segs += poly_segs(0, 0, ring_pts(R * .42, 16, 0, R * .24))
    segs += poly_segs(0, 0, ring_pts(R * .66, 16, math.pi / 8, R * .48))
    segs += poly_segs(0, 0, ring_pts(R * .97, 32, 0, R * .74))
    for k in range(16):
        a = 2 * math.pi * k / 16
        p = lambda r, aa: (r * math.cos(aa), r * math.sin(aa))
        segs.append((p(R * .13, a), p(R * .42, a)))
        segs.append((p(R * .42, a), p(R * .66, a + math.pi / 16)))
        segs.append((p(R * .42, a), p(R * .66, a - math.pi / 16)))
        segs.append((p(R * .74, a + math.pi / 16), p(R * 1.45, a + math.pi / 16)))
    for sx in (-1, 1):
        for sz in (-1, 1):
            segs += poly_segs(sx * R * .78, sz * R * .78, ring_pts(R * .2, 8, math.pi / 8))
    return segs

def bars(mb, segs, w, h, t, y, depth, mat, keep=None, cx=0, cz=0):
    for p, q in segs:
        c = clip(p, q, -w / 2, -h / 2, w / 2, h / 2)
        if not c:
            continue
        (x0, z0), (x1, z1) = c
        L = math.hypot(x1 - x0, z1 - z0)
        if L < .02:
            continue
        mx, mz = cx + (x0 + x1) / 2, cz + (z0 + z1) / 2
        if keep and not (keep(mx, mz) and keep(cx + x0, cz + z0) and keep(cx + x1, cz + z1)):
            continue
        mb.box(mx, y, mz, L + t * .6, depth, t, mat, 0, ry=-math.atan2(z1 - z0, x1 - x0))

def lattice_panel(w, h, cell=None, bar=.07, depth=.1, rosette=False, frame=.14):
    key = f"lattice_{w:.2f}x{h:.2f}_{cell}_{rosette}_{bar}"
    def fn(mb):
        segs = rosette_pattern(min(w, h)) if rosette else grid_pattern(w, h, cell or min(w, h) / 2)
        bars(mb, segs, w, h, bar, 0, depth, 'lattice')
        for s in (-1, 1):
            mb.box(0, 0, s * (h / 2 - frame / 2), w, depth * 1.5, frame, 'wood', .02)
            mb.box(s * (w / 2 - frame / 2), 0, 0, frame, depth * 1.52, h - 2 * frame, 'wood', .02)
    return asset(key, fn)
