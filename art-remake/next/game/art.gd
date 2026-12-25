extends Node3D
const Round=preload("res://match.gd")
const Actor=preload("res://actor_anim.gd")
const Display=preload("res://Lilita.ttf")
const Stops=preload("res://stops.gd")
const CampusMap=preload("res://campus_map.glb")
const GOLD="ffc353"
const HANDHELD_LIMIT=0.56
const SHOULDER_DISTANCE=2.85
const SHOULDER_OFFSET=0.52
const SHOULDER_FOV=62.0
var meshes={}
var mats={}
var actors=[]
var main_model
var cam=Camera3D.new()
var still=Node3D.new()
var light=DirectionalLight3D.new()
var time=0.0
var first_person=false
var rig
var cull=true       # tests turn this off to pose what the camera cannot see
var hands
var weapon
var fists=[]
var sparks=[]
var kick=0.0
var sprint_carry=0.0
var last_shot=0
var dip=0.0

func make_node(parent,pos=Vector3.ZERO,rot=Vector3.ZERO):
	var o=Node3D.new()
	parent.add_child(o)
	o.position=pos
	o.rotation=rot
	return o

func mat(color):
	if not mats.has(color):
		var m=StandardMaterial3D.new()
		m.albedo_color=Color(color)
		m.roughness=0.85
		mats[color]=m
	return mats[color]

func part(parent,shape,c,p,s,rot=Vector3.ZERO):
	var o=MeshInstance3D.new()
	o.mesh=shape
	o.material_override=mat(c)
	parent.add_child(o)
	o.position=p
	o.scale=s
	o.rotation=rot
	return o

func box(parent,c,x,y,z,w,h,d,rot=Vector3.ZERO):
	if not meshes.has("box"):meshes.box=BoxMesh.new()
	return part(parent,meshes.box,c,Vector3(x,y,z),Vector3(w,h,d),rot)

func sphere(n):
	var k="ball"+str(n)
	if not meshes.has(k):
		var s=SphereMesh.new()
		s.radial_segments=n
		s.rings=n/2
		meshes[k]=s
	return meshes[k]

# Round where the outline is big enough to show facets
func ball(parent,c,x,y,z,w,h,d,rot=Vector3.ZERO,smooth=false):
	var wide=w+h+d-maxf(w,maxf(h,d))-minf(w,minf(h,d))
	return part(parent,sphere(18 if smooth or wide>=0.4 else 10),c,Vector3(x,y,z),Vector3(w,h,d),rot)

func cyl(parent,c,x,y,z,r,h,taper=1.0,n=20):
	var k=str(n)+"/"+str(taper)
	if not meshes.has(k):
		var shape=CylinderMesh.new()
		shape.radial_segments=n
		shape.rings=0
		shape.bottom_radius=1
		shape.top_radius=taper
		shape.height=1
		meshes[k]=shape
	return part(parent,meshes[k],c,Vector3(x,y,z),Vector3(r,h,r))

func beam(parent,c,a,b,r,taper=1.0,n=8):
	var mid=(a+b)*0.5
	var o=cyl(parent,c,mid.x,mid.y,mid.z,r,a.distance_to(b),taper,n)
	o.quaternion=Quaternion(Vector3.UP,a.direction_to(b))
	return o

var sign_text=[]
var loot={}
var item_handlers={}
var taken_ids=[]
var taken_items={}
var drop_values={}
var item_drops={}
var falling_loot={}
var pocket_drops={}

func build_stands():
	var stands=make_node(still)
	for i in Round.STALLS.size():
		var pos=Round.item_position(i)
		var turn=PI/2 if i<3 else -PI/2
		var tint=Stops.COLORS[i].to_html(false)
		var base=pos-Vector2(sin(turn)*0.14,0)
		var stand=make_node(stands,Vector3(base.x,Round.floor_height(base),base.y),Vector3(0,turn,0))
		for x in [-0.57,0.57]:
			for z in [-0.23,0.23]:box(stand,"79472d",x,0.46,z,0.085,0.92,0.085)
		box(stand,"ad6a36",0,0.91,0,1.36,0.13,0.68)
		box(stand,"ce925d",0,0.99,0,1.43,0.055,0.73)
		box(stand,"224447",0,0.54,0.23,1.18,0.61,0.07)
		for x in range(-3,4):box(stand,tint,x*0.16,0.79,0.276,0.071,0.062,0.013,Vector3(0,0,PI/4))
		for x in [-0.61,0.61]:box(stand,"79472d",x,1.43,-0.27,0.054,0.94,0.055)
		box(stand,tint,0,1.92,-0.21,1.48,0.06,0.82,Vector3(-0.14,0,0))
		for x in [-0.51,0.0,0.51]:box(stand,"fff2d6",x,1.922,-0.21,0.13,0.063,0.835,Vector3(-0.14,0,0))
		box(stand,"224447",0,1.79,0.15,1.37,0.19,0.055)
		for side in [-1,1]:
			var label=Label3D.new()
			label.font=Display
			label.font_size=80
			label.pixel_size=0.00167
			label.outline_size=0
			label.modulate=Color("fff2d6")
			label.double_sided=false
			label.position=Vector3(0,1.79,0.15+side*0.031)
			if side<0:label.rotation.y=PI
			stand.add_child(label)
			sign_text.append(label)
		box(stand,"deb785",0,1.028,0.14,0.44,0.022,0.34)
		var item=make_node(stand,Vector3(0,1.063,0.14))
		build_stand_item(item,i,tint)
		loot[i]={"parts":[{"node":item,"offset":Transform3D.IDENTITY}],"home":item.global_transform,"size":0.3}
	set_language(false)

func register_campus_loot(campus):
	for node in campus.find_children("Loot_*","MeshInstance3D",true,false):
		var id=int(node.name.get_slice("_",1))
		if id<Round.STALLS.size():continue
		if not loot.has(id):
			var center=Round.item_center(id)
			loot[id]={"parts":[],"home":Transform3D(Basis.IDENTITY,center),"size":0.0}
		var item=loot[id]
		var bounds=node.global_transform*node.get_aabb()
		item.bounds=bounds if item.parts.is_empty() else item.bounds.merge(bounds)
		var dimensions=item.bounds.size
		item.size=maxf(dimensions.x,maxf(dimensions.y,dimensions.z))
		item.parts.append({"node":node,"offset":item.home.affine_inverse()*node.global_transform})

func build_stand_item(item,index,tint):
	match index:
		0:
			box(item,"fff2d6",0,0.038,0,0.28,0.064,0.2)
			for y in [0.004,0.072]:box(item,tint,0,y,0,0.3,0.018,0.22)
			box(item,"436d62",-0.135,0.038,0,0.035,0.071,0.22)
		1:
			cyl(item,"8fcedd",0,0.053,0,0.073,0.1,0.63)
			cyl(item,"417075",0,0.117,0,0.043,0.033,1.0)
			cyl(item,tint,0,0.145,0,0.051,0.025,1.0)
		2:
			cyl(item,tint,0,0.057,0,0.066,0.105,1.23)
			cyl(item,"663f30",0,0.112,0,0.069,0.01)
			var handle=TorusMesh.new()
			handle.outer_radius=0.042
			handle.inner_radius=0.024
			handle.rings=12
			handle.ring_segments=6
			part(item,handle,tint,Vector3(0.074,0.069,0),Vector3.ONE,Vector3(PI/2,0,0))
		3:
			cyl(item,tint,0,0.05,0,0.062,0.08)
			cyl(item,"fff2d6",0,0.05,0,0.067,0.033)
			cyl(item,"6d4f44",0,0.096,0,0.051,0.022)
		4:
			box(item,"277e76",0,0.045,0,0.26,0.078,0.2)
			box(item,tint,0,0.085,0,0.27,0.024,0.21)
			box(item,"fff2d6",0,0.102,0,0.034,0.013,0.14,Vector3(0,0.55,0))
		5:
			ball(item,"fff2d6",0,0.093,0,0.185,0.185,0.185,Vector3.ZERO,true)
			for angle in range(5):
				var offset=Vector3(sin(angle*TAU/5)*0.076,0.104,cos(angle*TAU/5)*0.076)
				ball(item,"23484a",offset.x,offset.y,offset.z,0.047,0.049,0.047)

func set_language(darija):
	for i in sign_text.size():
		var k=i/2
		sign_text[i].text=Stops.label(k,darija).to_upper()

var weather=MeshInstance3D.new()

func build_weather():
	var quad=QuadMesh.new()
	quad.size=Vector2(2,2)
	var shader=ShaderMaterial.new()
	shader.shader=preload("res://weather.gdshader")
	shader.render_priority=100
	var bounds=PackedVector4Array()
	for r in Round.ROOMS:bounds.append(Vector4(r.position.x,r.position.y,r.end.x,r.end.y))
	shader.set_shader_parameter("rooms",bounds)
	quad.material=shader
	weather.mesh=quad
	weather.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	weather.extra_cull_margin=16384
	cam.add_child(weather)

func build():
	build_weather()
	add_child(still)
	add_child(cam)
	build_hands()
	cam.current=true
	cam.fov=62
	cam.near=0.045
	cam.far=215
	var we=WorldEnvironment.new()
	add_child(we)
	var env=Environment.new()
	we.environment=env
	environment=env
	env.background_mode=Environment.BG_SKY
	var sky=Sky.new()
	var sky_mat=ShaderMaterial.new()
	sky_mat.shader=preload("res://sky.gdshader")
	sky.sky_material=sky_mat
	env.sky=sky
	sky.radiance_size=Sky.RADIANCE_SIZE_128
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("e3d5cc")
	env.ambient_light_energy=0.56
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_white=3.2
	env.tonemap_exposure=0.925
	env.ssao_enabled=not integrated()
	env.ssao_radius=0.9
	env.ssao_intensity=2.6
	env.ssao_power=1.4
	env.ssao_light_affect=0.12
	env.glow_enabled=true
	env.glow_intensity=0.32
	env.glow_bloom=0.02
	env.glow_hdr_threshold=1.15
	env.adjustment_enabled=true
	env.adjustment_saturation=1.075
	env.adjustment_contrast=1.095
	env.fog_enabled=true
	env.fog_density=0.00092
	env.fog_sky_affect=0.0
	env.fog_light_color=Color("bad8e3")
	env.fog_sun_scatter=0.12
	add_child(light)
	light.rotation_degrees=Vector3(-44,-46,0)
	light.light_color=Color("ffe1bc")
	light.light_energy=1.35
	light.light_angular_distance=0.0
	light.shadow_blur=1.3
	light.shadow_enabled=true
	light.shadow_bias=0.055
	light.directional_shadow_max_distance=49
	light.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	var campus=CampusMap.instantiate()
	still.add_child(campus)
	register_campus_loot(campus)
	preload("res://hunt_props.gd").build(self)
	build_stands()
	main_model=character(0)
	main_model.root.position=Vector3(-4.26,0.015,10.28)
	main_model.root.rotation.y=-0.43
	main_model.root.scale=Vector3.ONE*1.37
	patrol=character(6)
	patrol.root.position=Vector3(-5.92,0.015,9.72)
	patrol.root.rotation.y=0.18
	patrol.root.scale=Vector3.ONE*1.22
	menu_view(0)

func integrated():
	return RenderingServer.get_video_adapter_type()==RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU

func set_quality(level):
	environment.ssao_enabled=level==2 and not integrated()
	light.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if level==2 else DirectionalLight3D.SHADOW_ORTHOGONAL
	environment.glow_enabled=level>0
	light.shadow_enabled=level>0
	light.directional_shadow_max_distance=49 if level==2 else 26
	RenderingServer.directional_shadow_atlas_set_size(4096 if level==2 else 2048,true)
	var view=get_viewport()
	view.msaa_3d=Viewport.MSAA_2X if level==2 else Viewport.MSAA_DISABLED
	view.scaling_3d_scale=[0.67,0.85,1.0][level]

func load_people():
	person_mat=ShaderMaterial.new()
	person_mat.shader=preload("res://person.gdshader")
	rig=Actor.new()

# One skinned body on the shared skeleton, scaled to the character
func character(skin):
	if rig==null:load_people()
	var root=make_node(self)
	var body=make_node(root)
	var parts=rig.body(body,skin)
	parts[1].material_override=person_mat
	var model={"root":root,"body":body,"sk":parts[0],"mesh":parts[1],"skin":skin,"size":1.0,"gun":null,"loose":null,"bag":null,"cup":null,"seat":null,"tip":-1.0,"lost":0.0,"fall":0.0,"aim":0.0,"cycle":randf()*TAU,"pace":0.0,"push":0.0,"bank":0.0,"facing":INF,"stepped":false,"blocked":false,"gone":false,"settle":randf()*TAU}
	wear(model,skin)
	rig.setup(model)
	return model

# Changes who a body looks like; it carries on with whatever it was doing
func wear(model,skin):
	model.skin=skin
	model.size=rig.SIZES[skin]
	model.body.scale=Vector3.ONE*model.size
	rig.dress(model.mesh,skin)
	set_armed(model,skin==6)

func set_armed(model,armed):
	if armed and model.gun==null:
		model.gun=pistol(model.body)
		model.loose=pistol(model.root)
		model.loose.visible=false
	elif not armed and model.gun!=null:
		model.gun.free()
		model.loose.free()
		model.gun=null
		model.loose=null

# Props are only built for someone who turns out to need them
func bag_prop(parent):
	var bag=make_node(parent)
	cyl(bag,"a8713a",0,-0.17,0,0.12,0.24,1.32,16)
	cyl(bag,"d9a75c",0,-0.05,0,0.166,0.035,1,16)
	cyl(bag,"8c2f30",0,-0.15,0,0.145,0.045,1.05,16)
	for j in 5:ball(bag,["5f9b30","e27a2c","92bc38","c8402f","5f9b30"][j],sin(j*1.26)*0.08,-0.02,cos(j*1.26)*0.08,0.12,0.12,0.12)
	for z in [-0.09,0.09]:beam(bag,"6b4124",Vector3(0,-0.04,z*1.6),Vector3(0,0.06,0),0.012)
	return bag

func glass_prop(parent):
	var glass=make_node(parent)
	cyl(glass,"c9822a",0,0,0,0.033,0.09,1.2,14)
	cyl(glass,GOLD,0,0.05,0,0.041,0.014,1,14)
	ball(glass,"3f8d3c",0,0.06,0,0.05,0.04,0.05)
	return glass

func seat_prop(parent):
	var seat=make_node(parent)
	cyl(seat,"7a4a2b",0,0.2,-0.06,0.2,0.4,1.1,16)
	cyl(seat,"a5342c",0,0.42,-0.06,0.24,0.08,0.95,20)
	return seat

# Points along -Z with the sights up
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

# How far a falling body can stretch before it meets something
func lie_room(p,way):
	for i in range(1,10):
		var q=p+way*(i*0.2)
		if not Round.walkable(q,0.1):return i*0.2
	return 2.0

# 1 forwards, -1 backwards
func tip_way(at,yaw):
	var p=Vector2(at.x,at.z)
	var ahead=Vector2(sin(yaw),cos(yaw))
	var back=lie_room(p,-ahead)
	return 1.0 if back<1.8 and lie_room(p,ahead)>back else -1.0

# Timers, falling and props; the body itself is posed by the rig
func animate(model,dt,speed,pose,phase,lean=0,bag=false,inspection=0.0,item=Vector3.ZERO,large_item=false):
	var before=model.pace
	model.pace=lerpf(model.pace,speed,1.0-exp(-dt*13))
	if not model.posed and speed>0.15:
		model.pace=speed
		model.run=smoothstep(2.9,4.6,speed)
		model.st="move"
	var v=model.pace
	var walk=smoothstep(0.05,1.3,v)
	var sitting=pose==6
	if pose==8 and model.fall==0.0:model.tip=tip_way(model.root.position,model.root.rotation.y)
	# Shot: topple with a small bounce, backwards unless something is there. Getting up is slower.
	model.fall=move_toward(model.fall,1.0 if pose==8 else 0.0,dt*(2.7 if pose==8 else 1.5))
	var flat=model.fall*model.fall
	if pose==8:flat-=sin(clampf((model.fall-0.8)*5.0,0,1)*PI)*0.07
	model.root.rotation.x=1.46*flat*model.tip
	model.aim=maxf(0.0,model.aim-dt)
	model.lost=model.lost+dt if pose==9 else 0.0
	if model.gun!=null:
		model.gun.visible=pose!=8 and not sitting and (pose!=9 or model.lost>2.3)
		model.loose.visible=pose==9 and model.lost<=2.3
		var t=clampf(model.lost/0.42,0,1)
		var hop=sin(clampf((model.lost-0.42)/0.22,0,1)*PI)*0.09
		model.loose.position=Vector3(-0.17,lerpf(1.02,0.035,t*t)+hop,lerpf(0.36,0.56,t))
		model.loose.rotation=Vector3(0,2.2+t*2.4,PI/2*t)
	model.settle+=dt
	model.push=lerpf(model.push,clampf((v-before)/maxf(dt,0.004)*0.022,-0.16,0.2),1.0-exp(-dt*9))
	var turn=model.root.rotation.y
	if model.facing==INF:model.facing=turn
	var rate=clampf(angle_difference(model.facing,turn)/maxf(dt,0.004),-5,5)
	model.facing=turn
	model.bank=lerpf(model.bank,-rate*0.028*walk*(1.0+smoothstep(3.0,4.7,v)),1.0-exp(-dt*7))
	model.stepped=false
	rig.choose(model,dt,speed,pose)
	if model.st=="move":
		var beat=floori(model.cycle/PI)
		model.cycle+=dt*v*TAU/rig.stride(model)
		model.stepped=model.stepped or floori(model.cycle/PI)!=beat and walk>0.3
	if bag and model.bag==null:model.bag=bag_prop(model.body)
	if model.bag!=null:model.bag.visible=bag
	var tea=pose in [4,6]
	if tea and model.cup==null:model.cup=glass_prop(model.body)
	if model.cup!=null:model.cup.visible=tea
	if sitting and model.seat==null:model.seat=seat_prop(model.root)
	if model.seat!=null:model.seat.visible=sitting
	rig.pose(self,model,dt,pose,phase,lean,bag,inspection,item,large_item)

func glow(color):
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

# size shrinks the flash and the near end of the tracer for a gun right under your eye
func fire_fx(muzzle,hit,person,size=1.0):
	var line=beam(self,"fff0b8",muzzle,hit,0.011,1.0,6) if size==1.0 else beam(self,"fff0b8",muzzle,hit,0.0012,5.0,6)
	line.material_override=glow("ffe9a0")
	spark(line,0.075,1.0,1.0)
	for c in [["ffd257",0.17],["fff6d8",0.1]]:
		var r=c[1]*size
		var o=ball(self,c[0],muzzle.x,muzzle.y,muzzle.z,r,r,r)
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
		var p=Vector3(row[2],Round.floor_height(Vector2(row[2],row[3])),row[3])
		if by==follow and local:continue
		var muzzle=p+Vector3.UP*1.4+ray*0.75
		if by<actors.size() and actors[by].skin!=6 and actors[by].gun!=null:
			muzzle=actors[by].gun.to_global(Vector3(0,0.036,-0.245))
		fire_fx(muzzle,p+ray*row[5]+Vector3.UP*row[6],row[7]==1)
	return fresh

func own_shot(target):
	kick=1.0
	var ray=-cam.global_transform.basis.z
	var from=cam.global_position
	var end=from+ray*Round.flight(Vector2(from.x,from.z),atan2(ray.x,ray.z),-asin(clampf(ray.y,-1,1)))/maxf(0.25,Vector2(ray.x,ray.z).length())
	if ray.y<-0.02 and Round.floor_height(Vector2(from.x,from.z))<=0.05:
		var ground=(Round.floor_height(Vector2(from.x,from.z))-from.y)/ray.y
		if ground<from.distance_to(end):end=from+ray*ground
	if target>=0:
		var q=actors[target].root.position
		end=from+ray*Vector2(q.x-from.x,q.z-from.z).length()/maxf(0.25,Vector2(ray.x,ray.z).length())
	# Where the muzzle will be in the first frame of the recoil, which is when the flash is seen
	var kicked=Transform3D(Basis.from_euler(Vector3(0.26,0,0)),weapon.position+Vector3(0,0.016,0.065))
	fire_fx(hands.to_global(kicked*Vector3(0,0.036,-0.27)),end,target>=0,lerpf(0.15,0.17,zoom))

func build_hands():
	hands=make_node(cam)
	hands.scale=Vector3.ONE*0.4
	weapon=pistol(hands)
	for i in 2:
		var arm=make_node(hands)
		# Match the navy sleeves, double gold bands and skin of the guard mesh.
		var skin_tone="d0a07a"
		var side=-1.0 if i==0 else 1.0
		ball(arm,skin_tone,0,0,0,0.082,0.092,0.1,Vector3.ZERO,true)
		for k in 4:ball(arm,skin_tone,side*0.034,0.026-k*0.021,-0.028,0.034,0.025,0.06,Vector3.ZERO,true)
		ball(arm,skin_tone,side*0.02,0.026,0.012,0.034,0.032,0.072,Vector3(0.45,side*-0.32,0),true)
		var out=Vector3(0.17,-0.2,0.42) if i==0 else Vector3(-0.27,-0.22,0.4)
		# The wrist is visible between the hand and cuff when the gun drops.
		beam(arm,skin_tone,out*0.035,out*0.18,0.034,1.12,16)
		beam(arm,"1a3054",out*0.14,out,0.052,1.25,20)
		for band in [0.16,0.245]:
			beam(arm,"dca838",out*band,out*(band+0.041),0.057,1.01,20)
		fists.append(arm)
	for o in hands.find_children("*","MeshInstance3D",true,false):o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hands.visible=false

# gun counts down the seconds until a dropped gun is back in the hand
func hold_gun(dt,gun,model):
	kick=move_toward(kick,0.0,dt*4.2)
	var punch=kick*kick
	var bob=smoothstep(0.3,3.0,model.pace)*(1.0-zoom*0.8)
	var sway=Vector3(sin(model.cycle)*0.011,-absf(cos(model.cycle))*0.013,0)*bob
	var place=Vector3(0.135,-0.142,-0.42).lerp(Vector3(0,-0.069,-0.78),zoom)
	place.y+=sin(time*1.7)*0.002
	var running=model.pace>4.1 and not focus and gun<=0 and kick<=0
	sprint_carry=move_toward(sprint_carry,float(running),dt*(6.0 if running else 9.0))
	var carry=smoothstep(0.0,1.0,sprint_carry)
	var swing=cos(model.cycle)
	place=place.lerp(Vector3(0.226+0.02*sin(model.cycle),-0.218-0.034*swing,-0.43+0.056*swing),carry)
	var t=Round.FUMBLE-gun if gun>0 else 9.0
	var slip=clampf(t/0.5,0,1)
	var back=smoothstep(2.35,2.95,t)
	hands.position=Vector3.ZERO
	weapon.position=place+sway+Vector3(0,punch*0.018,punch*0.075)
	weapon.rotation=Vector3(punch*0.3-carry*(0.25+0.1*swing),0.12*carry,-0.16*carry)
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
	var pump=Vector3(-0.235+0.035*swing,-0.29+0.092*swing,-0.38-0.105*swing)
	fists[1].position=fists[1].position.lerp(pump,carry)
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

# Preload the first shot, hit and spice cloud.
func warm_up():
	warmed+=1
	if warmed==1:
		var at=cam.position-cam.global_transform.basis.z*5.0
		var line=beam(self,"fff0b8",at,at+Vector3.UP,0.011,1.0,6)
		line.material_override=glow("ffe9a0")
		warm_nodes=[line,ball(self,"ffd257",at.x,at.y,at.z,1,1,1),ball(self,"f7d9a8",at.x,at.y,at.z,1,1,1),dust()]
		warm_nodes[1].material_override=glow("ffd257")
		for o in [line,warm_nodes[2]]:o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for o in warm_nodes:o.scale*=0.0005
		warm_nodes[3].position=at
	elif warmed==8:
		for o in warm_nodes:o.queue_free()
		warm_nodes=[]

func menu_view(dt):
	weather.visible=false
	show_peels([])
	update_fx(dt)
	hands.visible=false
	main_model.root.visible=true
	patrol.root.visible=true
	cam.position=Vector3(-6.39+sin(time*0.31)*0.085,1.73,14.13)
	cam.look_at(Vector3(-5.81,1.54,8.88))
	cam.fov=58
	if warmed<8:warm_up()
	patrol.look_yaw=sin(time*1.3)*0.45
	animate(patrol,dt,0,0,0)
	main_model.wave=true
	main_model.look_yaw=-0.15+0.115*sin(time*1.2)
	animate(main_model,dt,0,0,1)

func clear_people():
	for a in actors:a.root.queue_free()
	actors.clear()
	spice([])
	show_loot([],{},loot_changes([],{},0.0))

func populate(rows):
	clear_people()
	main_model.root.visible=false
	patrol.root.visible=false
	last_shot=0
	last_here=Vector2.INF
	for row in rows:
		var model=character(int(row[5]))
		var pos=Vector2(row[0],row[1])*0.01
		model.root.position=Vector3(pos.x,Round.floor_height(pos),pos.y)
		model.root.rotation.y=row[2]*0.01
		actors.append(model)

# Padded camera voxels are sampled from the same Blender geometry as player collision.
func filled(p,y):
	return Round.camera_blocked(p,y)

# Camera offset in view space, shared by the collision samples and the render.
func boom(dist,pitch,shoulder=false):
	var pull=smoothstep(0.22,2.12,dist)
	if shoulder:
		return Vector3(SHOULDER_OFFSET*pull,lerpf(1.76,2.32+pitch*dist*0.72,pull),dist*pull)
	return Vector3(0.0,lerpf(1.76,1.87+0.73+0.32*dist+pitch*dist,pull),dist*pull)

# The boom's path at this pitch, sampled once and reused by every ray
func boom_path(most,pitch,shoulder):
	var settings=Vector3(most,pitch,float(shoulder))
	if path_for!=settings:
		path_for=settings
		path_d.clear()
		path_offsets.clear()
		var d=0.3
		while true:
			path_d.append(d)
			path_offsets.append(boom(d,pitch,shoulder))
			if d>=most:break
			d=minf(most,d+0.08)

# Test the curved boom up to the first wall, beam or tree branch.
func camera_room(from,angle,most,pitch=0.0,shoulder=false):
	var ray=Vector2(sin(angle),cos(angle))
	var side=Vector2(ray.y,-ray.x)
	var ground=Round.floor_height(from)
	boom_path(most,pitch,shoulder)
	for i in path_d.size():
		var offset=path_offsets[i]
		if filled(from+ray*offset.z+side*offset.x,ground+offset.y):
			return path_d[i-1] if i>0 else 0.3
	return most

# Eased, and never so fast that the picture lurches. A new place (spawn, spectating) starts settled.
func ease_boom(length,want,dt,jumped):
	if jumped:return want
	var step=lerpf(length,want,1.0-exp(-dt*(11.0 if want<length else 2.6)))-length
	return length+clampf(step,-6.0*dt,6.0*dt)

# While it eases out of an awning or a wall, the near plane cuts that piece open
func near_past(from,to):
	var gap=from.distance_to(to)
	var s=0.0
	while s<gap-0.5 and s<1.6:
		var p=from.lerp(to,s/gap)
		if not filled(Vector2(p.x,p.z),p.y):break
		s+=0.1
	return 0.045 if s==0.0 else s+0.05

# How far the camera wants to be, easing in ahead of anything it is about to swing into
func camera_want(here,yaw,dist,pitch,drift=Vector2.ZERO,spin=0.0,shoulder=false):
	var want=camera_room(here,yaw,dist,pitch,shoulder)
	var soon=minf(camera_room(here,yaw-0.38,dist,pitch,shoulder),camera_room(here,yaw+0.38,dist,pitch,shoulder))
	want=minf(want,lerpf(dist,soon,0.45))
	if drift!=Vector2.ZERO or spin!=0.0:
		for t in [0.15,0.3]:want=minf(want,camera_room(here+drift*t,yaw+spin*t,dist,pitch,shoulder))
	return want

# Share the campus meshes between players and decoys, anchored at floor level.
func show_form(a,id):
	if a.get("form",-1)==id:return
	if a.get("prop")!=null:
		a.prop.visible=false
		a.prop.queue_free()
		a.prop=null
	a.form=id
	if id<0:return
	var item=loot[id]
	var center=item.bounds.get_center()
	center.y=item.bounds.position.y
	a.prop=Node3D.new()
	a.root.add_child(a.prop)
	a.bounds=AABB(item.bounds.position-center,item.bounds.size).grow(0.045)
	for part in item.parts:
		var copy=part.node.duplicate()
		a.prop.add_child(copy)
		copy.transform=item.home*part.offset
		copy.position-=center
		copy.visible=true

func play_view(state,dt,yaw,pitch,follow,replay_view=false):
	var campus=state.get("campus","")
	weather.visible=campus in ["rain","outage"]
	if weather.visible:
		weather.mesh.material.set_shader_parameter("outage",campus=="outage")
		var row=state.actors[follow]
		var at=Vector2(row[0],row[1])*0.01
		weather.mesh.material.set_shader_parameter("indoors",Round.ROOMS.any(func(r):return r.has_point(at)))
	update_fx(dt)
	if actors.size()!=state.actors.size():populate(state.actors)
	spice(state.mist)
	show_peels(state.get("peels",[]))
	var changed=loot_changes(state.get("taken",[]),state.get("drops",{}),dt)
	var handlers={}
	for i in actors.size():
		var row=state.actors[i]
		var a=actors[i]
		a.fake=row.size()>11 and row[11]
		var outfit=6 if a.fake else int(row[5])
		if a.skin!=outfit:wear(a,outfit)
		set_armed(a,outfit==6 or (row.size()>13 and row[13]))
		if a.fake and not is_instance_valid(a.get("orange")):
			a.orange=beam(a.gun,"ff681e",Vector3(0,0.036,-0.213),Vector3(0,0.036,-0.252),0.019,1.0,12)
		if is_instance_valid(a.get("orange")):a.orange.visible=a.fake
		var p=Vector3(row[0]*0.01,a.root.position.y,row[1]*0.01)
		a.root.visible=row[4]!=3
		var jump=int(row[12]) if row.size()>12 else 0
		a.root.position=p if jump!=a.get("jump",0) else a.root.position.lerp(p,1-exp(-dt*19))
		a.jump=jump
		a.root.rotation.y=lerp_angle(a.root.rotation.y,row[2]*0.01,1-exp(-dt*18))
		var ground=Round.floor_height(Vector2(a.root.position.x,a.root.position.z))
		a.root.position.y=ground+0.17*a.fall*a.fall
		a.gone=int(row[4]) in [3,8]
		show_form(a,int(row[10]) if row.size()>10 else -1)
		if a.get("prop")!=null:
			a.root.visible=not a.gone
			a.body.visible=false
			continue
		var id=int(row[9]) if row.size()>9 else -1
		var inspection=0.0
		var item=Vector3.ZERO
		var large_item=false
		if loot.has(id) and not a.gone:
			inspection=float(row[7])
			var fixture=loot[id]
			item=fixture.home.origin-Vector3.UP*loot_drop(id)
			large_item=fixture.size>HANDHELD_LIMIT
			if large_item:
				var edge=a.root.position-item
				edge.y=0.0
				item+=edge.normalized()*minf(fixture.size*0.3,edge.length()*0.65)
			if inspection<0.0 or inspection>0.0 and not taken_items.has(id):
				if not handlers.has(id) or inspection<0.0 or i==item_handlers.get(id,-1):
					handlers[id]=i
		animate(a,dt,row[3]*0.1,8 if row[4]==10 else int(row[4]),i*1.73,row[6],false,inspection,item,large_item)
		a.root.position.y=ground+0.17*a.fall*a.fall
		# In first person you do not see your own body
		a.body.visible=not (first_person and i==follow)
	if actors.is_empty():
		show_loot(state.actors,handlers,changed)
		return
	var me=actors[clampi(follow,0,actors.size()-1)].root.position
	var behind=Vector3(sin(yaw),0,cos(yaw))
	zoom=lerpf(zoom,1.0 if focus else 0.0,minf(1,dt*12))
	peek=lerpf(peek,state.actors[follow][6]*0.44,minf(1,dt*12))
	var side_dir=Vector3(cos(yaw),0,-sin(yaw))
	var shifted=me+side_dir*peek
	if Round.walkable(Vector2(shifted.x,shifted.z),0.05):me=shifted
	if not first_person:sprint_carry=0.0
	hands.visible=first_person
	cam.near=0.02 if first_person else 0.045
	if first_person:
		last_here=Vector2.INF
		var model=actors[follow]
		var free=hold_gun(dt,state.gun,model)
		# Glance down at the dropped gun
		var t=Round.FUMBLE-state.gun
		dip=lerpf(dip,0.62*smoothstep(0.1,0.5,t)*(1.0-smoothstep(2.2,2.9,t)) if state.gun>0 else 0.0,1.0-exp(-dt*12))
		var stride=smoothstep(0.3,3.0,model.pace)
		cam.position=me+Vector3.UP*(1.66-0.45*dip*smoothstep(1.3,2.0,t)*float(state.gun>0)-absf(sin(model.cycle))*0.022*stride)
		cam.rotation=Vector3(clampf(-pitch-dip+kick*kick*0.022,-1.45,1.45),yaw,sin(model.cycle)*0.004*stride)
		cam.position.y-=model.fall*0.94
		cam.rotation.z+=model.fall*0.24
		cam.fov=80-zoom*34
		see_through(follow,behind,me)
		show_loot(state.actors,handlers,changed)
		return
	var is_prop=actors[follow].get("prop")!=null
	var shoulder=not replay_view and not is_prop
	var dist=SHOULDER_DISTANCE-zoom*0.65 if shoulder else 4.35-zoom*1.6
	var here=Vector2(me.x,me.z)
	# Walking and turning speed, to look a moment ahead
	var jumped=here.distance_to(last_here)>1.0 or last_shoulder!=shoulder
	if jumped:
		drift=Vector2.ZERO
		spin=0.0
	else:
		var blend=1.0-exp(-dt*10)
		drift=drift.lerp((here-last_here)/maxf(dt,0.004),blend)
		spin=lerpf(spin,clampf(angle_difference(last_yaw,yaw)/maxf(dt,0.004),-3,3),blend)
	last_here=here
	last_yaw=yaw
	last_shoulder=shoulder
	cam_len=ease_boom(cam_len,camera_want(here,yaw,dist,pitch,drift,spin,shoulder),dt,jumped)
	if shoulder:
		# The predictive easing handles normal motion. A sudden turn still
		# needs to keep the shoulder camera on the player's side of the wall.
		cam_len=minf(cam_len,camera_room(here,yaw,dist,pitch,true))
	dist=maxf(0.15,cam_len)
	# Move into a close view as the camera retracts down an alley.
	var pull=smoothstep(0.22,2.12,dist)
	var eye=me+Vector3.UP*1.76
	var close_direction=(-behind-Vector3.UP*pitch).normalized()
	if shoulder:
		var offset=boom(dist,pitch,true)
		cam.position=me+side_dir*offset.x+Vector3.UP*offset.y+behind*offset.z
		cam.position.y=Round.floor_height(here)+offset.y
		var direction=(-behind-Vector3.UP*(0.36+pitch*1.15)).normalized()
		cam.look_at(cam.position+close_direction.lerp(direction,pull))
		cam.fov=lerpf(73-zoom*18,SHOULDER_FOV-zoom*13,pull)
	else:
		var aim=me+Vector3.UP*1.87
		var far_cam=aim+behind*dist+Vector3.UP*(0.73+0.32*dist+pitch*dist)
		var far_target=aim-behind*2.27+Vector3.UP*(-0.21-2.75*pitch)
		if is_prop:
			far_cam.y=maxf(me.y+1.3,far_cam.y-0.85)
			far_target.y-=2.38
		cam.position=eye.lerp(far_cam,pull)
		cam.look_at(cam.position+close_direction.lerp(far_cam.direction_to(far_target),pull))
		cam.fov=lerpf(73-zoom*18,66-zoom*16,pull)
	cam.near=near_past(cam.position,me+Vector3.UP*1.7)
	# Pushed right up to your own head, you look past it instead
	var own=actors[follow]
	close=cam.position.distance_to(own.root.position+Vector3.UP*1.6)<(1.3 if close else 1.1)
	own.body.visible=not close and own.get("prop")==null
	see_through(follow,behind,me)
	show_loot(state.actors,handlers,changed)

func loot_changes(taken,drops,dt):
	var changed={}
	if taken!=taken_ids:
		var next={}
		for value in taken:
			var id=int(value)
			next[id]=true
			if not taken_items.has(id):
				changed[id]=true
				if item_drops.has(id):pocket_drops[id]=loot_drop(id)
		for id in taken_items:
			if not next.has(id):
				changed[id]=true
				pocket_drops.erase(id)
		taken_items=next
		taken_ids=taken.duplicate()
	if drops!=drop_values:
		var next={}
		for key in drops:
			var id=int(key)
			var height=float(drops[key])
			next[id]=height
			if height!=item_drops.get(id,0.0):
				changed[id]=true
				var start=loot_drop(id)
				if height>start and dt>0.0:
					falling_loot[id]={"drop":start,"start":start,"time":0.0}
				else:falling_loot.erase(id)
		for id in item_drops:
			if not next.has(id):
				changed[id]=true
				falling_loot.erase(id)
		item_drops=next
		drop_values=drops.duplicate()
	for id in falling_loot.keys():
		changed[id]=true
		var fall=falling_loot[id]
		fall.time+=dt
		fall.drop=minf(item_drops[id],fall.start+4.9*fall.time*fall.time)
		if fall.drop>=item_drops[id]:falling_loot.erase(id)
	return changed

func loot_drop(id):
	if pocket_drops.has(id):return float(pocket_drops[id])
	if falling_loot.has(id):return float(falling_loot[id].drop)
	return float(item_drops.get(id,0.0))

func show_loot(rows,handlers,changed):
	for id in item_handlers:changed[id]=true
	for id in handlers:changed[id]=true
	item_handlers=handlers
	for id in changed:
		if not loot.has(id):continue
		var item=loot[id]
		var holder=handlers.get(id,-1)
		var shown=not taken_items.has(id)
		var placement:Transform3D=item.home
		placement.origin.y-=loot_drop(id)
		if holder>=0:
			var progress=float(rows[holder][7])
			var a=actors[holder]
			if a.body.visible:
				var palm=a.body.to_global(rig.hand(a,0)[0])
				var carried=Transform3D(Basis(Vector3.UP,a.root.rotation.y),palm-Vector3.UP*0.038)
				if item.size<=HANDHELD_LIMIT:
					var grip=smoothstep(0.32,0.56,progress) if progress>0.0 else 1.0
					placement=placement.interpolate_with(carried,grip)
				elif progress<0.0:
					var tuck=-progress
					var scale_factor=lerpf(1.0,minf(0.22/item.size,0.3),smoothstep(0.0,0.57,tuck))
					placement.origin=placement.origin.lerp(carried.origin,smoothstep(0.12,0.66,tuck))
					placement.basis=placement.basis.scaled(Vector3.ONE*scale_factor)
				shown=shown or progress<0.0 and progress>-0.75
		for part in item.parts:
			part.node.visible=shown
			if shown:part.node.global_transform=placement*part.offset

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
		# Your own body is solid or, pushed right up to it, hidden altogether
		var solid=1.0 if i==follow else lerpf(0.3,1.0,smoothstep(0.35,0.95,gap))
		if a.blocked and aside<0.55:solid=minf(solid,0.55)
		a.shown=lerpf(a.get("shown",1.0),solid,0.2)
		if absf(a.shown-a.get("faded",1.0))<0.004:continue
		a.faded=a.shown
		a.mesh.set_instance_shader_parameter("fade",a.shown)

# Whoever a bullet through the crosshair meets first, or -1
func pick(follow):
	var from=cam.global_position
	var me=actors[follow].root.position
	var ray=-cam.global_transform.basis.z
	if not first_person:
		# Ignore people between the shoulder camera and the shooter.
		var forward=Vector3(ray.x,0,ray.z).normalized()
		from+=ray*maxf(0,(me-from).dot(forward))/maxf(0.01,forward.dot(ray))
	var to=from+ray*(Round.SHOT if first_person else Round.SHOT+2.0)
	var best=INF
	var chosen=-1
	for i in actors.size():
		var a=actors[i]
		if i==follow or a.gone or not a.root.visible:continue
		var p=a.root.position
		if not first_person and Vector2(p.x-me.x,p.z-me.z).length()>Round.SHOT:continue
		var d=INF
		if a.get("prop")!=null:
			var point=a.bounds.intersects_segment(a.root.to_local(from),a.root.to_local(to))
			if point==null:continue
			d=from.distance_to(a.root.to_global(point))
		else:
			var near=Geometry3D.get_closest_points_between_segments(from,to,p+Vector3.UP*0.2,p+Vector3.UP*1.8)
			if near[0].distance_to(near[1])>0.3:continue
			d=from.distance_to(near[0])
		if d>=best:continue
		if not Round.sight(Vector2(me.x,me.z),Vector2(p.x,p.z),haze):continue
		best=d
		chosen=i if a.skin!=6 or a.get("fake",false) else -1
	return chosen

var patrol
var fog_nodes=[]
var peel_nodes=[]

func show_peels(points):
	while peel_nodes.size()<points.size():
		var peel=make_node(self)
		peel_nodes.append(peel)
		for i in 3:
			var leaf=make_node(peel)
			leaf.rotation.y=TAU*i/3
			beam(leaf,"ffca19",Vector3(0,0.08,0),Vector3(0,0.036,0.19),0.052,1.2)
			beam(leaf,"ffe057",Vector3(0,0.036,0.19),Vector3(0,0.085,0.32),0.062,0.16)
		beam(peel,"ffcb24",Vector3(0,0.06,0),Vector3(0.05,0.24,0),0.068,0.5)
		ball(peel,"764323",0.05,0.244,0,0.07,0.04,0.07)
	for i in peel_nodes.size():
		peel_nodes[i].visible=i<points.size()
		if i<points.size():
			var p=Vector2(points[i][0],points[i][1])
			peel_nodes[i].position=Vector3(p.x,Round.floor_height(p)+0.018,p.y)

var focus=false
var zoom=0.0
var haze=[]
var cam_len=3.9
var peek=0.0
var environment
var person_mat
var last_here=Vector2.INF
var last_yaw=0.0
var last_shoulder=false
var drift=Vector2.ZERO
var spin=0.0
var path_for=Vector3.INF
var path_d=PackedFloat32Array()
var path_offsets=PackedVector3Array()
var close=false
var warmed=0
var warm_nodes=[]
var dust_mat
func dust():
	if dust_mat==null:
		dust_mat=ShaderMaterial.new()
		dust_mat.shader=preload("res://dust.gdshader")
	var n=make_node(self)
	var puffs=[[0.0,0.0,1.15,2.9]]
	for k in 11:puffs.append([1.6,k*TAU/11,0.55+0.12*(k%2),1.2+0.12*(k%3)])
	for k in 9:puffs.append([1.35,k*TAU/9+0.3,1.55+0.15*(k%2),1.4+0.14*(k%3)])
	for k in 5:puffs.append([0.75,k*TAU/5,2.4+0.14*(k%2),1.35])
	for p in puffs:
		var o=ball(n,"e0792f",p[0]*sin(p[1]),p[2],p[0]*cos(p[1]),p[3],p[3],p[3],Vector3.ZERO,true)
		o.material_override=dust_mat
	return n

func spice(mist):
	haze=[]
	for j in mist.size():
		var v=mist[j]
		haze.append({"p":Vector2(v[0],v[1]),"r":v[2]})
		if j>=fog_nodes.size():fog_nodes.append(dust())
		# Full size for as long as it stops bullets
		var node=fog_nodes[j]
		node.position=Vector3(v[0],Round.floor_height(Vector2(v[0],v[1])),v[1])
		node.rotation.y=time*0.3
		node.scale=Vector3.ONE*(v[2]/2.25)
	for j in fog_nodes.size():fog_nodes[j].visible=j<mist.size()
