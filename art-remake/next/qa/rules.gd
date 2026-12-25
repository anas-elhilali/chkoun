extends SceneTree
const Round=preload("res://match.gd")
const Voice=preload("res://voice.gd")
var errors=0
var count=0
func check(valid,what):
	count+=1
	if not valid:
		print("FAILED ",what)
		errors+=1
func reset(mode,n=4,guards=1):
	var g=Round.new()
	for i in n:g.enter(i+1,"Guest")
	g.settings.mode=mode
	g.settings.guards=guards
	g.start()
	g.seconds=90
	for m in g.members.values():m.cool=0
	return g
func hold(g,id,p,point,span=1.6,requested=-1):
	g.crowd[g.members[id].body].p=p
	for i in ceili(span*30):
		g.control(id,Vector2.ZERO,true,false,false,Round.bearing(point-p),0,requested)
		g.step(1.0/30)
func _initialize():call_deferred("test")
func test():
	seed(37613)
	var g=reset(0,2)
	var guard=g.members[1]
	var m=g.members[2]
	var a=g.crowd[guard.body]
	var b=g.crowd[m.body]
	check(g.mode==Round.CATCH and guard.guard and not m.guard,"auto catch")
	a.p=Vector2(-5,-24)
	b.p=Vector2(-5,-15)
	g.shoot(1,m.body,0.0)
	check(guard.tags==0,"no tags through the clock gate")
	guard.cool=0
	check(g.snapshot(1).shots.size()==1 and g.snapshot(1).shots[0][5]<4,"bullet stops at the clock gate")
	a.p=Vector2(-8,-13)
	b.p=Vector2(-9,-13)
	g.action(2,"smoke")
	g.shoot(1,m.body)
	check(guard.tags==0 and g.clouds.size()==1 and guard.hearts==3,"no tags through spices")
	g.step(4.8)
	g.shoot(1,m.body)
	check(g.snapshot(2).role=="watch" and b.pose==8 and not m.guard,"shot thief falls")
	g.step(2.5)
	check(g.result=="caught" and guard.won and m.out and not m.won,"last catch awards guard the win")
	g=reset(0)
	check(g.mode==2,"auto recruit")
	guard=g.members[1]
	a=g.crowd[guard.body]
	a.p=Vector2(-7,-3.5)
	var i=0
	while g.crowd[i].has("player"):i+=1
	g.crowd[i].p=Vector2(-8,-3.5)
	g.shoot(1,i)
	check(guard.penalty>2.9 and guard.hearts==2 and g.crowd[i].pose==8 and g.snapshot(1).hearts==2,"shopper costs a heart")
	var before=a.p
	g.control(1,Vector2.RIGHT,false,false)
	g.step(0.4)
	check(a.pose==9 and a.p.distance_to(before)<0.02,"guard waits for the dropped gun")
	g.shoot(1,g.members[2].body)
	check(guard.tags==0,"no shooting without a gun")
	g.step(2.8)
	check(guard.penalty==0 and guard.cool==0 and a.pose!=9,"gun picked up")
	g.shoot(1,-1,0.0,0.0)
	check(guard.hearts==2 and guard.cool>0 and g.snapshot(3).shots.size()==1,"hitting nobody is free")
	g.step(2.2)
	check(g.crowd[i].pose!=8,"shopper gets back up")
	a.p=Vector2(-7,-3.5)
	g.crowd[g.members[2].body].p=Vector2(-8,-3.5)
	g.shoot(1,g.members[2].body)
	g.step(2.5)
	check(g.active(true)==2 and g.members[2].cool>0,"recruit")
	a.p=Vector2(-7,-3.5)
	g.crowd[g.members[3].body].p=Vector2(-8,-3.5)
	g.shoot(1,g.members[3].body)
	m=g.members[4]
	check(g.active(false)==1,"one thief left")
	for k in 6:
		hold(g,4,Round.approach(k),Round.item_position(k))
		g.step(0.6)
	check(g.phase=="play" and g.total==6 and m.points==0,"thefts do not end the chase")
	g.seconds=0.01
	g.step(0.03)
	var players=g.snapshot(4).players
	check(g.result=="survived" and m.points==1 and guard.points==0,"survivor wins at timeout")
	check(players[1][2] and players[2][2] and not players[3][2] and not players[3][3],"results distinguish recruited thieves from survivors")
	check(not g.members[2].won and not g.members[3].won,"caught thieves earn no survivor win")
	g=reset(3)
	g.crowd[g.members[1].body].p=Vector2(-7,-3.5)
	g.crowd[g.members[2].body].p=Vector2(-8,-3.5)
	g.shoot(1,g.members[2].body)
	check(g.snapshot(2).role=="watch" and g.snapshot(3).rescue,"down until rescued")
	hold(g,3,Round.TREE+Vector2(6.4,0),Round.TREE,2.4)
	check(g.snapshot(2).role=="hide" and g.members[2].safe>0 and g.active(false)==3,"jailbreak")
	g=reset(2)
	for k in 6:
		m=g.members[2]
		g=reset(2)
		var pos=Round.approach(k)
		hold(g,2,pos,pos*2.0-Round.item_position(k),1.6,k)
		check(g.total==0,"wrong direction "+str(k))
		hold(g,2,pos,Round.item_position(k),1.6,k)
		check(g.total==1 and not g.available(k),"right direction "+str(k))
	g.step(Round.Ruleset.WHISTLE_SECONDS+0.1)
	check(g.members[2].overdue and g.cues.any(func(v):return v.kind==0),"idle whistle")
	g.enter(5,"New")
	check(g.snapshot(5).role=="watch","late joining")
	g.leave(1)
	check(g.result=="guards_gone","disconnected guard")
	g=reset(2)
	g.crowd[g.members[1].body].p=Vector2(-7,-3.5)
	for k in range(2,5):
		g.crowd[g.members[k].body].p=Vector2(-8,-3.5)
		g.shoot(1,g.members[k].body)
		if k==4:check(g.phase=="play","last shot is seen before the results")
		g.step(1.9)
	check(g.result=="caught" and g.members[1].points==1 and g.members[4].points==0,"winning team")
	for team in [1,2]:
		g=reset(2,5,team)
		for id in range(1,team+1):
			for k in 3:
				i=0
				while g.crowd[i].has("player") or g.crowd[i].down>0:i+=1
				g.members[id].penalty=0
				g.members[id].cool=0
				g.crowd[g.members[id].body].p=Vector2(-7,-3.5)
				g.crowd[i].p=Vector2(-8,-3.5)
				g.shoot(id,i)
			check(g.members[id].out and g.snapshot(id).fired and (g.over_why=="strikes")==(id==team),"out of hearts "+str(team)+str(id))
		g.step(1.9)
		check(g.result=="strikes" and g.members[5].points==1 and g.members[1].points==0,"thieves win on hearts")
	g=reset(2)
	g.members[1].hearts=1
	g.crowd[g.members[1].body].p=Vector2(-7,-3.5)
	g.crowd[g.members[2].body].p=Vector2(-8,-3.5)
	g.shoot(1,g.members[2].body)
	g.members[1].cool=0
	i=0
	while g.crowd[i].has("player"):i+=1
	g.crowd[i].p=Vector2(-8,-3.5)
	g.shoot(1,i)
	check(g.members[1].out and g.over_why=="","round goes on while a recruit is getting up")
	g.step(2.5)
	check(g.phase=="play" and g.members[2].guard and g.active(true)==1,"recruit takes over")
	g=reset(0,2)
	var actor=g.members[2]
	g.action(2,"blend")
	var origin=g.crowd[actor.body].p
	g.step(2)
	check(actor.auto and g.crowd[actor.body].p.distance_to(origin)>0.1,"auto walk")
	g.control(2,Vector2.RIGHT,false,false,true)
	g.step(0.3)
	check(not actor.auto and actor.stamina<99,"sprint override")
	var voice=Voice.new()
	root.add_child(voice)
	var samples=PackedVector2Array()
	for k in 1920:samples.append(Vector2.ONE*0.1*sin(0.03*k))
	var block=voice.encode(samples)
	check(block.size()==320 and block[0]>128 and block[26]<128,"synthetic voice codec")
	var raw=PackedByteArray([1])
	raw.append_array(block)
	voice.play_packet(1,raw,Vector2.ONE)
	check(voice.streams.size()==1 and not voice.mic,"spatial playout without capture")
	await create_timer(0.24).timeout
	voice.reset()
	await create_timer(0.24).timeout
	voice.queue_free()
	await process_frame
	await process_frame
	g=reset(0,2)
	a=g.crowd[g.members[1].body]
	b=g.crowd[g.members[2].body]
	a.p=Vector2(22,-17.5)
	b.p=Vector2(30,-17.5)
	g.shoot(1,g.members[2].body)
	check(g.members[2].out and g.shots[0].hit,"guard sees the lower aisle over lecture desks")
	check(absf(g.shots[0].high-0.85)<0.02,"impact accounts for difference between steps")
	print(count," checks, failures ",errors)
	quit(1 if errors else 0)
