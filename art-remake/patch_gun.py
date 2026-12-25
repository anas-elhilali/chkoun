import re
def load(p): return open(p,encoding="utf8").read()
def save(p,s): open(p,"w",encoding="utf8",newline="\n").write(s)
def sub(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a); return s.replace(a,b)
def cut(s,a,b,new):
    i=s.index(a);j=s.index(b,i); return s[:i]+new+s[j:]
# ---------------------------------------------------------------- rules
p="game/match.gd";s=load(p)
s=sub(s,"const LIMIT=10.8\n","const LIMIT=10.8\nconst SHOT=26.0     # a bullet crosses the whole souk\nconst HEARTS=3      # shoppers a guard may hit before losing the badge\nconst FUMBLE=3.0    # seconds to pick a dropped gun back up\nconst DOWN=2.4      # how long someone shot stays on the ground\n")
s=sub(s,"var strikes=0\n","var shots=[]\nvar shot_id=0\nvar over_why=\"\"\nvar over_in=0.0\n")
s=sub(s,"static func near(p):","# On the ground, or no longer in the street\nstatic func gone(b):\n	return b.pose==3 or b.pose==8\n\n# How far a bullet flies before it meets a stand, the fountain or a wall\nstatic func flight(p,yaw):\n	var ray=Vector2(sin(yaw),cos(yaw))\n	var d=0.4\n	while d<SHOT:\n		var q=p+ray*d\n		if maxf(absf(q.x),absf(q.y))>11.6 or q.length()<0.85:break\n		if COVERS.any(func(r):return r.has_point(q)):break\n		d+=0.2\n	return d\n\nstatic func near(p):")
s=s.replace("b.pose!=3","not gone(b)").replace("b.pose==3 or","gone(b) or").replace("other.pose==3","gone(other)").replace("or b.pose==3:","or gone(b):")
s=sub(s,'return gone(b) or b.pose==8','return b.pose==3 or b.pose==8')
s=sub(s,'"line":-1}','"line":-1,"down":0.0}')
s=sub(s,'''	crowd[m.body].pose=3
	if active(true)==0 or''','''	crowd[m.body].pose=3
	if over_why!="":return
	if guards_left()==0 or''')
s=sub(s,"func cycle(k):",'''# Couriers on the ground in Recruit are about to get up as guards
func guards_left():
	var count=active(true)
	if mode==2:
		for m in members.values():
			if m.body>=0 and not m.guard and m.down>0:count+=1
	return count

func guard_hearts():
	var sum=0
	for m in members.values():
		if m.body>=0 and m.guard and not m.out:sum+=m.hearts
	return sum

# Let everyone see the last shot land before the results appear
func over(reason):
	if over_why!="":return
	over_why=reason
	over_in=1.8

func cycle(k):''')
s=sub(s,"	m.penalty=0.0\n	m.hold=0.0\n	m.safe","	m.penalty=0.0\n	m.hearts=HEARTS\n	m.down=0.0\n	m.hold=0.0\n	m.safe")
s=sub(s,"	strikes=2+2*guards\n",'	over_why=""\n	shots=[]\n')
s=sub(s,'"apology":-1,"winded":false','"hearts":HEARTS,"down":0.0,"killer":0,"winded":false')
s=cut(s,"func tag(uid,index):","func alternate(stop):",'''# index is whoever the shooter had in the sights, or -1 for a shot at nobody.
func shoot(uid,index,look=null,tilt=0.0):
	if phase!="play" or seconds>length or over_why!="" or not members.has(uid):return
	var g=members[uid]
	if g.body<0 or not g.guard or g.out or g.cool>0 or g.penalty>0:return
	var a=crowd[g.body]
	var b=null
	if index>=0 and index<crowd.size():
		b=crowd[index]
		if b.skin==6 or gone(b) or b.p.distance_to(a.p)>SHOT or not sight(a.p,b.p,clouds):b=null
	var aim=a.yaw if look==null else float(look)
	if b!=null:aim=bearing(b.p-a.p)
	var far=b.p.distance_to(a.p) if b!=null else flight(a.p,aim)
	var high=1.15
	if b==null:
		if tilt>0.02:far=minf(far,1.6/tan(minf(tilt,1.4)))
		high=clampf(1.6-tan(clampf(tilt,-1.2,1.4))*far,0.03,7.0)
	a.yaw=aim
	g.look=aim
	g.cool=1.0
	shot_id+=1
	shots.append({"id":shot_id,"by":g.body,"p":a.p,"yaw":aim,"far":far,"high":high,"hit":b!=null,"life":0.7})
	if b==null:return
	for id in members:
		var m=members[id]
		if m.body!=index:continue
		if m.out or m.safe>0:return
		g.tags+=1
		g.score+=6
		m.out=true
		m.bag=false
		m.auto=false
		m.killer=uid
		b.bag=false
		b.pose=8
		b.vel=Vector2.ZERO
		b.speed=0.0
		if mode<3:m.down=DOWN
		if mode==1:g.cool=DOWN+1.0
		say("shot",m.name)
		if mode!=1 and active(false)==0:over("caught")
		elif mode!=1 and active(false)==1 and initial_free>1:
			quota=total+1
			for h in members.values():
				if h.body>=0 and not h.out and not h.guard and h.bag:h.alt=alternate(h.stop)
		return
	# An innocent shopper: a heart is gone and the gun slips to the ground.
	b.down=5.0
	b.pose=8
	b.vel=Vector2.ZERO
	b.speed=0.0
	b.freeze=0.0
	b.react=-1.0
	g.hearts-=1
	g.miss+=1
	g.score-=5
	g.penalty=FUMBLE
	g.move=Vector2.ZERO
	say("miss",g.name)
	if g.hearts<=0:
		g.out=true
		g.penalty=0.0
		a.pose=6
		a.vel=Vector2.ZERO
		a.speed=0.0
		say("fired",g.name)
		if guards_left()==0:over("strikes")

# Someone who was shot gets back up on the other side
func rise(m):
	var g=members.get(m.killer)
	if mode==1 and g!=null and g.body>=0 and g.guard and not g.out:role(g,false,5)
	role(m,true,3)
	say("swap" if mode==1 else "recruit",m.name)

''')
s=cut(s,"func closest_stall(p):","# index is","")
s=sub(s,'	a.lean=0\n	if a.freeze>0','	a.lean=0\n	if a.down>0:\n		a.down-=dt\n		travel(a,Vector2.ZERO,0,dt)\n		a.pose=8\n		if a.down<=0:\n			a.pose=0\n			a.rest=1.4\n			a.activity=0\n			a.face=a.p+Vector2(sin(a.yaw),cos(a.yaw))\n		return\n	if a.freeze>0')
s=sub(s,'''	if not m.guard and m.get("pause_ai",0.0)>0:''','''	if m.guard and m.penalty>0:
		m.move=Vector2.ZERO
		return
	if not m.guard and m.get("pause_ai",0.0)>0:''')
s=sub(s,"		if m.guard and m.penalty<=0:\n","		if m.guard:\n")
# Bots grow more careful with every heart they lose
s=sub(s,"if m.suspicion>2.85 and","if m.suspicion>2.85+0.9*(HEARTS-m.hearts) and")
s=sub(s,"					tag(uid_for(m),suspect)","					shoot(uid_for(m),suspect)")
s=sub(s,"	var task=m.apology if m.guard and m.penalty>0 and m.penalty<6.5 else (-1 if m.guard else m.stop)","	var task=-1 if m.guard else m.stop")
s=sub(s,"m.run=m.guard and (m.penalty>0 or (m.target>=0 and a.p.distance_to(a.goal)>5))","m.run=m.guard and m.target>=0 and a.p.distance_to(a.goal)>5")
s=sub(s,"	var valid=(i==m.apology if m.guard else i==m.stop or (i>=0 and i==m.alt))","	var valid=i==m.stop or (i>=0 and i==m.alt)")
s=sub(s,"dt/(2.2 if free else (1.18 if m.guard else 1.48))","dt/(2.2 if free else 1.48)")
s=sub(s,"	if m.guard:\n		m.penalty=0.0\n		m.cool=0.0\n		m.apology=-1\n		return\n","")
s=sub(s,"	if m.penalty<=0:m.apology=-1\n","")
s=sub(s,"	travel(a,m.move,(5.55","	var facing=a.yaw\n	travel(a,Vector2.ZERO if m.guard and m.penalty>0 else m.move,(5.55")
s=sub(s,"	if a.nod>0:a.pose=1\n	if m.use and a.speed<0.4:","	if a.nod>0:a.pose=1\n	if m.guard:\n		# Guards face where they aim, whichever way they step\n		a.yaw=lerp_angle(facing,m.look,1.0-exp(-dt*16))\n		if m.penalty>0:\n			a.pose=9\n			return\n	if m.use and a.speed<0.4:")
s=sub(s,"	if not m.guard or m.penalty>0:progress(m,dt)","	if not m.guard:progress(m,dt)")
s=sub(s,'	seconds-=dt\n	if seconds<=0:','	seconds-=dt\n	if over_why!="":\n		over_in-=dt\n		if over_in<=0:\n			finish(over_why)\n			return\n	elif seconds<=0:')
s=sub(s,"for list in [cues,clouds,calls,marks]:","for list in [cues,clouds,calls,marks,shots]:")
s=sub(s,"	for m in members.values():\n		if m.body<0 or m.out:continue\n		if seconds>length:","	for m in members.values():\n		if m.body>=0 and m.down>0:\n			m.down-=dt\n			if m.down<=0 and over_why==\"\":rise(m)\n			continue\n		if m.body<0 or m.out:continue\n		if seconds>length:")
s=sub(s,'"strikes":strikes}','"hearts":0}')
s=sub(s,'"call_cd":0,"marks":[]})','"call_cd":0,"marks":[],"shots":[],"gun":0.0,"down":0,"fired":false,"guard_hearts":guard_hearts()})\n	for c in shots:st.shots.append([c.id,c.by,snappedf(c.p.x,0.01),snappedf(c.p.y,0.01),snappedf(c.yaw,0.001),snappedf(c.far,0.01),snappedf(c.high,0.01),int(c.hit)])\n	if live and m.body>=0 and m.out:\n		st.down=ceili(m.down)\n		st.fired=m.guard')
s=sub(s,"st.goal=m.apology if m.guard else m.stop","st.goal=-1 if m.guard else m.stop")
s=sub(s,"		st.penalty=ceili(m.penalty)\n","		st.penalty=ceili(m.penalty)\n		st.gun=snappedf(m.penalty,0.01)\n		st.hearts=m.hearts if m.guard else 0\n")
s=sub(s,"b.p.distance_to(a.p)>RANGE+0.35","b.p.distance_to(a.p)>SHOT")
s=sub(s,"const RANGE=7.2\n","")
assert "apology" not in s and "strikes=" not in s
save(p,s)
# ---------------------------------------------------------------- network
p="game/wire.gd";s=load(p)
s=s.replace("chk3","chk4").replace("CHK3","CHK4")
s=sub(s,'{"v":3,','{"v":4,');s=sub(s,'msg.get("v",0)!=3','msg.get("v",0)!=4')
s=sub(s,'''		elif msg.has("tag") and typeof(msg.tag)==TYPE_FLOAT:
			game.tag(id,int(msg.tag))
''','''		elif typeof(msg.get("shoot"))==TYPE_FLOAT and typeof(msg.get("look"))==TYPE_FLOAT and typeof(msg.get("tilt"))==TYPE_FLOAT:
			if is_finite(msg.shoot) and is_finite(msg.look) and is_finite(msg.tilt):
				game.shoot(id,int(clampf(msg.shoot,-1,999)),fmod(msg.look,TAU),clampf(msg.tilt,-1.4,1.4))
''')
s=cut(s,"func guess(idx):","func close():",'''func shoot(idx,look=null,tilt=0.0):
	if hosting:game.shoot(1,idx,look,tilt)
	elif link and link.get_ready_state()==WebSocketPeer.STATE_OPEN:link.send_text(JSON.stringify({"shoot":idx,"look":0.0 if look==null else look,"tilt":tilt}))

''')
save(p,s)
