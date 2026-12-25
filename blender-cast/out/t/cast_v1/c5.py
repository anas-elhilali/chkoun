from sculpt import *
import sculpt as S
NAME='5 Grandma'
def build():
    S.felt('c5 teal','2a8f92');S.felt('c5 violet','564c7a');S.felt('c5 sand','dcb77c',bump=.3,mott=.06);S.felt('c5 grey','b9b2aa')
    S.felt('c5 pants','443c63')
    SK='c08a68';sk=np.array(lin(SK));flat=lambda v:np.tile(sk,(len(v),1))
    # ---- dress
    G=Garment([(290,1230,45,36),(312,1232,72,50),(360,1238,80,56),(402,1242,80,58),(440,1242,92,66),(520,1242,112,76),(590,1242,122,82)],droop=.1,folds=(.055,9),slit=(0,422,.085))
    G.build('dress','c5 violet')
    sculpt('chest',lambda P:smin(cone(P,W(1231,300,0),W(1236,355,0),.5,.55),cone(P,W(1236,360,0),W(1242,420,0),.55,.55),.2),W(1150,240,-.8),W(1325,480,.8),.035,'c5 violet')
    G.ring('hem',588,.13,.05,'c5 sand')
    for s_ in (-1,1):
        py=np.linspace(422,587,40);th=s_*(G.gap(py)+.045);G.strip('front trim %d'%s_,np.stack([th,py],1),.075,.045,'c5 sand')
    G.ring('belt',408,.17,.08,'c5 sand',.035)
    c=G.pt(0,408,.13)
    a=np.linspace(0,math.tau,25)[:-1]
    tubes('buckle',[([c+A(.17*np.sign(math.cos(t))*abs(math.cos(t))**.7,0,.11*np.sign(math.sin(t))*abs(math.sin(t))**.7) for t in a],[.038]*24)],'goldmetal',.012,closed=True)
    balls('buckle boss',[(c+A(0,.03,0),(.13,.05,.075))],'c5 sand')
    G.strip('placket',[(0,292),(0,320),(0,350),(0,400)],.10,.045,'c5 violet',off=.01)
    for s_ in (-1,1): G.strip('placket trim %d'%s_,[(s_*.085,294),(s_*.085,348),(s_*.085,398)],.022,.02,'c5 sand',off=.035)
    balls('buttons',[(G.pt(0,py,.085),(.062,.045,.062)) for py in (320,338)],'goldmetal')
    st=[]
    for s_ in (-1,1):
        py=np.linspace(425,575,20);st.append(list(zip(s_*(G.gap(py)+.13),py)))
        st.append([(s_*t,574) for t in np.linspace(.2,1.45,10)])
    G.stitch('stitching',st,'stitch_gold')
    # ---- legs and shoes
    for n,x in (('R',1198),('L',1275)):
        sleeve('trouser '+n,[W(x,540,0),W(x,595,0),W(x,648,.0)],[.27,.265,.24],'c5 pants')
    shoe('shoe R',foot(1201,678,-.2,-38),.88,.30,.47,'shoe_yellow','c5 sand');shoe('shoe L',foot(1272,678,-.2,38),.88,.30,.47,'shoe_yellow','c5 sand')
    # ---- head
    h=Head((1228,228),.35,.64,-6,-13,skin=SK,ex=.43,ez=.14,er=.25,jaw=.92,jawz=-.42,jawr=.70,cheek=.46,ears=False,nose=(.21,.19,.18),nz=-.18,rednose=.7,blush=.8,
        lidL=(.34,.22),lidR=(.34,.22),low=(-.08,.12),gaze=(.62,.02),lash=True,wrinkle=.026,mouth=dict(x=.02,z=-.58,w=.40,c=.16,h=0,t=.02))
    h.strands('brow R',[(-.74,.50,.03),(-.6,.61,.07),(-.4,.65,.075),(-.2,.57,.035)],'whitehair',.04,5,spread=.7)
    h.strands('brow L',[(.2,.57,.035),(.4,.65,.075),(.6,.61,.07),(.74,.50,.03)],'whitehair',.04,5,spread=.7)
    def opening(x,z): return np.sqrt((x/.97)**2+((z+.08)/1.08)**2)
    def region(P):
        x=P[...,0];y=P[...,1];z=P[...,2]
        face=smax((opening(x,z)-1)*.9,y-.0,.06)          # <0 inside the face window
        return smax(-face,-.95-z,.1)
    def folds(P,d):
        x=P[...,0];y=P[...,1];z=P[...,2]
        k=np.clip((opening(x,z)-1.05)*3+np.clip(y+.1,0,1)*3,0,1)
        return d+.035*np.sin((z-.55*x+.25*y)*13)*k
    def shellfn(P):
        dome=smin(ell(P,(0,.12,.45),(1.20,1.15,1.20)),ell(P,(0,.15,-.2),(1.14,1.05,.95)),.3)
        dome=smin(dome,ell(P,(.12,.3,1.0),(.95,.95,.72)),.2)
        return folds(P,smax(dome,region(P),.07))
    sculpt('scarf head',shellfn,(-1.5,-1.4,-1.3),(1.5,1.5,1.9),.024,'c5 teal',h.e)
    def arc(a0,a1,rx,rz,cz,y0,y1,n=9):
        pts=[]
        for t in np.linspace(0,1,n):
            a=math.radians(a0+(a1-a0)*t);x=rx*math.sin(a);z=cz+rz*math.cos(a);pts.append((x,y0+(y1-y0)*math.sin(math.pi*t),z))
        return pts
    def fold(name,pts,r):
        n=len(pts);rr=[r*(.45+.55*math.sin(math.pi*(i+.5)/n)**.5) for i in range(n)]
        tubes(name,[(pts,rr)],'c5 teal',.022,h.e)
    fold('fold rim',arc(-132,132,1.04,1.19,-.06,-.42,-.80,13),.15)
    fold('fold 2',arc(-112,100,1.05,1.0,.40,-.25,-.55),.17)
    fold('fold 3',arc(-95,120,1.00,.90,.70,-.05,-.20),.17)
    fold('fold 4',arc(-60,128,.85,.72,.98,.15,.20),.16)
    gy=[]
    for a in np.linspace(-58,58,11):
        a=math.radians(a);x=.90*math.sin(a);z=-.08+1.08*math.cos(a);gy.append((x,z))
    tubes('under scarf',[(h.on(gy,.08),[.03]+[.08]*9+[.03])],'c5 grey',.014,h.e)
    # wrap round the neck
    def ring(name,pts,r,closed=True):
        tubes(name,[([W(*p) for p in pts],[r]*len(pts))],'c5 teal',.025,closed=closed)
    sculpt('neck wrap',lambda P:smin(cone(P,W(1236,262,.1),W(1238,295,.15),.50,.60),ell(P,W(1238,288,.1),(.72,.55,.31)),.2),W(1140,230,-.8),W(1335,350,1.0),.03,'c5 teal')
    ring('wrap 1',[(1176,262,.2),(1190,284,.75),(1222,289,.92),(1265,283,.85),(1300,266,.55),(1312,250,.1),(1260,246,-.4),(1200,250,-.3)],.14)
    ring('wrap 2',[(1180,288,.3),(1198,299,.7),(1232,308,.82),(1280,303,.7),(1316,290,.35),(1315,272,-.2),(1240,270,-.5),(1180,272,-.1)],.12)
    ring('wrap 3',[(1167,268,.25),(1180,300,.55),(1205,304,.66)],.085,False)
    # tail hanging behind the viewer's right shoulder
    P_=spline([W(1295,262,.0),W(1328,295,-.05),W(1345,335,-.2),W(1346,375,-.2),W(1352,416,-.15)],10);n=len(P_)
    ribbon('scarf tail',P_,np.tile((0,-1,0),(n,1)),np.interp(np.linspace(0,1,n),[0,.3,.8,1],[.45,.55,.40,.22]),.13,'c5 teal')
    for off in (-.1,.08):
        q=P_[8:-3]+np.array((off,-.09,0));tubes('tail fold %d'%int(off>0),[(q[::4],[.045]*len(q[::4]))],'c5 teal',.016)
    # ---- glasses, low on the nose
    a=np.linspace(0,math.tau,33)[:-1]
    for i,sg in enumerate((-1,1)):
        cx,cz,y=sg*.45,-.10,-1.17
        tubes('lens %d'%i,[([(cx+.26*math.cos(t),y+.10*(math.cos(t)*sg)**2*(math.cos(t)*sg>0),cz+.20*math.sin(t)) for t in a],[.022]*32)],'goldmetal',.011,h.e,closed=True)
        tubes('arm %d'%i,[([(sg*.71,-1.07,cz+.03),(sg*.93,-.72,cz+.09),(sg*1.04,-.3,cz+.14),(sg*1.0,.0,cz+.14)],[.026]*4)],'goldmetal',.011,h.e)
    tubes('bridge',[([(-.19,-1.18,-.06),(-.09,-1.27,-.01),(.0,-1.29,.0),(.09,-1.27,-.01),(.19,-1.18,-.06)],[.025]*5)],'goldmetal',.01,h.e)
    # ---- raised arm (viewer's left)
    sleeve('sleeve R',[W(1180,312,0),W(1152,345,.35),W(1143,368,.55),W(1151,326,.95),W(1161,281,1.18)],[.34,.31,.27,.21,.18],'c5 violet','c5 sand',.14,wr=.008,stitch='stitch_gold')
    hand('hand R',W(1164,275,1.22),(.30,-.12,.95),(.80,-.55,-.18),.78,1,(.0,1.05,1.2,1.3),.0,.5,.55,col=sk,arm=W(1160,289,1.17),fat=1.2)
    # ---- arm across the belly
    sleeve('sleeve L',[W(1282,315,0),W(1312,345,.2),W(1318,374,.48),W(1280,384,.75),W(1214,373,.82)],[.34,.33,.30,.23,.20],'c5 violet','c5 sand',.14,wr=.008,stitch='stitch_gold')
    hand('hand L',W(1208,373,.82),(-1,-.05,.02),(0,.75,.3),.6,1,(.3,.45,.55,.65),.03,.45,.55,col=sk,arm=W(1222,374,.8),fat=1.25)
