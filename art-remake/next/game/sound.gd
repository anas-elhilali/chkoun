extends Node
# Buses, volume sliders, music, campus ambience and one-off effects.
const GROUPS=["All","Music","Effects","Town","Voices"]
const PANS=[-0.75,-0.38,0.0,0.38,0.75]
const FILE="user://sound.cfg"
const RECORDINGS={"theft":"parcel_deliver","rescue":"parcel_deliver"}
const CUE_SOUNDS={0:"whistle",1:"counter",2:"step",4:"whistle",5:"zaghrouta",6:"moped",7:"atay"}
var levels={"All":0.8,"Music":0.6,"Effects":0.85,"Town":0.7,"Voices":1.0}
var muted=false
var clips={}
var pool=[]
var beds={}
var spare={}      # simple built-in tones, only used if a sound file is missing
var played=[]     # recent names, for tests

func _ready():
	for g in GROUPS:
		if g=="All":continue
		bus(g,"Master")
	for i in PANS.size():
		var idx=bus("Pan"+str(i),"Effects")
		if AudioServer.get_bus_effect_count(idx)==0:
			var panner=AudioEffectPanner.new()
			panner.pan=PANS[i]
			AudioServer.add_bus_effect(idx,panner)
	# A soft ceiling, so a gunshot over music never crackles
	if AudioServer.get_bus_effect_count(0)==0:
		var limit=AudioEffectHardLimiter.new()
		limit.ceiling_db=-1.0
		AudioServer.add_bus_effect(0,limit)
	for i in 14:
		var p=AudioStreamPlayer.new()
		add_child(p)
		pool.append(p)
	for row in [["music_menu","Music"],["music_round","Music"],["ambience_market","Town"]]:
		var path="res://audio/"+row[0]+".ogg"
		if not ResourceLoader.exists(path):continue
		var p=AudioStreamPlayer.new()
		p.stream=load(path)
		p.stream.loop=row[0]!="music_round"
		p.bus=row[1]
		p.volume_linear=0.0
		add_child(p)
		beds[row[0]]={"node":p,"now":0.0,"want":0.0}
	restore()

var closed=false
func shutdown():
	closed=true
	for bed in beds.values():
		bed.node.stop()
		bed.node.stream=null
	for p in pool:
		p.stop()
		p.stream=null

func bus(title,to):
	var idx=AudioServer.get_bus_index(title)
	if idx<0:
		idx=AudioServer.bus_count
		AudioServer.add_bus()
		AudioServer.set_bus_name(idx,title)
	AudioServer.set_bus_send(idx,to)
	return idx

func clip(kind):
	if clips.has(kind):return clips[kind]
	var takes=[]
	var recording=RECORDINGS.get(kind,kind)
	for i in 12:
		var path="res://audio/"+recording+("" if i==0 else "_"+str(i))+".wav"
		if ResourceLoader.exists(path):takes.append(load(path))
	var out=null
	if takes.size():
		out=AudioStreamRandomizer.new()
		for s in takes:out.add_stream(-1,s)
		# Small differences stop repeated sounds from feeling mechanical
		out.random_pitch=1.06 if kind in ["step","shot","body_fall","counter","ui_click"] else 1.0
		out.random_volume_offset_db=1.5 if kind=="step" else 0.0
	clips[kind]=out
	return out

func play(kind,pan=0.0,volume=1.0,pitch=1.0):
	if closed:return
	var s=clip(kind)
	if s==null:s=spare.get(kind)
	if s==null:return
	var p=pool.pop_front()
	pool.append(p)
	p.stream=s
	p.bus="Pan"+str(clampi(roundi(pan/0.375)+2,0,4))
	p.pitch_scale=pitch
	p.volume_linear=maxf(0.001,volume)
	p.play()
	played.append(kind)
	if played.size()>60:played.pop_front()

func play_cue(cue,listener:Vector2,yaw:float):
	var kind=int(cue[3])
	if not CUE_SOUNDS.has(kind):return
	var offset=Vector2(cue[1],cue[2])-listener
	var pan=offset.normalized().dot(Vector2(cos(yaw),-sin(yaw)))*0.84
	var gain=float(cue[5]) if cue.size()>5 else 1.0
	if gain<=0.0:return
	if kind==0:
		# Thief and bystander whistles share the same distance curve.
		gain/=1.0+offset.length_squared()/100.0
	else:
		gain*=clampf(1.15-offset.length()/20.0,0.22,1.0)
		if kind==2:gain*=0.8
	play(CUE_SOUNDS[kind],pan,gain)

func later(wait,kind,pan=0.0,volume=1.0):
	get_tree().create_timer(wait).timeout.connect(func():play(kind,pan,volume))

# Crowd sounds are louder near the central plaza.
func mood(in_round,plaza,talking,dt,clock):
	if closed:return
	want("music_menu",0.0 if in_round else 1.0)
	var finale=in_round and clock>0 and clock<=30
	# Start once, even if the last clock update lingers. Join late in sync.
	if beds.has("music_round"):
		var cue=beds.music_round
		if finale and cue.want==0.0:cue.node.play(30.0-clock)
		want("music_round",(0.45 if talking else 1.0) if finale else 0.0)
	want("ambience_market",0.55+0.45*plaza if in_round else 0.45)
	for b in beds.values():
		var music=b.node.bus=="Music"
		var rate=8.0 if music and b.want==0.0 else 0.7
		b.now=move_toward(b.now,b.want,dt*rate)
		b.node.volume_linear=b.now*b.now
		if b.now>0 and not b.node.playing and b.node.stream.loop:b.node.play()
		elif b.now<=0 and b.node.playing:b.node.stop()

func want(key,v):
	if beds.has(key):beds[key].want=v

func set_level(g,v):
	levels[g]=clampf(v,0,1)
	apply()

func apply():
	for g in GROUPS:
		var idx=0 if g=="All" else AudioServer.get_bus_index(g)
		var v=levels[g]
		if muted and g in ["Music","Effects","Town"]:v=0.0
		AudioServer.set_bus_mute(idx,v<=0.0)
		AudioServer.set_bus_volume_linear(idx,v*v)

func keep():
	var c=ConfigFile.new()
	for g in GROUPS:c.set_value("volume",g,levels[g])
	c.save(FILE)

func restore():
	var c=ConfigFile.new()
	if c.load(FILE)==OK:
		for g in GROUPS:
			var v=c.get_value("volume",g,levels[g])
			if (v is float or v is int) and is_finite(v):levels[g]=clampf(v,0,1)
	apply()
