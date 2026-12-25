extends SceneTree
# Regenerate the M-key plan from the same geometry the players see.
# Render without actors, with north at the top and a fixed 96 x 80 m extent.
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")

func go():
	var view=SubViewport.new()
	view.size=Vector2i(1536,1280)
	view.msaa_3d=Viewport.MSAA_4X
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	view.add_child(load("res://campus_map.glb").instantiate())
	var cam=Camera3D.new()
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect=Camera3D.KEEP_HEIGHT
	cam.size=80
	cam.position=Vector3(0,58,1.5)
	view.add_child(cam)
	cam.look_at(Vector3(0,0,1.5),Vector3.FORWARD)
	var env=Environment.new()
	cam.environment=env
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("124b50")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("e7ecf5")
	env.ambient_light_energy=0.39
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_white=3.2
	env.tonemap_exposure=0.86
	env.ssao_enabled=true
	env.ssao_radius=1.4
	env.ssao_intensity=3.0
	env.adjustment_enabled=true
	env.adjustment_saturation=1.14
	var light=DirectionalLight3D.new()
	view.add_child(light)
	light.rotation_degrees=Vector3(-63,-38,0)
	light.light_color=Color("ffe6c7")
	light.light_energy=1.12
	light.shadow_bias=0.02
	light.shadow_normal_bias=0.5
	light.shadow_enabled=true
	light.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
	light.directional_shadow_max_distance=68
	for i in 10:await RenderingServer.frame_post_draw
	var result=view.get_texture().get_image().save_png("res://campus_plan.png")
	print("Plan saved, status ",result)
	quit(result)

