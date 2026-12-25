extends SceneTree
var app
func _initialize():call_deferred("run")
func run():
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	app.practice()
	app.ui.mode_buttons[2].pressed.emit()
	app.ui.start_solo()
	var g=app.net.game
	g.seconds=90
	for frame in 10:await process_frame
	assert(g.mode==5 and g.members.size()==4)
	var id=g.members[1].body
	var draw=InputEventKey.new()
	draw.physical_keycode=KEY_1
	draw.pressed=true
	var skin=app.art.actors[id].skin
	app.pitch=-0.20
	app._input(draw)
	for frame in 10:await process_frame
	var actor=app.art.actors[id]
	assert(not app.art.first_person and not app.art.hands.visible)
	assert(is_equal_approx(app.pitch,-0.20) and actor.skin==skin and skin!=6)
	assert(actor.gun!=null and actor.gun.visible)
	var target=g.members[-1].body
	g.crowd[id].p=Vector2(0,14)
	g.crowd[target].p=Vector2(0.52,9)
	for m in g.members.values():m.ai=false
	app.yaw=0
	for frame in 5:await process_frame
	for frame in 30:app.art.play_view(g.snapshot(1),0.033,0,-0.20,id)
	app.ui.mouse_target=app.art.pick(id)
	assert(app.ui.mouse_target==target)
	var click=InputEventMouseButton.new()
	click.button_index=MOUSE_BUTTON_LEFT
	click.pressed=true
	app._input(click)
	assert(g.members[1].score==10)
	for frame in 5:await process_frame
	assert(not app.art.hands.visible and app.art.kick==0)
	app._input(draw)
	for frame in 10:await process_frame
	assert(not app.art.first_person and app.art.actors[id].gun==null)
	g.finish("score")
	for frame in 10:await process_frame
	app.results()
	for frame in 10:await process_frame
	print("PASS Free for All menu, camera, gun and results")
	app.quit_game()
