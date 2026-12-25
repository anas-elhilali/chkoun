extends SceneTree
# Rules changed in 0.7
const Round=preload("res://match.gd")
var errors=0
var count=0
func check(valid,what):
	count+=1
	if not valid:
		print("FAILED ",what)
		errors+=1
func reset(mode,n=4,guards=1):
	var g=Round.new()
	for i in n:g.enter(i+1,"P"+str(i+1))
	g.settings.mode=mode
	g.settings.guards=guards
	g.start()
	g.seconds=90
	for m in g.members.values():m.cool=0
	return g
func put(g,id,p):g.crowd[g.members[id].body].p=p
func kill(g,by,id):
	g.members[by].cool=0
	put(g,by,Vector2(-7,-3.5))
	put(g,id,Vector2(-8,-3.5))
	g.shoot(by,g.members[id].body)
func hold(g,id,p,point,span=1.6):
	put(g,id,p)
	for i in ceili(span*30):
		g.control(id,Vector2.ZERO,true,false,false,Round.bearing(point-p))
		g.step(1.0/30)
func _initialize():
	seed(4)
	# Rescue frees the prisoner, not a guard who lost the badge
	var g=reset(3,5,2)
	g.members[1].out=true
	kill(g,2,3)
	hold(g,4,Round.TREE+Vector2(6.4,0),Round.TREE,2.4)
	check(not g.members[3].out and g.members[1].out and g.members[1].guard,"rescue picks the thief")
	# Jailbreak keeps its quota
	g=reset(3,4,1)
	var q=g.quota
	kill(g,1,2)
	kill(g,1,3)
	check(g.quota==q and g.active(false)==1,"jailbreak quota stays")
	g=reset(2,4,1)
	kill(g,1,2)
	kill(g,1,3)
	check(g.quota==Round.Ruleset.TARGET,"Recruit quota stays")
	# Leaving
	g=reset(2,4,1)
	g.leave(1)
	check(g.result=="guards_gone" and g.members[2].points==1,"guards left, thieves win")
	g=reset(2,4,1)
	for id in [2,3]:g.leave(id)
	check(g.phase=="play" and g.quota==Round.Ruleset.TARGET,"last thief after others quit "+str(g.quota))
	g.leave(4)
	check(g.result=="thieves_gone" and g.members[1].points==1,"thieves left, guards win")
	g=reset(1,2,1)
	g.members[2].score=9
	g.leave(1)
	check(g.result=="left" and g.members[2].points==1 and g.snapshot(2).won,"switch opponent left")
	g=reset(1,3,2)
	kill(g,1,3)
	g.leave(2)
	check(g.phase=="play","thief on the ground still counts")
	g.leave(1)
	check(g.phase=="end","no guard left")
	g=reset(1,3,2)
	kill(g,1,3)
	g.leave(1)
	g.step(2.6)
	check(g.phase=="play" and not g.members[3].guard and g.active(false)==1,"shooter left before the swap")
	# Down when the last item is stolen
	g=reset(2,5,1)
	kill(g,1,2)
	g.finish("stolen")
	check(g.members[2].points==0 and g.members[3].points==1,"shot thief does not win")
	# Blending rests your legs
	g=reset(2,4,1)
	g.members[2].stamina=0.0
	g.action(2,"blend")
	g.step(3)
	check(g.members[2].stamina>40,"stamina while blending")
	# Shooting what you saw
	for late in [0.0,0.2]:
		g=reset(2,4,1)
		put(g,1,Vector2(-5,-24))
		put(g,2,Vector2(-5,-25.5))
		for i in 6:g.step(0.03)
		var then=g.tick
		put(g,2,Vector2(-5,-15))
		while g.tick<then+0.2:g.step(0.03)
		put(g,1,Vector2(-5,-24))
		put(g,2,Vector2(-5,-15))
		var hidden=not Round.sight(Vector2(-5,-24),Vector2(-5,-15))
		g.shoot(1,g.members[2].body,Round.bearing(Vector2(0,-1.5)),0.0,late+0.03 if late>0 else 0.0)
		check(hidden and g.members[2].out==(late>0),"rewind "+str(late))
	g=reset(2,4,1)
	put(g,1,Vector2(-7,-3.5))
	put(g,2,Vector2(-9.5,-3.5))
	g.shoot(1,g.members[2].body,PI/2)
	check(not g.members[2].out,"no shooting backwards")
	g.members[1].cool=0
	g.shoot(1,g.members[2].body,-PI/2+0.2)
	check(g.members[2].out and g.snapshot(2).by=="P1" and g.snapshot(1).tags==1,"honest aim hits")
	# Guards see nothing move until they may
	g=reset(2,4,1)
	g.seconds=g.length+2.0
	g.step(0.5)
	check(g.snapshot(1).actors==g.opening and g.snapshot(2).actors!=g.opening,"closed eyes")
	# Bots make room for friends
	g=Round.new()
	g.enter(1,"Host")
	g.start()
	g.finish("time")
	g.enter(2,"Friend")
	check(g.members.size()==2,"bots leave the lobby")
	# AI rescue
	g=Round.new()
	g.enter(1,"Host")
	g.settings.mode=3
	g.settings.first=1
	g.start()
	g.seconds=g.length
	kill(g,1,-1)
	put(g,1,Vector2(10,10))
	var back=false
	for i in 400:
		g.step(0.033)
		back=back or not g.members[-1].out
	check(back,"AI rescues a friend")
	print(count," checks, failures ",errors)
	quit(1 if errors else 0)
