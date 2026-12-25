extends SceneTree
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func go():
	seed(3)
	var art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	art.main_model.root.visible=false
	art.patrol.root.visible=false
	var row=[[0,1.0,false],[2,0.0,false],[6,0.0,false],[4,0.0,false],[1,0.0,false],[0,1.0,true],[0,1.6,false]]
	var cs=[]
	for i in 7:
		var c=art.character([0,3,4,2,1,5,6][i])
		c.root.position=Vector3((i-3)*1.0,0,8.6)
		c.root.rotation.y=0.6 if i%2 else -0.6
		cs.append(c)
	art.cam.position=Vector3(0,1.6,11.4)
	art.cam.look_at(Vector3(0,0.95,8.6))
	art.cam.fov=70
	for f in 27:
		for i in 7:art.animate(cs[i],0.033,row[i][1],row[i][0],i,0,row[i][2])
		art.update_fx(0.033)
		await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://")+"../shots/poses.png")
	art.cam.position=Vector3(-1.9,1.75,9.75)
	art.cam.look_at(Vector3(-1.95,1.55,8.6))
	for i in 7:cs[i].root.position=Vector3((i-5)*0.62,0,8.6);cs[i].root.rotation.y=0;art.animate(cs[i],0.5,0,0,0)
	for f in 4:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://")+"../shots/faces.png")
	quit()
