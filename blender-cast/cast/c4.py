from sculpt import *
import sculpt as S
NAME='4 Shrugging Boy'
def build():
    S.felt('c4 red','c22a28');S.felt('c4 green','1f6b50');S.felt('c4 pants','2f3540');S.felt('c4 cap','2c6a78')
    S.felt('c4 white','cdc5b8',bump=.2,sheen=.1,mott=.04);S.felt('c4 sole','c6bcab',bump=.15,mott=.04);S.felt('c4 lace','bdb4a5',bump=.15,mott=.04);S.felt('c4 cream','e8dfcb',bump=.2)
    S.newmat('c4 curl','2a1c17',rough=.7,sheen=.1,bump=.12,scale=26)
    SK='c98558';sk=np.array(lin(SK));flat=lambda v:np.tile(sk,(len(v),1))
    # ---- torso
    G=Garment([(228,978,36,28),(243,975,66,40),(262,977,57,41),(285,978,50,39),(340,970,54,39),(405,955,67,44)],tilt=.15)
    G.build('shirt','c4 red')
    G.ring('hem',401,.11,.05,'c4 green')
    sculpt('shoulders',lambda P:smin(cone(P,W(942,252,0),W(1012,247,0),.24,.24),cone(P,W(976,250,0),W(979,232,.05),.30,.2),.15),W(900,200,-.45),W(1055,290,.45),.02,'c4 red')
    # collar
    c=[(952,233,.22),(960,247,.44),(978,254,.52),(998,245,.46),(1006,228,.25),(1000,218,.0),(975,220,-.08),(955,225,.0)]
    tubes('collar',[([W(*p) for p in c],[.052]*8)],'c4 green',.016,closed=True)
    sculpt('neck',lambda P:cone(P,W(977,250,.08),W(983,212,.16),.21,.19),W(945,180,-.2),W(1015,280,.5),.02,'skin',colfn=flat)
    # star lying on the shirt
    cx,cy,R=1001,289,18
    v=[(cx+R*math.sin(math.tau*i/5),cy-R*math.cos(math.tau*i/5)) for i in range(5)]
    path=[]
    for i in range(5):
        a,b=np.array(v[(2*i)%5]),np.array(v[(2*i+2)%5])
        path+=[a+(b-a)*t for t in np.linspace(0,1,14)[:-1]]
    th=[(G.th(a,b),b) for a,b in path]
    ribbon('star',np.array([G.pt(t,b,.012) for t,b in th]),np.array([G.n(t,b) for t,b in th]),.042,.022,'c4 green',True)
    # ---- arms
    sleeve('sleeve R',[W(950,250,.02),W(928,268,.1),W(913,298,.17)],[.23,.21,.175],'c4 red','c4 green',.1,vox=.018)
    sleeve('sleeve L',[W(1005,250,.02),W(1028,264,.1),W(1044,291,.17)],[.23,.21,.175],'c4 red','c4 green',.1,vox=.018)
    for n,pts in (('R',[(920,285,.14),(906,336,.22),(903,338,.25),(884,296,.52)]),('L',[(1038,280,.14),(1041,335,.22),(1043,337,.25),(1056,302,.52)])):
        a,b,c_,d=[W(*p) for p in pts]
        sculpt('arm '+n,lambda P,a=a,b=b,d=d:smin(cone(P,a,b,.145,.12),cone(P,b,d,.125,.085),.07),np.minimum.reduce([a,b,d])-.25,np.maximum.reduce([a,b,d])+.25,.016,'skin',colfn=flat)
    hand('hand R',W(885,295,.52),(-1,-.1,.02),(.12,-.62,.77),.62,1,(.1,.13,.18,.24),.17,.2,.85,col=sk,fat=1.12)
    hand('hand L',W(1055,301,.52),(1,-.1,-.22),(-.1,-.62,.78),.62,-1,(.1,.13,.18,.24),.17,.2,.85,col=sk,fat=1.12)
    # ---- legs
    la=[W(933,405,-.02),W(938,440,-.03),W(942,470,-.05)];lb=[W(982,405,.0),W(990,440,.06),W(995,470,.12)]
    sculpt('hips',lambda P:smin(smin(tube(P,la,[.30,.275,.235]),tube(P,lb,[.30,.275,.235]),.12),ell(P,W(958,402,0),(.54,.36,.24)),.15),W(890,365,-.6),W(1035,500,.6),.022,'c4 pants')
    sleeve('leg straight',[W(933,405,-.02),W(942,470,-.05),W(953,545,-.08),W(967,628,-.05)],[.28,.235,.21,.18],'c4 pants',vox=.022)
    sleeve('leg crossed',[W(982,405,.0),W(995,470,.12),W(994,508,.2),W(960,545,.3),W(913,595,.32)],[.28,.235,.215,.195,.17],'c4 pants',vox=.022)
    for n,a,b,r in (('s',(965,610,-.05),(968,648,-.05),.11),('c',(925,583,.32),(915,599,.35),.09)):
        sculpt('sock '+n,lambda P,a=a,b=b,r=r:cone(P,W(*a),W(*b),r,r),np.minimum(W(*a),W(*b))-.2,np.maximum(W(*a),W(*b))+.2,.016,'c4 white')
    shoe('shoe straight',foot(945,678,-.12,56),.83,.25,.44,'c4 white','c4 sole','lace','c4 lace')
    # shoe standing on its toe, sole toward viewer's left
    toe=unit((.40,-.10,-.91));up=np.array((.85,.34,.40));up=unit(up-toe*(up@toe));Y=-toe;X=np.cross(Y,up)
    M=Matrix(((X[0],Y[0],up[0]),(X[1],Y[1],up[1]),(X[2],Y[2],up[2]))).to_4x4();M.translation=Vector([float(i) for i in W(889,596,.36)])
    shoe('shoe toe',M,.88,.24,.42,'c4 white','c4 sole','lace','c4 lace')
    # ---- head
    h=Head((991,189),.3,.56,25,17,skin=SK,ex=.43,ez=.13,er=.27,jaw=.82,jawz=-.45,jawr=.66,cheek=.40,nose=(.21,.19,.18),nz=-.17,rednose=.55,blush=.55,
        lidL=(.25,.3),lidR=(.3,.3),low=(-.05,.15),gaze=(.62,.0),mouth=dict(x=.05,z=-.56,w=.46,c=.17,h=.2,t=.05,teeth=.55))
    h.strands('brow R',[(-.72,.46,.04),(-.55,.52,.075),(-.36,.58,.08),(-.18,.66,.05)],'brow',.03,4)
    h.strands('brow L',[(.16,.70,.05),(.34,.66,.08),(.52,.60,.075),(.70,.48,.035)],'brow',.03,4)
    def region(P):
        x=np.abs(P[...,0]);front=np.minimum(.25-P[...,1],(.56-P[...,2]))
        sideburn=np.sqrt(((x-.93)/.13)**2+((P[...,1]+.02)/.2)**2+((P[...,2]-.22)/.42)**2)*.13-.13
        back=smax(-.55-P[...,2],P[...,2]-1.05,.05)
        r=np.maximum(np.maximum(-(P[...,1]-.28),-.55-P[...,2]),-9)
        nape=smax(.25-P[...,1],-.55-P[...,2],.05)
        sides=smax(smax(.80-x,-.15-P[...,1],.05),-.12-P[...,2],.05)
        top=smax(.93-P[...,2],-.95-P[...,1],.05)
        return np.minimum(np.minimum(nape,sides),np.minimum(top,sideburn))
    h.shell('hair',region,'c4 curl',.09)
    # curls
    rng=np.random.default_rng(7);paths=[];blobs=[]
    def curl(c,n,r,tr):
        n=unit(n);u=unit(np.cross(n,(.3,.2,1)));w=np.cross(n,u);a0=rng.uniform(0,6.3);pts=[]
        for k in range(9):
            a=a0+k/8*4.3;q=r*(1-.45*k/8);pts.append(np.array(c)+u*math.cos(a)*q+w*math.sin(a)*q+n*.045*k/8)
        paths.append((pts,[tr*.8,tr,tr*1.05,tr*1.05,tr,tr*.92,tr*.8,tr*.6,tr*.3]))
    for x,y,z in ((-.82,-.48,.72),(-.62,-.66,.86),(-.38,-.77,.95),(-.1,-.8,.99),(.18,-.8,.99),(.46,-.72,.96),(.7,-.56,.87),(.86,-.38,.74),
                  (-.98,-.3,.62),(-1.04,0,.52),(-1.1,.28,.3),(-.98,.45,.02),(-1.02,.1,.82),(-.92,-.42,.36),(-.86,.55,-.22),(-1.05,.42,.55),
                  (.98,-.22,.56),(1.02,.15,.45),(1.02,.4,.12),(.85,.6,-.2),(-.6,.8,-.3),(0,.95,-.3),(.6,.8,-.3),(-.75,.72,.2),(.75,.72,.2),(0,1.05,.1),(-.4,.98,.35),(.4,.98,.35),(.9,-.4,.3)):
        c=np.array((x,y,z))*(1.02 if y<-.3 else 1.04);curl(c*1.03+rng.uniform(-.02,.02,3),(x,y,z-.2),.135,.112);blobs.append((c,.14))
    tubes('curls',paths,'c4 curl',.018,h.e,pad=.04,n=2)
    # ---- cap (turned further than the head)
    T=Matrix.Translation((0,.08,.84))@Matrix.Rotation(math.radians(38),4,'Z')@Matrix.Rotation(math.radians(-9),4,'X')
    def crown(P):
        d=smin(ell(P,(0,0,.08),(1.13,1.13,.92)),ell(P,(0,-.25,.25),(.9,.9,.76)),.2)
        d=smax(d,-.0-P[...,2],.05)
        ang=np.arctan2(P[...,0],-P[...,1]);seam=np.abs((ang/(math.tau/6))-np.round(ang/(math.tau/6)))*(math.tau/6)*np.hypot(P[...,0],P[...,1])
        return d+.018*np.exp(-(seam/.02)**2)
    sculpt('cap crown',crown,(-1.25,-1.3,-.08),(1.25,1.25,1.15),.022,'c4 cap',h.e,M=T)
    def brim(P):
        x=P[...,0];y=P[...,1];z=P[...,2]-(.07-.20*(x/.9)**2+.04*(-y-1.0))
        d2=(np.sqrt((x/.92)**2+((y+.62)/1.24)**2)-1)*.9
        d2=smax(d2,y+.75,.08)
        return smax(d2,np.abs(z)-.062,.055)
    sculpt('cap brim',brim,(-1.0,-1.98,-.35),(1.0,-.65,.35),.02,'c4 cap',h.e,M=T)
    def Tp(p): return np.array(T@Vector(p))
    a=np.linspace(0,math.tau,49)
    tubes('cap band',[([Tp((1.08*math.sin(t),-1.09*math.cos(t),.05)) for t in a[:-1]],[.05]*48)],'c4 cap',.02,h.e,closed=True)
    balls('curl cores',blobs,'c4 curl',h.e)
    def onc(ang,z,off):
        a=math.radians(ang);k=math.sqrt(max(0,1-((z-.08)/.92)**2))
        return Tp((1.13*k*math.sin(a),-1.13*k*math.cos(a)-off,z))
    balls('cap badge',[(onc(-38,.55,.02),(.17,.12,.16))],'c4 cream',h.e)
    balls('cap button',[(onc(-42,.90,.02),(.15,.15,.11))],'c4 cream',h.e)
