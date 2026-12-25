extends RefCounted
# Clients in a room must agree on the round rules and state.
const PROTOCOL=108
const Round = preload("res://match.gd")
const TUNNEL_HASH = "6957105acaf646bd45a85f651057bde93738a7124dc41d6324f8abfe530a7264"
var server=TCPServer.new()
var game=Round.new()
var hosting=false
var local_only=false
var peers={}
var next_peer=2
var link
var code=""
var key=""
var tunnel={}
var logs=""
var error=""
var state={}
var address_cache=""
var retry_delay=0.0
var attempts=0
var wait_time=0.0
var send_in=0.0
var my_name=""
var hello=false
var inbox=[]
var voice_rate={}
var sequence=0
var history=[]
var ahead=Vector2.ZERO
var ahead_vel=Vector2.ZERO
var ping=0
var self_role=""
var frames=[]
var drift=0.0
var seen_tick=0.0

# Prediction only affects the local view. All actions and catches still use
# host collision, stamina, line of sight and positions.
func sync_prediction(st):
	if st.phase!="play" or st.role=="watch" or self_role!=st.role or st.get("auto",false) or st.round!=state.get("round",0):
		self_role=st.get("role","")
		history=[]
		ahead=Vector2.ZERO
		return
	var now=Time.get_ticks_msec()
	var ack=st.get("ack",0)
	while history.size() and (history[0].id<ack or now-history[0].time>1200):history.pop_front()
	if not history.size():return
	if history[0].id==ack:ping=roundi(lerpf(float(ping),float(now-history[0].time),0.25))
	var row=st.actors[int(st.body)]
	ahead=Vector2(row[0],row[1])*0.01
	ahead_vel=Vector2(st.vel[0],st.vel[1])
	for i in history.size():
		var v=history[i]
		var span=(history[i+1].time if i+1<history.size() else now)-v.time
		predict(v.dir,v.run,minf(0.09,span*0.001),st)

func predict(dir,run,dt,st):
	if st.get("slip",0)>0:return
	var guard=st.role=="seek" and st.mode!=Round.FFA
	var speed=(Round.GUARD_SPRINT_SPEED if guard else 5.2) if run and not st.winded and st.stamina>0 else (3.65 if guard else 2.55)
	# Same small slices as the host, so both land in the same place.
	var n=maxi(1,ceili(dt/0.034))
	for i in n:
		var moved=Round.glide(ahead,ahead_vel,dir*speed,dt/n)
		ahead=moved[0]
		ahead_vel=moved[1]

# Guests watch everyone a tenth of a second late, sliding between two real updates.
func remember(st):
	if st.phase!="play":
		frames=[]
		return
	if frames.size() and (frames.back().round!=st.round or frames.back().tick>st.tick):frames=[]
	var late=Time.get_ticks_msec()-st.tick*1000.0
	drift=late if frames.is_empty() or late-drift>400 else minf(drift+2.0,late)
	frames.append({"round":st.round,"tick":float(st.tick),"actors":st.actors.duplicate(true)})
	if frames.size()>12:frames.pop_front()

func smooth():
	if frames.is_empty() or state.get("phase","")!="play":return
	var t=clampf((Time.get_ticks_msec()-drift)*0.001-0.1,frames[0].tick,frames.back().tick)
	seen_tick=t
	while frames.size()>2 and frames[1].tick<=t:frames.pop_front()
	if frames.size()<2:return
	var a=frames[0]
	var b=frames[1]
	var k=clampf((t-a.tick)/maxf(0.001,b.tick-a.tick),0,1)
	for i in mini(state.actors.size(),mini(a.actors.size(),b.actors.size())):
		var from=a.actors[i]
		var to=b.actors[i]
		var row=state.actors[i]
		if (from[12] if from.size()>12 else 0)!=(to[12] if to.size()>12 else 0):from=to
		if absf(from[0]-to[0])+absf(from[1]-to[1])>250:from=to
		row[0]=lerpf(from[0],to[0],k)
		row[1]=lerpf(from[1],to[1],k)
		row[2]=lerp_angle(from[2]*0.01,to[2]*0.01,k)*100
		row[3]=lerpf(from[3],to[3],k)

func humans():
	return game.members.keys().filter(func(id):return id>0).size()

func yes(v):
	return v is bool and v

func local_view(dir,run,dt):
	if hosting or not history.size() or state.role=="watch" or state.auto or state.ready>0:return
	var row=state.actors[int(state.body)]
	if ahead==Vector2.ZERO:ahead=Vector2(row[0],row[1])*0.01
	predict(dir,run,dt,state)
	row[0]=roundi(ahead.x*100)
	row[1]=roundi(ahead.y*100)
	row[3]=roundi(ahead_vel.length()*10)
	if dir.length_squared()>0.01:row[2]=roundi(Round.bearing(dir)*100)

func host(nickname,online,helper=""):
	hosting=true
	local_only=not online
	game.enter(1,nickname)
	state=game.snapshot(1)
	if not online:return
	if server.listen(0,"127.0.0.1")!=OK:
		error="Could not open a game socket. Try again."
		return
	key=Crypto.new().generate_random_bytes(16).hex_encode()
	if helper.is_empty():helper=OS.get_executable_path().get_base_dir().path_join("cloudflared.exe")
	if OS.has_feature("editor") and FileAccess.file_exists("res://../cloudflared.exe"):
		helper=ProjectSettings.globalize_path("res://../cloudflared.exe")
	if not FileAccess.file_exists(helper) or FileAccess.get_sha256(helper)!=TUNNEL_HASH:
		error="Keep the original cloudflared.exe next to Chkoun.exe. Extract the whole game folder."
		return
	tunnel=OS.execute_with_pipe(helper,["tunnel","--no-autoupdate","--protocol","http2","--url","http://127.0.0.1:"+str(server.get_local_port())],false)
	if tunnel.is_empty():error="Could not start the online helper. Check the extracted game folder."

func join(nickname,invite):
	var parts=invite.strip_edges().to_lower().split(":")
	var regex=RegEx.new()
	regex.compile("^[a-z0-9-]{3,120}$")
	if parts.size()!=3 or parts[0]!="fac1" or regex.search(parts[1])==null or parts[2].length()!=32 or not parts[2].is_valid_hex_number():
		error="Paste the full invite starting with FAC1: from your host."
		return
	dial(nickname,"wss://"+parts[1]+".trycloudflare.com/campus",parts[2])

func dial(nickname,address,password):
	my_name=nickname
	key=password
	address_cache=address
	attempts+=1
	hello=false
	wait_time=0.0
	link=WebSocketPeer.new()
	link.inbound_buffer_size=524288
	link.heartbeat_interval=6
	if link.connect_to_url(address)!=OK:error="Connection failed. Ask for a fresh invite."

func check_tunnel(dt):
	wait_time+=dt
	for stream in [tunnel.stderr,tunnel.stdio]:
		var n=stream.get_length()
		if n>0:
			logs=(logs+stream.get_buffer(mini(8192,n)).get_string_from_utf8()).right(12000)
	if code.is_empty():
		var regex=RegEx.new()
		regex.compile("https://([a-z0-9-]+)\\.trycloudflare\\.com")
		var found=regex.search(logs)
		if found and "Registered tunnel connection" in logs:
			code="FAC1:"+found.get_string(1)+":"+key
		elif wait_time>48:error="Could not reach Cloudflare. Check your connection and retry Host Game."
	if not OS.is_process_running(tunnel.pid):
		error="Online room closed. Check your internet or Cloudflare settings, then host again."

func poll(dt):
	if not error.is_empty():return
	if hosting:
		if not tunnel.is_empty():check_tunnel(dt)
		if server.is_listening() and server.is_connection_available():
			var stream=server.take_connection()
			if peers.size()<16 and stream:
				stream.set_no_delay(true)
				var sock=WebSocketPeer.new()
				sock.inbound_buffer_size=16384
				sock.outbound_buffer_size=524288
				sock.max_queued_packets=24
				sock.heartbeat_interval=6
				if sock.accept_stream(stream)==OK:
					peers[next_peer]={"socket":sock,"elapsed":0.0,"ok":false,"rate":0.0,"seen":Time.get_ticks_msec()}
					next_peer+=1
		for id in peers.keys():serve(id,dt)
		game.step(dt)
		state=game.snapshot(1)
		send_in-=dt
		if send_in<=0:
			send_in=maxf(send_in+0.05,0.0) if game.phase=="play" else 0.25
			for id in peers:
				var p=peers[id]
				if p.ok and p.socket.get_ready_state()==WebSocketPeer.STATE_OPEN and p.socket.get_current_outbound_buffered_amount()<16000:
					var frame=game.snapshot(id)
					if frame.phase=="end" and p.get("sent",-1)==frame.round:frame.erase("clip")
					frame.ack=p.get("ack",0)
					# 255 can never start a voice frame, which begins with a body number
					var packed=PackedByteArray([255])
					packed.append_array(JSON.stringify(frame).to_utf8_buffer().compress(FileAccess.COMPRESSION_DEFLATE))
					if p.socket.put_packet(packed)==OK and frame.has("clip"):p.sent=frame.round
	elif retry_delay>0:
		retry_delay-=dt
		if retry_delay<=0:dial(my_name,address_cache,key)
	elif link:
		link.poll()
		wait_time+=dt
		if link.get_ready_state()==WebSocketPeer.STATE_OPEN:
			if not hello:
				link.send_text(JSON.stringify({"v":PROTOCOL,"key":key,"name":my_name}))
				hello=true
			while link.get_available_packet_count():
				var packet=link.get_packet()
				if packet.size()<2 or link.was_string_packet():continue
				if packet[0]!=255:
					if packet.size()==321 and inbox.size()<24:inbox.append(packet)
					continue
				var msg=JSON.parse_string(packet.slice(1).decompress_dynamic(524288,FileAccess.COMPRESSION_DEFLATE).get_string_from_utf8())
				if msg is Dictionary and msg.has("phase") and msg.has("actors") and msg.has("players"):
					msg.taken=msg.get("taken",[]).map(func(v):return int(v))
					Round.sync_loot(msg.taken)
					sync_prediction(msg)
					remember(msg)
					if msg.phase=="end" and not msg.has("clip") and state.get("round")==msg.round:msg.clip=state.get("clip",{})
					state=msg
					wait_time=0.0
			smooth()
		if link.get_ready_state()==WebSocketPeer.STATE_CLOSED or wait_time>18:
			if state.is_empty() and attempts<9 and link.get_close_code()!=1008:
				link.close()
				retry_delay=3.2
			else:
				error="This room is full. Eight players is the limit." if link.get_close_reason()=="full" else "Room unavailable, full or closed. Ask the host for a fresh invite."

func serve(id,dt):
	var p=peers[id]
	var sock=p.socket
	sock.poll()
	p.elapsed+=dt
	# Real time, so messages piling up behind a hitch do not look like flooding
	var now=Time.get_ticks_msec()
	p.rate=maxf(0,p.rate-(now-p.seen)*0.068)
	p.seen=now
	if sock.get_ready_state()==WebSocketPeer.STATE_CLOSED or (not p.ok and p.elapsed>8):
		if p.ok:game.leave(id)
		peers.erase(id)
		return
	while sock.get_available_packet_count()>0:
		p.rate+=1
		var raw=sock.get_packet()
		if raw.size()>500 or p.rate>3000:
			sock.close(1008)
			return
		if p.rate>400:continue
		if not sock.was_string_packet():
			if p.ok and raw.size()==320:relay(id,raw)
			continue
		var msg=JSON.parse_string(raw.get_string_from_utf8())
		if not msg is Dictionary:continue
		if not p.ok:
			if not msg.get("key") is String or msg.key!=key or not msg.get("v") is float or msg.v!=PROTOCOL or not msg.get("name") is String:
				sock.close(1008)
				return
			if humans()>=8:
				sock.close(1008,"full")
				return
			var nick=msg.name.strip_edges().replace("\n"," ").replace("\r"," ").replace("\t"," ").left(16)
			game.enter(id,nick)
			p.ok=true
			send_in=0.0
		elif msg.get("action") is String:
			game.action(id,msg.action)
		elif typeof(msg.get("mark"))==TYPE_FLOAT:
			game.mark(id,int(msg.mark))
		elif typeof(msg.get("shoot"))==TYPE_FLOAT and typeof(msg.get("look"))==TYPE_FLOAT and typeof(msg.get("tilt"))==TYPE_FLOAT:
			if is_finite(msg.shoot) and is_finite(msg.look) and is_finite(msg.tilt):
				var back=0.0
				if msg.get("seen") is float and is_finite(msg.seen):back=clampf(game.tick-msg.seen,0.0,Round.REWIND)
				game.shoot(id,int(clampf(msg.shoot,-1,999)),fmod(msg.look,TAU),clampf(msg.tilt,-1.4,1.4),back)
		elif typeof(msg.get("x"))==TYPE_FLOAT and typeof(msg.get("z"))==TYPE_FLOAT:
			var vec=Vector2(msg.x,msg.z)
			if vec.is_finite() and vec.length_squared()<=2.01:
				var look=msg.get("look",0.0)
				var lean=msg.get("lean",0.0)
				if typeof(look)==TYPE_FLOAT and is_finite(look) and typeof(lean)==TYPE_FLOAT and is_finite(lean):
					if typeof(msg.get("seq"))==TYPE_FLOAT and is_finite(msg.seq):p.ack=clampi(int(msg.seq),0,1000000000)
					var requested=msg.get("item",-1.0)
					if typeof(requested)!=TYPE_FLOAT or not is_finite(requested):return
					game.control(id,vec,yes(msg.get("use")),yes(msg.get("jump")),yes(msg.get("run")),fmod(look,TAU),clampi(int(lean),-1,1),int(clampf(requested,-2,Round.item_count())))

func move(dir,using,celebrate,run=false,look=0.0,lean=0,requested=-1):
	if hosting:game.control(1,dir,using,celebrate,run,look,lean,requested)
	elif link and link.get_ready_state()==WebSocketPeer.STATE_OPEN:
		sequence+=1
		history.append({"id":sequence,"dir":dir,"run":run,"time":Time.get_ticks_msec()})
		if history.size()>40:history.pop_front()
		link.send_text(JSON.stringify({"seq":sequence,"x":dir.x,"z":dir.y,"use":using,"jump":celebrate,"run":run,"look":look,"lean":lean,"item":requested}))

func action(keyname):
	if hosting:game.action(1,keyname)
	elif link and link.get_ready_state()==WebSocketPeer.STATE_OPEN:link.send_text(JSON.stringify({"action":keyname}))

func speak(packet):
	if hosting:relay(1,packet)
	elif link and link.get_ready_state()==WebSocketPeer.STATE_OPEN and link.get_current_outbound_buffered_amount()<4096:
		link.put_packet(packet)

func relay(id,packet):
	if game.phase!="play" or not game.members.has(id) or packet.size()!=320:return
	var from=game.members[id]
	if from.body<0 or from.out:return
	var now=Time.get_ticks_msec()
	if now<voice_rate.get(id,0)-200:return
	voice_rate[id]=maxi(voice_rate.get(id,0),now)+38
	var frame=PackedByteArray([from.body])
	frame.append_array(packet)
	var p=game.crowd[from.body].p
	for other in game.members:
		var to=game.members[other]
		if other==id or other<0 or to.out or to.body<0:continue
		if p.distance_to(game.crowd[to.body].p)>=10:continue
		if other==1:
			if inbox.size()<24:inbox.append(frame)
		elif peers.has(other):
			var sock=peers[other].socket
			if sock.get_ready_state()==WebSocketPeer.STATE_OPEN and sock.get_current_outbound_buffered_amount()<12000:sock.put_packet(frame)

func mark(idx):
	if hosting:game.mark(1,idx)
	elif link and link.get_ready_state()==WebSocketPeer.STATE_OPEN:link.send_text(JSON.stringify({"mark":idx}))

func shoot(idx,look=null,tilt=0.0):
	if hosting:game.shoot(1,idx,look,tilt)
	elif link and link.get_ready_state()==WebSocketPeer.STATE_OPEN:
		if look==null:
			var a=state.actors[int(state.body)]
			var b=state.actors[idx]
			look=Round.bearing(Vector2(b[0]-a[0],b[1]-a[1]))
		# People on screen ease into place about 0.05 s behind the update being shown
		link.send_text(JSON.stringify({"shoot":idx,"look":look,"tilt":tilt,"seen":maxf(0.0,seen_tick-0.05)}))

func close():
	if link:link.close()
	for p in peers.values():p.socket.close()
	peers.clear()
	server.stop()
	if not tunnel.is_empty():
		if OS.is_process_running(tunnel.pid):OS.kill(tunnel.pid)
		tunnel.clear()
	code=""
	key=""
	logs=""
