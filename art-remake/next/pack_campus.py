"""Build game/campus_map.glb from the finished Blender campus export.

Run with Python + NumPy, then reimport the Godot project. Only the static
scenery is baked here. Positions in this Y-up GLB already use Godot metres.
"""
import json
import struct
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from loot_parts import split


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "blender-map" / "campus_map.glb"
TARGET = HERE / "game" / "campus_map.glb"

# The Blender scene has crowd extras in multiple collections, some with
# separate coat meshes, as well as balls suspended at their hands.
EXTRAS = ("person_", "court_player_", "lecture_games_player_", "lecture_games_foos_")
PROPS = ("court_game_ball", "lecture_games_ball_0", "lecture_games_ball_1")


# Freestanding furnishings and equipment. Architecture, installed counters,
# tier-mounted seats, permanent cabinets, lights and built-in shelves stay put.
MOVABLE = (
    "reception_", "plaza_bench", "plaza_board", "plaza_noticeboard", "plaza_palm", "plaza_planter",
    "library_table", "library_chair", "library_laptop", "library_lab_armchair",
    "library_lab_low_table", "library_lab_floor_lamp", "library_lab_desk", "library_lab_trolley",
    "library_lab_globe", "library_lab_stacks", "library_lab_spread", "library_lab_pack", "library_lab_laptop",
    "lab_fridge", "library_lab_bench", "library_lab_stool", "library_lab_skeleton", "library_lab_cart",
    "library_lab_lab_plant", "cafe_espresso", "cafe_lantern", "cafe_display", "cafe_cakestand",
    "cafe_counter_tea", "cafe_vendor", "cafe_table", "cafe_chair", "cafe_btable", "cafe_long_",
    "cafe_tea_table", "cafe_lounge_pot", "cafe_pouf", "lecture_lectern", "lecture_games_plant",
    "games_bench", "games_foosball", "lecture_games_table", "lecture_games_umpire",
    "court_bench", "court_score_table", "court_bottle", "court_bag", "court_towel",
    "court_ball_rack", "court_rack_ball", "court_water_cooler",
)


def movable(name):
    return name.startswith(MOVABLE) or "_plant_palm" in name or "_plant_bush" in name


def loot_id(name):
    return BASE_IDS.get(name, -1)


def rotation(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ], dtype="<f4")


def read_source(path):
    raw = path.read_bytes()
    magic, version, size, length, tag = struct.unpack_from("<4sIII4s", raw)
    assert (magic, version, size, tag) == (b"glTF", 2, len(raw), b"JSON")
    source = json.loads(raw[20:20+length])
    binary = memoryview(raw)[28+length:]
    assert len(source["buffers"]) == 1

    def view(i):
        v = source["bufferViews"][i]
        start = v.get("byteOffset", 0)
        assert "byteStride" not in v
        return binary[start:start+v["byteLength"]]

    arrays = []
    for a in source["accessors"]:
        dtype = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        cols = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        values = np.frombuffer(view(a["bufferView"]), dtype, a["count"]*cols, a.get("byteOffset", 0))
        arrays.append(values.reshape(-1, cols) if cols > 1 else values)
    return source, arrays, view


def base_ids():
    src, _, _ = read_source(SOURCE)
    names = sorted(n["name"] for n in src["nodes"] if "mesh" in n and movable(n["name"]))
    return {name: i+6 for i, name in enumerate(names)}


BASE_IDS = base_ids()
BASE_IDS["games_foosball_second"]=len(BASE_IDS)+6


def batch_material(m):
    """Keep albedo/normal maps, transparency and emission intact. Batch
    plain painted surfaces using their original linear RGB as vertex color.
    """
    pbr = m["pbrMetallicRoughness"]
    if "baseColorTexture" in pbr or "emissiveFactor" in m or "alphaMode" in m:
        return m, None
    metallic = pbr.get("metallicFactor", 1)
    roughness = pbr.get("roughnessFactor", 1)
    if metallic:
        name, roughness = "Metal", 0.32
    elif roughness < 0.45:
        name, roughness = "Gloss", 0.32
    else:
        name, roughness = "Paint", 0.65
    color = np.rint(np.array(pbr.get("baseColorFactor", [1]*4)) * 65535).astype("<u2")
    return dict(name=name, doubleSided=True,
                pbrMetallicRoughness=dict(metallicFactor=metallic, roughnessFactor=roughness)), color


def collect(src, arrays):
    batches = defaultdict(list)
    materials = {}
    stats = Counter()
    labels = {name:i for name,i in BASE_IDS.items()}
    next_id=max(labels.values())+1
    labels[("games_foosball","second")]=BASE_IDS["games_foosball_second"]
    bounds = {}
    names = {}
    def record(i, name, points):
        low, high = points.min(axis=0), points.max(axis=0)
        if i in bounds:
            a,b=bounds[i]
            low,high=np.minimum(a,low),np.maximum(b,high)
        bounds[i]=low,high
        names[i]=name
    for node in src["nodes"]:
        assert "matrix" not in node and "children" not in node
        if "mesh" not in node:
            continue
        mesh = src["meshes"][node["mesh"]]
        if mesh["name"].startswith(EXTRAS):
            stats["people"] += 1
            continue
        if mesh["name"] == "library_lab_coat_tail" or node["name"] in PROPS:
            stats["props"] += 1
            continue
        rot = rotation(node.get("rotation", [0, 0, 0, 1]))
        scale = np.array(node.get("scale", [1, 1, 1]), "<f4")
        offset = np.array(node.get("translation", [0, 0, 0]), "<f4")
        assert np.all(scale > 0)
        for prim in mesh["primitives"]:
            assert prim.get("mode", 4) == 4
            attrs = prim["attributes"]
            pos = arrays[attrs["POSITION"]] @ (rot * scale).T + offset
            normal = arrays[attrs["NORMAL"]] @ (rot / scale).T
            normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
            ix = arrays[prim["indices"]]
            m, color = batch_material(src["materials"][prim["material"]])
            key = m["name"]
            materials[key] = m
            vertices = {"POSITION": pos, "NORMAL": normal}
            if color is not None:
                vertices["COLOR_0"] = np.broadcast_to(color, (len(pos), 4))
            elif "baseColorTexture" in m["pbrMetallicRoughness"]:
                vertices["TEXCOORD_0"] = arrays[attrs["TEXCOORD_0"]]
            # Dense props use smaller cells for culling. Separate high foliage
            # so it can leave the frustum independently of nearby actors.
            x, y, z = (pos.min(axis=0) + pos.max(axis=0)) * .5
            cell = 10 if key == "Paint" else 22
            if "alphaMode" in m:
                cell = 4
            bucket = (key, int(x // cell), int(z // cell), int(y >= 5))
            name=node["name"]
            raw_mat=src["materials"][prim["material"]]["name"]
            for part, indices in split(name,raw_mat,arrays[attrs["POSITION"]],ix):
                item=loot_id(name)
                if name=="reception_desk":
                    item=-1
                    if part==("monitor",0):item=loot_id(name)
                if part is not None and not (name=="reception_desk" and part==("monitor",0)):
                    identity=(name,part)
                    if item>=0 and item not in bounds and (name.startswith(("library_lab_stacks","cafe_cups"))):
                        labels[identity]=item
                    if identity not in labels:
                        labels[identity]=next_id
                        next_id+=1
                    item=labels[identity]
                if item>=0:
                    record(item,name,pos[indices])
                if len(indices)==len(ix):
                    block=(vertices,indices)
                else:
                    ids,remap=np.unique(indices,return_inverse=True)
                    block=({k:v[ids] for k,v in vertices.items()},remap.astype(indices.dtype))
                batches[(key,item,0,0,0) if item>=0 else (key,-1,*bucket[1:])].append(block)
            stats["triangles"] += len(ix)//3
            stats["primitives"] += 1
    print("Source:", dict(stats))
    assert stats["people"] > 150, "Check suspended props and people after an export change"
    assert set(bounds)==set(range(6,max(bounds)+1)),set(range(6,max(bounds)+1))-set(bounds)
    catalog=[]
    for i,(lo,hi) in sorted(bounds.items()):
        catalog.append([names[i],*[round(float(v),5) for v in [*lo,*hi]],-1,0])
    # A support relationship is separate from ownership: taking a table leaves its contents.
    bases = ("library_lab_low_table","library_table","library_lab_desk","library_lab_trolley","library_lab_cart",
             "cafe_table","cafe_btable","cafe_long_table","cafe_tea_table","cafe_cakestand",
             "cafe_display","court_bench","court_ball_rack","court_score_table","lecture_games_umpire")
    supports=[j for j in BASE_IDS.values() if names[j].startswith(bases) and not names[j].endswith("_pot")]
    for i,(lo,hi) in bounds.items():
        if lo[1]<.06 or names[i].startswith(("library_bookcase","library_wallshelf")):continue
        x,h,z=(lo+hi)*.5
        for j in supports:
            a,b=bounds[j]
            if i!=j and a[1]<lo[1]-.03 and a[0]-.015<x<b[0]+.015 and a[2]-.015<z<b[2]+.015 and lo[1]<b[1]+.38:
                catalog[i-6][-2:]=[j,round(float(max(0,lo[1]-max(a[1],.03))),4)]
                break
    (HERE/"loot_parts.json").write_text(json.dumps({repr(k):v for k,v in labels.items() if isinstance(k,tuple)}))
    (HERE/"game"/"loot.json").write_text(json.dumps(catalog,separators=(",",":")))
    print(len(catalog),"movable props")
    return batches, materials


def build(path=SOURCE, dest=TARGET):
    src, arrays, view = read_source(path)
    batches, materials = collect(src, arrays)
    data = bytearray()
    doc = dict(asset=dict(version="2.0", generator="Chkoun Campus"),
               scene=0, nodes=[], meshes=[], scenes=[dict(name="Campus", nodes=[])],
               images=[], materials=list(materials.values()), accessors=[], bufferViews=[])
    for key in ("samplers", "textures", "extensionsUsed"):
        doc[key] = src[key]

    def write_view(buf, **options):
        doc["bufferViews"].append(dict(buffer=0, byteOffset=len(data), byteLength=len(buf), **options))
        data.extend(buf)
        data.extend(bytes(-len(data) % 4))
        return len(doc["bufferViews"]) - 1

    def accessor(attr, values):
        index = attr == "indices"
        kind = {"<f4": 5126, "<u4": 5125, "<u2": 5123}[values.dtype.str]
        a = dict(bufferView=write_view(values.tobytes(), target=34963 if index else 34962),
                 componentType=kind, count=len(values), type="SCALAR" if index else "VEC%d" % values.shape[1])
        if attr == "POSITION":
            a.update(min=values.min(axis=0).tolist(), max=values.max(axis=0).tolist())
        if attr == "COLOR_0":
            a.update(normalized=True)
        doc["accessors"].append(a)
        return len(doc["accessors"]) - 1

    for img in src["images"]:
        doc["images"].append(dict(img, bufferView=write_view(view(img["bufferView"]))))

    for (key, item, *_), parts in sorted(batches.items()):
        attrs = {k: accessor(k, np.concatenate([v[k] for v, _ in parts])) for k in parts[0][0]}
        counts = [len(v["POSITION"]) for v, _ in parts]
        ixtype = "<u2" if sum(counts) <= 65535 else "<u4"
        offsets = np.cumsum([0] + counts[:-1], dtype=ixtype)
        ix = np.concatenate([a + off for (_, a), off in zip(parts, offsets)]).astype(ixtype)
        assert int(ix.max()) < sum(counts)
        primitive = dict(attributes=attrs, indices=accessor("indices", ix), material=list(materials).index(key))
        i = len(doc["nodes"])
        name = f"Loot_{item}_{i}" if item>=0 else f"{key}_{i:03d}"
        doc["meshes"].append(dict(name=name, primitives=[primitive]))
        doc["nodes"].append(dict(name=name, mesh=i))
        doc["scenes"][0]["nodes"].append(i)

    doc["buffers"] = [dict(byteLength=len(data))]
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    size = 28 + len(header) + len(data)
    with dest.open("wb") as out:
        out.write(struct.pack("<4sIII4s", b"glTF", 2, size, len(header), b"JSON"))
        out.write(header)
        out.write(struct.pack("<I4s", len(data), b"BIN\0"))
        out.write(data)
    print(f"{dest.name}: {len(batches)} batches, {len(materials)} materials, {size:,} bytes")


if __name__ == "__main__":
    build()

