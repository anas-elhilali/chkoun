extends SceneTree
const G=preload("res://match.gd")
var bad=0
var g=G.new()

func reachable(i):
	var center=g.item_position(i)
	for k in [0.6,1.0,1.45,1.8,2.1,2.4,2.8,3.4]:
		for j in 32:
			var p=center+Vector2.from_angle(j*TAU/32)*k
			if not g.walkable(p) or g.at_counter(p):continue
			if not g.in_reach(p,i,p.direction_to(center)):continue
			return p
	# Also test narrow gaps between furniture on the actual 10 cm player grid.
	for x in range(-40,41):
		for z in range(-40,41):
			var p=(center*10).round()*0.1+Vector2(x,z)*0.1+Vector2.ONE*0.05
			if g.walkable(p) and not g.at_counter(p) and g.in_reach(p,i,p.direction_to(center)):return p
	return Vector2.INF

func _initialize():
	seed(540)
	g.enter(1,"Guard")
	g.enter(2,"Thief")
	g.settings.mode=2
	g.start()
	# Removing one object must clear only its own footprint, then restore it next round.
	var bench=-1
	for i in range(6,g.item_count()):
		if g.props[i-6][0]=="plaza_bench":bench=i
	var spot=g.item_position(bench)
	if g.walkable(spot):bad+=1
	g.sync_loot([bench])
	if not g.walkable(spot) or g.walkable(Vector2(-40,-24)):bad+=1
	g.sync_loot([])
	if g.walkable(spot):bad+=1
	print("Bench and wall collision failures ",bad)
	var positions={}
	var failed=[]
	var samples=["library_wallshelf","library_bookcase","cafe_chair","cafe_table00","court_bottle","library_lab_bench0_micro","games_foosball","lecture_games_board_extras","library_laptop","court_ball_rack","plaza_bench","cafe_cups","lab_glass"]
	for i in g.item_count():
		var p=reachable(i)
		if not p.is_finite():
			failed.append(i)
			continue
		if i<6:continue
		var name=g.props[i-6][0]
		for prefix in samples:
			if name.begins_with(prefix):
				positions[i]=p
				samples.erase(prefix)
				break
	print("Accessible ",g.item_count()-failed.size(),"/",g.item_count()," missing ",samples)
	var counts={}
	for i in failed:
		var n=g.props[i-6][0]
		if not counts.has(n):
			var pos=g.item_position(i)
			var at=g.item_approach(i)
			var best=INF
			var visible=INF
			var near_at=pos
			for x in range(-60,61):
				for z in range(-60,61):
					var pt=(pos*2).round()*0.5+Vector2(x,z)*0.1
					if not g.walkable(pt):continue
					if not g.ROOMS.any(func(r):return r.has_point(pos) and r.has_point(pt)):continue
					if g.item_sight(pt,pos):visible=minf(visible,pt.distance_to(pos))
					if pt.distance_to(pos)<best:
						best=pt.distance_to(pos)
						near_at=pt
			print(n," pos=",pos," nav=",near_at," distance=",best," visible=",visible)
		counts[n]=counts.get(n,0)+1
	print("Outside reach ",counts)
	for i in positions:
		if g.phase=="end":
			g.settings.first=1
			g.start()
		g.seconds=g.length-1
		var p=positions[i]
		var m=g.members[2]
		var a=g.crowd[m.body]
		a.p=p
		var look=g.bearing(g.item_position(i)-p)
		for frame in 46:
			g.control(2,Vector2.ZERO,true,false,false,look,0,i)
			g.step(1.0/30)
		if i not in g.taken:
			print("Failed to steal ",i)
			bad+=1
		elif g.phase=="play":g.step(0.65)
	print("Theft checks ",positions.size()," failures ",bad)
	quit(1 if bad or failed or samples else 0)
