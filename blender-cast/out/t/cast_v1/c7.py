from sculpt import *
import sculpt as S
NAME='7 Suspicious Guard'
def F(h,px,py,off=0):
    """head-local (x,z) of the face-surface point seen at reference pixel (px,py)"""
    M=h.M;x=z=0.;t=W(px,py)
    J=np.array([[M[0][0],M[0][2]],[M[2][0],M[2][2]]])
    for i in range(14):
        p=M@Vector((x,float(h.sy(x,z))-off,z));d=np.linalg.solve(J,[t[0]-p.x,t[2]-p.z])
        x=float(np.clip(x+.7*d[0],-1.05,1.05));z=float(np.clip(z+.7*d[1],-1.1,1.1))
    return x,z
def build():
    S.felt('c7 navy','1a3054');S.felt('c7 cap','172b4b');S.felt('c7 trouser','23252f');S.felt('c7 belt','1d1f2a',bump=.3)
    S.felt('c7 gold','dca838',bump=.35,sheen=.15);S.felt('c7 boot','222229',bump=.2,sheen=.05,rough=.65)
    S.newmat('c7 visor','0c0d12',rough=.18,coat=.8);S.newmat('c7 hair','1f1b1f',rough=.7,bump=.6,scale=28)
    SK='d0a07a';sk=lin(SK)
    skc=lambda v:np.tile(sk,(len(v),1))
    # ---------- tunic
    G=Garment([(222,1830,40,32),(245,1828,75,50),(300,1825,88,62),(345,1823,84,62),(382,1820,84,62),(410,1815,88,66),(448,1810,97,72)],droop=.08)
    G.build('tunic','c7 navy')
    G.ring('hem',442,.14,.06,'c7 gold');G.ring('belt',382,.21,.06,'c7 belt',.012)
    G.strip('front seam',[(.12,y) for y in (395,410,425,436)],.012,.02,'c7 belt',off=.006)
    c=G.pt(G.th(1847,385),382,.075)
    balls('buckle',[(c,(.135,.06,.12))],'goldmetal')
    G.across('sash',[(1782,232),(1800,255),(1826,285),(1850,320),(1868,350),(1890,385),(1902,405)],.15,.055,'c7 gold',.035)
    # stand collar
    sculpt('neck',lambda P:cone(P,W(1830,235,.02),W(1822,185,.15),.37,.34),W(1775,255,-.45),W(1885,170,.65),.03,'skin',colfn=skc)
    N=Garment([(212,1827,39,44),(230,1829,45,52),(250,1830,55,56)])
    N.build('collar','c7 navy',.06)
    N.ring('collar edge',215,.055,.04,'c7 gold',.008)
    N.strip('collar front',[(.06,y) for y in (215,225,235,246)],.05,.035,'c7 gold',off=.012)
    for sg in (-1,1): N.strip('collar lapel %d'%sg,[(sg*.95,220),(sg*.6,233),(sg*.3,243),(sg*.07,248)],.05,.04,'c7 gold',off=.014)
    # ---------- arms folded
    navy='c7 navy'
    def band(n,a,b,t,rr,mat,w):
        a=np.array(a);b=np.array(b);d=unit(b-a)
        lathe(n,[(rr-.04,-w),(rr+.012,-w*.85),(rr+.026,0),(rr+.012,w*.85),(rr-.04,w)],mat,frame(a+(b-a)*t,d),48)
    # viewer-right arm (behind)
    sleeve('sleeve R upper',[W(1900,255,-.05),W(1918,285,.20),W(1914,332,.62)],[.33,.31,.28],navy)
    sleeve('sleeve R fore',[W(1914,335,.62),W(1882,318,.66),W(1850,305,.68),W(1822,297,.70)],[.27,.26,.23,.19],navy,navy,.13)
    # viewer-left arm (front)
    sleeve('sleeve L upper',[W(1756,255,-.05),W(1740,295,.15),W(1750,335,.60)],[.33,.30,.27],navy)
    a,b=W(1750,336,.62),W(1902,284,.48)
    tubes('sleeve L fore',[([a,W(1792,324,.98),W(1843,307,1.08),W(1876,292,.90),b],[.27,.27,.245,.22,.17])],navy,.022)
    for i,px in enumerate((1853,1880)):
        a2,b2,t=(W(1823,316,1.04),W(1843,307,1.08),1.55) if i==0 else (W(1843,307,1.08),W(1876,292,.90),.95)
        band('arm band %d'%i,a2,b2,t,.262-.028*i,'c7 gold',.055)
    hand('hand R',W(1815,295,.76),W(1783,285,1.0)-W(1815,295,.76),(.1,-.5,-1),.50,-1,(.5,.7,.8,.8),.02,col=sk,fat=1.3,arm=W(1832,302,.68))
    # ---------- epaulettes
    for n,px,py,sg in (('L',1746,234,-1),('R',1908,240,1)):
        M=Matrix.Translation(Vector([float(i) for i in W(px,py,.12)]))@Matrix.Rotation(math.radians(sg*17),4,'Y')
        sculpt('epaulette '+n,lambda P:smax(ell(P,(0,0,0),(.40,.36,.17)),-.04-P[...,2],.05),(-.5,-.45,-.1),(.5,.45,.25),.016,'c7 gold',M=M)
        paths=[]
        for k in range(17):
            t=math.pi*(k/16)*1.25-math.pi*.125
            ca,sa=math.cos(t),math.sin(t)
            p0=np.array((.35*ca,-.31*sa,.0));p1=np.array((.415*ca,-.375*sa,-.07));p2=np.array((.43*ca,-.39*sa,-.17))
            paths.append(([tuple(np.array(M@Vector(tuple(p)))) for p in (p0,p1,p2)],[.036,.038,.033]))
        tubes('fringe '+n,paths,'c7 gold',.012,pad=.03)
        rim=[tuple(np.array(M@Vector((.385*math.cos(t),.345*math.sin(t),.0)))) for t in np.linspace(0,math.tau,30,endpoint=False)]
        tubes('epaulette rim '+n,[(rim,[.038]*30)],'c7 gold',.012,closed=True,pad=.03,n=3)
    # ---------- trousers and boots
    legs=[[W(1771,440,0),W(1764,490,0),W(1756,540,0)],[W(1845,440,0),W(1849,490,0),W(1853,540,0)]]
    def hips(P):
        d=smin(tube(P,legs[0],[.40,.36,.285]),tube(P,legs[1],[.40,.36,.285]),.12)
        return smin(d,ell(P,W(1808,430,0),(.78,.48,.30)),.18)
    sculpt('hips',hips,W(1710,385,-.7),W(1910,575,.7),.03,'c7 trouser')
    for n,a,b,c in (('L',(1771,448),(1756,540),(1749,636)),('R',(1845,448),(1853,540),(1856,636))):
        sleeve('trouser '+n,[W(*a,0),W(*b,0),W(*c,0)],[.37,.285,.25],'c7 trouser','c7 trouser',.12,wr=.008)
    shoe('boot L',foot(1747,678,-.25,-14),1.16,.35,.53,'c7 boot','c7 belt','lace','c7 belt')
    shoe('boot R',foot(1850,678,-.2,42),1.18,.35,.53,'c7 boot','c7 belt','lace','c7 belt')
    # ---------- head
    h=Head((1815,159),.32,.66,-16,-16,skin=SK,ex=.39,ez=.12,er=.25,jaw=.97,jawz=-.45,jawr=.72,cheek=.43,nose=(.25,.22,.2),nz=-.17,rednose=.85,blush=.35,stubble=.55,
        lidL=(.07,.1),lidR=(-.03,.05),low=(.05,.12),gaze=(-.55,.02),mouth=dict(x=-.02,z=-.64,w=.25,c=-.09,h=.02))
    def fp(pts,off=0): return [(*F(h,px,py,off),r) for px,py,r in pts]
    h.strands('brow L',fp([(1784,123,.05),(1792,108,.072),(1801,103,.08),(1812,111,.072),(1823,123,.06)]),'c7 hair',.035,4)
    h.strands('brow R',fp([(1829,132,.07),(1840,131,.082),(1854,136,.08),(1872,143,.055)]),'c7 hair',.04,4)
    h.strands('moustache L',fp([(1816,171,.095),(1802,171,.12),(1788,172,.095),(1775,173,.062),(1764,170,.028)]),'c7 hair',.13,5)
    h.strands('moustache R',fp([(1810,171,.095),(1826,177,.125),(1840,186,.105),(1849,195,.07),(1853,205,.028)]),'c7 hair',.13,5)
    def hair(P):
        x=np.abs(P[...,0]);y=P[...,1];z=P[...,2]
        r=np.maximum((-.25+.15*np.clip(.3-z,0,1))-y,-.1-z)
        return np.maximum(r,z-.9)
    h.shell('hair',hair,'c7 hair',.09,.024,extra=lambda P,d:d+.016*np.sin(P[...,2]*19+P[...,1]*13)*np.sin(P[...,1]*21))
    # ---------- peaked cap, on the head pivot
    T=Matrix.Translation((-.19,.06,-.04))@Matrix.Rotation(math.radians(-6),4,'X')
    lathe('cap band',[(.93,.66),(1.03,.66),(1.065,.70),(1.06,.90),(1.02,1.0),(.95,1.0)],'c7 cap',T,96,h.e)
    lathe('cap crown',[(.95,.90),(1.05,.93),(1.20,1.10),(1.29,1.24),(1.30,1.33),(1.22,1.43),(.95,1.52),(.5,1.57),(0,1.585)],'c7 cap',T,96,h.e)
    seam=[tuple(T@Vector((1.285*math.sin(a),-1.285*math.cos(a),1.33))) for a in np.linspace(0,math.tau,48,endpoint=False)]
    tubes('crown seam',[(seam,[.028]*48)],'c7 cap',.012,h.e,closed=True,pad=.03,n=3)
    gb=[tuple(T@Vector((1.075*math.sin(a),-1.075*math.cos(a),.755))) for a in np.linspace(-1.75,1.75,30)]
    tubes('gold cap band',[(gb,[.052]*30)],'c7 gold',.012,h.e,pad=.03,n=3)
    v=[];f=[];na,nr=40,8
    for side in (0,1):
        for j in range(nr):
            u=j/(nr-1)
            for i in range(na):
                a=-1.35+2.7*i/(na-1);ca=max(0,math.cos(a*math.pi/2.7))
                r=1.02+u*(.06+.45*ca**.8);z=.715-u*(.04+.18*ca)-u*u*.04-side*.055
                v.append(tuple(T@Vector((r*math.sin(a),-r*math.cos(a),z))))
    for j in range(nr-1):
        for i in range(na-1):
            k=j*na+i;f.append([k,k+na,k+na+1,k+1]);k+=nr*na;f.append([k,k+1,k+na+1,k+na])
    for i in range(na-1):
        for j,s in ((0,1),(nr-1,0)):
            k=j*na+i;q=[k,k+1,k+1+nr*na,k+nr*na];f.append(q if s else q[::-1])
    for j in range(nr-1):
        for i,s in ((0,0),(na-1,1)):
            k=j*na+i;q=[k,k+na,k+na+nr*na,k+nr*na];f.append(q if s else q[::-1])
    mesh('visor',v,f,'c7 visor',h.e)
    # badge
    def bp(x,z,r=1.2): return tuple(T@Vector((x,-r-(z-1.1)*.55,z)))
    ring=[bp(.155*math.cos(a),1.15+.155*math.sin(a),1.25) for a in np.linspace(0,math.tau,24,endpoint=False)]
    tubes('badge ring',[(ring,[.055]*24)],'goldmetal',.012,h.e,closed=True,pad=.03,n=3)
    tubes('badge crown',[([bp(-.09,1.32,1.27),bp(0,1.42,1.29),bp(.09,1.32,1.27)],[.045,.05,.045])],'goldmetal',.012,h.e,pad=.03,n=3)
