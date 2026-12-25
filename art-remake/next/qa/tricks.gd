extends SceneTree
const Round=preload("res://match.gd")
var failures=0
func check(ok,label):
	if not ok:
		failures+=1
		print("FAIL ",label)

func _initialize():
	seed(971)
	var g=Round.new()
	for i in range(1,4):g.enter(i,"Player"+str(i))
	g.settings.mode=2
	g.start()
	var m=g.members[2]
	var a=g.crowd[m.body]
	var guard=g.members[1]
	var cop=g.crowd[guard.body]
	g.action(2,"banana")
	check(g.peels.is_empty(),"countdown")
	g.step(4.1)
	for key in ["banana","swap","uniform","surrender","decoy"]:g.action(1,key)
	check(g.peels.is_empty() and cop.mask==0 and not guard.swapped and guard.surrender==0 and guard.decoy==0,"guard restrictions")
	for i in 16:
		m.look=i*PI/8
		g.action(2,"decoy")
	check(m.decoy==12 and g.cues.back().kind==0 and g.cues.back().p.distance_to(a.p)>1.9,"remote whistle")
	var old=a.p
	var b=g.crowd.filter(func(x):return not x.has("player"))[0]
	for x in g.crowd:
		if not x.has("player"):x.p=old
	g.action(2,"swap")
	check(not m.swapped,"invalid swap free")
	for i in 16:
		b.p=old+Vector2.from_angle(i*PI/8)
		if g.clear_path(old,b.p):break
	var dest=b.p
	g.action(2,"swap")
	g.action(2,"swap")
	check(a.p==dest and b.p==old and m.swapped,"swap once")
	g.action(2,"surrender")
	g.step(0.1)
	check(a.pose==7 and m.safe==0,"hands up")
	g.control(2,Vector2.RIGHT,false,false)
	g.step(0.05)
	check(a.pose!=7,"cancel")
	g.action(2,"banana")
	g.action(2,"banana")
	check(g.peels.size()==1,"peel cooldown")
	cop.p=a.p
	g.step(0.05)
	g.shoot(1,m.body)
	check(guard.slip>0 and cop.pose==10 and g.peels.is_empty() and not m.out,"slip")
	g.step(1.3)
	check(guard.slip==0 and cop.pose!=10,"recovered")
	g.action(2,"uniform")
	g.step(4.99)
	check(g.snapshot(1).actors[m.body][11] and not m.guard,"fake uniform")
	g.step(0.02)
	check(a.mask==0 and m.uniform>0,"expiry")
	g.role(m,false,0)
	check(m.swapped,"role change preserves charge use")
	g.action(2,"uniform")
	cop.p=old
	g.shoot(1,m.body)
	check(m.out,"disguise remains hittable")
	g.lobby()
	g.start()
	check(not m.swapped and g.peels.is_empty(),"new round")
	print("Tricks failures ",failures)
	quit(failures)
