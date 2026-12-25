extends SceneTree
const Net=preload("res://wire.gd")
var host=Net.new()
var guest=Net.new()
var stage=0
var start
var online
var sent=0
var clock
var data=PackedByteArray()
var guest_id
var pre

func _initialize():
	start=Time.get_ticks_msec()
	online="online" in OS.get_cmdline_user_args()
	host.host("TestHost",online,ProjectSettings.globalize_path("res://../cloudflared.exe"))
	if not online:
		host.key="0123456789abcdef0123456789abcdef"
		host.server.listen(0,"127.0.0.1")
		host.code="test"
	print("Online transport ",online)
	data.resize(320)
	for i in 320:data[i]=128+int(33*sin(i*0.055))

func check(ok):
	print("Success ",ok," at stage ",stage," elapsed ms ",Time.get_ticks_msec()-start)
	if not ok:print(host.error," ",guest.error)
	guest.close()
	host.close()
	quit(0 if ok else 1)
	return true

func _process(dt):
	OS.delay_msec(5)
	var now=Time.get_ticks_msec()
	host.poll(dt)
	guest.poll(dt)
	var g=host.game
	var st=guest.state
	if host.error or guest.error or now-start>86000:return check(false)
	if stage==0 and host.code:
		if online:guest.join("TestGuest",host.code)
		else:guest.dial("TestGuest","ws://127.0.0.1:"+str(host.server.get_local_port())+"/campus",host.key)
		stage=1
	elif stage==1 and st.get("phase")=="room":
		print("Guest joined, attempts ",guest.attempts)
		guest_id=g.members.keys()[1]
		g.start()
		g.seconds=100
		var h=g.members[1]
		h.cool=0
		var m=g.members[guest_id]
		g.crowd[h.body].p=g.approach(0)+Vector2(3,0)
		g.crowd[m.body].p=g.approach(0)+Vector2(1.9,0)
		stage=2
	elif stage==2 and st.get("phase")=="play":
		if st.role!="hide" or host.state.role!="seek" or not st.has("alarm") or st.mode!=1:return check(false)
		guest.speak(data)
		host.speak(data)
		stage=3
	elif stage==3 and now-sent>=48:
		sent=now
		var m=g.members[guest_id]
		guest.move(Vector2.LEFT if g.crowd[m.body].p.x> g.approach(0).x+0.4 else Vector2.ZERO,true,false,false,-PI/2,0)
		if st.total==1 and st.runs==1 and host.inbox.size()>0 and guest.inbox.size()>0:
			if host.state.has("alarm") or host.state.has("runs") or host.state.total!=1 or host.inbox[0].slice(1)!=data or guest.inbox[0].slice(1)!=data:return check(false)
			print("Private timer, public count, movement, interaction, bidirectional synthetic voice verified")
			guest.move(Vector2.ZERO,false,false)
			pre=g.crowd[m.body].skin
			guest.action("uniform")
			guest.action("change")
			stage=4
	elif stage==4 and st.change>0:
		if st.tricks[4]>=0 or not st.actors[int(st.body)][11] or int(st.actors[int(st.body)][5])==pre:return check(false)
		host.shoot(int(st.body))
		stage=5
	elif stage==5 and st.role=="seek":
		if host.state.role!="hide":return check(false)
		print("Disguise and guard swap verified")
		g.members[1].safe=0
		g.members[guest_id].cool=0
		guest.shoot(host.state.body)
		stage=6
	elif stage==6 and st.role=="hide":
		print("Guest tag verified")
		g.seconds=0.15
		stage=7
	elif stage==7 and st.phase=="end":
		if st.clip.frames.is_empty() or st.awards.size()!=5:return check(false)
		host.game.lobby()
		g.settings.mode=2
		stage=8
	elif stage==8 and st.phase=="room" and st.settings.mode==2:
		g.start()
		g.seconds=99
		g.campus.deck.push_back("outage")
		g.campus.until_next=0
		g.members[guest_id].cool=0
		g.crowd[g.members[1].body].p=Vector2(-10,7)
		g.crowd[g.members[guest_id].body].p=Vector2(-7,7)
		stage=9
	elif stage==9 and st.phase=="play" and st.round==2:
		if st.role!="seek" or st.campus!="outage" or st.campus_left<=0:return check(false)
		print("Rematch with rotating guard verified")
		guest.shoot(host.state.body)
		stage=10
	elif stage==10 and st.phase=="end":
		return check(st.clip.kind=="caught" and st.result=="caught" and host.state.result=="caught")
	return false
