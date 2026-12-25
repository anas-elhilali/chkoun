extends SceneTree
const Net=preload("res://wire.gd")
const Rules=preload("res://match.gd")
var server=Net.new()
var app
var stage=0
var t0=0
var tc=0
var saved=false
var prop=-1
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("boot")
func boot():
	seed(710)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	server.host("Host",false)
	server.key="0123456789abcdef0123456789abcdef"
	server.server.listen(0,"127.0.0.1")
	app.net=Net.new()
	app.net.dial("Sara","ws://127.0.0.1:"+str(server.server.get_local_port())+"/campus",server.key)
	app.ui.show_page("wait")
	t0=Time.get_ticks_msec()
func set_key(key,value):
	var ev=InputEventKey.new()
	ev.physical_keycode=key
	ev.keycode=key
	ev.pressed=value
	Input.parse_input_event(ev)
func end(ok):
	print("Guest game interface ",ok," stage ",stage)
	app.quit_game(0 if ok else 1)
	app=null
	server.close()
	return false
func snap(page):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/"+page+".png")
func _process(dt):
	if app==null:return false
	server.poll(dt)
	if app.ui.screen=="pause":
		print("Another window took the focus, resuming")
		app.focused=true
		app.resume()
	var g=server.game
	var t=Time.get_ticks_msec()
	if t-t0>31000:return end(false)
	if stage==0 and app.ui.screen=="room":
		g.settings.mode=2
		g.start()
		g.seconds=87
		g.crowd[g.members[2].body].p=g.approach(0)+Vector2(1.9,0)
		g.crowd[g.members[1].body].p=g.approach(0)+Vector2(3,0)
		stage=1
	elif stage==1 and app.ui.screen=="game":
		app.yaw=PI/2
		set_key(KEY_W,true)
		stage=2
	elif stage==2 and g.crowd[g.members[2].body].p.x < g.approach(0).x+0.4:
		set_key(KEY_W,false)
		set_key(KEY_E,true)
		stage=3
	elif stage==3:
		if app.ui.st.hold>48 and not saved:
			saved=true
			snap("counter")
		if app.ui.st.total==1 and app.ui.st.runs==1:
			print("Guest walked to library and stole with W and E")
			stage=4
	elif stage==4 and g.total>0:
		set_key(KEY_E,false)
		for i in range(6,g.item_count()):
			if g.props[i-6][0]=="plaza_bench":
				prop=i
				break
		var a=g.crowd[g.members[2].body]
		a.p=g.item_position(prop)+Vector2(0,1.32)
		a.vel=Vector2.ZERO
		app.yaw=0
		app.pitch=0.35
		tc=t
		stage=41
	elif stage==41 and t-tc>800:
		if app.ui.goal!=prop:
			var wheel=InputEventMouseButton.new()
			wheel.button_index=MOUSE_BUTTON_WHEEL_DOWN
			wheel.pressed=true
			app._input(wheel)
			return false
		snap("bench-before")
		set_key(KEY_E,true)
		stage=42
	elif stage==42 and app.ui.st.total==2:
		set_key(KEY_E,false)
		tc=t
		stage=43
	elif stage==43 and t-tc>950:
		if prop not in g.taken or prop not in app.ui.st.taken:return end(false)
		for part in app.art.loot[prop].parts:
			if part.node.visible:return end(false)
		snap("bench-after")
		print("Guest selected and stole plaza bench. Mesh removed on client.")
		stage=44
		tc=t
	elif stage==44 and t-tc>250:
		g.finish("survived")
		stage=5
	elif stage==5 and app.ui.screen=="end":
		g.start()
		g.seconds=89
		g.members[2].cool=0
		g.crowd[g.members[1].body].p=Vector2(-8,6.5)
		g.crowd[g.members[2].body].p=Vector2(-8,11.8)
		g.crowd[g.members[2].body].yaw=PI
		stage=6
	elif stage==6 and app.ui.screen=="game" and app.ui.st.role=="seek":
		app.yaw=0
		app.pitch=0.14
		set_key(KEY_TAB,true)
		tc=t
		stage=7
	elif stage==7 and t-tc>200:
		snap("guide")
		set_key(KEY_TAB,false)
		set_key(KEY_R,true)
		tc=t
		stage=8
	elif stage==8 and t-tc>1500 and app.ui.st.wqef:
		set_key(KEY_R,false)
		snap("wqef")
		stage=9
	elif stage==9 and app.ui.mouse_target==g.members[1].body:
		var ev=InputEventMouseButton.new()
		ev.pressed=true
		ev.button_index=MOUSE_BUTTON_LEFT
		app._input(ev)
		stage=10
	elif stage==10 and app.ui.screen=="end":
		print("Wqef, followed by an aimed click, caught the other player")
		return end(app.ui.st.result=="caught")
	return false
