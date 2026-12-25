import re
p="game/art.gd";s=open(p,encoding="utf8").read()
def swap(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new.strip("\n")+"\n\n"+s[j:]
def sub(a,b,n=1):
    global s
    assert a in s,a
    s=s.replace(a,b,n)
sub('var person_mat\n','''var person_mat
var surf=0.0
# Painted colours that always mean the same material
const FINISH={"8b4837":0.7,"75412e":0.7,"5a322a":0.7,"cf8650":0.7,"ae6c37":0.7,"6a422c":0.7,"714431":0.7,"ba7144":0.7,"643435":0.7,"a55033":0.7,"693232":0.7,"592e29":0.7,"ab673f":0.7,"ffc353":0.3,"377952":0.5,"548744":0.5,"95ae40":0.5,"5f9b30":0.5,"92bc38":0.5,"377741":0.5}
''')
sub('	o.mesh=shape\n','	o.mesh=shape\n	o.set_meta("surf",surf if surf>0.0 else FINISH.get(c,1.0))\n')
sub('groups[k][1].append([t,o.material_override.albedo_color])','''var c=o.material_override.albedo_color
		c.a=o.get_meta("surf",1.0)
		groups[k][1].append([t,c])''')
swap('	tile_mat.vertex_color_use_as_albedo=true','	for v in groups.values():','	tile_mat.shader=preload("res://souk.gdshader")')
s=s.replace('	tile_mat.shader=preload("res://souk.gdshader")\n\n','	tile_mat.shader=preload("res://souk.gdshader")\n')
sub('var tile_mat=StandardMaterial3D.new()','var tile_mat=ShaderMaterial.new()')
sub('s.radial_segments=12\n		s.rings=6','s.radial_segments=18\n		s.rings=9')
sub('taper=1.0,n=12):','taper=1.0,n=20):')
# Light and sky
i=s.index('	var sky_mat=ProceduralSkyMaterial.new()');j=s.index('	light.shadow_enabled=true')
s=s[:i]+'''	var sky_mat=ShaderMaterial.new()
	sky_mat.shader=preload("res://sky.gdshader")
	sky.sky_material=sky_mat
	env.sky=sky
	sky.radiance_size=Sky.RADIANCE_SIZE_128
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("b9c4e0")
	env.ambient_light_energy=0.62
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_white=3.2
	env.tonemap_exposure=1.12
	env.ssao_enabled=true
	env.ssao_radius=0.9
	env.ssao_intensity=2.6
	env.ssao_power=1.4
	env.ssao_light_affect=0.12
	env.glow_enabled=true
	env.glow_intensity=0.32
	env.glow_bloom=0.02
	env.glow_hdr_threshold=1.15
	env.adjustment_enabled=true
	env.adjustment_saturation=1.1
	env.adjustment_contrast=1.04
	env.fog_enabled=true
	env.fog_density=0.0055
	env.fog_sky_affect=0.0
	env.fog_light_color=Color("f0bf94")
	env.fog_sun_scatter=0.12
	add_child(light)
	light.rotation_degrees=Vector3(-41,-52,0)
	light.light_color=Color("ffdcae")
	light.light_energy=1.75
	light.light_angular_distance=0.0
	light.shadow_blur=1.3
'''+s[j:]
sub('		for j in range(-3,4):\n			box(side,','		for j in range(-3,4):\n			surf=0.9\n			box(side,')
s=re.sub(r'\["d87555","edab73","f8ce96","eaa67f"\]\[rng\.randi\(\)%4\],j\*6\.2','["b9674a","c27a58","c98662","b57052"][rng.randi()%4],j*6.2',s)
sub('rng.randf_range(7,14),6)\n','rng.randf_range(7,14),6)\n			surf=0.0\n')
sub('	bazaar(root)\n	minaret','	bazaar(root)\n	corners(root)\n	minaret')
swap('func paving(r):','func fountain(r):','''
func paving(_r):
	var o=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(43,43)
	o.mesh=plane
	var m=ShaderMaterial.new()
	m.shader=preload("res://floor.gdshader")
	o.material_override=m
	o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	still.add_child(o)
''')
swap('func fountain(r):','func pot(r,x,z):','''
func fountain(r):
	surf=0.8
	cyl(r,"e8d2ab",0,0.07,0,1.8,0.14,1,8)
	cyl(r,"e8d2ab",0,0.62,0,1.72,0.1,1,8).rotation.y=PI/8
	surf=0.4
	cyl(r,"1c6f78",0,0.35,0,1.62,0.46,1,8).rotation.y=PI/8
	surf=0.1
	cyl(r,"2f9aa0",0,0.655,0,1.5,0.05,1,8).rotation.y=PI/8
	surf=0.8
	cyl(r,"e8d2ab",0,0.76,0,0.36,0.22,0.6,24)
	cyl(r,"e8d2ab",0,1.05,0,0.15,0.5,1.0,24)
	ball(r,"e8d2ab",0,1.02,0,0.44,0.2,0.44)
	cyl(r,"efdcb8",0,1.36,0,0.2,0.24,3.7,32)
	cyl(r,"efdcb8",0,1.49,0,0.76,0.06,1.0,32)
	surf=0.1
	cyl(r,"49b4b4",0,1.505,0,0.69,0.05,1,32)
	for k in 8:
		var side=make_node(r,Vector3.ZERO,Vector3(0,k*TAU/8,0))
		beam(side,"a5dcd8",Vector3(0,1.5,0.74),Vector3(0,1.25,0.93),0.016)
		beam(side,"a5dcd8",Vector3(0,1.25,0.93),Vector3(0,0.66,1.06),0.016,1.8)
	surf=0.8
	cyl(r,"efdcb8",0,1.6,0,0.07,0.24,1.5)
	surf=0.0
	ball(r,GOLD,0,1.77,0,0.17,0.17,0.17)
''')
swap('func pot(r,x,z):','func palm(r,h):','''
func pot(r,x,z):
	var o=make_node(r,Vector3(x,0,z))
	surf=0.8
	cyl(o,"b05a35",0,0.3,0,0.2,0.6,1.55)
	cyl(o,"c46c42",0,0.63,0,0.345,0.1)
	cyl(o,"3a2418",0,0.675,0,0.29,0.03)
	surf=0.5
	for j in 34:
		var b=make_node(o,Vector3(0,0.62,0),Vector3(0,j*2.4,0))
		var lean=0.18+0.75*fmod(j*0.618,1.0)
		var blade=ball(b,["3f7a3c","5b8f3a","7da243","2f6a42"][j%4],0,0.42*cos(lean),0.42*sin(lean),0.1,0.95-lean*0.2,0.03,Vector3(lean,0,0))
		blade.rotation.y=0.0
	surf=0.0

# Date palm frond: a curved rib with folded, drooping leaflets.
func frond_mesh():
	if meshes.has("frond"):return meshes.frond
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rib=func(t):return Vector3(0,0.62*t-1.25*t*t,1.0*t-0.16*t*t)
	for i in 40:
		var t=0.13+0.87*i/39.0
		var p=rib.call(t)
		var ahead=(rib.call(t+0.02)-p).normalized()
		var length=0.36*sin(PI*(0.16+0.80*t))+0.03
		for side in [-1.0,1.0]:
			var out=(Vector3(side,0.18,0)+ahead*0.75).normalized()
			var tip=p+out*length+Vector3.DOWN*length*(0.26+0.3*t)
			var mid=p+out*length*0.5+Vector3.UP*0.012
			var w=ahead*0.0135
			var n=(Vector3.UP+out*0.25).normalized()
			for tri in [[p-w,p+w,mid+w],[p-w,mid+w,mid-w],[mid-w,mid+w,tip]]:
				for v in tri:
					st.set_normal(n)
					st.add_vertex(v)
				for v in [tri[2],tri[1],tri[0]]:
					st.set_normal(n)
					st.add_vertex(v)
	for i in 10:
		var a=rib.call(i/10.0)
		var b=rib.call((i+1)/10.0)
		var w=0.014*(1.0-i/11.0)
		for tri in [[a+Vector3(-w,0,0),a+Vector3(w,0,0),b+Vector3(w,0,0)],[a+Vector3(-w,0,0),b+Vector3(w,0,0),b+Vector3(-w,0,0)]]:
			for v in tri+[tri[2],tri[1],tri[0]]:
				st.set_normal(Vector3.UP)
				st.add_vertex(v)
	meshes.frond=st.commit()
	return meshes.frond

# Flat shape given depth, used for horseshoe arches.
func plate(key,outline):
	if meshes.has(key):return meshes[key]
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ids=Geometry2D.triangulate_polygon(outline)
	for z in [0.5]:
		for i in range(0,ids.size(),3):
			var q=[outline[ids[i]],outline[ids[i+1]],outline[ids[i+2]]]
			if (q[1]-q[0]).cross(q[2]-q[0])>0:q.reverse()
			for v in q:
				st.set_normal(Vector3(0,0,1))
				st.add_vertex(Vector3(v.x,v.y,z))
	for i in outline.size():
		var a=outline[i]
		var b=outline[(i+1)%outline.size()]
		var n=Vector3((b-a).y,-(b-a).x,0).normalized()
		if Geometry2D.is_polygon_clockwise(outline):n=-n
		var q=[Vector3(a.x,a.y,-0.5),Vector3(b.x,b.y,-0.5),Vector3(b.x,b.y,0.5),Vector3(a.x,a.y,-0.5),Vector3(b.x,b.y,0.5),Vector3(a.x,a.y,0.5)]
		if (q[1]-q[0]).cross(q[2]-q[0]).dot(n)>0:q.reverse()
		for v in q:
			st.set_normal(n)
			st.add_vertex(v)
	meshes[key]=st.commit()
	return meshes[key]

# Unit horseshoe: 1 wide at the bulge, feet at y=0, legs h tall.
func horseshoe(h):
	var pts=PackedVector2Array([Vector2(-0.42,0)])
	for i in 25:
		var a=PI+0.56-(PI+1.12)*i/24.0
		pts.append(Vector2(cos(a)*0.5,h+sin(a)*0.5+0.26))
	pts.append(Vector2(0.42,0))
	return pts

func arch(parent,c,x,y,z,w,tall,depth,s):
	var h=tall/w-0.76
	var old=surf
	surf=s
	var o=part(parent,plate("arch"+str(snappedf(h,0.01)),horseshoe(h)),c,Vector3(x,y,z),Vector3(w,w,depth))
	surf=old
	return o
''')
swap('func palm(r,h):','func minaret(r,p):','''
func palm(r,h):
	surf=0.7
	var lean=Vector3(rng.randf_range(-0.35,0.35),h,rng.randf_range(0,0.35))
	var last=Vector3.ZERO
	for j in 16:
		var t=(j+1)/16.0
		var p=Vector3(lean.x*t*t,h*t,lean.z*t*t)
		beam(r,"7d5a3b" if j%2 else "8f6943",last,p+Vector3.UP*0.05,0.2-0.05*t,1.22,10)
		last=p
	for j in 14:ball(r,"7a5836",last.x+0.17*sin(j*2.4),h-0.15+0.02*j,last.z+0.17*cos(j*2.4),0.16,0.42,0.16,Vector3(cos(j*2.4)*0.5,0,-sin(j*2.4)*0.5))
	surf=0.5
	for j in 30:
		var up=0.95-1.5*j/29.0
		var size=2.35+0.5*sin(j*1.7)
		var f=part(r,frond_mesh(),["476f33","5d8440","38602f","7b9148"][j%4],last+Vector3.UP*0.12,Vector3(size*0.9,size,size))
		f.basis=Basis(Vector3.UP,2.4*j)*Basis(Vector3.RIGHT,-up*0.75)*Basis.from_scale(Vector3(size*0.95,size,size))
	surf=0.3
	for j in 3:
		for n in 14:ball(r,"b5661f",last.x+sin(j*2.1)*0.3+0.09*sin(n*2.4),h-0.42-0.028*n,last.z+cos(j*2.1)*0.3+0.09*cos(n*2.4),0.055,0.075,0.055)
	surf=0.0
''')
swap('func minaret(r,p):','func street(r,k):','''
func minaret(r,p):
	var t=make_node(r,p)
	surf=0.9
	box(t,"c07a52",0,6.6,0,3.3,13.2,3.3)
	for j in 4:
		var f=make_node(t,Vector3.ZERO,Vector3(0,j*PI/2,0))
		arch(f,"d39a6c",0,4.1,1.67,1.9,3.1,0.1,0.9)
		arch(f,"5a2f22",0,4.2,1.70,1.35,2.6,0.08,0.9)
		for x in [-0.72,0.72]:
			arch(f,"dfae7e",x,8.5,1.67,1.15,2.3,0.1,0.9)
			arch(f,"4b281f",x,8.6,1.70,0.82,1.95,0.08,0.9)
		surf=0.4
		box(f,"1c7a70",0,11.7,1.66,3.32,0.95,0.06)
		surf=0.9
		for x in [-1.42,-0.71,0,0.71,1.42]:
			box(f,"cf8d62",x,13.55,1.5,0.44,0.34,0.36)
			box(f,"cf8d62",x,13.82,1.5,0.24,0.22,0.36)
	box(t,"d79c6e",0,12.4,0,3.55,0.18,3.55)
	box(t,"d79c6e",0,13.3,0,3.6,0.2,3.6)
	box(t,"c07a52",0,14.6,0,1.55,2.8,1.55)
	surf=0.4
	box(t,"1c7a70",0,15.6,0,1.6,0.5,1.6)
	surf=0.8
	ball(t,"2b7f72",0,16.2,0,1.5,1.5,1.5)
	surf=0.0
	for j in 3:ball(t,GOLD,0,17.05+j*0.36,0,0.46-j*0.11,0.46-j*0.11,0.46-j*0.11)
	beam(t,GOLD,Vector3(0,16.8,0),Vector3(0,18.2,0),0.035)
''')
swap('func street(r,k):','func stall(r,idx):','''
func lantern(o,p,size=1.0,glow="ffb648"):
	var n=make_node(o,p)
	n.scale=Vector3.ONE*size
	surf=0.3
	cyl(n,"8a5a22",0,0.29,0,0.05,0.12,0.5,8)
	cyl(n,"8a5a22",0,0.17,0,0.17,0.17,0.22,8)
	cyl(n,"8a5a22",0,-0.2,0,0.1,0.08,1.5,8)
	for j in 8:beam(n,"8a5a22",Vector3(sin(j*PI/4)*0.155,-0.17,cos(j*PI/4)*0.155),Vector3(sin(j*PI/4)*0.165,0.1,cos(j*PI/4)*0.165),0.012,1.0,5)
	surf=0.2
	cyl(n,glow,0,-0.04,0,0.135,0.26,1.08,8)
	surf=0.0

# Bougainvillea spilling over a parapet.
func blossom(o,p,wide,drop,c):
	surf=0.5
	for j in 95:
		var u=rng.randf()
		var x=(rng.randf()+rng.randf()-1.0)*wide
		var y=-u*drop*(1.0-absf(x)/wide*0.7)
		var green=rng.randf()<0.3
		var s=rng.randf_range(0.13,0.27)
		ball(o,["3f6b34","567f3a"][j%2] if green else c[j%c.size()],p.x+x,p.y+y+0.14,p.z+rng.randf_range(0,0.26)*(1.1-u*0.5),s,s*0.72,s,Vector3(rng.randf()*3,rng.randf()*3,0))
	surf=0.0

func kilim(o,x,y,z,w,h,c):
	surf=0.6
	box(o,c[0],x,y,z,w,h,0.035)
	box(o,c[1],x,y,z+0.006,w*0.86,h*0.92,0.035)
	box(o,c[0],x,y,z+0.012,w*0.74,h*0.86,0.035)
	var n=int(h/(w*0.55))
	for j in n:
		var yy=y+(j-(n-1)/2.0)*w*0.55
		for u in 3:box(o,[c[2],c[1],c[3]][u],x,yy,z+0.018+u*0.005,w*(0.36-u*0.11),w*(0.36-u*0.11),0.035,Vector3(0,0,PI/4))
		for q in [-1,1]:box(o,c[3],x+q*w*0.29,yy+w*0.27,z+0.018,w*0.09,w*0.09,0.035,Vector3(0,0,PI/4))
	for j in 14:box(o,"e9d8b4",x+(j-6.5)*w/14.0,y-h/2-0.07,z,0.018,0.15,0.015)
	surf=0.0

func street(r,k):
	for i in 5:
		var x=(i-2)*5.35
		var h=rng.randf_range(5.9,9.0)
		var c=["c9775a","bd6549","d18d68","c46f50","d59a74"][(i+2*k)%5]
		var d=["1d5f63","6d3526","2a5479","7a4527","245c4c"][(i+k)%5]
		var b=make_node(r,Vector3(x,0,-13.25))
		surf=0.9
		box(b,c,0,h*0.5,-1.55,5.38,h,3.1+0.12*(i%2))
		box(b,"b45f43",0,h-0.5,0.03,5.4,0.12,0.18)
		box(b,c,0,h+0.02,0,5.5,0.2,0.4)
		if i%2==0:
			for j in 7:
				box(b,c,j*0.8-2.4,h+0.27,-0.04,0.5,0.34,0.32)
				box(b,c,j*0.8-2.4,h+0.53,-0.04,0.26,0.22,0.32)
		surf=0.4
		for s in [-1,1]:box(b,d,s*2.08,0.55,0.05,1.2,1.1,0.1)
		surf=0.8
		for s in [-1,1]:box(b,"d8b88a",s*2.08,1.13,0.07,1.24,0.07,0.16)
		box(b,"cdae84",0,0.07,0.3,3.0,0.14,0.62)
		# Carved surround, tiled band and studded cedar door
		surf=0.8
		box(b,"dcbb8c",0,1.86,0.05,3.05,3.72,0.14)
		surf=0.4
		box(b,d,0,3.32,0.1,2.8,0.52,0.08)
		arch(b,"e8cfa2",0,0.12,0.12,2.62,3.05,0.12,0.8)
		arch(b,d,0,0.12,0.16,2.36,2.9,0.1,0.4)
		arch(b,"3b1f15",0,0.12,0.19,2.02,2.68,0.1,0.7)
		arch(b,d,0,0.12,0.22,1.88,2.58,0.1,0.7)
		surf=0.7
		box(b,"24140f",0,1.32,0.275,0.025,2.36,0.02)
		surf=0.3
		for s in [-1,1]:
			for q in 3:
				for n in 6:ball(b,"b07c33",s*(0.2+q*0.24),0.4+n*0.34,0.275,0.05,0.05,0.035)
			var ring=cyl(b,"c08a3a",s*0.17,1.2,0.3,0.075,0.02)
			ring.rotation.x=PI/2
		var y=h-1.75
		for s in [-1,1]:
			# Cedar lattice windows under little tiled hoods
			surf=0.8
			box(b,"dcbb8c",s*1.32,y,0.05,1.34,1.74,0.12)
			surf=0.7
			box(b,"1c1210",s*1.32,y,0.1,1.08,1.5,0.06)
			for n in 8:
				box(b,d,s*1.32+(n-3.5)*0.145,y,0.145,0.035,1.5,0.035)
			for n in 11:box(b,d,s*1.32,y+(n-5)*0.145,0.155,1.08,0.035,0.03)
			box(b,"5d3420",s*1.32,y-0.86,0.17,1.5,0.1,0.34)
			surf=0.8
			for n in 8:
				var tile=cyl(b,"2c6d58" if n%2 else "347a62",s*1.32+(n-3.5)*0.19,y+1.02,0.27,0.1,0.6,1.0,8)
				tile.rotation.x=PI/2-0.42
			surf=0.0
		surf=0.7
		for j in 9:cyl(b,"6b4229",(j-4)*0.58,h-0.82,0.12,0.055,0.5,0.9,8).rotation.x=PI/2
		surf=0.0
		beam(b,"3a2a22",Vector3(2.45,3.05,0),Vector3(2.45,3.05,0.6),0.022)
		lantern(b,Vector3(2.45,2.7,0.56),1.15)
		if i%2==0:pot(b,1.95,0.92)
		if i in [1,3]:kilim(b,0,h-2.0,0.12,1.05,2.5,[["8e2b2a","dcb46a","1f4d5c","ead9b2"],["22505f","d68a3c","8c2d2a","efe0bd"],["b8622b","3b2430","e4c178","1e5a55"]][(i+k)%3])
		if (i+k)%4==1:blossom(b,Vector3(1.2,h+0.1,0.08),1.75,2.7,["b8216b","d13a86","a01a63","dd5a9c"])
		if (i+k)%4==3 and i!=3:blossom(b,Vector3(-1.5,h+0.1,0.08),1.3,2.0,["d5682b","e58a3c","c9542a"])
	if k==2:
		surf=0.7
		box(r,"2a1c17",0,3.86,-12.48,5.35,1.1,0.24)
		surf=0.0
		sign3(r,"قهوة الحومة",Vector3(0,3.91,-12.31),1.0,IVORY,true)
		for x in [-3.8,3.8]:
			cyl(r,WOOD,x,0.5,-11.94,0.05,1.0)
			surf=0.4
			cyl(r,"1c6f78",x,1.0,-11.94,0.6,0.06,1,32)
			surf=0.0
			cyl(r,"ba7144",x,2,-11.94,0.03,1.95)
			surf=0.6
			cyl(r,"b3402f",x,2.95,-11.94,1.6,0.42,0.03,10)
			surf=0.0

# Goods stacked in the four corners, beyond the walkable square.
func corners(r):
	for k in 4:
		var o=make_node(r,Vector3([-11.75,11.75,11.75,-11.75][k],0,[-11.75,-11.75,11.75,11.75][k]),Vector3(0,[PI/4,-PI/4,-3*PI/4,3*PI/4][k],0))
		if k%2==0:
			surf=0.8
			for j in 11:
				var x=(j%4-1.5)*0.62+0.2*(j/4)
				var z=-0.35+0.48*(j/4)
				var s=0.75+0.5*fmod(j*0.618,1.0)
				var c=["b5613a","c98a55","2b6f86","d8c49b","8f4329"][j%5]
				ball(o,c,x,0.29*s,z,0.52*s,0.6*s,0.52*s)
				cyl(o,c,x,0.62*s,z,0.1*s,0.18*s,1.0)
				cyl(o,c,x,0.72*s,z,0.13*s,0.04*s,1.15)
			surf=0.0
		else:
			var y=0.0
			for j in 9:
				var c=["8e2b2a","d0893c","22505f","e0caa0","6d3048","3b6b52"][(j+k)%6]
				surf=0.6
				box(o,c,rng.randf_range(-0.07,0.07),y+0.07,-0.3,1.75,0.13,1.15,Vector3(0,rng.randf_range(-0.07,0.07),0))
				box(o,"ead9b2",0,y+0.07,-0.3,1.4,0.137,1.2)
				y+=0.14
			for j in 5:
				var roll=cyl(o,["b8622b","22505f","8e2b2a","dcb46a","3b6b52"][j],-1.35+j*0.13,0.95,0.15-j*0.12,0.13,1.9)
				roll.rotation.z=0.1-j*0.03
			surf=0.0
		for j in 4:lantern(o,Vector3(-1.2+j*0.8,2.7+0.25*(j%2),-0.35),1.3,["ffb648","ff7a3c","5fd0c0","ffcf6a"][j])
		surf=0.7
		beam(o,"5d3420",Vector3(-1.9,3.25,-0.35),Vector3(1.9,3.25,-0.35),0.05)
		for x in [-1.85,1.85]:cyl(o,"5d3420",x,1.65,-0.35,0.06,3.3)
		for j in 4:beam(o,"2a1c17",Vector3(-1.2+j*0.8,3.25,-0.35),Vector3(-1.2+j*0.8,2.95+0.25*(j%2),-0.35),0.008)
		surf=0.0
''')
# Stalls: cloth awnings, tiled fronts, hanging lamps
i=s.index('func stall(r,idx):');j=s.index('func garland(r,z):',i);t=s[i:j]
t=t.replace('	box(t,c,0,0.53,0.71,4.97,0.88,0.055)','	surf=0.4\n	box(t,c,0,0.53,0.71,4.97,0.88,0.055)\n	surf=0.0')
a=t.index('	for i in 13:\n		var x=-2.4+i*0.4');b=t.index('	for i in [-1,1]:',a);t=t[:a]+t[b:]
t=t.replace('		box(t,col,x,3.27','		surf=0.6\n		box(t,col,x,3.27')
t=t.replace('		trim.rotation.x=PI/2\n','		trim.rotation.x=PI/2\n		surf=0.0\n	for i in 5:lantern(t,Vector3((i-2)*0.98,2.42+0.12*(i%2),0.35),0.8,["ffb648","ff8a3c","5fd0c0"][i%3])\n')
s=s[:i]+t+s[j:]
swap('func garland(r,z):','func figure(','''
func garland(r,z):
	for i in 30:
		var x=-13.5+i*0.9
		var y=5.85+x*x*0.012
		var yy=5.85+(x+0.9)*(x+0.9)*0.012
		beam(r,"3a2a22",Vector3(x,y,z),Vector3(x+0.9,yy,z),0.012)
		if i%3==0:lantern(r,Vector3(x,y-0.42,z),1.0,["ffb648","ff8a3c","ffd27a"][i/3%3])
''')
# Textile stands read as woven cloth
i=s.index('func bazaar(r):');j=s.index('		else:',i);t=s[i:j]
t=t.replace('				box(t,edge if j%2 else IVORY,x,3.0','				surf=0.6\n				box(t,edge if j%2 else IVORY,x,3.0').replace('				var c=["16616c"','				surf=0.6\n				var c=["16616c"')
s=s[:i]+t.rstrip("\n")+'\n			surf=0.0\n'+s[j:]
sub('			for j in 7:box(t,IVORY if j%2 else col,(j-3)*0.35','			surf=0.6\n			for j in 7:box(t,IVORY if j%2 else col,(j-3)*0.35')
sub('	# The café','	surf=0.0\n	# The café')
sub('			box(t,col,0,0.72,0,2.2,0.68,1.11)','			surf=0.7\n			box(t,col,0,0.72,0,2.2,0.68,1.11)')
sub('			for s in [-1,1]:\n				for j in 8:\n					var x=(j-3.5)*0.27','			surf=0.0\n			for s in [-1,1]:\n				for j in 8:\n					var x=(j-3.5)*0.27')
s=s.replace('const COATS','const COATS',1)
for a,b in {'STALL_COLORS=["188269","3073ae","cc4941","643846","c26a21","71365b"]':'STALL_COLORS=["1f6f58","285f8c","a83a30","5e3340","b0602a","6a3154"]','IVORY="ffe8b4"':'IVORY="eedcb6"'}.items(): sub(a,b)
open(p,"w",encoding="utf8",newline="\n").write(s)
q="game/project.godot";g=open(q,encoding="utf8").read()
g=g.replace('renderer/rendering_method="gl_compatibility"','renderer/rendering_method="forward_plus"').replace('"GL Compatibility"','"Forward Plus"').replace('directional_shadow/size=2048','directional_shadow/size=4096\nlights_and_shadows/directional_shadow/soft_shadow_filter_quality=3')
open(q,"w",encoding="utf8",newline="\n").write(g)
