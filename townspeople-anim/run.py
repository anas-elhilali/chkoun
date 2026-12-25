# The panicked run: 32 frames at 30 fps = two strides = four different steps, at the game's 5.2 m/s sprint.
# Same person as the walk, no longer pretending: shoulders by the ears, hands up and flapping, knees and heels everywhere.
import math
from mathutils import Vector, Matrix
from rig import *
from motion import *
from motion import spline as _spline
TITLE='run'; FPS=30; N=32; SPEED=5.2; V=SPEED/FPS
C=[(0.0,'L'),(8.3,'R'),(15.8,'L'),(24.2,'R')]
SIDE={'L':1,'R':-1}; NAME={'L':'Left','R':'Right'}
STANCE=3.8
AHEAD=[.250,.235,.255,.225]
KICK=[.40,.45,.38,.47]             # how high the heel flies up behind, for the swing that ends in each strike
KNEE=[.34,.30,.36,.31]             # ankle height as the knee drives through in front
TOEOUT={'L':9,'R':14}; TRACK={'L':.100,'R':.106}
STRIKE=[14,11,15,12]; PUSH=[-46,-50,-47,-51]
spline=lambda keys:_spline(keys,N)
steps=lambda *rows:spline([(C[k][0]+dt,vals[k]) for dt,vals in rows for k in range(4)])
hip_z   =steps((0,[.765,.770,.762,.772]),(1.8,[.702,.714,.698,.717]),(3.8,[.772,.768,.775,.770]),(5.9,[.832,.818,.838,.822]))
hip_x   =steps((2.0,[.026,-.020,.023,-.024]))
hip_f   =steps((1.4,[-.012,-.010,-.013,-.010]),(5,[.012,.010,.013,.010]))
hip_yaw =steps((-.4,[-14,12,-13,13.5]))
hip_roll=steps((2.0,[-8,6,-7.4,6.8]))
hip_tip =steps((1.8,[11,9.5,11.5,10]),(5.8,[6,7,5.5,6.5]))
ch_yaw  =steps((.6,[17,-14,16,-15.5]))
ch_roll =steps((2.8,[6,-4.4,5.4,-5]))
ch_tip  =steps((2.6,[14,12,15,12.5]),(6.4,[4,5.5,3.2,5]))
LAG=2.4
shrug   =steps((1.6,[19,17,20,17]),(4.8,[11,10,10.5,11]))
def arm_curves(s):
    fw=[1,3] if s=='L' else [0,2]; bk=[0,2] if s=='L' else [1,3]
    A={'L':((74,84),(14,22),.8),'R':((62,54),(20,8),.2)}[s]          # upper arm
    sw=spline([(C[k][0]+A[2],A[0][i]) for i,k in enumerate(fw)]+[(C[k][0]+A[2],A[1][i]) for i,k in enumerate(bk)])
    E={'L':((88,78),(142,152)),'R':((98,108),(134,148))}[s]                # elbow opens in front, folds behind
    el=spline([(C[k][0]+A[2]+1.5,E[0][i]) for i,k in enumerate(fw)]+[(C[k][0]+A[2]+1.3,E[1][i]) for i,k in enumerate(bk)])
    return sw,el
ARMS={s:arm_curves(s) for s in 'LR'}
# elbows flap out like wings: they float up as the body drops
OUT={'L':steps((1.9,[66,56,70,58]),(5.6,[40,36,38,42])),'R':steps((2.2,[50,60,52,64]),(5.9,[34,37,36,33]))}
def plant(j):  k=j%4; return C[k][0]+N*(j//4)
def ground(j): return plant(j)*V+AHEAD[j%4]
def stance_pitch(k,s): return seg([(0,STRIKE[k],-14),(.9,0,0),(1.5,0,0),(STANCE,PUSH[k],-24)],s)
def ankle(j,s):
    p=stance_pitch(j%4,s); a=R(p)
    if p>=0: of=HEELP+(-HEELP)*math.cos(a)-ANK*math.sin(a); z=-HEELP*math.sin(a)+ANK*math.cos(a)
    else:
        rf,rz=-BALL,ANK-BALLZ; of=BALL+rf*math.cos(a)-rz*math.sin(a); z=BALLZ+rf*math.sin(a)+rz*math.cos(a)
    return of,z,p
def flow(pts,s,v0,v1):      # smooth curve through (time, value) with given end slopes
    sl=[v0]+[((b[1]-a[1])/(b[0]-a[0])*(c[0]-b[0])+(c[1]-b[1])/(c[0]-b[0])*(b[0]-a[0]))/(c[0]-a[0]) for a,b,c in zip(pts,pts[1:],pts[2:])]+[v1]
    return seg([(t,v,m) for (t,v),m in zip(pts,sl)],s)
def foot(s,t):
    J=[j for j in range(-6,9) if C[j%4][1]==s and plant(j)<=t+1e-9][-1]; k=J%4; q=t-plant(J)
    sd=SIDE[s]; yaw=sd*TOEOUT[s]; x=sd*TRACK[s]; c=math.cos(R(yaw)); w=math.sin(R(yaw)); slap=seg([(0,12,0),(.7,8,-8),(1.7,0,0)],q)
    if q<=STANCE:
        of,z,p=ankle(J,q); return ground(J)+of*c,x+of*w,z,p,(p if p>0 else 0)+slap,yaw,True
    n=J+2; kn=n%4; T=plant(n)-plant(J)-STANCE; r=q-STANCE; u=r/T
    a0=ankle(J,STANCE); a1=ankle(J,STANCE-.05); b=ankle(n,0)
    # measured from the moving body: whip back and up, fold through under the hips, reach, then paw back to land
    r0=ground(J)+a0[0]*c-(plant(J)+STANCE)*V; r1=ground(n)+b[0]*c-plant(n)*V
    f=t*V+flow([(0,r0),(T*.20,-.40),(T*.42,-.20),(T*.66,.17),(T*.86,.31),(T,r1)],r,(a0[0]-a1[0])/.05*c-V,-.11)
    z=flow([(0,a0[1]),(T*.24,KICK[kn]),(T*.46,KICK[kn]-.02),(T*.68,KNEE[kn]),(T*.88,.19),(T,b[1])],r,(a0[1]-a1[1])/.05,-.045)
    x=herm(x+a0[0]*w,x+b[0]*w,0,0,u,T)+sd*.075*math.sin(math.pi*u)**2
    p=flow([(0,PUSH[k]),(T*.20,-84),(T*.45,-66),(T*.70,-14),(T*.90,STRIKE[kn]+4),(T,STRIKE[kn])],r,-24,-2)
    toe=p+flow([(0,-PUSH[k]),(T*.07,58),(T*.17,34),(T*.34,-12),(T*.6,-12),(T*.85,6),(T,12)],r,14,1)
    return f,x,z,p,toe,yaw+sd*12*math.sin(math.pi*u)**2,False
def pose(t):
    D={};P={}; root=t*V
    D['Hips']=Rz(hip_yaw(t))@Ry(hip_roll(t))@Rx(hip_tip(t)); P['Hips']=Vector((hip_x(t),-hip_f(t),hip_z(t)))
    ch=lambda q:Rz(ch_yaw(q))@Ry(ch_roll(q))@Rx(ch_tip(q))
    D['Chest']=ch(t); D['Spine']=D['Hips'].to_quaternion().slerp(ch(t+.5).to_quaternion(),.45).to_matrix()
    q=t-LAG; nod=(hip_z(q)-.765)*-75
    D['Head']=Rz(.34*ch_yaw(q))@Ry(.5*ch_roll(q)+.3*hip_roll(q))@Rx(-2+nod)
    D['Neck']=D['Chest'].to_quaternion().slerp(D['Head'].to_quaternion(),.45).to_matrix()
    lim=lambda v,m:m*math.tanh(v/m)
    for s in 'LR':
        n=NAME[s]; sd=SIDE[s]; sw,el=ARMS[s]; out=OUT[s]
        D[n+'Shoulder']=D['Chest']@Ry(-sd*shrug(t-.5))@Rz(-sd*.10*sw(t))
        rest=Ry(-sd*ARM).transposed(); carry=lambda q:Rz(.6*ch_yaw(q))
        b=lambda q:sw(q)+el(q)
        D[n+'UpperArm']=carry(t)@Ry(-sd*out(t))@Rx(-sw(t))@rest
        wave=lambda q:27+1.0*(out(q-1.6)-49)            # forearms tip outwards and wave a beat behind the elbows
        D[n+'LowerArm']=carry(t-.7)@Ry(sd*wave(t))@Rx(-b(t))@rest
        def limp(lag,m,base): return D[n+'LowerArm']@rest.transposed()@Ry(sd*lim((wave(t-lag)-wave(t))*1.5,m*.85))@Rx(-(lim((b(t-lag)-b(t))*1.15,m)+base))@rest
        D[n+'Hand']=limp(2.0,50,-34); D[n+'Fingers']=limp(3.4,64,-50)
        f,x,z,p,toe,yaw,pl=foot(s,t)
        hj=P['Hips']+D['Hips']@Vector((sd*HALF,0,0))
        up,lo,kn,an=leg(hj,Vector((x,-(f-root),z)),yaw,t,s,pl)
        D[n+'UpperLeg']=up; D[n+'LowerLeg']=lo; D[n+'Foot']=Rz(yaw)@Rx(-p); D[n+'Toes']=Rz(yaw)@Rx(-toe)
    return D,P
