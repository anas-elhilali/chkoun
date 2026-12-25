extends SceneTree
# Side-on contact sheet: each column is a moment, each row a different motion.
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func go():
	var art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	art.still.visible=false
	art.main_model.root.visible=false
	art.patrol.root.visible=false
	for w in art.passers:w.model.root.visible=false
	for w in art.stands:w.root.visible=false
	for w in art.drops:w.visible=false
	var floor_node=MeshInstance3D.new()
	floor_node.mesh=PlaneMesh.new()
	floor_node.mesh.size=Vector2(60,60)
	floor_node.position.y=0.0
	root.add_child(floor_node)
	var out=ProjectSettings.globalize_path("res://")+"../shots/"
	for job in [["walk_kid",3,2.55],["walk_robe",0,2.55],["run_kid",3,5.2],["run_robe",2,5.2],["walk_front",1,2.55],["run_guard",6,5.4]]:
		var group=[]
		for k in 8:
			var c=art.character(job[1])
			c.root.position=Vector3((k-3.5)*1.25,0,0)
			c.root.rotation.y=0.3 if job[0]=="walk_front" else (PI/2 if job[0]!="run_guard" else PI*0.8)
			c.cycle=0.0
			for n in 90:art.animate(c,0.0166,job[2],0,0)
			var goal=ceilf(c.cycle/TAU)*TAU+TAU+k*TAU/8
			while c.cycle<goal:art.animate(c,0.002,job[2],0,0)
			group.append(c)
		art.cam.position=Vector3(0,1.15,9.0)
		art.cam.look_at(Vector3(0,0.95,0))
		art.cam.fov=33
		for i in 3:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image()
		img.crop(1280,720)
		img=img.get_region(Rect2i(0,170,1280,380))
		img.save_png(out+job[0]+".png")
		for c in group:c.root.free()
	quit()
