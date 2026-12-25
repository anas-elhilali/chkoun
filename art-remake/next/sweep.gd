extends SceneTree
# Harbour camera: how smooth, and how often inside something built. base08 against the new one.
const Round=preload("res://match.gd")
var grid={}
var names={}
func _initialize():
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true)
	call_deferred("go")
func collect(art):
	for c in art.still.get_children():
		if not c is MultiMeshInstance3D:continue
		var mm=c.multimesh
		if mm.mesh==art.meshes.get("shade"):continue
		var leaf=mm.mesh==art.meshes.get("frond")
		var box=mm.mesh.get_aabb()
		for i in mm.instance_count:
			var a=mm.get_instance_transform(i)*box
			if leaf:a=a.grow(-0.3)
			for x in range(floori(a.position.x),floori(a.end.x)+1):
				for z in range(floori(a.position.z),floori(a.end.z)+1):
					if absi(x)>21 or absi(z)>21:continue
					var k=Vector2i(x,z)
					if not grid.has(k):grid[k]=[]
					grid[k].append([a,leaf])
# 0 clear, 1 in leaves, 2 in something solid
func inside(p):
	var found=0
	for a in grid.get(Vector2i(floori(p.x),floori(p.z)),[]):
		if a[0].has_point(p):
			if not a[1]:return 2
			found=1
	return found
func pos(me,yaw,pitch,d):
	var pull=smoothstep(0.22,2.12,d)
	var eye=Vector3(me.x,1.76,me.y)
	var far_cam=Vector3(me.x,1.87,me.y)+Vector3(sin(yaw),0,cos(yaw))*d+Vector3.UP*(0.73+0.32*d+pitch*d)
	return eye.lerp(far_cam,pull)
func old_want(art,here,yaw,dist):
	var soon=minf(art.camera_room(here,yaw-0.38,dist),art.camera_room(here,yaw+0.38,dist))
	return minf(art.camera_room(here,yaw,dist),lerpf(dist,soon,0.45))
func go():
	var arts={}
	for n in ["old","new"]:
		var a=load("res://art.gd" if n=="new" else "res://../art.base08.gd").new()
		root.add_child(a)
		var t=Time.get_ticks_msec()
		a.build()
		print(n," build ms ",Time.get_ticks_msec()-t)
		arts[n]=a
	collect(arts.old)
	var spots=[]
	var x=-17.8
	while x<=17.81:
		var z=-17.8
		while z<=17.81:
			if Round.walkable(Vector2(x,z)):spots.append(Vector2(x,z))
			z+=0.89
		x+=0.89
	for n in ["old","new"]:
		var art=arts[n]
		var total=0
		var solid=0
		var leaves=0
		var uncut=0
		var lens=0.0
		var t=Time.get_ticks_usec()
		for here in spots:
			for yi in 12:
				var yaw=yi*TAU/12+0.05
				for pitch in [-0.36,0.045,0.3,0.71]:
					var want=old_want(art,here,yaw,4.35) if n=="old" else art.camera_want(here,yaw,4.35,pitch)
					lens+=want
					var p=pos(here,yaw,pitch,maxf(0.15,want))
					var hit=inside(p)
					total+=1
					if hit==2:
						solid+=1
						if n=="new" and art.near_past(p,Vector3(here.x,1.7,here.y))>0.045:uncut+=0
						else:uncut+=1
					if hit==1:leaves+=1
		print("STILL ",n," poses ",total," inside solid ",solid," of those not cut open ",uncut," in leaves ",leaves," mean boom ",snappedf(lens/total,0.01)," us/pose ",int((Time.get_ticks_usec()-t)/total))
	for speed in [[2.55,0.6],[5.2,2.0]]:
		for n in ["old","new"]:
			var art=arts[n]
			var rng=RandomNumberGenerator.new()
			rng.seed=5
			var frames=0
			var a=0
			var b=0
			var worst=0.0
			var solid=0
			var uncut=0
			var leaves=0
			for w in 300:
				var here=spots[rng.randi()%spots.size()]
				var yaw=rng.randf()*TAU
				var turn=rng.randf_range(-speed[1],speed[1])
				var head=rng.randf()*TAU
				var pitch=rng.randf_range(-0.3,0.6)
				var cam_len=old_want(art,here,yaw,4.35) if n=="old" else art.camera_want(here,yaw,4.35,pitch)
				var drift=Vector2.ZERO
				var spin=0.0
				var last=Vector3.ZERO
				for f in 180:
					var next=here+Vector2(sin(head),cos(head))*speed[0]/60.0
					var was=here
					if Round.walkable(next):here=next
					else:head+=1.3
					yaw+=turn/60.0
					if n=="old":
						var want=old_want(art,here,yaw,4.35)
						cam_len=lerpf(cam_len,want,1.0-exp(-(11.0 if want<cam_len else 2.6)/60.0))
					else:
						var blend=1.0-exp(-10.0/60.0)
						drift=drift.lerp((here-was)*60.0,blend)
						spin=lerpf(spin,turn,blend)
						cam_len=art.ease_boom(cam_len,art.camera_want(here,yaw,4.35,pitch,drift,spin),1.0/60.0,false)
					var p=pos(here,yaw,pitch,maxf(0.15,cam_len))
					if f>0:
						frames+=1
						var move=p.distance_to(last)
						worst=maxf(worst,move)
						if move>0.3:a+=1
						if move>0.8:b+=1
						var hit=inside(p)
						if hit==2:
							solid+=1
							if n=="old" or art.near_past(p,Vector3(here.x,1.7,here.y))<=0.045:uncut+=1
						if hit==1:leaves+=1
					last=p
			print("WALK ",n," speed ",speed," frames ",frames," >0.3 ",a," >0.8 ",b," worst ",snappedf(worst,0.01)," inside solid ",solid," not cut open ",uncut," in leaves ",leaves)
	quit()
