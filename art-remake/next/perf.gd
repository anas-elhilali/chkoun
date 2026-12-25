extends SceneTree
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func go():
	seed(7)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	var art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	var game=load("res://match.gd").new()
	game.settings.density=2
	game.enter(1,"A")
	game.enter(2,"B")
	game.start()
	# Enter play so snapshot() uses the chosen viewpoint instead of the guard countdown.
	game.seconds=game.length-1
	var me=game.members[1].body
	game.crowd[me].p=Vector2(0,9.5)
	var env
	for c in art.get_children():
		if c is WorldEnvironment:env=c.environment
	for v in ["full","no ssao","no ssao+shadow2k soft low","no msaa too","no shadow"]:
		if v=="no ssao":env.ssao_enabled=false
		if v.contains("2k"):
			RenderingServer.directional_shadow_atlas_set_size(2048,true)
			RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)
		if v=="no msaa too":root.msaa_3d=Viewport.MSAA_DISABLED
		if v=="no shadow":art.light.shadow_enabled=false
		for i in 20:
			art.play_view(game.snapshot(1),0.016,0,0,me)
			await process_frame
		var t=Time.get_ticks_usec()
		for i in 150:
			art.play_view(game.snapshot(1),0.016,0,0,me)
			await process_frame
		print(v," ms ",(Time.get_ticks_usec()-t)/150000.0," tris ",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	quit()
