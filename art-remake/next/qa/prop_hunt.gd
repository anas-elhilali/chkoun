extends SceneTree
const Round=preload("res://match.gd")
var app
var bad=0
func check(ok,label):
	if not ok:
		bad+=1
		print("FAIL ",label)
func _initialize():call_deferred("run")
func _process(_dt):
	if app and not app.closing:
		app.focused=true
		if app.ui.screen=="pause":app.resume()
	return false
func snap(label):
	if DisplayServer.get_name()=="headless":return
	for i in 5:await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/prop_"+label+".png")
func run():
	seed(734)
	var g=Round.new()
	g.enter(1,"Guard")
	g.enter(2,"Prop")
	for i in 4:g.cycle("mode")
	g.start()
	var h=g.members[1]
	var m=g.members[2]
	var a=g.crowd[m.body]
	check(g.mode==4 and g.snapshot(1).ready==12,"mode")
	var deck=[]
	for actor in g.crowd:
		if not actor.has("player"):deck.append(actor.form)
	for id in Round.FORMS:check(id in deck,"missing decoy "+str(id))
	g.action(2,"taunt")
	check(m.bonus==0,"no countdown taunt")
	var old=a.form
	g.action(2,"change")
	check(old!=a.form and g.snapshot(2).actors[m.body][10]==a.form,"change")
	g.step(27.1)
	check(g.snapshot(1).cues.size()>0 and g.total==0,"whistle")
	var before=m.score
	g.action(1,"taunt")
	g.action(2,"taunt")
	g.action(2,"taunt")
	check(h.bonus==0 and m.score==before+5 and g.snapshot(2).bonus==5,"bonus and cooldown")
	check(g.snapshot(1).cues.back()[3]==5,"guard hears taunt")
	for k in [6,7]:
		g.step(12.1)
		g.action(2,"taunt")
		check(g.snapshot(1).cues.back()[3]==k,"rotate taunt")
	g.crowd[h.body].p=g.approach(0)+Vector2(3,0)
	a.p=g.approach(0)+Vector2(1.9,0)
	for i in g.crowd.size():
		if i==m.body or i==h.body:continue
		g.crowd[i].p=a.p
		g.shoot(1,i)
		break
	check(h.hearts==2,"decoy")
	g.step(4)
	g.shoot(1,m.body)
	g.step(4)
	check(g.result=="caught" and h.won,"caught")
	g.start()
	g.step(120)
	check(g.result=="survived" and h.won,"survival")
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	for i in 8:await process_frame
	for key in ["zaghrouta","moped","atay"]:check(app.audio.clip(key)!=null,"audio "+key)
	app.practice()
	await snap("menu")
	for guard in [false,true]:
		app.train(guard,true)
		for i in 8:await process_frame
		var game=app.net.game
		game.seconds=game.length-1
		if not guard:
			game.crowd[game.members[1].body].form=2008
			app.net.action("taunt")
		for i in 10:await process_frame
		check(app.ui.st.mode==4 and app.ui.st.role==("seek" if guard else "hide"),"role")
		for id in Round.FORMS:
			check(app.art.loot.has(id),"mesh")
		for model in app.art.actors:
			if model.skin!=6:check(model.get("prop")!=null and not model.body.visible,"disguise")
		if guard:
			var me=app.art.actors[app.follow]
			var target=(app.follow+1)%app.art.actors.size()
			var model=app.art.actors[target]
			var p=game.approach(0)
			me.root.position=Vector3(p.x+3,0,p.y)
			model.root.position=Vector3(p.x+1.9,0,p.y)
			app.art.cam.position=me.root.position+Vector3.UP*1.65
			for id in Round.FORMS:
				app.art.show_form(model,id)
				app.art.cam.look_at(model.root.to_global(model.bounds.get_center()))
				check(app.art.pick(app.follow)==target,"crosshair "+str(id))
			for i in 12:await process_frame
		if not guard:
			var own=app.art.actors[app.follow]
			print("View ",own.form," ",own.root.position," ",app.art.cam.position," ",own.prop.is_visible_in_tree()," ",app.art.cam.unproject_position(own.root.position))
		await snap("guard" if guard else "hide")
		app.home()
		for i in 5:await process_frame
	print("PROP FAILURES ",bad)
	app.quit_game()

