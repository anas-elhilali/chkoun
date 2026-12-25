from kit import *
SK='9a5f3d'
def soft_elbow(half=.13):
    """the kit's sleeve weights with a wider blend at the elbow, so a bent sleeve rounds off instead of folding into points (this build only)"""
    import kit
    plain=kit.w_arm
    def w_arm(s,spread=0):
        base=plain(s,spread);n='Left' if s>0 else 'Right';sh,d=armline(s,spread);sh=Vector(sh)*U;d=Vector(d)
        def f(p):
            w=dict(base(p));b=ss(UP*U-half,UP*U+half,(p-sh).dot(d));t=w.get(n+'UpperArm',0)+w.get(n+'LowerArm',0)
            if t:w[n+'UpperArm']=t*(1-b);w[n+'LowerArm']=t*b
            return w
        return f
    kit.w_arm=w_arm
def build():
    soft_elbow()
    crease=S.crease;S.crease=lambda *a,**k:crease(*a,**k)*.3      # deep sleeve folds turn ragged at game triangle counts
    for n,h,k in (('c6 cream','cfc5b4','felt'),('c6 blue','2c679b','felt'),('c6 scarf','215688','felt'),('c6 trim','255f92','felt'),('c6 trouser','245377','felt'),
                  ('c6 sneaker','285474','leather'),('c6 pom','e8b630','felt'),('c6 button','dca433','felt'),('c6 frame','17161a','gloss'),('c6 beard','1d1a1d','hair')): mat(n,h,k)
    c=load('6 Beard Guy')
    head(c,.64,1.05,tris=5300,skip=('pompon',),budget={'eye':1.7,'crown':1.8})
    # pompon: the line-up one is 130 loose balls, too heavy to thin out; one lumpy ball in the same place
    k=.64/1.05**.5;T=Matrix.Translation((.02,.08,-.03))@Matrix.Rotation(math.radians(-9),4,'X')
    pc=np.array((0,-.03,4.5+.98*k))+k*np.array(T@Vector((.17,-.02,1.70)));R=.245*k
    with part(w_head,500):
        sculpt('pompon',lambda P:np.linalg.norm(P-pc.astype(np.float32),axis=-1)-R-.028*np.sin(P[...,0]*48)*np.sin(P[...,1]*48)*np.sin(P[...,2]*48),pc-R-.1,pc+R+.1,.016,'c6 pom',relax=1)
    # ---------- cardigan
    with part(w_robe,2200):
        G=garment([(4.50,.42,.34),(4.30,.72,.48),(3.90,.83,.60),(3.30,.89,.67),(2.85,.83,.66),(2.42,.76,.63)],droop=.05)
        G.build('cardigan','c6 cream')
        G.ring('hem roll',Z(2.45),.10,.05,'c6 cream');G.ring('hem line',Z(2.50),.03,.05,'c6 trim',.012);G.ring('hem line 2',Z(2.40),.035,.05,'c6 trim',.014)
        P=lambda pts:[(1000+100*x,Z(z)) for x,z in pts]
        G.across('placket',P([(-.01,4.3),(.04,4.0),(.09,3.6),(.11,3.1),(.10,2.75),(.08,2.44)]),.085,.05,'c6 trim',.012)
        G.across('placket line',P([(.14,4.3),(.19,4.0),(.24,3.6),(.26,3.1),(.25,2.75),(.23,2.44)]),.03,.05,'c6 trim',.012)
        G.across('side trim',P([(-.48,3.13),(-.55,2.96),(-.58,2.80),(-.58,2.62),(-.55,2.46)]),.055,.05,'c6 trim',.016)
        for i,(x,z) in enumerate(((.09,3.74),(.11,3.43),(.12,3.12))):
            with part(w_robe,130):balls('button %d'%i,[(G.pt(G.th(1000+100*x,Z(z)),Z(z),.06),(.078,.052,.078))],'c6 button')
    with part(w_neck,120):
        c_=lin(SK);sculpt('neck',lambda P:cone(P,(0,.05,4.2),(0,0,4.78),.36,.33),(-.45,-.4,3.95),(.45,.5,5.0),.035,'skin',colfn=lambda v:np.tile(c_,(len(v),1)))
    neckwear(c,['scarf upper','scarf lower','scarf fold'],(1522,234),(0,0.2,4.17),tris=1300,scale=.98)
    # ---------- arms, hands
    for s in(1,-1):
        arm(s,[.31,.30,.27,.215],'c6 cream','c6 cream',.16,band=('c6 trim',.125,.052),spread=7,tris=600)
    hands(SK,.52,1.28,spread=7,tris=600)
    # ---------- trousers, sneakers
    with part(w_pelvis,380):
        def hips(P):
            d=smin(cone(P,(HX,0,2.70),(HX,0,2.3),.36,.32),cone(P,(-HX,0,2.70),(-HX,0,2.3),.36,.32),.1)
            return smin(d,ell(P,(0,0,2.66),(.68,.44,.28)),.18)
        sculpt('hips',hips,(-.9,-.65,1.8),(.9,.65,3.15),.035,'c6 trouser')
    for s in(1,-1):
        leg(s,[.36,.30,.265],'c6 trouser',top=2.45,cuff='c6 trouser',cuffw=.16,bot=.36,tris=350)
        ankle(s,.2,mt='c6 trouser')
    with part(w_hips,120):
        tubes('pocket seam',[([(-.40,-.53,2.34),(-.52,-.46,2.30),(-.62,-.35,2.30)],[.02,.026,.02])],'c6 trim',.012,pad=.03)
    feet(1.14,.33,.49,'c6 sneaker','cream','cream',tris=480)
