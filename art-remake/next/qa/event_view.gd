extends SceneTree
var a
var app
var s
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("run")
func snap(n):
	for i in 5:
		app.focused=true
		if app.ui.screen=="pause":app.resume()
		await RenderingServer.frame_post_draw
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
	await process_frame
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
	app.ui.clear_news()
	for kind in ["rain","outage"]:
		s.campus=kind
		s.campus_left=5.5
		a.play_view(s,0.0167,0,0,me)
		app.ui.queue_redraw()
		await photo("event-"+kind,Vector3(-14,2,9),Vector3(-24,1.6,10))
	var g=app.net.game
	g.campus.deck.push_back("photo")
	g.campus.until_next=0
	for i in 380:g.step(1.0/30)
	s=g.snapshot(1)
	app.ui.st=s
	for i in 50:a.play_view(s,0.0167,0,0,me)
	app.ui.queue_redraw()
	await photo("event-photo",Vector3(0,4,24),Vector3(0,1.2,14))
	app.quit_game()

