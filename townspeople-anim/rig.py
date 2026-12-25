# Shared townspeople skeleton (adult, 4 heads tall, big head, large shoes) and a plain stand-in body.
# Metres. Faces -Y in Blender (+Z in Godot). Character's left is +X. Bone names follow Godot's humanoid profile.
import bpy, math
from mathutils import Vector, Matrix
H=1.80; HEAD=H/4                      # chin sits at 1.35
HIP=0.80; HALF=0.095                  # hip joint height, half hip width
THIGH=0.355; SHIN=0.345; ANK=0.10
HEELP=-0.113; BALL=0.15; BALLZ=0.03    # shoe: heel pivot and toe joint, measured forward from the ankle
SH=Vector((0.195,0,1.235)); UP=0.25; FORE=0.225; ARM=45   # arm rest angle away from hanging, degrees
def armd(s): return Vector((s*math.sin(math.radians(ARM)),0,-math.cos(math.radians(ARM))))
def bones():
    b=[('Root',None,(0,0,0),(0,-.2,0)),('Hips','Root',(0,0,HIP),(0,0,.90)),('Spine','Hips',(0,0,.90),(0,0,1.04)),('Chest','Spine',(0,0,1.04),(0,0,1.29)),
       ('Neck','Chest',(0,0,1.29),(0,-.005,1.37)),('Head','Neck',(0,-.005,1.37),(0,-.005,H))]
    for n,s in(('Left',1),('Right',-1)):
        sh=Vector((s*SH.x,0,SH.z)); d=armd(s); e=sh+d*UP; w=e+d*FORE
        b+=[(n+'Shoulder','Chest',(s*.05,0,1.25),sh),(n+'UpperArm',n+'Shoulder',sh,e),(n+'LowerArm',n+'UpperArm',e,w),(n+'Hand',n+'LowerArm',w,w+d*.075),(n+'Fingers',n+'Hand',w+d*.075,w+d*.15)]
        x=s*HALF
        b+=[(n+'UpperLeg','Hips',(x,0,HIP),(x,0,HIP-THIGH)),(n+'LowerLeg',n+'UpperLeg',(x,0,HIP-THIGH),(x,0,ANK)),(n+'Foot',n+'LowerLeg',(x,0,ANK),(x,-BALL,BALLZ)),(n+'Toes',n+'Foot',(x,-BALL,BALLZ),(x,-.285,BALLZ))]
    return b
def lin(h): return [(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4))]
def mat(n,h,rough=.85,sheen=.3):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); c=(*lin(h),1)
    p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value=rough; p.inputs['Sheen Weight'].default_value=sheen; m.diffuse_color=c; return m
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
class Body:
    def __init__(s,arm): s.arm=arm; s.objs=[]
    def mesh(s,name,v,f,m,w):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f); me.materials.append(m)
        for p in me.polygons:p.use_smooth=True
        o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
        for i,p in enumerate(v):
            d=w(Vector(p)) if callable(w) else {w:1}; t=sum(d.values())
            for k,x in d.items():
                if x>1e-4:(o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i],x/t,'REPLACE')
        o.parent=s.arm; q=o.modifiers.new('Armature','ARMATURE'); q.object=s.arm; s.objs.append(o); return o
    def loft(s,name,rings,m,w,n=28):   # rings: centre, x axis*rx, y axis*ry
        v=[];f=[]
        for c,a,b in rings:
            for k in range(n):
                t=2*math.pi*k/n; v.append(Vector(c)+Vector(a)*math.cos(t)+Vector(b)*math.sin(t))
        for i in range(len(rings)-1):
            for k in range(n):
                q=(k+1)%n; f.append((i*n+k,i*n+q,(i+1)*n+q,(i+1)*n+k))
        f+=[tuple(range(n))[::-1],tuple(range((len(rings)-1)*n,len(rings)*n))]
        return s.mesh(name,v,f,m,w)
    def ball(s,name,c,r,m,w,rot=None,fn=None,nu=28,nv=18):
        v=[];f=[]; rot=rot or Matrix.Identity(3); c=Vector(c) if c else Vector()
        for j in range(nv+1):
            a=math.pi*j/nv
            for k in range(nu):
                t=2*math.pi*k/nu; p=Vector((math.sin(a)*math.cos(t),math.sin(a)*math.sin(t),math.cos(a)))
                v.append(fn(p) if fn else c+rot@Vector((p.x*r[0],p.y*r[1],p.z*r[2])))
        for j in range(nv):
            for k in range(nu):
                q=(k+1)%nu; f.append((j*nu+k,(j+1)*nu+k,(j+1)*nu+q,j*nu+q))
        return s.mesh(name,v,f,m,w)
def prof(keys,x):      # smooth lookup through (x, values...) rows
    for a,b in zip(keys,keys[1:]):
        if x<=b[0]:
            t=max(0,(x-a[0])/(b[0]-a[0])); t=t*t*(3-2*t)*.5+t*.5
            return [p+(q-p)*t for p,q in zip(a[1:],b[1:])]
    return list(keys[-1][1:])
def build():
    ad=bpy.data.armatures.new('Townsperson'); arm=bpy.data.objects.new('Townsperson',ad); bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    for n,p,h,t in bones():
        e=ad.edit_bones.new(n); e.head=h; e.tail=t; e.use_deform=n!='Root'
        if p:e.parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); ad.display_type='STICK'
    B=Body(arm); X=Vector((1,0,0)); Y=Vector((0,1,0))
    skin=mat('skin','c98a5e',.6,.1); coat=mat('coat','b5482f'); trim=mat('trim','e8c98a'); trou=mat('trousers','3f4f63'); shoe=mat('shoe','e0a52c',.6,.1); sole=mat('sole','6b4124'); hair=mat('hair','2a1d18',.7)
    white=mat('white','f7f3ea',.3,0); dark=mat('dark','1c1412',.25,0); lip=mat('lip','7d3a2c',.6,0); blush=mat('nose','d18660',.6,.1)
    # coat: belly, waist, chest, sloping shoulders. The hem gives way to the thighs.
    K=[(.655,.226,.204,-.012),(.70,.232,.210,-.016),(.82,.232,.208,-.020),(.95,.218,.192,-.020),(1.08,.206,.174,-.012),(1.18,.196,.152,0),(1.25,.162,.124,.006),(1.30,.105,.092,.004),(1.345,.078,.076,0)]
    def tw(p):
        d={}; z=p.z; a=ss(.80,.96,z); b=ss(.96,1.12,z)
        d['Hips']=1-a; d['Spine']=a*(1-b); d['Chest']=a*b
        g=.72*(1-ss(.66,.86,z))
        if g>0:
            l=ss(-.10,.10,p.x); d['Hips']*=1-g; d['LeftUpperLeg']=g*l; d['RightUpperLeg']=g*(1-l)
        nk=ss(1.27,1.35,z); d['Chest']*=1-.5*nk; d['Neck']=.5*nk*a*b
        return d
    def ring(z,g=0):
        rx,ry,cy=prof(K,z); return ((0,cy,z),X*(rx+g),Y*(ry+g))
    B.loft('coat',[((0,0,.668),X*.17,Y*.14)]+[ring(.655+.69*i/44) for i in range(45)],coat,tw,40)
    B.loft('hem',[ring(.668,-.01),ring(.648,.004),ring(.652,.013),ring(.672,.014),ring(.688,.010),ring(.692,-.01)],trim,tw,40)
    B.loft('collar',[((0,-.002,z),X*r,Y*r*.98) for z,r in((1.315,.085),(1.312,.108),(1.33,.118),(1.352,.112),(1.362,.092),(1.355,.07))],trim,lambda p:{'Chest':.5,'Neck':.5},32)
    for i,z in enumerate((.80,.92,1.04,1.16)):
        rx,ry,cy=prof(K,z); B.ball(f'button{i}',(0,cy-ry-.002,z),(.016,.010,.016),trim,tw,nu=12,nv=8)
    # head
    hz=1.35+HEAD/2; hy=-.012
    def hd(p):
        q=Vector((p.x*.226,p.y*.208,p.z*HEAD/2)); j=ss(.15,-.9,p.z) if 0 else (1-ss(-.9,.15,p.z)); q.x*=1+.10*j*(1-j)*4*.6; return Vector((0,hy,hz))+q
    B.ball('head',0,0,skin,'Head',fn=hd,nu=40,nv=28)
    B.loft('neck',[((0,0,z),X*.066,Y*.066) for z in(1.29,1.33,1.37,1.41)],skin,lambda p:{'Neck':1-ss(1.33,1.41,p.z),'Head':ss(1.33,1.41,p.z)})
    def cap(p):
        front=max(0,-p.y); low=.02+.50*ss(.25,.75,front); z=max(p.z,low-.32*(1-ss(-.1,.5,front)))
        k=math.sqrt(max(0,1-z*z))/max(1e-6,math.hypot(p.x,p.y)) if z!=p.z else 1
        g=1.055 if z==p.z else .985
        return Vector((p.x*k*.226*g,hy+p.y*k*.208*g+.004,hz+z*HEAD/2*g))
    B.ball('hair',0,0,hair,'Head',fn=cap,nu=96,nv=72)
    fy=hy-.194
    for s in(1,-1):
        B.ball('ear',(s*.230,hy+.012,hz-.025),(.022,.036,.048),skin,'Head',nu=16,nv=12)
        B.ball('eye',(s*.074,fy+.006,hz+.018),(.050,.027,.057),white,'Head')
        B.ball('pupil',(s*.069,fy-.018,hz+.014),(.021,.008,.024),dark,'Head',nu=16,nv=10)
        B.ball('brow',(s*.080,fy-.002,hz+.104),(.046,.016,.012),hair,'Head',Matrix.Rotation(s*.22,3,'Y'),nu=16,nv=10)
        B.ball('tache',(s*.036,fy-.018,hz-.082),(.046,.020,.017),hair,'Head',Matrix.Rotation(s*.30,3,'Y'),nu=18,nv=10)
    B.ball('nose',(0,fy-.026,hz-.035),(.040,.040,.041),blush,'Head',nu=20,nv=14)
    B.ball('mouth',(0,fy+.006,hz-.122),(.038,.012,.007),lip,'Head',nu=18,nv=10)
    for n,s in(('Left',1),('Right',-1)):
        sh=Vector((s*SH.x,0,SH.z)); d=armd(s); u=Vector((-d.z*s,0,d.x*s))
        def aw(p,n=n,sh=sh,d=d):
            q=(p-sh).dot(d); a=ss(-.07,.07,q); b=ss(UP-.07,UP+.07,q); c=ss(UP+FORE-.02,UP+FORE+.02,q)
            return {'Chest':(1-a)*.45,n+'Shoulder':(1-a)*.55,n+'UpperArm':a*(1-b),n+'LowerArm':a*b*(1-c),n+'Hand':a*b*c*.3}
        A=[(-.085,.02),(-.075,.045),(-.05,.066),(0,.078),(.08,.076),(.18,.068),(UP,.066),(.33,.064),(.42,.066),(.455,.067)]
        L=[-.085+.54*i/34 for i in range(35)]
        B.loft(n+'Sleeve',[(sh+d*q,u*prof(A,q)[0],Y*prof(A,q)[0]) for q in L]+[(sh+d*.45,u*.045,Y*.045)],coat,aw)
        B.loft(n+'Cuff',[(sh+d*q,u*r,Y*r) for q,r in((.425,.060),(.425,.074),(.44,.079),(.462,.078),(.472,.068),(.465,.045))],trim,n+'LowerArm')
        w=sh+d*(UP+FORE); R=Matrix((u,Y,-d)).transposed()   # columns: across, back, up the arm
        def hw(p,n=n,w=w,d=d): t=ss(.055,.10,(p-w).dot(d)); return {n+'Hand':1-t,n+'Fingers':t}
        B.ball(n+'Palm',w+d*.045,(.030,.050,.062),skin,hw,R)
        for k in range(4):      # relaxed fingers side by side, palm facing the thigh
            y=-.034+.0225*k; L2=(.050,.056,.053,.044)[k]; B.ball(n+'Finger',w+d*(.092+.004*(k in(1,2)))+Y*(y*1.08)-u*.012,(.0175,.0155,L2),skin,hw,Matrix.Rotation(s*(.42+.06*k),3,'Y')@Matrix.Rotation(-.10*(k-1.5),3,'X')@R,nu=14,nv=12)
        B.ball(n+'Thumb',w+d*.052+Y*-.050-u*.014,(.017,.017,.042),skin,n+'Hand',Matrix.Rotation(-.45,3,'X')@R,nu=14,nv=12)
        x=s*HALF
        def lw(p,n=n): a=ss(HIP-THIGH+.075,HIP-THIGH-.075,p.z) if 0 else 1-ss(HIP-THIGH-.075,HIP-THIGH+.075,p.z); b=ss(.72,.84,p.z); return {'Hips':b*.8,n+'UpperLeg':(1-a)*(1-b*.8),n+'LowerLeg':a}
        G=[(.105,.062),(.13,.074),(.20,.074),(.32,.078),(.445,.084),(.60,.094),(.75,.098),(.84,.085)]
        B.loft(n+'Trouser',[((x,0,.125),X*.04,Y*.04)]+[((x,0,z),X*prof(G,z)[0],Y*prof(G,z)[0]) for z in[.105+.735*i/44 for i in range(45)]],trou,lw)
        B.loft(n+'Sock',[((x,0,z),X*.05,Y*.052) for z in(.05,.09,.13,.17)],skin,lambda p,n=n:{n+'Foot':1-ss(.08,.15,p.z),n+'LowerLeg':ss(.08,.15,p.z)},20)
        def fw(p,n=n): t=ss(BALL-.035,BALL+.035,-p.y); return {n+'Foot':1-t,n+'Toes':t}
        def shp(p,g=0,flat=False):      # big round-toed shoe
            f=.085+(.200+g)*p.x; wd=prof([(-.12,.068),(-.03,.078),(.06,.084),(.16,.102),(.30,.092)],f)[0]+g
            hgt=prof([(-.12,.122),(0,.128),(.08,.120),(.17,.112),(.30,.100)],f)[0]
            sy=math.copysign(abs(p.y)**.85,p.y)
            z=(.028 if p.z>0 else 0) if flat else max(.012,.022+hgt*p.z)
            return Vector((x+wd*sy+s*.008*ss(.0,.2,f),-f,z))
        B.ball(n+'Shoe',0,0,shoe,fw,fn=lambda p:shp(p),nu=36,nv=24)
        B.ball(n+'Sole',0,0,sole,fw,fn=lambda p:shp(p*(1 if abs(p.z)<.35 else 1),.006,True),nu=36,nv=24)
    return arm,B
