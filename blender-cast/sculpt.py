# Sculpting toolkit: blended volumes (SDF -> OpenVDB -> mesh), garments, ribbons, hands, shoes, heads.
# World scale: 1 unit = 100 px of the 2000 px wide reference. Characters face -Y.
import bpy, math
import numpy as np
import openvdb as vdb
from mathutils import Vector, Matrix
A=lambda *p:np.array(p,dtype=np.float32)
def W(px,py,d=0): return A((px-1000)/100,-d,(678-py)/100)
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def unit(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
# ---------- distance functions
def ell(P,c,r):
    q=P-A(*c); r=A(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)
    return k0*(k0-1)/np.maximum(k1,1e-6)
def ball(P,c,r): return np.linalg.norm(P-A(*c),axis=-1)-r
def cone(P,a,b,ra,rb):
    a=A(*a);b=A(*b);ab=b-a;t=np.clip(((P-a)@ab)/max(1e-9,float(ab@ab)),0,1)
    return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def box(P,c,h,r):
    q=np.abs(P-A(*c))-(A(*h)-r)
    return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def spline(pts,n=8,closed=False):
    p=np.array(pts,float)
    p=np.vstack([p[-1:],p,p[:2]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    out=[]
    for i in range(1,len(p)-2):
        for j in range(n):
            t=j/n
            out.append(.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    if not closed: out.append(p[-2])
    return np.array(out)
def tube(P,pts,r,n=5,closed=False,smooth=True):
    r=np.broadcast_to(np.asarray(r,float),(len(pts),)) if np.ndim(r)==0 else np.asarray(r,float)
    q=np.hstack([np.array(pts,float),r[:,None]])
    if smooth and len(q)>2: q=spline(q,n,closed)
    if closed: q=np.vstack([q,q[:1]])
    d=None
    for a,b in zip(q[:-1],q[1:]):
        e=cone(P,a[:3],b[:3],max(a[3],.004),max(b[3],.004)); d=e if d is None else np.minimum(d,e)
    return d
# ---------- scene plumbing
class Ctx: col=None; root=None; name=''
MATS={}
def link(o,parent=None):
    Ctx.col.objects.link(o); o.parent=parent or Ctx.root
    return o
def mesh(name,v,f,mat,parent=None,col=None,M=None,smooth=True):
    v=np.asarray(v,float)
    if M is not None: v=v@np.array(M.to_3x3()).T+np.array(M.translation)
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f if isinstance(f,list) else f.tolist()); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if col is not None:
        a=me.attributes.new('Col','FLOAT_COLOR','POINT'); c=np.ones((len(v),4)); c[:,:3]=col; a.data.foreach_set('color',c.ravel())
    me.materials.append(MATS[mat]); o=bpy.data.objects.new(Ctx.name+' '+name,me)
    return link(o,parent)
def band(fn,ax,n,vox,B=6):
    """evaluate fn only in blocks close to the surface"""
    m=[-(-int(k)//B) for k in n];cs=[ax[i][0]+vox*(np.arange(m[i])*B+(B-1)/2) for i in range(3)]
    C=np.stack(np.meshgrid(*cs,indexing='ij'),-1).astype(np.float32);dc=fn(C).astype(np.float32)
    near=np.abs(dc)<vox*B*.866*1.7+.03
    D=np.broadcast_to(dc[:,None,:,None,:,None],(m[0],B,m[1],B,m[2],B)).copy();I=np.argwhere(near)
    o=np.stack(np.meshgrid(*[np.arange(B)]*3,indexing='ij'),-1)
    if len(I):
        P=((I[:,None,None,None,:]*B+o)*vox+np.array([a[0] for a in ax])).astype(np.float32)
        D[I[:,0],:,I[:,1],:,I[:,2],:]=fn(P)
    return D.reshape(m[0]*B,m[1]*B,m[2]*B)[:n[0],:n[1],:n[2]]
def sculpt(name,fn,lo,hi,vox,mat,parent=None,colfn=None,relax=3,M=None):
    lo,hi=np.minimum(lo,hi).astype(float),np.maximum(lo,hi).astype(float); n=np.ceil((hi-lo)/vox).astype(int)+1
    ax=[lo[i]+vox*np.arange(n[i]) for i in range(3)]
    d=band(fn,ax,n,vox)
    for i in range(3):
        s=[slice(None)]*3
        for e in (0,-1): s[i]=e; d[tuple(s)]=np.maximum(d[tuple(s)],vox*.5)
    g=vdb.FloatGrid(float(vox*4)); g.copyFromArray(np.clip(d,-4*vox,4*vox))
    v,t,q=g.convertToPolygons(0.0,0.0)
    if len(v)==0: print('EMPTY',Ctx.name,name); return None
    v=v*vox+lo; f=q.astype(int)
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]
    e,g2=v[f[:,2]],v[f[:,3]]
    vol=(np.einsum('ij,ij->i',a,np.cross(b,c))+np.einsum('ij,ij->i',a,np.cross(e,g2))).sum()
    if vol<0: f=f[:,::-1]
    for _ in range(relax):   # laplacian polish
        s=np.zeros_like(v);k=np.zeros(len(v))
        for i in range(4):
            np.add.at(s,f[:,i],v[f[:,(i+1)%4]]);np.add.at(k,f[:,i],1)
            np.add.at(s,f[:,(i+1)%4],v[f[:,i]]);np.add.at(k,f[:,(i+1)%4],1)
        v=v+.5*(s/k[:,None]-v)
    return mesh(name,v,f,mat,parent,colfn(v) if colfn else None,M)
def tubes(name,paths,mat,vox=.022,parent=None,k=0,closed=False,pad=.05,n=5,extra=None):
    """paths: list of (points,radii); unioned"""
    al=np.vstack([np.array(p,float) for p,_ in paths]); R=max(np.max(r) for _,r in paths)+pad
    def fn(P):
        d=None
        for p,r in paths:
            e=tube(P,p,r,n,closed); d=e if d is None else (smin(d,e,k) if k else np.minimum(d,e))
        return extra(P,d) if extra else d
    return sculpt(name,fn,al.min(0)-R,al.max(0)+R,vox,mat,parent)
def ribbon(name,pts,nrm,width,thick,mat,closed=False,parent=None):
    p=np.array(pts,float);N=np.array(nrm,float);n=len(p)
    T=np.roll(p,-1,0)-np.roll(p,1,0)
    if not closed: T[0]=p[1]-p[0];T[-1]=p[-1]-p[-2]
    T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    N=N-(N*T).sum(1)[:,None]*T;N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    B=np.cross(T,N); w=np.broadcast_to(width,(n,))
    sec=[(-.5,-.6),(-.5,.25),(-.42,.5),(0,.62),(.42,.5),(.5,.25),(.5,-.6)];m=len(sec);v=[]
    for i in range(n):
        for a,b in sec: v.append(p[i]+B[i]*a*w[i]+N[i]*b*thick)
    f=[]
    for i in range(n if closed else n-1):
        j=(i+1)%n
        for s in range(m):
            t=(s+1)%m; f.append([i*m+s,i*m+t,j*m+t,j*m+s])
    if not closed: f.append(list(range(m))[::-1]);f.append([(n-1)*m+s for s in range(m)])
    return mesh(name,v,f,mat,parent)
def lathe(name,prof,mat,M=None,seg=64,parent=None,wob=None):
    """prof: (r,z) from bottom to top around local Z"""
    v=[];f=[];n=len(prof)
    for r,z in prof:
        for i in range(seg):
            a=math.tau*i/seg;v.append((r*math.sin(a),-r*math.cos(a),z+(wob(a) if wob else 0)))
    for j in range(n-1):
        for i in range(seg): k=(i+1)%seg; f.append([j*seg+i,j*seg+k,j*seg+seg+k,j*seg+seg+i])
    return mesh(name,v,f,mat,parent,M=M)
def balls(name,items,mat,parent=None):
    """items: (centre,(rx,ry,rz)|r)"""
    v=[];f=[];U,V=24,14
    for c,r in items:
        r=A(*r) if np.ndim(r) else A(r,r,r);b=len(v)
        for j in range(V+1):
            for i in range(U):
                t=math.pi*j/V;a=math.tau*i/U; v.append(np.array(c)+r*A(math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)))
        for j in range(V):
            for i in range(U): k=(i+1)%U; f.append([b+j*U+i,b+(j+1)*U+i,b+(j+1)*U+k,b+j*U+k])
    return mesh(name,v,f,mat,parent)
def frame(pos,zdir,xhint=(1,0,0)):
    z=Vector(unit(zdir));x=Vector(xhint);x=(x-z*x.dot(z)).normalized();y=z.cross(x)
    M=Matrix((x,y,z)).transposed().to_4x4();M.translation=Vector([float(i) for i in pos]);return M
# ---------- garments
class Garment:
    """rings: (py,cx,rx,ry) top to bottom, all in reference px"""
    def __init__(s,rings,droop=0,tilt=0,slit=None,folds=(0,0),cy=0,wr=.024):
        s.wr=wr
        r=spline(rings,10);s.py=r[:,0];s.r=r;s.droop=droop;s.tilt=tilt;s.slit=slit;s.folds=folds;s.cy=cy
        s.top,s.bot=s.py[0],s.py[-1]
    def pt(s,th,py,off=0):
        cx,rx,ry=[np.interp(py,s.py,s.r[:,i])/100 for i in (1,2,3)]
        k=np.clip((py-s.top)/(s.bot-s.top),0,1)
        c=s.wr*(np.sin(3*th+py*.045+s.top)*np.sin(py*.085+2*th)+.7*np.sin(5*th-py*.06+1.3)*k)
        off=off+c*np.clip(k*5,0,1)
        q=1+s.folds[0]*np.clip((k-.35)/.65,0,1)*(np.sin(s.folds[1]*th+.6)+.35*np.sin(2*s.folds[1]*th))
        x=(rx*q+off)*np.sin(th);y=-(ry*q+off)*np.cos(th)
        return np.stack([cx-10+x,y-s.cy,(678-py)/100-s.droop*k**3*np.cos(th)-s.tilt*k**2*x],-1)
    def n(s,th,py):
        e=.01;a=s.pt(th+e,py)-s.pt(th-e,py);b=s.pt(th,py-1)-s.pt(th,py+1);m=np.cross(a,b)
        return m/(np.linalg.norm(m,axis=-1,keepdims=True)+1e-9)
    def th(s,px,py):
        cx=np.interp(py,s.py,s.r[:,1]);rx=np.interp(py,s.py,s.r[:,2]);return np.arcsin(np.clip((px-cx)/rx,-.98,.98))
    def gap(s,py):
        if not s.slit: return 0*np.asarray(py,float)
        th,top,g=s.slit;return g*np.clip((py-top)/(s.bot-top),0,1)
    def build(s,name,mat,thick=.05):
        m=112;n=len(s.py);v=[];t0=s.slit[0] if s.slit else 0
        for py in s.py:
            g=float(s.gap(py));th=t0+np.linspace(g,math.tau-g,m); v.append(s.pt(th,np.full(m,py)))
        v=np.vstack(v);f=[[j*m+i,(j+1)*m+i,(j+1)*m+i+1,j*m+i+1] for j in range(n-1) for i in range(m-1)]
        if s.slit:
            b=0
        o=mesh(name,v,f,mat)
        w=o.modifiers.new('weld','WELD');w.merge_threshold=.0005
        k=o.modifiers.new('thick','SOLIDIFY');k.thickness=thick;k.offset=-1
        return o
    def strip(s,name,path,width,thick,mat,closed=False,off=.0,sub=10):
        p=np.array(path,float) if closed or len(path)>40 else spline(path,sub)
        return ribbon(name,s.pt(p[:,0],p[:,1],off),s.n(p[:,0],p[:,1]),width,thick,mat,closed)
    def ring(s,name,py,width,thick,mat,off=0):
        g=float(s.gap(py))
        if g>.01: th=s.slit[0]+np.linspace(g,math.tau-g,110);cl=False
        else: th=np.linspace(0,math.tau,110,endpoint=False);cl=True
        return s.strip(name,np.stack([th,np.full(len(th),py)],1),width,thick,mat,cl,off)
    def across(s,name,pxy,width,thick,mat,off=0):
        p=spline(pxy,10);return s.strip(name,np.array([[s.th(a,b),b] for a,b in p]),width,thick,mat,False,off,1) if len(p)<=0 else ribbon(name,np.array([s.pt(s.th(a,b),b,off) for a,b in p]),np.array([s.n(s.th(a,b),b) for a,b in p]),width,thick,mat)
    def stitch(s,name,paths,mat,dash=.055,gapl=.035,r=.0065):
        P=[]
        for path in paths:
            q=spline(path,24);pts=s.pt(q[:,0],q[:,1],.006);P.append(pts)
        return stitches(name,P,mat,dash,gapl,r)
def stitches(name,polys,mat,dash=.055,gapl=.035,r=.0065):
    v=[];f=[]
    for pts in polys:
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]);x=0
        at=lambda t:np.array([np.interp(t,L,pts[:,i]) for i in range(3)])
        while x+dash<L[-1]:
            a,b=at(x),at(x+dash);t=unit(b-a);u=unit(np.cross(t,(0.3,.2,1)));w=np.cross(t,u);k=len(v)
            for c,rr in ((a,.5),(a+t*r,1),(b-t*r,1),(b,.5)):
                for i in range(6): an=math.tau*i/6;v.append(c+(u*math.cos(an)+w*math.sin(an))*r*rr)
            for j in range(3):
                for i in range(6): m=(i+1)%6;f.append([k+j*6+i,k+j*6+m,k+j*6+6+m,k+j*6+6+i])
            x+=dash+gapl
    return mesh(name,v,f,mat)
def crease(P,c,d,ins,amp,rng,freq=11,ph=0):
    """soft valleys running round a limb with axis d, deepest on the side `ins`"""
    q=P-A(*c);u=q@A(*d);side=q@A(*ins);lat=q@A(*np.cross(d,ins))
    v=(1-np.abs(np.sin(u*freq+ph+.9*np.sin(lat*5+ph)+side*1.6)))**2.2
    return amp*v*np.exp(-(u/rng)**2)*np.clip(.55+side*1.7,.12,1)
def sleeve(name,pts,r,mat,cuff=None,cuffw=.14,vox=.03,wr=0,stitch=None,cuffoff=0):
    """arm tube, cut flat at the wrist, with a turned cuff"""
    pts=np.array(pts,float);end=pts[-1];q=spline(pts,8);d=unit(q[-1]-q[-3]);rr=r[-1];elbow=pts[len(pts)//2]
    di,do=unit(elbow-q[max(0,len(q)//2-6)]),unit(q[min(len(q)-1,len(q)//2+6)]-elbow);dj=unit(di+do);ins=do-di
    bend=min(1,np.linalg.norm(ins)*1.3);ins=ins-dj*(ins@dj);front=np.array((.25,-1,.1));front=unit(front-d*(front@d))
    ins=unit(ins) if np.linalg.norm(ins)>.08 else unit(np.array((0,-1.,0))-dj*(-dj[1]))
    def ex(P,s):
        m=.21*max(r)
        s=s+crease(P,elbow,dj,ins,m*(.35+bend),.34,9.5,1.0)+crease(P,end-d*(.18+cuffw*.5),d,front,m*.7,.24,10.5,pts[0][0])
        near=np.linalg.norm(P-end.astype(np.float32),axis=-1)<rr*1.9
        return np.where(near,smax(s,(P-end.astype(np.float32))@d.astype(np.float32),.04),s)
    o=tubes(name,[(np.vstack([pts,end+d*.12]),list(r)+[rr])],mat,vox,extra=ex)
    if cuff:
        w=cuffw;R=rr+.028
        prof=[(rr*.55,.0),(rr*.8,.0),(R-.03,-.0),(R,.02),(R+.012,.04),(R+.012,w-.03),(R,w-.008),(R-.035,w+.008),(rr*.8,w),(rr*.72,w-.05),(rr*.4,w-.06)]
        lathe(name+' cuff',prof,cuff,frame(end-d*(w*.75-cuffoff),d),48)
    if stitch:
        M=frame(end-d*(cuffw*.75+.05),d);ring=[np.array(M@Vector((math.cos(a)*(rr+.012),math.sin(a)*(rr+.012),0))) for a in np.linspace(0,math.tau,50)]
        stitches(name+' stitch',[np.array(ring)],stitch)
    return d
# ---------- hands
def hand(name,wrist,d,n,L,thumb,curl=(.15,.15,.15,.15),spread=.08,tc=.25,ta=.75,mat='skin',col=None,arm=None,fat=1.0,vox=.014):
    """d: wrist to knuckles, n: way the palm faces, thumb: +1/-1 side, curl: radians per joint"""
    w=np.array(wrist,float);d=unit(d);n=np.array(n,float);n=unit(n-d*(n@d));t=np.cross(d,n)*thumb
    fr=.083*L*fat;caps=[]
    rot=lambda v,ax,a:v*math.cos(a)+np.cross(ax,v)*math.sin(a)+ax*(ax@v)*(1-math.cos(a))
    for i in range(4):
        o=(1.5-i)*.155*L*fat;b=w+d*(.50-.025*abs(i-1.2))*L+t*o;ln=(.40,.45,.42,.33)[i]*L
        dd=unit(d+t*(1.5-i)*spread);seg=[]
        for j,k in enumerate((.44,.32,.24)):
            dd=rot(dd,unit(np.cross(d,n)),curl[i]*(.8 if j==0 else 1)); e=b+dd*ln*k; seg.append((b,e,fr*(1.04-.05*j),fr*(.99-.05*j))); b=e
        caps.append(seg)
    b=w+d*.14*L+t*.19*L;dd=unit(d*math.cos(ta)+t*math.sin(ta)+n*.25);sg=[]
    for k,r0 in ((.27,1.35),(.20,1.12)):
        e=b+dd*k*L;sg.append((b,e,fr*r0,fr*(r0-.12)));b=e;dd=unit(dd+(d*.5+n*.5-t*.6)*tc)
    ctr=w+d*.33*L
    al=[w]+[x for s in caps+[sg] for c in s for x in c[:2]]+([arm] if arm is not None else [])
    al=np.array(al);pad=fr*3.2
    R=np.stack([d,t,n]).astype(np.float32)
    def fn(P):
        q=(P-ctr.astype(np.float32))@R.T
        palm=ell(q,(0,0,0),(.33*L,.31*L*fat,.135*L*fat))
        palm=smin(palm,cone(P,w-d*.05*L,w+d*.2*L,.135*L*fat,.15*L*fat),.12*L)
        if arm is not None: palm=smin(palm,cone(P,arm,w,.17*L*fat,.14*L*fat),.05*L)
        out=palm
        for s in caps:
            f=None
            for c in s: e=cone(P,*c);f=e if f is None else smin(f,e,.03*L)
            out=np.minimum(out,smin(palm,f,.09*L))
        f=None
        for c in sg: e=cone(P,*c);f=e if f is None else smin(f,e,.04*L)
        return np.minimum(out,smin(palm,f,.13*L))
    tips=np.array([s[-1][1] for s in caps])
    def cf(v):
        c=np.tile(np.array(col),(len(v),1));m=np.min(np.linalg.norm(v[:,None]-tips[None],axis=-1),1)
        return c*(1-(np.exp(-(m/(.12*L))**2)*.45)[:,None]*np.array([.0,.35,.4]))
    return sculpt(name,fn,al.min(0)-pad,al.max(0)+pad,vox,mat,colfn=cf,relax=2)
# ---------- shoes
def shoe(name,M,L,w,h,mat,sole='cream',style='slip',lace=None):
    """local: heel at origin, toe along -Y, ground z=0"""
    st=.085
    def out2(P,g=0):
        q=P.copy();q[...,2]=0
        return smin(cone(q,(0,-w*.82,0),(0,-L*.5,0),w*.8+g,w*.86+g),ball(q,(0,-L+w,0),w+g),.12)
    def up(P):
        t=np.clip((P[...,1]+L*.80)/(L*.48),0,1);H=h*(.70+.30*t*t*(3-2*t))
        d=smax(out2(P,-.012),(P[...,2]-H)*.93,min(.30,h*.72))
        d=smax(d,st-.02-P[...,2],.02)
        if style=='slip':   # collar opening
            d=smax(d,-ell(P,(0,-w*.75,h*1.12),(w*.58,w*.95,h*.42)),.04)
        s=np.abs(P[...,1]+L*.56-.30*w*(P[...,0]/w)**2*2)       # vamp seam groove
        return d+.016*np.exp(-(s/.016)**2)*(P[...,2]>st)+.012*np.exp(-((P[...,2]-st-.012)/.014)**2)
    sculpt(name,up,(-w-.1,-L-.1,-.02),(w+.1,.12,h*1.2),.018,mat,M=M)
    sculpt(name+' sole',lambda P:smax(smax(out2(P,.022),P[...,2]-st,.035),.0-P[...,2],.03),(-w-.1,-L-.12,-.04),(w+.1,.14,st+.06),.016,sole,M=M)
    if lace:
        p=[]
        for y,z in ((-L*.40,.985),(-L*.50,.90)):
            p.append(([(-w*.45,y+.02,h*z*.84),(-w*.22,y,h*z*.97),(w*.22,y,h*z*.97),(w*.45,y+.02,h*z*.84)],[.03]*4))
        al=np.vstack([a for a,_ in p])
        sculpt(name+' laces',lambda P:np.minimum(*[tube(P,a,b) for a,b in p]),al.min(0)-.06,al.max(0)+.06,.012,lace,M=M)
def foot(px,py,d,ang,pitch=0,roll=0):
    """heel position and toe heading in degrees (0 = at camera, + = viewer right)"""
    M=Matrix.Translation(Vector([float(i) for i in W(px,py,d)]))@Matrix.Rotation(math.radians(roll),4,'Y')@Matrix.Rotation(math.radians(ang),4,'Z')@Matrix.Rotation(math.radians(pitch),4,'X')
    return M
# ---------- heads
class Head:
    """Local space: half-width 1, face along -Y. Lives under its own empty, so it can be turned."""
    def __init__(s,nose_px,depth,size,yaw,roll,pitch=0,skin='c98a5e',ex=.42,ez=.12,er=.27,jaw=.86,jawz=-.42,jawr=.66,ears=True,
                 nose=(.17,.15,.15),nz=-.17,lidL=(.02,.35),lidR=(.02,.35),low=(-.12,.3),gaze=(.55,-.02),mouth=None,blush=.6,rednose=.4,stubble=0,freckles=0,
                 lash=False,wrinkle=0,lips='a2503f',cheek=.38,lidslope=0):
        s.__dict__.update({k:v for k,v in locals().items() if k!='s'})
        s.col=np.array(lin(skin))
        R=Matrix.Rotation(-math.radians(roll),4,'Y')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(yaw),4,'Z')
        npos=R@(Vector((0,-1.15,nz))*size);o=Vector([float(i) for i in W(*nose_px,0)]);o=Vector((o.x-npos.x,-depth,o.z-npos.z))
        s.M=Matrix.Translation(o)@R@Matrix.Scale(size,4)
        s.e=bpy.data.objects.new(Ctx.name+' HEAD pivot',None);s.e.empty_display_size=.3;Ctx.col.objects.link(s.e);s.e.parent=Ctx.root;s.e.matrix_world=s.M
        s.eyes=[A(-ex,0,ez),A(ex,0,ez)]
        for c in s.eyes: c[1]=s.sy(c[0],c[2],base=True)+er*.72
        s.make()
    def skull(s,P):
        X=P.copy();X[...,0]=np.abs(X[...,0])
        d=ell(P,(0,.1,.25),(.95,.98,.97))
        d=smin(d,ell(P,(0,-.12,s.jawz),(s.jaw,.8,s.jawr)),.4)
        return smin(d,ell(X,(.46,-.55,-.24),(s.cheek,s.cheek*.95,s.cheek*.85)),.25)
    def sy(s,x,z,off=0,base=False):
        """y of the face surface at (x,z)"""
        x=np.atleast_1d(np.asarray(x,np.float32));z=np.atleast_1d(np.asarray(z,np.float32));y=np.linspace(-1.5,.6,420,dtype=np.float32)
        P=np.stack([np.repeat(x[:,None],420,1),np.repeat(y[None],len(x),0),np.repeat(z[:,None],420,1)],-1)
        ins=(s.skull(P) if base else s.skull(P))<0;i=np.where(ins.any(1),ins.argmax(1),260);r=y[i]-off
        return float(r[0]) if len(r)==1 else r
    def on(s,pts,off=0): 
        p=np.array(pts,float);y=np.atleast_1d(s.sy(p[:,0],p[:,1]));return np.stack([p[:,0],y-off,p[:,1]],1)
    def m2(s,P):
        m=s.mouth;u=(P[...,0]-m['x'])/m['w'];zu=m['z']+m['c']*u*u+m.get('t',0)*u
        zl=zu-m['h']*np.sqrt(np.clip(1-u*u,0,1))
        return np.maximum(np.maximum(P[...,2]-zu,zl-P[...,2])*.8,(np.abs(u)-1)*m['w'])
    def full(s,P):
        X=P.copy();X[...,0]=np.abs(X[...,0]);d=s.skull(P)
        for c in s.eyes: d=smax(d,-ell(P,(c[0],c[1]-.12-s.er*.72,c[2]),(s.er*1.08,.17,s.er*1.0)),.14)
        a,b,c=s.nose
        d=smin(d,cone(P,(0,-.84,.22),(0,-1.0,s.nz+.05),.07,.11),.16)
        d=smin(d,ell(P,(0,-1.08,s.nz),(a,b,c)),.06)
        d=smin(d,ell(X,(a*.85,-.98,s.nz-.03),(a*.5,a*.55,a*.45)),.05)
        if s.ears:
            e=ell(X,(1.08,.12,-.06),(.24,.11,.29));e=smax(e,-ell(X,(1.12,-.02,-.05),(.14,.085,.18)),.05);d=smin(d,e,.07)
        if s.wrinkle:
            for i,z in enumerate((.56,.66,.75)): d=d+s.wrinkle*np.exp(-((P[...,2]-z-.05*np.cos(P[...,0]*5+i))/.018)**2)*(np.abs(P[...,0])<.42)*(P[...,1]<0)
            fold=np.abs(X[...,0]-(.34+.55*(-.2-P[...,2])));d=d+s.wrinkle*1.5*np.exp(-(fold/.03)**2)*((P[...,2]<-.24)&(P[...,2]>-.5)&(P[...,1]<0))
        s0=d
        if s.mouth and s.mouth['h']>.05:
            m=s.m2(P);fr=P[...,1]<-.2
            d=np.where(fr,d-.035*np.exp(-((m-.02)/.045)**2),d)
            d=np.where(fr,smax(d,-np.maximum(m,-(s0+.17)),.025),d)
        for i,c in enumerate(s.eyes):   # eyeball pocket, then lids fused to the skin
            q=P-c;d=np.maximum(d,-(np.linalg.norm(q,axis=-1)-s.er*1.03));sph=np.linalg.norm(q,axis=-1)-s.er*1.13
            h,a2=(s.lidL,s.lidR)[i];sl=s.lidslope*(1 if i else -1)
            d=smin(d,smax(sph,(h*s.er-a2*q[...,1]*1.0+sl*q[...,0])-q[...,2],.03),.05)
            d=smin(d,smax(sph,q[...,2]-(s.low[0]*s.er-.25*s.er+s.low[1]*q[...,1]),.03),.05)
        return d
    def paint(s,v):
        P=v.astype(np.float32);c=np.tile(s.col,(len(v),1));X=np.abs(P[:,0]);fr=P[:,1]<0
        def mix(c,t,k): return c+(np.array(t)-c)*np.clip(k,0,1)[:,None]
        red=s.col*np.array([1.12,.52,.42])
        c=mix(c,red,s.blush*np.exp(-((X-.6)**2+(P[:,2]+.2)**2)/.05)*fr)
        c=mix(c,red*np.array([1.1,.85,.85]),s.rednose*np.exp(-(((P[:,0])**2+(P[:,2]-s.nz)**2)/.045))*(P[:,1]<-.95))
        if s.ears: c=mix(c,red,.35*np.clip((X-1.0)/.15,0,1))
        if s.stubble:
            k=s.stubble*np.clip((-.22-P[:,2]+.25*np.clip(X-.5,0,1))/.25,0,1)*np.clip((.45-P[:,1])/.3,0,1);c=mix(c,s.col*np.array([.5,.55,.62]),k)
        if s.freckles:
            rng=np.random.default_rng(4)
            for _ in range(26):
                x=rng.choice([-1,1])*rng.uniform(.3,.78);z=rng.uniform(-.34,-.06);r=rng.uniform(.012,.02);c=mix(c,s.col*np.array([.5,.33,.27]),s.freckles*np.exp(-((P[:,0]-x)**2+(P[:,2]-z)**2)/r**2)*fr)
        if s.mouth and s.mouth['h']>.05:
            m=s.m2(P);k=(P[:,1]<-.2)
            c=mix(c,lin(s.lips),np.exp(-((m-.02)/.05)**2)*.75*k)
            c=mix(c,(.035,.006,.006),np.where((m<.004)&k,np.clip((s.skull(P)+.035)/-.03,0,1),0))
        return c
    def make(s):
        s.obj=sculpt('face',s.full,(-1.45,-1.42,-1.25),(1.45,1.2,1.35),.021,'skin',s.e,s.paint,2)
        for i,c in enumerate(s.eyes): s.eye(c,i)
        m=s.mouth
        if m and m['h']>.05:
            def teeth(P):
                k=s.m2(P)+.012;sk=s.skull(P);d=smax(k,np.abs(sk+.085)-.05,.03)
                u=(P[...,0]-m['x'])/m['w'];zm=m['z']+m['c']*u*u+m.get('t',0)*u-m['h']*m.get('teeth',.5)*(1-.25*u*u)
                if m.get('both'): 
                    d=d+.02*np.exp(-((P[...,2]-zm)/.012)**2)
                else: d=smax(d,zm-P[...,2],.02)
                g=np.abs((P[...,0]-m['x'])/.105-np.round((P[...,0]-m['x'])/.105));return d+.013*np.exp(-(g*.105/.011)**2)
            sculpt('teeth',teeth,(m['x']-m['w']-.05,-1.3,m['z']-m['h']-.1),(m['x']+m['w']+.05,-.1,m['z']+m['c']+abs(m.get('t',0))+.1),.011,'teeth',s.e,relax=2)
            if not m.get('both'):
                zt=m['z']-m['h']*.98;balls('tongue',[((m['x'],s.sy(m['x'],zt)+.17,zt),(m['w']*.45,.13,.09))],'tongue',s.e)
        elif m:
            u=np.linspace(-1,1,9);p=np.stack([m['x']+u*m['w'],m['z']+m['c']*u*u+m.get('t',0)*u],1)
            tubes('mouth line',[(s.on(p,-.004),[.008]+[.017]*7+[.008])],'lipline',.007,s.e,pad=.03,n=3)
            q=p[2:-2].copy();q[:,1]-=.055;tubes('lower lip',[(s.on(q,-.012),[.02,.036,.042,.036,.02])],'lip',.01,s.e,pad=.03,n=4)
    def eye(s,c,i):
        g=unit((s.gaze[0],-1,s.gaze[1]));M=frame(c,g);r=s.er;v=[];f=[];U=40
        an=[0,.09,.17,.235,.25,.32,.40,.465,.49,.6,.8,1.1,1.5,2,2.6,3.1]
        for a in an:
            for k in range(U): t=math.tau*k/U;v.append((r*math.sin(a)*math.cos(t),r*math.sin(a)*math.sin(t),r*math.cos(a)))
        o=[];mi=[]
        for j in range(len(an)-1):
            for k in range(U):
                l=(k+1)%U;o.append([j*U+k,(j+1)*U+k,(j+1)*U+l,j*U+l]);mi.append(1 if an[j+1]<=.25 else 2 if an[j+1]<=.49 else 0)
        ob=mesh('eye '+'LR'[i],v,o,'eyewhite',s.e,M=M);ob.data.materials.append(MATS['pupil']);ob.data.materials.append(MATS['iris']);ob.data.polygons.foreach_set('material_index',mi)
        h=c+A(*(unit(g+np.array((-.30,0,.28)))*r*1.0));balls('catchlight '+'LR'[i],[(h,r*.075)],'glint',s.e)
        if s.lash:
            hh,a2=(s.lidL,s.lidR)[i];R=r*1.15;p=[]
            sg=1 if i else -1;sl=s.lidslope*sg
            for ph in np.linspace(-1.35,1.35,11):
                z=0
                for _ in range(8): rr=math.sqrt(max(R*R-z*z,0));z=hh*r+a2*rr*math.cos(ph)+sl*rr*math.sin(ph)
                p.append(c+A(rr*math.sin(ph),-rr*math.cos(ph),z))
            rad=[.018+.02*(k/10 if i else 1-k/10) for k in range(11)];L=[(p,rad)]
            seq=p if i else p[::-1]
            for k,(b,l) in enumerate(((10,.17),(9,.16),(8,.13))):
                q=seq[b];L.append(([q,q+A(sg*l*.55,-.05,l*.25),q+A(sg*l*.95,-.06,l*(.75+.12*k))],[.026,.019,.005]))
            tubes('lashes '+'LR'[i],L,'lash',.011,s.e,pad=.03,n=4)
    def strands(s,name,path,mat,off=.03,n=4,vox=.013,mirror=False,spread=.55):
        """path: (x,z,radius) on the face; built from n overlapping locks"""
        out=[]
        for sgn in ((1,-1) if mirror else (1,)):
            q=spline(path,4);T=np.gradient(q[:,:2],axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;N=np.stack([-T[:,1],T[:,0]],1)
            for k in range(n):
                o=(k-(n-1)/2)/max(1,(n-1)/2) if n>1 else 0
                xz=q[:,:2]+N*(o*spread*q[:,2])[:,None];y=np.atleast_1d(s.sy(xz[:,0]*sgn,xz[:,1]))-off-q[:,2]*.35*(1-o*o)
                out.append((np.stack([xz[:,0]*sgn,y,xz[:,1]],1),q[:,2]*(.62 if n>1 else 1)))
        return tubes(name,out,mat,vox,s.e,k=.012,pad=.04,n=1)
    def shell(s,name,region,mat,off=.07,vox=.026,extra=None,k=.05,lo=(-1.4,-1.35,-1.3),hi=(1.4,1.35,1.5)):
        def fn(P):
            d=smax(s.skull(P)-off,region(P),k);return extra(P,d) if extra else d
        return sculpt(name,fn,lo,hi,vox,mat,s.e)
    def w2l(s,p): return np.array(s.M.inverted()@Vector([float(i) for i in p]))
