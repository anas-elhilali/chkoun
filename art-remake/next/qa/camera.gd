extends SceneTree

const Round=preload("res://match.gd")
const FRAME=1.0/60.0
const PITCH=0.045
var failures=0
var app
var art
var state
var player: int

func _initialize():
	if DisplayServer.get_name()!="headless":
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("run")

func check(ok,label):
	if not ok:
		push_error(label)
		failures+=1

func move_player(point,angle):
	var row=state.actors[player]
	row[0]=roundi(point.x*100)
	row[1]=roundi(point.y*100)
	row[2]=roundi(wrapf(angle+PI,-PI,PI)*100)
	art.actors[player].root.position=Vector3(point.x,Round.floor_height(point),point.y)
	art.actors[player].root.rotation.y=row[2]*0.01
	art.last_here=Vector2.INF

func frame(angle,classic=false,pitch=PITCH):
	art.play_view(state,FRAME,angle,pitch,player,classic)

func projected_body():
	var base=art.actors[player].root.position
	var top=art.cam.unproject_position(base+Vector3.UP*1.85)
	var bottom=art.cam.unproject_position(base)
	var size=root.get_visible_rect().size
	return Vector3(top.x/size.x,top.y/size.y,bottom.y/size.y)

func capture(name):
	if DisplayServer.get_name()=="headless":return
	var directory=OS.get_environment("CHKOUN_CAMERA_CAPTURES")
	if directory.is_empty():return
	app.ui.queue_redraw()
	for i in 3:await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(directory.path_join(name+".png"))==OK,"Capture saved")

func run():
	seed(1548)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	await process_frame
	app.focused=true
	app.train(false)
	app.net.game.seconds=94
	app._process(FRAME)
	app.resume()
	app.set_process(false)
	app.ui.set_process(false)
	art=app.art
	state=app.ui.st
	state.ready=0
	player=int(state.body)
	move_player(Vector2(-8.10,10.40),0)
	frame(0,true)
	var before=projected_body()
	await capture("camera-before")
	frame(0)
	var after=projected_body()
	print("Viewport fractions x, head, feet. Before ",before," after ",after)
	check(after.z-after.y>=1.4*(before.z-before.y),"Thief did not become substantially larger in frame.")
	check(after.x>0.37 and after.x<0.47 and after.y>0.2 and after.z<0.95,"Shoulder framing cropped or misplaced the thief.")
	await capture("camera-after")

	var checked=0
	var shortened=0
	for stop in Round.STALLS.size():
		var door=Round.approach(stop)
		var other=Round.STALLS[stop]*2-door
		for point in [door,other]:
			for i in 20:
				move_player(point,i*TAU/20)
				var tilt=0.38 if i%2==0 else -0.24
				frame(i*TAU/20,false,tilt)
				var camera=art.cam.position
				var ground=Round.floor_height(point)
				check(camera.is_finite(),"Camera position became invalid.")
				if not Round.camera_blocked(point,ground+1.76):
					checked+=1
					check(not Round.camera_blocked(Vector2(camera.x,camera.z),camera.y),"Shoulder camera entered solid geometry.")
					if art.cam_len<art.SHOULDER_DISTANCE-0.45:shortened+=1
	check(checked>=120 and shortened>10,"Sweep did not cover enough tight door views.")
	print("Clear camera origins checked: ",checked,"; retracted at ",shortened,".")

	var corner=Round.approach(0)
	move_player(corner,0)
	for i in 90:
		frame(i*0.095)
		var position=art.cam.position
		check(not Round.camera_blocked(Vector2(position.x,position.z),position.y),"Camera clipped during a continuous turn.")

	var inside=Vector2(-27,14)
	move_player(inside,-PI/2)
	frame(-PI/2)
	await capture("camera-indoors")

	var door=Round.approach(0)
	var direction=door.direction_to(Round.item_position(0))
	var angle=Round.bearing(direction)+PI
	move_player(door,angle)
	frame(angle)
	check(app.pick_item(state,door,direction,false)>=0,"Visible nearby loot could not be selected.")

	move_player(Vector2(-8.10,10.40),0)
	frame(0)
	var wide=art.cam.fov
	art.focus=true
	for i in 40:frame(0)
	check(art.cam.fov<wide-8,"Thief zoom did not narrow the view.")
	art.focus=false
	art.zoom=0
	art.first_person=true
	move_player(Vector2(0,14),0)
	frame(0)
	check(art.cam.position.distance_to(art.actors[player].root.position+Vector3.UP*1.66)<0.1 and art.cam.fov==80.0,"First-person sightline changed.")
	print("Camera failures: ",failures)
	app.quit_game(1 if failures else 0)
