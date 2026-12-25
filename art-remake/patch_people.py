import re
p="game/art.gd";s=open(p,encoding="utf8").read()
a=s.index("func character(skin):");b=s.index("func update_fx(dt):")
new='''func figure(parent,mesh_name,pos,below):
	var o=MeshInstance3D.new()
	o.mesh=people[mesh_name]
	o.material_override=person_mat
	parent.add_child(o)
	o.position=pos
	o.set_instance_shader_parameter("below",below)
	return o

func load_people():
	person_mat=ShaderMaterial.new()
	person_mat.shader=preload("res://person.gdshader")
	var scene=preload("res://people.glb").instantiate()
	for o in scene.find_children("*","MeshInstance3D",true,false):people[String(o.name)]=o.mesh
	scene.free()

# Models come from people.py (Blender). Hips are the origin of the body and legs.
func character(skin):
	if people.is_empty():load_people()
	var id="c"+str(skin)+"_"
	var root=make_node(self)
	var body=figure(root,id+"body",Vector3(0,0.87,0),1.0)
	var head=figure(body,id+"head",Vector3(0,0.60,0),0.0)
	var wide=0.186+([1.16,1.0,0.93,0.95,1.07,1.02,1.08][skin]-1.0)*0.1
	var arms=[]
	var feet=[]
	for i in 2:
		var side=2*i-1
		arms.append(figure(body,id+"arm"+str(i),Vector3(side*wide,0.475,0),0.0))
		feet.append(figure(root,id+"leg"+str(i),Vector3(side*0.088,0.86,0),1.0))
	var bag=make_node(arms[0],Vector3(0,-0.68,0.0))
	cyl(bag,"a8713a",0,-0.17,0,0.12,0.24,1.32,16)
	cyl(bag,"d9a75c",0,-0.05,0,0.166,0.035,1,16)
	cyl(bag,"8c2f30",0,-0.15,0,0.145,0.045,1.05,16)
	for j in 5:ball(bag,["5f9b30","e27a2c","92bc38","c8402f","5f9b30"][j],sin(j*1.26)*0.08,-0.02,cos(j*1.26)*0.08,0.12,0.12,0.12)
	for z in [-0.09,0.09]:beam(bag,"6b4124",Vector3(0,-0.04,z*1.6),Vector3(0,0.06,0),0.012)
	var glass=make_node(arms[1],Vector3(0,-0.66,0.05))
	cyl(glass,"c9822a",0,0,0,0.033,0.09,1.2,14)
	cyl(glass,GOLD,0,0.05,0,0.041,0.014,1,14)
	ball(glass,"3f8d3c",0,0.06,0,0.05,0.04,0.05)
	var seat=make_node(root)
	cyl(seat,"7a4a2b",0,0.2,-0.06,0.2,0.4,1.1,16)
	cyl(seat,"a5342c",0,0.42,-0.06,0.24,0.08,0.95,20)
	bag.visible=false
	glass.visible=false
	seat.visible=false
	return {"bag":bag,"cup":glass,"seat":seat,"root":root,"body":body,"head":head,"arms":arms,"feet":feet,"skin":skin,"cycle":0.0,"sit":0.0}

func animate(model,dt,speed,pose,phase,lean=0,bag=false):
	model.cycle+=dt*speed*3.3
	var amount=minf(1,speed)
	var s=sin(model.cycle)*amount
	var jumping=pose==2 or pose==7
	var bounce=maxf(0,sin(time*10.1+phase))*0.17 if pose==2 else 0.0
	model.sit=1.0 if pose==6 else 0.0
	model.body.position.y=0.87+absf(s)*0.03+sin(time*2.1+phase)*0.004+bounce-0.37*model.sit
	model.body.rotation.z=lerpf(model.body.rotation.z,-s*0.035+lean*0.24,minf(1,dt*12))
	model.body.rotation.x=lerpf(model.body.rotation.x,0.05*amount,minf(1,dt*10))
	model.body.rotation.y=s*0.07
	model.body.position.x=-lean*0.17
	model.body.set_instance_shader_parameter("stride",s)
	model.body.set_instance_shader_parameter("sit",model.sit)
	model.cup.visible=pose in [4,6]
	model.seat.visible=pose==6
	model.bag.visible=bag
	model.head.rotation.x=sin(time*2.1+phase)*0.03
	model.head.rotation.y=sin(time*0.9+phase)*0.2-s*0.07
	for i in 2:
		var side=2*i-1
		var arm=model.arms[i]
		arm.rotation.x=lerp(arm.rotation.x,-1.2+sin(time*7)*0.2 if pose==1 else s*side*0.55,minf(1,dt*15))
		arm.rotation.z=lerp(arm.rotation.z,side*(2.5+sin(time*10)*0.2 if jumping else 0.13),minf(1,dt*15))
		if i==1 and pose in [4,6]:
			arm.rotation.x=-1.75+sin(time*1.3+phase)*0.28
			arm.rotation.z=-0.2
			model.cup.rotation.x=-arm.rotation.x-0.19
		elif pose==5:arm.rotation.x=-0.75+sin(time*3.4+side*0.96)*0.35
		elif pose==6:arm.rotation.x=-0.75
		elif i==0 and bag and pose==0:arm.rotation.x*=0.35
		model.bag.rotation.x=-model.arms[0].rotation.x
		var leg=model.feet[i]
		leg.rotation.x=-s*side*(0.48 if model.skin in [3,6] else 0.2)
		leg.position.y=0.86+bounce+maxf(-cos(model.cycle)*side,0)*amount*0.06-0.37*model.sit
		leg.position.x=side*0.088-lean*0.05
		leg.set_instance_shader_parameter("sit",model.sit)

'''
s=s[:a]+new+s[b:]
s=s.replace("var peek=0.0\n","var peek=0.0\nvar people={}\nvar person_mat\n",1)
open(p,"w",encoding="utf8",newline="\n").write(s)
