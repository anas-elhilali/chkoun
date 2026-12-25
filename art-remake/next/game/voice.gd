extends Node
# Microphone playback only exists while a player deliberately holds T.
# 40 ms mono frames at 8 kHz, 8-bit logarithmic companding, no recording.
var capture
var mic
var streams={}
var talking=false
var enabled=true
var decode=PackedFloat32Array()
var heard=0.0

func _ready():
	for i in 256:
		var v=(float(i)-128.0)/127.0
		decode.append(signf(v)*(pow(256.0,absf(v))-1.0)/255.0)
	var idx=AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(idx,"LocalTalk")
	capture=AudioEffectCapture.new()
	capture.buffer_length=0.22
	AudioServer.add_bus_effect(idx,capture)
	AudioServer.set_bus_mute(idx,true)

func stop_mic():
	if mic:
		mic.stop()
		mic.stream=null
		mic.queue_free()
		mic=null
		capture.clear_buffer()
	talking=false

func reset():
	stop_mic()
	for entry in streams.values():
		entry.node.stop()
		entry.node.queue_free()
	streams.clear()
	heard=0

func encode(buf):
	var packet=PackedByteArray()
	packet.resize(320)
	var interval=buf.size()/320.0
	var cursor=0
	for i in 320:
		var stop=roundi((i+1)*interval)
		var v=0.0
		var n=stop-cursor
		while cursor<stop:
			v+=buf[cursor].x+buf[cursor].y
			cursor+=1
		v=clampf(v/maxi(1,n),-1,1)
		packet[i]=128+roundi(signf(v)*127*log(1+255.0*absf(v))/log(256.0))
	return packet

func update(net,hold,dt,yaw):
	heard=maxf(0,heard-dt)
	if not enabled or not net or net.local_only or net.state.get("phase","")!="play" or net.state.role=="watch":
		if mic or streams.size():reset()
		if net:net.inbox.clear()
		return
	if hold and not mic:
		capture.clear_buffer()
		mic=AudioStreamPlayer.new()
		mic.bus="LocalTalk"
		mic.stream=AudioStreamMicrophone.new()
		add_child(mic)
		mic.play()
	elif not hold and mic:stop_mic()
	if mic:
		var length=roundi(AudioServer.get_mix_rate()*0.04)
		while capture.can_get_buffer(length):
			var frame=capture.get_buffer(length)
			talking=true
			net.speak(encode(frame))
	for k in streams.keys():
		streams[k].ttl-=dt
		if streams[k].ttl<=0:
			streams[k].node.stop()
			streams[k].node.queue_free()
			streams.erase(k)
	for msg in net.inbox:
		var body=msg[0]
		if body>=net.state.actors.size():continue
		var a=net.state.actors[body]
		var b=net.state.actors[int(net.state.body)]
		var d=Vector2(a[0]-b[0],a[1]-b[1])*0.01
		if d.length()>=10:continue
		var vol=clampf(1.15-d.length()*0.115,0,1)
		var pan=d.normalized().dot(Vector2(cos(yaw),-sin(yaw)))*0.65
		play_packet(body,msg,Vector2(1-pan,1+pan)*vol)
	net.inbox.clear()

func play_packet(body,msg,levels):
	if not streams.has(body):
		var output=AudioStreamPlayer.new()
		var gen=AudioStreamGenerator.new()
		gen.mix_rate=8000
		gen.buffer_length=0.32
		output.stream=gen
		if AudioServer.get_bus_index("Voices")>0:output.bus="Voices"
		add_child(output)
		output.play()
		streams[body]={"node":output,"audio":output.get_stream_playback(),"ttl":0.0}
	var entry=streams[body]
	var player=entry.audio
	if entry.ttl<=0:
		for j in 520:player.push_frame(Vector2.ZERO)
	entry.ttl=0.55
	if player.can_push_buffer(320):
		var data=PackedVector2Array()
		for i in range(1,321):data.append(levels*decode[msg[i]])
		player.push_buffer(data)
		heard=0.25

func _exit_tree():
	stop_mic()
	var idx=AudioServer.get_bus_index("LocalTalk")
	if idx>0:AudioServer.remove_bus(idx)
