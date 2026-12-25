extends SceneTree
const Round=preload("res://match.gd")
func _initialize():call_deferred("run")
func run():
	seed(712)
	var g=Round.new()
	g.settings.mode=Round.FFA
	for i in 3:g.enter(i+1,"P"+str(i))
	g.start()
	var a=g.members[1]
	var b=g.members[2]
	assert(g.guards_left()==0 and g.snapshot(1).role=="blend")
	g.seconds=g.length
	var p=Vector2(0,14)
	g.crowd[a.body].p=p
	g.crowd[b.body].p=p+Vector2.RIGHT*2
	g.shoot(1,b.body)
	assert(g.shots.is_empty())
	g.action(1,"draw")
	assert(g.snapshot(2).actors[a.body][13] and g.snapshot(1).role=="seek")
	g.shoot(1,b.body)
	assert(a.score==10 and b.out and g.snapshot(2).down==4)
	g.step(4.1)
	assert(not b.out and g.snapshot(2).role=="blend" and a.score==10)
	g.shoot(1,-1)
	assert(a.score==5 and a.penalty==3)
	g.shoot(1,-1)
	assert(a.score==5)
	g.step(3.1)
	var npc=g.crowd.filter(func(x):return not x.has("player"))[0]
	npc.p=p+Vector2.RIGHT*2
	g.shoot(1,g.crowd.find(npc))
	assert(a.score==0 and a.miss==2)
	g.leave(3)
	assert(g.phase=="play")
	g.enter(4,"Spectator")
	g.step(3.1)
	g.shoot(1,-1)
	g.seconds=0.01
	g.step(0.02)
	assert(b.won and not a.won and not g.members[4].won and b.points==1)
	g.start()
	g.finish("score")
	assert(a.won and b.won)
	g=Round.new()
	g.settings.mode=Round.FFA
	g.enter(1,"Solo")
	g.start()
	g.seconds=30
	g.action(1,"draw")
	g.step(31)
	assert(g.phase=="end" and g.shot_id>0)
	print("PASS Free for All, AI shots ",g.shot_id)
	quit()
