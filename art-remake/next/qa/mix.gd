extends SceneTree
# Records what a player hears: 5 s menu, 8 s of play, then single effects over the background.
var app
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func _process(_d):
	if app:
		app.focused=true
		if app.ui.screen=="pause":app.resume()
	return false
func go():
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	var rec=AudioEffectRecord.new()
	AudioServer.add_bus_effect(0,rec)
	rec.set_recording_active(true)
	var t0=Time.get_ticks_msec()
	var mark=func(n):print("MARK ",n," ",(Time.get_ticks_msec()-t0)/1000.0)
	mark.call("menu")
	await create_timer(5).timeout
	app.train(false)
	app.net.game.seconds=95
	for m in app.net.game.members.values():m.ai=false
	mark.call("play")
	await create_timer(7).timeout
	for k in ["step","counter","cheer","shot","gasp","whistle","parcel_pickup","parcel_deliver","gun_drop","heart_lost","guard_sting","ui_click"]:
		mark.call(k)
		app.sfx(k,0,0.4 if k=="step" else 1.0)
		await create_timer(1.6).timeout
	mark.call("end")
	rec.set_recording_active(false)
	rec.get_recording().save_to_wav("res://../qa/mix.wav")
	app.quit_game()
