extends SceneTree
var app
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("render")
func snap(page):
	for i in 10:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/"+page+".png")
func render():
	seed(1926)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	app.nickname="Amine"
	await snap("title")
	app.how_to()
	await snap("help")
	app.language()
	await snap("darija")
	app.language()
	app.practice()
	await snap("train")
	app.train(true)
	app.focused=true
	await snap("intro")
	var g=app.net.game
	g.seconds=84
	var m=g.members[1]
	var a=g.crowd[m.body]
	a.p=Vector2(-2.4,6.45)
	a.yaw=PI
	app.yaw=-0.26
	m.cool=0
	await snap("seek")
	app.art.own_shot(-1)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/fire.png")
	var k=0
	while g.crowd[k].has("player"):k+=1
	g.shoot(1,k)
	await create_timer(0.3).timeout
	await snap("drop")
	await create_timer(1.2).timeout
	await snap("pickup")
	await create_timer(1.5).timeout
	g.role(m,false,0)
	a.p=Vector2(2.8,9.05)
	a.yaw=PI
	app.yaw=0.32
	m.stop=1
	await snap("play")
	a.p=Vector2(-10,-3.5)
	m.stop=0
	app.yaw=PI/2
	await snap("grab")
	app.pause_game()
	await snap("pause")
	g.finish("delivered")
	await snap("done")
	app.lobby()
	for name in ["Noura","Yassine","Mehdi","Hayat","Meryem","Saad","Ines"]:g.enter(g.members.size()+1,name)
	app.net.local_only=false
	app.net.code="offline test"
	await snap("lobby")
	g.settings.guards=2
	app.start()
	g.seconds=69
	await snap("hunt")
	g.finish("caught")
	await snap("end8")
	app.home()
	app.join_page()
	await snap("join")
	app.quit_game()
