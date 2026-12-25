from patch_gun_util import *
p="game/match.gd";s=load(p)
s=sub(s,'"clock":ceili(minf(seconds,length))','"clock":maxi(0,ceili(minf(seconds,length)))');save(p,s)
# ---------------------------------------------------------------- art
p="game/art.gd";s=load(p)
s=sub(s,"	var seat=make_node(root)\n",'''	var gun=null
	var loose=null
	if skin==6:
		# In the hand the barrel runs on from the forearm, sights up
		gun=pistol(fore[0])
		gun.transform=Transform3D(Basis(Vector3.LEFT,Vector3.BACK,Vector3.UP),Vector3(0,-0.41,0.03))
		loose=pistol(root)
		loose.visible=false
	var seat=make_node(root)
''')
s=sub(s,'return {"bag":bag,','return {"gun":gun,"loose":loose,"lost":0.0,"fall":0.0,"aim":0.0,"bag":bag,')
s=sub(s,"func bend_arm(model,i,elbow):",'''# Points along -Z with the sights up
func pistol(parent):
	var o=make_node(parent)
	box(o,"2c343d",0,0.034,-0.09,0.036,0.044,0.27)
	box(o,"4a5560",0,0.058,-0.09,0.022,0.008,0.262)
	box(o,"20262d",0,0.004,-0.06,0.031,0.024,0.2)
	beam(o,"171b20",Vector3(0,0.036,-0.22),Vector3(0,0.036,-0.245),0.013,1.0,12)
	box(o,GOLD,0,0.066,-0.213,0.007,0.012,0.012)
	for side in [-1,1]:
		box(o,"171b20",side*0.009,0.066,0.034,0.007,0.012,0.012)
		box(o,GOLD,side*0.0185,0.034,-0.02,0.002,0.012,0.09)
		box(o,"7a4526",side*0.013,-0.055,0.03,0.014,0.1,0.042,Vector3(-0.24,0,0))
	box(o,"20262d",0,-0.053,0.03,0.022,0.115,0.05,Vector3(-0.24,0,0))
	box(o,"20262d",0,-0.037,-0.045,0.01,0.006,0.055)
	box(o,"20262d",0,-0.02,-0.071,0.01,0.036,0.006)
	box(o,"4a5560",0,-0.016,-0.034,0.007,0.026,0.008,Vector3(0.3,0,0))
	return o

func bend_arm(model,i,elbow):''')
s=sub(s,"	var sitting=pose==6\n",'''	var sitting=pose==6
	# Shot: topple backwards with a small bounce. Getting up is slower.
	model.fall=move_toward(model.fall,1.0 if pose==8 else 0.0,dt*(2.7 if pose==8 else 1.5))
	var flat=model.fall*model.fall
	if pose==8:flat-=sin(clampf((model.fall-0.8)*5.0,0,1)*PI)*0.07
	model.root.rotation.x=-1.46*flat
	model.aim=maxf(0.0,model.aim-dt)
	model.lost=model.lost+dt if pose==9 else 0.0
	# Bending down for a dropped gun
	var stoop=smoothstep(1.45,2.05,model.lost)*(1.0-smoothstep(2.6,3.0,model.lost))
	if model.gun!=null:
		model.gun.visible=pose!=8 and not sitting and (pose!=9 or model.lost>2.3)
		model.loose.visible=pose==9 and model.lost<=2.3
		var t=clampf(model.lost/0.42,0,1)
		var hop=sin(clampf((model.lost-0.42)/0.22,0,1)*PI)*0.09
		model.loose.position=Vector3(-0.17,lerpf(1.12,0.035,t*t)+hop,lerpf(0.42,0.62,t))
		model.loose.rotation=Vector3(0,2.2+t*2.4,PI/2*t)
''')
s=sub(s,"	var rest=sin(model.settle*0.55+phase)  ","	var rest=sin(model.settle*0.55+phase)*(1.0-model.fall)  ")
s=sub(s,"		knee+=idle*(0.05+0.27*relaxed)\n","		knee+=idle*(0.05+0.27*relaxed)\n		hip+=stoop*0.75\n		knee+=stoop*1.5+0.35*flat*float(i)\n		hip+=0.2*flat*float(i)\n")
s=sub(s,"	if pose==5:back.y+=","	back.x+=stoop*0.75\n	if pose==5:back.y+=")
s=sub(s,"*0.27*idle\n	model.head","*0.27*idle*(1.0-model.fall)\n	model.head")
s=sub(s,"		match pose:\n			1:\n				quick=11.0",'''		if model.gun!=null and pose==0:
			# Two hands on the gun: lowered while walking, up when firing
			quick=30.0 if model.aim>0 else 12.0
			var kick=smoothstep(0.62,0.8,model.aim)*0.35
			shoulder=Vector2(-1.28-kick,0.3 if i==0 else -0.36) if model.aim>0 else Vector2(-0.42+0.1*s,0.3 if i==0 else -0.4)
			elbow=0.24 if model.aim>0 else 0.88
		match pose:
			8:
				quick=9.0
				shoulder=Vector2(-0.2,side*1.35)
				elbow=0.3+0.4*i
			9:
				quick=11.0
				shoulder=Vector2(-0.3-0.75*stoop,side*0.3*(1.0-stoop))
				elbow=0.55*(1.0-stoop)+0.08
			1:
				quick=11.0''')
# effects
s=sub(s,"func update_fx(dt):\n	time+=dt\n",'''func glow(color):
	var k="glow"+color
	if not mats.has(k):
		var m=StandardMaterial3D.new()
		m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color=Color(color)
		mats[k]=m
	return mats[k]

func spark(o,life,from=1.0,to=1.0,drift=Vector3.ZERO):
	o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sparks.append({"o":o,"t":0.0,"life":life,"size":o.scale,"from":from,"to":to,"drift":drift})

func fire_fx(muzzle,hit,person):
	var line=beam(self,"fff0b8",muzzle,hit,0.011,1.0,6)
	line.material_override=glow("ffe9a0")
	spark(line,0.075,1.0,1.0)
	for c in [["ffd257",0.17],["fff6d8",0.1]]:
		var o=ball(self,c[0],muzzle.x,muzzle.y,muzzle.z,c[1],c[1],c[1])
		o.material_override=glow(c[0])
		spark(o,0.07,1.0,1.5)
	for k in 7:
		var d=Vector3(randf_range(-1,1),randf_range(0,1.2),randf_range(-1,1))
		var o=ball(self,["f7d9a8","e8b06c","fff2d6"][k%3] if person else ["c98f62","b57a52","e0b48a"][k%3],hit.x,hit.y,hit.z,0.11,0.11,0.11)
		spark(o,randf_range(0.28,0.5),1.0,0.05,d*1.3)

# Everyone sees the same bullets. Your own were already drawn on the click.
func show_shots(list,follow,local):
	var fresh=[]
	for row in list:
		if row[0]<=last_shot:continue
		last_shot=int(row[0])
		fresh.append(row)
		var by=int(row[1])
		if by<actors.size():actors[by].aim=0.85
		var ray=Vector3(sin(row[4]),0,cos(row[4]))
		var p=Vector3(row[2],0,row[3])
		if by==follow and local:continue
		fire_fx(p+Vector3.UP*1.4+ray*0.75,p+ray*row[5]+Vector3.UP*row[6],row[7]==1)
	return fresh

func own_shot(target):
	kick=1.0
	var ray=-cam.global_transform.basis.z
	var from=cam.global_position
	var end=from+ray*Round.flight(Vector2(from.x,from.z),atan2(ray.x,ray.z))/maxf(0.25,Vector2(ray.x,ray.z).length())
	if ray.y<-0.02:
		var ground=-from.y/ray.y
		if ground<from.distance_to(end):end=from+ray*ground
	if target>=0:
		var q=actors[target].root.position
		end=from+ray*Vector2(q.x-from.x,q.z-from.z).length()
	fire_fx(weapon.to_global(Vector3(0,0.036,-0.27)),end,target>=0)

func build_hands():
	hands=make_node(cam)
	hands.scale=Vector3.ONE*0.4
	weapon=pistol(hands)
	for i in 2:
		var arm=make_node(hands)
		var skin_tone="b9794f"
		ball(arm,skin_tone,0,0,0,0.082,0.092,0.1)
		for k in 4:ball(arm,skin_tone,-0.036 if i==0 else 0.034,0.026-k*0.021,-0.028,0.034,0.025,0.06)
		var out=Vector3(0.17,-0.2,0.42) if i==0 else Vector3(-0.27,-0.22,0.4)
		beam(arm,"284f96",out*0.17,out,0.052,1.25,16)
		beam(arm,GOLD,out*0.15,out*0.21,0.055,1.0,16)
		fists.append(arm)
	for o in hands.find_children("*","MeshInstance3D",true,false):o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hands.visible=false

# gun counts down the seconds until a dropped gun is back in the hand
func hold_gun(dt,gun,model):
	kick=move_toward(kick,0.0,dt*4.2)
	var punch=kick*kick
	var bob=smoothstep(0.3,3.0,model.pace)*(1.0-zoom*0.8)
	var sway=Vector3(sin(model.cycle)*0.011,-absf(cos(model.cycle))*0.013,0)*bob
	var place=Vector3(0.135,-0.142,-0.42).lerp(Vector3(0,-0.069,-0.36),zoom)
	place.y+=sin(time*1.7)*0.002
	var t=Round.FUMBLE-gun if gun>0 else 9.0
	var slip=clampf(t/0.5,0,1)
	var back=smoothstep(2.35,2.95,t)
	hands.position=Vector3.ZERO
	weapon.position=place+sway+Vector3(0,punch*0.018,punch*0.075)
	weapon.rotation=Vector3(punch*0.3,0,0)
	weapon.visible=true
	var grip=weapon.position
	if gun>0:
		if t<2.35:
			weapon.position+=Vector3(0.05*slip,-1.1*slip*slip,-0.06*slip)
			weapon.rotation+=Vector3(-2.6*slip,0.8*slip,1.9*slip)
			weapon.visible=slip<1
		else:
			weapon.position.y-=(1.0-back)*0.5
			weapon.rotation.x-=(1.0-back)*0.7
			grip=weapon.position
	# Startled open hands, then reaching down for it
	var free=0.0 if gun<=0 or t>2.35 else slip
	var reach=smoothstep(1.35,1.95,t)*free
	fists[0].position=grip+Vector3(0.004,-0.05,0.034)+Vector3(0.07,0.035+sin(t*17)*0.008*(1.0-reach),0.02)*free+Vector3(-0.02,-0.36,-0.1)*reach
	fists[1].position=grip+Vector3(-0.032,-0.068,0.026)+Vector3(-0.14,0.05-sin(t*17)*0.008*(1.0-reach),0.02)*free+Vector3(0,-0.14,0.02)*reach
	if gun>0 and t>=2.35:fists[1].position.y-=(1.0-back)*0.25
	return free

func update_fx(dt):
	time+=dt
	for i in range(sparks.size()-1,-1,-1):
		var p=sparks[i]
		p.t+=dt
		if p.t>=p.life:
			p.o.queue_free()
			sparks.remove_at(i)
			continue
		p.o.scale=p.size*lerpf(p.from,p.to,p.t/p.life)
		p.o.position+=p.drift*dt
		p.drift.y-=dt*3.5
''')
s=sub(s,"var first_person=false\n","var first_person=false\nvar hands\nvar weapon\nvar fists=[]\nvar sparks=[]\nvar kick=0.0\nvar last_shot=0\nvar dip=0.0\n")
s=sub(s,"	add_child(cam)\n","	add_child(cam)\n	build_hands()\n")
s=sub(s,"	patrol.arms[0].rotation=Vector3(-0.55,0,-0.1)\n	bend_arm(patrol,0,1.75)\n","")
s=sub(s,"	main_model.root.visible=true\n	patrol","	hands.visible=false\n	main_model.root.visible=true\n	patrol")
s=sub(s,"	score=0\n	score_label","	last_shot=0\n	score=0\n	score_label")
s=sub(s,"			changed.root.transform=a.root.transform\n","			changed.root.transform=a.root.transform\n			changed.root.rotation=a.root.rotation\n			changed.fall=a.fall\n")
s=sub(s,"int(row[4]),i*1.73,row[6],row[7]==1)\n","int(row[4]),i*1.73,row[6],row[7]==1)\n		a.root.position.y=0.17*a.fall*a.fall\n		a.gone=int(row[4]) in [3,8]\n		# In first person you do not see your own body\n		a.body.visible=not (first_person and i==follow)\n		for leg in a.feet:leg.visible=a.body.visible\n")
s=sub(s,'"blocked":false,','"blocked":false,"gone":false,')
i=s.index("	if first_person:\n		cam.position=");j=s.index("	var aim=me+Vector3.UP*1.87",i)
s=s[:i]+'''	hands.visible=first_person
	cam.near=0.02 if first_person else 0.045
	if first_person:
		var model=actors[follow]
		var free=hold_gun(dt,state.gun,model)
		# Glance down at the dropped gun
		var t=Round.FUMBLE-state.gun
		dip=lerpf(dip,0.62*smoothstep(0.1,0.5,t)*(1.0-smoothstep(2.2,2.9,t)) if state.gun>0 else 0.0,1.0-exp(-dt*12))
		var stride=smoothstep(0.3,3.0,model.pace)
		cam.position=me+Vector3.UP*(1.66-0.45*dip*smoothstep(1.3,2.0,t)*float(state.gun>0)-absf(sin(model.cycle))*0.022*stride)
		cam.rotation=Vector3(clampf(-pitch-dip+kick*kick*0.022,-1.45,1.45),yaw,sin(model.cycle)*0.004*stride)
		cam.fov=80-zoom*34
		see_through(follow,behind,me)
		return
'''+s[j:]
s=cut(s,"func pick(follow):","var patrol\n",'''# Whoever a bullet through the crosshair meets first, or -1
func pick(follow):
	var from=cam.global_position
	var to=from-cam.global_transform.basis.z*Round.SHOT
	var me=actors[follow].root.position
	var best=INF
	var chosen=-1
	for i in actors.size():
		var a=actors[i]
		if i==follow or a.gone or not a.root.visible:continue
		var p=a.root.position
		var near=Geometry3D.get_closest_points_between_segments(from,to,p+Vector3.UP*0.2,p+Vector3.UP*1.8)
		var d=from.distance_to(near[0])
		if near[0].distance_to(near[1])>0.3 or d>=best:continue
		if not Round.sight(Vector2(me.x,me.z),Vector2(p.x,p.z),haze):continue
		best=d
		chosen=i if a.skin!=6 else -1
	return chosen

''')
save(p,s)
# ---------------------------------------------------------------- input
p="game/main.gd";s=load(p)
s=sub(s,"		if ev.keycode==KEY_V and ui.screen==\"game\":\n			art.first_person=not art.first_person\n			pitch=0.08\n","")
s=sub(s,"clampf(pitch+ev.relative.y*0.0027,-0.36,0.71)","clampf(pitch+ev.relative.y*(0.0033 if art.first_person else 0.0027)*aim_speed,-1.25 if art.first_person else -0.36,1.2 if art.first_person else 0.71)")
s=sub(s,"		yaw-=ev.relative.x*0.0033\n","		# Slower while looking down the sights\n		var aim_speed=lerpf(1.0,0.55,art.zoom) if art.first_person else 1.0\n		yaw-=ev.relative.x*0.0033*aim_speed\n")
i=s.index('		elif ui.st.role=="seek" and ui.st.ready==0');j=s.index("func held(",i)
s=s[:i]+'''		elif ui.st.role=="seek" and ui.st.ready==0 and ui.st.penalty==0 and ui.st.cool==0 and shot_wait<=0:
			shot_wait=0.95
			art.own_shot(ui.mouse_target)
			sfx("shot",0,1.0)
			net.shoot(ui.mouse_target,wrapf((free_yaw if freelook else yaw)+PI,-PI,PI),pitch)

'''+s[j:]
s=sub(s,"var prev_change=0\n","var prev_change=0\nvar shot_wait=0.0\nvar prev_hearts=0\n")
s=sub(s,"st.actors[follow][4]!=3:break","st.actors[follow][4] not in [3,8]:break")
s=sub(s,"		last_role=st.role\n		prev_goal","		last_role=st.role\n		prev_hearts=int(st.hearts)\n		ui.hurt=0.0\n		shot_wait=0.0\n		prev_goal")
s=sub(s,"	var pos=st.actors[follow]\n",'''	shot_wait-=dt
	if art.first_person!=(st.role=="seek"):
		art.first_person=st.role=="seek"
		pitch=0.045
	var pos=st.actors[follow]
''')
s=sub(s,"	voice.update(net,talk,dt,yaw)\n","	if st.gun>0:dir=Vector2.ZERO\n	voice.update(net,talk,dt,yaw)\n")
s=sub(s,'	if st.event!="" and previous_event!=st.event:sfx("hit")\n','''	for shot in art.show_shots(st.shots,follow,st.role=="seek"):
		if int(shot[1])==follow and st.role=="seek":continue
		var gap=Vector2(shot[2],shot[3])-my_pos
		sfx("shot",gap.normalized().dot(Vector2(cos(yaw),-sin(yaw)))*0.84,clampf(1.1-gap.length()/26,0.3,1.0))
	if st.role=="seek" and last_role=="seek" and st.hearts<prev_hearts:
		ui.hurt=1.0
		sfx("drop")
	if st.fired and last_role=="seek":ui.hurt=1.0
	prev_hearts=int(st.hearts)
	if st.event!="" and previous_event!=st.event and st.event not in ["shot","miss"]:sfx("hit")
''')
s=sub(s,'''ui.t("Jailed! A teammate can rescue you","Tchedditi! Sa7bk y9der yfekkek")''','''(ui.t("No hearts left. You lost your badge","Salaw l9loub. Khserti lbadge") if st.fired else ui.t("You got shot!","Tirou 3lik!"))''')
s=sub(s,'"step","whistle","clink","call"]:','"step","whistle","clink","call","shot","drop"]:')
s=sub(s,'"clink":0.21,"call":0.3}','"clink":0.21,"call":0.3,"shot":0.46,"drop":0.62}')
s=sub(s,'"call":390+120*sin(6*u)}','"call":390+120*sin(6*u),"shot":170-120*u,"drop":2100+340*sin(u*31)}')
s=sub(s,"		var amp=v*7050",'''		if kind=="shot":
			# A crack, then a low thump that rolls away
			dull=lerpf(dull,random.randf_range(-1,1),lerpf(0.85,0.08,minf(1,u*3.2)))
			v=dull*(2.6*exp(-u*9)+0.9)+sin(phase)*1.3*exp(-u*7)
		if kind=="drop":
			# Metal on stone, bouncing twice
			var hit=u if u<0.42 else (u-0.42 if u<0.7 else u-0.7)
			v=(sin(phase)*0.5+sin(phase*1.47)*0.4+random.randf_range(-0.4,0.4)*exp(-hit*60))*exp(-hit*16)*(1.4 if u<0.42 else 1.0)*(1.0 if u>0.0 else 0.0)
		var amp=v*7050''')
s=sub(s,"	var phase=0.0\n	var random","	var phase=0.0\n	var dull=0.0\n	var random")
save(p,s)
