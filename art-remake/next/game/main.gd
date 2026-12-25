extends Node3D
const Graphics=preload("res://art.gd")
const Interface=preload("res://ui.gd")
const Network=preload("res://wire.gd")
const Rules=preload("res://match.gd")
var art=Graphics.new()
var ui=Interface.new()
var net
var nickname=""
var previous_code=""
var message=""
var yaw=0.0
var pitch=0.0
var follow=0
var send_in=0.0
var previous_list=0
var last_campus=""
var photo_taken=false
var last_clock=0
var audio=preload("res://sound.gd").new()
var last_move=Vector2.ZERO
var was_use=false
var wheel_step=0
var pinned=-1
var held_item=-1
var was_space=false
var focused=true
var voice=preload("res://voice.gd").new()
var last_cue=0
var last_role=""
var active_round=-1
var free_yaw=0.0
var freelook=false
var quality=2
var slow_time=0.0
var warm=0.0
var foot_clock=0.0
var matches=0
var was_ready=0
var prev_safe=false
var prev_change=0
var shot_wait=0.0
var prev_hearts=0
const SETTINGS_FILE="user://settings.cfg"
var sensitivity=1.0
var chosen_quality=-1 # -1 until the player picks one with F10
var prev_tags=0
var prev_by=""
var prev_runs=0
var prev_total=0
var prev_news=""
var near_disguise=false
# Note sequences for the event sounds
const TUNES={"got":[1320,1976],"go":[523,523,1047],"warn":[880,0,880],"urgent":[1175,0,1175,0,1175],"me":[220,147,98]}
const TUNE_LENGTH={"got":0.2,"go":0.6,"warn":0.45,"urgent":0.6,"me":0.7}
var prev_smoke=0
var prev_gun=0.0

func _ready():
	DisplayServer.window_set_min_size(Vector2i(854,480))
	get_tree().auto_accept_quit=false
	add_child(art)
	art.build()
	var layer=CanvasLayer.new()
	add_child(layer)
	layer.add_child(ui)
	ui.app=self
	add_child(audio)
	add_child(voice)
	prepare_sounds()
	load_settings()
	# Integrated graphics cannot hold High, so they start on Low until F10 says otherwise
	var level=chosen_quality
	if level<0:level=0 if RenderingServer.get_video_adapter_type()==RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU else 2
	if level!=quality:set_quality(level)
	ui.show_page("home")
	art.menu_view(0)

# Anything missing, broken or of the wrong type keeps its default.
func load_settings():
	var file=ConfigFile.new()
	if file.load(SETTINGS_FILE)!=OK:return
	var v=file.get_value("player","nickname","")
	if v is String:nickname=v.left(16)
	v=file.get_value("player","darija",false)
	if v is bool:ui.ar_mode=v
	v=file.get_value("player","sensitivity",1.0)
	if (v is float or v is int) and is_finite(v):sensitivity=clampf(v,0.2,3.0)
	v=file.get_value("player","quality",-1)
	if v is int and v>=0:chosen_quality=mini(v,2)

func save_settings():
	var file=ConfigFile.new()
	for pair in [["nickname",nickname],["darija",ui.ar_mode],["sensitivity",sensitivity],["quality",chosen_quality]]:file.set_value("player",pair[0],pair[1])
	file.save(SETTINGS_FILE)

# Steps graphics down when this PC cannot hold a smooth picture. F10 cycles by hand.
func set_quality(level):
	quality=level
	slow_time=0.0
	art.set_quality(level)

func watch_speed(delta):
	warm+=delta
	if warm<4.0 or not focused or quality==0:return
	slow_time=slow_time+delta if delta>0.0215 else maxf(0.0,slow_time-delta*1.5)
	if slow_time>2.5:
		set_quality(quality-1)
		warm=1.0

# Built-in tones stand in for any sound file that is missing
func prepare_sounds():
	for row in [["ui_click","click"],["theft","chime"],["rescue","chime"],["shot","shot"],["gun_drop","drop"],["gun_pickup","click"],["body_fall","hit"],["step","step"],["whistle","whistle"],["counter","clink"],["cheer","cheer"],["heart_lost","hit"],["guard_sting","call"],["round_win","chime"],["round_lose","hit"]]:
		if audio.clip(row[0])==null:audio.spare[row[0]]=make_sound(row[1],0.0)
	# Tones for the moments that have no recording
	for kind in TUNES:audio.spare[kind]=make_sound(kind,0.0)

func make_sound(kind,pan):
	var sample=AudioStreamWAV.new()
	sample.format=AudioStreamWAV.FORMAT_16_BITS
	sample.mix_rate=22050
	var data=PackedByteArray()
	var notes=TUNES.get(kind,[])
	var duration=TUNE_LENGTH.get(kind,{"click":0.066,"chime":0.23,"hit":0.27,"cheer":0.74,"step":0.105,"whistle":0.57,"clink":0.21,"call":0.3,"shot":0.46,"drop":0.62}.get(kind,0.15))
	var n=int(duration*22050)
	sample.stereo=true
	data.resize(n*4)
	var phase=0.0
	var dull=0.0
	var random=RandomNumberGenerator.new()
	for i in n:
		var u=i/float(n)
		var hz={"click":600-390*u,"chime":880+800*u,"hit":245-171*u,"cheer":350+450*u,"step":104-52*u,"whistle":1310+320*sin(u*4.1)+sin(u*39)*36,"clink":1480-240*u,"call":390+120*sin(6*u),"shot":170-120*u,"drop":2100+340*sin(u*31)}.get(kind,440.0)
		phase+=TAU*hz/22050
		var v=sin(phase)*0.65+sin(phase*2.03)*0.23+random.randf_range(-0.12,0.12)
		if kind=="cheer":v=sin(phase)*0.3+random.randf_range(-0.64,0.64)
		if kind=="shot":
			# A crack, then a low thump that rolls away
			dull=lerpf(dull,random.randf_range(-1,1),lerpf(0.85,0.08,minf(1,u*3.2)))
			v=dull*(2.6*exp(-u*9)+0.9)+sin(phase)*1.3*exp(-u*7)
		if kind=="drop":
			# Metal on stone, bouncing twice
			var hit=u if u<0.42 else (u-0.42 if u<0.7 else u-0.7)
			v=(sin(phase)*0.5+sin(phase*1.47)*0.4+random.randf_range(-0.4,0.4)*exp(-hit*60))*exp(-hit*16)*(1.4 if u<0.42 else 1.0)*(1.0 if u>0.0 else 0.0)
		var amp=v*7050*minf(1,u*40)*pow(1-u,1.7)
		if notes.size():
			var at=u*notes.size()
			var note=notes[int(at)]
			var part=at-int(at)
			phase+=TAU*(note-hz)/22050
			v=sin(phase)*0.65+sin(phase*2.0)*0.2
			# Being shot is a falling thud with grit in it
			if kind=="me":v+=random.randf_range(-0.7,0.7)*exp(-u*9)
			amp=v*7050*minf(1,part*30)*pow(1-part,0.8)*float(note>0)
		data.encode_s16(i*4,int(clampf(amp*(1.0-pan),-32000,32000)))
		data.encode_s16(i*4+2,int(clampf(amp*(1.0+pan),-32000,32000)))
	sample.data=data
	return sample

func sfx(kind,pan=0.0,volume=1.0,pitch=1.0):
	audio.play(kind,pan,volume,pitch)

func _notification(what):
	if what==NOTIFICATION_WM_CLOSE_REQUEST:quit_game()
	if what==NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		focused=false
		if is_instance_valid(ui) and ui.screen=="game":pause_game()
	if what==NOTIFICATION_WM_WINDOW_FOCUS_IN:focused=true

func _exit_tree():
	if net:net.close()

var closing=false
func quit_game(code=0):
	if closing:return
	closing=true
	set_process(false)
	set_process_input(false)
	ui.process_mode=Node.PROCESS_MODE_DISABLED
	save_settings()
	audio.keep()
	voice.reset()
	if net:net.close()
	audio.shutdown()
	# Let the audio thread release its last mixed buffers before the engine exits.
	await get_tree().create_timer(0.22).timeout
	get_tree().quit(code)

func home():
	active_round=-1
	voice.reset()
	if net:net.close()
	net=null
	art.clear_people()
	ui.st={}
	ui.clear_news()
	ui.show_page("home")

func language():
	ui.ar_mode=not ui.ar_mode
	save_settings()
	ui.show_page(ui.screen)

func settings():ui.show_page("settings")

func options(on):
	ui.options=on
	ui.show_page("pause")

func how_to():ui.show_page("help")

func nick():
	return "Guest" if nickname.strip_edges().is_empty() else nickname.strip_edges()

func host():
	save_settings()
	net=Network.new()
	ui.is_host=true
	message=ui.t("Opening a room for friends. Keep this game open while they play.","Kan7ello salon. Khlli l'jeu me7loul mlli s7abk kayle3bo.")
	ui.show_page("wait")
	net.host(nick(),true)

func practice():ui.show_page("practice")

func practice_reset():
	home()
	practice()

func train(guard,props=false,ffa=false):
	save_settings()
	net=Network.new()
	ui.is_host=true
	net.host(nick(),false)
	net.game.duel=not guard and not ffa
	net.game.settings.first=1 if guard else 2
	net.game.settings.mode=Rules.FFA if ffa else (Rules.PROP_HUNT if props else Rules.CATCH)
	start()

func join_page():ui.show_page("join")

func paste():
	ui.invite.text=DisplayServer.clipboard_get().strip_edges()
	ui.invite.caret_column=ui.invite.text.length()

func join_game():
	save_settings()
	previous_code=ui.invite.text.strip_edges()
	ui.is_host=false
	net=Network.new()
	message=ui.t("Connecting to campus. A new room can take a few seconds to appear.","Kandekhlo l la fac. Tsenna chwia.")
	ui.show_page("wait")
	net.join(nick(),previous_code)

func start():
	if net and net.hosting:
		net.game.start()
		net.send_in=0

func lobby():
	if net and net.hosting:
		net.game.lobby()
		net.send_in=0

func option(k):
	net.game.cycle(k)
	net.send_in=0

func copy_invite():
	if net and net.code:
		DisplayServer.clipboard_set(net.code)
		announce(ui.t("Invite copied! Send it privately to your friends.","Copié! Sifto ghir l s7abk."))

func announce(text):ui.say(text)

func open_sound():
	if ui.screen=="pause":
		ui.sound_open=true
		ui.show_page("pause")
	else:ui.show_page("sound")

func close_sound():
	audio.keep()
	ui.sound_open=false
	ui.show_page("pause" if ui.screen=="pause" else "home")

func resume():
	ui.sound_open=false
	ui.show_page("game")
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func pause_game():
	ui.options=false
	ui.show_page("pause")
	if net:net.move(Vector2.ZERO,false,false)

func switch_target(st):
	for i in st.actors.size():
		follow=(follow+1)%st.actors.size()
		if st.actors[follow][4] not in [3,8]:break

func _input(ev):
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode==KEY_ESCAPE:
			match ui.screen:
				"game":pause_game()
				"replay":results()
				"pause":
					if ui.sound_open:close_sound()
					elif ui.options:options(false)
					else:resume()
				"sound":close_sound()
				"join","wait","error","help","practice","settings":home()
			return
		if ev.keycode==KEY_F11:
			var win=DisplayServer.window_get_mode()
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if win==DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
		if ev.keycode==KEY_F10:
			set_quality((quality+2)%3)
			chosen_quality=quality
			save_settings()
			warm=-600.0
			announce(ui.t("Graphics: ","Tsawer: ")+[ui.t("Low","Khfif"),ui.t("Medium","Wasat"),ui.t("High","3ali")][quality])
		if ev.keycode==KEY_F8:
			audio.muted=not audio.muted
			audio.apply()
			announce(ui.t("Muted (friends' voices stay on)","Sawt mtfi (s7abk ba9i kaytsm3o)") if audio.muted else ui.t("Sound on","Sawt khddam"))
		if ev.keycode==KEY_F9:
			voice.enabled=not voice.enabled
			announce(ui.t("Voice on","Sawt khddam") if voice.enabled else ui.t("Voice off","Sawt mtfi"))
	if ui.screen!="game" or not net:return
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_1:net.action("draw" if ui.st.mode==Rules.FFA else "hello")
			KEY_2:net.action("price")
			KEY_3:net.action("goal")
	if ev is InputEventKey and ev.pressed and not ev.echo and ui.st.role=="seek":
		if ev.physical_keycode==KEY_R:net.action("call")
		if ev.physical_keycode==KEY_G and ui.mouse_target>=0:net.mark(ui.mouse_target)
	if ev is InputEventKey and ev.pressed and not ev.echo and ui.st.role=="hide":
		match ev.physical_keycode:
			KEY_G:
				net.action("taunt" if ui.st.mode==Rules.PROP_HUNT else "decoy")
			KEY_Y:net.action("swap")
			KEY_H:net.action("surrender")
			KEY_B:net.action("banana")
			KEY_U:net.action("uniform")
			KEY_R:net.action("smoke")
			KEY_F:
				if ui.st.mode!=Rules.PROP_HUNT and not near_disguise:announce(ui.t("Change clothes at a marked door","Bddel 7wayjek 7da chi bab"))
				else:net.action("change")
			KEY_X:net.action("blend")
	if ev is InputEventMouseMotion:
		# Slower while looking down the sights
		var aim_speed=(lerpf(1.0,0.55,art.zoom) if art.first_person else 1.0)*sensitivity
		yaw-=ev.relative.x*0.0033*aim_speed
		pitch=clampf(pitch+ev.relative.y*(0.0033 if art.first_person else 0.0027)*aim_speed,-1.25 if art.first_person else -0.36,1.2 if art.first_person else 0.71)
	if ev is InputEventMouseButton and ev.pressed and ui.st.role=="hide":
		if ev.button_index==MOUSE_BUTTON_WHEEL_UP:wheel_step=-1
		if ev.button_index==MOUSE_BUTTON_WHEEL_DOWN:wheel_step=1
	if ev is InputEventMouseButton and ev.pressed and ev.button_index==MOUSE_BUTTON_LEFT:
		if ui.st.role=="watch":switch_target(ui.st)
		elif ui.st.role=="seek" and ui.st.ready==0 and ui.st.get("slip",0)==0 and ui.st.penalty==0 and ui.st.cool==0 and shot_wait<=0:
			shot_wait=0.95
			if art.first_person:art.own_shot(ui.mouse_target)
			sfx("shot",0,1.0)
			# The target was picked through the camera, so a shot at it goes where the camera looks
			var shot_pitch=pitch if art.first_person else asin(clampf(art.cam.global_basis.z.y,-1,1))
			net.shoot(ui.mouse_target,wrapf((free_yaw if freelook and ui.mouse_target<0 else yaw)+PI,-PI,PI),shot_pitch)

func held(a,b):
	return float(Input.is_physical_key_pressed(a) or Input.is_key_pressed(b))

# Only send a preference. The host rechecks reach, facing, sight and availability.
func pick_item(st,p,forward,using):
	if st.role!="hide":
		pinned=-1
		held_item=-1
		return -1
	if using and was_use and held_item>=0:
		return held_item if held_item not in st.taken and Rules.in_reach(p,held_item,forward) else -1
	var best=INF
	var choice=-1
	var choices=[]
	var cam=art.cam
	var mid=get_viewport().get_visible_rect().size*0.5
	for i in Rules.candidates(p):
		if i in st.taken or not Rules.in_reach(p,i,forward):continue
		var pos=Rules.item_center(i)-Vector3.UP*float(st.drops.get(str(i),0))
		if cam.is_position_behind(pos):continue
		var screen=cam.unproject_position(pos)
		if not get_viewport().get_visible_rect().has_point(screen):continue
		choices.append(i)
		var score=screen.distance_to(mid)+p.distance_to(Rules.item_position(i))*12.0
		if score<best:
			choice=i
			best=score
	if pinned not in choices:pinned=-1
	if wheel_step!=0 and not choices.is_empty():
		var current=choices.find(pinned if pinned>=0 else choice)
		pinned=choices[posmod(current+wheel_step,choices.size())]
	wheel_step=0
	if pinned>=0:choice=pinned
	held_item=choice if using else -1
	return choice

func play(st,dt):
	if active_round!=int(st.round) or ui.screen not in ["game","pause"]:
		active_round=int(st.round)
		pinned=-1
		held_item=-1
		art.populate(st.actors)
		follow=maxi(0,int(st.body))
		yaw=atan2(st.actors[follow][0],st.actors[follow][1])
		pitch=0.045
		if st.mode==Rules.PROP_HUNT and st.role=="hide":
			# Pick an unobstructed starting view before handing over mouse control.
			var origin=Vector2(st.actors[follow][0],st.actors[follow][1])*.01
			var initial=yaw
			var best_room=0.0
			for turn in [0,1,-1,2,-2,3,-3,4]:
				var angle=initial+turn*PI/4
				var room=art.camera_want(origin,angle,4.35,pitch)
				if room>best_room:
					best_room=room
					yaw=angle
				if room>=4:break
		last_campus=""
		freelook=false
		last_clock=0
		last_cue=0
		last_role=st.role
		prev_hearts=int(st.hearts)
		prev_smoke=int(st.smoke)
		prev_change=int(st.change)
		prev_gun=0.0
		ui.hurt=0.0
		ui.hit=0.0
		shot_wait=0.0
		was_ready=st.ready
		prev_tags=int(st.get("tags",0))
		prev_by=st.get("by","")
		prev_runs=int(st.get("runs",0))
		prev_total=int(st.total)
		prev_news=""
		ui.clear_news()
		if focused:resume()
		else:pause_game()
	if st.role=="watch" and st.actors[follow][4]==3:switch_target(st)
	if st.body>=0:follow=int(st.body)
	shot_wait-=dt
	# Free for All uses the same shoulder camera with or without a pistol.
	var guard_view=st.role=="seek" and st.mode!=Rules.FFA
	if art.first_person!=guard_view:
		art.first_person=guard_view
		pitch=0.045
	var pos=st.actors[follow]
	var dir=Vector2.ZERO
	var use=false
	var cheer=false
	var run=false
	var lean=0
	var talk=false
	art.focus=false
	if ui.screen=="game" and focused and st.role!="watch":
		if Input.is_key_pressed(KEY_ALT):
			if not freelook:free_yaw=yaw
			freelook=true
		elif freelook:
			yaw=free_yaw
			freelook=false
		var dx=held(KEY_D,KEY_RIGHT)-held(KEY_A,KEY_LEFT)
		var dz=held(KEY_S,KEY_DOWN)-held(KEY_W,KEY_UP)
		dir=Vector2(dx,dz).rotated(-free_yaw if freelook else -yaw).limit_length()
		use=Input.is_physical_key_pressed(KEY_E)
		cheer=Input.is_key_pressed(KEY_SPACE)
		run=Input.is_key_pressed(KEY_SHIFT)
		talk=Input.is_physical_key_pressed(KEY_T)
		lean=int(Input.is_physical_key_pressed(KEY_C))-int(Input.is_physical_key_pressed(KEY_Z))
		art.focus=Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
		if Input.is_key_pressed(KEY_J):yaw+=dt*2.1
		if Input.is_key_pressed(KEY_L):yaw-=dt*2.1
	if st.gun>0 or st.get("slip",0)>0:dir=Vector2.ZERO
	voice.update(net,talk,dt,yaw)
	var look=wrapf((free_yaw if freelook else yaw)+PI,-PI,PI)
	var my_pos=Vector2(pos[0],pos[1])*0.01
	ui.goal=-1 if st.mode==Rules.PROP_HUNT else pick_item(st,my_pos,Vector2(sin(look),cos(look)),use)
	send_in-=dt
	if net.hosting or send_in<=0 or use!=was_use or cheer!=was_space or (last_move==Vector2.ZERO)!=(dir==Vector2.ZERO):
		net.move(dir,use,cheer,run,look,lean,ui.goal if ui.goal>=0 else -2)
		send_in=0.046
		last_move=dir
		was_use=use
		was_space=cheer
	net.local_view(dir,run,dt)
	art.play_view(st,dt,yaw,pitch,follow)
	ui.mouse_target=art.pick(follow) if st.role=="seek" else -1
	my_pos=Vector2(pos[0],pos[1])*0.01
	near_disguise=Rules.near(my_pos)>=0
	if st.change>0 and prev_change==0:announce(ui.t("New disguise","Bddelti l7wayej"))
	if st.change>prev_change and st.role=="hide" and prev_change==0:sfx("clothes")
	if st.smoke>0 and prev_smoke==0 and st.role=="hide":sfx("spice_puff")
	prev_smoke=st.smoke
	prev_change=st.change
	for shot in art.show_shots(st.shots,follow,art.first_person):
		if shot[7]==1:
			# The person hit: a thud where they land, and the street reacts
			var at=Vector2(shot[2],shot[3])+Vector2(sin(shot[4]),cos(shot[4]))*shot[5]-my_pos
			var from=at.normalized().dot(Vector2(cos(yaw),-sin(yaw)))*0.84
			var near=clampf(1.05-at.length()/20,0.12,1.0)
			audio.later(0.36,"body_fall",from,near)
			audio.later(0.28,"gasp",from*0.5,near*0.75)
		if int(shot[1])==follow and st.role=="seek":continue
		var gap=Vector2(shot[2],shot[3])-my_pos
		sfx("shot",gap.normalized().dot(Vector2(cos(yaw),-sin(yaw)))*0.84,clampf(1.1-gap.length()/26,0.3,1.0))
	if st.role=="seek" and last_role=="seek" and st.hearts<prev_hearts:
		ui.hurt=1.0
		audio.later(0.12,"heart_lost")
		audio.later(0.38,"gun_drop",0.1,0.9)
	if st.mode==Rules.FFA and st.gun>0 and prev_gun<=0:
		ui.hurt=1.0
		sfx("gun_drop")
	if st.fired and last_role=="seek":ui.hurt=1.0
	if prev_gun>0.65 and st.gun<=0.65 and st.role=="seek" and not st.fired:sfx("gun_pickup")
	prev_gun=st.gun
	prev_hearts=int(st.hearts)
	if st.campus!=last_campus:
		last_campus=st.campus
		photo_taken=false
		match st.campus:
			"goal":sfx("cheer")
			"class":sfx("counter",0,1.0,1.35)
			"outage":sfx("ui_click",0,1.0,0.55)
	if st.campus=="photo" and st.campus_left<1 and not photo_taken:
		photo_taken=true
		sfx("ui_click")
	feedback(st)
	if st.ready!=was_ready and st.ready==0:sfx("go")
	elif st.ready!=was_ready or st.clock!=last_clock and st.clock<=5:sfx("ui_click",0,0.7,0.8)
	for cue in st.cues:
		if cue[0]<=last_cue:continue
		last_cue=cue[0]
		audio.play_cue(cue,my_pos,yaw)
	if art.actors[follow].stepped:sfx("step",0.12*signf(sin(art.actors[follow].cycle)),0.55 if pos[3]>40 else 0.32,1.08 if pos[3]>40 else 1.0)
	last_clock=st.clock
	was_ready=st.ready
	last_role=st.role

# What just happened to me or to the round: one sound and one banner each.
func feedback(st):
	var by=str(st.get("by",""))
	var shot_me=by!="" and prev_by==""
	var tags=int(st.get("tags",0))
	var hit=tags>prev_tags and st.role=="seek" and last_role=="seek"
	var total=int(st.total)
	var runs=int(st.get("runs",0))
	if shot_me:
		ui.hurt=1.0
		sfx("me",0,0.6)
		ui.say(ui.t("%s shot you!","%s tira 3lik!")%by,ui.Red)
	if hit:
		ui.hit=1.0
		sfx("got")
		var victim=str(st.who) if st.event=="shot" else str(st.get("got",""))
		if st.mode==Rules.FFA:ui.say("+10   "+victim,ui.Mint)
		else:ui.say(ui.t("You got %s!","Jbti %s!")%victim if victim!="" else ui.t("You got a thief!","Chediti chffar!"),ui.Mint)
	if st.role!=last_role and st.mode!=Rules.FFA:
		if not shot_me:
			if st.role=="seek":sfx("guard_sting")
			elif st.fired:sfx("heart_lost")
			elif st.role=="hide":sfx("clothes")
			ui.news(ui.t("You're a guard now","Daba nta 3essass") if st.role=="seek" else (ui.t("You're a thief now","Daba nta chffar") if st.role=="hide" else (ui.t("No hearts left. You lost your badge","Salaw l9loub. Khserti lbadge") if st.fired else ui.t("You got shot!","Tirou 3lik!"))))
	if total>prev_total:
		var mine=st.role=="hide" and last_role=="hide" and runs>prev_runs
		sfx("theft",0.0,1.0 if mine else 0.65)
		var line=ui.t("You stole an item!","Sre9ti wa7da!") if mine else ui.t("%d items stolen","Tser9o %d 7wayj")%total
		ui.news(line,ui.Mint if mine else ui.Cream)
	# Skip the public line when the lines above already told me the same thing
	var news=st.event+"/"+str(st.who)
	if st.event!="" and news!=prev_news:
		var me=int(st.get("me",-1))
		var about_me=me>=0 and me<st.players.size() and str(st.who)==str(st.players[me][0])
		var told={"shot":hit or shot_me,"miss":about_me,"fired":about_me,"recruit":about_me,"rescue":about_me and st.role!=last_role}.get(st.event,false)
		if not told:
			if st.event in ["recruit","rescue","fired"]:sfx("rescue" if st.event=="rescue" else "guard_sting",0,0.45)
			ui.news(ui.event_text(st.event,str(st.who)),ui.Cream)
	prev_news=news if st.event!="" else ""
	for warning in [[30,"warn",ui.t("30 seconds left!","B9aw 30 tania!")],[10,"urgent",ui.t("10 seconds!","B9aw 10 tawani!")]]:
		if st.clock<=warning[0] and last_clock>warning[0]:
			sfx(warning[1])
			ui.news(warning[2],ui.Red)
	prev_tags=tags
	prev_by=by
	prev_runs=runs
	prev_total=total

var elapsed=0.0
var shown=-1

func replay():
	elapsed=0.0
	var clip=ui.st.clip
	var rows=clip.frames[-1][1].actors
	var target=rows[int(clip.body)]
	var origin=Vector2(target[0],target[1])*0.01
	var best=-INF
	for i in 16:
		var angle=i*PI/8
		var room=art.camera_want(origin,angle,4.35,0.12)
		var side=Vector2(cos(angle),-sin(angle))
		var score=room+0.4*cos(angle-target[2]*0.01)
		if clip.reveal>=0:
			var other=rows[int(clip.reveal)]
			score+=absf(side.dot(Vector2(other[0],other[1])*0.01-origin))
		if score>best:
			best=score
			replay_angle=angle
	art.first_person=false
	art.focus=false
	art.populate(clip.frames[0][1].actors)
	ui.show_page("replay")
	show_frame(0.0)

var replay_angle=0.0

func results():
	art.clear_people()
	ui.show_page("end")

func show_frame(dt):
	var clip=ui.st.clip
	var frames=clip.frames
	var duration=frames[0][0]-frames[-1][0]
	var normal=maxf(0,duration-0.9)
	var length=normal+(duration-normal)*2+1.35
	elapsed+=dt
	if elapsed>=length:
		results()
		return
	var cursor=minf(duration,minf(elapsed,normal)+maxf(0,elapsed-normal)*0.5)
	ui.progress=elapsed/length
	ui.freeze=elapsed>=length-0.95
	var stamp=frames[0][0]-cursor
	var i=0
	while i+1<frames.size() and frames[i+1][0]>=stamp:i+=1
	var a=frames[i]
	var b=frames[mini(i+1,frames.size()-1)]
	var mix=clampf((a[0]-stamp)/maxf(0.00001,a[0]-b[0]),0,1)
	var view=a[1].duplicate()
	view.actors=[]
	for j in a[1].actors.size():
		var row=a[1].actors[j].duplicate()
		var to=b[1].actors[j]
		if absf(row[0]-to[0])+absf(row[1]-to[1])<300:
			row[0]=lerpf(row[0],to[0],mix)
			row[1]=lerpf(row[1],to[1],mix)
			row[2]=lerp_angle(row[2]*0.01,to[2]*0.01,mix)*100
		view.actors.append(row)
	var body=int(clip.body)
	var speed=1.0 if elapsed<normal else 0.5
	art.play_view(view,0.0 if ui.freeze else dt*speed,replay_angle,0.12,body,true)
	var pos=art.actors[body].root.position
	if art.cam.position.distance_to(pos)>2.2:
		art.cam.look_at(pos+Vector3.UP*(0.8 if clip.kind in ["caught","miss","slip"] else 1.1))
	art.show_shots(view.shots,body,false)
	ui.marker=art.cam.unproject_position(art.actors[body].root.to_global(Vector3(0,1.05,0))+Vector3.UP*0.62 if ui.freeze else pos+Vector3.UP*2.2)
	ui.reveal=Vector2.ZERO
	if ui.freeze and clip.reveal>=0:
		var hidden=art.actors[int(clip.reveal)].root.position+Vector3.UP*2
		if art.cam.is_position_in_frustum(hidden):ui.reveal=art.cam.unproject_position(hidden)

func _process(delta):
	var dt=minf(delta,0.1)
	ui.time+=delta
	ui.tick(delta)
	if net:
		net.poll(dt)
		if net.error!="":
			voice.reset()
			message=net.error
			net.close()
			net=null
			ui.show_page("error")
			art.clear_people()
		elif not net.state.is_empty() and (not net.hosting or net.local_only or net.code!=""):
			var st=net.state
			ui.st=st
			if st.phase=="play":play(st,dt)
			elif st.phase=="end" and ui.screen in ["end","replay"] and shown==st.round:
				if ui.screen=="replay":show_frame(dt)
			elif st.phase!=ui.screen or st.phase=="end":
				voice.reset()
				art.clear_people()
				ui.clear_news()
				if st.phase=="end" and st.get("played",false):sfx("round_win" if st.get("won",false) else "round_lose")
				if st.phase=="end":
					shown=st.round
					ui.award_view=true
				if st.phase=="end" and not st.get("clip",{}).is_empty():replay()
				else:ui.show_page(st.phase)
	if ui.screen not in ["game","pause","replay"]:art.menu_view(dt)
	var round_on=ui.screen in ["game","pause"] and art.actors.size()>0
	var plaza=clampf(1.0-art.actors[follow].root.position.length()/38.0,0,1) if round_on and follow<art.actors.size() else 0.5
	var clock=ui.st.get("clock",0) if round_on and ui.st.get("ready",0)==0 else 0
	audio.mood(round_on,plaza,voice.heard>0,dt,clock)
	watch_speed(delta)
	ui.queue_redraw()
