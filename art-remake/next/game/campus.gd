extends RefCounted
# Host simulation, client prediction, camera and local map all use the same
# metre coordinates (Blender X, -Y). Rebuild campus_collision.tres with
# ../bake_campus.py after changing campus_map.glb.
const TREE = Vector2(-0.8, 0.6)
const RESCUE_RADIUS = 7.2
const STALLS = [
	Vector2(-19.5, -24), Vector2(-23.5, -6), Vector2(-18, 8.4),
	Vector2(19.7, -23.4), Vector2(26.5, -4.6), Vector2(17.5, 8.4),
]
const ROOMS = [
	Rect2(-40, -29.6, 20.5, 17.6), Rect2(-40, -12, 16.5, 11.8), Rect2(-40.5, -0.2, 22.5, 22.8),
	Rect2(19.7, -28.4, 20.8, 16.4), Rect2(26.5, -12, 14.5, 11), Rect2(17.5, 3.2, 25.5, 19.4),
]
const OUTER_DOORS = [-16.0, -6.0, 12.6, -23.4, -4.6, 19.0]
const SHOT = 26.0
const DATA = preload("res://campus_collision.tres")
enum Trace { PERMANENT, WALK, SIGHT }
enum Blockers { BODY, SIGHT, COVER, CAMERA, TILES }
static var _floor: PackedByteArray = DATA.get_meta("stairs").decompress(800*960, FileAccess.COMPRESSION_DEFLATE)
static var _walk: PackedByteArray = DATA.get_meta("walk").decompress(800*960, FileAccess.COMPRESSION_DEFLATE)
static var _eyes: PackedByteArray = DATA.get_meta("sight").decompress(800*960, FileAccess.COMPRESSION_DEFLATE)
static var _permanent_walk: PackedByteArray = DATA.get_meta("permanent_walk").decompress(800*960, FileAccess.COMPRESSION_DEFLATE)
static var _permanent_sight: PackedByteArray = DATA.get_meta("permanent_sight").decompress(800*960, FileAccess.COMPRESSION_DEFLATE)
static var _body_counts: PackedByteArray = DATA.get_meta("body_counts").decompress(800*960, FileAccess.COMPRESSION_DEFLATE)
static var _sight_counts: PackedByteArray = DATA.get_meta("sight_counts").decompress(800*960, FileAccess.COMPRESSION_DEFLATE)
static var _cover: PackedByteArray = DATA.get_meta("cover").decompress(52*640*768, FileAccess.COMPRESSION_DEFLATE)
static var _camera: PackedByteArray = DATA.get_meta("camera").decompress(24*320*384, FileAccess.COMPRESSION_DEFLATE)
static var _nav: PackedByteArray = DATA.get_meta("navigation").decompress(160*192, FileAccess.COMPRESSION_DEFLATE)
static var _loot: PackedByteArray = DATA.get_meta("loot").decompress(int(DATA.get_meta("loot_bytes")), FileAccess.COMPRESSION_DEFLATE)
static var _loot_offsets: Dictionary = _read_loot_offsets()
static var _removed: Dictionary = {}
static var _affected: PackedInt32Array = _empty_tiles()
static var COVERS = _plan()

static func _empty_tiles() -> PackedInt32Array:
	var tiles := PackedInt32Array()
	tiles.resize(80*96)
	return tiles

static func _read_loot_offsets() -> Dictionary:
	var offsets := {}
	var at := 0
	while at < _loot.size():
		var id := _loot.decode_u32(at)
		at += 4
		offsets[id] = at
		for layer in Blockers.size():
			at += (_loot.decode_u32(at) + 1) * 4
	return offsets

static func _set_loot_removed(id: int, removed: bool) -> void:
	var at := int(_loot_offsets[id])
	var delta := -1 if removed else 1
	for layer in Blockers.size():
		var count := _loot.decode_u32(at)
		at += 4
		for _i in count:
			var cell := _loot.decode_u32(at)
			at += 4
			match layer:
				Blockers.BODY: _body_counts[cell] += delta
				Blockers.SIGHT: _sight_counts[cell] += delta
				Blockers.COVER: _cover[cell] += delta
				Blockers.CAMERA: _camera[cell] += delta
				Blockers.TILES: _affected[cell] -= delta

static func sync_loot(taken) -> void:
	var removed := {}
	for value in taken:
		var id := int(value)
		if not _loot_offsets.has(id) or removed.has(id): continue
		removed[id] = true
		if not _removed.has(id): _set_loot_removed(id, true)
	for id in _removed:
		if not removed.has(id): _set_loot_removed(id, false)
	_removed = removed

# Simplified walls for drawing the map, including breaks for all doorways.
static func _plan():
	var walls = [
		Rect2(-14, -23, 1.9, 2.2), Rect2(-6.7, -23, 2.8, 2.2),
		Rect2(3.9, -23, 2.8, 2.2), Rect2(12.1, -23, 1.9, 2.2),
	]
	for i in ROOMS.size():
		var room = ROOMS[i]
		for z in [room.position.y, room.end.y]:
			walls.append(Rect2(room.position.x, z-0.25, room.size.x, 0.5))
		for x in [room.position.x, room.end.x]:
			var z = STALLS[i].y if absf(x - STALLS[i].x) < 0.1 else OUTER_DOORS[i]
			walls.append(Rect2(x-0.25, room.position.y, 0.5, z-room.position.y-1.6))
			walls.append(Rect2(x-0.25, z+1.6, 0.5, room.end.y-z-1.6))
	return walls

static func approach(i):
	return STALLS[i] + Vector2(1.76 if i < 3 else -1.76, 0)

static func near(p):
	for i in STALLS.size():
		if p.distance_squared_to(STALLS[i]) < 2.94*2.94 and sight(p, STALLS[i]):
			return i
	return -1

static func _index(p: Vector2) -> int:
	if absf(p.x) >= 48.0 or absf(p.y) >= 40.0:
		return -1
	return int(p.y*10.0 + 400) * 960 + int(p.x*10.0 + 480)

static func walkable(p: Vector2, pad: float = 0.34) -> bool:
	var i = _index(p)
	return i >= 0 and _walk_clear(i, maxf(1.0, pad*100.0))

static func _walk_clear(i: int, clearance: float) -> bool:
	if _walk[i] >= clearance: return true
	if _removed.is_empty() or _permanent_walk[i] < clearance: return false
	var x := i % 960
	@warning_ignore("integer_division")
	var z := i / 960
	@warning_ignore("integer_division")
	var tile := (z / 10) * 96 + x / 10
	if _affected[tile] == 0: return false
	var radius := ceili(clearance * 0.1)
	for dz in range(maxi(-radius, -z), mini(radius, 799 - z) + 1):
		for dx in range(maxi(-radius, -x), mini(radius, 959 - x) + 1):
			if (dx*dx + dz*dz)*100 < clearance*clearance and _body_counts[i+dz*960+dx] != 0:
				return false
	return true

static func floor_height(p: Vector2) -> float:
	var i = _index(p)
	if i < 0: return 0.0
	if _floor[i]: return _floor[i] * 0.01
	if Rect2(23.6, 3.75, 18.8, 18.35).has_point(p): return 0.04
	for room in ROOMS:
		if room.has_point(p): return 0.02
	return 0.0

static func camera_blocked(p: Vector2, h: float) -> bool:
	if absf(p.x) >= 48.0 or absf(p.y) >= 40.0: return true
	var layer = clampi(int((h - 1.0) * 4.0), 0, 23)
	return _camera[(layer * 320 + int(p.y*4.0 + 160)) * 384 + int(p.x*4.0 + 192)] != 0

# The distance fields store centimetres to the nearest obstacle. Advance in
# large steps across open ground and use fine steps only near a surface.
static func _trace(a: Vector2, dir: Vector2, length: float, field: PackedByteArray, pad: int, mode: Trace = Trace.PERMANENT) -> float:
	var d := 0.0
	while d < length:
		var i := _index(a + dir*d)
		if i < 0: return d
		if field[i] <= pad:
			match mode:
				Trace.WALK:
					if not _walk_clear(i, pad + 1): return d
				Trace.SIGHT:
					if _sight_counts[i] != 0: return d
				_: return d
		d += maxf(0.055, (field[i] - pad - 14) * 0.01)
	return length

static func clear_path(a: Vector2, b: Vector2) -> bool:
	var length := a.distance_to(b)
	return walkable(b) and _trace(a, a.direction_to(b), length, _walk, 33, Trace.WALK) >= length

# Height-aware rays over the lecture seats use the raw mesh samples.
# Camera cells are padded and would obscure the view over a low desk.
static func _ray(a: Vector2, direction: Vector2, length: float, height: float, slope: float, permanent_only := false) -> float:
	var d := 0.0
	var step := 0.06 / maxf(1.0, absf(slope))
	while d < length:
		var p := a + direction * d
		var y := height + slope * d
		if absf(p.x) >= 48.0 or absf(p.y) >= 40.0: return d
		if y <= floor_height(p) + 0.025: return d
		if y >= 0.75 and y < 7.25:
			var x := int(p.x * 8 + 384)
			var z := int(p.y * 8 + 320)
			var level := int((y - 0.75) * 8)
			var blockers := _cover[(level * 640 + z) * 768 + x]
			if blockers == 255 or (blockers != 0 and not permanent_only): return d
		d += step
	return length

static func sight(a: Vector2, b: Vector2, mist = []) -> bool:
	var length := a.distance_to(b)
	var ah := floor_height(a)
	var bh := floor_height(b)
	if maxf(ah, bh) > 0.05 and length > 0.001:
		if _ray(a, a.direction_to(b), length, 1.49 + ah, (bh - ah) / length) < length: return false
	elif _trace(a, a.direction_to(b), length, _eyes, 0, Trace.SIGHT) < length: return false
	for m in mist:
		if Geometry2D.get_closest_point_to_segment(m.p, a, b).distance_to(m.p) < m.r:
			return false
	return true

static func item_sight(a: Vector2, b: Vector2) -> bool:
	var full_length := a.distance_to(b)
	var length := full_length - 0.4
	if length <= 0.0: return true
	var ah := floor_height(a)
	var bh := floor_height(b)
	if maxf(ah, bh) > 0.05:
		return _ray(a, a.direction_to(b), length, 1.49 + ah, (bh - ah) / full_length, true) >= length
	return _trace(a, a.direction_to(b), length, _permanent_sight, 0) >= length

static func flight(p: Vector2, yaw: float, tilt: float = 0.0) -> float:
	var direction := Vector2(sin(yaw), cos(yaw))
	if floor_height(p) > 0.05 or ROOMS[3].grow(2.0).has_point(p):
		return _ray(p, direction, SHOT, 1.6 + floor_height(p), -tan(clampf(tilt, -1.2, 1.4)))
	return _trace(p, direction, SHOT, _eyes, 0, Trace.SIGHT)

# Immutable graph, shared between simulation and map overlay. A half-metre
# grid is needed to thread the lab benches and outer corridors.
static var _graph: AStarGrid2D
var grid: AStarGrid2D

func _init():
	if _graph == null:
		_graph = AStarGrid2D.new()
		_graph.region = Rect2i(-90, -70, 181, 147)
		_graph.cell_size = Vector2(0.5, 0.5)
		_graph.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		_graph.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		_graph.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		_graph.update()
		for z in range(-70, 77):
			for x in range(-90, 91):
				var id = Vector2i(x, z)
				if not _nav[(z+80)*192 + x+96]:
					_graph.set_point_solid(id)
				elif not walkable(Vector2(id)*0.5, 0.72):
					_graph.set_point_weight_scale(id, 1.7)
	grid = _graph

func cell(p: Vector2) -> Vector2i:
	var id := Vector2i((p * 2).round())
	if grid.is_in_boundsv(id) and not grid.is_point_solid(id):
		return id
	var best := INF
	var found := id
	for radius in [2, 6, 12]:
		for x in range(-radius, radius + 1):
			for z in range(-radius, radius + 1):
				var k := id + Vector2i(x, z)
				if not grid.is_in_boundsv(k) or grid.is_point_solid(k): continue
				var distance := (Vector2(k)*0.5).distance_squared_to(p)
				if distance < best:
					found = k
					best = distance
		if best < INF: break
	return found
