from sculpt import *
import sculpt as S
NAME='6 Beard Guy'
def F(h,px,py,off=0):
    """head-local (x,z) of the face-surface point seen at reference pixel (px,py)"""
    M=h.M;x=z=0.;t=W(px,py)
    J=np.array([[M[0][0],M[0][2]],[M[2][0],M[2][2]]])
    for i in range(14):
        p=M@Vector((x,float(h.sy(x,z))-off,z));d=np.linalg.solve(J,[t[0]-p.x,t[2]-p.z])
        x=float(np.clip(x+.7*d[0],-1.05,1.05));z=float(np.clip(z+.7*d[1],-1.1,1.1))
    return x,z
def build():
    S.felt('c6 cream','cfc5b4');S.felt('c6 blue','2c679b');S.felt('c6 scarf','215688',bump=.8,scale=30)
    S.felt('c6 trim','255f92',bump=.3);S.felt('c6 trouser','245377');S.felt('c6 sneaker','285474',bump=.3)
    S.felt('c6 pom','e8b630',bump=1.0,scale=26,sheen=.5);S.felt('c6 button','dca433',bump=.2)
    S.newmat('c6 frame','17161a',rough=.35,coat=.3);S.newmat('c6 beard','1d1a1d',rough=.75,sheen=.1,bump=.8,scale=26)
    SK='9a5f3d';sk=lin(SK)
    # ---------- cardigan
    G=Garment([(222,1521,44,34),(245,1520,76,50),(300,1532,86,62),(360,1537,91,68),(400,1544,83,68),(437,1550,73,63)],droop=.05)
    G.build('cardigan','c6 cream')
    G.ring('hem roll',434,.10,.05,'c6 cream');G.ring('hem line',430,.022,.05,'c6 trim',.008);G.ring('hem line 2',438,.03,.05,'c6 trim',.01)
    for n,dx,w in (('placket',0,.075),('placket line',15,.022)):
        G.across(n,[(1549+dx,238),(1556+dx,262),(1561+dx,300),(1566+dx,340),(1567+dx,390),(1563+dx,436)],w,.05,'c6 trim',.008)
    for i,(px,py) in enumerate(((1558,278),(1564,301),(1569,325))):
        th=G.th(px,py);c=G.pt(th,py,.055);balls('button %d'%i,[(c,(.075,.05,.075))],'c6 button')
    G.across('side trim',[(1491,358),(1484,372),(1481,392),(1481,412),(1484,431)],.05,.05,'c6 trim',.012)
    # ---------- neck and scarf
    sculpt('neck',lambda P:cone(P,W(1521,240,.05),W(1523,185,.2),.36,.34),W(1470,260,-.4),W(1575,170,.7),.03,'skin',colfn=lambda v:np.tile(sk,(len(v),1)))
    def wrap(cx,py,rx,ry,dep,dip,tilt,r,n):
        a=np.linspace(0,math.tau,20,endpoint=False)
        pts=[W(cx+rx*math.sin(t),py+dip*math.cos(t)-tilt*math.sin(t),dep+ry*math.cos(t)) for t in a]
        tubes(n,[(pts,[r*(1+.08*math.sin(3*t+dip)) for t in a])],'c6 scarf',.022,closed=True,n=4)
    wrap(1522,214,47,.48,.12,9,8,.17,'scarf upper')
    wrap(1522,234,55,.55,.14,11,3,.19,'scarf lower')
    tubes('scarf fold',[([W(1462,226,.62),W(1490,247,.82),W(1525,251,.86),W(1558,232,.70),W(1578,216,.45)],[.07,.11,.12,.10,.06])],'c6 scarf',.02,pad=.04)
    # ---------- arms
    sleeve('sleeve L',[W(1458,252,-.05),W(1425,292,.05),W(1405,340,.15),W(1425,372,.36),W(1450,400,.52)],[.31,.30,.29,.25,.215],'c6 cream','c6 cream',.16,wr=.008)
    def band(n,a,b,back,rr,mat,w=.05):
        a=np.array(a);b=np.array(b);d=unit(b-a);R=rr
        lathe(n,[(R-.04,-w),(R+.012,-w*.8),(R+.024,0),(R+.012,w*.8),(R-.04,w)],mat,frame(b-d*back,d),48)
    band('cuff band L',W(1425,372,.36),W(1450,400,.52),.13,.245,'c6 trim')
    hand('hand L',W(1449,401,.42),W(1467,432,.14)-W(1449,401,.42),(.8,-.2,.1),.50,1,(.35,.4,.45,.45),.0,.45,.3,col=sk,fat=1.3,arm=W(1441,389,.45))
    sleeve('sleeve R',[W(1583,258,-.05),W(1622,242,0),W(1648,203,.05),W(1622,180,.02),W(1594,165,0)],[.30,.29,.28,.24,.20],'c6 cream','c6 cream',.15,wr=.008)
    band('cuff band R',W(1622,180,.02),W(1594,165,0),.12,.232,'c6 trim')
    hand('hand R',W(1594,164,.02),W(1565,135,.1)-W(1594,164,.02),(-.2,-1,0),.52,1,(.15,.2,.2,.25),.04,col=sk,fat=1.25,arm=W(1605,170,0))
    # ---------- trousers and sneakers
    legs=[[W(1490,425,0),W(1481,480,0),W(1472,535,0)],[W(1562,425,0),W(1562,480,0),W(1562,535,0)]]
    def hips(P):
        d=smin(tube(P,legs[0],[.40,.37,.30]),tube(P,legs[1],[.40,.37,.30]),.12)
        d=smin(d,ell(P,W(1526,418,0),(.74,.46,.30)),.18)
        return smin(d,ell(P,W(1476,434,.2),(.22,.26,.20)),.2)
    sculpt('hips',hips,W(1430,375,-.7),W(1620,565,.7),.03,'c6 trouser')
    for n,a,b,c in (('L',(1490,430),(1472,535),(1461,636)),('R',(1562,430),(1562,535),(1553,636))):
        sleeve('trouser '+n,[W(*a,0),W(*b,0),W(*c,0)],[.38,.30,.26],'c6 trouser','c6 trouser',.15,wr=.008)
    tubes('pocket seam',[([W(1488,416,.46),W(1472,421,.54),W(1459,424,.55),W(1449,430,.45)],[.018,.024,.026,.018])],'c6 trim',.01,pad=.03)
    shoe('shoe L',foot(1460,678,-.25,-4),1.08,.33,.50,'c6 sneaker','cream','lace','cream')
    shoe('shoe R',foot(1548,678,-.2,52),1.10,.33,.50,'c6 sneaker','cream','lace','cream')
    # ---------- head
    mouth=dict(x=.03,z=-.55,w=.50,c=.19,h=.28,t=.0,teeth=.5,both=True)
    h=Head((1525,149),.34,.64,18,20,skin=SK,ex=.39,ez=.13,er=.27,jaw=.9,jawz=-.43,jawr=.69,cheek=.41,nose=(.22,.19,.18),nz=-.16,rednose=.4,blush=.4,
        lidL=(.22,.3),lidR=(.3,.3),low=(-.05,.12),gaze=(.55,.0),mouth=mouth,lips='7a3c30')
    def region(P):   # full beard: jaw, chin, sideburns; mouth left open
        x=np.abs(P[...,0]);y=P[...,1];z=P[...,2]
        top=-.40+.62*np.clip((x-.55)/.35,0,1)**1.5
        r=np.maximum(z-top,y-.22)
        r=np.maximum(r,.055-h.m2(P))
        return np.maximum(r,.2-np.linalg.norm(P-A(0,-1.05,-.2),axis=-1))
    def chin(P,d):
        d=d+.014*np.sin(P[...,0]*23+P[...,2]*7)*np.sin(P[...,2]*19+P[...,1]*13)
        e=smax(smax(ell(P,(0,-.58,-.93),(.58,.42,.33)),.06-h.m2(P),.05),-(h.skull(P)+.02),.02)
        return smin(d,e,.2)
    h.shell('beard',region,'c6 beard',.12,.022,k=.07,extra=chin,lo=(-1.35,-1.45,-1.45),hi=(1.35,.5,.45))
    h.strands('moustache',[(.02,-.36,.075),(.2,-.35,.11),(.37,-.38,.095),(.49,-.40,.065),(.56,-.46,.035)],'c6 beard',.10,5,mirror=True)
    for n,pp in (('L',[(1466,126),(1475,113),(1485,107),(1496,107)]),('R',[(1509,96),(1520,92),(1531,93),(1541,103)])):
        rr=(.048,.072,.07,.055) if n=='L' else (.058,.072,.066,.04)
        h.strands('brow '+n,[(*F(h,px,py),r) for (px,py),r in zip(pp,rr)],'c6 beard',.035,4)
    def hair(P):
        x=np.abs(P[...,0]);y=P[...,1];z=P[...,2]
        r=np.maximum((-.28+.2*np.clip(.3-z,0,1))-y,-.12-z)
        return np.maximum(r,z-.85)
    h.shell('hair',hair,'hair',.085,.024,extra=lambda P,d:d+.016*np.sin(P[...,2]*19+P[...,1]*13)*np.sin(P[...,1]*21))
    # glasses
    eyes=[F(h,1493,139,.2),F(h,1537,120,.2)]
    gy=-1.13
    for i,(sg,c) in enumerate(((-1,(-.40,.13)),(1,(.40,.13)))):
        a=np.linspace(0,math.tau,36,endpoint=False)
        ring=[(c[0]+.335*math.cos(t),gy+.10*((c[0]+.335*math.cos(t))*sg-.4)**2+.12*max(0,math.cos(t)*sg),c[1]+.335*math.sin(t)) for t in a]
        tubes('lens ring %d'%i,[(ring,[.046]*36)],'c6 frame',.012,h.e,closed=True,pad=.03,n=2)
        tubes('glasses arm %d'%i,[([(sg*.72,gy+.14,.16),(sg*.93,-.72,.17),(sg*1.1,-.25,.17),(sg*1.14,.14,.12),(sg*1.12,.3,-.04)],[.042]*5)],'c6 frame',.012,h.e,pad=.03,n=5)
    tubes('glasses bridge',[([(-.08,gy-.02,.2),(0,gy-.14,.25),(.08,gy-.02,.2)],[.034]*3)],'c6 frame',.012,h.e,pad=.03,n=5)
    # beanie
    T=Matrix.Translation((.02,.08,-.03))@Matrix.Rotation(math.radians(-9),4,'X')
    lathe('beanie crown',[(.95,.66),(1.02,.8),(1.02,1.02),(.97,1.18),(.85,1.32),(.64,1.44),(.36,1.51),(0,1.53)],'c6 blue',T,96,h.e)
    lathe('beanie brim',[(.96,.60),(1.05,.585),(1.12,.615),(1.15,.69),(1.14,.90),(1.11,.975),(1.05,1.0),(.98,.98)],'c6 blue',T,160,h.e)
    P=[]
    for i in range(56):   # knit ribs
        a=math.tau*i/56;P.append(([tuple(T@Vector((r*math.sin(a),-r*math.cos(a),z))) for r,z in ((1.135,.64),(1.15,.79),(1.125,.93))],[.018,.022,.018]))
    tubes('beanie ribs',P,'c6 blue',.012,h.e,pad=.03,n=3)
    pc=np.array(T@Vector((.17,-.02,1.70)));rng=np.random.default_rng(6);it=[(pc,.235)]
    for i in range(130):
        v=unit(rng.normal(size=3));it.append((pc+v*.215,rng.uniform(.04,.062)))
    balls('pompon',it,'c6 pom',h.e)
