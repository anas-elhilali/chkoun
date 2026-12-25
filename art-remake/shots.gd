extends SceneTree
var art
var out="base"
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	for a in OS.get_cmdline_user_args():out=a
	call_deferred("render")
func snap(n):
	for i in 4:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://")+"../shots/"+out+"_"+n+".png")
func render():
	seed(7)
	art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	for i in 5:
		art.menu_view(0.016)
		await RenderingServer.frame_post_draw
	await snap("menu")
	var game=load("res://match.gd").new()
	game.enter(1,"Salma")
	game.enter(2,"Mehdi")
	game.start()
	var me=game.members[1].body
	game.crowd[me].p=Vector2(0,7.0)
	for i in 40:art.play_view(game.snapshot(1),0.05,0,0,me)
	await snap("play")
	art.cam.position=Vector3(-10,6.5,10)
	art.cam.look_at(Vector3(1,0.6,-1))
	art.cam.fov=70
	await snap("wide")
	art.clear_people()
	for i in 7:
		var c=art.character(i)
		c.root.position=Vector3((i-3)*1.15,0,8.9)
		c.root.rotation.y=0.35 if i%2 else -0.25
		art.animate(c,0.016,0,0,i)
	art.cam.position=Vector3(0,1.75,14.0 if false else 11.6)
	art.cam.look_at(Vector3(0,1.05,8.9))
	art.cam.fov=68
	await snap("cast")
	var t=Time.get_ticks_usec()
	for i in 60:await RenderingServer.frame_post_draw
	print("ms/frame ",(Time.get_ticks_usec()-t)/60000.0," draws ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," renderer ",RenderingServer.get_current_rendering_method())
	quit()
