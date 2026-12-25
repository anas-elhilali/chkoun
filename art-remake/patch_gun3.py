from patch_gun_util import *
p="game/main.gd";s=load(p)
s=sub(s,"data.encode_s16(i*4,int(amp*(1.0-pan)))","data.encode_s16(i*4,int(clampf(amp*(1.0-pan),-32000,32000)))")
s=sub(s,"data.encode_s16(i*4+2,int(amp*(1.0+pan)))","data.encode_s16(i*4+2,int(clampf(amp*(1.0+pan),-32000,32000)))")
save(p,s)
p="game/ui.gd";s=load(p)
s=s.replace("CHK3","CHK4").replace("v0.5   /","v0.6   /")
s=sub(s,"var choices=[]\n","var choices=[]\nvar hurt=0.0\nvar last_time=0.0\n")
s=sub(s,"func backdrop():",'''func heart(p,r,color):
	draw_circle(p+Vector2(-r*0.48,-r*0.28),r*0.56,color,true,-1,true)
	draw_circle(p+Vector2(r*0.48,-r*0.28),r*0.56,color,true,-1,true)
	draw_colored_polygon(PackedVector2Array([p+Vector2(-r*0.99,-r*0.05),p+Vector2(0,-r*0.42),p+Vector2(r*0.99,-r*0.05),p+Vector2(0,r)]),color)

func backdrop():''')
s=sub(s,'''[t("Guard","3essass"),t("Listen for whistles. Look for rushed turns and parcels. Left click a suspect within 7 m. A wrong call costs 12 seconds or a visit to a shop.","Tsennet l tsfir. Visi w cliki 3la chi wa7ed f 7 m. Ila ghltti tsenna 12 s wla sir l 7anout.")]''','''[t("Guard","3essass"),t("You see through the guard's eyes and carry a gun. Shoot couriers. Hit a shopper and you lose a heart and drop your gun. No hearts, no badge.","Katchouf b 3inin l3essass w 3ndek ferdi. Tiri 3la cherraya. Ila tiriti 3la chi wa7ed bri2 tkhser 9elb w ytih lik lferdi.")]''')
i=s.index("	return [\n		t(\"Switch with 2");j=s.index("[int(mode)]",i)
s=s[:i]+'''	return [
		t("Switch with 2–3 players. Recruit with 4–8.","Tbdel m3a 2–3. Dkhol l7rassa m3a 4–8."),
		t("Shoot a courier and you swap roles. +1 per second free, +18 per delivery, +6 per hit, −5 per shopper.","Ila tiriti 3la cherray katbeddlo. +1 f tania, +18 tawssil, +6 cherray, −5 bri2."),
		t("Shot couriers get back up as guards. Down to one? Choose either delivery point.","Li tirou 3lih kaynoud 3essass. Lakher 3ndo jouj blays."),
		t("Shot couriers stay down. Hold E at the fountain to bring one friend back.","Li tirou 3lih kayb9a tayeh. B9a daket 3la E 7da se9aya bach trje3 sa7bek.")]'''+s[j:]
s=sub(s,'t("Every courier got caught.","Tcheddo kamlin!")','t("Every courier got shot.","Ta7o kamlin!")')
s=sub(s,'t("Too many false accusations.","Bzzaf dyal lghalat.")','t("The guards ran out of hearts.","L3essassa salaw lihom l9loub.")')
s=sub(s,'t("Catch rule","Mlli tchedd")','t("When shot","Mlli ytiriw 3lih")')
s=sub(s,'t("Catches","Cheddat")','t("Hits","Sabat")')
s=sub(s,'''Hold Tab during the round for controls and the rules.''','''Hold Tab during the round for the rules.''')
# in-game
s=sub(s,'	if st.ready>0 and seek:draw_rect(Rect2(0,0,1280,720),Ink)\n','''	if st.ready>0 and seek:draw_rect(Rect2(0,0,1280,720),Ink)
	var gone_by=clampf(time-last_time,0,0.1)
	last_time=time
	hurt=maxf(0,hurt-gone_by*0.75)
	if hurt>0:
		# Red closes in from the edges when a heart is lost
		for i in 14:
			var c=Color(0.78,0.09,0.06,0.115*hurt*(1.0-i/14.0))
			for r in [Rect2(0,0,1280,26*(i+1)*0.7),Rect2(0,720-26*(i+1)*0.7,1280,26*(i+1)*0.7),Rect2(0,0,34*(i+1)*0.7,720),Rect2(1280-34*(i+1)*0.7,0,34*(i+1)*0.7,720)]:draw_rect(r,c)
''')
s=sub(s,'	block(577,19,126,58)\n','''	if seek and st.ready<=0:
		block(20,113,150,48)
		for i in Round.HEARTS:
			var full=i<int(st.hearts)
			var p=Vector2(49+i*46,137)
			var beat=1.0+(0.09*maxf(0,sin(time*7)) if full and int(st.hearts)==1 else 0.0)
			heart(p,17*beat,Ink)
			heart(p,14*beat,Color("ff4d42") if full else Color("35565a"))
			# The heart just lost swells and fades
			if i==int(st.hearts) and hurt>0:heart(p,14+26*(1.0-hurt),Color(1.0,0.3,0.25,hurt*0.8))
	block(577,19,126,58)
''')
s=sub(s,'t("Catch  +6    Mistake  −5","Chedda  +6    Ghalta  −5")','t("Courier  +6    Shopper  −5","Cherray  +6    Bri2  −5")')
s=sub(s,'''		txt(t("MISTAKES LEFT","LFORAS"),1004,68,14,Mint)
		for i in int(st.strikes):star(Vector2(1230-15*i,78),6.3,Gold,Ink)
''','''		txt(t("GUARDS' HEARTS","9LOUB L3ESSASSA"),1004,68,14,Mint)
		heart(Vector2(1190,78),8,Color("ff4d42"))
		txt(str(int(st.guard_hearts)),1204,67,19,Cream,34,HORIZONTAL_ALIGNMENT_RIGHT)
''')
i=s.index("		if seek and not st.cool and not st.penalty:\n");j=s.index('	var prompt=""\n',i)
s=s[:i]+'''		if seek and st.gun<=0:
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
'''+s[j:]
s=sub(s,'''t("Hold E   /   Apologise","E   /   Tleb sma7a") if seek else (t("Hold E   /   Deliver parcel","E   /   Wessel") if st.bag else t("Hold E   /   Take parcel","E   /   Khod السلعة"))''','''t("Hold E   /   Deliver parcel","E   /   Wessel") if st.bag else t("Hold E   /   Take parcel","E   /   Khod السلعة")''')
s=sub(s,'t("Hold E   /   Rescue friend","E   /   Fekk sa7bk")','t("Hold E   /   Bring a friend back","E   /   Rje3 sa7bk")')
s=sub(s,'''		prompt=t("Disarmed   %ds    /    Apologise at %s","Mwe99ef   %ds    /    Sir l %s")%[int(st.penalty),names[job]]
''','''		prompt=t("That was a shopper!    Picking up your gun   %ds","Hadak bri2!    Kathezz lferdi   %ds")%int(st.penalty)
''')
s=sub(s,'	elif seek and st.cool:prompt=t("Tag ready in ","Tsennna ")+str(int(st.cool))+"s"\n','''	elif seek and st.cool>1:prompt=t("Gun ready in ","Tsennna ")+str(int(st.cool))+"s"
	elif st.role=="watch" and st.down>0:
		prompt=t("You got shot!    Back as a guard in %ds","Tirou 3lik!    Ghatrje3 3essass f %ds")%int(st.down)
		color=Red
	elif st.fired:prompt=t("No hearts left. Watch until the next round","Salaw l9loub. Tferrej 7ta l ddoura jaya")
''')
s=sub(s,'t("Click   Tag     RMB   Focus     G   Ping     R   ","Clic   Ched     RMB   Zoom     G   Ping     R   ")','t("Click   Shoot     Right click   Aim     G   Ping     R   ","Clic   Tiri     Clic D   Visi     G   Ping     R   ")')
s=sub(s,'''		if st.event=="miss":event=t(" tagged a civilian"," ghalt f chi wa7ed")
''','''		if st.event=="shot":event=t(" was shot"," tirou 3lih")
		if st.event=="fired":event=t(" lost the badge"," khser lbadge")
		if st.event=="miss":event=t(" shot a shopper"," tira 3la wa7ed bri2")
''')
s=sub(s,'''		if st.event=="jail":event=t(" is in jail"," f l7ebs")
		if st.event=="rescue":event=t(" escaped jail"," khrej mn l7ebs")
''','''		if st.event=="rescue":event=t(" is back on their feet"," rje3 l souk")
''')
s=sub(s,'t("Watch for rushed turns. Click to tag within 7 m.","Chouf li kayjri. Cliki 3lih f 7 m.")','t("Find the couriers and shoot. Shoppers cost you a heart.","L9a cherraya w tiri. Ila tiriti 3la bri2 tkhser 9elb.")')
s=sub(s,'''		["V    Alt    %s / C"%''','''		["Alt    %s / C"%''')
s=sub(s,'t("Change camera, hold for free look, lean left or right.","Bddel camera, chouf 7dak, mil lisser wla limen.")','t("Hold for free look, lean left or right.","Chouf 7dak, mil lisser wla limen.")')
s=sub(s,'t("Tag within 7 m or zoom. R calls Wqef! G pings for guards.","Ched f 7 m wla zoom. R gol Wqef! G weri l7rassa.")','t("Guards: shoot, aim. R calls Wqef! G pings.","3essass: tiri, visi. R gol Wqef! G ping.")')
save(p,s)
# ---------------------------------------------------------------- tests
import re
for n in ["rules","full","network","guest"]:
    p="qa/%s.gd"%n;s=load(p).replace("g.tag(","g.shoot(").replace(".guess(",".shoot(")
    if n=="rules":
        s=sub(s,'''	b.p=Vector2(9,-5)
	g.shoot(1,m.body)
	check(guard.tags==0,"range")
	b.p=Vector2(-6,-7.5)
''','''	guard.cool=0
	check(g.snapshot(1).shots.size()==1 and g.snapshot(1).shots[0][5]<4,"bullet stops at textiles")
	b.p=Vector2(-6,-7.5)
''')
        s=sub(s,'''	check(guard.tags==0 and g.clouds.size()==1,"no tags through spices")
	g.step(4.8)
	g.shoot(1,m.body)
	check(m.guard and not guard.guard and m.cool>0,"swap")
''','''	check(guard.tags==0 and g.clouds.size()==1 and guard.hearts==3,"no tags through spices")
	g.step(4.8)
	g.shoot(1,m.body)
	check(g.snapshot(2).role=="watch" and b.pose==8 and g.snapshot(2).down>0 and not m.guard,"shot courier falls")
	g.step(2.5)
	check(m.guard and not guard.guard and m.cool>0 and b.pose!=8,"swap")
''')
        s=sub(s,'''	g.shoot(2,guard.body)
	check(guard.guard and m.tags==1,"swap back")
''','''	a.p=Vector2(-5,-7.5)
	b.p=Vector2(-6,-7.5)
	g.shoot(2,guard.body)
	g.step(2.5)
	check(guard.guard and m.tags==1 and guard.hearts==3,"swap back")
''')
        i=s.index("	check(guard.penalty>11");j=s.index("	g.crowd[g.members[2].body].p=Vector2(-8,-3.5)",i)
        s=s[:i]+'''	check(guard.penalty>2.9 and guard.hearts==2 and g.crowd[i].pose==8 and g.snapshot(1).hearts==2,"shopper costs a heart")
	var before=a.p
	g.control(1,Vector2.RIGHT,false,false)
	g.step(0.4)
	check(a.pose==9 and a.p.distance_to(before)<0.02,"guard waits for the dropped gun")
	g.shoot(1,g.members[2].body)
	check(guard.tags==0,"no shooting without a gun")
	g.step(2.8)
	check(guard.penalty==0 and guard.cool==0 and a.pose!=9,"gun picked up")
	g.shoot(1,-1,0.0,0.0)
	check(guard.hearts==2 and guard.cool>0 and g.snapshot(3).shots.size()==1,"hitting nobody is free")
	g.step(2.2)
	check(g.crowd[i].pose!=8,"shopper gets back up")
	a.p=Vector2(-7,-3.5)
'''+s[j:]
        s=sub(s,'''	check(g.active(true)==2 and g.members[2].cool>0,"recruit")
	g.step(2)
''','''	g.step(2.5)
	check(g.active(true)==2 and g.members[2].cool>0,"recruit")
	a.p=Vector2(-7,-3.5)
''')
        s=sub(s,'g.snapshot(2).role=="watch" and g.snapshot(3).rescue,"jail")','g.snapshot(2).role=="watch" and g.snapshot(3).rescue,"down until rescued")')
        s=sub(s,'''		g.shoot(1,g.members[k].body)
		g.step(1.8)
	check(g.result=="caught"''','''		g.shoot(1,g.members[k].body)
		if k==4:check(g.phase=="play","last shot is seen before the results")
		g.step(1.9)
	check(g.result=="caught"''')
        s=sub(s,'''	g=reset(0,2)
	var actor=''','''	for team in [1,2]:
		g=reset(2,5,team)
		for id in range(1,team+1):
			for k in 3:
				i=0
				while g.crowd[i].has("player") or g.crowd[i].down>0:i+=1
				g.members[id].penalty=0
				g.members[id].cool=0
				g.crowd[g.members[id].body].p=Vector2(-7,-3.5)
				g.crowd[i].p=Vector2(-8,-3.5)
				g.shoot(id,i)
			check(g.members[id].out and g.snapshot(id).fired and (g.over_why=="strikes")==(id==team),"out of hearts "+str(team)+str(id))
		g.step(1.9)
		check(g.result=="strikes" and g.members[5].points==1 and g.members[1].points==0,"couriers win on hearts")
	g=reset(2)
	g.members[1].hearts=1
	g.crowd[g.members[1].body].p=Vector2(-7,-3.5)
	g.crowd[g.members[2].body].p=Vector2(-8,-3.5)
	g.shoot(1,g.members[2].body)
	g.members[1].cool=0
	i=0
	while g.crowd[i].has("player"):i+=1
	g.crowd[i].p=Vector2(-8,-3.5)
	g.shoot(1,i)
	check(g.members[1].out and g.over_why=="","round goes on while a recruit is getting up")
	g.step(2.5)
	check(g.phase=="play" and g.members[2].guard and g.active(true)==1,"recruit takes over")
	g=reset(0,2)
	var actor=''')
    if n=="guest":
        s=s.replace("app.pitch=0.016","app.pitch=0.14")
    if n=="full":
        s=sub(s,'c.state.cool<=0 or c.state.remaining!=5','c.state.cool<=0 or c.state.hearts!=3 or c.state.remaining!=5')
    if n=="network":
        s=s.replace('''"0123456789abcdef0123456789abcdef"
		host.server''','''"0123456789abcdef0123456789abcdef"
		host.server''')
    save(p,s)
p="qa/pages.gd";s=load(p)
s=sub(s,'''	app.art.first_person=true
	await snap("first")
	app.art.first_person=false
''','''	app.art.own_shot(-1)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://../qa/fire.png")
	var k=0
	while g.crowd[k].has("player"):k+=1
	g.shoot(1,k)
	await create_timer(0.3).timeout
	await snap("drop")
	await create_timer(1.2).timeout
	await snap("pickup")
	await create_timer(1.5).timeout
''')
save(p,s)
