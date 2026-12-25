extends SceneTree
const Net=preload("res://wire.gd")
var host=Net.new()
var guest=Net.new()
var stage=0
var start
func _initialize():
	start=Time.get_ticks_msec()
	host.host("Host",false)
	host.key="0123456789abcdef0123456789abcdef"
	host.server.listen(0,"127.0.0.1")
	host.code="test"
	guest.dial("Guest","ws://127.0.0.1:"+str(host.server.get_local_port())+"/campus",host.key)

func _process(dt):
	OS.delay_msec(5)
	host.poll(dt)
	guest.poll(dt)
	var g=host.game
	var st=guest.state
	if Time.get_ticks_msec()-start>12000:
		print("FAIL at ",stage,host.error,guest.error)
		quit(1)
		return true
	if stage==0 and st.get("phase")=="room":
		g.settings.mode=g.FFA
		g.start()
		g.seconds=60
		g.crowd[g.members[1].body].p=Vector2(0,14)
		g.crowd[g.members.values()[1].body].p=Vector2(2,14)
		stage=1
	elif stage==1 and st.get("role")=="blend":
		guest.action("draw")
		stage=2
	elif stage==2 and st.role=="seek" and host.state.actors[int(st.body)][13]:
		guest.shoot(g.members[1].body)
		stage=3
	elif stage==3 and st.score==10 and host.state.down>0:
		stage=4
	elif stage==4 and host.state.role=="blend":
		guest.shoot(-1,0.0)
		stage=5
	elif stage==5 and st.score==5 and st.penalty>0:
		g.seconds=0.01
		stage=6
	elif stage==6 and st.phase=="end" and st.won and not host.state.won:
		print("PASS local guest draw, kill, respawn, miss and win")
		guest.close()
		host.close()
		quit()
		return true
	return false
