extends SceneTree
# Single-process smoke test for the editor and the Windows package.
const Round=preload("res://match.gd")
const Network=preload("res://wire.gd")
const Stops=preload("res://stops.gd")
var failures=0
var checks=0
var app
func check(ok,what):
	checks+=1
	if not ok:
		failures+=1
		print("FAIL ",what)

func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("run")

func _process(_dt):
	if app and not app.closing:
		app.focused=true
		if app.ui.screen=="pause":app.resume()
	return false

func run():
	seed(3719)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	for frame in 12:await process_frame
	check(ProjectSettings.get_setting("application/config/version")=="0.14","version")
	check(app.ui.screen=="home","home")
	check(app.art.still.get_child_count()==2 and app.art.loot.size()==Round.item_count(),"campus")
	check(app.art.rig.skins.size()==7 and app.art.rig.clips.size()==9,"cast")
	check(app.audio.beds.size()==3,"campus audio")
	check(app.art.sign_text.size()==12,"two signs for each room")
	for lang in 2:
		app.language()
		for i in app.art.sign_text.size():
			check(app.art.sign_text[i].text==Stops.label(i/2,app.ui.ar_mode).to_upper(),"sign "+str(i))
	var older=Network.new()
	older.join("Guest","BHB3:old-room:"+"0".repeat(32))
	check(older.error.contains("FAC1") and older.attempts==0,"incompatible harbour invite")
	for guard in [false,true]:
		app.train(guard)
		app.net.game.seconds=95
		for frame in 24:await process_frame
		check(app.ui.screen=="game","offline game")
		check(app.art.first_person==guard and app.art.hands.visible==guard,"camera and hands")
		check(app.art.actors.size()==app.net.game.crowd.size() and app.art.actors.size()>10,"live crowd")
		check(app.art.cam.global_position.is_finite(),"camera position")
		check((app.art.actors[app.follow].skin==6)==guard,"character role")
		if not guard:
			app.net.action("uniform")
			app.net.action("banana")
			for frame in 5:await process_frame
			check(app.art.actors[app.follow].fake and app.art.actors[app.follow].orange.visible,"fake pistol")
			check(app.art.peel_nodes.size()>0,"peel model")
			for i in Round.STALLS.size():
				var near_door=Round.approach(i)
				var inside=2*Round.STALLS[i]-near_door
				check(Round.near(near_door)==i and Round.near(inside)==i,"two sides of door "+str(i))
				check(app.net.game.item_near(near_door)==i,"item in reach "+str(i))
		print("Played ",("guard" if guard else "thief")," with ",app.art.actors.size()," animated characters")
		app.home()
		for frame in 6:await process_frame
	print("LA FAC ",checks," checks, ",failures," failures")
	app.quit_game(1 if failures else 0)


