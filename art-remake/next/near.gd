extends SceneTree
# Walk the player up to, through and past a shopper; nobody may vanish.
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func go():
	seed(5)
	var art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	var g=load("res://match.gd").new()
	g.enter(1,"A")
	g.enter(2,"B")
	g.start()
	var me=g.members[1].body
	var npc=(me+1)%g.crowd.size()
	while g.crowd[npc].has("player"):npc=(npc+1)%g.crowd.size()
	for i in g.crowd.size():
		if i!=me and i!=npc:g.crowd[i].p=Vector2(-9+0.4*(i%8),-9)
	g.crowd[npc].p=Vector2(2.0,6)
	g.crowd[npc].skin=2
	g.crowd[me].skin=3
	var hidden=0
	var low=1.0
	var out=ProjectSettings.globalize_path("res://")+"../shots/"
	for f in 150:
		var z=8.6-f*0.0255
		g.crowd[me].p=Vector2(2.22,z)
		g.crowd[me].yaw=PI
		g.crowd[me].speed=2.55
		art.play_view(g.snapshot(1),0.0166,0,0,me)
		if not art.actors[npc].root.visible or not art.actors[me].root.visible:hidden+=1
		low=minf(low,art.actors[npc].shown)
		if f in [84,101,125]:
			for i in 2:await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out+"near"+str(f)+".png")
	print("NEAR frames where someone vanished: ",hidden,"  most see-through the shopper got: ",low)
	quit()
