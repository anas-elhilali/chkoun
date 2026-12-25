# Shared by every clip: smooth curves, leg solving and key baking.
import bpy, math
from mathutils import Vector, Matrix, Quaternion
from rig import *
R=math.radians; Rx=lambda a:Matrix.Rotation(R(a),3,'X'); Ry=lambda a:Matrix.Rotation(R(a),3,'Y'); Rz=lambda a:Matrix.Rotation(R(a),3,'Z')
def herm(a,b,va,vb,u,T): u2=u*u;u3=u2*u; return a*(2*u3-3*u2+1)+b*(3*u2-2*u3)+T*(va*(u3-2*u2+u)+vb*(u3-u2))
def spline(keys,N):           # periodic smooth curve through (time, value) poses
    ks=sorted(((t%N,v) for t,v in keys)); n=len(ks)
    T=[ks[i%n][0]+N*(i//n) for i in range(-2,n+3)]; Y=[ks[i%n][1] for i in range(-2,n+3)]
    S=[0]*len(T)
    for i in range(1,len(T)-1):
        h0=T[i]-T[i-1];h1=T[i+1]-T[i];d0=(Y[i]-Y[i-1])/h0;d1=(Y[i+1]-Y[i])/h1; S[i]=(d0*h1+d1*h0)/(h0+h1)
    def f(t):
        t%=N
        for i in range(1,len(T)-2):
            if T[i]<=t<T[i+1]: h=T[i+1]-T[i]; return herm(Y[i],Y[i+1],S[i],S[i+1],(t-T[i])/h,h)
    return f
def seg(keys,s):            # one-shot curve through (time, value, slope)
    if s<=keys[0][0]:return keys[0][1]
    for a,b in zip(keys,keys[1:]):
        if s<=b[0]:return herm(a[1],b[1],a[2],b[2],(s-a[0])/(b[0]-a[0]),b[0]-a[0])
    return keys[-1][1]
warn=[]
def leg(hip,ank,yaw,t,s,planted):
    d=ank-hip; L=d.length; top=(THIGH+SHIN)*.996
    if L>top:
        if planted:warn.append((round(t,1),s,round(L-top,4)))
        d*=top/L; ank=hip+d; L=top
    n=d/L; fw=Rz(yaw*.55)@Vector((0,-1,0)); fw=(fw-n*fw.dot(n)).normalized()
    a=(THIGH**2-SHIN**2+L*L)/(2*L); h=math.sqrt(max(0,THIGH**2-a*a)); knee=hip+n*a+fw*h
    def fr(dr):
        z=-dr.normalized(); x=n.cross(fw) if 0 else fw.cross(-n); x=(x-z*x.dot(z)).normalized()
        if x.x<0:x=-x
        return Matrix((x,z.cross(x),z)).transposed()
    return fr(knee-hip),fr(ank-knee),knee,ank
def bake(arm,clip):
    N,C,STANCE,pose=clip.N,clip.C,clip.STANCE,clip.pose
    order=[b[0] for b in bones()]; rest={b:arm.data.bones[b].matrix_local.to_3x3() for b in order}; par={b[0]:b[1] for b in bones()}
    act=bpy.data.actions.new(clip.TITLE); act.use_fake_user=True; arm.animation_data_create(); arm.animation_data.action=act
    def local(t):
        D,P=pose(t); D['Root']=Matrix.Identity(3); out={}
        for b in order[1:]:
            q=(rest[b].transposed()@D[par[b]].transposed()@D[b]@rest[b]).to_quaternion(); out[b]=list(q)
        out['HipsLoc']=list(rest['Hips'].transposed()@(P['Hips']-Vector((0,0,HIP)))); return out
    h=.01
    # a key on every frame, plus one at the exact instant each foot lands and leaves, where the curve may change direction
    times=sorted(set(map(float,range(N+1)))|{round(c%N,3) for c,_ in C}|{round((c+STANCE)%N,3) for c,_ in C}|set(getattr(clip,'KEYS',[])))
    S=[(t,local(t),local(t-h),local(t+h)) for t in times]
    for b in order: arm.pose.bones[b].rotation_mode='QUATERNION'
    arm.pose.bones['Hips'].keyframe_insert('location',frame=0)
    for b in order[1:]: arm.pose.bones[b].keyframe_insert('rotation_quaternion',frame=0,group=b)
    bag=act.layers[0].strips[0].channelbags[0]
    def fill(path,key):
        prev=None; rows=[]
        for t,a,l,r in S:
            v=[a[key],l[key],r[key]]
            if len(v[0])==4:
                if prev and sum(x*y for x,y in zip(prev,v[0]))<0: v[0]=[-x for x in v[0]]
                for i in(1,2):
                    if sum(x*y for x,y in zip(v[0],v[i]))<0: v[i]=[-x for x in v[i]]
            prev=v[0]; rows.append((t,v))
        for i in range(len(rows[0][1][0])):
            fc=bag.fcurves.find(path,index=i); fc.keyframe_points.clear(); fc.keyframe_points.add(len(rows))
            for j,(kp,(t,v)) in enumerate(zip(fc.keyframe_points,rows)):
                sa=(v[0][i]-v[1][i])/h; sb=(v[2][i]-v[0][i])/h; ga=(t-rows[j-1][0] if j else 1)/3; gb=(rows[j+1][0]-t if j<len(rows)-1 else 1)/3; kp.co=(t,v[0][i]); kp.interpolation='BEZIER'; kp.handle_left_type=kp.handle_right_type='FREE'
                kp.handle_left=(t-ga,v[0][i]-sa*ga); kp.handle_right=(t+gb,v[0][i]+sb*gb)
            fc.modifiers.new('CYCLES') if getattr(clip,'LOOP',True) else None; fc.update()
    fill('pose.bones["Hips"].location','HipsLoc')
    for b in order[1:]: fill(f'pose.bones["{b}"].rotation_quaternion',b)
    act.use_frame_range=True; act.frame_start=0; act.frame_end=N; act.use_cyclic=getattr(clip,'LOOP',True)
    return act
