extends Control
const title_font=preload("res://Lilita.ttf")
const base=preload("res://Outfit.ttf")
const ar=preload("res://Lalezar.ttf")
const Round=preload("res://match.gd")
const Rules=preload("res://settings.gd")
const Cream=Color("fff2d6")
const Gold=Color("ffc044")
const Ink=Color("0b2d34")
const Mint=Color("89e3c7")
const Soft=Color("c0ded3")
const Fade=Color("0c3035eb")
const Red=Color("ff825c")
var body_font=FontVariation.new()
var app
var screen=""
var form
var input_name
var invite
var hint
var start_button
var solo_guard=true
var solo_props=false
var solo_ffa=false
var mode_buttons=[]
var st={}
var markers=[]
var player_rows=[]
var is_host=false
var ar_mode=false
var toast=""
var notice=0.0
var mouse_target=-1
var time=0.0
var goal=-1
var paused=false
var info=""
var choices=[]
var hurt=0.0
var sound_open=false
var knob=null
var last_time=0.0
var hit=0.0
var options=false
var toast_color=Gold
var waiting=[]
var slider_note=[]
var label_top=129
const Center=HORIZONTAL_ALIGNMENT_CENTER
const MenuDark=Color("333336fa")
const MenuSoft=Color("cdcbca")
const Dark=Color("215358")

func _ready():
	size=Vector2(1280,720)
	mouse_filter=MOUSE_FILTER_IGNORE
	body_font.base_font=base
	body_font.variation_opentype={TextServerManager.get_primary_interface().name_to_tag("weight"):610}
	var fonts=SystemFont.new()
	fonts.font_names=PackedStringArray(["Segoe UI","Arial"])
	body_font.fallbacks=[ar,fonts]

func t(en,dar):
	return dar if ar_mode else en

# Settings toasts show at once
func say(text,color=Gold):
	toast=text
	toast_color=color
	notice=2.4

# Game events take turns in the one banner slot
func news(text,color=Gold):
	if notice<=0:say(text,color)
	elif toast!=text and not waiting.any(func(w):return w[0]==text):
		waiting.append([text,color])
		if waiting.size()>3:waiting.pop_front()
		notice=minf(notice,1.1)

func clear_news():
	waiting.clear()
	notice=0.0

func tick(delta):
	notice-=delta
	if notice<=0 and waiting.size():
		var next=waiting.pop_front()
		say(next[0],next[1])
		if waiting.size():notice=1.4

const Stops=preload("res://stops.gd")
func shop(i):
	return Stops.label(i,ar_mode)

func event_text(what,name):
	if what=="miss" and st.get("mode")==Round.PROP_HUNT:return name+t(" hit a decoy"," tira 3la lkhod3a")
	var words={"shot":t(" was shot"," tirou 3lih"),"fired":t(" lost the badge"," khser lbadge"),"miss":t(" shot a bystander"," tira 3la wa7ed bri2"),"rescue":t(" is back on their feet"," rje3 m3a nass")}
	return name+words.get(what,t(" joined the guards"," wlla 3essass"))

# Connection errors arrive from wire.gd in English
func translated(msg):
	if not ar_mode:return msg
	return {"Could not open a game socket. Try again.":"Ma 9dernach n7ello l'connexion. 3awed jerreb.",
		"Keep the original cloudflared.exe next to Chkoun.exe. Extract the whole game folder.":"Khlli cloudflared.exe l'asli 7da Chkoun.exe. Khrrej dossier dyal l'jeu kaml.",
		"Could not start the online helper. Check the extracted game folder.":"Ma t7ellch l'helper dyal online. Chouf dossier dyal l'jeu li khrrejti.",
		"Paste the full invite starting with FAC1: from your host.":"Lse9 l'invitation kamla li katbda b FAC1: men 3nd moul l'partie.",
		"This room is full. Eight players is the limit.":"Salon 3amer. Tmenya dyal l3aba hiya l7ed.",
		"Connection failed. Ask for a fresh invite.":"L'connexion ma dazetch. Tlob invitation jdida.",
		"Could not reach Cloudflare. Check your connection and retry Host Game.":"Ma wslnach l Cloudflare. Chouf l'connexion w 3awed 7ell partie.",
		"Online room closed. Check your internet or Cloudflare settings, then host again.":"Salon online tsedd. Chouf internet wla Cloudflare, mn be3d 3awed 7ell partie.",
		"Room unavailable, full or closed. Ask the host for a fresh invite.":"Salon ma kaynch, 3amer wla msdoud. Tlob invitation jdida mn moul l'partie."}.get(msg,msg)

func style(c,r=12,border=0,bc=Mint,depth=0):
	var s=StyleBoxFlat.new()
	s.bg_color=c
	s.set_corner_radius_all(r)
	s.set_border_width_all(border)
	s.border_color=bc
	if depth:
		s.shadow_color=Color("021e25aa")
		s.shadow_offset=Vector2(0,depth)
		s.shadow_size=2
	return s

func block(x,y,w,h,c=Fade,r=12):
	draw_style_box(style(c,r),Rect2(x,y,w,h))

func txt(value,x,y,sz=22,c=Cream,width=-1,align=HORIZONTAL_ALIGNMENT_LEFT,f=null):
	if not f:f=body_font
	draw_string(f,Vector2(x,y+f.get_ascent(sz)),str(value),align,width,sz,c)

func title(value,x,y,sz=36,c=Cream,width=-1,align=HORIZONTAL_ALIGNMENT_LEFT):
	txt(value,x,y,sz,c,width,align,title_font)

func boxtext(value,x,y,w,h,sz=22,c=Cream,bg=Ink):
	block(x,y,w,h,bg,h*0.43)
	txt(value,x,y+(h-sz)*0.5-2,sz,c,w,HORIZONTAL_ALIGNMENT_CENTER)

func button(text_value,x,y,w,h,cb,c=Gold,sz=22):
	var b=Button.new()
	b.position=Vector2(x,y)
	b.size=Vector2(w,h)
	b.text=text_value
	b.mouse_default_cursor_shape=CURSOR_POINTING_HAND
	b.add_theme_font_override("font",body_font)
	b.add_theme_font_size_override("font_size",sz)
	var link=c==Color.TRANSPARENT
	var fg=Color("201e1a") if c in [Gold,Cream] else Cream
	for k in ["font_color","font_focus_color","font_hover_color","font_pressed_color"]:
		b.add_theme_color_override(k,Gold if link and k!="font_color" else fg)
	b.add_theme_stylebox_override("normal",style(c,9,1 if c==MenuDark else 0,Color("ffffff24")))
	b.add_theme_stylebox_override("hover",style(Color("16151685") if link else c.lightened(0.12),9,0 if link else 1,Cream))
	b.add_theme_stylebox_override("pressed",style(c.darkened(0.12),9))
	b.add_theme_stylebox_override("focus",style(Color.TRANSPARENT,9,2,Cream))
	b.add_theme_stylebox_override("disabled",style(MenuDark))
	b.pressed.connect(func():app.sfx("ui_click");cb.call())
	form.add_child(b)
	return b

func selector(labels,widths,x,y,selected,cb):
	var group=ButtonGroup.new()
	var buttons=[]
	for i in labels.size():
		var b=button(labels[i],x,y,widths[i],49,cb.bind(i),MenuDark,15 if labels.size()>5 else (17 if labels.size()>2 else 20))
		b.toggle_mode=true
		b.button_group=group
		for state in ["pressed","hover_pressed"]:
			b.add_theme_stylebox_override(state,style(Color("433a2a"),9,2,Gold))
			b.add_theme_color_override("font_"+state+"_color",Gold)
		b.set_pressed_no_signal(i==selected)
		buttons.append(b)
		x+=widths[i]+8
	return buttons

func choose_mode(index):
	if is_host and app.net and app.net.game.phase=="room":
		app.net.game.settings.mode=index
		app.net.send_in=0

func solo_mode(index):
	solo_props=index==1
	solo_ffa=index==2
	show_page("practice")
	mode_buttons[index].grab_focus()

func solo_role(index):
	solo_guard=index==0
	queue_redraw()

func start_solo():
	app.train(solo_guard,solo_props,solo_ffa)

func field(value,ph,x,y,w,max_chars):
	var b=LineEdit.new()
	b.position=Vector2(x,y)
	b.size=Vector2(w,56)
	b.placeholder_text=ph
	b.max_length=max_chars
	b.text=value
	b.add_theme_font_override("font",body_font)
	b.add_theme_font_size_override("font_size",21)
	b.add_theme_color_override("font_color",Cream)
	b.add_theme_color_override("font_placeholder_color",MenuSoft)
	b.add_theme_color_override("caret_color",Gold)
	for typ in ["normal","focus","read_only"]:
		var s=style(Color("141416bd"),9,2 if typ=="focus" else 1,Gold if typ=="focus" else Color("ffffff80"))
		s.content_margin_left=17
		s.content_margin_right=17
		b.add_theme_stylebox_override(typ,s)
	form.add_child(b)
	return b

func slider(group,x,y,w):
	var s=HSlider.new()
	s.position=Vector2(x,y)
	s.size=Vector2(w,30)
	s.min_value=0
	s.max_value=100
	s.step=5
	s.value=app.audio.levels[group]*100
	s.focus_mode=FOCUS_ALL
	var line=style(MenuDark,5)
	line.content_margin_top=5
	line.content_margin_bottom=5
	var fill=style(Gold,5)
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
	s.drag_ended.connect(func(_c):if group in ["All","Effects"]:app.sfx("theft"))
	form.add_child(s)

func sound_rows(x,y,w):
	for i in 5:slider(app.audio.GROUPS[i],x,y+27+i*56,w)

func draw_sound(x,y,w):
	var names=[t("Everything","Kolchi"),t("Music","Mousi9a"),t("Effects","Bruit"),t("Campus sounds","Sawt la fac"),t("Friends' voices","Sawt s7abk")]
	for i in 5:
		txt(names[i],x,y+i*56,18,Cream)
		txt(str(roundi(app.audio.levels[app.audio.GROUPS[i]]*100)),x,y+i*56,18,Gold,w,HORIZONTAL_ALIGNMENT_RIGHT)

func show_page(page):
	app.art.set_language(ar_mode)
	if is_instance_valid(form):
		remove_child(form)
		form.queue_free()
	form=Control.new()
	form.size=size
	form.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(form)
	screen=page
	paused=page=="pause"
	if page!="game":Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	var dark=MenuDark
	var back=t("Back","Rje3")
	if page=="home":
		input_name=field(app.nickname,t("Your nickname","Smitk"),62,196,398,16)
		input_name.text_changed.connect(func(value):app.nickname=value)
		button(t("Host Game","7ell partie"),62,288,398,60,app.host,Gold,23)
		button(t("Join Game","Dkhol l'partie"),62,360,398,60,app.join_page,MenuDark,23)
		button(t("Play vs AI","Jrreb m3a AI"),62,432,398,60,app.practice,MenuDark,23)
		button(t("How to play","Kifach tl3eb"),62,506,398,48,app.how_to,Color.TRANSPARENT,19)
		button(t("Settings","Tbdil"),48,619,126,48,app.settings,Color.TRANSPARENT,18)
		button(t("Sound","Sawt"),198,619,126,48,app.open_sound,Color.TRANSPARENT,18)
		button(t("Quit","Khrej"),348,619,126,48,app.quit_game,Color.TRANSPARENT,18)
		button("English" if ar_mode else "Darija",1132,30,112,46,app.language,dark,18)
	elif page=="join":
		invite=field(app.previous_code,t("Paste your FAC1: invite","Lse9 l'invitation hna"),62,303,405,146)
		invite.grab_focus()
		invite.text_submitted.connect(func(_v):app.join_game())
		button(t("Paste","Lse9"),62,374,120,56,app.paste,dark,19)
		button(t("Join Game","Dkhol"),196,374,271,56,app.join_game)
		button(back,62,600,140,52,app.home,dark)
	elif page=="sound":
		sound_rows(62,218,396)
		button(back,62,610,145,52,app.close_sound,dark)
	elif page in ["wait","error","help"]:
		button(back,62,610,145,52,app.home,dark)
	elif page=="settings":
		settings_controls(62,190,396)
		button(back,62,606,130,48,app.home,dark)
	elif page=="practice":
		mode_buttons=selector([mode_names()[Round.CATCH],"Prop Hunt","Free for All"],[112,132,140],62,215,2 if solo_ffa else int(solo_props),solo_mode)
		if not solo_ffa:selector([t("Guard","3essass"),t("Prop","Mkhebbi") if solo_props else t("Thief","Cheffar")],[196,196],62,378,int(not solo_guard),solo_role)
		button(t("Start game","Bda l'partie"),62,528,400,60,start_solo,Gold,23)
		button(back,62,606,130,48,app.home,dark)
	elif page=="replay":
		button(t("Skip","Douz"),1080,32,146,46,app.results,MenuDark,19)
	elif page in ["room","end"]:
		if page=="end" and st.mode==Round.FFA and not st.get("clip",{}).is_empty():
			button(t("Replay","I3ada"),990,89,172,44,app.replay,Gold,18)
		if page=="end" and st.get("awards",[]).size()==5:
			button(t("Stats","Ar9am") if award_view else t("Awards","Jawa2iz"),1006,89,158,44,toggle_awards,dark,18)
			if not st.get("clip",{}).is_empty():button(t("Replay","I3ada"),817,89,172,44,app.replay,Gold,18)
		var room=page=="room"
		choices=[]
		if is_host:
			if room:
				mode_buttons=selector(mode_names(),[57,63,103,83,94,106],630,139,int(st.settings.mode),choose_mode)
				for i in range(1,Round.SETTINGS.size()):
					choices.append(button("",875,307+56*(i-1),286,46,app.option.bind(Round.SETTINGS[i]),dark,18))
			if not app.net.local_only:button(t("Copy invite","Copier code"),613,570,227,60,app.copy_invite,dark,21)
			start_button=button(t("Start round","Bda") if room else t("Play again","3awed"),862,570,299,60,app.start,Gold,24)
			if not room:
				if app.net.local_only:button(t("Mode & role","No3 w ddawr"),614,570,227,60,app.practice_reset,Cream,20)
				else:button(t("Settings","Tbdil"),300,578,218,46,app.lobby,dark,18)
		button(t("Leave","Khrej"),114,578,132,46,app.home,dark,18)
	elif page=="pause" and options:
		settings_controls(469,245,342)
		button(back,469,540,342,52,app.options.bind(false),dark)
	elif page=="pause" and sound_open:
		sound_rows(469,232,342)
		button(back,469,537,342,46,app.close_sound,Gold)
	elif page=="pause":
		var y=282
		button(t("Resume","Kmmel"),469,y,342,50,app.resume,Gold)
		if is_host and not app.net.local_only:
			button(t("Copy invite","Copier code"),469,y+58,342,50,app.copy_invite,dark)
			button(t("Back to lobby","Rje3 l'salon"),469,y+116,342,50,app.lobby,dark)
		var low=y+(174 if is_host and not app.net.local_only else 58)
		button(t("Settings","Tbdil"),469,low,167,50,app.options.bind(true),dark)
		button(t("Sound","Sawt"),644,low,167,50,app.open_sound,dark)
		button(t("Close room" if is_host and not st.practice else "Leave game","Khrej"),469,y+(232 if is_host and not app.net.local_only else 116),342,50,app.home,dark)
	queue_redraw()

func bar(value,low,high,x,y,w,cb):
	var s=HSlider.new()
	s.min_value=low
	s.max_value=high
	s.step=0.05
	s.value=value
	s.position=Vector2(x,y)
	s.size=Vector2(w,30)
	var track=style(Color("59575a"),5)
	track.content_margin_top=5
	track.content_margin_bottom=5
	var filled=style(Gold,5)
	s.add_theme_stylebox_override("slider",track)
	s.add_theme_stylebox_override("grabber_area",filled)
	s.add_theme_stylebox_override("grabber_area_highlight",filled)
	s.value_changed.connect(cb)
	form.add_child(s)

# Labels are drawn by draw_settings at the same offsets
func settings_controls(x,y,w):
	bar(app.sensitivity,0.2,3.0,x,y+34,w,func(v):
		app.sensitivity=v
		app.save_settings())
	slider_note=[x,y,w]
	button("Language: English" if not ar_mode else "Lougha: Darija",x,y+97,w,52,app.language,MenuDark)

func draw_settings():
	txt(t("Mouse sensitivity","Sor3a dyal souris"),slider_note[0],slider_note[1],20,Cream)
	txt("%.2f"%app.sensitivity,slider_note[0],slider_note[1],20,Gold,slider_note[2],HORIZONTAL_ALIGNMENT_RIGHT)

func star(p,r,color,inside):
	var pts=PackedVector2Array()
	for i in 16:pts.append(p+Vector2.from_angle(i*PI/8)*r*(1.0 if i%2==0 else 0.76))
	draw_colored_polygon(pts,color)
	draw_circle(p,r*0.38,inside)

func heart(p,r,color):
	draw_circle(p+Vector2(-r*0.48,-r*0.28),r*0.56,color,true,-1,true)
	draw_circle(p+Vector2(r*0.48,-r*0.28),r*0.56,color,true,-1,true)
	draw_colored_polygon(PackedVector2Array([p+Vector2(-r*0.99,-r*0.05),p+Vector2(0,-r*0.42),p+Vector2(r*0.99,-r*0.05),p+Vector2(0,r)]),color)

func backdrop():
	var shade=Color("141416e6")
	draw_rect(Rect2(0,0,438,720),shade)
	draw_polygon(PackedVector2Array([Vector2(438,0),Vector2(610,0),Vector2(610,720),Vector2(438,720)]),
		PackedColorArray([shade,Color(shade,0),Color(shade,0),shade]))
	if screen!="home":
		txt("CHKOUN   /   LA FAC",62,42,16,MenuSoft)

func _draw():
	if screen=="replay":
		draw_replay()
		return
	if screen in ["game","pause"]:
		draw_hud()
		if paused:
			draw_rect(Rect2(0,0,1280,720),Color("100f1366"))
			block(425,151,430,456,Color("19191bfa"),14)
			if sound_open:
				title(t("Sound","Sawt"),425,170,40,Cream,430,HORIZONTAL_ALIGNMENT_CENTER)
				draw_sound(469,232,342)
				return
			title(t("Settings","Tbdil") if options else t("Game menu","Menu"),425,176 if options else 188,44,Cream,430,HORIZONTAL_ALIGNMENT_CENTER)
			if options:draw_settings()
			else:txt(t("The match keeps running","L'partie mazala khddama"),425,244,18,MenuSoft,430,HORIZONTAL_ALIGNMENT_CENTER)
	elif screen in ["room","end"]:draw_room()
	else:
		backdrop()
		if screen=="home":
			txt("LA FAC",63,38,17,MenuSoft)
			txt("v"+str(ProjectSettings.get_setting("application/config/version")),360,38,17,MenuSoft,100,HORIZONTAL_ALIGNMENT_RIGHT)
			title("CHKOUN",58,58,92,Cream)
			var off=title_font.get_string_size("CHKOUN",HORIZONTAL_ALIGNMENT_LEFT,-1,92).x
			title("?",58+off,58,92,Gold)
			txt(t("NICKNAME","SMITK"),63,166,16,MenuSoft)
			draw_line(Vector2(62,597),Vector2(460,597),Color(MenuSoft,0.24))
		elif screen=="settings":
			title(t("Settings","Tbdil"),61,105,52)
			draw_settings()
		elif screen=="join":
			title(t("Join Game","Dkhol l'partie"),61,115,56)
			txt(t("Get the invite from your host.","Khod l'invitation 3nd moul l'partie."),63,202,21,MenuSoft)
			txt(t("ROOM INVITE","CODE DYAL L'PARTIE"),63,270,16,MenuSoft)
			txt(t("Only join people you trust.","Dkhol ghir m3a nass li kat3ref."),63,459,18,MenuSoft)
		elif screen in ["wait","error"]:
			title(t("One moment","Tsenna") if screen=="wait" else t("Can't connect","Makhddamch"),61,127,51)
			var msg=translated(app.message)
			draw_multiline_string(body_font,Vector2(63,232),msg,HORIZONTAL_ALIGNMENT_LEFT,392,22,-1,MenuSoft)
			if screen=="wait":
				for i in 5:draw_circle(Vector2(78+i*31,367+sin(time*6-i)*6),7,Gold)
				txt(t("Temporary room via Cloudflare","Salon mouaqqat b Cloudflare"),63,426,18,MenuSoft)
		elif screen=="practice":
			title(t("Play vs AI","Jrreb m3a AI"),61,81,52)
			txt(t("GAME MODE","NO3 L'PARTIE"),63,179,17,MenuSoft)
			txt(str(Round.LENS[0])+" s" if solo_props or solo_ffa else t("10 min","10 d9aye9"),330,179,17,MenuSoft,132,HORIZONTAL_ALIGNMENT_RIGHT)
			var summary=t("Hide among objects or spot the moving props.","Tkhbba bin l7wayj wla 9lleb 3la li kayt7rko.") if solo_props else t("Find the thieves hiding in the crowd.","Cheffara kaytkhebbaw bin nass. L3essassa kay9ellbo 3lihom.")
			if solo_ffa:summary=t("Blend in with the crowd. No guards, no teams.","Tkhbba bin nass. Bla 3essassa, bla fra9.")
			draw_multiline_string(body_font,Vector2(63,298),summary,HORIZONTAL_ALIGNMENT_LEFT,400,18,-1,MenuSoft)
			txt(t("1   DRAW / HOLSTER","1   KHREJ / KHEBBI LFERDI") if solo_ffa else t("YOUR ROLE","DDAWR DYALK"),63,343,17,MenuSoft)
			var goal_text=t("Catch three thieves. Shooting a bystander costs a heart.","Ched 3 cheffara. Ila tiriti 3la bri2 katkhser 9elb.") if solo_guard else t("Evade one guard. Hold E to steal and delay your whistle.","Hreb mn 3essass. B9a daket 3la E bach tsre9 w t2ekher tsfira.")
			if solo_props:
				goal_text=t("Find three hidden props. Each wrong shot costs a heart.","L9a 3 7wayj mkhbiyin. Kol ghalta katkhesser 9elb.") if solo_guard else t("Avoid one guard until time runs out. Press F to change your disguise.","Hreb mn 3essass 7tta ysali lwe9t. F bach tbddel chkel.")
			if solo_ffa:goal_text=ruleset(Round.FFA)
			draw_multiline_string(body_font,Vector2(63,400 if solo_ffa else 462),goal_text,HORIZONTAL_ALIGNMENT_LEFT,400,19,-1,Cream)
		elif screen=="sound":
			title(t("Sound","Sawt"),61,115,56)
			draw_sound(62,218,396)
		elif screen=="help":
			title(t("How to play","Kifach tl3eb"),62,90,52)
			var lines=[
				[t("Thief","Cheffar"),t("Survive until time runs out. Face a movable object and hold E for %s seconds to steal it.","B9a mkhebbi 7tta ysali lwe9t. Dour lchi 7aja w b9a daket 3la E %s tania bach tsre9ha.")%str(Rules.HOLD_SECONDS),t("Stealing resets your %d-second whistle timer.","Sser9a katrjje3 lwe9t dyal tsfira l %d tania.")%Rules.WHISTLE_SECONDS],
				[t("Guard","3essass"),t("Left click shoots, right click aims. Hit a bystander and you lose a heart and drop your gun.","Clic G tiri, clic D visi. Ila tiriti 3la bri2 tkhser 9elb w ytih lik lferdi."),t("Catch every thief before the 10 minutes are up.","Ched cheffara kamlin 9bel ma ysaliw 10 d9aye9.")],
				["Prop Hunt",t("Press F to change disguise. As a guard, watch for moving objects.","F bach tbddel chkel. Ila knti 3essass, 9lleb 3la l7wayj li kayt7rko."),""],
				[t("Move like a local","Dir b7al nass"),t("WASD or ZQSD to move. X walks with the crowd. Space cheers.","WASD wla ZQSD, X sir m3a nass. Espace chjje3."),t("T talks nearby. Tab shows all controls.","T hder. Tab l9awanin.")]]
			var y=161.0
			for row in lines:
				title(row[0],63,y,25,Cream)
				var at=y+49
				for k in [1,2]:
					if row[k]=="":continue
					draw_multiline_string(body_font,Vector2(63,at),row[k],HORIZONTAL_ALIGNMENT_LEFT,403,17,-1,Cream if k==1 else MenuSoft)
					at+=body_font.get_multiline_string_size(row[k],HORIZONTAL_ALIGNMENT_LEFT,403,17).y+3
				y=at-6
	# In a round the banner slot belongs to draw_hud
	if notice>0 and toast!="" and screen not in ["game","pause"]:draw_toast()

func draw_toast():
	var w=clampf(body_font.get_string_size(toast,HORIZONTAL_ALIGNMENT_LEFT,-1,20).x+55,200,850)
	boxtext(toast,640-w*0.5,96,w,46,20,Ink,toast_color)

func mode_names():
	return [t("Auto","Auto"),t("Catch","Ched"),t("Recruit","Dkhol l7rassa"),t("Jailbreak","L7ebs"),"Prop Hunt","Free for All"]

func ruleset(mode):
	return [
		t("Catch with 2–3 players. Recruit with 4–8.","Ched m3a 2–3. Dkhol l7rassa m3a 4–8."),
		t("Caught thieves sit out until the next round.","Cheffara li tcheddo kaytsennaw doura jaya."),
		t("Thieves who are shot get back up as guards.","Cheffara li tirou 3lihom kaynoudo 3essassa."),
		t("Thieves who are shot stay down. Hold E at the olive tree to bring one friend back.","Cheffara li tirou 3lihom kayb9aw tay7in. B9a daket 3la E 7da zitouna bach trje3 sa7bek."),
		t("F changes your prop. Survive until time runs out. Decoys cost guards a heart.","F bddel chkel. B9a mkhebbi 7tta ysali lwe9t. Ghalta katkhesser 9elb."),
		t("+10 per player. Miss or hit a bystander for -5 and a 3s penalty. Highest score wins.","+10 3la la3eb. Ghalta wla bri2 -5 w 3s. Li jma3 kter kayrbe7.")][int(mode)]

func draw_room():
	if st.is_empty():return
	var room=screen=="room"
	var played=not room and st.get("played",false)
	var me=int(st.get("me",-1))
	var n=st.players.size()
	var cfg=st.settings
	var mode=int(cfg.mode if room else st.mode)
	var heading=t("Your lobby","Salon dyalk")
	var subtitle=t("Invite friends to your private room.","3ayet l s7abk l salon.") if is_host else t("Waiting for the host.","Tsenna moul l'partie.")
	if room and n==8 and is_host:subtitle=t("Room full. Choose a mode and start.","Salon 3amer. Khtar no3 l'partie w bda.")
	if room and app.net.local_only:subtitle=t("Practice with three AI rivals","Jrreb m3a 3 AI")
	if not room:
		var team=t("Guards win!","Rb7o l3essassa!") if st.result in ["caught","thieves_gone"] else t("Thieves survived!","B9aw cheffara!")
		var why={"survived":t("Time ran out.","Sala lwe9t."),"caught":t("Every thief was caught.","Cheffara kamlin tcheddo!"),"strikes":t("The guards ran out of hearts.","L3essassa salaw lihom l9loub."),"guards_gone":t("Every guard left.","L3essassa kamlin khrjo."),"thieves_gone":t("The remaining thieves left.","Cheffara lli b9aw khrjo.")}.get(st.result,"")
		if mode==Round.PROP_HUNT:
			if st.result in ["survived","strikes","guards_gone"]:team=t("Props win!","Rb7o lmkhbyin!")
			if st.result=="survived":why=t("A prop survived.","B9a wa7ed mkhebbi.")
			if st.result=="caught":why=t("All props caught.","Cheddo kolchi.")
		if mode==Round.FFA:
			team="Free for All"
			why=t("Top score","A7san no9ta")+"  "+st.who
		heading=team
		subtitle=why
		if played:
			heading=t("You win!","Rbe7ti!") if st.get("won",false) else t("You lose","Khserti")
			subtitle=team+" "+why
	draw_rect(Rect2(0,0,1280,720),Color("100f1355"))
	block(69,48,1142,625,Color("19191bf7"),26)
	
	var big=played
	title(heading,114,73 if big else 83,58 if big else 48,Cream,470)
	draw_multiline_string(body_font,Vector2(116,146+body_font.get_ascent(19)),subtitle,HORIZONTAL_ALIGNMENT_LEFT,470,19,2,Cream)
	draw_line(Vector2(599,93),Vector2(599,538),Color("ffffff40"),2)
	txt(t("PLAYERS","L3ABA")+"   "+str(n)+" / 8",116,207,17,MenuSoft)
	txt(t("WINS","RBA7"),489,207,17,MenuSoft,65,HORIZONTAL_ALIGNMENT_RIGHT)
	if not room and mode!=Round.FFA:
		txt(t("ROLE","DDAWR"),307,207,17,MenuSoft)
		txt(t("STATUS","L7ALA"),390,207,17,MenuSoft)
	var best_score=-INF
	if not room and mode==Round.FFA:
		for p in st.players:
			if not p[4]:best_score=maxf(best_score,p[6])
	for i in n:
		var row=st.players[i]
		var y=244+i*37
		if i%2==0:block(114,y-3,456,34,Color("ffffff10"),7)
		if i==me and not room:draw_style_box(style(MenuDark,7,2,Gold),Rect2(114,y-3,456,34))
		txt(str(row[0]),127,y,19,Cream,234 if room else 174)
		if room:
			if row[5]:txt(t("HOST","MOUL SALON"),371,y+1,17,Gold)
		elif mode==Round.FFA:
			if not row[4] and row[6]==best_score:txt(t("Winner","Rabe7"),390,y+1,17,Mint)
		elif not row[4]:
			var guard=row[10]
			var job=t("Guard","3essass") if guard else (t("Prop","Mkhebbi") if mode==Round.PROP_HUNT else t("Thief","Cheffar"))
			txt(job,307,y+1,17,Gold)
			if not guard:
				var caught=row[2] or row[3]
				txt(t("Caught","Tchedd") if caught else t("Survived","B9a"),390,y+1,17,MenuSoft if caught else Mint)
		txt(str(int(row[1])),497,y,19,Cream,53,HORIZONTAL_ALIGNMENT_RIGHT)
	if room:
		title(t("Game mode","No3 l'partie"),630,78,36)
		if is_host:
			for i in mode_buttons.size():
				mode_buttons[i].set_pressed_no_signal(i==mode)
		else:
			txt(mode_names()[mode],631,144,24,Gold)
			txt(t("Chosen by host","Moul salon kaykhtar"),868,150,17,MenuSoft,293,HORIZONTAL_ALIGNMENT_RIGHT)
		draw_multiline_string(body_font,Vector2(632,222),ruleset(mode),HORIZONTAL_ALIGNMENT_LEFT,529,18,-1,MenuSoft)
		draw_line(Vector2(630,259),Vector2(1161,259),Color(MenuSoft,0.25))
		txt(t("ROUND SETTINGS","L9AWANIN"),631,272,16,MenuSoft)
		var labels=[t("Starting guards","L3essassa"),t("Time","Lwe9t"),t("Crowd","Nass"),t("First guard","3essass lowwel")]
		var time_option=mode in [Round.PROP_HUNT,Round.FFA]
		var duration=str(Round.LENS[int(cfg.length)])+" s" if time_option else t("10 min","10 d9aye9")
		var values=[str(int(cfg.guards)),duration,str(Round.CROWDS[int(cfg.density)])+(" decoys" if mode==Round.PROP_HUNT else " NPCs"),[t("Rotate","B ddour"),t("Host first","Moul salon"),t("Guests first","Dyaf")][int(cfg.first)]]
		for i in labels.size():
			if mode==Round.FFA and i in [0,3]:
				if is_host:choices[i].visible=false
				continue
			txt(labels[i],632,317+i*56,20,Cream,216)
			var editable=is_host and (i!=1 or time_option)
			if is_host:choices[i].visible=editable
			if editable:
				choices[i].text=values[i]+"    ›"
			else:txt(values[i],875,317+i*56,20,Cream,286,Center)
		if is_host:
			start_button.text=t("Warm up vs AI","Jrreb m3a AI") if n==1 else t("Start round","Bda")
			if mode!=Round.FFA and n>1 and int(cfg.guards)>=n:
				txt(t("Guard count capped at ","L3essassa 7ta ")+str(n-1),270,590,16,Gold,321)
			elif not app.net.local_only:
				txt(t("Keep your invite private.","Khlli code bin s7abk."),270,590,17,MenuSoft)
	elif award_view and st.get("awards",[]).size()==5:
		draw_awards()
	else:
		title(t("Round ","Doura ")+str(int(st.round)),643,87,34)
		var cols=[662,860,1058]
		var heads=[t("Hits","Sabat"),t("Thefts","Ser9at"),t("Mistakes","Ghalat")]
		if mode==Round.FFA:heads=[t("Kills","Sabat"),t("Points","No9at"),t("Misses","Ghalat")]
		if mode==Round.PROP_HUNT:heads[1]=t("Points","No9at")
		for j in cols.size():txt(heads[j],cols[j],207,17,MenuSoft,72,Center)
		for i in n:
			var y=244+i*37
			if i%2==0:block(625,y-3,544,34,Color("ffffff10"),7)
			if i==me:draw_style_box(style(MenuDark,7,2,Gold),Rect2(625,y-3,544,34))
			for j in cols.size():txt(str(int(st.players[i][6 if mode in [Round.PROP_HUNT,Round.FFA] and j==1 else 7+j])),cols[j],y,19,Cream,72,Center)
		if mode not in [Round.PROP_HUNT,Round.FFA]:txt(t("%d items stolen","%d 7wayj tser9o")%int(st.total),644,142,19,MenuSoft)
	if not is_host:
		txt(t("Waiting for host…","Tsenna moul l'partie…"),644,584,22,MenuSoft)


const SHOP_COLORS=Stops.COLORS

func item_taken(i):
	return i in st.get("taken",[])

func draw_item_target(i):
	var cam=app.art.cam
	var center=Round.item_center(i)-Vector3.UP*float(st.get("drops",{}).get(str(i),0))
	if cam.is_position_behind(center):return
	var p=cam.unproject_position(center)
	if not Rect2(18,18,size.x-36,size.y-36).has_point(p):return
	var extent=Vector2(14,14)
	if i>=Round.STALLS.size():
		var r=Round.props[i-Round.STALLS.size()]
		var half=Vector3(r[4]-r[1],r[5]-r[2],r[6]-r[3])*0.5
		for x in [-1,1]:
			for y in [-1,1]:
				for z in [-1,1]:
					var edge=center+half*Vector3(x,y,z)
					if not cam.is_position_behind(edge):
						extent=extent.max((cam.unproject_position(edge)-p).abs()+Vector2(3,3))
		extent=extent.min(Vector2(238,146))
	for corner in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
		var a=p+corner*extent
		var x=a-Vector2(corner.x*7,0)
		var y=a-Vector2(0,corner.y*7)
		draw_line(a,x,Ink,5,true)
		draw_line(a,y,Ink,5,true)
		draw_line(a,x,Gold,2.5,true)
		draw_line(a,y,Gold,2.5,true)

func label_at(dest,word,col,height,channel=0):
	var cam=app.art.cam
	var point=Vector3(dest.x,height,dest.y)
	var start=app.art.actors[app.follow].root.position
	var meters=roundi(Vector2(start.x,start.z).distance_to(dest))
	var msg=word+"   "+str(meters)+"m"
	var w=body_font.get_string_size(msg,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+42
	var v=cam.unproject_position(point)
	var back=cam.is_position_behind(point)
	if back or v.x<w*0.5+8 or v.x>1272-w*0.5:
		var right=(point-start).dot(cam.global_transform.basis.x)>0
		v.x=1265-w*0.5 if right else 15+w*0.5
		v.y=207+channel*45
		msg=msg+"  >" if right else "<  "+msg
	else:
		v.y=clampf(v.y,label_top,491)
		draw_colored_polygon(PackedVector2Array([v+Vector2(-7,15),v+Vector2(7,15),v+Vector2(0,26)]),col)
	hud_text(msg,v.x-w/2,v.y-10,17,col,w,Center)

const HudShadow=Color("151415df")

func hud_text(value,x,y,sz,tint,width=-1,align=HORIZONTAL_ALIGNMENT_LEFT):
	var pos=Vector2(x,y+body_font.get_ascent(sz))
	draw_string_outline(body_font,pos,value,align,width,sz,4,HudShadow)
	draw_string(body_font,pos,value,align,width,sz,tint)

func hud_note(message,y,tint=Cream):
	hud_text(message,215,y+6,16,tint,850,Center)

func draw_hud():
	if st.is_empty() or st.phase!="play" or app.art.actors.is_empty():return
	var hide=st.role=="hide"
	var seek=st.role=="seek"
	var mode=int(st.mode)
	var hunt=mode==Round.PROP_HUNT
	var ffa=mode==Round.FFA
	var intro_banner=hide and st.ready>0 and st.ready<=(9 if hunt else 2)
	label_top=270 if intro_banner else (167 if notice>0 or st.wqef or st.get("campus","")!="" else 129)
	var tag=t("THIEF","CHEFFAR") if hide else (t("GUARD","3ESSASS") if seek else t("WATCHING","KATTFERREJ"))
	if ffa and st.body>=0:tag="FREE FOR ALL"
	if hunt and hide:
		var names=["Chair","Table","Water cooler","Plant","Teapot","Caf� chair","Sidi Ali","Bin","Football","Backpack","Copier","Moped"]
		if ar_mode:names=["Korsi","Tabla","Berrada","Nebta","Berrad","Korsi l9hwa","Sidi Ali","Poubelle","Kora","Cartable","Photocopie","Moteur"]
		tag=names[Round.FORMS.find(int(st.actors[int(st.body)][10]))].to_upper()
	if st.body>=0:
		for mist in st.mist:
			var loc=app.art.actors[int(st.body)].root.position
			if Vector2(loc.x,loc.z).distance_to(Vector2(mist[0],mist[1]))<mist[2]:
				draw_rect(Rect2(0,0,1280,720),Color("d37431c4"))
	if st.ready>0 and seek:draw_rect(Rect2(0,0,1280,720),Ink)
	var gone_by=clampf(time-last_time,0,0.1)
	last_time=time
	hurt=maxf(0,hurt-gone_by*0.75)
	hit=maxf(0,hit-gone_by*1.6)
	if hurt>0:
		# Red closes in from the edges when a heart is lost
		for i in 14:
			var c=Color(0.78,0.09,0.06,0.115*hurt*(1.0-i/14.0))
			for r in [Rect2(0,0,1280,26*(i+1)*0.7),Rect2(0,720-26*(i+1)*0.7,1280,26*(i+1)*0.7),Rect2(0,0,34*(i+1)*0.7,720),Rect2(1280-34*(i+1)*0.7,0,34*(i+1)*0.7,720)]:draw_rect(r,c)
	var sec=int(st.clock)
	var status=""
	var tint=Cream
	if hide and st.ready<=0:
		var alarm=int(st.alarm)
		status=t("Whistle in %ds","Tsfira f %ds")%alarm
		if st.overdue:status=t("Whistling now","Katseffer daba")
		if alarm<=5 or st.overdue:tint=Red
	elif ffa and st.body>=0:
		status=t("1   Holster","1   Khebbi lferdi") if seek else t("1   Draw gun","1   Khrej lferdi")
	elif seek:
		status=str(int(st.remaining))+t(" hiding"," mkhebbiyin")
	var role_width=body_font.get_string_size(tag,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x
	hud_text(tag,30,27,14,Mint)
	if status:hud_text(status,48+role_width,27,14,tint)
	if seek and st.ready<=0 and not ffa:
		for i in Round.HEARTS:
			var full=i<int(st.hearts)
			var p=Vector2(33+i*27,70)
			var beat=1.0+(0.09*maxf(0,sin(time*7)) if full and int(st.hearts)==1 else 0.0)
			heart(p,11*beat,Ink)
			heart(p,9*beat,Color("ff4d42") if full else Color("35565a"))
			# The heart just lost swells and fades
			if i==int(st.hearts) and hurt>0:heart(p,9+20*(1.0-hurt),Color(1.0,0.3,0.25,hurt*0.8))
	hud_text("%d:%02d"%[int(sec/60.0),sec%60],601,25,21,Red if sec<=12 else Cream,78,Center)
	var score=t("Stolen","Tser9o")+"  %d"%int(st.total)
	if hunt:score=("Prop Hunt    %d pts   (+%d)"%[st.score,st.get("bonus",0)]) if hide else "Prop Hunt"
	var guards=t("Guards","L3essassa")
	var score_width=body_font.get_string_size(score+"    "+guards,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+65
	if ffa:
		hud_text("%d pts"%int(st.score),1080,25,21,Gold,168,HORIZONTAL_ALIGNMENT_RIGHT)
	else:
		hud_text(score+"    "+guards,1274-score_width,27,14,Cream)
		heart(Vector2(1228,36),8,HudShadow)
		heart(Vector2(1228,36),6,Red)
		hud_text(str(int(st.guard_hearts)),1239,27,14,Cream)
	if not app.net.hosting and app.net.ping>0 and Input.is_key_pressed(KEY_TAB):
		hud_text(str(int(app.net.ping))+" ms",1084,122,17,Mint,120,Center)
	if st.ready<=0 or not seek:
		var bubbles=[]
		for i in st.actors.size():
			var row=st.actors[i]
			if row[8]<0 or not app.art.actors[i].root.visible:continue
			var person=app.art.actors[i].root.position
			var from=app.art.actors[app.follow].root.position
			if person.distance_to(from)>8.5 or app.art.cam.is_position_behind(person):continue
			if not Round.sight(Vector2(from.x,from.z),Vector2(person.x,person.z),app.art.haze):continue
			var p=app.art.cam.unproject_position(person+Vector3.UP*2.63)
			if not Rect2(97,239,1086,283).has_point(p) or bubbles.any(func(other):return absf(other.x-p.x)<167 and absf(other.y-p.y)<46):continue
			var word=["Salam!","Fin l9ism?","Dima Maghrib!"][int(row[8])]
			var w=body_font.get_string_size(word,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+26
			boxtext(word,p.x-w/2,p.y-17,w,34,17,Ink,Cream)
			draw_colored_polygon(PackedVector2Array([p+Vector2(-6,15),p+Vector2(6,15),p+Vector2(0,24)]),Cream)
			bubbles.append(p)
		if hide and st.rescue:label_at(Round.TREE,t("Rescue","Fekko"),Mint,2.9,2)
		if seek:
			for ping in st.marks:label_at(Vector2(ping[0],ping[1]),t("Look here","Chouf hna"),Gold,2.91,3)
			var used=0
			for i in range(st.cues.size()-1,-1,-1):
				var c=st.cues[i]
				if hunt and (c[3]==0 or c[3]>=5):
					# A fading bearing, without revealing the whistle's distance.
					var eye=app.art.actors[app.follow].root.position
					var delta=Vector2(c[1]-eye.x,c[2]-eye.z).rotated(app.yaw).normalized()
					var center=Vector2(640,360)+delta*107
					draw_arc(center,12,delta.angle()-0.9,delta.angle()+0.9,12,Color(Gold,clampf(c[4]*0.7,0,1)),4,true)
				if c[3] not in [1,2] or c[4]<0.32:continue
				var word=t("Counter","Bab") if c[3]==1 else t("Rush","Jri")
				label_at(Vector2(c[1],c[2]),word,Mint,2.75,used+1)
				used+=1
				if used==2:break
		if seek and st.gun<=0:
			var col=Gold if mouse_target>=0 else Cream
			var kick=app.art.kick
			var gap=lerpf(9.0,5.0,app.art.zoom)+18*kick+4*smoothstep(0.5,4.0,app.art.actors[app.follow].pace)
			var mid=Vector2(640,360)
			if st.cool>0:col=Color(col,0.45)
			for d in [Vector2.LEFT,Vector2.RIGHT,Vector2.UP,Vector2.DOWN]:
				draw_line(mid+d*(gap-1),mid+d*(gap+11),Ink,5)
				draw_line(mid+d*gap,mid+d*(gap+10),col,2.4)
			draw_circle(mid,3.2,Ink)
			draw_circle(mid,2.0,col)
			# Diagonal ticks confirm a thief was hit.
			if hit>0:
				for d in [Vector2(1,1),Vector2(-1,1),Vector2(1,-1),Vector2(-1,-1)]:
					draw_line(mid+d*9,mid+d*22,Color(Ink,hit),7)
					draw_line(mid+d*10,mid+d*21,Color(Red,hit),3.6)
	var prompt=""
	var color=Gold
	var me=app.art.actors[app.follow].root.position
	var rescue=hide and st.rescue and Vector2(me.x,me.z).distance_to(Round.TREE)<Round.RESCUE_RADIUS
	if hunt and hide:
		var taunt=t("G   Taunt +5","G   Ssda3 +5") if st.get("taunt",0)==0 else "G   %ds"%int(st.taunt)
		prompt=t("F   Change prop     /     R   Smoke","F   Bddel chkel     /     R   Lghbra")+"     /     "+taunt
	elif rescue:
		var delta=Round.TREE-Vector2(me.x,me.z)
		var side=Vector2(-sin(app.yaw),-cos(app.yaw)).dot(delta.normalized())
		prompt=t("Face the olive tree","Dour l zitouna") if side<=0.32 else t("Hold E   /   Bring a friend back","E   /   Rje3 sa7bk")
	elif hide and goal>=0 and not item_taken(goal):
		if st.ready<=0 and not paused:draw_item_target(goal)
		prompt=t("Hold E to steal   /   Scroll to select","E bach tsre9   /   Rouletta bach tkhtar")
	elif seek and st.penalty:
		prompt=t("That was a bystander!    Picking up your gun   %ds","Hadak bri2!    Kathezz lferdi   %ds")%int(st.penalty)
		if ffa:prompt=t("-5 points    Gun ready in %ds","-5 no9at    Tsenna %ds")%int(st.penalty)
		if hunt:prompt=t("Decoy! Picking up your gun   %ds","Ghalta! Kathezz lferdi   %ds")%int(st.penalty)
		color=Red
	elif seek and st.cool>1:prompt=t("Gun ready in ","Tsenna ")+str(int(st.cool))+"s"
	elif ffa and st.down>0:
		prompt=t("Respawn in %ds","Ghatrje3 f %ds")%int(st.down)
	elif st.role=="watch" and st.down>0:
		var by=str(st.get("by",""))
		prompt=(t("You got shot!","Tirou 3lik!") if by=="" else t("Shot by %s","%s li tira 3lik")%by)+t("    Back as a guard in %ds","    Ghatrje3 3essass f %ds")%int(st.down)
		color=Red
	elif st.fired:prompt=t("No hearts left. Watch until the next round","Salaw l9loub. Tferrej 7ta l ddoura jaya")
	elif st.role=="watch" and st.get("by","")!="":
		prompt=t("Shot by %s. Watch the round","%s li tira 3lik. Tferrej")%st.by
		color=Red
	elif hide and st.safe:prompt=t("Protected   ","Me7mi   ")+str(int(st.safe))+"s"
	elif hide and st.auto:prompt=t("Blending in    /    Move to take over","Katmcha m3a nass    /    T7rrek bach t7ekkem")
	if prompt and not st.ready:
		hud_note(prompt,624 if hunt and hide else 573,Red if color==Red else Cream)
		if st.hold>0:
			block(540,610,200,5,HudShadow,2)
			block(540,610,2*st.hold,5,Mint,2)
	if hide or seek or st.role=="blend":
		var winded=st.get("winded",false)
		if winded or st.stamina<100:
			hud_text(t("Out of breath","T3yiti") if winded else t("Shift   Sprint","Shift   Jri"),29,664,14,Red if winded else Cream)
			block(29,687,108,4,HudShadow,2)
			if st.stamina>0:block(29,687,1.08*st.stamina,4,Mint if st.stamina>25 and not winded else Red,2)
		var timers=[]
		if hide and not hunt and st.change>0:timers.append("F  %ds"%int(st.change))
		if hide and st.smoke>0:timers.append("R  %ds"%int(st.smoke))
		if seek and st.call_cd>0:timers.append("R  %ds"%int(st.call_cd))
		if st.get("slip",0)>0:hud_note(t("Slipped!","Zle9ti!"),626,Red)
		if st.has("tricks") and not st.ready:
			var labels=[t("G  Fake whistle","G  Tsfira"),t("Y  Swap","Y  Bddel"),t("H  Hands up","H  Yddik lfo9"),t("B  Peel","B  9chra"),t("U  Guard","U  3essass")]
			for i in labels.size():
				var n=int(st.tricks[i])
				if i==1:
					if n!=0:labels[i]+=t(" (used)"," (salat)") if n<0 else t(" (get closer)"," (9rreb)")
				elif n!=0:labels[i]+=" %ds"%absi(n)
				if i==4 and n<0:labels[i]=t("U  Disguised","U  Mtenkker")+" %ds"%absi(n)
			hud_note("     ".join(labels),628,Mint)
		if timers:hud_note("     ".join(timers),667)
		var voice=t("T   Talk nearby","T   Hder")
		if app.net.local_only:voice=""
		elif not app.voice.enabled:voice=t("F9   Voice off","F9   Sawt mtfi")
		elif app.voice.mic:voice=t("Mic live","Kat-hder")
		elif app.voice.heard>0:voice=t("Voice nearby","Sawt 9rib")
		if voice:hud_text(voice,1132,636,14,Red if app.voice.mic else Mint,130,Center)
		var keys=t("M  Map     Tab  Help     Esc","M  Plan     Tab  3awn     Esc")
		hud_text(keys,1074,675,14,Cream,188,Center)
	else:hud_note(t("Click to switch view    /    Esc   Menu","Cliki bach tbeddel    /    Esc   Menu"),667)
	# Wqef takes priority over news and campus alerts.
	if not st.ready:
		if st.wqef:
			hud_note(t("WQEF!    Hold Space to put your hands up","WQEF!    Espace bach thzz yddik") if hide else t("WQEF!    Watch who keeps moving","WQEF!    Chkoun ba9i kayt7rrek?"),66,Gold)
		elif notice>0 and toast!="":hud_note(toast,66,toast_color)
		if st.get("campus","")!="":
			var hint=""
			match st.campus:
				"class":hint="Fin du cours    /    "+t("Students leaving the lecture hall","Talaba kharjin mn l’amphi")
				"goal":hint="GOAAAAL!    /    "+t("Run to the café, then hold Space to cheer","Jri l 9hwa, chdd Espace bach tchjje3")
				"outage":hint="Coupure de courant    /    "+t("Lights out indoors","Daw tfa f les salles")
				"bus":hint="Lbus ja!    /    "+t("Run to the front gate","Jri l lbab lkbir")
				"photo":hint="Photo de classe    /    "+t("South plaza • Face the gate and hold Space","Ssa7a 9dam lbab • Chouf l lbab w chdd Espace")
				"rain":hint="Chta!    /    "+t("Get indoors","Dkhol tkhba mn chta")
			hud_note(hint+"     "+str(ceili(st.campus_left))+"s",99 if st.wqef or notice>0 else 66,Mint)
	if st.ready>0:draw_intro(mode,tag,hide,seek,intro_banner)
	if Input.is_key_pressed(KEY_TAB) and not paused:draw_guide(mode)
	elif Input.is_key_pressed(KEY_M) and not paused and (not seek or st.ready<=0):campus_map()

func draw_intro(mode,tag,hide,seek,banner):
	var lines=[t("Join the next round.","Dkhol f ddoura jaya.")]
	if hide:
		lines=[t("Face a movable object and hold E for %s seconds.","Dour lchi 7aja kat7errek w b9a daket 3la E %s tania.")%str(Rules.HOLD_SECONDS),
			t("Stay free until time runs out.","B9a mkhebbi 7tta ysali lwe9t."),
			t("After %d seconds, your whistle gets louder until you steal.","Mora %d tania, tsfira kat3la 7tta tsre9.")%Rules.WHISTLE_SECONDS]
	elif seek:
		lines=[t("Watch for a hand going to a pocket. Bystanders whistle quietly too.","Chouf chkoun kaydir yddo f jibo. 7tta nass kayseffro b chwia."),
			t("Catch every thief before time runs out.","Ched cheffara kamlin 9bel ma ysali lwe9t."),
			t("Don't shoot bystanders: you lose a heart and drop your gun.","Ma ttirich 3la bri2: tkhser 9elb w ytih lik lferdi.")]
	if mode==Round.PROP_HUNT:
		if hide:lines=[t("F changes prop. R smokes. G taunts (+5).","F bddel. R lghbra. G dir ssda3 (+5)."),t("Stay hidden until time runs out.","B9a mkhebbi 7tta ysali lwe9t."),t("You whistle every 15 seconds.","Katseffer kol 15 tania.")]
		elif seek:lines=[t("Find the moving objects. Listen for whistles.","Qlleb 3la l7wayj li kayt7erko. Sme3 tsfira."),t("Shoot all hidden players before time runs out.","Ched kolchi 9bel ma ysali lwe9t."),t("Each decoy costs one heart.","Kol ghalta b 9elb.")]
	if mode==Round.FFA and st.body>=0:
		lines=[t("Press 1 to draw or holster your gun.","1 bach tkherrej wla tkhebbi lferdi."),t("Right click to aim. Left click to shoot.","Clic droit visi. Clic gauche tiri."),t("You respawn after 4 seconds.","Ghatrje3 mora 4 tawani.")]
	var colors=[Cream,Mint,Red]
	if banner:
		block(240,113,800,128,Fade,20)
		title(tag+"   /   "+t("Go! Guards in ","Sir! L3essassa f ")+str(int(st.ready)),240,118,24,Gold,800,Center)
		for i in lines.size():txt(lines[i],250,151+i*28,18,colors[i],780,Center)
		return
	block(251,150,778,430,Fade,23)
	title(str(int(st.ready)),251,154,66,Gold,778,Center)
	title(tag,251,227,41,Cream,778,Center)
	for i in lines.size():
		draw_multiline_string(body_font,Vector2(281,314+i*62),lines[i],Center,718,21,2,colors[i])
	draw_multiline_string(body_font,Vector2(311,516),ruleset(mode),Center,658,17,-1,Soft)

func draw_guide(mode):
	block(212,101,856,548,Color("092b32fa"),24)
	title(mode_names()[mode],256,136,37,Gold)
	var objective=t("Guards have 10 minutes to catch all thieves. Stay free to survive.","L3essassa 3ndhom 10 d9aye9 bach ycheddo kolchi. B9a mkhebbi.")
	if mode==Round.PROP_HUNT:objective=t("Hunt every hiding player before time runs out. Listen for whistles every 15s.","Ched kolchi 9bel ma ysali lwe9t. Sme3 tsfira kol 15 tania.")
	if mode==Round.FFA:objective=t("Find the players hiding in the crowd. You respawn in 4 seconds.","L9a l3aba bin nass. Ghatrje3 f 4 tawani.")
	txt(objective,257,186,19,Mint,749)
	draw_multiline_string(body_font,Vector2(257,231),ruleset(mode),HORIZONTAL_ALIGNMENT_LEFT,749,17,2,Cream)
	var rows=[
		["WASD   /   ZQSD",t("Move with keys, aim with mouse. Shift makes noise.","T7rrek. Shift bach tjri, walakin kayban ssout.")],
		["Alt    %s / C"%OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(KEY_Z)),t("Hold for free look, lean left or right.","Chouf 7dak, mil lisser wla limen.")],
		["E    X    Space",t("Hold E for %ss. Steal every %ds to stay quiet. X blends in, Space cheers.","B9a 3la E %ss. Sre9 kol %ds bach ma tsefferch. X tkhba, Space chjje3.")%[str(Rules.HOLD_SECONDS),Rules.WHISTLE_SECONDS]],
		["F    R    M",t("Change clothes at a door, throw spice dust, show the map.","Bddel 7da l bab, dir lghbra, chouf lplan.")],
		[t("Left / Right click","Clic G / D"),t("Guards: shoot, aim. R calls Wqef! G pings.","3essass: tiri, visi. R gol Wqef! G ping.")],
		["T    F9    F8",t("Hold to talk within 10 m, toggle voice, toggle effects.","Hder f 10 m, 7ell w sedd sawt, bddel bruit.")],
		["1    2    3","Salam!      /      Fin l9ism?      /      Dima Maghrib!"],
		["Esc    F11",t("Open menu, toggle fullscreen. The round keeps going.","Menu, plein écran. L'partie mazala khddama.")]]
	if mode==Round.PROP_HUNT:
		rows[2]=["F    G",t("Cycle 12 props. Taunt for +5 points every 12s.","Bddel bin 12 chkel. Dir ssda3 +5 kol 12 tania.")]
		rows[3]=["R    M",t("Props throw smoke. Hold M for the map.","Dir lghbra. M bach tchouf lplan.")]
		rows[4]=["LMB    RMB    G",t("Shoot, aim, mark a suspect.","Tiri, visi, 3ellem.")]
	elif mode==Round.FFA:
		rows[2]=["1",t("Draw or holster your gun.","Khrej wla khebbi lferdi.")]
		rows[3]=["M",t("Show the map.","Chouf lplan.")]
		rows[4]=["LMB    RMB",t("Shoot, aim.","Tiri, visi.")]
		rows[6]=["2    3","Fin l9ism?      /      Dima Maghrib!"]
	else:
		rows.insert(4,["G    Y    H    B    U",t("Fake whistle, swap once, hands up, peel, guard disguise (5s).","Tsfira, bddel merra, yddik lfo9, 9chra, lbess 3essass (5s).")])
	var spacing=38 if rows.size()>8 else 43
	for i in rows.size():
		txt(rows[i][0],256,269+i*spacing,17,Mint,170)
		txt(rows[i][1],432,269+i*spacing,18,Cream,601)

# The plan is a true orthographic render of campus_map.glb (see ../plan.gd).
# The plan labels the six stands for thieves.
const PLAN=preload("res://campus_plan.png")
const MAP_SCALE=6.75
const MAP_RECT=Rect2(204,100,648,540)
const ORIGIN=Vector2(528,359.875)

func campus_map():
	if st.body<0:return
	var a=app.art.actors[app.follow].root.position
	var ground=Vector2(a.x,a.z)
	var you=ORIGIN+ground*MAP_SCALE
	var hide=st.role=="hide" and st.mode!=Round.PROP_HUNT
	draw_rect(Rect2(0,0,1280,720),Color("001e29bd"))
	block(178,36,924,630,Ink,24)
	star(Vector2(221,70),13,Gold,Ink)
	title("LA FAC",246,49,33,Cream)
	txt(t("Campus map","Plan dyal la fac"),375,58,19,Mint)
	txt(t("Release M to close","Tle9 M bach tsedd"),761,58,18,Soft,313,HORIZONTAL_ALIGNMENT_RIGHT)
	draw_texture_rect(PLAN,MAP_RECT,false)
	for r in Round.COVERS:
		draw_rect(Rect2(ORIGIN+r.position*MAP_SCALE,r.size*MAP_SCALE),Color("80543091"))
	if hide and st.rescue:
		var tree=ORIGIN+Round.TREE*MAP_SCALE
		draw_arc(tree,Round.RESCUE_RADIUS*MAP_SCALE,0,TAU,48,Mint,4,true)
		boxtext(t("Rescue","Fekko"),tree.x-40,tree.y-16,80,32,16,Ink,Mint)
	if hide:
		txt(t("CAMPUS STANDS","BLAYS LBYE3"),872,111,16,Mint)
		for i in Round.STALLS.size():
			var collected=item_taken(i)
			var col=Dark if collected else SHOP_COLORS[i]
			var y=149+i*48
			var mark="✓" if collected else str(i+1)
			var mark_color=Soft if collected else Ink
			draw_circle(Vector2(888,y+16),13,col,true,-1,true)
			txt(mark,873,y+5,17,mark_color,30,Center)
			txt(shop(i),911,y+3,19,Soft if collected else Cream,166)
			var pin=ORIGIN+Round.item_position(i)*MAP_SCALE
			draw_circle(pin,14,Ink,true,-1,true)
			draw_circle(pin,11,col,true,-1,true)
			txt(mark,pin.x-14,pin.y-10,16,mark_color,28,Center)
		draw_line(Vector2(872,444),Vector2(1070,444),Dark,2)
	var f=Vector2(-sin(app.yaw),-cos(app.yaw))
	var side=f.orthogonal()
	draw_circle(you,14,Ink,true,-1,true)
	var arrow=PackedVector2Array([you+f*14,you-f*8+side*9,you-f*4,you-f*8-side*9])
	draw_colored_polygon(arrow,Cream)
	var legend_y=462 if hide else 111
	draw_colored_polygon(PackedVector2Array([Vector2(888,legend_y),Vector2(879,legend_y+22),Vector2(888,legend_y+18),Vector2(897,legend_y+22)]),Cream)
	txt(t("You","Nta"),909,legend_y,18,Cream)
	if hide:
		txt("✓",877,504,18,Soft,23,Center)
		txt(t("Already stolen","Tser9at"),909,504,18,Soft)
		var message=t("You can also steal movable objects across campus.","T9der 7tta tsre9 l7wayj lli kayt7errko f la fac.")
		draw_multiline_string(body_font,Vector2(872,555),message,HORIZONTAL_ALIGNMENT_LEFT,200,18,-1,Soft)

var reveal=Vector2.ZERO
var marker=Vector2.ZERO
var progress=0.0
var freeze=false

func draw_replay():
	var clip=st.clip
	var lines={
		"miss":t("shot an innocent!","ched wa7ed bari2!"),
		"caught":t("got caught!","tchedd!"),
		"items":t("stole an item!","khda l9adya"),
		"change":t("changed disguise!","bdel chekl!"),
		"slip":t("slipped on a banana peel!","tzle9 f 9chra!"),
		"swap":t("swapped with a student!","bdel blassto m3a talib!"),
		"near":t("hid in plain sight","7da l3essass bla ma yfi9"),
		"actor":t("fooled the guards","fer7 m3a nass"),
		"run":t("took off running","bda kayjri"),
		"time":t("at the final whistle","b9a 7tta lakhir")}
	boxtext(t("REPLAY","I3ADA"),50,32,158,46,22,Ink,Gold)
	draw_colored_polygon(PackedVector2Array([marker,marker+Vector2(-13,-19),marker+Vector2(13,-19)]),Gold)
	if freeze:draw_arc(marker+Vector2(0,60),75,0,TAU,64,Gold,4,true)
	if reveal!=Vector2.ZERO:
		var anchor=Vector2(clampf(reveal.x,110,1170),clampf(reveal.y-74,102,512))
		draw_line(reveal,anchor,Mint,4,true)
		draw_circle(reveal,6,Mint)
		boxtext(t("REAL PROP","MKHEBBI") if st.mode==Round.PROP_HUNT else t("REAL THIEF","CHEFFAR"),anchor.x-93,anchor.y-22,186,44,18,Ink,Mint)
	block(0,590,1280,130,MenuDark,0)
	title(clip.label+"  "+lines[clip.kind],40,616,35,Cream,1200,HORIZONTAL_ALIGNMENT_CENTER)
	block(50,685,1180,6,Color("366060"),3)
	block(50,685,1180*progress,6,Gold,3)

var award_view=true

func toggle_awards():
	award_view=not award_view
	show_page("end")

func draw_awards():
	title(t("Awards","Jawa2iz"),638,88,34,Gold)
	var names=["Oscar dyal Tmtil","L3essass L3ma","Cheffar Pro","M9ewed","Malek Katjri?"]
	var notes=[t("Time blending in","Lwe9t m3a nass"),t("Innocent NPCs shot","Nass li tiri 3lihom ghalat"),t("Items stolen","L7wayj li tser9o"),t("Longest streak near a guard","Kter we9t 7da l3essass"),t("Time sprinting","Lwe9t dyal ljri")]
	for i in 5:
		var row=st.awards[i]
		var y=153+i*79
		var earned=row[1]>0
		block(625,y,544,72,Color("ffffff10"),9)
		title(names[i],642,y+7,24,Cream)
		txt(notes[i],642,y+39,16,MenuSoft)
		var who=t("Unclaimed","7tta wa7ed")
		if earned:
			who=row[0][int(time/2.5)%row[0].size()]
			if row[0].size()>1:who+="  "+t("(tie)","(ta3adol)")
			var metric=str(int(row[1])) if i in [1,2] else "%.1f s"%(row[1]*0.1)
			txt(metric,930,y+38,19,Gold,219,HORIZONTAL_ALIGNMENT_RIGHT)
		txt(who,890,y+10,18,Mint if earned else MenuSoft,259,HORIZONTAL_ALIGNMENT_RIGHT)
