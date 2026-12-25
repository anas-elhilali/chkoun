from sculpt import *
import sculpt as S
NAME='2 Hoops Girl'
def puff(name,px,py,d,r,seed):
    c=W(px,py,d);rng=np.random.default_rng(seed)
    ax=unit(rng.normal(size=3)*np.array([.6,.5,.6])+np.array([0,-1.0,.25]));u=unit(np.cross(ax,(.3,.2,1)));v=np.cross(ax,u)
    R=np.stack([u,v,ax]).astype(np.float32)
    def fn(P):
        q=(P-c)@R.T;l=np.linalg.norm(q,axis=-1)
        an=np.arctan2(q[...,1],q[...,0]);pol=np.arccos(np.clip(q[...,2]/np.maximum(l,1e-6),-1,1))
        g=np.abs(np.sin(an*1.5+pol*2.6+seed));e=np.minimum(1,pol*3)
        return l-r+.050*(1-g)**2.2*e-.005*np.sin(an*12+pol*20.8)*e
    sculpt(name,fn,c-r-.06,c+r+.06,.016,'c2 hair',relax=2)
def build():
    S.felt('c2 mustard','d9a520');S.felt('c2 wine','6e2030');S.felt('c2 charcoal','343740');S.felt('c2 red','a8242c',bump=.3,sheen=.1)
    S.newmat('c2 hair','1d181c',rough=.7,sheen=.1,bump=.12,scale=26);S.felt('c2 bag','6a2430',rough=.6,bump=.25)
    SK='b8734a';sk=lin(SK)
    G=Garment([(243,497,32,20),(255,490,52,32),(285,492,50,34),(320,488,44,31),(350,485,52,34),(390,478,66,40),(445,470,78,46)],tilt=.25,slit=(-.72,372,.11))
    G.build('tunic','c2 mustard')
    G.ring('neckline',245,.09,.05,'c2 wine',.005)
    G.ring('hem',440,.14,.05,'c2 wine',.004)
    for s,n in ((1,'a'),(-1,'b')):
        G.strip('slit trim '+n,[(-.72+s*(float(G.gap(p))+.035),p) for p in (371,385,400,415,430,443)],.075,.05,'c2 wine',off=.008)
    G.stitch('stitching',[[(a,430) for a in np.linspace(-.5,1.5,8)]],'stitch_gold')
    # chest and neck
    sculpt('neck',lambda P:smin(cone(P,W(486,205,.15),W(491,252,.05),.16,.19),ell(P,W(492,262,0),(.32,.2,.16)),.12),W(440,185,-.4),W(550,285,.5),.02,'skin',colfn=lambda v:np.tile(sk,(len(v),1)))
    # bag strap, bag
    G.across('strap',[(447,240),(468,268),(490,305),(510,345),(533,385)],.11,.05,'c2 wine',.04)
    M=Matrix.Translation(Vector([float(i) for i in W(550,413,.52)]))@Matrix.Rotation(math.radians(8),4,'Y')
    sculpt('bag',lambda P:smax(box(P,(0,0,-.02),(.28,.17,.34),.15),ell(P,(0,0,.03),(.33,.24,.46)),.05),(-.36,-.25,-.42),(.36,.25,.4),.014,'c2 bag',M=M)
    sculpt('bag flap',lambda P:smax(smax(box(P,(0,-.04,.12),(.295,.18,.23),.13),ell(P,(0,0,.12),(.33,.27,.3)),.04),-(P[...,2]-.0+.1*(1-(P[...,0]/.28)**2)),.03),(-.36,-.3,-.2),(.36,.2,.42),.012,'c2 bag',M=M)
    balls('bag stud',[(np.array(M@Vector((.03,-.235,-.02))),(.05,.03,.05))],'goldmetal')
    balls('strap ring',[(np.array(M@Vector((-.17,-.1,.31))),(.07,.07,.07))],'c2 bag')
    # arms
    sleeve('sleeve R',[W(462,256,.0),W(420,268,.02),W(386,298,.08),W(393,328,.22),W(411,343,.34)],[.19,.23,.19,.16,.14],'c2 mustard','c2 wine',.15,vox=.022)
    hand('hand R',W(413,343,.38),(1,-.05,-.22),(.1,1,0),.64,1,(.18,.22,.28,.34),.11,.3,.7,col=sk,arm=W(398,333,.28),fat=1.02)
    sleeve('sleeve L',[W(510,256,0),W(540,280,0),W(553,322,-.05),W(563,376,.0)],[.19,.21,.17,.14],'c2 mustard','c2 wine',.15,vox=.022)
    hand('hand L',W(564,385,.0),(-.05,0,-1),(-1,.1,0),.46,1,(.4,.45,.45,.45),.03,col=sk,fat=1.05)
    # legs
    sculpt('hips',lambda P:ell(P,W(478,432,0),(.55,.32,.3)),W(415,395,-.4),W(545,470,.4),.025,'c2 charcoal')
    sleeve('leg straight',[W(453,430,-.02),W(456,475,-.03),W(461,520,-.03),W(472,612,-.03)],[.27,.23,.19,.155],'c2 charcoal',vox=.022)
    sleeve('leg bent',[W(505,430,.02),W(522,474,.2),W(524,508,.3),W(484,546,.32),W(441,585,.28)],[.27,.21,.18,.15,.14],'c2 charcoal',vox=.022)
    for n,a,b in (('a',W(471,600,-.03),W(472,652,-.03)),('b',W(447,579,.28),W(420,606,.26))):
        sculpt('ankle '+n,lambda P:cone(P,a,b,.1,.085),np.minimum(a,b)-.15,np.maximum(a,b)+.15,.016,'skin',colfn=lambda v:np.tile(sk,(len(v),1)))
    shoe('shoe flat',foot(456,678,-.1,68),.82,.21,.34,'c2 red')
    yd=Vector((-.16,0,1)).normalized();zd=Vector((.85,-.52,.136));zd=(zd-yd*zd.dot(yd)).normalized()
    M=Matrix((yd.cross(zd),yd,zd)).transposed().to_4x4();M.translation=Vector([float(i) for i in W(407,590,.28)])
    shoe('shoe toe',M,.84,.21,.34,'c2 red')
    # head
    h=Head((486,175),.22,.60,22,14,skin=SK,ex=.43,ez=.14,er=.285,jaw=.84,jawz=-.44,jawr=.64,cheek=.42,nose=(.17,.16,.14),nz=-.17,blush=.55,rednose=.35,
        lidL=(.28,.3),lidR=(.38,.35),low=(-.08,.22),gaze=(.55,.0),lash=True,lips='8e3a30',mouth=dict(x=.05,z=-.52,w=.45,c=.19,h=.28,t=.02,teeth=.5,both=True))
    h.strands('brow R',[(-.70,.47,.03),(-.54,.58,.06),(-.34,.59,.065),(-.18,.50,.04)],'brow',.012,3)
    h.strands('brow L',[(.18,.54,.04),(.34,.66,.065),(.52,.68,.06),(.70,.58,.03)],'brow',.012,3)
    def region(P):
        x=P[...,0];y=P[...,1];z=P[...,2]
        line=np.interp(x,[-1.2,-.9,-.6,-.2,.2,.42,.7,.9,1.2],[.15,.45,.78,.9,.97,.98,.8,.5,.3])
        front=np.maximum(line-z,y-.35)
        back=np.maximum(.2-y,-.38-z)
        return np.minimum(front,back)
    h.shell('hair cap',region,'c2 hair',.09,extra=lambda P,d:d+.018*np.abs(np.sin((P[...,0]*.8+P[...,2])*11+P[...,1]*4)))
    # side swept fringe: locks from the parting down to the left temple
    L=[]
    def lk(pts,r):
        p=[]
        for x,z,off in pts: p.append((x,float(np.atleast_1d(h.sy(x,z))[0])-off,z))
        L.append((p,r))
    lk([(.42,1.02,.05),(.1,1.02,.16),(-.34,.94,.16),(-.74,.70,.13),(-.96,.34,.07)],[.09,.18,.18,.12,.04])
    lk([(.40,1.08,.05),(.05,1.16,.14),(-.4,1.10,.16),(-.78,.88,.14),(-1.0,.58,.08)],[.1,.2,.21,.16,.05])
    lk([(.40,1.04,.05),(.24,.92,.13),(-.02,.85,.12),(-.32,.81,.08)],[.08,.11,.085,.025])
    lk([(.46,1.0,.05),(.66,.90,.13),(.86,.68,.1),(.98,.44,.04)],[.09,.14,.1,.04])
    for i,(p,r) in enumerate(L):
        p=np.array(p);tubes('fringe %d'%i,[(p,r)],'c2 hair',.016,h.e,extra=lambda P,d:d+.009*np.abs(np.sin((P[...,2]*.9-P[...,0]*.35)*26)),pad=.06)
    # curly tendrils by the ears
    def curl(name,px,d,amp,rad):
        q=spline([W(a,b,d) for a,b in px],14);t=np.linspace(0,1,len(q))
        T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
        U=np.cross(T,(0,1,0));U/=np.linalg.norm(U,axis=1)[:,None]+1e-9;V=np.cross(T,U)
        L=[]
        for k in range(3):   # three locks twisted into one soft curl
            ph=t*math.tau*1.3+k*math.tau/3;tp=np.interp(t,[0,.35,.8,1],[.9,1,.7,.15])
            L.append((q+rad*.42*tp[:,None]*(np.cos(ph)[:,None]*U+np.sin(ph)[:,None]*V),list(rad*.72*tp)))
        tubes(name,L,'c2 hair',.011,n=1)
    curl('tendril R',[(412,122),(396,142),(392,164),(380,180),(376,197),(384,210),(393,204)],.3,.05,.078)
    curl('tendril R2',[(410,136),(403,158),(408,178),(402,192)],.42,.028,.05)
    curl('tendril L',[(508,118),(522,132),(526,148),(539,155),(544,168),(536,176)],.22,.035,.072)
    curl('curl top',[(488,98),(504,103),(518,109),(526,100),(518,94)],.45,.008,.07)
    # updo: grooved puffs
    P=[(416,54,.02,.33),(381,66,.03,.30),(449,68,-.02,.29),(360,95,.0,.30),(395,88,-.15,.34),(432,85,-.2,.34),(362,127,-.05,.27),(374,152,-.02,.22),
       (398,46,-.12,.24),(437,50,-.18,.23),(465,93,-.25,.25),(352,110,-.15,.2),(385,118,-.25,.3),(372,75,-.2,.24),(415,70,.14,.22)]
    for i,(a,b,d,r) in enumerate(P): puff('puff %d'%i,a,b,d,r,i+3)
    # headband
    p=[W(383,118,.0),W(387,105,.34),W(396,90,.48),W(411,79,.54),W(431,71,.52),W(450,68,.42),W(464,73,.2),W(472,86,-.15)]
    tubes('headband',[(p,[.05,.065,.08,.085,.085,.08,.065,.05])],'c2 red',.012)
    # ears' hoops
    for n,(px,py,d) in (('R',(420,220,.4)),('L',(524,188,.12))):
        c=W(px,py,d);pts=[c+A(math.sin(t)*.105*.95,math.sin(t)*.04,math.cos(t)*.125) for t in np.linspace(0,math.tau,24,endpoint=False)]
        tubes('hoop '+n,[(pts,[.032]*24)],'goldmetal',.008,closed=True,pad=.04,n=3)
