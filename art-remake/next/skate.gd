extends SceneTree
# How far a foot slides over the ground while it carries weight, root moving at a steady speed.
func _initialize():
	call_deferred("go")
func go():
	var art=load("res://art.gd").new()
	root.add_child(art)
	art.build()
	art.cull=false
	for speed in [2.55,5.2,1.12]:
		for skin in [0,4,6]:
			var c=art.character(skin)
			c.root.position=Vector3.ZERO
			for n in 60:art.animate(c,1.0/60,speed,0,0.4)
			var z=0.0
			var down={}
			var slides=[]
			var drift=0.0
			var time=0.0
			for n in 1200:
				z+=speed/60.0
				c.root.position.z=z
				art.animate(c,1.0/60,speed,0,0.4)
				for side in ["Left","Right"]:
					var b=art.rig.bone[side+"Foot"]
					var foot=art.rig.where(c.now,c.hip,b)
					var turn=foot[1]*art.rig.globe[b].inverse()
					var toe=art.rig.where(c.now,c.hip,art.rig.bone[side+"Toes"])[0]
					var points={"heel":foot[0]+turn*Vector3(0,-0.07,-0.113),"ball":toe}
					for k in points:
						var p=points[k]*c.size+Vector3(0,0,z)
						var key=side+k
						if points[k].y<0.037:
							if not down.has(key):down[key]=[p,p,0]
							else:
								drift+=Vector2(p.x-down[key][1].x,p.z-down[key][1].z).length()
								time+=1.0/60
								down[key][1]=p
								down[key][2]+=1
						elif down.has(key):
							if down[key][2]>=3:slides.append(Vector2(down[key][1].x-down[key][0].x,down[key][1].z-down[key][0].z).length())
							down.erase(key)
			var total=0.0
			var most=0.0
			for s in slides:
				total+=s
				most=maxf(most,s)
			print("speed %.2f skin %d: contacts %d, slide per contact mean %.3f m max %.3f m, mean drift %.2f m/s (%.0f%% of body speed)"%[speed,skin,slides.size(),total/maxi(1,slides.size()),most,drift/maxf(time,0.001),100*drift/maxf(time,0.001)/speed])
			c.root.free()
	quit()
