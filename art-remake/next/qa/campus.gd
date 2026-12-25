extends SceneTree
const Round = preload("res://match.gd")
var world = Round.new()
var errors = 0

func check(ok, what):
	if not ok:
		errors += 1
		if errors < 16: print("FAILED ", what)

func walk_route(source, destination):
	var actor = world.body(source, 0)
	world.crowd = [actor]
	world.route(actor, destination)
	var dt = 1.0/30
	for step in 1500:
		if actor.p.distance_to(destination) < 0.42: return true
		if actor.path.is_empty(): break
		world.travel(actor, world.steer(actor, dt), 2.55, dt)
		check(Round.walkable(actor.p), "invalid position %s" % actor.p)
	if errors < 16: print("Route ", source, " -> ", destination, " halted at ", actor.p)
	return false

func _initialize():
	seed(12749)
	# Same locations and 0.5 m tolerance as Blender's walk check, projected onto
	# the accessible path graph, then traversed by a real character at 30 Hz.
	var targets = [
		Vector2(-0.8, 33), Vector2(8, 15), Vector2(0, -28), Vector2(0, -21.8),
		Vector2(-9.4, -21.8), Vector2(9.4, -21.8), Vector2(-42.4, -8),
		Vector2(43.6, -8), Vector2(-30, -32), Vector2(30, 29),
		Vector2(-38, -16), Vector2(-20.8, -24), Vector2(-38.3, -5.8),
		Vector2(-25.2, -5.8), Vector2(-38.8, 12.5), Vector2(-20, 8.4),
		Vector2(21, -23.4), Vector2(39.2, -23.4), Vector2(27.8, -4.6),
		Vector2(39.7, -4.6), Vector2(19, 8.4), Vector2(41.8, 18.9),
	]
	var entrance = Vector2(-0.8, 37)
	var reached = 0
	for point in targets:
		var stop = world.grid.get_point_position(world.cell(point))
		var ok = point.distance_to(stop) <= 0.5 and walk_route(entrance, stop)
		if ok: reached += 1
		check(ok, "route to %s" % point)
	print("Campus walkthrough ", reached, "/", targets.size())
	for i in 6:
		var p = Round.STALLS[i]
		check(Round.clear_path(Round.approach(i), p*2-Round.approach(i)), "open doorway %s" % i)
		check(not Round.walkable(p+Vector2(0,2.3)), "room wall %s" % i)
		check(not Round.camera_blocked(p, 1.6), "camera doorway %s" % i)
		check(Round.camera_blocked(p+Vector2(0,2.3), 1.6), "camera wall %s" % i)
	var gate = Vector2(-5, -24)
	check(not Round.sight(gate, Vector2(-5, -16)), "gate stops shots")
	check(Round.flight(gate, 0) < 1.2, "bullet impact")
	check(Round.sight(Vector2(0, -24), Vector2(0, -16)), "clear arch")
	check(not Round.camera_blocked(Vector2(0, -22), 1.6), "under arch")
	check(Round.camera_blocked(Vector2(9.4, -22), 6.9), "side arch overhead")
	check(Round.floor_height(Vector2(21, -23.4)) >= 0.29, "lecture steps")
	var left = Vector2(22, -17.5)
	var right = Vector2(38, -17.5)
	check(Round.walkable(left) and Round.walkable(right), "upper aisles")
	check(Round.sight(left, right) and Round.sight(right, left), "see over desks from both upper aisles")
	check(Round.sight(Vector2(30, -15), Vector2(30, -24)), "look down central stairs")
	check(not Round.sight(left, Vector2(16, -17.5)), "lecture wall blocks elevated sight")
	check(Round.flight(left, PI/2) > 16.0, "level shot above seating")
	check(Round.flight(left, PI/2, 0.45) < 5.0, "downward shot meets seating")
	check(Round.floor_height(Vector2(32, 13)) >= 0.035, "court floor")
	check(not Round.sight(Round.TREE+Vector2(6,0), Round.TREE-Vector2(6,0)), "tree trunk")
	for i in 120:
		var direction = Vector2.from_angle(i*TAU/120)
		check(not Round.walkable(Round.TREE+direction*5.1), "planter")
		check(Round.walkable(Round.TREE+direction*6.4), "rescue ring")
	print("Campus geometry failures ", errors)
	quit(1 if errors else 0)
