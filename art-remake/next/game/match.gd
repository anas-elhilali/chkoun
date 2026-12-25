extends "res://campus.gd"
# The host simulates the round. Clients use the same campus geometry for prediction.
const Ruleset=preload("res://settings.gd")
const GUARD_SPRINT_SPEED=6.2
const GUARD_SPRINT_DRAIN=24.0
const HEARTS=3      # shoppers a guard may hit before losing the badge
const GUARD_VIEW=16.0
const GUARD_CONE=0.40
const GUARD_SUSPICION=0.85
const GUARD_CERTAINTY=2.85
const GUARD_TRAIL=2.4
const PATROL=[Vector2(0,-19),Vector2(-13,-17),Vector2(-17,-5),Vector2(-13,11),
	Vector2(0,17),Vector2(14,11),Vector2(20,-6),Vector2(14,-17),Vector2(0,-4)]
const FUMBLE=3.0    # seconds to pick a dropped gun back up
const REWIND=0.4     # a guest shoots at what they saw, up to this long ago
const DOWN=2.4      # how long someone shot stays on the ground
const LENS=[105,75,150,210]
const CROWDS=[32,22,46]
const SETTINGS=["mode","guards","length","density","first"]
var settings={"mode":0,"guards":1,"length":0,"density":0,"first":0}
var phase="room"
var members={}
var crowd=[]
var clouds=[]
var peels=[]
var calls=[]
var marks=[]
var cues=[]
var tick=0.0
var round_id=0
var seconds=0.0
var length=Ruleset.CHASE_SECONDS
const PROP_HUNT=4
const FFA=5
const KILL_POINTS=10
const MISS_COST=5
const RESPAWN=4.0
# Campus loot IDs for chair, table, water cooler and plant.
const FORMS=[14,6,133,146,2001,2002,2003,2004,2005,2006,2007,2008]
const TAUNT_POINTS=5
const TAUNT_DELAY=12.0
const PULSE=15.0
const CATCH=1
const RECRUIT=2
var mode=CATCH # 3 Jailbreak, 4 Prop Hunt
var total=0
var taken=[]
var shots=[]
var shot_id=0
var trail=[]
var opening=[]
var over_why=""
var over_in=0.0
var practice=false
var duel=false
var who=""
var result=""
var event=""
var event_time=0.0
const CampusEvents=preload("res://campus_events.gd")
var campus=CampusEvents.new()
var cue_id=0
var uid_order=[]
var starting_guard=0
var next_starter=0

# On the ground, or no longer on campus
static func gone(b):
	return b.pose==3 or b.pose==8

static func bearing(p):
	return atan2(p.x,p.y)

func empty_spot():
	for i in 80:
		# Keep the plaza busy, with a few people already walking the side corridors.
		var p=Vector2(randf_range(-18,18),randf_range(-26,24))
		if randf()<0.35:p=Vector2(randf_range(-44,44),randf_range(-33,33))
		if at_counter(p) or not walkable(p,0.62) or grid.is_point_solid(Vector2i((p*2).round())):continue
		if crowd.all(func(a):return a.p.distance_squared_to(p)>1.02):return p
	return Vector2(0,12)

func body(p,skin):
	return {"p":p,"vel":Vector2.ZERO,"yaw":randf_range(-PI,PI),"speed":0.0,"pose":0,"skin":skin,"lean":0,"gesture":0.0,"site":-1,"path":[],"goal":p,"rest":0.0,"activity":0,"face":p,"turn":0.0,"rush":0.0,"stuck":0.0,"nod":0.0,"freeze":0.0,"wait":0.0,"talk":0.0,"line":-1,"down":0.0,"pace":4.2,"tilt":0,"hands":true}

func enter(uid,nickname):
	var nick=nickname.strip_edges().left(16)
	if nick.is_empty():nick="Guest"
	var names=members.values().map(func(m):return m.name.to_lower())
	if nick.to_lower() in names:
		var k=2
		while (nick.left(12)+" "+str(k)).to_lower() in names:k+=1
		nick=nick.left(12)+" "+str(k)
	if uid>1 and phase!="play":
		for id in members.keys():
			if id<0:members.erase(id)
	members[uid]={"name":nick,"points":0,"body":-1,"ai":uid<0,"guard":false,"out":false,"score":0.0,"tags":0,"runs":0,"miss":0}

func leave(uid):
	var m=members.get(uid)
	if m==null:return
	members.erase(uid)
	if phase!="play" or m.body<0:return
	crowd[m.body].gesture=0.0
	crowd[m.body].pose=3
	if over_why!="":return
	if mode==FFA:
		if members.values().filter(func(p):return p.body>=0).size()<2:finish("score")
		return
	if guards_left()==0:finish("guards_gone")
	elif active(false)==0:finish("thieves_gone")

func lobby():
	phase="room"
	for id in members.keys():
		if id<0:members.erase(id)
		else:
			members[id].body=-1
			members[id].guard=false
			members[id].out=false
	crowd.clear()
	practice=false
	result=""

func active(guards):
	var count=0
	for m in members.values():
		if m.body>=0 and m.guard==guards and not m.out:count+=1
	return count

# Thieves on the ground in Recruit are about to get up as guards
func guards_left():
	var count=active(true)
	if mode==RECRUIT:
		for m in members.values():
			if m.body>=0 and not m.guard and m.down>0:count+=1
	return count

func guard_hearts():
	var sum=0
	for m in members.values():
		if m.body>=0 and m.guard and not m.out:sum+=m.hearts
	return sum

# Let everyone see the last shot land before the results appear
func over(reason):
	if over_why!="":return
	over_why=reason
	over_in=1.8

func cycle(k):
	if phase!="room" or k not in SETTINGS:return
	if k=="length" and settings.mode not in [PROP_HUNT,FFA]:return
	if k=="guards":settings.guards=settings.guards%3+1
	else:settings[k]=(settings[k]+1)%({"mode":6,"length":4,"density":3,"first":3}[k])

func say(what,name=""):
	event=what
	who=name
	event_time=2.7

func noise(p,kind,wide=false,gain=1.0):
	cue_id+=1
	var loc=p if kind==0 or kind>=5 else (p+Vector2.from_angle(randf()*TAU)*randf_range(0.65,1.65)).round()
	cues.append({"p":loc,"kind":kind,"id":cue_id,"life":2.6,"wide":wide,"gain":gain})

static var props=JSON.parse_string(FileAccess.get_file_as_string("res://loot.json"))
static var bins={}
static var bot_sites=[]
static var item_bounds=[]
static var children_of={}
var drops={}

static func item_count():
	return STALLS.size()+props.size()

static func item_center(i):
	if i<STALLS.size():
		var p=item_position(i)
		return Vector3(p.x,floor_height(p)+1.15,p.y)
	var data=props[i-STALLS.size()]
	return Vector3(data[1]+data[4],data[2]+data[5],data[3]+data[6])*0.5

static func item_position(i):
	if i>=STALLS.size():
		var p=item_center(i)
		return Vector2(p.x,p.z)
	return STALLS[i]+Vector2(0.65 if i<3 else -0.65,1.0)

# Cache nearby IDs instead of scanning the entire library on every input tick.
static func prepare_items():
	if not item_bounds.is_empty():return
	for i in item_count():
		var point=item_position(i)
		var rect=Rect2(point,Vector2.ZERO)
		if i>=STALLS.size():
			var r=props[i-STALLS.size()]
			rect=Rect2(r[1],r[3],r[4]-r[1],r[6]-r[3])
			# Reach the overhanging fronds from the last walkable lecture aisle.
			if r[0] in ["lecturehall_plant_palm4","lecturehall_plant_palm5"]:
				rect=rect.grow(0.55)
			elif r[0].contains("plant") or r[0].contains("palm"):
				rect=Rect2(point-Vector2.ONE*0.38,Vector2.ONE*0.76)
			if r[7]>=0:
				var support=int(r[7])
				if not children_of.has(support):children_of[support]=[]
				children_of[support].append(i)
		item_bounds.append(rect)
		if i<STALLS.size() or rect.size.length()>0.32 and not str(props[i-STALLS.size()][0]).begins_with("library_bookcase"):
			bot_sites.append(i)
		var region=rect.grow(Ruleset.ITEM_RADIUS)
		for x in range(floori(region.position.x/2),floori(region.end.x/2)+1):
			for z in range(floori(region.position.y/2),floori(region.end.y/2)+1):
				var key=Vector2i(x,z)
				if not bins.has(key):bins[key]=[]
				bins[key].append(i)

static func candidates(p):
	prepare_items()
	return bins.get(Vector2i((p/2.0).floor()),[])

static func in_reach(p,i,forward=Vector2.ZERO):
	if i<0 or i>=item_count():return false
	var r=item_bounds[i]
	var closest=p.clamp(r.position,r.end)
	if p.distance_squared_to(closest)>Ruleset.ITEM_RADIUS*Ruleset.ITEM_RADIUS:return false
	var point=item_position(i)
	if forward!=Vector2.ZERO and forward.dot(p.direction_to(point))<=0.32:return false
	if i>=STALLS.size() and props[i-STALLS.size()][0] in ["lecturehall_plant_palm4","lecturehall_plant_palm5"]:
		return ROOMS[3].has_point(p) and item_sight(p,point)
	return item_sight(p,closest)

func available(i):
	return i>=0 and i<item_count() and not taken.has(i)

static func item_near(p, removed=[],forward=Vector2.ZERO):
	var best=INF
	var result=-1
	for i in candidates(p):
		if i in removed:continue
		var cost=p.distance_squared_to(item_position(i))
		if i<STALLS.size():cost-=5.0
		if cost<best and in_reach(p,i,forward):
			result=i
			best=cost
	return result

func item_approach(i):
	if i<STALLS.size():return approach(i)
	var center=item_position(i)
	return grid.get_point_position(cell(center))

func update_drops():
	for parent in taken:
		for child in children_of.get(parent,[]):
			if not taken.has(child):drops[str(child)]=props[child-STALLS.size()][8]

func reset_alarm(m):
	m.alarm=Ruleset.WHISTLE_SECONDS
	m.overdue=false
	m.whistle_in=0.0

func clock_thief(m,a,dt):
	m.alarm-=dt
	if m.alarm>0.000001:return
	m.alarm=minf(m.alarm,0.0)
	m.overdue=true
	m.whistle_in-=dt
	if m.whistle_in<=0:
		var gain=lerpf(Ruleset.QUIET_GAIN,1.0,minf(1.0,-m.alarm/Ruleset.WHISTLE_RAMP))
		noise(a.p,0,false,gain)
		m.whistle_in=Ruleset.WHISTLE_INTERVAL

func role(m,guard,delay):
	var a=crowd[m.body]
	a.drawn=false
	m.guard=guard
	m.out=false
	m.cool=delay
	m.penalty=0.0
	m.hearts=HEARTS
	m.down=0.0
	m.hold=0.0
	m.safe=delay if not guard else 0.0
	m.move=Vector2.ZERO
	m.auto=false
	m.use=false
	m.run=false
	m.stamina=100.0
	m.think=0.0
	m.target=-1
	m.memo={}
	m.clue=0
	if m.ai:
		m.last_seen=-10.0
		m.last_position=a.p
		m.aim_since=0.0
		m.aiming=false
		m.searching=false
		m.heard_until=0.0
		m.heard_at=a.p
		m.heard_score=0.0
		m.scan_until=0.0
		m.patrol=[]
		m.watch_until=0.0
		m.waited=false
		m.bad_sites={}
		m.plan_until=0.0
	m.change=0.0
	m.taunt=0.0
	m.decoy=0.0
	m.banana=0.0
	m.uniform=0.0
	m.slip=0.0
	m.surrender=0.0
	a.mask=0.0
	m.bonus=0
	m.smoke=0.0
	m.call_cd=randf_range(7,14) if m.ai else 0.0
	m.mark_cd=0.0
	a.skin=6 if guard else randi()%6
	a.pose=0
	a.rest=0.0
	a.path=[]
	a.gesture=0.0
	a.site=-1
	m.pause_ai=0.0
	m.focus=-1
	m.destination=-1
	m.requested=-1
	# A rescued thief resumes their own clock. A guard switching sides starts a new one.
	if guard or not m.has("alarm"):reset_alarm(m)

var history=[]
var highlight={}
var awards=[]
var sample_at=0.0

func sample():
	var view={"actors":rows(),"campus":campus.current,"taken":taken.duplicate(),"drops":drops.duplicate(),"mist":[],"peels":[],"shots":[]}
	for c in clouds:view.mist.append([c.p.x,c.p.y,c.r,c.life])
	for peel in peels:view.peels.append([peel.p.x,peel.p.y])
	for c in shots:view.shots.append([c.id,c.by,c.p.x,c.p.y,c.yaw,c.far,c.high,int(c.hit)])
	return [-tick,view]

func nominate(kind,body,label,rank,reveal=-1):
	if rank<=highlight.get("rank",-1):return
	var frames=history.duplicate()
	frames.append(sample())
	highlight={"kind":kind,"body":body,"label":label,"rank":rank,"frames":frames,"reveal":reveal}

func record_round(dt):
	if tick>=sample_at:
		sample_at=tick+0.1
		history.append(sample())
		while tick+history[0][0]>4:history.pop_front()
	for m in members.values():
		if m.body<0:continue
		if m.out or m.guard or m.safe>0 or m.detected>tick:
			m.streak=0.0
			continue
		var a=crowd[m.body]
		var near_guard=false
		for guard in members.values():
			if not guard.guard or guard.out or guard.body<0:continue
			var pos=crowd[guard.body].p
			if a.p.distance_to(pos)<=3.5 and clear_path(a.p,pos):
				near_guard=true
				break
		m.streak=m.streak+dt if near_guard else 0.0
		m.near_time=maxf(m.near_time,m.streak)
		if m.streak>=1:nominate("near",m.body,m.name,40+mini(14,int(m.streak)))
		var acting=(campus.current=="goal" and a.pose==2 and a.p.distance_to(Vector2(-14,9))<7) or (campus.current=="photo" and a.pose==CampusEvents.PHOTO_POSE and a.p.distance_to(Vector2(0,14))<7) or a.pose==7 or (near_guard and (a.get("mask",0)>0 or m.surrender>0))
		if acting:
			m.actor+=dt
			if m.actor>=1:nominate("actor",m.body,m.name,30+mini(9,int(m.actor)))

func tally():
	for key in ["actor","miss","runs","near_time","sprinted"]:
		var best=0
		var winners=[]
		for score in members.values():
			if score.body<0 or (mode==PROP_HUNT and key=="runs"):continue
			var value=roundi(score[key]*(1 if key in ["runs","miss"] else 10))
			if value>best:
				best=value
				winners.clear()
			if value==best and value>0:winners.append(score.name)
		awards.append([winners,best])


func start():
	if phase=="play":return
	if members.has(-1) and members.keys().any(func(id):return id>1):
		for id in members.keys():
			if id<0:members.erase(id)
	practice=members.size()==1 or members.has(-1)
	if practice and not members.has(-1):
		for i in (1 if duel else 3):enter(-i-1,["Meryem","Younes","Driss"][i]+" · AI")
	uid_order=members.keys()
	var n=uid_order.size()
	mode=(CATCH if n<4 else RECRUIT) if settings.mode==0 else settings.mode
	var guards=0 if mode==FFA else mini(settings.guards,n-1)
	var offset=next_starter%n
	if settings.first==1:offset=0
	if settings.first==2:offset=1
	starting_guard=offset
	next_starter=(offset+1)%n
	round_id+=1
	history=[]
	highlight={}
	awards=[]
	sample_at=0.0
	phase="play"
	tick=0.0
	length=LENS[settings.length] if mode in [PROP_HUNT,FFA] else Ruleset.CHASE_SECONDS
	seconds=float(length+(12 if mode==PROP_HUNT else 4))
	result=""
	who=""
	event=""
	event_time=0
	total=0
	taken=[]
	drops={}
	prepare_items()
	sync_loot(taken)
	trail=[]
	over_why=""
	shots=[]
	campus=CampusEvents.new()
	clouds=[]
	peels=[]
	calls=[]
	marks=[]
	cues=[]
	crowd=[]
	var size=CROWDS[settings.density]+n
	for i in size:
		var a=body(empty_spot(),randi()%6)
		crowd.append(a)
	var indices=range(size)
	indices.shuffle()
	for i in n:
		var m=members[uid_order[(i+offset)%n]]
		m.merge({"actor":0.0,"near_time":0.0,"streak":0.0,"sprinted":0.0,"detected":0.0,"body":indices[i],"last":0.0,"look":0.0,"lean":0,"cheer":false,"score":0.0,"tags":0,"runs":0,"miss":0,"step":0.0,"hearts":HEARTS,"down":0.0,"killer":0,"winded":false,"won":false},true)
		m.swapped=false
		m.original_guard=i<guards
		m.won=false
		m.seen_taken=[]
		role(m,i<guards,0.0)
		reset_alarm(m)
		if mode==PROP_HUNT:m.alarm=PULSE
		elif m.ai and not m.guard:m.pause_ai=7.0+4.0*(i-guards)
		var a=crowd[m.body]
		if i<guards:a.yaw=bearing(-a.p)
		m.look=a.yaw
		a.player=true
	var deck=[]
	for a in crowd:
		if mode==PROP_HUNT:
			if a.skin!=6:
				if a.has("player"):a.form=FORMS.pick_random()
				else:
					if deck.is_empty():
						deck=FORMS.duplicate()
						deck.shuffle()
					a.form=deck.pop_back()
			continue
		if not a.has("player"):
			destination(a)
			if randf()<0.18:
				a.rest=randf_range(1,5)
				a.activity=[4,5].pick_random()
				a.face=a.p+Vector2(sin(a.yaw),cos(a.yaw))
	opening=rows()

func finish(reason):
	if phase!="play":return
	if highlight.is_empty():
		for m in members.values():
			if m.body>=0 and not m.out:
				nominate("time",m.body,m.name,0)
				break
	if mode==FFA:
		phase="end"
		result="score"
		var best=-INF
		for m in members.values():
			if m.body>=0:best=maxf(best,m.score)
		var winners=[]
		for m in members.values():
			m.won=m.body>=0 and m.score==best
			if m.won:
				winners.append(m.name)
				m.points+=1
		who=", ".join(winners)
		return
	tally()
	phase="end"
	result=reason
	who=""
	for m in members.values():
		if m.body<0:continue
		var win=m.guard==(reason in ["caught","thieves_gone"])
		if not m.original_guard and mode!=PROP_HUNT:
			win=win and (m.tags>0 if m.guard else not m.out)
		m.won=win
		if win:m.points+=1

func control(uid,dir,using,celebrate,run=false,look=0.0,lean=0,requested=-1):
	if phase!="play" or not members.has(uid):return
	var m=members[uid]
	if m.body<0 or m.out:return
	if not using:m.hold=0.0
	m.move=dir.limit_length()
	m.last=tick
	m.use=using
	m.requested=requested
	m.cheer=celebrate
	m.run=run
	m.look=look
	m.lean=clampi(lean,-1,1)
	if dir.length()>0.01 or using or celebrate:m.auto=false

func swap_candidate(a):
	var nearest=null
	var radius=4.0
	for b in crowd:
		if b.has("player") or gone(b) or b.down>0:continue
		var d=a.p.distance_to(b.p)
		if d<0.4 or d>radius or not clear_path(a.p,b.p):continue
		nearest=b
		radius=d
	return nearest

func throw_whistle(m,a):
	var dir=Vector2(sin(m.look),cos(m.look))
	for i in range(20,3,-1):
		var p=a.p+dir*i*0.5
		if walkable(p) and sight(a.p,p):
			noise(p,0)
			m.decoy=12.0
			return

func exchange(m,a):
	if m.swapped or a.gesture<0:return
	var b=swap_candidate(a)
	if b==null:return
	var old=a.p
	a.p=b.p
	b.p=old
	for actor in [a,b]:
		actor.vel=Vector2.ZERO
		actor.speed=0.0
		actor.pose=0
		actor.rest=0.0
		actor.path=[]
		actor.site=-1
		actor.gesture=0.0
		actor.jump=actor.get("jump",0)+1
	m.auto=false
	m.hold=0.0
	m.focus=-1
	m.swapped=true
	nominate("swap",m.body,m.name,80)

func action(uid,key):
	if phase!="play" or not members.has(uid):return
	if seconds>length and (mode!=PROP_HUNT or key!="change"):return
	var m=members[uid]
	if m.body<0 or m.out or m.slip>0 or over_why!="":return
	var a=crowd[m.body]
	if mode==FFA and key not in ["price","goal"]:
		if key=="draw" and m.penalty<=0:
			a.drawn=not a.drawn
		return
	if key in ["hello","price","goal"]:
		if a.talk<=0:
			a.talk=2.6
			a.line=["hello","price","goal"].find(key)
		return
	if mode==PROP_HUNT:
		if not m.guard and key=="change" and m.change<=0:
			a.form=FORMS[(FORMS.find(a.form)+1)%FORMS.size()]
			m.change=0.35
			m.runs+=1
			nominate("change",m.body,m.name,25)
		if not m.guard and key=="taunt" and m.taunt<=0:
			noise(a.p,5+int(m.bonus/TAUNT_POINTS)%3,true)
			m.taunt=TAUNT_DELAY
			m.bonus+=TAUNT_POINTS
			m.score+=TAUNT_POINTS
		if key!="smoke":return
	if m.guard:
		if key=="call" and m.call_cd<=0 and m.penalty<=0 and m.cool<=0:
			m.call_cd=21
			calls.append({"p":a.p,"life":3.4})
			noise(a.p,4,false)
			a.nod=0.55
			for b in crowd:
				if b.skin!=6 and not gone(b) and a.p.distance_to(b.p)<8.5:
					b.wait=randf_range(0.35,1.12)
					b.freeze=randf_range(2.37,3.4) if randf()<0.91 else 0.0
					b.hands=randf()<0.85
		return
	match key:
		"decoy":
			if m.decoy<=0:throw_whistle(m,a)
		"swap":exchange(m,a)
		"surrender":
			if a.gesture>=0:
				m.auto=false
				m.surrender=0.0 if m.surrender>0 else 4.0
		"banana":
			if m.banana<=0:
				peels.append({"p":a.p,"life":15.0})
				m.banana=22.0
		"uniform":
			if m.uniform<=0:
				a.mask=5.0
				m.uniform=30.0
		"blend":
			m.surrender=0.0
			m.auto=not m.auto
			if m.auto:
				a.rest=0
				destination(a)
		"change":
			if m.change<=0 and near(a.p)>=0:
				m.change=19
				a.skin=(a.skin+1+randi()%5)%6
				a.nod=0.7
				noise(a.p,1)
		"smoke":
			if m.smoke<=0:
				m.smoke=27
				var p=a.p+Vector2(sin(m.look),cos(m.look))*1.4
				clouds.append({"p":p,"life":4.6,"r":2.25})
				noise(p,2,true)

func mark(uid,index):
	if phase!="play" or not members.has(uid):return
	if seconds>length:return
	var m=members[uid]
	if m.body<0 or not m.guard or m.slip>0 or m.penalty>0 or m.mark_cd>0 or index<0 or index>=crowd.size():return
	var a=crowd[m.body]
	var b=crowd[index]
	if b.skin==6 or gone(b) or b.p.distance_to(a.p)>SHOT or not sight(a.p,b.p,clouds):return
	m.mark_cd=3.0
	for target in members.values():
		if target.body==index:target.detected=tick+3
	marks.append({"p":b.p,"life":3.0})

# index is whoever the shooter had in the sights, or -1 for a shot at nobody.
# Where someone stood a moment ago
func before(index,back):
	if back>0:
		for i in range(trail.size()-1,-1,-1):
			if trail[i][0]<=tick-back:return trail[i][1][index]
		if trail.size():return trail[0][1][index]
	return crowd[index].p

func shoot(uid,index,look=null,tilt=0.0,back=0.0):
	if phase!="play" or seconds>length or over_why!="" or not members.has(uid):return
	var g=members[uid]
	if g.body<0 or g.out or g.slip>0 or g.cool>0 or g.penalty>0:return
	var a=crowd[g.body]
	if not g.guard and (mode!=FFA or not a.drawn):return
	var b=null
	var spot=a.p
	if index>=0 and index<crowd.size() and index!=g.body:
		b=crowd[index]
		spot=before(index,minf(back,REWIND))
		if not sight(a.p,spot,clouds):spot=b.p
		if b.skin==6 or gone(b) or spot.distance_to(a.p)>SHOT or not sight(a.p,spot,clouds):b=null
		elif look!=null and absf(angle_difference(look,bearing(spot-a.p)))>0.35+atan2(1.0,spot.distance_to(a.p)):b=null
	var aim=a.yaw if look==null else float(look)
	if b!=null:aim=bearing(spot-a.p)
	var far=spot.distance_to(a.p) if b!=null else flight(a.p,aim,tilt)
	var high=1.15+floor_height(spot)-floor_height(a.p)
	if b==null:
		if tilt>0.02 and floor_height(a.p)<=0.05:far=minf(far,1.6/tan(minf(tilt,1.4)))
		high=clampf(1.6-tan(clampf(tilt,-1.2,1.4))*far,0.025-floor_height(a.p),7.0)
	a.yaw=aim
	g.look=aim
	g.cool=1.0
	shot_id+=1
	shots.append({"id":shot_id,"by":g.body,"p":a.p,"yaw":aim,"far":far,"high":high,"hit":b!=null,"life":0.7})
	if mode!=PROP_HUNT:panic(a.p,index if b!=null else -1)
	if mode==FFA:
		if b==null or not b.has("player"):
			g.score-=MISS_COST
			g.miss+=1
			g.penalty=FUMBLE
			g.move=Vector2.ZERO
			if b!=null:
				b.down=5.0
				b.pose=8
			return
	if b==null:return
	for id in members:
		var m=members[id]
		if m.body!=index:continue
		if m.out or m.safe>0:return
		g.tags+=1
		g.score+=KILL_POINTS if mode==FFA else 6
		m.out=true
		m.hold=0.0
		m.auto=false
		m.killer=uid
		b.gesture=0.0
		b.pose=8
		b.vel=Vector2.ZERO
		b.speed=0.0
		if mode==FFA:
			m.down=RESPAWN
			b.drawn=false
		elif mode==RECRUIT:m.down=DOWN
		nominate("caught",index,m.name,70)
		say("shot",m.name)
		if mode!=FFA and active(false)==0:over("caught")
		return
	# An innocent shopper: a heart is gone and the gun slips to the ground.
	b.gesture=0.0
	b.down=5.0
	b.pose=3 if mode==PROP_HUNT else 8
	b.vel=Vector2.ZERO
	b.speed=0.0
	b.freeze=0.0
	g.hearts-=1
	g.miss+=1
	g.score-=5
	g.penalty=FUMBLE
	g.move=Vector2.ZERO
	var reveal=-1
	var nearest=3.5
	for other in members.values():
		if other.body<0 or other.out or other.guard:continue
		var pos=crowd[other.body].p
		if pos.distance_to(b.p)<nearest and clear_path(pos,b.p):
			nearest=pos.distance_to(b.p)
			reveal=other.body
	nominate("miss",index,g.name,(120 if reveal>=0 else 90)+g.miss,reveal)
	say("miss",g.name)
	if g.hearts<=0:
		g.out=true
		g.penalty=0.0
		a.pose=6
		a.vel=Vector2.ZERO
		a.speed=0.0
		say("fired",g.name)
		if guards_left()==0:over("strikes")

# Shoppers who hear a shot nearby may run for it, which is a good time to run too
func panic(p,index):
	for i in crowd.size():
		var b=crowd[i]
		if i==index or b.has("player") or gone(b) or b.freeze>0 or b.p.distance_to(p)>7.5 or randf()>0.4:continue
		b.rest=0.0
		destination(b)
		b.rush=randf_range(0.8,2.4)
		b.pace=randf_range(4.4,5.2)

func route(a,p):
	a.goal=p
	a.path=[]
	a.stuck=0.0
	if not clear_path(a.p,p):
		var cells=grid.get_point_path(cell(a.p),cell(p))
		for v in cells:
			if v.distance_squared_to(a.p)>0.15:a.path.append(v)
	a.path.append(p)

func destination(a):
	var k=randi()%10
	var p=Vector2.ZERO
	if k<6:
		var shop=randi()%STALLS.size()
		if randf()<0.6:
			var prop=bot_sites.pick_random()
			if available(prop) and in_reach(item_approach(prop),prop):shop=prop
		p=item_approach(shop)
		if shop<STALLS.size():p.y+=randf_range(-0.9,0.9)
		a.face=item_position(shop)
		a.activity=[1,1,1,4,5].pick_random() if available(shop) else 4
		if a.activity==1 and shop<STALLS.size():p.y=a.face.y
		a.inspect=shop
	elif k<8:
		p=Vector2(randf_range(-15.3,-12.2),randf_range(6.8,11.2))
		a.face=STALLS[2]
		a.activity=[4,6,6,5].pick_random()
	else:
		p=empty_spot()
		a.face=Vector2.ZERO
		a.activity=[0,4,5].pick_random()
	route(a,p)

func steer(a,dt):
	while a.path.size() and a.path[0].distance_to(a.p)<0.36:a.path.pop_front()
	if a.path.is_empty():return Vector2.ZERO
	# Look ahead through clear segments so runners do not circle missed waypoints.
	if a.has("campus_target"):
		for j in range(mini(a.path.size()-1,5),0,-1):
			if clear_path(a.p,a.path[j]):
				a.path=a.path.slice(j)
				break
	var dir=a.p.direction_to(a.path[0])
	var offset=Vector2.ZERO
	for other in crowd:
		if gone(other):continue
		var v=other.p-a.p
		if v.length_squared()<0.88 and v.dot(dir)>0.03:
			offset-=v.normalized()*0.54
			offset+=dir.orthogonal()*0.45
	dir=(dir+(offset.limit_length(0.3) if a.has("campus_target") else offset)).normalized()
	if not walkable(a.p+dir*0.39):
		dir=a.p.direction_to(a.path[0])
	a.stuck+=dt if a.speed<0.4 else -dt
	a.stuck=maxf(0,a.stuck)
	if a.stuck>0.63:
		a.path.clear()
		a.stuck=0.0
	return dir

# Shared by players, bots and the guests' prediction so everyone moves alike.
static func at_counter(p):
	if absf(p.x)<16:return false
	for i in STALLS.size():
		var offset=p-STALLS[i]
		if absf(offset.y-1.0)<0.94 and absf(offset.x-(0.51 if i<3 else -0.51))<0.6:return true
	return false

static func glide(p,vel,want,dt):
	var rate=15.0 if want.length_squared()>=vel.length_squared() else 21.0
	vel=vel.move_toward(want,rate*dt)
	var d=vel*dt
	if walkable(p+d) and not at_counter(p+d):p+=d
	else:
		if walkable(p+Vector2(d.x,0)) and not at_counter(p+Vector2(d.x,0)):p.x+=d.x
		else:vel.x=0.0
		if walkable(p+Vector2(0,d.y)) and not at_counter(p+Vector2(0,d.y)):p.y+=d.y
		else:vel.y=0.0
	return [p,vel]

func travel(a,dir,speed,dt):
	var old=a.p
	var moved=glide(a.p,a.vel,dir*speed,dt)
	a.p=moved[0]
	a.vel=moved[1]
	a.speed=a.p.distance_to(old)/maxf(0.001,dt)
	if dir.length_squared()>0.01:a.yaw=lerp_angle(a.yaw,bearing(dir),1.0-exp(-dt*11))

func civilian(a,dt,auto=false):
	a.gesture=0.0
	a.site=-1
	if not auto and a.down<=0 and randf()<dt*Ruleset.NPC_WHISTLES_PER_SECOND:
		noise(a.p,0,false,Ruleset.QUIET_GAIN)
	a.lean=a.tilt if a.rest>0 and not auto else 0
	if a.down>0:
		a.down-=dt
		travel(a,Vector2.ZERO,0,dt)
		a.pose=8
		if a.down<=0:
			a.pose=0
			a.rest=1.4
			a.activity=0
			a.face=a.p+Vector2(sin(a.yaw),cos(a.yaw))
		return
	if a.freeze>0 and a.wait<=0:
		travel(a,Vector2.ZERO,0,dt)
		a.pose=7 if a.hands else 0
		return
	a.pose=0
	a.rush-=dt
	if not auto and a.has("campus_target"):
		a.lean=0
		campus.move_student(self,a,dt)
		return
	if a.rest>0:
		a.rest-=dt
		travel(a,Vector2.ZERO,0,dt)
		if a.activity==1:
			var site=a.get("inspect",-1)
			if not available(site) or not in_reach(a.p,site):site=-1
			if site<0:a.activity=0
			else:
				a.site=site
				a.face=item_position(site)
				a.gesture=clampf(minf(2.0-a.rest/Ruleset.HOLD_SECONDS,a.rest/Ruleset.HOLD_SECONDS),0.0,1.0)
		a.pose=a.activity
		a.yaw=lerp_angle(a.yaw,bearing(a.face-a.p),minf(1,dt*6))
		if a.rest<=0:
			if not auto and a.activity==1:
				if randf()<0.44:noise(a.p,1)
				if randf()<0.05:
					a.skin=(a.skin+1+randi()%5)%6
					a.nod=0.7
			if a.activity==2:
				a.rush=randf()*1.6
				a.pace=randf_range(4.0,5.2)
			destination(a)
	elif a.path.size()==0:
		a.rest=2.0*Ruleset.HOLD_SECONDS if a.activity==1 else randf_range(0.8,3.6)
		a.tilt=[-1,1].pick_random() if randf()<0.1 else 0
	else:
		travel(a,steer(a,dt),a.pace if a.rush>0 else 2.55,dt)
		if not auto and randf()<dt*0.022:
			if randf()<0.48:
				a.rush=randf_range(0.6,2.8)
				a.pace=5.2 if randf()<0.6 else 4.2
			else:destination(a)
	if a.nod>0:a.pose=1
func yield_space(a,dt):
	var shove=Vector2.ZERO
	for b in crowd:
		var v=a.p-b.p
		if absf(v.x)>0.81 or absf(v.y)>0.81 or gone(b):continue
		var d=v.length()
		if d>0.0001 and d<0.81:shove+=v*((0.81-d)/d)
	var next=a.p+shove.limit_length()*minf(1,dt*5.6)
	if walkable(next) and not at_counter(next):a.p=next

func prop_ai(m,a,dt):
	if m.think<=0:
		m.think=0.4
		if not m.guard:
			# Move to a hiding place, then occasionally relocate after a whistle.
			if m.destination<0 or (m.alarm>PULSE-0.5 and seconds<length-1 and randf()<0.38):
				m.destination=1
				route(a,empty_spot())
		else:
			for c in cues:
				if c.id>m.clue and (c.kind==0 or c.kind>=5):
					m.clue=c.id
					m.memo["whistle"]=c.p
					if c.kind>=5:m.cool=maxf(m.cool,1.5)
					route(a,c.p)
			var nearest=INF
			var suspect=-1
			for i in crowd.size():
				var b=crowd[i]
				if b.skin==6 or gone(b):continue
				var d=a.p.distance_to(b.p)
				if d>12 or d>=nearest or not sight(a.p,b.p,clouds):continue
				var heard=m.memo.has("whistle") and m.memo.whistle.distance_to(b.p)<1.6
				if b.speed>0.4 or heard or (d<3 and randf()<0.035):
					nearest=d
					suspect=i
			if suspect>=0 and m.cool<=0:
				m.memo.erase("whistle")
				shoot(uid_for(m),suspect)
				m.move=Vector2.ZERO
				return
			if a.path.is_empty():route(a,empty_spot())
	m.move=steer(a,dt)
	if m.move!=Vector2.ZERO:m.look=bearing(m.move)
	m.run=m.guard and a.p.distance_to(a.goal)>6

# A bot reasons from its facing, visible actions and the same sound cues as a player.
func in_view(a,p,distance):
	var offset: Vector2=p-a.p
	var forward=Vector2(sin(a.yaw),cos(a.yaw))
	return offset.length_squared()<=distance*distance and (offset.length_squared()<1.21 or forward.dot(offset.normalized())>GUARD_CONE) and sight(a.p,p,clouds)

func guard_hearing(m,a):
	var whistles=[]
	var newest: int=m.clue
	for cue in cues:
		if cue.id<=m.clue:continue
		newest=maxi(newest,cue.id)
		if cue.kind!=0:continue
		var distance: float=a.p.distance_to(cue.p)
		if distance>lerpf(13.0,Ruleset.WHISTLE_RANGE,cue.gain):continue
		whistles.append(cue)
		var score: float=cue.gain*1.5-distance/Ruleset.WHISTLE_RANGE
		if tick<m.heard_until and score<m.heard_score-0.2:continue
		m.heard_at=(cue.p/2.5).round()*2.5
		m.heard_until=tick+6.0
		m.heard_score=score
	m.clue=newest
	return whistles

func guard_scan(m,a):
	m.aiming=false
	var whistles=guard_hearing(m,a)
	for i in m.memo.keys():
		var report=m.memo[i]
		report.evidence=maxf(0,report.evidence-0.24)
		if report.evidence==0 or tick-report.seen>7:m.memo.erase(i)

	var suspect=-1
	var best=GUARD_SUSPICION
	for i in crowd.size():
		var b=crowd[i]
		if b.skin==6 or gone(b):continue
		if b.get("mask",0.0)>0 and a.p.distance_squared_to(b.p)>9:continue
		if not in_view(a,b.p,GUARD_VIEW):continue
		var report=m.memo.get(i)
		var jump=b.get("jump",0)
		if report==null or report.skin!=b.skin or report.jump!=jump or report.p.distance_to(b.p)>5.0:
			report={"skin":b.skin,"jump":jump,"pocket":false,"evidence":0.0}
		if b.gesture<0 and not report.pocket:report.evidence+=3.65
		report.pocket=b.gesture<0
		report.p=b.p
		report.seen=tick
		# Running and disobeying a call draw attention. Shoppers do both.
		if b.speed>3.6:report.evidence+=0.23
		if b.freeze>0 and b.wait<=0 and b.speed>1:report.evidence+=0.34
		for cue in whistles:
			if cue.p.distance_squared_to(b.p)<2.25:report.evidence+=0.25+0.68*cue.gain
		report.evidence=minf(4.5,report.evidence)
		if report.evidence<=0:continue
		m.memo[i]=report
		var interest: float=report.evidence+(0.15 if m.target==i else 0.0)
		if interest>best:
			best=interest
			suspect=i

	if suspect>=0:
		var b=crowd[suspect]
		if m.target!=suspect or m.searching:m.aim_since=tick
		m.target=suspect
		m.searching=false
		m.last_seen=tick
		m.last_position=b.p
		m.scan_until=0.0
		m.look=bearing(b.p-a.p)
		var confidence: float=m.memo[suspect].evidence
		var distance: float=a.p.distance_to(b.p)
		if confidence>=GUARD_CERTAINTY-0.55 and distance<=11:
			a.path.clear()
			m.aiming=true
		elif distance>4.0 and (a.path.is_empty() or a.goal.distance_squared_to(b.p)>2.25):
			route(a,grid.get_point_position(cell(b.p)))
		elif distance<=4.0:
			a.path.clear()
		if confidence>=GUARD_CERTAINTY+0.22*(HEARTS-m.hearts) and distance<=11 and tick-m.aim_since>=0.65 and m.cool<=0 and absf(angle_difference(a.yaw,m.look))<0.26:
			m.memo.erase(suspect)
			m.target=-1
			m.heard_until=0.0
			m.aiming=false
			shoot(uid_for(m),suspect,m.look)
		elif distance<=7.4 and m.call_cd<=0 and confidence<GUARD_CERTAINTY:
			action(uid_for(m),"call")
		return

	if m.target>=0 and tick-m.last_seen<GUARD_TRAIL:
		if not m.searching:
			m.searching=true
			route(a,grid.get_point_position(cell(m.last_position)))
		elif a.path.is_empty():
			m.look=wrapf(m.look+0.55,-PI,PI)
		return
	m.target=-1
	m.searching=false

	if tick<m.heard_until:
		var point=grid.get_point_position(cell(m.heard_at))
		if a.p.distance_to(point)>1.75:
			if a.path.is_empty() or a.goal.distance_to(point)>2.3:route(a,point)
			m.scan_until=0.0
			return
		m.heard_until=0.0
		a.path.clear()
	if not a.path.is_empty():return
	if m.scan_until==0.0:
		m.scan_until=tick+1.15
		m.look=wrapf(a.yaw+1.05,-PI,PI)
	elif tick>=m.scan_until:
		m.scan_until=0.0
		if m.patrol.is_empty():m.patrol=PATROL.duplicate()
		m.patrol.sort_custom(func(p,q):return a.p.distance_squared_to(p)<a.p.distance_squared_to(q))
		var stop=m.patrol.pop_front()
		route(a,grid.get_point_position(cell(stop)))

func visible_guard(a):
	var nearest=15.0
	var seen=null
	for b in crowd:
		if b.skin!=6 or gone(b):continue
		var distance: float=a.p.distance_to(b.p)
		if distance<nearest and sight(a.p,b.p,clouds):
			nearest=distance
			seen=b
	return seen

func choose_loot(m,a,guard):
	var claimed={}
	for other in members.values():
		if other!=m and other.ai and not other.guard and not other.out and other.destination>=0:
			claimed[other.destination]=true
	# Rank a short list cheaply, then account for the actual route around walls.
	var choices=[]
	for i in bot_sites:
		if not available(i) or m.bad_sites.get(i,0.0)>tick:continue
		var cost: float=a.p.distance_to(item_position(i))
		if claimed.has(i):cost+=12.0
		if choices.size()==8 and cost>=choices.back().cost:continue
		var point=item_approach(i)
		if not in_reach(point,i):continue
		choices.append({"id":i,"p":point,"cost":cost})
		choices.sort_custom(func(p,q):return p.cost<q.cost)
		if choices.size()>8:choices.pop_back()
	var best=INF
	var plan=null
	var route_length=0.0
	for choice in choices:
		var path=grid.get_point_path(cell(a.p),cell(choice.p))
		if path.is_empty():continue
		var distance=0.0
		var from: Vector2=a.p
		for point in path:
			distance+=from.distance_to(point)
			from=point
		var cost: float=choice.cost+maxf(0.0,distance-a.p.distance_to(choice.p))
		if guard!=null and in_view(guard,choice.p,13.0):
			cost+=11.0 if m.alarm>6 else 3.0
		if cost<best:
			best=cost
			plan=choice
			route_length=distance
	m.destination=-1
	m.watch_until=0.0
	if plan!=null:
		m.destination=plan.id
		m.waited=false
		m.plan_until=tick+maxf(6.0,route_length/2.55+4.0)
		route(a,plan.p)
	else:
		# If the nearest approach points are cramped, walk somewhere else and retry.
		m.pause_ai=1.5
		destination(a)

func thief_loot(m,a):
	var guard=visible_guard(a)
	var task: int=m.destination
	var close=available(task) and in_reach(a.p,task) and a.p.distance_squared_to(item_position(task))>0.001
	if not close and tick>=m.plan_until and available(task):
		m.bad_sites[task]=tick+12.0
		m.destination=-1
	if not available(m.destination):
		choose_loot(m,a,guard)
		return
	if not close or m.hold>=0.55 or m.alarm<6 or seconds<12:return
	if guard==null or not in_view(guard,a.p,13.0):
		m.watch_until=0.0
		return
	if not m.waited:
		m.waited=true
		m.watch_until=tick+randf_range(1.3,2.6)
	elif m.watch_until>0 and tick>=m.watch_until:
		# A watched thief tries another target. The whistle limits how long they can stall.
		if m.smoke<=0 and a.p.distance_squared_to(guard.p)<18 and randf()<0.45:
			m.look=bearing(guard.p-a.p)
			action(uid_for(m),"smoke")
		m.bad_sites[task]=tick+9.0
		choose_loot(m,a,guard)

# Walk with the crowd. React to visible guns and sprinting, occasionally
# guessing at a nearby pedestrian. Give the target time to move behind cover.
func ffa_bot(m,a,dt):
	if m.penalty>0:
		m.move=Vector2.ZERO
		return
	if m.target>=0:
		var b=crowd[m.target]
		m.move=Vector2.ZERO
		if not gone(b) and a.p.distance_to(b.p)<SHOT and sight(a.p,b.p,clouds):
			m.look=bearing(b.p-a.p)
			if m.think>0:return
			shoot(uid_for(m),m.target if randf()<0.85 else -1,m.look)
		m.target=-1
		m.think=1.6
		return
	if m.cool<=0:a.drawn=false
	if m.think<=0 and m.cool<=0:
		m.think=0.45
		var best=0.0
		for i in crowd.size():
			var b=crowd[i]
			if i==m.body or gone(b) or a.p.distance_to(b.p)>minf(17,SHOT):continue
			var weight=3.0 if b.get("drawn",false) else (1.0 if b.speed>4 else (0.5 if randf()<0.014 else 0.0))
			if weight>best and sight(a.p,b.p,clouds):
				best=weight
				m.target=i
		if m.target>=0:
			a.drawn=true
			m.think=randf_range(0.8,1.5)
			m.move=Vector2.ZERO
			return
	if a.path.is_empty():route(a,PATROL.pick_random())
	m.move=steer(a,dt)

func decide(m,dt):
	var a=crowd[m.body]
	m.think-=dt
	m.use=false
	m.run=false
	m.last=tick
	if mode==FFA:
		ffa_bot(m,a,dt)
		return
	if m.guard and m.penalty>0:
		m.move=Vector2.ZERO
		return
	if mode==PROP_HUNT:
		prop_ai(m,a,dt)
		return
	if m.guard:
		if m.think<=0:
			m.think=randf_range(0.29,0.43)
			guard_scan(m,a)
		if m.penalty>0 or over_why!="":
			m.move=Vector2.ZERO
			return
		m.move=steer(a,dt)
		if (m.target<0 or m.searching) and m.move!=Vector2.ZERO:m.look=bearing(m.move)
		m.run=m.target>=0 and a.p.distance_squared_to(a.goal)>36
		return

	m.cheer=a.freeze>0 and a.wait<=0
	if m.cheer or a.gesture<0:
		m.move=Vector2.ZERO
		return
	if rescuer(m):
		if a.p.distance_to(TREE)<RESCUE_RADIUS-0.2:
			m.look=bearing(TREE-a.p)
			m.use=true
			m.move=Vector2.ZERO
			return
		if a.path.is_empty() or a.goal.distance_to(TREE)>RESCUE_RADIUS:
			route(a,TREE+TREE.direction_to(a.p)*6.4)
		m.move=steer(a,dt)
		if m.move!=Vector2.ZERO:m.look=bearing(m.move)
		return
	if m.pause_ai>0:
		m.pause_ai-=dt
		if a.path.is_empty():destination(a)
		m.move=steer(a,dt)
		if m.move!=Vector2.ZERO:m.look=bearing(m.move)
		return
	if m.think<=0:
		m.think=randf_range(0.32,0.55)
		thief_loot(m,a)
	var task: int=m.destination
	if m.watch_until>tick and m.alarm>6 and seconds>12:
		m.move=Vector2.ZERO
		return
	m.requested=task
	if available(task):
		if in_reach(a.p,task) and a.p.distance_squared_to(item_position(task))>0.001:
			m.look=bearing(item_position(task)-a.p)
			m.use=true
			m.move=Vector2.ZERO
			return
		var point=item_approach(task)
		if a.path.is_empty() or a.goal!=point:route(a,point)
	m.move=steer(a,dt)
	if m.move!=Vector2.ZERO:m.look=bearing(m.move)

func uid_for(m):
	for id in members:
		if members[id].body==m.body:return id
	return 0

func rescue_target():
	if mode==3:
		for m in members.values():
			if m.out and not m.guard:return m
	return null

# The nearest AI thief goes to help
func rescuer(m):
	if rescue_target()==null:return false
	for other in members.values():
		if other.ai and other.body>=0 and not other.guard and not other.out and crowd[other.body].p.distance_to(TREE)<crowd[m.body].p.distance_to(TREE)-0.3:return false
	return true

func progress(m,dt):
	var a=crowd[m.body]
	if a.gesture<0:
		a.gesture-=dt/Ruleset.POCKET_SECONDS
		if a.gesture>-1.0:
			a.pose=1
			return
	a.gesture=0.0
	a.site=-1
	var i=-1
	if m.use:
		var forward=Vector2(sin(m.look),cos(m.look))
		if m.requested==-1:i=item_near(a.p,taken,forward)
		elif available(m.requested) and in_reach(a.p,m.requested,forward):i=m.requested
	var prisoner=rescue_target()
	var free=prisoner!=null and a.p.distance_to(TREE)<RESCUE_RADIUS
	var focus=-2 if free else i
	if m.focus!=focus:
		m.hold=0.0
		m.focus=focus
	var dest=TREE if free else (item_position(i) if i>=0 else a.p)
	var facing=Vector2(sin(m.look),cos(m.look)).dot(a.p.direction_to(dest))>0.32
	if not m.use or focus==-1 or not facing or a.speed>0.4 or seconds>length or over_why!="":
		m.hold=0.0
		return
	a.pose=1
	a.yaw=bearing(dest-a.p)
	m.hold+=dt/(2.2 if free else Ruleset.HOLD_SECONDS)
	if not free:
		a.gesture=m.hold
		a.site=i
	if m.hold<0.999999:return
	m.hold=0.0
	if free:
		var b=crowd[prisoner.body]
		b.p=TREE+a.p.direction_to(TREE)*6.4
		if not walkable(b.p):b.p=grid.get_point_position(cell(b.p))
		role(prisoner,false,4.0)
		say("rescue",prisoner.name)
		m.score+=8
		noise(a.p,2,true)
		return
	# This host tick claims the item before the next player's interaction is checked.
	taken.append(i)
	sync_loot(taken)
	update_drops()
	total+=1
	m.runs+=1
	nominate("items",m.body,m.name,(98 if m.streak>0 else 55)+mini(5,m.runs))
	m.score+=18
	a.gesture=-0.01
	reset_alarm(m)
	if m.ai:
		m.pause_ai=randf_range(18.0,24.0)
		m.destination=-1
		a.path.clear()

func player(m,dt):
	var a=crowd[m.body]
	for key in ["cool","safe","change","smoke","taunt","decoy","banana","uniform","surrender","slip","penalty","mark_cd","call_cd"]:m[key]=maxf(0,m[key]-dt)
	a.mask=maxf(0,a.mask-dt)
	if m.guard and m.slip<=0 and m.penalty<=0:
		for peel in peels:
			if a.p.distance_to(peel.p)<0.62 and clear_path(a.p,peel.p):
				peels.erase(peel)
				m.slip=1.25
				a.pose=10
				nominate("slip",m.body,m.name,105)
				break
	if m.slip>0:
		travel(a,Vector2.ZERO,0,dt)
		a.pose=10
		return
	if m.ai:decide(m,dt)
	if phase!="play" or m.out:return
	if tick-m.last>0.48:
		m.move=Vector2.ZERO
		m.use=false
		m.cheer=false
	if not m.guard and mode!=FFA:
		if not m.overdue and seconds<=length:m.score+=dt
		if mode==PROP_HUNT:
			if seconds<=length:
				m.alarm-=dt
				if m.alarm<=0:
					noise(a.p,0,true)
					m.alarm=PULSE
		elif seconds<=length:clock_thief(m,a,minf(dt,length-seconds))
	if m.move.length_squared()>0.01 or m.use or m.cheer:m.surrender=0.0
	if m.surrender>0:
		m.hold=0.0
		a.site=-1
		a.gesture=0.0
		travel(a,Vector2.ZERO,0,dt)
		a.pose=7
		return
	if m.auto and a.gesture>=0:
		m.hold=0.0
		m.stamina=minf(m.stamina+dt*15,100)
		civilian(a,dt,true)
		return
	# Thieves only lean and wave where shoppers would: standing still
	a.lean=m.lean if m.guard or a.speed<0.5 else 0
	if m.stamina>32:m.winded=false
	var sprint=m.run and m.move.length_squared()>0.05 and not m.winded
	var drain=GUARD_SPRINT_DRAIN if m.guard else 29.0
	m.stamina=clampf(m.stamina+dt*(-drain if sprint else 15),0,100)
	if m.stamina<=0:m.winded=true
	var facing=a.yaw
	travel(a,Vector2.ZERO if (m.guard or mode==FFA) and m.penalty>0 else m.move,(GUARD_SPRINT_SPEED if m.guard else 5.2) if sprint else (3.65 if m.guard else 2.55),dt)
	if sprint and a.speed>(3.65 if m.guard else 2.55) and seconds<=length:
		m.sprinted+=dt
		if m.sprinted>=1:nominate("run",m.body,m.name,10+mini(15,int(m.sprinted)))
	if a.speed>4 and not m.guard:
		m.step-=dt
		if m.step<=0:
			noise(a.p,2)
			m.step=1.05
	a.pose=0
	if m.cheer and (m.guard or a.speed<0.5):
		if in_call(a.p):a.pose=7
		elif campus.current=="photo":
			a.pose=CampusEvents.PHOTO_POSE
			a.yaw=lerp_angle(a.yaw,m.look,minf(1,dt*9))
		else:a.pose=2
	if a.nod>0:a.pose=1
	if m.guard or a.drawn:
		# Guards face where they aim, whichever way they step
		a.yaw=lerp_angle(facing,m.look,1.0-exp(-dt*16))
		if m.penalty>0:
			a.pose=9
			return
		if m.ai and m.aiming:a.pose=Ruleset.GUARD_AIM_POSE
	if mode==FFA:return
	if m.use and a.speed<0.4:
		a.yaw=lerp_angle(a.yaw,m.look,minf(1,dt*9))
		a.pose=1 if near(a.p)>=0 else (6 if ROOMS[2].grow(4.0).has_point(a.p) else (4 if a.skin%2 else 5))
	if not m.guard and mode not in [PROP_HUNT,FFA]:progress(m,dt)
	else:m.hold=0.0

func in_call(p):
	for c in calls:
		if c.p.distance_to(p)<8.5:return true
	return false

func step(dt):
	if phase!="play":return
	if dt>0.034:
		var n=ceili(dt/0.034)
		for j in n:step(float(dt)/n)
		return
	tick+=dt
	seconds-=dt
	if over_why!="":
		over_in-=dt
		if over_in<=0:
			finish(over_why)
			return
	elif seconds<=0:
		finish("survived")
		return
	if event_time>0:
		event_time-=dt
		if event_time<=0:
			event=""
	for list in [cues,clouds,peels,calls,marks,shots]:
		for i in range(list.size()-1,-1,-1):
			list[i].life-=dt
			if list[i].life<=0:list.remove_at(i)
	if mode not in [PROP_HUNT,FFA] and seconds<=length and over_why=="":
		campus.step(self,dt)
	for a in crowd:
		a.nod-=dt
		a.talk-=dt
		a.freeze-=dt
		a.wait-=dt
		if not a.has("player") and mode!=PROP_HUNT:
			var last=a.speed
			civilian(a,dt)
			yield_space(a,dt)
			if a.talk<=0 and a.pose in [1,5] and randf()<dt*0.14:
				a.talk=2.6
				a.line=1 if a.pose==1 else 0
			if a.speed>4 and last<4:noise(a.p,2)
	for m in members.values():
		if m.body>=0 and m.down>0:
			m.down-=dt
			if m.down<=0 and over_why=="":
				if mode==FFA:
					var a=crowd[m.body]
					a.p=empty_spot()
					a.jump=a.get("jump",0)+1
					role(m,false,0)
					m.killer=0
					m.think=1.0
				else:
					role(m,true,3)
					say("recruit",m.name)
			continue
		if m.body<0 or m.out:continue
		if seconds>length:
			if mode!=FFA and not m.guard and seconds<length+(9 if mode==PROP_HUNT else 2.6):player(m,dt)
		else:player(m,dt)
		if phase!="play":return
	if seconds<=length and over_why=="":record_round(dt)
	if trail.is_empty() or tick-trail.back()[0]>0.028:
		trail.append([tick,PackedVector2Array(crowd.map(func(a):return a.p))])
		if trail.size()>24:trail.pop_front()

func rows():
	var list=[]
	for a in crowd:
		list.append([roundi(a.p.x*100),roundi(a.p.y*100),roundi(a.yaw*100),roundi(a.speed*10),a.pose,a.skin,a.lean,snappedf(a.gesture,0.001),a.line if a.talk>0.36 else -1,a.site])
		if mode==PROP_HUNT:list.back().append(a.get("form",-1))
		elif mode==FFA:
			list.back().append_array([-1,false,a.get("jump",0),a.get("drawn",false)])
		elif a.get("mask",0)>0 or a.has("jump"):
			list.back().append_array([-1,a.get("mask",0)>0,a.get("jump",0)])
	return list

func snapshot(uid):
	var m=members[uid]
	var live=phase=="play"
	var playing=live and m.body>=0 and not m.out
	var list=[]
	for other in members.values():
		# No avatar numbers or personal statistics for other players mid-chase.
		list.append([other.name,other.points,other.guard,other.out,other.body<0,other==members.get(1),int(other.score) if not live else 0,other.tags if not live else 0,other.runs if not live else 0,other.miss if not live else 0,other.get("original_guard",false) and other.body>=0])
	var st={"phase":phase,"players":list,"round":round_id,"role":"watch","body":-1,"actors":[],"result":result,"who":who,"practice":practice,"settings":settings.duplicate(),"mode":mode,"event":event,"taken":taken.duplicate(),"drops":drops.duplicate(),"total":total,"hearts":0}
	st.me=members.keys().find(uid)
	st.played=m.body>=0
	st.won=st.played and m.get("won",false)
	if phase=="end":
		st.clip=highlight
		st.awards=awards
	if not live:return st
	st.tick=snappedf(tick,0.001)
	# Guards wait with their eyes closed, so they are not told where people went
	st.actors=opening if playing and m.guard and seconds>length+0.4 else rows()
	st.merge({"clock":maxi(0,ceili(minf(seconds,length))),"ready":maxi(0,ceili(seconds-length)),"remaining":active(false),"cheer":campus.current=="goal","campus":campus.current,"campus_left":campus.remaining,"mist":[],"cues":[],"cool":0,"hold":0,"penalty":0,"stamina":0,"score":0,"safe":0,"auto":false,"change":0,"smoke":0,"rescue":false,"calls":[],"wqef":false,"call_cd":0,"marks":[],"shots":[],"gun":0.0,"down":0,"fired":false,"by":"","tags":0,"winded":false,"guard_hearts":guard_hearts()})
	for c in shots:st.shots.append([c.id,c.by,snappedf(c.p.x,0.01),snappedf(c.p.y,0.01),snappedf(c.yaw,0.001),snappedf(c.far,0.01),snappedf(c.high,0.01),int(c.hit)])
	if mode==FFA and m.body>=0:
		st.score=int(m.score)
		st.tags=m.tags
	if live and m.body>=0 and m.out:
		st.down=ceili(m.down) if over_why=="" else 0
		st.fired=m.guard
		if not m.guard and members.has(m.killer):st.by=members[m.killer].name
	st.peels=[]
	for peel in peels:st.peels.append([peel.p.x,peel.p.y])
	for c in clouds:st.mist.append([c.p.x,c.p.y,c.r,c.life])
	if playing:
		st.body=m.body
		var v=crowd[m.body].vel
		st.vel=[snappedf(v.x,0.01),snappedf(v.y,0.01)]
		st.wqef=in_call(crowd[m.body].p)
		st.call_cd=ceili(m.call_cd)
		for c in calls:st.calls.append([c.p.x,c.p.y,c.life])
		if m.guard:
			for c in marks:st.marks.append([c.p.x,c.p.y])
			# Replicate depleted props to guards only when the stand is in view.
			# The count is public even if no nearby stand is visible.
			st.taken=m.seen_taken.duplicate()
			var eye=crowd[m.body].p
			var forward=Vector2(sin(m.look),cos(m.look))
			for i in taken:
				if i in m.seen_taken:continue
				var pos=item_position(i)
				if forward.dot(eye.direction_to(pos))>0.2 and item_sight(eye,pos):
					st.taken.append(i)
			m.seen_taken=st.taken.duplicate()
			st.drops={}
			for id in m.seen_taken:
				for child in children_of.get(id,[]):
					if drops.has(str(child)):st.drops[str(child)]=drops[str(child)]
			if st.ready==0:
				for row in st.actors:
					if row[7]==0:continue
					var pos=Vector2(row[0],row[1])*0.01
					if forward.dot(eye.direction_to(pos))<0.2 or not sight(eye,pos,clouds):
						row[7]=0.0
						row[9]=-1
		st.role="seek" if m.guard else "hide"
		if mode==FFA:st.role="seek" if crowd[m.body].drawn else "blend"
		st.slip=ceili(m.slip)
		if not m.guard and mode not in [PROP_HUNT,FFA]:
			var actor=crowd[m.body]
			st.tricks=[ceili(m.decoy),-1 if m.swapped else (0 if actor.gesture>=0 and swap_candidate(actor)!=null else 1),ceili(m.surrender),ceili(m.banana),-ceili(actor.mask) if actor.mask>0 else ceili(m.uniform)]
		st.cool=ceili(m.cool)
		st.penalty=ceili(m.penalty)
		st.gun=snappedf(m.penalty,0.01)
		st.hearts=m.hearts if m.guard else 0
		st.hold=roundi(100*m.hold)
		st.stamina=roundi(m.stamina)
		st.winded=m.winded
		st.tags=m.tags if m.guard or mode==FFA else 0
		st.score=int(m.score)
		st.safe=ceili(m.safe)
		st.auto=m.auto
		st.change=ceili(m.change)
		if mode==PROP_HUNT:
			st.taunt=ceili(m.taunt)
			st.bonus=m.bonus
		st.smoke=ceili(m.smoke)
		if not m.guard and mode!=FFA:
			st.alarm=maxi(0,ceili(m.alarm))
			st.overdue=m.overdue
			st.runs=m.runs
		st.rescue=not m.guard and rescue_target()!=null
		for c in cues:
			if c.wide or crowd[m.body].p.distance_to(c.p)<(Ruleset.WHISTLE_RANGE if c.kind==0 else (12 if c.kind==1 else 9)):
				st.cues.append([c.id,c.p.x,c.p.y,c.kind,snappedf(c.life,0.1),c.gain])
	return st
