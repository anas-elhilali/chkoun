extends SceneTree
# Scripted walk through the real game. Reports hitches and camera / body jerk.
var app
var t=0.0
var rows=[]
var last_us=0
var out="before"
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	for a in OS.get_cmdline_user_args():out=a
	call_deferred("boot")
func boot():
	seed(11)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	app=load("res://Main.tscn").instantiate()
	root.add_child(app)
	app.focused=true
	app.train(false)
	app.net.game.settings.length=3
	last_us=Time.get_ticks_usec()
func key(k,on):
	var ev=InputEventKey.new()
	ev.physical_keycode=k
	ev.keycode=k
	ev.pressed=on
	Input.parse_input_event(ev)
var held=-1
func _process(dt):
	if app==null or not app.net:return false
	app.focused=true
	if app.ui.screen=="pause":app.ui.show_page("game")
	var g=app.net.game
	if g.phase!="play":return false
	g.seconds=80
	for m in g.members.values():
		if m.guard:m.cool=99
	t+=dt
	var now=Time.get_ticks_usec()
	var me=app.art.actors[app.follow].root.position if app.art.actors.size() else Vector3.ZERO
	rows.append([(now-last_us)/1000.0,app.art.cam.position,me,dt])
	last_us=now
	var step=int(t/1.3)
	if step!=held:
		held=step
		for k in [KEY_W,KEY_A,KEY_S,KEY_D,KEY_SHIFT]:key(k,false)
		if step%4!=3:key([KEY_W,KEY_W,KEY_D,0,KEY_W,KEY_A,KEY_W][step%7] if step%7!=3 else KEY_W,true)
		if step%3==1:key(KEY_SHIFT,true)
	app.yaw+=dt*0.55
	if t>18:
		var ft=[]
		var cj=0
		var worst=0.0
		var back=0
		for i in range(30,rows.size()):
			ft.append(rows[i][0])
			var d=(rows[i][1]-rows[i-1][1]).length()/maxf(0.001,rows[i][3])
			if d>14:cj+=1
			worst=maxf(worst,d)
		ft.sort()
		print(out," frames ",ft.size()," median ms ",ft[ft.size()/2]," 99% ",ft[int(ft.size()*0.99)]," worst ",ft[-1]," over25ms ",ft.filter(func(x):return x>25).size()," camera jumps ",cj," worst cam speed m/s ",worst)
		quit()
	return false
