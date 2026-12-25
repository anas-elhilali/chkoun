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
	if host.error or guest.error or now-start>10000:return check(false)
	if stage==0 and host.code:
		if online:guest.join("TestGuest",host.code)
		else:guest.dial("TestGuest","ws://127.0.0.1:"+str(host.server.get_local_port())+"/campus",host.key)
		stage=1
	elif stage==1 and st.get("phase")=="room":
		print("Guest joined, attempts ",guest.attempts)
		guest_id=g.members.keys()[1]
		g.settings.mode=4
		g.start()
		g.seconds=100
		stage=2
	elif stage==2 and st.get("phase")=="play":
		if st.mode!=4 or st.role!="hide":return check(false)
		pre=st.actors[int(st.body)][10]
		guest.action("change")
		guest.action("taunt")
		stage=3
	elif stage==3 and st.actors[int(st.body)][10]!=pre and st.get("bonus",0)==5:
		return check(st.actors[int(st.body)][10]==g.crowd[g.members[guest_id].body].form)
	return false
