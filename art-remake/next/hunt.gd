extends SceneTree
# What a courier sees: guard aiming, being shot, guard fumbling; then aiming down sights.
var app
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
var aiming=false
var side=PI/2-0.25
func _process(_dt):
	if aiming:
		app.yaw=side
		app.pitch=0.1
		app.focused=true
		if app.ui.screen=="pause":app.resume()
	return false
func snap(n):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../shots/hunt_"+n+".png")
func go():
	seed(3)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.train(false)
	var g=app.net.game
	g.seconds=90
	var me=g.members[1]
	var bot=g.members[-1]
	bot.ai=false
	for i in g.crowd.size():
		if not g.crowd[i].has("player"):g.crowd[i].p=Vector2(-9+0.6*(i%30),-15.4+0.7*(i/30));g.crowd[i].rest=60;g.crowd[i].path=[]
	var npc=0
	while g.crowd[npc].has("player"):npc+=1
	g.crowd[me.body].p=Vector2(4.2,14.5)
	g.crowd[me.body].yaw=-PI/2
	g.crowd[bot.body].p=Vector2(0.6,14.9)
	bot.look=PI/2
	g.crowd[npc].p=Vector2(2.5,13.9)
	bot.cool=0
	me.safe=0
	app.set_process_input(false)
	aiming=true
	await create_timer(0.7).timeout
	await snap("ready")
	g.shoot(-1,npc)
	await snap("fire")
	for i in 5:await process_frame
	await snap("fire2")
	await create_timer(1.75).timeout
	await snap("fumble")
	await create_timer(1.6).timeout
	g.over_why=""
	bot.cool=0
	g.crowd[me.body].p=Vector2(4.2,14.5)
	g.shoot(-1,me.body)
	await create_timer(0.22).timeout
	await snap("falling")
	await create_timer(0.8).timeout
	await snap("shot")
	g.over_why=""
	g.role(me,true,0)
	bot.guard=false
	g.role(bot,false,0)
	g.crowd[bot.body].p=Vector2(0.6,14.5)
	side=PI/2
	await create_timer(0.6).timeout
	app.pitch=0.0
	Input.action_release("ui_accept")
	var ev=InputEventMouseButton.new()
	ev.button_index=MOUSE_BUTTON_RIGHT
	ev.pressed=true
	Input.parse_input_event(ev)
	await create_timer(0.8).timeout
	await snap("sights")
	print("aiming at ",app.ui.mouse_target," wanted ",bot.body)
	print("result ",g.over_why," ",me.out)
	quit()
