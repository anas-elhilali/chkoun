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
	root.get_texture().get_image().save_png("C:/Users/anasl/Documents/Codex/2026-12-25/https-github-com-morluto-rea-https/outputs/Chkoun/art-remake/next/shots/"+n+".png")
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
	s.cheer=true
	s.stamina=58
	s.smoke=8
	s.total=4
	app.ui.queue_redraw()
	await snap("simple-thief")
	s.cheer=false
	s.stamina=100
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
	await snap("simple-guard")
	app.quit_game()


