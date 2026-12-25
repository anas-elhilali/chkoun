extends SceneTree
func _initialize():call_deferred("run")
func run():
	var w=preload("res://art.gd").new()
	root.add_child(w)
	w.add_child(w.cam)
	w.cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	w.cam.size=3.65
	w.cam.position=Vector3(0,4,12)
	w.cam.look_at(Vector3(0,.58,0))
	w.add_child(w.light)
	w.light.rotation_degrees=Vector3(-52,-28,0)
	w.light.shadow_enabled=true
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("f6daa4")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color.WHITE
	env.ambient_light_energy=.48
	w.cam.environment=env
	w.box(w,"bd966f",0,-.05,0,30,.1,30)
	preload("res://hunt_props.gd").build(w)
	var ids=[2002,2004,2007,2008,2001,2003,2005,2006]
	for i in 8:
		var a={"root":w.make_node(w,Vector3([-2.42,-1.18,.25,1.98][i%4],0,-2.1 if i<4 else 2.1))}
		w.show_form(a,ids[i])
		a.root.rotation.y=[.54,-.28,-.46,-1.15,-.23,.05,.2,-.44][i]
	for i in 6:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/lineup12.png")
	w.still.free()
	w.free()
	quit()
