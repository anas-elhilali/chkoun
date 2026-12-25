extends SceneTree
const Net=preload("res://wire.gd")
var host=Net.new()
var guests=[]
var stage=0
var start=0
var last=0
var ids
var c
var d
var e
var voice=PackedByteArray()
func _initialize():
	start=Time.get_ticks_msec()
	host.host("Host",false)
	host.key="1234567890abcdef1234567890abcdef"
	host.server.listen(0,"127.0.0.1")
	for i in 7:
		var client=Net.new()
		client.dial("Guest "+str(i),"ws://127.0.0.1:"+str(host.server.get_local_port())+"/campus",host.key)
		guests.append(client)
	voice.resize(320)
	voice.fill(128)

func finish(ok):
	print("Eight players / stage ",stage," passed ",ok)
	for client in guests:client.close()
	host.close()
	quit(0 if ok else 1)
	return true

func _process(dt):
	OS.delay_msec(4)
	host.poll(dt)
	for client in guests:
		client.poll(dt)
		if client.error:return finish(false)
	var now=Time.get_ticks_msec()
	if now-start>17000:return finish(false)
	var g=host.game
	if stage==0:
		if g.members.size()!=8 or guests.any(func(client):return client.state.get("players",[]).size()!=8):return false
		g.settings.guards=2
		g.settings.density=2
		g.start()
		g.seconds=101
		ids=g.members.keys()
		stage=1
	elif stage==1:
		if guests.any(func(client):return client.state.phase!="play"):return false
		var seen=[]
		for client in guests:
			if client.state.body in seen or client.state.actors.size()!=54:return finish(false)
			seen.append(client.state.body)
		print("Eight distinct views. Two guards, six thieves, 46 bystanders")
		if g.active(true)!=2 or g.active(false)!=6:return finish(false)
		c=guests.filter(func(client):return client.state.role=="hide")[0]
		d=guests.filter(func(client):return client.state.role=="seek")[0]
		e=guests.filter(func(client):return client.state.role=="hide")[1]
		for id in ids:
			var m=g.members[id]
			m.cool=0
			g.crowd[m.body].p=Vector2(15,9)
			if m.body==c.state.body:
				g.crowd[m.body].p=g.approach(0)
		g.crowd[g.members[1].body].p=g.approach(0)+Vector2(3,0)
		g.crowd[int(d.state.body)].p=g.approach(0)+Vector2(4,0)
		g.crowd[int(e.state.body)].p=g.approach(0)+Vector2(1,0)
		d.action("call")
		stage=2
	elif stage==2:
		if now-last>48:
			last=now
			c.move(Vector2.ZERO,true,false,false,-PI/2)
			e.move(Vector2.ZERO,false,true)
			d.speak(voice)
		if c.state.total==1:
			if not c.state.wqef or host.state.actors[int(e.state.body)][4]!=7 or e.state.runs!=0:return finish(false)
			if not c.inbox.size() or not host.inbox.size() or guests.any(func(client):return client!=c and client!=e and client.inbox.size()>0):return finish(false)
			print("Local Wqef responses, theft and voice distance filtering verified")
			c.move(Vector2.ZERO,false,false)
			d.mark(c.state.body)
			stage=3
	elif stage==3 and e.state.total==1 and host.state.marks.size()>0:
		if c.state.runs!=1 or d.state.has("alarm") or e.state.marks.size()!=0:return finish(false)
		print("Timer privacy and guards-only ping verified")
		d.shoot(c.state.body)
		stage=4
	elif stage==4 and c.state.role=="seek":
		if c.state.cool<=0 or c.state.hearts!=3 or c.state.remaining!=5:return finish(false)
		print("Recruitment and grace period verified")
		g.seconds=0.01
		stage=5
	elif stage==5 and guests.all(func(client):return client.state.phase=="end"):
		if guests.any(func(client):return client.state.result!="survived" or client.state.players[0][1]!=0):return finish(false)
		if c.state.won or not e.state.won:return finish(false)
		g.start()
		stage=6
	elif stage==6 and guests.all(func(client):return client.state.phase=="play"):
		print("Scoreboard and automatic role rotation verified")
		return finish(host.state.role=="hide" and guests.filter(func(client):return client.state.role=="seek").size()==2)
	return false
