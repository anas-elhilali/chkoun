extends SceneTree
var app
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("render")
# Every page is captured in English and again, as name_ar, in Darija
func snap(page,both=true):
	for i in 10:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/"+page+".png")
	if not both:return
	speak(true)
	await snap(page+"_ar",false)
	speak(false)
func speak(darija):
	app.ui.ar_mode=darija
	if app.ui.screen!="game":app.ui.show_page(app.ui.screen)
func render():
	seed(1926)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	app.nickname="Amine"
	speak(false)
	for page in ["home","join","practice","settings","sound","help"]:
		app.ui.show_page(page)
		await snap("menu-"+page)
		print("Verified ", page)
	quit()
