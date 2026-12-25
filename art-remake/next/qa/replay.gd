extends SceneTree

func _initialize():
	call_deferred("run")

func snap(label):
	for i in 4:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../shots/"+label+".png")

func run():
	seed(421)
	var app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.set_process(false)
	app.net=app.Network.new()
	app.ui.is_host=true
	app.net.host("Yassine",false)
	var g=app.net.game
	g.enter(2,"Salma")
	g.settings.mode=2
	g.start()
	g.seconds=g.length-1
	var cop=g.crowd[g.members[1].body]
	var m=g.members[2]
	var thief=g.crowd[m.body]
	thief.p=g.approach(0)
	for i in 110:
		g.control(2,Vector2.ZERO,true,false,false,g.bearing(g.item_position(0)-thief.p))
		g.step(0.033)
	for i in 36:
		thief.p=Vector2(0,14)
		g.control(2,Vector2.RIGHT,false,false,true)
		g.step(0.033)
	cop.p=Vector2(3,16)
	thief.p=Vector2(1,14)
	g.campus.start(g,"photo")
	var npc=g.crowd.filter(func(a):return not a.has("player"))[0]
	for i in 125:
		npc.p=Vector2(-1,14)
		g.control(2,Vector2.ZERO,false,true)
		g.step(0.033)
	g.shoot(1,g.crowd.find(npc))
	g.finish("survived")
	assert(g.highlight.reveal==m.body and g.awards.all(func(row):return row[1]>0))
	print(g.awards," ",g.highlight.kind," ",g.highlight.reveal)
	app._process(0.016)
	for i in 169:app.show_frame(0.033)
	await snap("replay")
	app.show_frame(2)
	await snap("awards")
	app.ui.toggle_awards()
	app.replay()
	app.results()
	app.start()
	app._process(0.016)
	print("Rematch ",app.ui.screen," ",g.awards)
	quit()
