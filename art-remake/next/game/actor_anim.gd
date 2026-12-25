extends RefCounted
# One shared skeleton playing hand-made clips, with the game's own poses laid over them.
# Arm and leg index 0 is the character's right (x<0), 1 the left.
const SIZES=[0.95,1.03,0.95,0.93,0.90,1.05,1.05]
const NAMES=["idle","walk","run","start","stop","turn_left","turn_right","look_around","caught"]

var skeleton          # template without meshes
var meshes=[]
var skins=[]
var clips={}
var count=0
var bone={}
var chains=[]         # ancestors of each bone, root first
var at=[]             # rest offset from the parent
var rest=[]           # rest rotations: local, then global
var globe=[]
var tmp=[]

func _init():
	var scene=load("res://people.glb").instantiate()
	skeleton=scene.find_children("*","Skeleton3D",true,false)[0]
	for i in 7:
		var o=skeleton.get_node("c"+str(i))
		meshes.append(o.mesh)
		skins.append(o.skin)
	for o in skeleton.get_children():o.free()
	count=skeleton.get_bone_count()
	for b in count:
		bone[String(skeleton.get_bone_name(b))]=b
		var chain=[b]
		while skeleton.get_bone_parent(chain[0])>=0:chain.push_front(skeleton.get_bone_parent(chain[0]))
		chains.append(chain)
		at.append(skeleton.get_bone_rest(b).origin)
		rest.append(skeleton.get_bone_rest(b).basis.get_rotation_quaternion())
		globe.append(skeleton.get_bone_global_rest(b).basis.get_rotation_quaternion())
	tmp.resize(count)
	var player=scene.find_children("*","AnimationPlayer",true,false)[0]
	for name in NAMES:sample_clip(name,player.get_animation(name))
	skeleton.get_parent().remove_child(skeleton)
	scene.free()

# Every clip becomes a table with one row of bone rotations per frame
func sample_clip(name,anim):
	var frames=roundi(anim.length*30.0)
	var turns=[]
	turns.resize(count)
	var places=-1
	for t in anim.get_track_count():
		var b=bone.get(String(anim.track_get_path(t).get_concatenated_subnames()),-1)
		if b<0:continue
		if anim.track_get_type(t)==Animation.TYPE_ROTATION_3D:turns[b]=t
		elif anim.track_get_type(t)==Animation.TYPE_POSITION_3D and b==bone.Hips:places=t
	var rows=[]
	var hips=PackedVector3Array()
	for f in frames+1:
		var time=minf(f/30.0,anim.length)
		var row=[]
		for b in count:row.append(rest[b] if turns[b]==null else anim.rotation_track_interpolate(turns[b],time))
		rows.append(row)
		hips.append(at[bone.Hips] if places<0 else anim.position_track_interpolate(places,time))
	clips[name]={"rows":rows,"hips":hips,"n":frames}

# Writes the pose at a frame into out and returns where the hips are
func sample(name,frame,out):
	var c=clips[name]
	var f=clampf(frame,0.0,c.n)
	var i=mini(int(f),c.n-1)
	var k=f-i
	var a=c.rows[i]
	var b=c.rows[i+1]
	for j in count:out[j]=a[j].slerp(b[j],k)
	return c.hips[i].lerp(c.hips[i+1],k)

func body(parent,skin):
	var sk=skeleton.duplicate()
	parent.add_child(sk)
	var o=MeshInstance3D.new()
	sk.add_child(o)
	o.skeleton=NodePath("..")
	dress(o,skin)
	return [sk,o]

func dress(o,skin):
	o.mesh=meshes[skin]
	o.skin=skins[skin]

# The state the model starts in
func setup(m):
	m.merge({"st":"idle","t":0.0,"it":randf()*120.0,"now":[],"hip":Vector3.ZERO,"from":[],"from_hip":Vector3.ZERO,"blend":1.0,"fade":0.15,"anchor":INF,"wait":randf_range(2,14),"top":0.0,"lean":0.0,"sit":0.0,"posed":false,"skipped":false,"tick":randi()%2,"look_yaw":0.0,"wave":false,"aw":[0.0,0.0],"run":0.0,"grip":0.0,"sh":[Vector2.ZERO,Vector2.ZERO],"el":[0.2,0.2]})
	m.now.resize(count)
	m.hip=sample("idle",m.it,m.now)
	write(m)

func write(m):
	var sk=m.sk
	var q=m.now
	for b in count:sk.set_bone_pose_rotation(b,q[b])
	sk.set_bone_pose_position(bone.Hips,m.hip)

# A change of clip fades from whatever is on screen at that moment
func go(m,state,fade,t=0.0):
	m.from=m.now.duplicate()
	m.from_hip=m.hip
	m.blend=0.0
	m.fade=fade
	m.st=state
	m.t=t

func choose(m,dt,speed,pose):
	var v=m.pace
	var yaw=m.root.rotation.y
	if m.anchor==INF:m.anchor=yaw
	m.it=fmod(m.it+dt*30.0,120.0)
	m.top=maxf(v,m.top-dt*6.0)
	# Arms need longer to come up than the speed does
	m.run=move_toward(m.run,smoothstep(2.9,4.6,v),dt*4.0)
	var st=m.st
	if pose==8:
		if st!="shot":go(m,"shot",0.08)
		m.t+=dt*30.0
	elif st=="shot":go(m,"idle",0.25)
	elif pose==6:
		if st!="idle":go(m,"idle",0.2)
	elif speed>0.15:
		if st=="stop":go(m,"move" if m.t<14.0 else "start",0.15)
		elif st!="move" and st!="start":go(m,"start" if v<3.5 else "move",0.15)
		if m.st=="start":
			m.t+=clampf(v*dt/(0.39*m.size)*17.0,dt*30.0,dt*90.0)
			if m.t>=17.0:
				go(m,"move",0.1)
				m.cycle=0.0
				m.stepped=true
	elif st=="move":
		if m.top>1.0:go(m,"stop",0.15,7.0)
		else:go(m,"idle",0.2)
		m.top=0.0
	elif st=="start":go(m,"idle",0.18)
	elif pose==7:
		if st!="caught":go(m,"caught",0.15)
		m.t+=dt*37.5
	elif st=="caught":go(m,"idle",0.2)
	elif st=="stop":
		var before=m.t
		m.t+=dt*30.0
		m.stepped=before<14.0 and m.t>=14.0
		if m.t>=36.0:
			go(m,"idle",0.15)
			m.it=0.0
	else:
		var drift=angle_difference(m.anchor,yaw)
		if st.begins_with("turn"):
			m.t+=dt*48.0
			if m.t>=clips[st].n:
				go(m,"idle",0.15)
				m.it=0.0
		elif absf(drift)>0.6 and pose!=2:
			go(m,"turn_left" if drift>0 else "turn_right",0.12)
			m.anchor=yaw
		elif st=="look":
			m.t+=dt*30.0
			var finished=m.t>=clips.look_around.n
			if pose!=0 or finished:
				go(m,"idle",0.2)
				if finished:m.it=0.0
		elif pose==0:
			m.wait-=dt
			if m.wait<0:
				go(m,"look",0.2)
				m.wait=randf_range(6,16)
	if m.st in ["move","start","stop","shot"] or pose==6:m.anchor=yaw

# Where the hips are and the clip pose there, before anything the game adds
func clip_pose(m,q):
	match m.st:
		"idle":return sample("idle",m.it,q)
		"move":
			var v=m.pace
			var phase=fposmod(m.cycle/TAU,1.0)
			var hip=sample("walk",phase*40.0,q)
			if m.run>0.001:hip=mix(q,hip,sample("run",phase*32.0,tmp),smoothstep(0.0,1.0,m.run))
			var still=1.0-effort(v)
			if still>0.001:hip=mix(q,hip,sample("idle",m.it,tmp),still)
			return hip
		"look":return sample("look_around",m.t,q)
		"caught":return sample("caught",m.t if m.t<70.0 else 56.0+fmod(m.t-56.0,14.0),q)
		"shot":return sample("caught",minf(6.0+m.t,10.0),q)
	return sample(m.st,m.t,q)

func mix(q,hip,other,w):
	for b in count:q[b]=q[b].slerp(tmp[b],w)
	return hip.lerp(other,w)

# Slow walkers take smaller steps
func effort(v):
	return lerpf(0.4,1.0,smoothstep(0.1,1.3,v))

# Metres covered by one full two-step loop
func stride(m):
	return lerpf(3.4,5.55,smoothstep(0.0,1.0,m.run))*effort(m.pace)*m.size

# Position and rotation of a bone in the skeleton's space
func where(q,hip,b):
	var p=Vector3.ZERO
	var g=Quaternion.IDENTITY
	for i in chains[b]:
		p+=g*(hip if i==bone.Hips else at[i])
		g=g*q[i]
	return [p,g]

func frame(d,pole):
	var y=d.normalized()
	var z=(pole-y*y.dot(pole)).normalized()
	return Basis(y.cross(z),y,z)

# Two bones reaching for a point, the middle joint leaning towards the pole
func reach(q,hip,upper,lower,end,extra,target,pole,rest_pole,w):
	var a=skeleton.get_bone_global_rest(upper).origin
	var b=skeleton.get_bone_global_rest(lower).origin
	var c=skeleton.get_bone_global_rest(end).origin
	var long=a.distance_to(b)
	var short=b.distance_to(c)+extra
	var start=where(q,hip,upper)
	var parent=start[1]*q[upper].inverse()
	var d=target-start[0]
	var far=clampf(d.length(),absf(long-short)+0.01,long+short-0.002)
	var n=d.normalized()
	var cosine=clampf((long*long+far*far-short*short)/(2.0*long*far),-1,1)
	var side=(pole-n*n.dot(pole)).normalized()
	var middle=start[0]+(n*cosine+side*sqrt(1.0-cosine*cosine))*long
	var up=(frame(middle-start[0],pole)*frame(b-a,rest_pole).transposed()).get_rotation_quaternion()*globe[upper]
	var low=(frame(start[0]+n*far-middle,pole)*frame(c-b,rest_pole).transposed()).get_rotation_quaternion()*globe[lower]
	q[upper]=q[upper].slerp(parent.inverse()*up,w)
	q[lower]=q[lower].slerp((parent*q[upper]).inverse()*low,w) if w<1.0 else up.inverse()*low

func arm(q,hip,i,target,w):
	var n="Right" if i==0 else "Left"
	reach(q,hip,bone[n+"UpperArm"],bone[n+"LowerArm"],bone[n+"Hand"],0.05,target,Vector3(i*1.6-0.8,-1,-0.35),Vector3(0,0,-1),w)
	q[bone[n+"Hand"]]=q[bone[n+"Hand"]].slerp(rest[bone[n+"Hand"]],w)

# Palm and the direction the forearm points
func hand(m,i):
	var n="Right" if i==0 else "Left"
	var low=where(m.now,m.hip,bone[n+"LowerArm"])
	var along=low[1]*at[bone[n+"Hand"]]
	var d=along.normalized()
	return [low[0]+along+d*0.05,d]

func bend(q,name,x,y=0.0,z=0.0):
	var b=bone[name]
	q[b]=q[b]*Quaternion.from_euler(Vector3(x,y,z))

# Everything the model shows this frame
func pose(art,m,dt,pose_id,phase,lean,bag,inspection=0.0,item=Vector3.ZERO,large_item=false):
	var sitting=pose_id==6
	var shooter=m.gun!=null
	var v=m.pace
	var walk=smoothstep(0.05,1.3,v)
	var stoop=smoothstep(1.45,2.05,m.lost)*(1.0-smoothstep(2.6,3.0,m.lost))
	var time=art.time
	m.lean=lerpf(m.lean,float(lean),1.0-exp(-dt*12))
	m.sit=move_toward(m.sit,1.0 if sitting else 0.0,dt*6.0)
	m.body.position.y=maxf(0,sin(time*8.5+phase))*0.13 if pose_id==2 and v<1.0 else 0.0
	m.blend=minf(1.0,m.blend+dt/m.fade)
	# Show the full grip immediately on spawn, then ease between poses.
	var preparing=pose_id==preload("res://settings.gd").GUARD_AIM_POSE
	var aiming=preparing or m.aim>0
	var holding=shooter and (pose_id==0 or preparing or pose_id==7 and v>0.5)
	var carrying=holding and v>4.1 and not aiming
	m.grip=lerpf(m.grip,float(holding and not carrying),1.0-exp(-dt*9) if m.posed else 1.0)
	# The game's own arm poses: pitch and roll of a straight hanging arm, and the elbow
	for i in 2:
		var side=2*i-1
		var shoulder=null
		var elbow=0.0
		var quick=12.0
		if i==0 and bag:
			shoulder=Vector2(-0.12*cos(m.cycle)*walk,-0.3)
			elbow=0.1
		if carrying:
			# Let the run clip drive the free arm. Keep the pistol low and clear of the hip.
			if i==0:
				shoulder=Vector2(-0.22+0.22*cos(m.cycle),-0.16)
				elbow=0.76
		elif holding:
			quick=30.0 if aiming else 12.0
			var kick=smoothstep(0.62,0.8,m.aim)*0.35
			shoulder=Vector2(-1.2-kick,0.38 if i==0 else -0.4) if aiming else Vector2(-0.34,0.36 if i==0 else -0.4)
			elbow=0.24 if aiming else 1.0
		match pose_id:
			8:
				quick=9.0
				shoulder=Vector2(-0.2,side*1.35)
				elbow=0.3+0.4*i
			9:
				shoulder=Vector2(-0.3-0.75*stoop,side*0.3*(1.0-stoop))
				elbow=0.55*(1.0-stoop)+0.08
			1:
				shoulder=Vector2(-0.95+sin(time*3.3+phase)*0.16,side*0.06) if i==1 else Vector2(-0.55,side*0.16)
				elbow=0.55+sin(time*3.3+phase)*0.3 if i==1 else 0.75
			2:
				quick=13.0
				var pump=sin(time*8.5+phase+i*0.7)
				shoulder=Vector2(-0.35,side*(2.45+0.2*pump))
				elbow=0.45+0.35*pump
			7:
				if m.st!="caught" and not shooter:
					shoulder=Vector2(-0.15,side*2.35)
					elbow=0.35
			4,6:
				quick=8.0
				if i==1:
					var sip=smoothstep(0.35,0.95,sin(m.settle*0.9+phase))
					shoulder=Vector2(-0.45-0.42*sip,0.06-0.2*sip)
					elbow=1.25+0.95*sip
				elif sitting:
					shoulder=Vector2(-0.5,-0.04)
					elbow=0.8
			5:
				quick=9.0
				var talk=sin(m.settle*(2.3+0.5*i)+phase+i*1.7)
				shoulder=Vector2(-0.32-0.2*talk,side*(0.2+0.08*talk))
				elbow=1.15+0.45*talk if i==1 or sin(m.settle*0.6+phase)>0.0 else 0.35
		if i==1 and (m.wave or pose_id==preload("res://campus_events.gd").PHOTO_POSE):
			shoulder=Vector2(-0.35,2.0+0.1*sin(time*5))
			elbow=0.55+0.3*sin(time*5)
		if shoulder!=null:
			if m.aw[i]<0.02:
				m.sh[i]=shoulder
				m.el[i]=elbow
			var ease=1.0-exp(-dt*quick)
			m.sh[i]=m.sh[i].lerp(shoulder,ease)
			m.el[i]=lerpf(m.el[i],elbow,ease)
		m.aw[i]=lerpf(m.aw[i],0.0 if shoulder==null else 1.0,1.0-exp(-dt*quick) if m.posed else 1.0)

	# Nobody sees this one now, or it is far enough to move at half the rate
	if m.posed and art.cull:
		var p=m.root.position
		var gap=art.cam.position.distance_squared_to(p)
		if not m.root.visible or gap>16.0 and art.cam.is_position_behind(p+Vector3.UP):
			m.skipped=true
			return
		m.tick^=1
		if gap>196.0 and m.tick==1:return
	if m.skipped:
		m.blend=1.0
		m.skipped=false
	m.posed=true

	var q=m.now
	var hip=clip_pose(m,q)
	if m.blend<1.0:
		var w=smoothstep(0.0,1.0,m.blend)
		var from=m.from
		for b in count:q[b]=from[b].slerp(q[b],w)
		hip=m.from_hip.lerp(hip,w)

	var legs=absf(m.lean)>0.01 or stoop>0.001 or m.sit>0.001
	var feet=[]
	if legs:
		for n in ["Right","Left"]:feet.append(where(q,hip,bone[n+"Foot"]))
	# Weight shifting, leaning into effort and turns, peeking round corners
	var back=Vector3(m.push*0.6+stoop*0.65,sin(m.settle*1.1+phase)*0.13 if pose_id==5 else 0.0,m.bank*0.7+m.lean*0.11)
	if pose_id==1:back.x+=0.08
	if inspection>0.0:
		back.x+=0.14*smoothstep(0.0,0.32,inspection)*(1.0-smoothstep(0.45,0.88,inspection))
	if back.length_squared()>0.00001:
		bend(q,"Spine",back.x,back.y*0.5,back.z)
		bend(q,"Chest",back.x,back.y*0.5,back.z)
	if m.look_yaw!=0.0 or back.length_squared()>0.00001:
		bend(q,"Neck",-back.x*0.7,m.look_yaw*0.4,-back.z*0.7)
		bend(q,"Head",-back.x*0.7,m.look_yaw*0.6-back.y,-back.z*0.7)
	if legs:
		var root=q[bone.Root]
		var place=root*hip
		place+=Vector3(-m.lean*0.13,-stoop*0.4,-stoop*0.08)
		place=place.lerp(Vector3(0,(0.46+0.085*m.size)/m.size,-0.05/m.size),m.sit)
		hip=root.inverse()*place
		for i in 2:
			var n="Right" if i==0 else "Left"
			var goal=feet[i][0].lerp(Vector3((2*i-1)*0.12,0.1,0.33),m.sit)
			var foot=bone[n+"Foot"]
			reach(q,hip,bone[n+"UpperLeg"],bone[n+"LowerLeg"],foot,0.0,goal,Vector3((2*i-1)*0.1,0,1),Vector3(0,0,1),1.0)
			q[foot]=where(q,hip,bone[n+"LowerLeg"])[1].inverse()*feet[i][1]
	if m.aw[0]>0.005 or m.aw[1]>0.005:
		var chest=where(q,hip,bone.Chest)[1]
		var delta=chest*globe[bone.Chest].inverse()
		for i in 2:
			var w=m.aw[i]
			if w<0.005:continue
			var n="Right" if i==0 else "Left"
			var clav=bone[n+"Shoulder"]
			var upper=bone[n+"UpperArm"]
			var lower=bone[n+"LowerArm"]
			var palm=bone[n+"Hand"]
			var hang=Quaternion(Vector3.BACK,-(2*i-1)*PI/4)
			var turn=delta*Quaternion.from_euler(Vector3(m.sh[i].x,0,m.sh[i].y))
			var up=turn*hang*globe[upper]
			var low=turn*Quaternion(Vector3.RIGHT,-m.el[i])*hang*globe[lower]
			q[upper]=q[upper].slerp((chest*q[clav]).inverse()*up,w)
			q[lower]=q[lower].slerp(up.inverse()*low,w)
			q[palm]=q[palm].slerp(rest[palm],w)
	# Down for the dropped gun
	if stoop>0.001:arm(q,hip,0,m.loose.position/m.size+Vector3(0,0.05,0),stoop)
	if inspection!=0.0:
		inspect_item(q,hip,m,inspection,item,large_item)
	m.hip=hip

	if shooter and m.gun.visible:
		var right=hand(m,0)
		var d=right[1]
		var up=Vector3.UP-d*d.y
		if up.length_squared()<0.02:up=Vector3.BACK-d*d.z
		up=up.normalized()
		var hold=Basis(up.cross(-d),up,-d)
		m.gun.transform=Transform3D(hold,right[0]-hold*Vector3(0,-0.045,0.025))
		# The other hand cups the grip
		if m.grip>0.005:
			arm(q,hip,1,m.gun.transform*Vector3(-0.035,-0.07,0.015),minf(m.grip,m.aw[1]))
	write(m)
	if m.bag!=null and m.bag.visible:m.bag.position=hand(m,0)[0]
	if m.cup!=null and m.cup.visible:
		var left=hand(m,1)
		m.cup.position=left[0]+Vector3(0,0.035,0.035)
		m.cup.rotation.x=-0.45*smoothstep(1.6,2.2,m.el[1])

func inspect_item(q,hip,m,progress,item,large_item):
	var pickup=m.body.to_local(item+Vector3.UP*0.055)
	pickup.z=maxf(0.13,pickup.z)
	var examine=pickup if large_item else Vector3(-0.18,1.28,0.34)/m.size
	var pocket=Vector3(-0.28,0.86,0.035)/m.size
	if progress<0.0:
		var tuck=absf(progress)
		var target=examine.lerp(pocket,smoothstep(0.0,0.72,tuck))
		arm(q,hip,0,target,1.0-smoothstep(0.73,1.0,tuck))
		return
	var target=pickup.lerp(examine,smoothstep(0.32,0.94,progress))
	arm(q,hip,0,target,smoothstep(0.0,0.28,progress))

# The template is never in the tree, so it has to be let go of by hand
func _notification(what):
	if what==NOTIFICATION_PREDELETE and is_instance_valid(skeleton):skeleton.free()
