def load(p): return open(p,encoding="utf8").read()
def save(p,s): open(p,"w",encoding="utf8",newline="\n").write(s)
def sub(s,a,b):
    assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
p="game/person.gdshader";s=load(p)
i=s.index("instance uniform float stride");j=s.index("void fragment(){")
s=s[:i]+'''instance uniform float limb = 0.0;   // 0 head, 1 torso and robe, 2 leg, 3 arm
instance uniform vec4 joint = vec4(0.0); // torso: hip L, hip R, knee L, knee R   leg: knee, ankle   arm: elbow
instance uniform vec3 spine = vec3(0.0);
instance uniform float sit = 0.0;
instance uniform float fade = 1.0;
varying vec3 at;
varying float kind;
void hinge(inout vec3 v,inout vec3 n,float y,float a){
	float c=cos(a);float s=sin(a);
	v.y-=y;
	v=vec3(v.x,v.y*c-v.z*s,v.y*s+v.z*c);
	v.y+=y;
	n=vec3(n.x,n.y*c-n.z*s,n.y*s+n.z*c);
}
// How far in front of the hip a leg is, at some depth below it
float leg_at(float d,float hip,float knee){
	return d<0.42?tan(hip)*d:sin(hip)*0.42+tan(clamp(hip-knee,-1.25,1.25))*(d-0.42*cos(hip));
}
void vertex(){
	at=VERTEX;
	kind=COLOR.a;
	vec3 v=VERTEX;
	vec3 n=NORMAL;
	if(limb>2.5){
		hinge(v,n,-0.28,-joint.x*smoothstep(-0.19,-0.37,at.y));
	}else if(limb>0.5){
		if(sit>0.5){
			float d=max(-v.y,0.0);
			float thigh=min(d,0.42);
			float on=step(0.001,d);
			if(v.y<0.0)v=vec3(v.x,-(d-thigh)-thigh*0.1+v.z*0.55*on*(1.0-smoothstep(0.42,0.6,d)),v.z*0.6+thigh);
			n=normalize(mix(n,vec3(n.x,n.z,-n.y),step(0.01,d)*(1.0-smoothstep(0.38,0.46,d))));
		}else if(limb>1.5){
			hinge(v,n,-0.79,joint.y*smoothstep(-0.73,-0.80,at.y));
			hinge(v,n,-0.42,joint.x*smoothstep(-0.33,-0.51,at.y));
		}else if(v.y<0.0){
			// Cloth is carried by the legs moving inside it
			float d=-v.y;
			float right=smoothstep(-0.13,0.13,v.x);
			float z=mix(leg_at(d,joint.x,joint.z),leg_at(d,joint.y,joint.w),right);
			float loose=smoothstep(0.0,0.3,d);
			float push=smoothstep(0.0,0.12,v.z)*max(0.0,z+0.115-v.z)+smoothstep(0.0,0.12,-v.z)*min(0.0,z-0.115-v.z);
			v.z+=push*loose+z*0.22*loose;
			v.x*=1.0-min(abs(push),0.3)*0.25*loose;
			n=normalize(n+vec3(0.0,-push*0.7*loose*sign(n.z),0.0));
		}
		if(limb<1.5){
			float w=smoothstep(-0.08,0.36,at.y);
			vec3 a=spine*w;
			hinge(v,n,0.0,a.x);
			float c=cos(a.y);float s=sin(a.y);
			v=vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);
			n=vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c);
			c=cos(a.z);s=sin(a.z);
			v=vec3(v.x*c-v.y*s,v.x*s+v.y*c,v.z);
		}
	}
	VERTEX=v;
	NORMAL=n;
}
'''+s[j:]
s=sub(s,"	vec3 c=COLOR.rgb;\n","	if(fade<0.99){\n		// Fine see-through pattern, only for someone right against the camera\n		float grain=fract(52.9829189*fract(dot(floor(FRAGCOORD.xy),vec2(0.06711056,0.00583715))));\n		if(grain>fade)discard;\n	}\n	vec3 c=COLOR.rgb;\n")
save(p,s)

p="game/art.gd";s=load(p)
s=sub(s,'func figure(parent,mesh_name,pos,below):','func figure(parent,mesh_name,pos,limb):')
s=sub(s,'o.set_instance_shader_parameter("below",below)','o.set_instance_shader_parameter("limb",limb)')
i=s.index("	var body=figure(root,id+");j=s.index("	var glass=make_node(arms[1]",i);t=s[i:j]
t=sub(t,'	var head=figure(body,id+"head"','	var chest=make_node(body)\n	var head=figure(chest,id+"head"')
t=sub(t,'figure(body,id+"arm"+str(i),Vector3(side*wide,0.475,0),0.0))','figure(chest,id+"arm"+str(i),Vector3(side*wide,0.475,0),3.0))\n		fore.append(make_node(arms[i],Vector3(0,-0.28,0)))')
t=sub(t,'Vector3(side*0.088,0.86,0),1.0)','Vector3(side*0.088,0.86,0),2.0)')
t=sub(t,"	var feet=[]\n","	var feet=[]\n	var fore=[]\n")
t=sub(t,"make_node(arms[0],Vector3(0,-0.68,0.0))","make_node(fore[0],Vector3(0,-0.40,0.0))")
s=s[:i]+t+s[j:]
s=sub(s,"make_node(arms[1],Vector3(0,-0.66,0.05))","make_node(fore[1],Vector3(0,-0.38,0.05))")
s=sub(s,'"cycle":randf()*TAU,"sit":0.0,"pace":0.0}','"cycle":randf()*TAU,"pace":0.0,"chest":chest,"fore":fore,"push":0.0,"bank":0.0,"facing":INF,"stepped":false,"blocked":false,"settle":randf()*TAU,"sh":[Vector2.ZERO,Vector2.ZERO],"el":[0.2,0.2]}')
i=s.index("func animate(model");j=s.index("func update_fx(",i)
s=s[:i]+'''func bend_arm(model,i,elbow):
	model.el[i]=elbow
	model.fore[i].rotation.x=-elbow
	model.arms[i].set_instance_shader_parameter("joint",Vector4(elbow,0,0,0))

# Hip swing over one full stride. The planted foot travels back at an even
# speed, so it stays put on the ground instead of skating.
func swing(phase):
	return asin(0.94*sin(phase))/1.2226

func animate(model,dt,speed,pose,phase,lean=0,bag=false):
	var before=model.pace
	model.pace=lerpf(model.pace,speed,1.0-exp(-dt*13))
	var v=model.pace
	var walk=smoothstep(0.05,1.3,v)
	var run=smoothstep(3.0,4.7,v)
	var sitting=pose==6
	if sitting:walk=0.0
	# Step length grows with speed, and the rhythm follows from it
	var stride=lerpf(lerpf(0.42,0.86,smoothstep(0.2,2.6,v)),1.62,run)
	var old_beat=floori(model.cycle/PI)
	model.cycle+=dt*v*PI/stride
	model.stepped=floori(model.cycle/PI)!=old_beat and walk>0.3
	model.settle+=dt
	model.push=lerpf(model.push,clampf((v-before)/maxf(dt,0.004)*0.022,-0.16,0.2),1.0-exp(-dt*9))
	var turn=model.root.rotation.y
	if model.facing==INF:model.facing=turn
	var rate=clampf(angle_difference(model.facing,turn)/maxf(dt,0.004),-5,5)
	model.facing=turn
	model.bank=lerpf(model.bank,-rate*0.028*walk*(1.0+run),1.0-exp(-dt*7))
	var idle=1.0-walk
	var rest=sin(model.settle*0.55+phase)      # shifting weight from leg to leg
	var breath=sin(model.settle*1.9+phase)
	var reach=asin(clampf(minf(stride,1.0)/1.72,0,0.7))+0.12*run
	var hips=[0.0,0.0]
	var knees=[0.0,0.0]
	var tall=0.0
	for i in 2:
		var side=2*i-1
		var p=model.cycle+(0.0 if i==1 else PI)
		var hip=(swing(p)*reach+0.05+0.12*run)*walk
		# The knee folds as the foot leaves the ground, straightens to land,
		# then gives slightly as it takes the weight.
		var fold=pow(maxf(0.0,cos(p+0.42)),1.4)*lerpf(0.95,1.75,run)
		var give=pow(maxf(0.0,sin(p-0.45)),4.0)*lerpf(0.16,0.42,run)
		var knee=(fold+give+0.05)*walk
		var relaxed=maxf(0.0,rest*side)
		hip+=idle*(0.03+0.13*relaxed)
		knee+=idle*(0.05+0.27*relaxed)
		# Heel first, flat, then up on the toes
		var foot=(0.62*pow(maxf(0.0,-sin(p+0.1)),3.0)-0.30*pow(maxf(0.0,sin(p)),3.0)*(1.0-run))*walk
		hips[i]=hip
		knees[i]=knee
		var leg=model.feet[i]
		leg.rotation.x=0.0 if sitting else -hip
		leg.rotation.z=side*0.035*idle
		leg.set_instance_shader_parameter("joint",Vector4(knee,foot+hip-knee,0,0))
		leg.set_instance_shader_parameter("sit",1.0 if sitting else 0.0)
		tall=maxf(tall,0.42*cos(hip)+0.44*cos(hip-knee))
	var jumping=pose==2 and v<1.0
	var hop=maxf(0,sin(time*8.5+phase))*0.13 if jumping else 0.0
	var air=pow(absf(cos(model.cycle)),2.0)*0.075*run
	# Hips ride at whatever height keeps the planted foot on the floor
	var height=0.86-(0.86-tall)+hop+air
	if sitting:height=0.49
	var beat=sin(model.cycle)*walk
	var over=cos(model.cycle)*walk      # which leg carries the weight
	var shift=-over*0.028*(1.0-run)+rest*0.03*idle*float(not sitting)
	model.body.position=Vector3(shift-lean*0.17,height+0.01,0)
	model.body.rotation=Vector3(0,beat*0.11,-over*0.035+rest*0.03*idle+lean*0.2)
	for i in 2:model.feet[i].position=Vector3((2*i-1)*0.088+shift-lean*0.05,height,beat*0.02*(1-2*i))
	# Shoulders turn against the hips; the back leans into effort
	var back=Vector3(0.035*walk+0.17*run+model.push+0.012*breath,-beat*lerpf(0.21,0.34,run),over*0.03+model.bank-rest*0.035*idle)
	if pose==1:back.x+=0.16
	if sitting:back=Vector3(0.05+0.012*breath,sin(model.settle*0.4+phase)*0.12,0)
	if pose==5:back.y+=sin(model.settle*1.1+phase)*0.13
	model.chest.rotation=back
	model.chest.scale=Vector3(1,1,1)
	model.body.set_instance_shader_parameter("spine",back)
	model.body.set_instance_shader_parameter("joint",Vector4(hips[0],hips[1],knees[0],knees[1]))
	model.body.set_instance_shader_parameter("sit",1.0 if sitting else 0.0)
	# Eyes stay level and ahead while the body works underneath
	var glance=(sin(model.settle*0.7+phase)+0.6*sin(model.settle*0.31+phase*2.0))*0.27*idle
	model.head.rotation=Vector3(-back.x*0.8+0.03*sin(model.cycle*2.0)*walk+0.02*breath*idle,-back.y-model.body.rotation.y+glance+clampf(rate*0.05,-0.25,0.25),-back.z*0.8-model.body.rotation.z*0.6)
	model.cup.visible=pose in [4,6]
	model.seat.visible=sitting
	model.bag.visible=bag
	for i in 2:
		var side=2*i-1
		var s=-swing(model.cycle+(0.0 if i==1 else PI)-0.15)*walk
		# Arms hang and trail the opposite leg, elbows folding on the way forward
		var shoulder=Vector2(-s*lerpf(0.42,0.72,run)+0.06*idle-0.02+0.12*run,side*(0.1+0.03*breath*idle+0.05*run))
		var elbow=0.2+0.05*breath*idle+walk*(0.13+0.22*maxf(0.0,s))+run*(1.15+0.3*s)
		var quick=22.0
		if i==0 and bag:
			shoulder=Vector2(shoulder.x*0.3,-0.14)
			elbow=0.1
		match pose:
			1:
				quick=11.0
				shoulder=Vector2(-0.95+sin(time*3.3+phase)*0.16,side*0.06) if i==1 else Vector2(-0.55,side*0.16)
				elbow=0.55+sin(time*3.3+phase)*0.3 if i==1 else 0.75
			2:
				quick=13.0
				var pump=sin(time*8.5+phase+i*0.7)
				shoulder=Vector2(-0.35,side*(2.45+0.2*pump))
				elbow=0.45+0.35*pump
			7:
				quick=13.0
				shoulder=Vector2(-0.15,side*2.35)
				elbow=0.35
			4,6:
				quick=8.0
				if i==1:
					var sip=smoothstep(0.35,0.95,sin(model.settle*0.9+phase))
					shoulder=Vector2(-0.45-0.5*sip,0.04-0.1*sip)
					elbow=1.25+0.85*sip
				elif sitting:
					shoulder=Vector2(-0.5,-0.08)
					elbow=0.75
			5:
				quick=9.0
				var talk=sin(model.settle*(2.3+0.5*i)+phase+i*1.7)
				shoulder=Vector2(-0.32-0.2*talk,side*(0.16+0.08*talk))
				elbow=1.15+0.45*talk if i==1 or sin(model.settle*0.6+phase)>0.0 else 0.35
		var ease=1.0-exp(-dt*quick)
		model.sh[i]=model.sh[i].lerp(shoulder,ease)
		var arm=model.arms[i]
		arm.rotation=Vector3(model.sh[i].x,0,model.sh[i].y)
		bend_arm(model,i,lerpf(model.el[i],elbow,ease))
	model.bag.rotation=Vector3(-model.arms[0].rotation.x+model.el[0]-back.x,0,-model.arms[0].rotation.z)
	model.cup.rotation.x=(-model.arms[1].rotation.x+model.el[1])*(0.88 if model.el[1]<1.6 else 0.7)

'''+s[j:]
# Menu greeters
s=sub(s,"	patrol.arms[0].rotation.x=-1.65\n	patrol.arms[0].rotation.z=0.41\n","	patrol.arms[0].rotation=Vector3(-0.55,0,-0.1)\n	bend_arm(patrol,0,1.75)\n")
s=sub(s,"	main_model.arms[1].rotation.x=-0.35\n	main_model.arms[1].rotation.z=2.09+0.22*sin(time*4)\n	main_model.arms[0].rotation.x=-0.28\n","	main_model.arms[1].rotation=Vector3(-0.35,0,2.0+0.1*sin(time*5))\n	bend_arm(main_model,1,0.55+0.3*sin(time*5))\n")
# Nobody vanishes any more: they only turn see-through against the lens
a="	for i in actors.size():\n		if i!=follow and actors[i].root.position.distance_to(me)<0.61:actors[i].root.visible=false\n"
s=sub(s,a,"")
s=sub(s,"		actors[follow].root.visible=false\n		return\n	var aim=","		actors[follow].root.visible=false\n		see_through(follow,behind,me)\n		return\n	var aim=")
i=s.index("	actors[follow].root.visible=dist>1.35");j=s.index("func pick(",i)
s=s[:i]+'''	see_through(follow,behind,me)

func see_through(follow,behind,me):
	for i in actors.size():
		var a=actors[i]
		var rel=a.root.position-me
		var ahead=-rel.dot(behind)
		var aside=absf(rel.cross(behind).y)
		# Standing between the camera and you, so not something you can point at
		a.blocked=i!=follow and ahead<-0.3 and aside<1.13
		var gap=Vector2(a.root.position.x-cam.position.x,a.root.position.z-cam.position.z).length()
		var over=maxf(0.0,cam.position.y-2.0)
		gap=sqrt(gap*gap+over*over)
		var solid=smoothstep(0.35,1.0,gap)
		if a.blocked and aside<0.55:solid=minf(solid,0.4)
		a.shown=lerpf(a.get("shown",1.0),solid,0.2)
		for part_node in [a.body,a.head,a.arms[0],a.arms[1],a.feet[0],a.feet[1]]:part_node.set_instance_shader_parameter("fade",a.shown)

'''+s[j:]
s=sub(s,"if i==follow or not a.visible or","if i==follow or not a.visible or actors[i].blocked or")
save(p,s)
# Footstep sounds land with the feet
p="game/main.gd";s=load(p)
i=s.index("	if pos[3]>3:\n		foot_clock-=dt");j=s.index("	last_clock=st.clock",i)
s=s[:i]+'	if art.actors[follow].stepped:sfx("step",0,0.34 if pos[3]>40 else 0.22)\n'+s[j:]
save(p,s)
p="game/ui.gd";s=load(p).replace("v0.4","v0.5");save(p,s)
