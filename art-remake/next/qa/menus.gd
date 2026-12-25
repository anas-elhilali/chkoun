extends SceneTree
var app
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("run")

func snap(label):
	for i in 5:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/menu_"+label+".png")

func run():
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	app.nickname="Amine"
	var ui=app.ui
	ui.ar_mode=false
	app.home()
	await snap("home")
	app.practice()
	await snap("solo")
	app.how_to()
	await snap("help")
	ui.ar_mode=true
	app.home()
	await snap("home_ar")
	app.how_to()
	await snap("help_ar")
	app.practice()
	ui.mode_buttons[1].pressed.emit()
	ui.form.get_child(4).button_pressed=true
	ui.form.get_child(4).pressed.emit()
	await snap("props_ar")
	ui.form.get_child(5).pressed.emit()
	assert(app.net.game.duel and app.net.game.mode==4)
	await create_timer(0.3).timeout
	app.home()
	ui.ar_mode=false
	app.practice()
	ui.mode_buttons[0].pressed.emit()
	ui.form.get_child(3).pressed.emit()
	ui.form.get_child(5).pressed.emit()
	assert(not app.net.game.duel and app.net.game.mode==1)
	await create_timer(0.5).timeout
	app.lobby()
	var g=app.net.game
	for nick in ["Noura","Yassine","Mehdi","Hayat","Meryem","Saad","Ines"]:g.enter(g.members.size()+1,nick)
	app.net.local_only=false
	app.net.code="offline test"
	await create_timer(0.3).timeout
	await snap("lobby")
	for i in [0,2,3,4,5,1,4]:
		ui.mode_buttons[i].pressed.emit()
		await create_timer(0.15).timeout
		assert(g.settings.mode==i and ui.mode_buttons[i].button_pressed)
		assert(ui.choices[1].visible==(i in [4,5]))
	ui.ar_mode=true
	ui.show_page("room")
	await snap("lobby_ar")
	print("PASS solo roles, modes and lobby time controls")
	app.quit_game()
