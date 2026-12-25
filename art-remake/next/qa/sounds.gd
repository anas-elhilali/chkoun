extends SceneTree
# Plays through the moments that should make noise and checks each one did.
var app
var bad=0
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func _process(_d):
	if app:
		app.focused=true
		if app.ui.screen=="pause" and not hold:app.resume()
	return false
var hold=false
func heard(list,what):
	for k in list:
		if k not in app.audio.played:
			bad+=1
			print("SILENT ",k," during ",what," heard ",app.audio.played)
	app.audio.played.clear()
func wait(s):await create_timer(s).timeout
func snap(n):
	for i in 4:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/"+n+".png")
func go():
	seed(5)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	var kept=app.audio.levels.duplicate()
	await wait(0.4)
	app.open_sound()
	await snap("sound_home")
	app.close_sound()
	app.train(false)
	var g=app.net.game
	g.seconds=90
	await wait(0.6)
	app.audio.played.clear()
	var me=g.members[1]
	var bot=g.members[-1]
	bot.ai=false
	var a=g.crowd[me.body]
	var b=g.crowd[bot.body]
	a.p=Vector2(-14,-13)
	b.p=Vector2(-14,-9)
	me.safe=0
	bot.cool=0
	var npc=0
	while g.crowd[npc].has("player"):npc+=1
	g.crowd[npc].p=Vector2(-14,-10.5)
	g.total=0
	me.runs=1
	g.total=1
	await wait(0.2)
	heard(["theft"],"theft")
	g.action(1,"smoke")
	a.p=g.approach(0)
	g.action(1,"change")
	await wait(0.2)
	heard(["spice_puff","clothes"],"spice and disguise")
	g.noise(a.p,0,true)
	g.noise(a.p,1,true)
	g.noise(a.p,2,true)
	await wait(0.2)
	heard(["whistle","counter","step"],"street cues")
	g.campus.until_next=0
	g.campus.deck.push_back("goal")
	await wait(0.2)
	heard(["cheer"],"goal")
	g.clouds.clear()
	a.p=Vector2(-14,-13)
	bot.cool=0
	g.shoot(-1,npc)
	await wait(0.6)
	heard(["shot","body_fall","gasp"],"someone else's shot")
	g.role(me,true,0)
	g.role(bot,false,0)
	bot.safe=0
	await wait(0.3)
	heard(["guard_sting"],"becoming a guard")
	npc=0
	while g.crowd[npc].has("player") or g.crowd[npc].down>0:npc+=1
	g.crowd[npc].p=a.p+Vector2(1.5,0)
	g.shoot(1,npc)
	await wait(0.7)
	heard(["heart_lost","gun_drop","body_fall","gasp"],"hitting a shopper")
	await wait(2.6)
	heard(["gun_pickup"],"gun back in hand")
	hold=true
	app.pause_game()
	app.open_sound()
	app.audio.set_level("Music",0.0)
	await snap("sound_pause")
	if not AudioServer.is_bus_mute(AudioServer.get_bus_index("Music")):bad+=1
	app.close_sound()
	await snap("pause_menu")
	hold=false
	me.tags=1
	g.finish("survived")
	await wait(0.4)
	heard(["round_win"],"winning")
	for k in kept:app.audio.set_level(k,kept[k])
	app.audio.keep()
	await wait(2.2)
	# These seven short feedback tones are synthesized by design.
	var missing=app.audio.spare.keys().filter(func(k):return k not in ["got","order","last","go","warn","urgent","me"])
	for key in ["music_menu","music_round","ambience_market"]:
		if not app.audio.beds.has(key):missing.append(key)
	print("SOUNDS problems ",bad," files missing ",missing," background tracks ",app.audio.beds.keys().map(func(k):return [k,app.audio.beds[k].node.playing,snappedf(app.audio.beds[k].now,0.01)]))
	app.quit_game(1 if bad or not missing.is_empty() else 0)
