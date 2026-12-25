extends SceneTree

const Round=preload("res://match.gd")
const Rules=preload("res://settings.gd")
var failures=0

func check(condition,label):
	if not condition:
		push_error(label)
		failures+=1

func solo(as_guard):
	var game=Round.new()
	game.enter(1,"Player")
	game.duel=not as_guard
	game.settings.first=1 if as_guard else 2
	game.settings.mode=2
	game.start()
	game.seconds=game.length-1
	return game

func nearby(game,p):
	for angle in 12:
		var point=p+Vector2.from_angle(angle*TAU/12)*4.0
		if game.walkable(point) and game.sight(p,point):return point
	push_error("Test location has no open sightline.")
	return p

func _initialize():
	seed(404)
	var game=solo(false)
	var guard=game.members[-1]
	var thief=game.members[1]
	game.crowd=[game.body(Vector2(0,14),6),game.body(Vector2(0,18),0)]
	guard.body=0
	thief.body=1
	var a=game.crowd[0]
	var b=game.crowd[1]
	a.p=nearby(game,b.p)
	var toward=game.bearing(b.p-a.p)
	a.yaw=toward+PI
	b.gesture=-0.2
	game.guard_scan(guard,a)
	check(guard.target<0 and not guard.memo.has(1),"Guard saw a pocket motion behind them.")

	a.yaw=toward
	b.gesture=0.5
	game.noise(b.p,0,false,0.8)
	game.guard_scan(guard,a)
	var clue_evidence=guard.memo[1].evidence
	game.tick+=0.34
	game.guard_scan(guard,a)
	check(guard.tags==0 and guard.memo[1].evidence<clue_evidence,"Guard counted the same whistle twice.")
	for i in 6:
		game.tick+=0.34
		game.guard_scan(guard,a)
	check(guard.tags==0,"Guard shot for an ordinary inspection.")

	b.gesture=-0.2
	game.guard_scan(guard,a)
	check(guard.target==1 and guard.aiming and guard.tags==0,"Guard failed to telegraph a visible theft before firing.")
	var last_visible: Vector2=b.p
	game.clouds=[{"p":a.p.lerp(b.p,0.5),"r":2.25}]
	b.p+=Vector2(0.5,0)
	game.tick+=0.4
	game.guard_scan(guard,a)
	check(guard.searching and guard.last_position==last_visible and not guard.aiming,"Guard followed a hidden thief instead of the last sighting.")
	game.tick+=2.5
	game.guard_scan(guard,a)
	check(guard.target<0 and guard.tags==0,"Guard failed to give up a lost target.")
	game.clouds.clear()
	guard.memo.clear()
	a.yaw=game.bearing(b.p-a.p)
	for i in 4:
		game.tick+=0.36
		game.guard_scan(guard,a)
	check(guard.tags==1,"Guard failed to catch a persistent, visible theft.")

	game=solo(true)
	guard=game.members[1]
	thief=game.members[-1]
	a=game.crowd[guard.body]
	b=game.crowd[thief.body]
	b.p=game.item_approach(0)
	a.p=nearby(game,b.p)
	a.yaw=game.bearing(b.p-a.p)
	thief.destination=0
	thief.pause_ai=0.0
	thief.plan_until=20.0
	game.decide(thief,0.03)
	check(thief.watch_until>game.tick and not thief.use,"Thief started stealing while watched.")
	a.yaw+=PI
	thief.think=0.0
	game.decide(thief,0.03)
	check(thief.watch_until==0 and thief.use,"Thief missed an opening when the guard turned away.")
	a.yaw-=PI
	thief.alarm=4.0
	thief.watch_until=10.0
	game.decide(thief,0.03)
	check(thief.use,"Thief waited despite the imminent whistle.")

	var fifth_thefts=[]
	for i in 6:
		seed(610+i)
		game=solo(true)
		for frame in 3260:
			game.step(1.0/30)
			if game.total>=5:
				fifth_thefts.append(snappedf(game.tick,0.1))
				break
		check(game.phase=="play" and game.total>0,"Thief bots stalled or ended the chase early.")
	check(fifth_thefts.size()>=4,"An idle guard faced too little pressure across six rounds.")
	check(fifth_thefts.all(func(t):return t>=34),"Thief bots gave the guard too little time to react.")
	print("Solo AI failures: ",failures,". Fifth theft against an idle guard at ",fifth_thefts," seconds.")
	quit(0 if failures==0 else 1)
