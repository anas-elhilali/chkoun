extends SceneTree
const Round=preload("res://match.gd")
const R=preload("res://settings.gd")
const DT=1.0/30
var bad=0
func check(ok,label):
	if not ok:
		bad+=1
		print("FAIL ",label)

func _initialize():
	seed(971)
	var g=Round.new()
	for i in range(1,4):g.enter(i,"P"+str(i))
	g.settings.mode=2
	g.start()
	check(g.snapshot(1).clock==600 and g.snapshot(1).ready==4,"ten minutes plus opening countdown")
	var m=g.members[2]
	var other=g.members[3]
	var a=g.crowd[m.body]
	g.step(4)
	check(absf(m.alarm-R.WHISTLE_SECONDS)<0.001,"countdown")
	g.step(R.WHISTLE_SECONDS+0.02)
	check(m.overdue and other.overdue and g.snapshot(2).alarm==0 and not g.snapshot(1).has("alarm"),"independent private timers")
	check(g.cues.any(func(c):return c.kind==0 and c.p==a.p and c.gain<0.2),"quiet positional whistle")
	g.step(7)
	check(g.cues.any(func(c):return c.kind==0 and c.p==a.p and c.gain>0.5),"rising volume")
	a.p=g.approach(0)
	g.crowd[other.body].p=a.p
	var look=g.bearing(g.item_position(0)-a.p)
	for j in 24:
		g.control(2,Vector2.ZERO,true,false,false,look)
		g.step(DT)
	g.control(2,Vector2.ZERO,false,false)
	g.step(DT)
	check(m.hold==0 and g.total==0,"cancel hold")
	for j in roundi(R.HOLD_SECONDS/DT):
		for id in [2,3]:g.control(id,Vector2.ZERO,true,false,false,look)
		g.step(DT)
		if j<roundi(R.HOLD_SECONDS/DT)-1:check(g.total==0,"premature")
	g.crowd[g.members[1].body].p=g.approach(0)
	g.members[1].look=look+PI
	var hidden=g.snapshot(1)
	check(hidden.total==1 and hidden.taken.is_empty() and hidden.actors[m.body][9]==-1,"anonymous progress out of view")
	g.members[1].look=look
	check(g.snapshot(1).taken==[0],"visible empty counter")
	check(g.total==1 and g.taken==[0] and m.runs==1 and other.runs==0,"atomic claim")
	check(not m.overdue and m.alarm==R.WHISTLE_SECONDS and other.overdue and a.gesture<0,"pocket and private reset")
	g.step(2)
	check(g.total==1 and g.snapshot(1).players[1][8]==0,"no duplicate or public attribution")
	g.seconds=0.01
	g.step(DT)
	check(g.result=="survived" and m.won and other.won and not g.members[1].won,"timeout")
	g.start()
	check(g.total==0 and g.taken.is_empty(),"restock")
	for guard in [false,true]:
		var wins=0
		for trial in (12 if guard else 3):
			if round_test(guard,trial):wins+=1
			if wins>0 and trial>=1:break
		print("Player wins ",wins)
	print("Failures ",bad)
	quit(1 if bad else 0)

# Drive the player using normal movement, interaction and shot inputs, without changing time or spawns.
func round_test(guard,trial):
	seed((3129 if guard else 3125)+trial)
	var g=Round.new()
	g.enter(1,"Player")
	g.duel=not guard
	g.settings.first=1 if guard else 2
	g.settings.mode=Round.CATCH
	g.start()
	var me=g.members[1]
	var a=g.crowd[me.body]
	var site=-1
	var target=-1
	var inspected=false
	for frame in range((g.length+8)*30):
		if g.phase!="play":break
		var dir=Vector2.ZERO
		var use=false
		var look=a.yaw
		if g.seconds<=g.length and not me.out:
			if guard:
				for i in g.crowd.size():
					var b=g.crowd[i]
					if b.gesture<0 and g.sight(a.p,b.p,g.clouds) and a.p.distance_to(b.p)<g.SHOT:target=i
				if target>=0:
					var b=g.crowd[target]
					look=g.bearing(b.p-a.p)
					if me.cool<=0:
						g.shoot(1,target,look)
						target=-1
				if a.path.is_empty():g.route(a, Vector2(1,-9) if trial%2==0 else g.approach((frame/170)%6))
				dir=g.steer(a,DT)
			else:
				if not g.available(site):
					var best=INF
					for i in g.STALLS.size():
						var distance=a.p.distance_to(g.approach(i))
						if g.available(i) and distance<best:
							best=distance
							site=i
				if g.item_near(a.p,g.taken)==site:
					use=true
					look=g.bearing(g.item_position(site)-a.p)
				else:
					if a.path.is_empty() or a.goal!=g.approach(site):g.route(a,g.approach(site))
					dir=g.steer(a,DT)
					look=g.bearing(dir)
		g.control(1,dir,use,false,not guard and trial==1,look)
		g.step(DT)
		if not inspected:inspected=g.crowd.any(func(b):return not b.has("player") and b.gesture>0)
	print("Play vs AI ", "guard" if guard else "thief"," result=",g.result," stolen=",g.total," catches=",me.tags," elapsed=",snappedf(g.tick,0.1)," NPC inspection=",inspected)
	check(g.phase=="end" and g.result in ["caught","survived","strikes"],"round finished")
	check(inspected and g.total>0,"working NPCs and steals")
	return me.won
