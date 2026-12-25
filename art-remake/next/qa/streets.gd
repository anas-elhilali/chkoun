extends SceneTree
const World=preload("res://match.gd")
var w=World.new()
var errors=0
var longest=0.0
var routes=0
func check(ok,n):
	if not ok:
		errors+=1
		if errors<8:print("Failure ",n)

func _initialize():
	seed(427)
	var points=0
	for x in range(w.grid.region.position.x,w.grid.region.end.x):
		for z in range(w.grid.region.position.y,w.grid.region.end.y):
			var v=Vector2i(x,z)
			if w.grid.is_point_solid(v):continue
			var path=w.grid.get_id_path(v,w.cell(World.approach(1)))
			check(path.size()>0,v)
			points+=1
	for shop in 6:
		var p=w.approach(shop)
		check(w.near(p)==shop and w.walkable(p) and w.sight(p,w.STALLS[shop]),"door "+str(shop))
		for end in 6:
			if shop==end:continue
			var b=w.body(p,1)
			w.crowd=[b]
			var target=w.approach(end)
			w.route(b,target)
			var elapsed=0.0
			while elapsed<32 and b.p.distance_to(target)>0.48 and b.path.size():
				var dir=w.steer(b,1./60)
				w.travel(b,dir,2.55,1./60)
				check(w.walkable(b.p),"left lane")
				elapsed+=1.0/60
			check(b.p.distance_to(target)<0.49, "route "+str(shop)+" -> "+str(end)+" ended at "+str(b.p))
			longest=maxf(elapsed,longest)
			routes+=1
	print("Reachable grid check ",points," points. Routes tested ",routes,". Slowest at walking pace ",snappedf(longest,0.01)," s.")
	w=World.new()
	for i in 8:w.enter(i+1,"Client"+str(i))
	w.settings.guards=2
	w.settings.density=2
	w.start()
	w.seconds=102
	var visited={}
	var failed=0
	for step in 1500:
		w.step(1.0/30)
		for a in w.crowd:
			if not w.walkable(a.p):failed+=1
			if not a.has("player") and w.near(a.p)>=0:visited[w.near(a.p)]=1
	print("50 seconds at max crowd. Invalid positions ",failed,". Stops reached by NPCs ",visited.size())
	check(failed==0 and visited.size()==6,"crowd")
	print("Failures ",errors)
	quit(0 if errors==0 else 1)
