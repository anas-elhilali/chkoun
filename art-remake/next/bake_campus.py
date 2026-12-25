"""Bake deterministic Godot collision data from the Blender export.

Requires numpy and opencv-python. Run again when the campus GLB changes.
The source scene uses flat, unparented nodes in metres, already Y-up.
"""
import base64
import json
from pathlib import Path
import struct
import zlib

import cv2
import numpy as np
from pack_campus import loot_id
from loot_parts import split

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "blender-map/campus_map.glb"
OUT = HERE / "game/campus_collision.tres"
SKIP = ("person_", "court_player_", "lecture_games_player_", "lecture_games_foos_",
        "library_lab_coat_tail", "lecture_games_ball", "ground_surround",
        "floor_", "star_zellige_mosaic", "plaza_inlay_paths")


def triangles():
    parts = json.loads((HERE/"loot_parts.json").read_text())
    with SOURCE.open("rb") as f:
        f.seek(12)
        mesh = json.loads(f.read(struct.unpack("<I4s", f.read(8))[0]))
        buf = f.read(struct.unpack("<I4s", f.read(8))[0])

    def read(idx):
        a = mesh["accessors"][idx]
        view = mesh["bufferViews"][a["bufferView"]]
        assert "byteStride" not in view
        dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
        n = {"VEC3": 3, "SCALAR": 1}[a["type"]]
        return np.frombuffer(buf, dtype, n * a["count"], view.get("byteOffset", 0) + a.get("byteOffset", 0))

    for obj in mesh["nodes"]:
        assert "matrix" not in obj and "children" not in obj
        if "mesh" not in obj:
            continue
        item = mesh["meshes"][obj["mesh"]]
        if item["name"].startswith(SKIP) or obj["name"] == "court_game_ball":
            continue
        x, y, z, w = obj.get("rotation", (0, 0, 0, 1))
        rotation = np.array([
            [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
            [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
            [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
        matrix = rotation * obj.get("scale", (1, 1, 1))
        for prim in item["primitives"]:
            verts = read(prim["attributes"]["POSITION"]).reshape(-1, 3)
            world = (verts @ matrix.T + obj.get("translation", (0, 0, 0))).astype("f4")
            if world[:, 1].min() > 7.25 or world[:, 1].max() < .08:
                continue
            stairs = item["name"].startswith(("stage_", "step_"))
            name = obj["name"]
            uid = -1 if stairs or name == "reception_desk" else loot_id(name)
            material=mesh["materials"][prim["material"]]["name"]
            for part, indices in split(name, material, verts, read(prim["indices"])):
                owner = uid
                if part is not None:
                    owner = parts.get(repr((name,part)),loot_id(name))
                yield stairs, owner, world[indices.reshape(-1,3)]


def samples(batch):
    """Bisect longest edges until even the thin vertical faces are sampled."""
    while len(batch):
        if len(batch) > 80000:
            yield from samples(batch[40000:])
            batch = batch[:40000]
        edges = np.sum((batch - np.roll(batch, 1, axis=1)) ** 2, axis=2)
        split = edges.max(axis=1) > .084**2
        if not split.all():
            yield batch[~split].reshape(-1, 3)
        longest = edges[split].argmax(axis=1)
        parts = batch[split]
        ix = np.arange(len(parts))
        a, b, c = parts[ix, longest], parts[ix, longest-1], parts[ix, longest-2]
        mid = (a + b) * .5
        batch = np.concatenate((np.stack((a, mid, c), 1), np.stack((mid, b, c), 1)))


def clearance(solid):
    body = (solid == 0).astype(np.uint8)
    body[780:] = 0
    body[750:, :363] = body[750:, 581:] = 0
    cv2.floodFill(body, None, (480, 520), 2)
    body[body != 2] = 0
    walk = cv2.distanceTransform(body, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    free = (walk >= 3.4).astype(np.uint8)
    cv2.floodFill(free, None, (480, 520), 2)
    walk[free == 1] = 0
    return walk


def centimetres(field):
    return np.minimum(np.rint(field * 10), 255).astype(np.uint8)


def cells(p, stairs):
    x, h, z = p.T
    ix = ((x + 48) * 10).astype(int)
    iz = ((z + 40) * 10).astype(int)
    mask = (.12 <= h) & (h < 1.83 + stairs[iz, ix] * .01)
    body = iz[mask] * 960 + ix[mask]
    mask = (1.28 <= h) & (h <= 1.65)
    eyes = iz[mask] * 960 + ix[mask]
    mask = (.75 <= h) & (h < 7.25)
    level = ((h[mask] - .75) * 8).astype(int)
    cx = ((x[mask] + 48) * 8).astype(int)
    cz = ((z[mask] + 40) * 8).astype(int)
    return body, eyes, (level * 640 + cz) * 768 + cx


def padded_camera(cover):
    layers = []
    for layer in range(1, 49, 2):
        plane = cover[layer:layer+4].max(axis=0)
        padded = cv2.dilate(plane, np.ones((3, 3), np.uint8))
        layers.append(padded.reshape(320, 2, 384, 2).max(axis=(1, 3)))
    return np.stack(layers)


def prop_camera(cover_cells):
    level, row = np.divmod(cover_cells, 640 * 768)
    z, x = np.divmod(row, 768)
    # A padded voxel contributes to two camera cells per horizontal axis.
    dx = (x % 2) * 2 - 1
    dz = (z % 2) * 2 - 1
    cells = []
    for layer in [(level - 1) // 2, (level - 1) // 2 - 1]:
        for cx in [x // 2, x // 2 + dx]:
            for cz in [z // 2, z // 2 + dz]:
                mask = (layer >= 0) & (layer < 24) & (cx >= 0) & (cx < 384) & (cz >= 0) & (cz < 320)
                cells.append((layer[mask] * 320 + cz[mask]) * 384 + cx[mask])
    return np.unique(np.concatenate(cells))


def body_region(indices):
    if len(indices) == 0:
        return indices, indices
    z, x = np.divmod(indices, 960)
    left, right = int(x.min()), int(x.max())
    top, bottom = int(z.min()), int(z.max())
    solid = np.zeros((bottom-top+3, right-left+3), np.uint8)
    solid[z-top+1, x-left+1] = 1
    cv2.floodFill(solid, None, (0, 0), 2)
    rows, cols = np.where(solid != 2)
    body = (rows + top - 1) * 960 + cols + left - 1
    # Recheck clearance in the 1m tiles around the removed footprint.
    tz, tx = np.mgrid[max(0, top-8)//10:min(799, bottom+8)//10+1,
                      max(0, left-8)//10:min(959, right+8)//10+1]
    return body, (tz * 96 + tx).ravel()


def bake():
    # X: [-48,48), Z: [-40,40). Floor clearance and line of sight at 10 cm,
    # camera at 25 cm after pooling the 12.5 cm grid with one cell of padding.
    body = np.zeros((800, 960), np.uint8)
    eyes = np.zeros_like(body)
    cover = np.zeros((52, 640, 768), np.uint8)
    stairs = np.zeros_like(body)
    parts = list(triangles())
    for p in samples(np.concatenate([t for step, _, t in parts if step])):
        x, h, z = p.T
        np.maximum.at(stairs, (((z + 40) * 10).astype(int), ((x + 48) * 10).astype(int)),
                      np.rint(h * 100).astype(np.uint8))
    # Vertical ends of the tiered seating are walls, the steps are walkable.
    stairs = cv2.morphologyEx(stairs, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    body[cv2.dilate(stairs, np.ones((3, 3), np.uint8)) - stairs > 34] = 255
    yield "stairs", stairs
    for p in samples(np.concatenate([t for step, uid, t in parts if not step and uid < 0])):
        for field, indices in zip((body, eyes, cover), cells(p, stairs)):
            field.flat[indices] = 255

    yield "permanent_walk", centimetres(clearance(body))
    yield "permanent_sight", centimetres(
        cv2.distanceTransform((eyes == 0).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE))
    camera = padded_camera(cover)
    all_body = body.copy()
    props = {}
    for _, uid, triangles_for_node in parts:
        if uid >= 0:
            props.setdefault(uid, []).append(triangles_for_node)
    records = []
    for uid, triangles_for_prop in sorted(props.items()):
        occupied = list(zip(*(cells(p, stairs) for p in samples(np.concatenate(triangles_for_prop)))))
        shape, sight_cells, cover_cells = [np.unique(np.concatenate(group)) for group in occupied]
        all_body.flat[shape] = 1
        footprint, tiles = body_region(shape)
        prop_fields = zip((body, eyes, cover, camera),
                          (footprint, sight_cells, cover_cells, prop_camera(cover_cells)))
        record = [np.array([uid], dtype="<u4")]
        for field, indices in prop_fields:
            indices = indices[field.flat[indices] != 255]
            if np.any(field.flat[indices] >= 254):
                raise ValueError("Too many overlapping campus props")
            field.flat[indices] += 1
            record.extend((np.array([len(indices)], dtype="<u4"), indices.astype("<u4")))
        record.extend((np.array([len(tiles)], dtype="<u4"), tiles.astype("<u4")))
        if any(count[0] for count in record[1::2]):
            records.extend(record)

    walk = clearance(all_body)
    # Only route AI through half-metre cells reachable from the plaza.
    nav = (walk[::5, ::5] >= 3.7).astype(np.uint8)
    cv2.floodFill(nav, None, (96, 104), 2)
    yield "navigation", (nav == 2).astype(np.uint8)
    yield "walk", centimetres(walk)
    yield "sight", centimetres(
        cv2.distanceTransform((eyes == 0).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE))
    yield "body_counts", body
    yield "sight_counts", eyes
    yield "cover", cover
    yield "camera", camera
    yield "loot", np.concatenate(records) if records else np.empty(0, dtype="<u4")


if __name__ == "__main__":
    text = '[gd_resource type="Resource" format=3]\n\n[resource]\n'
    for name, data in bake():
        if name == "loot":
            text += f"metadata/loot_bytes = {data.nbytes}\n"
        packed = base64.b64encode(zlib.compress(data.tobytes(), 9)).decode()
        text += f'metadata/{name} = PackedByteArray("{packed}")\n'
        print(name, data.shape, len(packed))
    OUT.write_text(text, encoding="ascii")
