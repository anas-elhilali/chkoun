extends SceneTree
# Run headlessly, or pass -- images to save first-person views and a cast photo.
const STEP = 1.0 / 60
var art
var errors=0
var checks=0

func check(ok,what):
	checks+=1
	if not ok:
		errors+=1
		printerr("FAILED ",what)

func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("test")

func snap(name):
	if not "images" in OS.get_cmdline_user_args():return
	for i in 4:await RenderingServer.frame_post_draw
	var path=ProjectSettings.globalize_path("res://")+"../shots/people_"+name+".png"
	check(root.get_texture().get_image().save_png(path)==OK,"write "+name)

func pose(model,frames,speed,id=0):
	for i in frames:
		art.time+=STEP
		art.animate(model,STEP,speed,id,0.25)
	var ok=model.hip.is_finite()
	for q in model.now:ok=ok and q.is_normalized()
	check(ok,"invalid joint transform in "+model.st)

func test():
	seed(203)
	art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	art.cull=false
	var rig=art.rig
	var guard=art.character(6)
	art.animate(guard,0,0,0,0)
	check(rig.hand(guard,1)[0].distance_to(guard.gun.transform*Vector3(0,-0.045,0.025))<0.11,"guard grip on first frame")
	guard.root.free()
	check(rig.meshes.size()==7 and rig.skins.size()==7,"seven skinned bodies")
	var lengths={"idle":120,"walk":40,"run":32,"start":17,"stop":36,"turn_left":26,"turn_right":28,"look_around":96,"caught":70}
	for key in lengths:
		var clip=rig.clips[key]
		check(clip.n==lengths[key],"duration of "+key)
		var moved=false
		for row in clip.rows:
			for i in rig.count:
				if absf(row[i].dot(clip.rows[0][i]))<0.9999:
					moved=true
					break
			if moved:break
		check(moved,"motion in "+key)
	var m=art.character(0)
	var used=[]
	for i in 7:
		art.wear(m,i)
		check(m.mesh.mesh!=null and not used.has(m.mesh.mesh),"distinct body "+str(i))
		used.append(m.mesh.mesh)
		check(m.mesh.skin!=null and m.mesh.skin.get_bind_count()>0,"skeleton binding "+str(i))
		m.wait=99.0
		pose(m,90,0)
		pose(m,4,2.55)
		check(m.st=="start","start")
		pose(m,50,2.55)
		check(m.st=="move" and m.run<0.01,"walk")
		pose(m,60,5.2)
		check(m.st=="move" and m.run>0.99,"run")
		pose(m,8,0)
		check(m.st=="stop","stop")
		pose(m,85,0)
		for sign in [1,-1]:
			m.root.rotation.y+=sign*1.2
			pose(m,5,0)
			check(m.st==("turn_left" if sign>0 else "turn_right"),"turn")
			pose(m,90,0)
		m.wait=0.0
		pose(m,10,0)
		check(m.st=="look","look around")
		pose(m,183,0)
		check(m.st=="idle" and m.it<1.0,"look around returns to idle frame zero")
		pose(m,90,0,7)
		check(m.st=="caught","caught")
		pose(m,60,0)
	const SPRINT=preload("res://match.gd").GUARD_SPRINT_SPEED
	for speed in [0.0,3.65,SPRINT]:
		pose(m,80,speed)
		for aim in [0.0,0.85]:
			m.aim=aim
			pose(m,11,speed)
			var right=rig.hand(m,0)[0]
			var left=rig.hand(m,1)[0]
			var grip=m.gun.transform*Vector3(0,-0.045,0.025)
			check(right.distance_to(grip)<0.001,"right hand on gun")
			if speed==SPRINT and aim==0:
				check(left.distance_to(grip)>0.2,"free arm during sprint")
			else:
				check(left.distance_to(grip)<0.11,"support hand on gun")
			check(m.gun.transform.basis.determinant()>0.999,"gun orientation")
	pose(m,90,0,9)
	check(not m.gun.visible and m.loose.visible,"gun on floor")
	pose(m,60,0,9)
	check(m.gun.visible and not m.loose.visible,"picked up gun")
	art.wear(m,3)
	check(m.gun==null and m.loose==null,"no gun after disguise change")
	art.animate(m,STEP,0,0,0,0,true)
	check(m.bag.visible and m.bag.position.distance_to(rig.hand(m,0)[0])<0.001,"carried basket follows hand")
	pose(m,60,0,6)
	check(m.seat.visible and m.cup.visible and not m.bag.visible,"seated tea pose")
	pose(m,60,0,4)
	check(not m.seat.visible and m.cup.visible,"standing tea pose")
	pose(m,60,0,8)
	check(not m.cup.visible and m.fall>0.99,"fall")
	pose(m,60,0,0)
	check(m.fall==0.0,"stand up")
	m.root.free()
	var game=load("res://match.gd").new()
	game.enter(1,"Guard")
	game.enter(2,"Courier")
	game.start()
	game.seconds=game.length-1
	var state=game.snapshot(1)
	var me=state.body
	check(me>=0 and state.actors[me][5]==6,"first person guard")
	state.actors[me][2]=314
	art.first_person=true
	for i in 30:art.play_view(state,STEP,0,0.08,me)
	check(art.hands.visible and art.weapon.visible and not art.actors[me].body.visible,"first person body and weapon")
	await snap("first")
	state.actors[me][3]=roundi(SPRINT*10)
	for i in 45:art.play_view(state,STEP,0,0.08,me)
	check(art.fists[0].position.distance_to(art.fists[1].position)>0.35,"one-handed sprint")
	await snap("sprint")
	art.focus=true
	for i in 25:art.play_view(state,STEP,0,0.08,me)
	check(art.zoom>0.98,"first person aim")
	check(art.fists[0].position.distance_to(art.fists[1].position)<0.1,"aim restores grip")
	state.actors[me][3]=0
	await snap("aim")
	art.own_shot(-1)
	art.play_view(state,STEP,0,0.08,me)
	check(art.kick>0.0 and not art.sparks.is_empty(),"recoil")
	await snap("fire")
	art.focus=false
	state.actors[me][4]=9
	for i in 180:
		state.gun=3.0-i*STEP
		art.play_view(state,STEP,0,0.08,me)
		if i==70:
			check(not art.weapon.visible and art.actors[me].loose.visible,"dropped first person gun")
			await snap("drop")
	check(art.weapon.visible and not art.actors[me].loose.visible,"recovered first person gun")
	art.first_person=false
	state.gun=0.0
	state.actors[me][4]=0
	art.play_view(state,STEP,0,0.08,me)
	check(not art.hands.visible,"hide first person hands")
	if "images" in OS.get_cmdline_user_args():
		art.clear_people()
		for i in 7:
			var c=art.character([2,5,3,6,0,1,4][i])
			c.root.position=Vector3((i-3)*1.06-0.8,0.02,8.9-0.06*(i-3)*(i-3))
			c.root.rotation.y=(3-i)*0.12
			c.it=0.0
			c.wait=99.0
			c.settle=i
			c.wave=i==5
			pose(c,60,0,[2,4,5,0,0,0,4][i])
		art.cam.position=Vector3(-0.8,1.33,14.5)
		art.cam.look_at(Vector3(-0.8,1.08,8.9))
		art.cam.fov=41
		await snap("lineup")
		art.cam.position=Vector3(-0.27,1.49,11.2)
		art.cam.look_at(Vector3(-0.27,1.38,8.9))
		art.cam.fov=39
		await snap("faces")
	print("Cast: ",checks," checks, ",errors," errors")
	quit(1 if errors else 0)
