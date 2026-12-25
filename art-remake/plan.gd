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
	a.cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	a.cam.size=29
	a.cam.position=Vector3(0,40,0.01)
	a.cam.look_at(Vector3.ZERO,Vector3(0,0,-1))
	for i in 5:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://")+"../shots/plan.png")
	var t=Time.get_ticks_usec()
	var app=load("res://main.gd")
	quit()
