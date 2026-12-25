extends SceneTree
const Round=preload("res://match.gd")
func _initialize():
	seed(4321)
	var g=Round.new()
	g.enter(1,"A")
	g.enter(2,"B")
	g.settings.length=3
	g.start()
	g.campus.deck=["rain","photo","bus","outage","goal","class"]
	var last=""
	var onset=4.0
	var count=0
	var in_hall=0
	for frame in 6300:
		g.control(2,Vector2.ZERO,false,last in ["goal","photo"])
		g.step(1.0/30)
		var e=g.campus
		if e.current!=last:
			if e.current!="":
				print(e.current," interval ",g.tick-onset)
				assert(g.tick-onset>=25 and g.tick-onset<=35.04)
				count+=1
				onset=g.tick
				assert(g.snapshot(1).campus==g.snapshot(2).campus)
			else:
				if last=="outage":assert(abs(g.tick-onset-8)<0.04)
				assert(g.crowd.all(func(a):return not a.has("campus_target")))
			last=e.current
		if frame%30==0 and e.current!="":
			var n=0
			for a in g.crowd:
				if a.has("player"):continue
				assert(g.walkable(a.p))
				match last:
					"class":n+=int(g.ROOMS[3].has_point(a.p))
					"goal":n+=int(a.pose==2 and a.p.distance_to(g.STALLS[2])<10)
					"bus":n+=int(a.p.y>25)
					"photo":n+=int(a.pose==g.CampusEvents.PHOTO_POSE and a.p.distance_to(Vector2(0,14))<8)
					"rain":n+=int(g.ROOMS.any(func(r):return r.has_point(a.p)))
			if last=="class":in_hall=maxi(in_hall,n)
			if e.remaining<=1:
				print(last," students in target area ",n)
				if last=="class":assert(in_hall>=4 and n<in_hall)
				elif last!="outage":assert(n>=22)
			if last in ["goal","photo"]:
				if e.remaining<=1:assert(g.crowd[g.members[2].body].pose==(2 if last=="goal" else g.CampusEvents.PHOTO_POSE))
	assert(count>=6)
	print("PASS events")
	quit()
