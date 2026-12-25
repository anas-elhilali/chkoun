from sculpt import *
import sculpt as S
NAME='1 Fez Uncle'
def build():
    S.felt('c1 green','145f4b');S.felt('c1 red','c0202b');S.felt('c1 shirt','4a5468');S.newmat('c1 tassel','1d1c22',rough=.7,bump=.4,scale=30)
    SK='cf9466';sk=lin(SK)
    G=Garment([(255,200,52,44),(272,202,72,55),(300,204,82,66),(345,203,88,78),(400,200,94,88),(460,196,102,92),(520,191,110,94),(584,186,119,98)],droop=.1)
    G.build('djellaba','c1 green')
    G.ring('hem',583,.13,.05,'gold')
    G.strip('placket',[(-.12,582),(-.10,500),(-.08,400),(-.06,320),(-.05,292)],.12,.06,'gold')
    it=[]
    for i,py in enumerate((308,328,342,364)):
        c=G.pt(-.06,py,.07)
        for dx in (-.09,.09): it.append((c+A(dx,0,0),(.055,.045,.045)))
        it.append((c,(.08,.03,.028)))
    balls('frogs',it,'gold')
    G.stitch('stitching',[[(-.23,575),(-.2,480),(-.17,330)],[(.0,575),(-.0,480),(.02,330)],[(a,568) for a in np.linspace(.05,1.15,6)],[(a,568) for a in np.linspace(-1.2,-.28,6)],[(1.12,560),(1.1,430),(1.05,310)],[(-1.12,560),(-1.1,430),(-1.05,310)]],'stitch_gold')
    # hood lying on the shoulders
    pts=[W(199,296,.95),W(236,282,.86),W(276,268,.5),W(296,258,0),W(262,240,-.55),W(205,232,-.7),W(150,240,-.5),W(120,262,0),W(136,274,.5),W(166,286,.86)]
    q2=[W(200,284,.80),W(236,266,.72),W(268,250,.4),W(280,244,0),W(250,232,-.4),W(205,228,-.5),W(155,234,-.4),W(133,250,0),W(145,262,.4),W(170,272,.72)]
    tubes('hood',[(pts,[.08,.15,.2,.21,.2,.2,.2,.2,.18,.14]),(q2,[.06,.13,.17,.18,.18,.18,.18,.18,.16,.12])],'c1 green',.028,k=.05,closed=True)
    sculpt('shirt',lambda P:np.minimum(cone(P,W(203,300,.25),W(204,262,.3),.5,.43),tube(P,[W(170,258,.45),W(203,268,.78),W(238,258,.45)],.06)),W(140,310,-.4),W(265,215,1.1),.03,'c1 shirt')
    # arms: wrist lifted so the fingers reach the moustache
    sleeve('sleeve R',[W(142,286,.1),W(97,314,.3),W(90,322,.5),W(107,282,.85)],[.36,.37,.36,.25],'c1 green','gold',.1,wr=.012)
    hand('hand R',W(112,268,.92),W(128,232,1.0)-W(112,268,.92),A(.75,-.55,.1),.60,-1,(.55,.85,.95,1.0),.03,.45,.35,col=sk,arm=W(106,288,.85),fat=1.2)
    tubes('thread',[([W(146,221,1.25),W(158,219,1.2),W(172,217,1.1)],[.02,.018,.012])],'goldmetal',.008,pad=.03)
    sleeve('sleeve L',[W(272,290,.1),W(312,335,.05),W(318,360,0),W(304,408,-.1)],[.36,.35,.33,.24],'c1 green','gold',.1,wr=.012)
    hand('hand L',W(301,415,-.12),W(290,440,-.2)-W(301,415,-.12),(-1,0,0),.5,1,(.5,.6,.6,.6),.03,col=sk,fat=1.3)
    for n,x in (('R',157),('L',239)): sleeve('trouser '+n,[W(x,560,0),W(x,600,0),W(x,641,.0)],[.33,.31,.27],'navy')
    shoe('shoe R',foot(168,678,-.15,-48),1.08,.30,.44,'shoe_yellow','shoe_yellow');shoe('shoe L',foot(236,678,-.15,48),1.08,.30,.44,'shoe_yellow','shoe_yellow')
    h=Head((226,193),.35,.68,24,17,pitch=0,skin=SK,ex=.40,ez=.13,er=.25,jaw=.95,jawz=-.45,jawr=.72,cheek=.44,nose=(.25,.2,.19),nz=-.17,rednose=.75,blush=.45,stubble=.3,
        lidL=(-.05,-.05),lidR=(.02,.3),low=(.0,.1),gaze=(.55,.05),mouth=dict(x=.14,z=-.60,w=.36,c=.12,h=.16,t=.05,teeth=.45))
    h.strands('moustache',[(.02,-.40,.09),(.22,-.42,.15),(.45,-.42,.14),(.66,-.33,.09),(.78,-.20,.05),(.74,-.10,.03),(.66,-.12,.02)],'hair',.09,5,mirror=True)
    h.strands('brow R',[(-.68,.42,.05),(-.5,.50,.085),(-.3,.52,.085),(-.16,.46,.06)],'brow',.02,4)
    h.strands('brow L',[(.16,.60,.06),(.32,.68,.085),(.5,.66,.08),(.66,.54,.04)],'brow',.02,4)
    def region(P):   # hair behind the temples, with a sideburn
        x=np.abs(P[...,0]);front=(-.30+.0*x)-P[...,1]; low=-.45-P[...,2]
        return np.maximum(np.maximum(front,low),P[...,2]-.95)
    h.shell('hair',region,'hair',.10,extra=lambda P,d:d+.022*np.sin(P[...,2]*16+P[...,1]*9))
    # fez sits on the head pivot
    T=Matrix.Translation((0,.02,.60))@Matrix.Rotation(math.radians(-5),4,'X')
    lathe('fez',[(0,.02),(.86,.02),(.93,.0),(.96,.03),(.955,.08),(.75,1.16),(.735,1.21),(.70,1.235),(.6,1.24),(0,1.25)],'c1 red',T,96,h.e)
    L=h.w2l;top=T@Vector((0,0,1.25))
    a=[np.array(top),np.array(top)+A(-.35,.15,.12),np.array(top)+A(-.78,.25,.02),np.array(top)+A(-1.0,.28,-.28)]
    tubes('tassel cord',[(a,[.05,.07,.08,.09])],'c1 tassel',.018,h.e)
    k=a[-1];balls('tassel knot',[(k,(.12,.12,.10))],'c1 tassel',h.e)
    rng=np.random.default_rng(1);S1=[]
    for i in range(16):
        t=i/16*math.tau;o=A(math.cos(t),math.sin(t),0);r=.05+.05*(i%2);S1.append(([k+o*r,k+o*(r+.06)+A(-.03,0,-.3),k+o*(r+.10)+A(-.08,0,-.66-rng.uniform(0,.07))],[.045,.05,.035]))
    tubes('tassel',S1,'c1 tassel',.018,h.e)
