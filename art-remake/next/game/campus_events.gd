extends RefCounted
# One shuffled deck per round. Only the current event is sent to guests.
const PHOTO_POSE=11
const KINDS=["class","goal","outage","bus","photo","rain"]
const DURATIONS={"class":9.0,"goal":14.0,"outage":8.0,"bus":12.0,"photo":14.0,"rain":12.0}
var deck=[]
var current=""
var remaining=0.0
var until_next=0.0
var staging=false

func _init():
	schedule()

func schedule():
	until_next=randf_range(25,35)
	if deck.is_empty():
		deck=KINDS.duplicate()
		deck.shuffle()
		if deck.back()==current:deck.reverse()

func assign(g,a,p):
	a.campus_target=Vector2(g.cell(p))*0.5
	a.rest=0.0
	a.activity=0
	a.rush=0.0
	a.lean=0
	g.route(a,a.campus_target)

func release(g):
	for a in g.crowd:
		if a.erase("campus_target") and not a.has("player"):
			a.rest=0.0
			a.activity=0
			g.destination(a)
	staging=false
	current=""

# Bring nearby students into the hall on foot before the bell.
func prepare_class(g):
	staging=true
	var door=g.STALLS[3]
	var group=g.crowd.filter(func(a):return not a.has("player") and not g.gone(a))
	group.sort_custom(func(a,b):return a.p.distance_squared_to(door)<b.p.distance_squared_to(door))
	for i in mini(9,group.size()):
		assign(g,group[i],door+Vector2(2+i%3*1.25,-1.5+floori(i/3.0)*1.5))

func start(g,kind):
	current=kind
	remaining=DURATIONS[kind]
	staging=false
	if kind=="outage":return
	var slot=0
	for a in g.crowd:
		if a.has("player"):continue
		var student=a.erase("campus_target")
		if kind=="class" and not student and not g.ROOMS[3].has_point(a.p):continue
		var p=Vector2.ZERO
		match kind:
			"class":p=Vector2(randf_range(6,15),randf_range(-19,-7))
			"goal":p=Vector2(randf_range(-17,-11),randf_range(6,13))
			"bus":p=Vector2(randf_range(-5,5),randf_range(28,34))
			"photo":
				p=Vector2((slot%9-4)*1.15,16-floori(slot/9.0)*1.2)
				slot+=1
			"rain":
				var best=INF
				for i in g.ROOMS.size():
					if g.ROOMS[i].has_point(a.p):
						p=a.p
						break
					var d=a.p.distance_squared_to(g.STALLS[i])
					if d<best:
						best=d
						p=g.STALLS[i]+Vector2((1 if i>=3 else -1)*randf_range(1.6,5),randf_range(-2,2))
		assign(g,a,p)

func step(g,dt):
	until_next-=dt
	if current!="":
		remaining=maxf(0,remaining-dt)
		if remaining<0.00001:
			remaining=0.0
			release(g)
	elif not staging and deck.back()=="class" and until_next<=14:
		prepare_class(g)
	if until_next<=0:
		start(g,deck.pop_back())
		schedule()

# The six booth counters are runtime props, absent from the baked paths.
# Funnel traffic through the open half of the doorway until past the booth.
func through_door(g,a,dir):
	for i in g.STALLS.size():
		var door=g.STALLS[i]
		var center=door.x+(-0.51 if i>=3 else 0.51)
		if absf(a.p.x-center)>1.8 or absf(a.p.y-door.y)>2.3:continue
		if a.path.is_empty():break
		var ahead=a.path[mini(4,a.path.size()-1)]
		var side=signf(ahead.x-center)
		if side==0 or side*(a.p.x-center)>0.68:continue
		if absf(ahead.x-center)<0.65 and a.path.size()>5:continue
		if a.p.y>door.y-0.18:
			return Vector2(0,-1)
		return a.p.direction_to(Vector2(center+side*1.1,door.y-0.65))
	return dir

func move_student(g,a,dt):
	var target=a.campus_target
	var arrived=a.p.distance_to(target)<0.52
	if current=="goal" and remaining<=3:arrived=true
	if current=="photo" and remaining<=2.5:arrived=true
	if not arrived:
		if a.path.is_empty() or a.goal!=target:g.route(a,target)
		var dir=through_door(g,a,g.steer(a,dt))
		g.travel(a,dir,2.55 if staging else 4.8,dt)
		return
	g.travel(a,Vector2.ZERO,0,dt)
	var face=target-a.p
	if current=="goal":
		a.pose=2
		face=g.STALLS[2]-a.p
	elif current=="photo":
		a.pose=PHOTO_POSE
		face=Vector2(0,23)-a.p
	elif staging:face=g.STALLS[3]-a.p
	if face.length_squared()>0.01:a.yaw=lerp_angle(a.yaw,g.bearing(face),minf(1,dt*7))
