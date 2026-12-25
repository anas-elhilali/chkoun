def load(p): return open(p,encoding="utf8").read()
def save(p,s): open(p,"w",encoding="utf8",newline="\n").write(s)
def sub(s,a,b):
    assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
# ---- Movement: bodies gain and lose speed instead of switching on and off
p="game/match.gd";s=load(p)
s=sub(s,'return {"p":p,"yaw"','return {"p":p,"vel":Vector2.ZERO,"yaw"')
i=s.index("func travel(a,dir,speed,dt):");j=s.index("func civilian(",i)
s=s[:i]+'''# Shared by players, bots and the guests' prediction so everyone moves alike.
static func glide(p,vel,want,dt):
	var rate=15.0 if want.length_squared()>=vel.length_squared() else 21.0
	vel=vel.move_toward(want,rate*dt)
	var d=vel*dt
	if walkable(p+d):p+=d
	else:
		if walkable(p+Vector2(d.x,0)):p.x+=d.x
		else:vel.x=0.0
		if walkable(p+Vector2(0,d.y)):p.y+=d.y
		else:vel.y=0.0
	return [p,vel]

func travel(a,dir,speed,dt):
	var old=a.p
	var moved=glide(a.p,a.vel,dir*speed,dt)
	a.p=moved[0]
	a.vel=moved[1]
	a.speed=a.p.distance_to(old)/maxf(0.001,dt)
	if dir.length_squared()>0.01:a.yaw=lerp_angle(a.yaw,bearing(dir),1.0-exp(-dt*11))

'''+s[j:]
s=sub(s,"		a.speed=0\n		a.pose=7\n","		travel(a,Vector2.ZERO,0,dt)\n		a.pose=7\n")
s=sub(s,"		a.speed=0\n		a.pose=a.activity\n","		travel(a,Vector2.ZERO,0,dt)\n		a.pose=a.activity\n")
s=sub(s,"		st.body=m.body\n","		st.body=m.body\n		var v=crowd[m.body].vel\n		st.vel=[snappedf(v.x,0.01),snappedf(v.y,0.01)]\n")
save(p,s)
p="game/wire.gd";s=load(p)
s=sub(s,"var ahead=Vector2.ZERO\nvar ping","var ahead=Vector2.ZERO\nvar ahead_vel=Vector2.ZERO\nvar ping")
s=sub(s,"	for i in history.size():\n		var v=history[i]","	ahead_vel=Vector2(st.vel[0],st.vel[1])\n	for i in history.size():\n		var v=history[i]")
i=s.index("func predict(");j=s.index("func local_view(",i)
s=s[:i]+'''func predict(dir,run,dt,st):
	var guard=st.role=="seek"
	var speed=(5.55 if guard else 5.2) if run and st.stamina>2 else (3.65 if guard else 2.55)
	# Same small slices as the host, so both land in the same place.
	var n=maxi(1,ceili(dt/0.034))
	for i in n:
		var moved=Round.glide(ahead,ahead_vel,dir*speed,dt/n)
		ahead=moved[0]
		ahead_vel=moved[1]

'''+s[j:]
s=sub(s,"	if dir.length_squared()>0.01:\n		row[2]=roundi(Round.bearing(dir)*100)\n		row[3]=46 if run and state.stamina>2 else 26","	row[3]=roundi(ahead_vel.length()*10)\n	if dir.length_squared()>0.01:row[2]=roundi(Round.bearing(dir)*100)")
s=s.replace("CHK2","CHK3").replace("chk2","chk3").replace('"v":2','"v":3').replace('msg.get("v",0)!=2','msg.get("v",0)!=3')
save(p,s)
# ---- Sounds are prepared once at start instead of being calculated mid-step
p="game/main.gd";s=load(p)
i=s.index("func sfx(kind");j=s.index("func _notification(",i);old=s[i:j]
body=old[old.index("	var sample="):old.index("	var output=")]
body=body.replace("*volume\n","\n")
s=s[:i]+'''func prepare_sounds():
	for kind in ["click","bag","hit","cheer","step","whistle","clink","call"]:
		for side in ([0.0] if kind in ["click","bag","hit","cheer"] else [-0.7,-0.35,0.0,0.35,0.7]):
			sounds[kind+str(side)]=make_sound(kind,side)

func make_sound(kind,pan):
'''+body+'''	return sample

func sfx(kind,pan=0.0,volume=1.0):
	if not sound_on:return
	var key=kind+str(clampf(roundf(pan/0.35),-2,2)*0.35+0.0)
	if not sounds.has(key):key=kind+"0.0"
	var output=sound_pool.pop_front()
	output.stream=sounds[key]
	output.volume_db=linear_to_db(maxf(0.01,volume))
	output.play()
	sound_pool.append(output)

'''+s[j:]
s=sub(s,'	ui.show_page("home")\n	art.menu_view(0)','	prepare_sounds()\n	ui.show_page("home")\n	art.menu_view(0)')
s=sub(s,"var sound_pool=[]","var sound_pool=[]\nvar sounds={}")
save(p,s)
# ---- Camera and animation
p="game/art.gd";s=load(p)
a="	for k in [0,2]:\n		if absf(behind[k])>0.01:";i=s.index(a);j=s.index("	# Move into a close view as",i)
s=s[:i]+'''	var here=Vector2(me.x,me.z)
	var clear=camera_room(here,yaw,dist)
	# Feel for walls slightly to each side, so the camera eases in before it has to.
	var soon=minf(camera_room(here,yaw-0.38,dist),camera_room(here,yaw+0.38,dist))
	var want=minf(clear,lerpf(dist,soon,0.45))
	cam_len=lerpf(cam_len,want,1.0-exp(-dt*(11.0 if want<cam_len else 2.6)))
	dist=maxf(0.15,cam_len)
'''+s[j:]
s=sub(s,"actors[follow].root.visible=dist>1.97 and","actors[follow].root.visible=dist>1.35 and")
s=sub(s,"func play_view(state,dt,yaw,pitch,follow):",'''# Free distance behind a point before a wall, shop or stand gets in the way.
func camera_room(from,angle,most):
	var ray=Vector2(sin(angle),cos(angle))
	var room=most
	for k in 2:
		if absf(ray[k])>0.01:room=minf(room,(12.02-from[k]*signf(ray[k]))/absf(ray[k]))
	for i in 6:
		var p=Round.STALLS[i]
		var half=Vector2(0.85,2.75) if absf(p.x)>11 else Vector2(2.75,0.85)
		room=minf(room,ray_box(from,ray,Rect2(p-half,half*2)))
	for r in Round.COVERS:room=minf(room,ray_box(from,ray,r.grow(0.16)))
	return maxf(0.3,room-0.12)

func ray_box(o,d,r):
	var near=0.0
	var far=INF
	for k in 2:
		if absf(d[k])<0.0001:
			if o[k]<r.position[k] or o[k]>r.end[k]:return INF
			continue
		var a=(r.position[k]-o[k])/d[k]
		var b=(r.end[k]-o[k])/d[k]
		near=maxf(near,minf(a,b))
		far=minf(far,maxf(a,b))
	return near if near<=far else INF

func play_view(state,dt,yaw,pitch,follow):''')
s=sub(s,"	model.cycle+=dt*speed*3.3\n	var amount=minf(1,speed)\n","	model.pace=lerpf(model.pace,speed,1.0-exp(-dt*14))\n	speed=model.pace\n	model.cycle+=dt*speed*3.3\n	var amount=smoothstep(0.0,1.5,speed)\n")
s=sub(s,'"cycle":0.0,"sit":0.0}','"cycle":randf()*TAU,"sit":0.0,"pace":0.0}')
s=sub(s,"lerpf(model.body.rotation.x,0.05*amount,","lerpf(model.body.rotation.x,0.035*amount+0.09*smoothstep(3.4,5.0,speed),")
# ---- Map: two streets through the city, one landmark, six shops you can tell apart
s=sub(s,"	minaret(root,Vector3(7.8,0,-17.0))\n	minaret(root,Vector3(-18,0,6.4))\n","	minaret(root,Vector3(0,0,-18.4))\n")
s=sub(s,"		for j in range(-3,4):\n			surf=0.9\n","		for j in range(-3,4):\n			if k%2==0 and absi(j)<=1:continue\n			surf=0.9\n")
s=sub(s,"	plane.size=Vector2(43,43)","	plane.size=Vector2(90,90)")
s=sub(s,'''		var b=make_node(r,Vector3(x,0,-13.25))
''','''		var b=make_node(r,Vector3(x,0,-13.25))
		if k%2==0 and i in [1,3]:
			gateway(b,c,i+k)
			continue
''')
s=s.replace("for x in [-3.8,3.8]:","for x in [-3.15,3.15]:")
s=sub(s,"func street(r,k):",'''# An open bab with a lane running on into the medina.
func gateway(b,c,n):
	var gate=PackedVector2Array([Vector2(-2.7,0),Vector2(-2.7,7.0),Vector2(2.7,7.0),Vector2(2.7,0),Vector2(1.5,0)])
	for i in 25:
		var a=-0.5+(PI+1.0)*i/24.0
		gate.append(Vector2(cos(a)*1.72,3.15+sin(a)*1.72))
	gate.append(Vector2(-1.5,0))
	surf=0.9
	part(b,plate("gate",gate),c,Vector3(0,0,-0.55),Vector3(1,1,1.3))
	box(b,"d8a478",0,7.05,-0.5,5.6,0.24,1.6)
	for j in 7:
		box(b,c,j*0.8-2.4,7.4,-0.1,0.5,0.46,0.34)
		box(b,c,j*0.8-2.4,7.74,-0.1,0.26,0.24,0.34)
	surf=0.4
	box(b,"1d6b6b",0,5.75,0.12,5.0,0.8,0.05)
	surf=0.8
	for i in 25:
		var a=-0.5+(PI+1.0)*i/24.0
		box(b,"ecd3a4" if i%2 else "1f6a68",cos(a)*1.93,3.15+sin(a)*1.93,0.14,0.42,0.25,0.12,Vector3(0,0,a))
	for s in [-1,1]:
		box(b,"dcbb8c",s*1.95,1.15,0.13,0.42,2.3,0.12)
		lantern(b,Vector3(s*2.35,3.3,0.42),1.35)
		for j in 5:
			var h=4.7+1.5*fmod(j*0.618+n*0.37,1.0)
			surf=0.9
			box(b,["c9775a","bd6549","d18d68","c46f50","d59a74"][(j+n)%5],s*3.1,h/2,-4.9-j*3.6,2.4,h,3.6)
			surf=0.7
			var door=arch(b,["245c4c","2a5479","6d3526"][(j+n)%3],s*1.88,0.0,-4.7-j*3.6,1.25,2.3,0.1,0.7)
			door.rotation.y=-s*PI/2
			lantern(b,Vector3(s*1.55,2.75,-3.5-j*3.6),1.0)
	for j in 6:
		surf=0.6
		box(b,["b3402f","e0b257","22605f","ddc49a","8c2d4a","c8752f"][(j+n)%6],0,4.35+0.12*(j%2),-3.6-j*2.7,3.9,0.03,1.45,Vector3(0.05,0,0.07 if j%2 else -0.06))
	# The guards have closed the souk: nobody leaves until the round ends.
	for s in [-1,1]:
		surf=0.7
		for z in [-0.18,0.18]:beam(b,"5d3420",Vector3(s*1.15,0,0.75+z),Vector3(s*1.15,1.05,0.75),0.035)
	surf=0.0
	for y in [0.55,0.92]:
		for j in 9:box(b,"b8322c" if j%2 else "f1e3c6",(j-4)*0.3,y,0.79,0.3,0.19,0.05)
	for j in 2:
		var walker=character((n+j*3)%6)
		walker.root.position=b.global_position if b.is_inside_tree() else Vector3.ZERO
		passers.append({"model":walker,"x":b.position.x*(1 if n<4 and b.get_parent().rotation.y<1 else -1)+(0.62 if j else -0.62),"side":-1.0 if b.get_parent().rotation.y<1 else 1.0,"at":fmod(n*0.31+j*0.5,1.0),"back":j==1})

# A giant sign above every shop, readable from across the square.
func emblem(t,idx):
	var o=make_node(t,Vector3(0,4.95,0.55))
	surf=0.3
	for s in [-1,1]:beam(t,"8a5a22",Vector3(s*0.7,3.9,0.7),Vector3(s*0.7,4.45,0.6),0.04)
	surf=0.7
	box(t,"5a322a",0,4.45,0.6,2.0,0.1,0.7)
	surf=0.0
	match idx:
		0:
			surf=0.5
			for j in 9:
				var a=(j-4)*0.33
				ball(o,["4f9a35","74b83c","3b7f3a"][j%3],sin(a)*0.62,0.15+cos(a)*0.55,0.1*(j%3)-0.1,0.42,0.95,0.14,Vector3(0,0,-a))
			surf=0.0
			cyl(o,"d9b26a",0,-0.22,0,0.2,0.34,0.8)
		1:
			surf=0.3
			ball(o,"c9ced2",0,0.12,0,1.15,0.95,1.0)
			cyl(o,"c9ced2",0,-0.38,0,0.36,0.14,0.8)
			cyl(o,"c9ced2",0,0.66,0,0.34,0.34,0.15)
			ball(o,GOLD,0,0.9,0,0.16,0.16,0.16)
			beam(o,"c9ced2",Vector3(0.45,0.0,0),Vector3(1.05,0.62,0),0.13,0.5)
			for j in 7:
				var a=-1.1+j*0.36
				var b=a+0.36
				beam(o,"c9ced2",Vector3(-0.5-cos(a)*0.42,0.18+sin(a)*0.45,0),Vector3(-0.5-cos(b)*0.42,0.18+sin(b)*0.45,0),0.055)
		2:
			surf=1.0
			cyl(o,"fbf6ea",0,0.42,0,0.5,1.7,0.22,28)
			ball(o,"fbf6ea",0,1.27,0,0.23,0.23,0.23)
			cyl(o,"3f5fa8",0,-0.1,0,0.52,0.68,0.84,28)
		3:
			surf=1.0
			cyl(o,"f3ead8",0,0.12,0,0.42,0.85,1.4,28)
			cyl(o,"3a1f12",0,0.55,0,0.54,0.02,1.0,28)
			cyl(o,"f3ead8",0,-0.36,0,0.85,0.08,1.12,28)
			for j in 8:
				var a=-1.35+j*0.38
				beam(o,"f3ead8",Vector3(0.5+cos(a)*0.32,0.14+sin(a)*0.3,0),Vector3(0.5+cos(a+0.38)*0.32,0.14+sin(a+0.38)*0.3,0),0.055)
		4:
			surf=0.8
			for j in 5:box(o,"eab75c" if j%2 else "d6943a",0,-0.25+j*0.2,0,1.35,0.16,1.05,Vector3(0.12,j*0.3,0))
			ball(o,"fff0b8",0,0.72,0,0.42,0.2,0.36)
		5:
			surf=0.8
			for j in 3:
				cyl(o,["d98a1c","b0341f","8c8a2c"][j],(j-1)*0.68,0.28 if j!=1 else 0.45,0.1 if j!=1 else -0.1,0.42 if j!=1 else 0.52,1.05 if j!=1 else 1.4,0.02,28)
	surf=0.0

func street(r,k):''')
s=sub(s,"func garland(r,z):","func garland(r,z):")
s=sub(s,'''	for i in 5:
		var x=(i-2)*0.89
		cyl(t,"ae6c37"''','''	emblem(t,idx)
	for i in 5:
		var x=(i-2)*0.89
		cyl(t,"ae6c37"''')
s=sub(s,"var people={}\n","var people={}\nvar passers=[]\n")
s=sub(s,"	for i in drops.size():\n","	# Townsfolk passing along the lanes beyond the gates\n	for w in passers:\n		w.at=fmod(w.at+dt*0.075,1.0)\n		var z=lerpf(16.2,31.0,w.at if not w.back else 1.0-w.at)*w.side\n		w.model.root.position=Vector3(w.x,0,z)\n		w.model.root.rotation.y=0.0 if (w.side>0)!=w.back else PI\n		animate(w.model,dt,1.12,0,w.x)\n	for i in drops.size():\n")
# Shop goods: colour per shop, shared by awning, floor path and marker
s=sub(s,'STALL_COLORS=["1f6f58","285f8c","a83a30","5e3340","b0602a","6a3154"]','STALL_COLORS=["2f8a4a","2a6fb0","c23a34","6b4030","dd8a22","8a3f8f"]')
save(p,s)
p="game/floor.gdshader";s=load(p)
s=sub(s,"void vertex()",'''// One coloured trail per shop, from the fountain to its counter
const vec4 TRAIL[14]={vec4(-3.2,-0.93,-10.3,-3.5),vec4(-10.3,-3.5,-10.3,-3.5),vec4(0.5,-3.3,1.95,-5.9),vec4(1.95,-5.9,1.95,-8.9),vec4(1.95,-8.9,0.4,-10.4),vec4(3.2,0.93,10.3,3.5),vec4(10.3,3.5,10.3,3.5),vec4(-0.5,3.3,-1.95,5.9),vec4(-1.95,5.9,-1.95,8.9),vec4(-1.95,8.9,-0.4,10.4),vec4(-3.0,1.35,-6.6,2.35),vec4(-6.6,2.35,-10.3,6.0),vec4(3.0,-1.35,6.6,-2.35),vec4(6.6,-2.35,10.3,-6.0)};
const int SHOP[14]={0,0,1,1,1,2,2,3,3,3,4,4,5,5};
const vec3 PAINT[6]={vec3(0.045,0.30,0.075),vec3(0.03,0.16,0.44),vec3(0.52,0.05,0.035),vec3(0.13,0.055,0.03),vec3(0.70,0.27,0.02),vec3(0.27,0.05,0.30)};
void vertex()''')
s=sub(s,"	c*=0.74+0.5*big;",'''	if(ring<0.5){
		float best=9.0;int shop=0;float along=0.0;
		for(int i=0;i<14;i++){
			vec2 a=TRAIL[i].xy;vec2 ba=TRAIL[i].zw-a;
			float h=clamp(dot(p-a,ba)/max(dot(ba,ba),0.0001),0.0,1.0);
			float d=length(p-a-ba*h);
			if(d<best){best=d;shop=SHOP[i];along=h*length(ba);}
		}
		float edge=smoothstep(0.30+px,0.30,best);
		float band=smoothstep(0.215,0.215+px,best);
		float joint=smoothstep(0.018+px,0.0,abs(fract(along/0.42)-0.5)*0.42-0.0);
		vec3 tile=PAINT[shop]*(0.72+0.5*h2(vec2(floor(along/0.42+0.5),float(shop))));
		vec3 t=mix(mix(tile,vec3(0.30,0.23,0.16),joint*0.6),vec3(0.74,0.63,0.45),band);
		c=mix(c,t,edge);rough=mix(rough,0.35,edge*(1.0-band));bump=mix(bump,0.0,edge);
	}
	c*=0.74+0.5*big;''')
s=sub(s,"c*=mix(0.72,1.0,1.0-smoothstep(10.6,13.0,sq));","c*=mix(0.78,1.0,1.0-smoothstep(10.6,13.0,sq));")
save(p,s)
p="game/ui.gd";s=load(p)
s=s.replace("CHK2","CHK3").replace("chk2","chk3").replace("v0.2","v0.4")
s=sub(s,'		if job>=0:label_at(Round.STALLS[job],names[job],Gold,3.97)','		if job>=0:label_at(Round.STALLS[job],names[job],SHOP_COLORS[job],6.4)')
s=sub(s,'names[int(st.alt)],Mint,3.97,1)','names[int(st.alt)],SHOP_COLORS[int(st.alt)],6.4,1)')
s=sub(s,"func label_at(",'const SHOP_COLORS=[Color("6fd07a"),Color("72b6f5"),Color("ff8078"),Color("d9a27c"),Color("ffb649"),Color("dc92e0")]\nfunc label_at(')
s=sub(s,'	if prompt and not st.ready:','''	if prompt=="" and hide and job>=0:
		prompt=(t("Follow the %s path to %s","Tbe3 tri9 %s l %s"))%[[t("green","khedra"),t("blue","zer9a"),t("red","7emra"),t("brown","9ehwiya"),t("orange","limouniya"),t("purple","mouve")][job],names[job]]
		color=SHOP_COLORS[job]
	if prompt and not st.ready:''')
save(p,s)
