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
func hold(g,id,p,point,span=1.6):
	g.crowd[g.members[id].body].p=p
	for i in ceili(span*30):
		g.control(id,Vector2.ZERO,true,false,false,Round.bearing(point-p))
		g.step(1.0/30)
func _initialize():call_deferred("test")
func test():
	seed(37613)
	var g=reset(0,2)
	var guard=g.members[1]
	var m=g.members[2]
	var a=g.crowd[guard.body]
	var b=g.crowd[m.body]
	check(g.mode==1 and guard.guard and not m.guard,"auto switch")
	a.p=Vector2(-5,-7.5)
	b.p=Vector2(-5,-3.6)
	g.tag(1,m.body)
	check(guard.tags==0,"no tags through textiles")
	b.p=Vector2(9,-5)
	g.tag(1,m.body)
	check(guard.tags==0,"range")
	b.p=Vector2(-6,-7.5)
	g.action(2,"smoke")
	g.tag(1,m.body)
	check(guard.tags==0 and g.clouds.size()==1,"no tags through spices")
	g.step(4.8)
	g.tag(1,m.body)
	check(m.guard and not guard.guard and m.cool>0,"swap")
	g.tag(2,guard.body)
	check(not guard.guard,"no immediate tagback")
	g.step(5.3)
	g.tag(2,guard.body)
	check(guard.guard and m.tags==1,"swap back")
	g=reset(0)
	check(g.mode==2,"auto recruit")
	guard=g.members[1]
	a=g.crowd[guard.body]
	a.p=Vector2(-7,-3.5)
	var i=0
	while g.crowd[i].has("player"):i+=1
	g.crowd[i].p=Vector2(-8,-3.5)
	g.tag(1,i)
	check(guard.penalty>11 and g.strikes==3 and guard.apology==0,"false accusation")
	hold(g,1,Round.approach(0),Round.STALLS[0])
	check(guard.penalty==0 and guard.cool==0,"apology")
	g.crowd[g.members[2].body].p=Vector2(-8,-3.5)
	g.tag(1,g.members[2].body)
	check(g.active(true)==2 and g.members[2].cool>0,"recruit")
	g.step(2)
	g.crowd[g.members[3].body].p=Vector2(-8,-3.5)
	print("2nd catch ",guard," pos ",a.p," vs ",g.members[3]," ",g.phase)
	g.tag(1,g.members[3].body)
	print("remain ",g.active(false)," quota ",g.quota)
	m=g.members[4]
	check(g.active(false)==1 and g.quota==1,"last courier")
	m.stop=0
	hold(g,4,Round.approach(0),Round.STALLS[0])
	check(m.bag and m.alt>=0 and m.stop!=m.alt and m.alt!=0,"two destinations")
	var dest=m.alt
	hold(g,4,Round.approach(dest),Round.STALLS[dest])
	check(g.phase=="end" and g.result=="delivered" and m.points==1,"alternate exit")
	g=reset(3)
	g.crowd[g.members[1].body].p=Vector2(-7,-3.5)
	g.crowd[g.members[2].body].p=Vector2(-8,-3.5)
	g.tag(1,g.members[2].body)
	check(g.snapshot(2).role=="watch" and g.snapshot(3).rescue,"jail")
	hold(g,3,Vector2(2.65,0),Vector2.ZERO,2.4)
	check(g.snapshot(2).role=="hide" and g.members[2].safe>0 and g.active(false)==3,"jailbreak")
	g=reset(2)
	for k in 6:
		m=g.members[2]
		m.bag=false
		m.stop=k
		var pos=Round.approach(k)
		hold(g,2,pos,pos*2.0-Round.STALLS[k])
		check(not m.bag,"wrong direction "+str(k))
		hold(g,2,pos,Round.STALLS[k])
		check(m.bag and m.stop!=k,"right direction "+str(k))
	print("alarm ",g.members[2].alarm," phase ",g.phase)
	g.step(21)
	print("post ",g.cues," ",g.members[2].alarm)
	check(g.cues.any(func(v):return v.kind==0),"idle whistle")
	g.enter(5,"New")
	check(g.snapshot(5).role=="watch","late joining")
	g.leave(1)
	check(g.result=="left","disconnected guard")
	g=reset(2)
	g.crowd[g.members[1].body].p=Vector2(-7,-3.5)
	for k in range(2,5):
		g.crowd[g.members[k].body].p=Vector2(-8,-3.5)
		g.tag(1,g.members[k].body)
		g.step(1.8)
	check(g.result=="caught" and g.members[1].points==1 and g.members[4].points==0,"winning team")
	g=reset(0,2)
	var actor=g.members[2]
	g.action(2,"blend")
	var origin=g.crowd[actor.body].p
	g.step(2)
	print(g.crowd[actor.body],origin,actor.auto)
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
	voice.reset()
	print(count," checks, failures ",errors)
	quit(1 if errors else 0)
