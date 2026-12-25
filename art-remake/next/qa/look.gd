extends SceneTree
var a
var app
var s
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("run")
func snap(n):
	for i in 5:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../shots/"+n+".png")
func photo(n,p,to,fov=62.0):
	a.cam.position=p
	a.cam.look_at(to)
	a.cam.fov=fov
	await snap(n)
func run():
	seed(1548)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	await snap("home")
	app.focused=true
	app.train(false)
	app.net.game.seconds=94
	app._process(0.0167)
	app.resume()
	app.set_process(false)
	app.ui.set_process(false)
	a=app.art
	a.set_quality(2)
	s=app.ui.st
	s.ready=0
	var me=int(s.body)
	for row in s.actors:
		if Vector2(row[0]*0.01,row[1]*0.01).distance_to(Vector2(-2.35,6.2))<2.1:
			row[0]=-379
			row[1]=263
	s.actors[me][0]=-810
	s.actors[me][1]=1040
	s.actors[me][2]=314
	app.yaw=0.
	for j in 75:a.play_view(s,0.0167,0,0,me)
	app.ui.queue_redraw()
	await snap("game")
	s.role="seek"
	s.hearts=3
	a.first_person=true
	s.actors[me][5]=6
	s.actors[me][0]=204
	s.actors[me][1]=-1245
	s.actors[me][2]=0
	s.actors[me][7]=0
	app.yaw=PI
	for j in 58:a.play_view(s,0.0167,PI,0,me)
	app.ui.queue_redraw()
	await snap("guard")
	s.role="hide"
	s.hearts=0
	a.first_person=false
	s.actors[me][0]=-810
	s.actors[me][1]=1040
	s.actors[me][2]=314
	s.actors[me][5]=0
	app.yaw=0.0
	for j in 50:a.play_view(s,0.0167,0,0,me)
	app.ui.queue_redraw()
	await snap("thief")
	var e=InputEventKey.new()
	e.keycode=KEY_M
	e.physical_keycode=KEY_M
	e.pressed=true
	Input.parse_input_event(e)
	await process_frame
	app.ui.queue_redraw()
	await snap("map")
	app.ui.ar_mode=true
	app.ui.queue_redraw()
	await snap("map_ar")
	app.ui.ar_mode=false
	e.pressed=false
	Input.parse_input_event(e)
	app.ui.visible=false
	await photo("square",Vector3(-5.0,2.46,14.45),Vector3(0,2.65,-3),66)
	await photo("gate",Vector3(-8,2.45,-4),Vector3(0,7,-20))
	await photo("lane",Vector3(-14.6,2.41,5.65),Vector3(-14,1.5,-10))
	await photo("lab",Vector3(-18.0,2.25,-6.0),Vector3(-23.5,1.85,-6.0))
	a.environment.fog_enabled=false
	a.light.directional_shadow_max_distance=115
	await photo("aerial",Vector3(-0.8,65,41),Vector3(0,0,6.6),54)
	a.environment.fog_enabled=true
	a.light.directional_shadow_max_distance=49
	await photo("court",Vector3(22.5,3.4,13),Vector3(39.5,1.8,12))
	await photo("south",Vector3(4.85,2.54,18.46),Vector3(-0.65,4.95,35.5))
	await photo("clock",Vector3(4,2.7,-7),Vector3(0,8,-22))
	a.clear_people()
	await process_frame
	for i in 7:
		var v=a.character([4,1,2,6,0,3,5][i])
		v.root.position=Vector3((i-3)*1.03,0,-14.08)
		v.root.rotation.y=(3.0-i)*0.13+0.12*cos(i*1.5)
		for j in 4:a.animate(v,0.016,0,0,0.42*i)
	await photo("cast",Vector3(0,1.22,-8.7),Vector3(0,1.14,-14),43)
	await photo("faces",Vector3(0.68,1.68,-11.64),Vector3(0.68,1.57,-14),44)
	var t=Time.get_ticks_usec()
	for j in 42:await RenderingServer.frame_post_draw
	print("Showcase, ms ",(Time.get_ticks_usec()-t)/42000.0)
	app.quit_game()
