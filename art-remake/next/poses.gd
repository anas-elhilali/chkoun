extends SceneTree
# Contact sheets of every pose and of the changes between them, in shots/.
var art
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func shot(name,dist=5.2,height=1.25,crop=Rect2i(0,110,1280,520)):
	art.cam.position=Vector3(0,height,dist)
	art.cam.look_at(Vector3(0,0.85,0))
	art.cam.fov=38
	for i in 3:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	img.crop(1280,720)
	img.get_region(crop).save_png(ProjectSettings.globalize_path("res://")+"../shots/"+name+".png")
func maker(skin,x,yaw):
	var c=art.character(skin)
	c.root.position=Vector3(x,0,0)
	c.root.rotation.y=yaw
	c.it=0.0
	return c
func run(c,seconds,speed,pose,lean=0,bag=false):
	for n in roundi(seconds*60):
		art.time+=1.0/60
		c.wait=99.0
		art.animate(c,1.0/60,speed,pose,0.4,lean,bag)
		c.root.position.y=0.17*c.fall*c.fall
func clear(group):
	for c in group:c.root.free()
func go():
	seed(3)
	art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	art.cull=false
	art.still.visible=false
	art.main_model.root.visible=false
	art.patrol.root.visible=false
	art.signs.visible=false
	var floor_node=MeshInstance3D.new()
	floor_node.mesh=PlaneMesh.new()
	floor_node.mesh.size=Vector2(60,60)
	root.add_child(floor_node)
	# name, skin, speed, pose, lean, bag, seconds
	var a=[["idle",0,0,0,0,false,1.0],["shop",1,0,1,0,false,1.4],["cheer",2,0,2,0,false,1.2],["tea",3,0,4,0,false,1.0],["talk",4,0,5,0,false,1.0],["sit",5,0,6,0,false,1.5],["bag",0,0,0,0,true,1.0]]
	var b=[["gun low",6,0,0,0,false,1.0],["gun aim",6,0,0,0,false,1.0],["hands",0,0,7,0,false,2.4],["lean",2,0,0,1,false,1.0],["stoop",6,0,9,0,false,2.4],["bag walk",1,2.55,0,0,true,1.0],["gun walk",6,2.55,0,0,false,1.0]]
	for job in [["poses_a",a],["poses_b",b]]:
		for view in [["",0.45],["_side",PI/2],["_left",-PI/2]]:
			var group=[]
			for i in 7:
				var row=job[1][i]
				var c=maker(row[1],(i-3)*0.92,view[1])
				if row[0]=="gun aim":
					run(c,1.0,0,0)
					c.aim=0.85
					run(c,0.2,0,0)
				else:run(c,row[6],row[2],row[3],row[4],row[5])
				group.append(c)
			await shot(job[0]+view[0],6.4)
			clear(group)
	# Sheets through time: one character, a column per moment
	var strips=[
		["start",0,[[0.0,0.0,0]],2.55,0,0.07],
		["stop",0,[[1.2,2.55,0]],0.0,0,0.11],
		["shot",1,[[1.0,0,0]],0.0,8,0.08],
		["pickup",6,[[1.0,0,0]],0.0,9,0.41],
		["hands_up",2,[[1.0,0,0]],0.0,7,0.3],
		["turn",3,[[1.0,0,0]],0.0,0,0.08],
		["sit_down",4,[[1.0,0,0]],0.0,6,0.06],
		["run_start",0,[[0.0,0,0]],5.2,0,0.07],
		["look",5,[[1.0,0,0]],0.0,0,0.45],
	]
	for job in strips:
		var group=[]
		for k in 8:
			var c=maker(job[1],(k-3.5)*0.98,PI/2 if job[0] in ["start","stop","run_start","shot"] else 0.5)
			for lead in job[2]:run(c,lead[0],lead[1],lead[2])
			if job[0]=="shot":c.root.rotation.y=PI/2
			if job[0]=="turn":c.root.rotation.y+=1.2
			if job[0]=="look":
				c.wait=0.0
				art.animate(c,0.001,0,0,0.4)
			run(c,job[5]*k+0.02,job[3],job[4])
			group.append(c)
		await shot(job[0],8.1 if job[0]=="shot" else 7.2)
		clear(group)
	# Quick start, stop, start: nothing may jump
	var c=maker(0,0,0)
	run(c,0.5,0,0)
	var last=[]
	var worst=0.0
	var speed=0.0
	for n in 600:
		if n%9==0:speed=[0.0,2.55,0.0,5.2,2.55,0.0,0.0][randi()%7]
		var pose=7 if n>300 and n%97<30 else (6 if n>450 and n%131<50 else 0)
		if n%53==0:c.root.rotation.y+=1.3
		art.animate(c,1.0/60,0.0 if pose==6 else speed,pose,0.4)
		var now=[]
		for name in ["LeftLowerLeg","RightLowerLeg","LeftFoot","RightFoot","LeftHand","RightHand","Head"]:
			now.append(art.rig.where(c.now,c.hip,art.rig.bone[name])[0])
		for i in last.size():worst=maxf(worst,now[i].distance_to(last[i]))
		last=now
	print("Largest joint step in one frame while starting and stopping at random, m ",worst)
	quit()
