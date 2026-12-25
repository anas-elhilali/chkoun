import re
from patch_gun_util import *
B="harbour/game/"
p=B+"voice.gd";s=load(p)
s=sub(s,"		output.stream=gen\n",'		output.stream=gen\n		if AudioServer.get_bus_index("Voices")>0:output.bus="Voices"\n');save(p,s)
p=B+"match.gd";s=load(p)
s=sub(s,"		if win:m.points+=1\n","		m.won=win\n		if win:m.points+=1\n")
s=sub(s,'	if not live:return st\n','	st.won=m.get("won",false)\n	if not live:return st\n')
s=sub(s,"		m.original_guard=i<guards\n","		m.original_guard=i<guards\n		m.won=false\n")
save(p,s)
p=B+"main.gd";s=load(p)
s=sub(s,"var sound=AudioStreamPlayer.new()\n",'var audio=preload("res://sound.gd").new()\n')
s=sub(s,"var sound_on=true\n","");s=sub(s,"var sound_pool=[]\nvar sounds={}\n","")
s=sub(s,"	add_child(sound)\n	add_child(voice)\n	for i in 6:\n		var player=AudioStreamPlayer.new()\n		add_child(player)\n		sound_pool.append(player)\n	prepare_sounds()\n","	add_child(audio)\n	add_child(voice)\n	prepare_sounds()\n")
s=cut(s,"func prepare_sounds():","func make_sound(",'''# Built-in tones stand in for any sound file that is missing
func prepare_sounds():
	for row in [["ui_click","click"],["parcel_pickup","bag"],["parcel_deliver","bag"],["shot","shot"],["gun_drop","drop"],["gun_pickup","click"],["body_fall","hit"],["step","step"],["whistle","whistle"],["counter","clink"],["cheer","cheer"],["heart_lost","hit"],["guard_sting","call"],["round_win","bag"],["round_lose","hit"]]:
		if audio.clip(row[0])==null:audio.spare[row[0]]=make_sound(row[1],0.0)

''')
s=cut(s,"func sfx(kind","func _notification(",'''func sfx(kind,pan=0.0,volume=1.0,pitch=1.0):
	audio.play(kind,pan,volume,pitch)

''')
s=sub(s,'				"pause":resume()\n','				"pause":\n					if ui.sound_open:close_sound()\n					else:resume()\n				"sound":home()\n')
s=sub(s,'			sound_on=not sound_on\n			announce("Sound on" if sound_on else "Muted")\n','			audio.muted=not audio.muted\n			audio.apply()\n			announce(ui.t("Muted (friends\' voices stay on)","Sawt mtfi (s7abk ba9i kaytsm3o)") if audio.muted else ui.t("Sound on","Sawt khddam"))\n')
s=sub(s,'func resume():\n','''func open_sound():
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
''')
s=sub(s,'				"sound":home()\n','				"sound":close_sound()\n')
s=sub(s,'''ui.t("New disguise","Bddelti l7wayej"))
	prev_change''','''ui.t("New disguise","Bddelti l7wayej"))
	if st.change>prev_change and st.role=="hide" and prev_change==0:sfx("clothes")
	if st.smoke>0 and prev_smoke==0 and st.role=="hide":sfx("spice_puff")
	prev_smoke=st.smoke
	prev_change''')
s=sub(s,"var prev_hearts=0\n","var prev_hearts=0\nvar prev_smoke=0\nvar prev_total=0\nvar prev_gun=0.0\n")
s=sub(s,"		prev_hearts=int(st.hearts)\n		ui.hurt=0.0\n","		prev_hearts=int(st.hearts)\n		prev_smoke=int(st.smoke)\n		prev_change=int(st.change)\n		prev_total=int(st.total)\n		prev_gun=0.0\n		ui.hurt=0.0\n")
s=sub(s,'	if st.goal!=prev_goal and st.role==last_role:sfx("bag")\n','''	if st.goal!=prev_goal and st.role==last_role and st.role=="hide":sfx("parcel_deliver" if st.total>prev_total and not st.bag else "parcel_pickup")
	prev_total=int(st.total)
''')
s=sub(s,'''	for shot in art.show_shots(st.shots,follow,st.role=="seek"):
		if int(''','''	for shot in art.show_shots(st.shots,follow,st.role=="seek"):
		if shot[7]==1:
			# The person hit: a thud where they land, and the street reacts
			var at=Vector2(shot[2],shot[3])+Vector2(sin(shot[4]),cos(shot[4]))*shot[5]-my_pos
			var from=at.normalized().dot(Vector2(cos(yaw),-sin(yaw)))*0.84
			var near=clampf(1.05-at.length()/20,0.12,1.0)
			audio.later(0.36,"body_fall",from,near)
			audio.later(0.28,"gasp",from*0.5,near*0.75)
		if int(''')
s=sub(s,'		ui.hurt=1.0\n		sfx("drop")\n','		ui.hurt=1.0\n		audio.later(0.12,"heart_lost")\n		audio.later(0.38,"gun_drop",0.1,0.9)\n')
s=sub(s,"	prev_hearts=int(st.hearts)\n	if st.event","	if prev_gun>0.65 and st.gun<=0.65 and st.role==\"seek\" and not st.fired:sfx(\"gun_pickup\")\n	prev_gun=st.gun\n	prev_hearts=int(st.hearts)\n	if st.event")
s=sub(s,'st.event not in ["shot","miss"]:sfx("hit")','st.event in ["swap","recruit","fired","rescue"] and st.role==last_role:sfx("parcel_deliver" if st.event=="rescue" else "guard_sting",0,0.45)')
s=sub(s,'''		sfx("call")
		announce(''','''		if st.role=="seek":sfx("guard_sting")
		elif st.fired:sfx("heart_lost")
		elif st.role=="hide":sfx("clothes")
		announce(''')
s=sub(s,'st.clock<=5):sfx("click")','st.clock<=5):sfx("ui_click",0,0.7,0.8)')
s=sub(s,'''		sfx(["whistle","clink","step","call","whistle"][int(cue[3])],pan,clampf(1.15-offset.length()/20,0.22,1))''','''		sfx(["whistle","counter","step","counter","whistle"][int(cue[3])],pan,clampf(1.15-offset.length()/20,0.22,1)*(0.8 if cue[3]==2 else 1.0))''')
s=sub(s,'sfx("step",0,0.34 if pos[3]>40 else 0.22)','sfx("step",0.12*signf(sin(art.actors[follow].cycle)),0.55 if pos[3]>40 else 0.32,1.08 if pos[3]>40 else 1.0)')
s=sub(s,'if st.phase=="end":sfx("bag")','if st.phase=="end":sfx("round_win" if st.get("won",false) else "round_lose")')
s=sub(s,'	watch_speed(delta)\n	ui.queue_redraw()','''	var round_on=ui.screen in ["game","pause"] and art.actors.size()>0
	var north=clampf((8.0-art.actors[follow].root.position.z)/25.0,0,1) if round_on and follow<art.actors.size() else 0.5
	audio.mood(round_on,north,voice.heard>0,dt)
	watch_speed(delta)
	ui.queue_redraw()''')
s=sub(s,"func quit_game():\n","func quit_game():\n	audio.keep()\n")
assert not re.search(r'sfx\("(click|bag|hit|drop|call|clink)"',s) and "sound_pool" not in s
save(p,s)
p=B+"ui.gd";s=load(p)
s=sub(s,'app.sfx("click")','app.sfx("ui_click")')
s=sub(s,"var hurt=0.0\n","var hurt=0.0\nvar sound_open=false\n")
s=sub(s,"func show_page(page):",'''func slider(group,x,y,w):
	var s=HSlider.new()
	s.position=Vector2(x,y)
	s.size=Vector2(w,30)
	s.min_value=0
	s.max_value=100
	s.step=5
	s.value=app.audio.levels[group]*100
	s.focus_mode=FOCUS_NONE
	var line=style(Dark,5)
	line.content_margin_top=5
	line.content_margin_bottom=5
	var fill=style(Mint,5)
	fill.content_margin_top=5
	fill.content_margin_bottom=5
	s.add_theme_stylebox_override("slider",line)
	s.add_theme_stylebox_override("grabber_area",fill)
	s.add_theme_stylebox_override("grabber_area_highlight",fill)
	if knob==null:
		var g=GradientTexture2D.new()
		g.width=26
		g.height=26
		g.fill=GradientTexture2D.FILL_RADIAL
		g.fill_from=Vector2(0.5,0.5)
		g.fill_to=Vector2(1.0,0.5)
		g.gradient=Gradient.new()
		g.gradient.offsets=PackedFloat32Array([0.0,0.86,0.97])
		g.gradient.colors=PackedColorArray([Gold,Gold,Color(Gold,0)])
		knob=g
	for n in ["grabber","grabber_highlight","grabber_disabled"]:s.add_theme_icon_override(n,knob)
	s.value_changed.connect(func(v):app.audio.set_level(group,v*0.01))
	# Let go of a slider to hear the new level
	s.drag_ended.connect(func(_c):if group in ["All","Effects"]:app.sfx("parcel_deliver"))
	form.add_child(s)

func sound_rows(x,y,w):
	for i in 5:slider(app.audio.GROUPS[i],x,y+27+i*56,w)

func draw_sound(x,y,w):
	var names=[t("Everything","Kolchi"),t("Music","Mousi9a"),t("Effects","Bruit"),t("Town and sea","Lmdina w lb7er"),t("Friends' voices","Sawt s7abk")]
	for i in 5:
		txt(names[i],x,y+i*56,18,Cream)
		txt(str(roundi(app.audio.levels[app.audio.GROUPS[i]]*100)),x,y+i*56,18,Gold,w,HORIZONTAL_ALIGNMENT_RIGHT)

func show_page(page):''')
s=sub(s,"var sound_open=false\n","var sound_open=false\nvar knob=null\n")
s=sub(s,'t("Quit","Khrej"),62,642,90,40,app.quit_game,Color("184448"),17)\n','t("Quit","Khrej"),62,642,82,40,app.quit_game,Color("184448"),17)\n		button(t("Sound","Sawt"),154,642,92,40,app.open_sound,Color("184448"),17)\n')
s=sub(s,'BAB LBHAR",258,652','BAB LBHAR",268,652').replace("v0.7 ","v0.8 ")
s=sub(s,'	elif page in ["wait","error","help"]:\n','	elif page=="sound":\n		sound_rows(62,218,396)\n		button(back,62,610,145,52,app.close_sound,dark)\n	elif page in ["wait","error","help"]:\n')
i=s.index('	elif page=="pause":\n');j=s.index("	queue_redraw()",i);
s=s[:i]+'''	elif page=="pause" and sound_open:
		sound_rows(469,232,342)
		button(back,469,537,342,46,app.close_sound,Gold)
	elif page=="pause":
		var y=282
		button(t("Resume","Kmmel"),469,y,342,50,app.resume,Gold)
		if is_host and not app.net.local_only:
			button(t("Copy invite","Copier code"),469,y+58,342,50,app.copy_invite,dark)
			button(t("Back to lobby","Rje3 l'salon"),469,y+116,342,50,app.lobby,dark)
		button(t("Sound","Sawt"),469,y+174,342,50,app.open_sound,dark)
		button(t("Close room" if is_host and not st.practice else "Leave game","Khrej"),469,y+232,342,50,app.home,dark)
'''+s[j:]
s=sub(s,'''			title(t("Game menu","Menu"),425,188,44,Cream,430,HORIZONTAL_ALIGNMENT_CENTER)
''','''			if sound_open:
				title(t("Sound","Sawt"),425,170,40,Cream,430,HORIZONTAL_ALIGNMENT_CENTER)
				draw_sound(469,232,342)
				return
			title(t("Game menu","Menu"),425,188,44,Cream,430,HORIZONTAL_ALIGNMENT_CENTER)
''')
s=sub(s,'		elif screen=="help":\n','		elif screen=="sound":\n			title(t("Sound","Sawt"),61,115,56)\n			draw_sound(62,218,396)\n		elif screen=="help":\n')
save(p,s)
