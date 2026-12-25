# Idle, start, stop, turns, look around and caught reaction. All share one standing pose and join the approved walk exactly.
# Tracks hold offsets from the standing pose as (frame, value). Angles in degrees, distances in metres, + yaw = to his left.
import math
from mathutils import Vector, Matrix
from rig import *
from motion import *
from motion import spline as _spline
import walk as W
FPS=30; SIDE=W.SIDE; NAME=W.NAME
FEET={'L':(.02,.106,8),'R':(-.03,-.112,-12)}           # forward, sideways, toe-out: same track as the walk
BASE=dict(hx=-.014,hf=0,hz=.782,hy=0,hr=2,ht=4, cy=0,cr=-1.6,ct=-5, ny=0,nr=0,nt=-2.5, shL=4,shR=4, prL=0,prR=0,
 swL=0,elL=15,outL=22,foL=15,inL=6,hdL=6,hsL=0,fgL=12, swR=3,elR=20,outR=21,foR=14,inR=8,hdR=8,hsR=0,fgR=15)
def smooth(a,b,t): u=max(0,min(1,(t-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
def track(keys):                                        # one-shot smooth curve, resting at both ends
    T=[k[0] for k in keys]; Y=[k[1] for k in keys]; n=len(T); S=[0]*n
    for i in range(1,n-1):
        h0=T[i]-T[i-1];h1=T[i+1]-T[i];S[i]=((Y[i]-Y[i-1])/h0*h1+(Y[i+1]-Y[i])/h1*h0)/(h0+h1)
    return lambda t:seg(list(zip(T,Y,S)),t)
lim=lambda v,m:m*math.tanh(v/m)
def body(g,t):
    """Upper body from the tracks. Head, hands and fingers pick up their drag here, so every clip shares it."""
    D={};P={'Hips':Vector((g('hx',t),-g('hf',t),g('hz',t)))}
    D['Hips']=Rz(g('hy',t))@Ry(g('hr',t))@Rx(g('ht',t)); ch=lambda q:Rz(g('cy',q))@Ry(g('cr',q))@Rx(g('ct',q))
    D['Chest']=ch(t); D['Spine']=D['Hips'].to_quaternion().slerp(ch(t+.5).to_quaternion(),.45).to_matrix()
    D['Head']=Rz(g('ny',t))@Ry(g('nr',t)+.35*g('cr',t-2.5))@Rx(g('nt',t))
    D['Neck']=D['Chest'].to_quaternion().slerp(D['Head'].to_quaternion(),.45).to_matrix()
    for s in 'LR':
        n=NAME[s]; sd=SIDE[s]; rest=Ry(-sd*ARM).transposed(); b=lambda q:g('sw'+s,q)+g('el'+s,q); fo=lambda q:g('fo'+s,q)
        D[n+'Shoulder']=D['Chest']@Ry(-sd*g('sh'+s,t))@Rz(-sd*.1*g('sw'+s,t))
        D[n+'UpperArm']=Rz(.5*g('cy',t-1))@Ry(-sd*g('out'+s,t))@Rx(-g('sw'+s,t))@rest
        low=Rz(.5*g('cy',t-1.8))@Ry(-sd*fo(t))@Rz(-sd*g('in'+s,t))@Rx(-b(t)); D[n+'LowerArm']=low@rest
        cy=lambda k:(g('cy',t-k)-g('cy',t))*.35
        for bone,k,m,hd in((n+'Hand',2.3,40,g('hd'+s,t)),(n+'Fingers',4.0,56,g('fg'+s,t))):
            D[bone]=low@Ry(-sd*(lim((fo(t-k)-fo(t))*1.3+sd*cy(k),m*.7)+g('hs'+s,t)))@Rx(-(lim(b(t-k)-b(t),m)+hd))@rest
    return D,P
def rollfoot(p):            # ankle offset when the shoe is tipped over its heel (+) or its toe joint (-)
    a=R(p)
    if p>=0: return HEELP-HEELP*math.cos(a)-ANK*math.sin(a),-HEELP*math.sin(a)+ANK*math.cos(a)
    rf,rz=-BALL,ANK-BALLZ; return BALL+rf*math.cos(a)-rz*math.sin(a),BALLZ+rf*math.sin(a)+rz*math.cos(a)
def place(f,x,yaw,p,h=0): of,z=rollfoot(p); return f+of*math.cos(R(yaw)),x+of*math.sin(R(yaw)),z+h
def legs(D,P,feet,t,w=1):
    # ease the hips down before a leg runs out of length, so knees never snap straight
    drop=0
    for s in 'LR':
        f,x,z,*_=feet(s,t); o=D['Hips']@Vector((SIDE[s]*HALF,0,0)); h=P['Hips']+o
        top=z+math.sqrt(max(1e-6,.6935**2-(h.x-x)**2-(h.y+f)**2)); q=(h.z-top)/.006; drop+=math.exp(min(q,60))
    P={'Hips':P['Hips']-Vector((0,0,.006*math.log1p(drop)*w))}
    for s in 'LR':
        f,x,z,p,toe,yaw,pl=feet(s,t); n=NAME[s]; hj=P['Hips']+D['Hips']@Vector((SIDE[s]*HALF,0,0))
        up,lo,_,_=leg(hj,Vector((x,-f,z)),yaw,t,s,pl)
        D[n+'UpperLeg']=up;D[n+'LowerLeg']=lo;D[n+'Foot']=Rz(yaw)@Rx(-p);D[n+'Toes']=Rz(yaw)@Rx(-toe)
    return D,P
def mix(A,B,w):
    if w<=0:return A
    if w>=1:return B
    return {k:A[0][k].to_quaternion().slerp(B[0][k].to_quaternion(),w).to_matrix() for k in A[0] if k in B[0]},{'Hips':A[1]['Hips'].lerp(B[1]['Hips'],w)}
def turned(f,x,yaw,a): c=math.cos(R(a));s=math.sin(R(a)); return f*c-(-x*s) if 0 else f*c-x*s,x*c+f*s,yaw+a   # + a turns to his left
class Clip:
    """tracks: offsets. steps: {'L':[(lift, land, (f,x,yaw), height, peel, heel first)]} in ground coordinates."""
    LOOP=False; C=[]; STANCE=0; V=0; FPS=30; NAME=NAME; edge=(3,5)
    def __init__(s,title,N,tracks={},steps={},root=lambda t:(0,0,0),loop=False,shake=None,end=None):
        s.TITLE=title;s.N=N;s.LOOP=loop;s.rootf=root;s.steps=steps;s.shake=shake;s.end=end
        s.tr={k:(v if callable(v) else (_spline(v,N) if loop else track(v))) for k,v in tracks.items()}
        s.KEYS=sorted({x for S in steps.values() for q in S for x in q[:2]})
    def g(s,k,t):
        v=BASE[k]+(s.tr[k](t) if k in s.tr else 0)
        return v+(s.shake(k,t) if s.shake else 0)
    def root(s,t): return s.rootf(t)
    def hip_z(s,t): return s.pose(t)[1]['Hips'].z
    def ground(s,side,t):   # f,x,z,pitch,toe,yaw,planted on the ground
        cur=FEET[side]; pr=s.g('pr'+side,t); 
        for a,b,new,H,peel,heel in s.steps.get(side,[]):
            pre=3.0
            if t<a-pre: break
            if t<a:
                p=peel*smooth(a-pre,a+.8,t)/smooth(a-pre,a+.8,a); f,x,z=place(*cur,p); return f,x,z,p,0,cur[2],True
            if t<b:
                u=(t-a)/(b-a); e=smooth(0,1,u); c=[p+(q-p)*e for p,q in zip(cur,new)]
                p=seg([(0,peel,peel*.8),(.3,peel*1.15,0),(.8,heel,0),(1,heel,0)],u); f,x,z=place(*c,p,H*u*u*(1-u)**3/.03456+.018*u*u*(1-u)**6/.01112)
                return f,x,z,p,p+(-peel*1.15*(1-smooth(.22,.62,u))*(1 if u>.12 else 1/1.15+.15/1.15*smooth(0,.12,u)) if peel<0 else 0)+heel*.5*smooth(.6,1,u),c[2],False
            cur=new
            if t<b+2: p=heel*(1-smooth(-2,2,t-b-0)) if 0 else heel*(1-(t-b)/2)**2; f,x,z=place(*cur,p); return f,x,z,p,p*1.5,cur[2],True
        f,x,z=place(*cur,pr); return f,x,z,pr,max(0,pr),cur[2],True
    def foot(s,side,t):      # same, seen from the moving, turning body
        f,x,z,p,toe,yaw,pl=s.ground(side,t); F,X,Y=s.root(t); f,x,yaw=turned(f-F,x-X,yaw,-Y); return f,x,z,p,toe,yaw,pl
    def upper(s,t): return body(s.g,t)
    def pose(s,t):
        B=s.upper(t)
        if not s.LOOP and s is not None:     # meet the idle pose exactly at the ends
            I=IDLE.upper(0); a=smooth(0,s.edge[0],t); B=mix(I,B,a)
            if s.end is None: B=mix(B,I,smooth(s.N-s.edge[1],s.N,t))
        return legs(B[0],B[1],s.foot,t)
# ---------------------------------------------------------------- idle: breathing, a change of leg, a casual rock onto the toes
IDLE=Clip('idle',120,loop=True,tracks=dict(
 hx=[(0,0),(24,0.0028),(37,0.056),(52,0.0644),(70,0.0588),(83,-0.0084),(100,0.0028)], hz=[(0,0),(15,.004),(29,-.024),(40,.003),(64,.001),(77,-.024),(88,.004),(94,-.026),(100.5,.042),(105,.044),(111,-.024),(116,.004)],
 hr=[(0,0),(26,0.725),(39,-7.83),(54,-8.7),(72,-7.83),(86,1.16),(102,0)], hy=[(0,0),(40,6),(70,4.5),(88,-1.5),(106,0)], ht=[(0,0),(50,1),(93,3),(101,-1),(112,2)], hf=[(0,0),(60,.002),(93,-.008),(101,.034),(106,.032),(113,-.004)],
 cy=[(0,0),(42,-5.6),(72,-3.5),(90,2.1),(108,0)], cr=[(0,0),(28,-0.9),(41,6.9),(56,6),(74,6.6),(89,-1.5),(104,0)], ct=[(0,0),(15,-4.2),(31,0.84),(48,0),(63,-4.76),(80,1.12),(94,2.8),(102,-5.6),(113,1.96)],
 ny=[(0,0),(26,3),(43,-19.5),(60,-16.5),(68,12),(84,16.5),(97,3),(110,-1.5)], nr=[(0,0),(44,-4.5),(62,-3),(74,4.5),(90,1.5),(106,0)], nt=[(0,0),(17,-1.8),(33,1.6),(48,0),(65,-2),(82,1),(96,3.4),(104,-4),(114,2.4)],
 shL=[(0,0),(17,4.2),(33,0),(65,4.76),(82,0),(97,1.4),(104,8.4),(114,0)], shR=[(0,0),(18,3.64),(34,0),(66,4.2),(83,0),(98,1.4),(105,7),(115,0)],
 swL=[(0,0),(34,-4.5),(46,6),(66,1.5),(88,-4.5),(98,9),(106,-13.5),(114,6)], swR=[(0,0),(35,3),(47,-4.5),(68,0),(89,4.5),(99,7.5),(107,-10.5),(115,4.5)],
 elL=[(0,0),(20,2.6),(50,6.5),(66,3.9),(98,3.9),(107,13),(115,1.3)], elR=[(0,0),(20,3.9),(38,0),(50,5.2),(70,0),(99,2.6),(108,10.4),(115,1.3)],
 outL=[(0,0),(17,1.6),(40,4),(66,3),(86,0),(105,4),(114,0)], outR=[(0,0),(17,1.4),(40,1),(66,2),(86,0),(105,5),(114,0)], foL=[(0,0),(19,1.4),(43,3),(68,2),(88,0),(107,4),(115,0)], foR=[(0,0),(19,1.2),(68,2),(88,0),(107,5),(115,0)],
 fgL=[(0,0),(46,0),(50,16),(54,-6),(58,14),(62,-4),(68,2)], hdL=[(0,0),(46,0),(51,6),(56,-3),(61,4),(68,0)], fgR=[(0,0),(72,0),(77,14),(82,-4),(90,0)],
 prL=[(0,0),(90,0),(94,0),(100.5,-29),(105,-27),(110,0),(114,0)], prR=[(0,0),(90,0),(95,0),(101.5,-25),(105,-24),(109.4,0),(114,0)]))
_lazy=lambda t:-13*smooth(30,42,t%120)*(1-smooth(70,80,t%120))
_pr={k:IDLE.tr[k] for k in('prL','prR')}
for k in _pr: IDLE.tr[k]=lambda t,f=_pr[k],k=k:min(0,f(t))*smooth(93,96,t%120)+(_lazy(t) if k=='prR' else 0)
# ---------------------------------------------------------------- look around: a little too thorough
_ny=track([(0,0),(5,-7),(14,50),(19,57),(33,54),(37,60),(46,-48),(51,-58),(66,-54),(70,-57),(79,7),(85,-2),(92,0)])
LOOK=Clip('look_around',96,tracks=dict(ny=_ny, cy=lambda t:.36*_ny(t-3), hy=lambda t:.13*_ny(t-5),
 nt=[(0,0),(9,8),(18,-1),(26,3),(33,1),(41,11),(50,-2),(58,3),(67,0),(74,8),(82,-6),(92,0)], nr=[(0,0),(10,-5.6),(19,7),(33,8.4),(42,4.2),(51,-9.8),(67,-8.4),(76,2.8),(90,0)],
 hx=[(0,0),(7,-0.0102),(19,0.0578),(34,0.0612),(47,-0.017),(56,-0.0272),(68,-0.0238),(80,0.0102),(92,0)], hr=[(0,0),(8,1.6),(20,-7.36),(35,-8),(50,2.24),(68,2.88),(82,-1.6),(92,0)], hf=[(0,0),(20,0.0252),(34,0.0288),(52,0.0216),(68,0.0216),(82,-0.0144),(92,0)],
 hz=[(0,0),(8,-0.0306),(18,-0.0068),(28,-0.017),(41,-0.0544),(51,-0.0238),(66,-0.0306),(73,-0.0442),(82,0.0119),(92,0)], ct=[(0,0),(9,4.35),(20,13.05),(34,14.5),(42,7.25),(53,15.95),(67,15.95),(74,8.7),(83,-7.25),(92,0)], cr=[(0,0),(20,5.1),(34,5.78),(52,-5.1),(68,-5.1),(82,1.7),(92,0)],
 shL=[(0,0),(18,5),(34,6),(48,12),(68,13),(76,14),(84,-3),(92,0)], shR=[(0,0),(19,5),(34,6),(49,12),(68,13),(77,13),(85,-3),(92,0)],
 swL=[(0,0),(9,3),(20,-10),(35,-8),(52,12),(68,9),(82,-5),(91,0)], swR=[(0,0),(9,-4),(20,10),(35,8),(52,-10),(68,-8),(82,4),(91,0)], elL=[(0,0),(22,8),(36,6),(54,16),(68,14),(83,-2),(91,0)], elR=[(0,0),(22,14),(36,12),(54,8),(68,8),(83,-2),(91,0)],
 outL=[(0,0),(20,4),(52,6),(68,6),(84,2),(91,0)], outR=[(0,0),(20,4),(52,7),(68,7),(84,2),(91,0)], foL=[(0,0),(22,6),(54,8),(70,7),(86,1),(91,0)], foR=[(0,0),(22,5),(54,9),(70,8),(86,1),(91,0)],
 prL=lambda t:-20*smooth(44,51,t)*(1-smooth(70,77,t)), prR=lambda t:-24*smooth(9,17,t)*(1-smooth(35,41,t)), fgL=[(0,0),(56,0),(60,16),(64,-2),(68,14),(74,0)],fgR=[(0,0),(24,0),(28,14),(32,0),(40,0)]))
# ---------------------------------------------------------------- turns: eyes first, then chest, then three small busy steps
def turn(title,N,a,rk,head,chest,steps,extra):
    rt=track(rk); hw=track(head); cw=track(chest)
    return Clip(title,N,root=lambda t:(0,0,rt(t)),tracks=dict(ny=lambda t:hw(t)-rt(t),cy=lambda t:cw(t)-rt(t),**extra),steps=steps)
F=FEET
TURNL=turn('turn_left',26,90,[(0,0),(3,0),(9,44),(15,82),(20,90)],[(0,0),(2.4,-5),(9,82),(13,97),(19,90)],[(0,0),(3.2,-6),(10,64),(15,96),(21,89),(24,90)],
 {'L':[(3.6,8.6,(-.150,.085,80),.055,-24,8),(16.2,20.4,turned(*F['L'],90),.034,-18,5)],'R':[(9.2,15.2,turned(*F['R'],90),.075,-32,10)]},
 dict(hz=[(0,0),(3.4,-.030),(6,.004),(9.4,-.032),(12.4,.006),(16,-.028),(19,.003),(22,-.006),(24,0)],hx=[(0,0),(4,-.034),(8,.004),(11.6,.050),(15,.010),(18,-.022),(22,.002),(24,0)],hr=[(0,0),(6,4),(12,-6),(17,3),(22,0)],hf=[(0,0),(9,-.045),(14,-.010),(20,0)],
  nt=[(0,0),(5,7),(10,-1),(14,4),(20,-2),(24,0)],nr=[(0,0),(6,6),(12,-3),(19,0)],cr=[(0,0),(6,-5),(12,5),(17,-3),(22,0)],ct=[(0,0),(4,5),(9,-3),(13,3),(20,-4),(24,0)],
  swL=[(0,0),(4,9),(10,-22),(15,-10),(19,7),(24,0)],swR=[(0,0),(4,-8),(10,26),(15,18),(20,-6),(24,0)],elL=[(0,0),(6,10),(12,18),(18,8),(24,0)],elR=[(0,0),(5,2),(11,22),(17,14),(23,0)],
  outL=[(0,0),(9,14),(14,12),(20,2),(24,0)],outR=[(0,0),(9,10),(14,14),(20,3),(24,0)],foL=[(0,0),(11,15),(16,10),(22,0)],foR=[(0,0),(11,10),(16,14),(22,0)],shL=[(0,0),(5,8),(12,4),(17,7),(23,0)],shR=[(0,0),(5,7),(12,5),(17,6),(23,0)]))
TURNR=turn('turn_right',28,-90,[(0,0),(4,0),(10,-38),(17,-84),(22,-90)],[(0,0),(3,6),(8,-60),(13,-96),(18,-99),(23,-90)],[(0,0),(4,8),(11,-58),(17,-95),(23,-88),(26,-90)],
 {'R':[(4.4,9.8,(-.165,-.080,-74),.070,-28,10),(17.6,22.0,turned(*F['R'],-90),.030,-15,4)],'L':[(10.4,16.8,turned(*F['L'],-90),.060,-28,7)]},
 dict(hz=[(0,0),(4,-.036),(7,.006),(10.6,-.028),(14,.004),(17.6,-.034),(21,.004),(24,-.007),(26,0)],hx=[(0,0),(5,.050),(9,.006),(13,-.030),(17,0),(20,.030),(24,0)],hr=[(0,0),(7,-6),(13.5,4),(18.5,-4),(24,0)],hf=[(0,0),(10,-.050),(16,-.008),(22,0)],
  nt=[(0,0),(5,4),(9,9),(14,-3),(20,2),(26,0)],nr=[(0,0),(8,-7),(14,3),(22,0)],cr=[(0,0),(7,5),(13,-4),(19,3),(24,0)],ct=[(0,0),(4,6),(10,-2),(15,2),(22,-5),(26,0)],
  swL=[(0,0),(5,-9),(11,22),(17,15),(22,-5),(26,0)],swR=[(0,0),(5,10),(11,-24),(17,-9),(22,8),(26,0)],elL=[(0,0),(6,3),(12,24),(18,12),(25,0)],elR=[(0,0),(6,8),(13,14),(19,9),(25,0)],
  outL=[(0,0),(10,9),(16,12),(22,2),(26,0)],outR=[(0,0),(10,16),(16,11),(22,3),(26,0)],foL=[(0,0),(12,9),(18,12),(24,0)],foR=[(0,0),(12,17),(18,9),(24,0)],shL=[(0,0),(6,8),(13,4),(19,6),(25,0)],shR=[(0,0),(6,9),(13,5),(19,5),(25,0)]))
# ---------------------------------------------------------------- start: a lean, a push, and the left heel lands on frame 0 of the walk
walkup=lambda t:(lambda A:({k:v for k,v in A[0].items() if 'Leg' not in k and 'Foot' not in k and 'Toes' not in k},A[1]))(W.pose(t))
class Start(Clip):
    T=17; V=W.V
    def root(s,t):
        return (herm(0,s.S,0,W.V,(t-4)/(s.T-4),s.T-4) if 4<t<s.T else (0 if t<=4 else s.S+(t-s.T)*W.V)),0,0
    def ground(s,side,t):
        if t>=s.T: f,x,z,p,toe,yaw,pl=W.foot(side,t-s.T); return f+s.S,x,z,p,toe,yaw,pl
        c=FEET[side]
        if side=='R':        # stays put and rolls up onto the toe exactly as the walk does
            p=W.stance_pitch(3,t-s.T+N0-30.3); p=min(0,p) if t>5 else 0; f,x,z=place(*c,p); return f,x,z,p,0,c[2],True
        lift=6.0; peel=-34; pf=lambda q:peel*smooth(2.6,6.8,q)/smooth(2.6,6.8,lift)
        if t<=lift: p=pf(t); f,x,z=place(*c,p); return f,x,z,p,0,c[2],True
        A=place(*c,pf(lift)); B0=place(*c,pf(lift-.05)); b=W.foot('L',0); T=s.T-lift; q=t-lift; u=q/T; v=[(i-j)/.05 for i,j in zip(A,B0)]
        f=herm(A[0],b[0]+s.S,v[0]+.02,.055,u,T); x=herm(A[1],b[1],0,0,u,T)+.03*math.sin(math.pi*u)**2; z=herm(A[2],b[2],v[2],-.022,u,T)+.085*u*u*(1-u)**3/.03456+.012*u*u*(1-u)**6/.01112
        dp=(pf(lift)-pf(lift-.05))/.05; p=seg([(0,peel,dp),(1.6,peel-9,0),(T*.72,20,8),(T,W.STRIKE[0],-2)],q)
        return f,x,z,p,p+seg([(0,-peel,-dp),(1.4,42,-2),(3.6,14,-12),(6.4,-8,0),(T,9,2)],q),c[2]+4*math.sin(math.pi*u)**2,False
    def pose(s,t):
        B=mix(IDLE.upper(0),s.upper(t),smooth(0,3,t)); A=walkup(t-s.T); B=mix(B,A,smooth(3.5,s.T,t)); return legs(B[0],B[1],s.foot,t,1-smooth(9,s.T,t))
N0=W.N
START=Start('start',17,tracks=dict(hf=[(0,0),(4,-.022),(9,.030),(17,.01)],hx=[(0,0),(4.5,-.040),(9,-.036),(14,.0),(17,0)],hz=[(0,0),(4,-.030),(8,-.012),(12,.010),(17,-.03)],hr=[(0,0),(7,5),(12,3),(17,0)],ht=[(0,0),(4,-2),(9,7),(17,3)],
 ct=[(0,0),(4,-6),(9,11),(14,3),(17,0)],nt=[(0,0),(5,4),(10,-3),(13,5),(17,0)],cr=[(0,0),(6,-4),(12,0),(17,0)],cy=[(0,0),(5,-5),(12,10),(17,10)],ny=[(0,0),(8,-2),(15,2),(17,2)],shL=[(0,0),(5,8),(11,2),(17,3)],shR=[(0,0),(5,8),(11,2),(17,3)],
 swL=[(0,0),(4,-7),(9,8),(17,-20)],swR=[(0,0),(4,6),(9,-12),(17,20)],elL=[(0,0),(5,9),(10,16),(17,0)],elR=[(0,0),(5,5),(10,12),(17,14)],outL=[(0,0),(7,6),(17,0)],outR=[(0,0),(7,5),(17,0)],foL=[(0,0),(8,6),(17,0)],foR=[(0,0),(8,5),(17,0)]))
START.S=FEET['R'][0]-(W.ground(3)-40*W.V); START.KEYS=[4.0,6.0]
# ---------------------------------------------------------------- stop: brakes on the left heel, the body forgets to, then recovers
class Stop(Clip):
    TR=13.4; V=W.V
    def root(s,t): return (t*W.V if t<0 else herm(0,s.S,W.V,0,t/s.TR,s.TR) if t<s.TR else s.S),0,0
    def ground(s,side,t):
        if side=='L':
            if t<5: return W.foot('L',t)
            c=(W.AHEAD[0],FEET['L'][1],FEET['L'][2]); p=s.tip(t,0); f,x,z=place(*c,p); return f,x,z,p,0,c[2],True
        off=30.3+W.STANCE-40; c=(s.S+FEET['R'][0],*FEET['R'][1:]); land=12.6
        if t<off: return W.foot('R',t)
        if t>=land: p=7*(1-min(1,(t-land)/1.8))**2+s.tip(t,1); f,x,z=place(*c,p); return f,x,z,p,max(0,p*1.5),c[2],True
        a=W.foot('R',off-1e-3); a1=W.foot('R',off-.051); b=place(*c,7); T=land-off; q=t-off; u=q/T; v=[(i-j)/.05 for i,j in zip(a[:4],a1[:4])]
        f=herm(a[0],b[0],v[0]+.01,.01,u,T); x=herm(a[1],b[1],v[1],0,u,T)-.03*math.sin(math.pi*u)**2; z=herm(a[2],b[2],v[2],-.018,u,T)+.050*u*u*(1-u)**3/.03456
        p=seg([(0,a[3],v[3]),(1.4,a[3]-8,2),(T*.75,6,6),(T,7,0)],q)
        return f,x,z,p,p+seg([(0,-a[3],11),(1.4,-a[3]+6,-5),(4,16,-13),(T*.8,-4,0),(T,3.5,0)],q),a[5]-4*math.sin(math.pi*u)**2,False
    def tip(s,t,k): return -31*smooth(12.5+k*1.9,16+k*.9,t)*(1-smooth(17,22.4-k*.5,t))*(1-.25*k)
    def pose(s,t):
        B=mix(s.upper(t),IDLE.upper(0),smooth(s.N-6,s.N,t)); B=mix(walkup(t),B,smooth(0,11,t)); return legs(B[0],B[1],s.foot,t,smooth(0,8,t))
STOP=Stop('stop',36,tracks=dict(hf=[(0,-.02),(6,-.035),(12,.014),(16.5,.078),(22,-.020),(28,.006),(33,0)],hz=[(0,-.06),(3,-.085),(8,-.022),(12.8,-.012),(16.4,.040),(21.8,-.048),(27,.004),(33,0)],hx=[(0,.014),(5,.040),(10,.030),(15,.010),(22,-.004),(30,0)],
 hr=[(0,0),(5,-6),(12,-1),(20,1),(30,0)],ht=[(0,0),(4,-4),(10,-1),(16.5,8),(22,-4),(28,1),(33,0)],ct=[(0,0),(3.5,-7),(9,-3),(17,19),(23,-9),(29,2.5),(34,0)],nt=[(0,0),(4,6),(9,3),(14,-9),(19,12),(25,-6),(31,1),(34,0)],
 cy=[(0,14),(6,2),(12,-6),(19,2),(27,0)],ny=[(0,0),(10,3),(17,-3),(26,1),(32,0)],cr=[(0,0),(6,3),(12,0),(20,-1),(30,0)],nr=[(0,0),(8,-3),(18,2),(28,0)],
 shL=[(0,0),(5,6),(16,16),(22,3),(28,-1),(33,0)],shR=[(0,0),(5,6),(16,15),(22,3),(28,-1),(33,0)],
 swL=[(0,-20),(8,22),(14,6),(18,-38),(24,16),(29,-4),(34,0)],swR=[(0,20),(8,-16),(13,-6),(18.6,-32),(25,12),(30,-3),(34,0)],elL=[(0,0),(8,16),(17,10),(24,20),(30,3),(34,0)],elR=[(0,10),(8,2),(18,8),(25,16),(31,2),(34,0)],
 outL=[(0,0),(8,2),(16.5,40),(23,10),(29,2),(34,0)],outR=[(0,0),(8,2),(17,34),(24,9),(30,2),(34,0)],foL=[(0,0),(8,2),(18,42),(24,10),(30,2),(34,0)],foR=[(0,0),(8,2),(18.6,35),(25,8),(31,2),(34,0)],hdL=[(0,0),(12,0),(18,-20),(24,6),(30,0)],hdR=[(0,0),(12,0),(18,-20),(25,6),(31,0)]))
STOP.S=W.AHEAD[0]-FEET['L'][0]; STOP.KEYS=[round(30.3+W.STANCE-40,3),12.6]
# ---------------------------------------------------------------- caught: a jump out of his skin, then hands up, very sorry
def shiver(k,t):
    e=smooth(14,18,t)*(1-smooth(24,44,t)); w={'elL':3,'elR':-3,'foL':1.8,'foR':2,'nt':1.3,'cr':.8,'shL':1.6,'shR':-1.6}.get(k,0)
    # shallow, nervous breaths: frames 56 to 70 repeat exactly, so the pose can be held for any length of time
    amp,late={'ct':(-2.2,0),'hz':(.005,0),'shL':(4,1),'shR':(3.4,1.5),'nt':(1.8,2.5),'foL':(-3,2),'foR':(-2.4,2.6),'elL':(2.5,2),'elR':(2,2.8)}.get(k,(0,0))
    breath=amp*smooth(32,44,t)*math.sin((t-late)*2*math.pi/14)
    return breath+w*e*math.sin(t*1.45+(0.9 if k.endswith('R') else 0)) if e and w else breath
CAUGHT=Clip('caught',70,end='hold',shake=shiver,tracks=dict(
 hz=[(0,0),(3.4,-.085),(8,.118),(12.8,-.120),(18,-.018),(23,-.034),(34,-.030),(44,-.036),(48,-.026),(50,-.028)],hf=[(0,0),(3.4,-.012),(8,-.030),(13,-.050),(20,-.030),(40,-.022),(50,-.022)],hx=[(0,0),(8,.012),(20,.014),(42,.026),(50,.024)],
 ht=[(0,0),(3.4,8),(8,-6),(13,10),(20,3),(40,5),(50,5)],hr=[(0,0),(20,-2),(42,-4.6),(50,-4.4)],ct=[(0,0),(3.4,12),(8,-14),(13.4,9),(19,-6),(30,-2),(42,7),(48,4),(50,4.6)],cy=[(0,0),(8,6),(20,2),(42,-4),(50,-4)],cr=[(0,0),(20,1),(42,4),(50,4)],
 nt=[(0,0),(3.8,9),(9.4,-15),(15,12),(20,1),(30,3),(43,12),(46.5,6),(48.5,8.5),(50,8)],nr=[(0,0),(20,0),(32,1),(43,-9),(50,-8)],ny=[(0,0),(9,6),(20,0),(43,7),(50,6)],
 shL=[(0,0),(3.4,-3),(8,24),(14,17),(20,22),(34,20),(44,10),(48,16),(50,14)],shR=[(0,0),(3.4,-3),(8.4,22),(14,17),(20,21),(34,20),(45,9),(48,15),(50,13)],
 swL=[(0,0),(3.4,-16),(8,64),(13.6,34),(19,46),(34,44),(45,34),(50,36)],swR=[(0,0),(3.6,-18),(8.6,52),(14.2,28),(20,38),(34,37),(46,26),(50,28)],
 elL=[(0,0),(3.4,10),(8.6,48),(14,104),(20,92),(34,94),(46,103),(48,97),(50,99)],elR=[(0,0),(3.6,8),(9.2,58),(14.8,100),(21,86),(34,89),(47,99),(48.5,92),(50,94)],
 outL=[(0,0),(3.4,-1),(8,58),(13,30),(19,36),(34,33),(46,20),(50,22)],outR=[(0,0),(3.6,-1),(8.6,48),(13.6,28),(20,33),(34,31),(47,19),(50,21)],
 foL=[(0,0),(4,2),(8.8,36),(14,-32),(20,-44),(34,-40),(46,-29),(50,-31)],foR=[(0,0),(4,2),(9.4,28),(14.6,-32),(21,-41),(34,-38),(47,-28),(50,-30)],inL=[(0,0),(14,-6),(50,-6)],inR=[(0,0),(14,-8),(50,-8)],
 hdL=[(0,0),(9,-18),(20,-14),(46,-34),(50,-30)],hdR=[(0,0),(9,-18),(20,-14),(46,-36),(50,-33)],fgL=[(0,0),(9,-26),(20,-30),(34,-28),(46,-50),(50,-46)],fgR=[(0,0),(9,-28),(20,-32),(34,-30),(46,-54),(50,-50)]),
 steps={'L':[(4.6,10.6,(.030,.142,14),  .135,-30,0)],'R':[(4.9,11.1,(-.045,-.150,-20),.160,-34,0)]})
CLIPS={c.TITLE:c for c in(IDLE,LOOK,START,STOP,TURNL,TURNR,CAUGHT)}
# where each clip must meet its neighbours: (own frame, neighbour, neighbour's frame)
JOIN={'idle':[],'look_around':[(0,IDLE,0),(96,IDLE,0)],'turn_left':[(0,IDLE,0),(26,IDLE,0)],'turn_right':[(0,IDLE,0),(28,IDLE,0)],'start':[(0,IDLE,0),(17,W,0)],'stop':[(0,W,0),(36,IDLE,0)],'caught':[(0,IDLE,0)]}
def joins(title):
    c=CLIPS[title]; out=[]
    ang=lambda a,b:math.degrees((a.transposed()@b).to_quaternion().angle)
    fold=lambda x:min(x,360-x)
    for t,n,u in JOIN[title]:
        A,B=c.pose(t),n.pose(u); d=1 if t==0 else -1
        # speed on our side and on the neighbour's, just either side of the seam
        A2,B2=c.pose(t+.05*d),n.pose(u-.05*d)
        out.append((t,n.TITLE,'pose %.2f deg %.2f mm'%(max(fold(ang(A[0][k],B[0][k])) for k in A[0]),(A[1]['Hips']-B[1]['Hips']).length*1000),
          'speed step %.1f deg/frame (%s)'%max((abs(fold(ang(A[0][k],A2[0][k]))-fold(ang(B[0][k],B2[0][k])))/.05,k) for k in A[0])))
    return out
# ---------------------------------------------------------------- everything in one go, as the game would play it
class Demo:
    TITLE='demo'; FPS=30; LOOP=False; C=[]; STANCE=0; V=0; NAME=NAME; KEYS=[]
    SEQ=['idle','look_around','start','walk','stop','turn_left','turn_right','caught']
    def __init__(s):
        s.L=[];t=0;pos=(0,0,0)
        for n in s.SEQ:
            c=W if n=='walk' else CLIPS[n]; s.L.append((t,n,c,pos)); r=(W.N*W.V,0,0) if c is W else c.root(c.N); f,x,y=turned(r[0],r[1],r[2],pos[2]); pos=(pos[0]+f,pos[1]+x,y); t+=c.N
        s.N=t+14
    def at(s,t):
        c=[q for q in s.L if q[0]<=max(0,t)+1e-6][-1]; u=max(0,t)-c[0]; return c[1],c[2],(u if u<=70 else 56+(u-56)%14) if c[1]=='caught' else u,c[3]
    def pose(s,t): _,c,u,_=s.at(t); return c.pose(u)
    def foot(s,k,t): _,c,u,_=s.at(t); r=c.foot(k,u); return (r[0]-u*W.V,*r[1:]) if c is W else r
    def root(s,t):
        _,c,u,p=s.at(t); r=(u*W.V,0,0) if c is W else c.root(u); f,x,y=turned(*r,p[2]); return p[0]+f,p[1]+x,y
    def hip_z(s,t): return s.pose(t)[1]['Hips'].z
DEMO=Demo()
def get(n):
    import importlib
    return CLIPS.get(n) or (DEMO if n=='demo' else importlib.import_module(n))
