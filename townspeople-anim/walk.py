# The walk loop: 40 frames at 30 fps = two strides = four different steps, at the game's 2.55 m/s.
# Every curve is a smooth spline through hand-placed poses. Planted feet are solved from the ground up, so they cannot slide.
import bpy, math
from mathutils import Vector, Matrix, Quaternion
from rig import *
from motion import *
from motion import spline as _spline
TITLE='walk'
FPS=30; N=40; SPEED=2.55; V=SPEED/FPS
C=[(0.0,'L'),(10.4,'R'),(19.8,'L'),(30.3,'R')]     # heel strikes: right step comes a touch late
SIDE={'L':1,'R':-1}; NAME={'L':'Left','R':'Right'}
STANCE=10.7
AHEAD=[.412,.398,.416,.404]        # how far in front of the hips each foot is put down
LIFT=[.066,.076,.070,.082]         # extra height of the swing that ends in each strike
TOEOUT={'L':8,'R':12}; TRACK={'L':.106,'R':.112}
STRIKE=[25,21,26,22]; PUSH=[-50,-54,-52,-55]
spline=lambda keys:_spline(keys,N)
steps=lambda *rows:spline([(C[k][0]+dt,vals[k]) for dt,vals in rows for k in range(4)])
# ---- body curves. Each row: frames after the heel strike, value for the four steps (L R L R)
hip_z   =steps((0,[.728,.731,.725,.733]),(2.1,[.692,.703,.688,.706]),(5.0,[.758,.750,.762,.753]),(6.8,[.783,.770,.789,.774]))
hip_x   =steps((4.2,[.044,-.034,.040,-.038]))
hip_f   =steps((1.5,[-.008,-.006,-.009,-.007]),(6.5,[.008,.006,.009,.007]))
hip_yaw =steps((.4,[-11,9,-10,10]))
hip_roll=steps((2.9,[-7,5,-6.4,5.8]))
hip_tip =steps((2.2,[3.5,2.6,3.9,2.8]),(7.2,[5.5,4.6,6,4.8]))
ch_yaw  =steps((1.3,[15,-12,14,-13]))
ch_roll =steps((3.8,[5.0,-3.6,4.4,-4.2]))
ch_tip  =steps((3.2,[4.2,2.8,4.8,3.2]),(8.0,[-9,-7.4,-10,-7.8]))          # chest proudly out
LAG=2.5                                                                     # head is this many frames late
shrug   =steps((1.4,[9,7,10,7.5]),(5.2,[1.5,1,1,1.5]))
def arm_curves(s):
    # swings against the leg on the same side; right arm swings less and a bit earlier
    fw=[1,3] if s=='L' else [0,2]; bk=[0,2] if s=='L' else [1,3]
    A={'L':((31,34),(-37,-33),1.3),'R':((24,28),(-30,-33),.8)}[s]
    sw=spline([(C[k][0]+A[2],A[0][i]) for i,k in enumerate(fw)]+[(C[k][0]+A[2],A[1][i]) for i,k in enumerate(bk)])
    E={'L':((46,41),(9,11)),'R':((37,42),(12,9))}[s]
    el=spline([(C[k][0]+A[2]+1.9,E[0][i]) for i,k in enumerate(fw)]+[(C[k][0]+A[2]+1.6,E[1][i]) for i,k in enumerate(bk)])
    return sw,el
ARMS={s:arm_curves(s) for s in 'LR'}
OUT={'L':steps((2.6,[21,23.5,21,24])),'R':steps((2.6,[21.5,19,21,19]))}
# ---- feet, in ground coordinates (f = forward distance)
def plant(j):  k=j%4; return C[k][0]+N*(j//4)
def ground(j): k=j%4; return plant(j)*V+AHEAD[k]
def stance_pitch(k,s): return seg([(0,STRIKE[k],-15),(1.9,0,0),(5.3,0,0),(8.0,PUSH[k]*.42,-11),(STANCE,PUSH[k],-12)],s)
def ankle(j,s):             # ankle while planted: rolls over the heel, then over the toe joint
    p=stance_pitch(j%4,s); a=R(p)
    if p>=0: of=HEELP+(-HEELP)*math.cos(a)-ANK*math.sin(a); z=-HEELP*math.sin(a)+ANK*math.cos(a)
    else:
        rf,rz=-BALL,ANK-BALLZ; of=BALL+rf*math.cos(a)-rz*math.sin(a); z=BALLZ+rf*math.sin(a)+rz*math.cos(a)
    return of,z,p
def foot(s,t):
    J=[j for j in range(-6,9) if C[j%4][1]==s and plant(j)<=t+1e-9][-1]; k=J%4; q=t-plant(J)
    sd=SIDE[s]; yaw=sd*TOEOUT[s]; x=sd*TRACK[s]
    if q<=STANCE:
        of,z,p=ankle(J,q); f=ground(J)+of*math.cos(R(yaw)); x+=of*math.sin(R(yaw))
        toe=p+seg([(0,9,0),(1.1,7,-3),(2.6,0,0)],q) if p>0 else seg([(0,9,0),(1.1,7,-3),(2.6,0,0)],q)
        return f,x,z,p,toe,yaw,True
    n=J+2; kn=n%4; T=plant(n)-plant(J)-STANCE; u=(q-STANCE)/T
    a0=ankle(J,STANCE); a1=ankle(J,STANCE-.05); b=ankle(n,0); c=math.cos(R(yaw)); w=math.sin(R(yaw))
    vf=(a0[0]-a1[0])/.05; vz=(a0[1]-a1[1])/.05
    f=herm(ground(J)+a0[0]*c,ground(n)+b[0]*c,vf*c+.03,.055,u,T)
    z=herm(a0[1],b[1],vz,-.022,u,T)+LIFT[kn]*u*u*(1-u)**3/.03456+.022*u*u*(1-u)**5/.01518
    x=herm(x+a0[0]*w,x+b[0]*w,0,0,u,T)+sd*.040*math.sin(math.pi*u)**2
    p=seg([(0,PUSH[k],-13),(1.4,PUSH[k]-8,2),(T*.72,STRIKE[kn]-3,8),(T,STRIKE[kn],-2)],q-STANCE)
    toe=p+seg([(0,-PUSH[k],13),(1.2,-PUSH[k]+7,-4),(3.2,20,-15),(5.0,-10,0),(T,9,2)],q-STANCE)
    return f,x,z,p,toe,yaw+sd*4*math.sin(math.pi*u)**2,False
def pose(t):
    """World rotation (from rest) of every bone, plus joint positions, with the character walking on the spot."""
    D={};P={}; root=t*V
    D['Hips']=Rz(hip_yaw(t))@Ry(hip_roll(t))@Rx(hip_tip(t)); P['Hips']=Vector((hip_x(t),-hip_f(t),hip_z(t)))
    ch=lambda q:Rz(ch_yaw(q))@Ry(ch_roll(q))@Rx(ch_tip(q))
    D['Chest']=ch(t); D['Spine']=D['Hips'].to_quaternion().slerp(ch(t+.7).to_quaternion(),.45).to_matrix()
    # head: level and calm, taking on a third of the body's movement 2.5 frames late, with a soft nod after each landing
    q=t-LAG; nod=(hip_z(q)-.718)*-70
    D['Head']=Rz(.32*ch_yaw(q))@Ry(.45*ch_roll(q)+.35*hip_roll(q))@Rx(-3.5+nod)
    D['Neck']=D['Chest'].to_quaternion().slerp(D['Head'].to_quaternion(),.45).to_matrix()
    for s in 'LR':
        n=NAME[s]; sd=SIDE[s]; sw,el=ARMS[s]
        D[n+'Shoulder']=D['Chest']@Ry(-sd*shrug(t-.5))@Rz(-sd*.10*sw(t))
        rest=Ry(-sd*ARM).transposed(); carry=lambda q:Rz(.45*ch_yaw(q))
        a=lambda q:sw(q); b=lambda q:sw(q)+el(q)
        o=OUT[s](t)
        lim=lambda v,m:m*math.tanh(v/m)
        D[n+'UpperArm']=carry(t)@Ry(-sd*o)@Rx(-a(t))@rest
        turn=lambda q:Rz(-sd*(4+.55*el(q)))              # forearm folds slightly across the body
        D[n+'LowerArm']=carry(t-.7)@Ry(-sd*(o*.72+.5*(OUT[s](t-1.5)-20)))@turn(t)@Rx(-b(t))@rest
        drag=lim(b(t-2.3)-b(t),34); drag2=lim(b(t-4.2)-b(t),52)
        side=lim((OUT[s](t-2.5)-OUT[s](t))*2,8)
        D[n+'Hand']=D[n+'LowerArm']@rest.transposed()@Ry(-sd*(side-3))@Rx(-(drag+5))@rest
        D[n+'Fingers']=D[n+'LowerArm']@rest.transposed()@Ry(-sd*(side*1.4-9))@Rx(-(drag2+8))@rest
        f,x,z,p,toe,yaw,pl=foot(s,t)
        hj=P['Hips']+D['Hips']@Vector((sd*HALF,0,0))
        up,lo,kn,an=leg(hj,Vector((x,-(f-root),z)),yaw,t,s,pl)
        D[n+'UpperLeg']=up; D[n+'LowerLeg']=lo; D[n+'Foot']=Rz(yaw)@Rx(-p); D[n+'Toes']=Rz(yaw)@Rx(-toe)
    return D,P
