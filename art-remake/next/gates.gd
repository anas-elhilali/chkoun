extends SceneTree
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func go():
	var a=load("res://art.gd").new()
	root.add_child(a)
	a.build()
	a.main_model.root.visible=false
	a.patrol.root.visible=false
	for v in [["gate",Vector3(-3.4,1.9,-6.6),Vector3(-5.4,2.3,-14)],["shops",Vector3(-2.5,2.6,1.5),Vector3(-12,2.9,1.0)],["east",Vector3(3.5,2.6,-0.5),Vector3(12,2.9,-1.0)],["cafe",Vector3(0,2.6,3.4),Vector3(0,2.7,12)]]:
		a.cam.position=v[1]
		a.cam.look_at(v[2])
		a.cam.fov=70
		for i in 4:
			a.update_fx(0.1)
			await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://")+"../shots/"+v[0]+".png")
	quit()
