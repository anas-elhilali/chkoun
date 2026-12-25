# Game cast on the shared townspeople skeleton. Reuses the approved sculpts (../blender-cast) for heads, colours and trims.
# Units while modelling ("U"): 1 U = 0.3 m = 100 px of the cast reference. Faces -Y, character's left is +X, ground z=0, chin z=4.5.
import bpy,sys,os,math
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));SRC=os.path.join(H,'..','blender-cast');sys.path.insert(0,SRC);sys.dont_write_bytecode=True
import sculpt as S
from sculpt import *
U=.3;lin=S.lin
HIP=2.667;KNEE=1.483;ANK=.333;HX=.317;SHX=.65;SHZ=4.117;UP=.833;FORE=.75
KIND=dict(skin=1.,felt=.8,hair=.6,leather=.4,metal=.2,gloss=0.)
MATK={};PARTS=[]      # name -> (linear rgb, kind);  (object, weights, triangle budget)
def mat(n,h,kind='felt'):
    MATK[n]=(lin(h),KIND[kind]);S.MATS[n]=bpy.data.materials.get(n) or bpy.data.materials.new(n);return n
def base():
    for n,h,k in (('skin','c98a5e','skin'),('goldmetal','e2a52e','metal'),('cream','e6dccb','felt'),('gold','dfa83a','felt'),('navy','2b3040','felt'),('shoe_yellow','e0a428','leather'),('stitch_gold','dcb35a','felt'),('stitch_pale','ecc7ae','felt')): mat(n,h,k)
def guess(n):
    n=n.lower()
    if any(k in n for k in('goldmetal',)):return 'metal'
    if any(k in n for k in('eyewhite','iris','pupil','glint','frame','visor','teeth')):return 'gloss'
    if any(k in n for k in('hair','brow','curl','tassel','beard','lash')):return 'hair'
    if any(k in n for k in('shoe','boot','sneaker','bag','belt','sole')):return 'leather'
    if n in('skin','lip','lipline','tongue'):return 'skin'
    return 'felt'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
# ---------- weights: functions of a rest position in metres (Blender axes) -> {bone:weight}
def w_head(p):return {'Head':1}
def w_chest(p):return {'Chest':1}
def w_neck(p):t=ss(1.27,1.42,p.z);return {'Chest':1-.6*t,'Neck':.6*t}      # scarves and collars
def w_hips(p):return {'Hips':1}
def w_torso(p,share=.75):
    """tops, coats and robes; below the hip joint the cloth is carried by the legs"""
    z=p.z;a=ss(.80,.96,z);b=ss(.96,1.12,z);d={'Hips':1-a,'Spine':a*(1-b),'Chest':a*b}
    g=share*(1-ss(.62,.86,z))
    if g>0:
        l=ss(-.11,.11,p.x);k=(1-ss(.36,.54,z))*(.6+.25*ss(-.1,.1,p.y));d['Hips']*=1-g
        for n,q in(('Left',l),('Right',1-l)):d[n+'UpperLeg']=g*q*(1-k);d[n+'LowerLeg']=g*q*k
    nk=ss(1.27,1.35,z);d['Chest']*=1-.5*nk;d['Neck']=.5*nk*a*b;return d
def w_robe(p):return w_torso(p,1.)
def armline(s,spread=0):
    """+1 left, -1 right: shoulder, direction down the arm (U)"""
    a=math.radians(45+spread);return np.array((s*SHX,0,SHZ)),np.array((s*math.sin(a),0,-math.cos(a)))
def w_arm(s,spread=0):
    n='Left' if s>0 else 'Right';sh,d=armline(s,spread);sh=Vector(sh)*U;d=Vector(d)
    def f(p):
        q=(p-sh).dot(d);a=ss(-.07,.07,q);b=ss(UP*U-.13,UP*U+.13,q);c=ss((UP+FORE)*U-.02,(UP+FORE)*U+.02,q)
        return {'Chest':(1-a)*.45,n+'Shoulder':(1-a)*.55,n+'UpperArm':a*(1-b),n+'LowerArm':a*b*(1-c*.3),n+'Hand':a*b*c*.3}
    return f
def w_fore(s):return lambda p:{('Left' if s>0 else 'Right')+'LowerArm':1}
def w_hand(s,spread=0):
    n='Left' if s>0 else 'Right';sh,d=armline(s,spread);w=Vector(sh+d*(UP+FORE))*U;d=Vector(d)
    def f(p):t=ss(.05,.11,(p-w).dot(d));e=1-ss(-.05,.0,(p-w).dot(d));return {n+'LowerArm':e,n+'Hand':(1-t)*(1-e),n+'Fingers':t*(1-e)}
    return f
def w_leg(s):
    n='Left' if s>0 else 'Right'
    def f(p):a=1-ss(KNEE*U-.075,KNEE*U+.075,p.z);b=ss(.72,.84,p.z)*.8;return {'Hips':b,n+'UpperLeg':(1-a)*(1-b),n+'LowerLeg':a}
    return f
def w_pelvis(p):      # one-piece hips that run into both legs
    l=ss(-.05,.05,p.x);a=w_leg(1)(p);b=w_leg(-1)(p);d={}
    for w,q in((a,l),(b,1-l)):
        for k,v in w.items():d[k]=d.get(k,0)+v*q
    return d
def w_ankle(s):
    n='Left' if s>0 else 'Right';return lambda p:{n+'Foot':1-ss(.08,.15,p.z),n+'LowerLeg':ss(.08,.15,p.z)}
def w_shoe(s):
    n='Left' if s>0 else 'Right'
    def f(p):t=ss(.115,.185,-p.y);return {n+'Foot':1-t,n+'Toes':t}
    return f
# ---------- collecting parts
class part:
    """with part(weights, tris): everything modelled inside gets these weights and shares this triangle budget"""
    def __init__(s,w,tris):s.w=w;s.t=tris
    def __enter__(s):s.a=set(S.Ctx.col.objects)
    def __exit__(s,*e):
        n=[o for o in S.Ctx.col.objects if o not in s.a and o.type=='MESH'];dg=bpy.context.evaluated_depsgraph_get()
        for o in n:
            if o.modifiers:
                bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
        c=[sum(len(p.vertices)-2 for p in o.data.polygons) for o in n];tot=sum(math.sqrt(x) for x in c) or 1
        for o,x in zip(n,c):PARTS.append((o,s.w,x if 'stitch' in o.name else x/4 if 'button' in o.name or 'stud' in o.name else min(x,s.t*math.sqrt(x)/tot)))
# ---------- shared body pieces
def Z(z):return 678-100*z          # height in U -> the px rows that Garment uses
def garment(rings,**k):
    """rings: (z, half width, half depth[, x offset]) top to bottom, U"""
    return Garment([(Z(r[0]),1000+100*(r[3] if len(r)>3 else 0),100*r[1],100*r[2]) for r in rings],**k)
def flat_stitch(s,name,paths,mat,dash=.075,gapl=.05,r=.011):      # two triangles a dash
    v=[];f=[]
    for path in paths:
        q=spline(path,16);P=s.pt(q[:,0],q[:,1],.012);N=s.n(q[:,0],q[:,1]);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);x=0
        at=lambda A,t:np.array([np.interp(t,L,A[:,i]) for i in range(3)])
        while x+dash<L[-1]:
            a,b=at(P,x),at(P,x+dash);w=unit(np.cross(at(N,x),b-a))*r;k=len(v);v+=[a-w,b-w,b+w,a+w];f.append([k,k+1,k+2,k+3]);x+=dash+gapl
    return mesh(name,v,f,mat)
Garment.stitch=flat_stitch
_crease=S.crease;S.crease=lambda *a,**k:_crease(*a,**k)*.3      # deep sleeve folds turn ragged at this triangle count
S.stitches=lambda *a,**k:None      # ring stitches on cuffs are too fine for the game
def arm(s,r,mt,cuff=None,cuffw=.14,tris=700,spread=0,upto=1.0,band=None,vox=.03):
    """sleeve. r: radii at shoulder, mid upper arm, elbow, wrist. upto: how far towards the wrist it reaches (short sleeves <.5). band: (material, distance back from the cuff end, half width)"""
    sh,d=armline(s,spread);L=(UP+FORE)*upto;n='sleeve '+('L' if s>0 else 'R')
    with part(w_arm(s,spread),tris):
        S.sleeve(n,[sh-d*.18,sh+d*L*.3,sh+d*L*.62,sh+d*L],r,mt,cuff,cuffw,vox)
        if band:
            m,back,w=band;R=r[-1]+.03;S.lathe(n+' band',[(R-.04,-w),(R+.012,-w*.8),(R+.024,0),(R+.012,w*.8),(R-.04,w)],m,frame(sh+d*(L-back),d),32)
def bare_arm(s,r,skin,start=.35,tris=450,spread=0):
    """bare arm from below a short sleeve to the wrist. r: radii at start, elbow, wrist"""
    sh,d=armline(s,spread);c=lin(skin);a,b,e=sh+d*start,sh+d*UP,sh+d*(UP+FORE)
    with part(w_arm(s,spread),tris):sculpt('arm',lambda P:smin(cone(P,a,b,r[0],r[1]),cone(P,b,e,r[1],r[2]),.07),np.minimum(a,e)-.3,np.maximum(a,e)+.3,.022,'skin',colfn=lambda v:np.tile(c,(len(v),1)))
def hands(skin,L=.6,fat=1.15,tris=620,spread=0,curl=(.28,.34,.4,.46)):
    for s in(1,-1):
        sh,d=armline(s,spread);w=sh+d*(UP+FORE-.04);inn=np.array((-s*-d[2],0,-abs(d[0])))
        with part(w_hand(s,spread),tris):hand('hand '+('L' if s>0 else 'R'),w,d,inn,L,-s,curl,.05,.3,.55,col=lin(skin),fat=fat,arm=w-d*.15,vox=.018)
def leg(s,r,mt,top=None,bot=.36,cuff=None,cuffw=.14,tris=420,x=HX):
    """trouser leg. r: radii at top, knee, ankle. top: z where it starts (under a robe start just above the hem)"""
    t=HIP+.05 if top is None else top;z=[t,(t+KNEE)/2 if t>KNEE+.3 else t*.66+bot*.34,KNEE if t>KNEE+.3 else t*.33+bot*.67,bot];R=np.interp(z[::-1],[bot,KNEE,HIP],[r[2],r[1],r[0]])[::-1]
    with part(w_leg(s),tris):sleeve('trouser '+('L' if s>0 else 'R'),[(s*x,0,q) for q in z],list(R),mt,cuff,cuffw,vox=.028)
def ankle(s,r,skin=None,mt='skin',tris=80):
    with part(w_ankle(s),tris):
        c=lin(skin) if skin else (1,1,1);balls('ankle',[((s*HX,0,.36),(r,r,.34))],mt)
        if skin:PARTC[S.Ctx.col.objects[-1].name]=c
PARTC={}
def feet(L,w,h,mt,sole='cream',lace=None,tris=560,style='slip'):
    """heel sits at y=+.37 behind the ankle, as the clips expect; L about 1.15 to 1.3"""
    for s in(1,-1):
        with part(w_shoe(s),tris):shoe('shoe '+('L' if s>0 else 'R'),Matrix.Translation((s*(HX+.02),.37,0)),L,w,h,mt,sole,'lace' if lace else style,lace)
# ---------- pieces taken from the approved line-up
def load(name):
    f=os.path.join(SRC,'cast_lineup_v2.blend')
    with bpy.data.libraries.load(f,link=False) as(a,b):b.collections=[name]
    c=b.collections[0];bpy.context.scene.collection.children.link(c);bpy.context.view_layer.update();return c
def take(o,M):
    me=o.data.copy();me.transform(M@o.matrix_world)
    if (M@o.matrix_world).to_3x3().determinant()<0:me.flip_normals()
    for i,m in enumerate(me.materials):
        n=m.name.split('.')[0] if m.name.split('.')[-1].isdigit() else m.name
        if n not in MATK:
            b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');MATK[n]=(tuple(m.diffuse_color[:3]),KIND[guess(n)])
        S.MATS[n]=S.MATS.get(n) or bpy.data.materials.get(n) or m;me.materials[i]=S.MATS[n]
    q=bpy.data.objects.new('T '+o.name,me);S.Ctx.col.objects.link(q);return q
def round_eye(q):      # keep only the rings that matter, so pupil and iris stay true circles
    v=[tuple(p.co) for p in q.data.vertices];R=[0,4,8,10,12];C=range(0,40,2) if len(v)>=640 else [];nv=[];f=[];mi=[]
    for j in R:nv+=[v[j*40+k] for k in C]
    n=len(C)
    for j in range(len(R)-1):
        for k in range(n):l=(k+1)%n;f.append([j*n+k,(j+1)*n+k,(j+1)*n+l,j*n+l]);mi.append((1,2,0,0)[j])
    me=bpy.data.meshes.new('eye');me.from_pydata(nv,[],f)
    for m in q.data.materials:me.materials.append(m)
    me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[True]*len(f));me.update();q.data=me
def head(col,size,scale,y=-.03,dz=0,extra=(),skip=(),tris=6500,gaze=.35,budget={}):
    """the approved head, straightened: yaw and roll removed. extra: name parts of world-space pieces that belong to the head.
    size: Head size in the cast file. scale: this character's game scale (kept out of the head so heads stay in proportion)"""
    piv=next(o for o in col.objects if o.type=='EMPTY' and 'HEAD' in o.name);k=size/scale**.5
    M=Matrix.Translation((0,y,4.5+.98*k+dz))@Matrix.Scale(k,4)@piv.matrix_world.inverted()
    # eyes look nearly straight ahead: turn eye and glint about the eye centre
    obs=[o for o in col.objects if o.type=='MESH' and (o.parent==piv or any(e in o.name for e in extra)) and not any(e in o.name for e in skip)]
    w={'face':3.2,'teeth':.7,'eye':.55,'catchlight':.12,'lashes':.5,'brow':.4,'moustache':.9,'curls':3.,'hood':1.8,'scarf head':1.8,'crown':1.,'puff':.55,'ribs':1.2,'pompon':1.2,'fringe':.6}
    W=[next((v for a,v in {**w,**budget}.items() if a in o.name),.8) for o in obs];tot=sum(W);eyes={}
    for o in obs:
        if ' eye ' in o.name:v=np.array([tuple(M@o.matrix_world@p.co) for p in o.data.vertices]);eyes[o.name[-1]]=v[-40:].mean(0)*0+(v.max(0)+v.min(0))/2
    for o,b in zip(obs,W):
        q=take(o,M)
        if (' eye ' in o.name or 'catchlight' in o.name) and gaze is not None:
            c=Vector(eyes[o.name[-1]]);src=next(e for e in col.objects if ' eye '+o.name[-1] in e.name);ax=((M@src.matrix_world)@Vector(tuple(src.data.vertices[0].co)))-c
            tgt=Vector((ax.x*gaze,ax.y,ax.z*.5)).normalized();R=ax.normalized().rotation_difference(tgt).to_matrix().to_4x4();q.data.transform(Matrix.Translation(c)@R@Matrix.Translation(-c))
        if ' eye ' in o.name:round_eye(q)
        n=sum(len(p.vertices)-2 for p in q.data.polygons);PARTS.append((q,w_head,n if ' eye ' in o.name else min(n,tris*b/tot)))
def neckwear(col,names,at,to,w=w_neck,tris=1400,scale=1.,only=None):
    """scarves and hoods from the line-up: moved so that reference point `at` (px,py) lands on `to` (x,y,z in U)"""
    c=Vector([float(i) for i in W(*at,0)]);M=Matrix.Translation(Vector(to))@Matrix.Scale(scale,4)@Matrix.Translation(-c);obs=[o for o in col.objects if o.type=='MESH' and any(o.name.endswith(n) for n in names)]
    for o in obs:
        q=take(o,M);n=sum(len(p.vertices)-2 for p in q.data.polygons);PARTS.append((q,w,min(n,tris/len(obs))))
