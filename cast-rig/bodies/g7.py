from kit import *
SK='d0a07a'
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
    for n,h,k in (('c7 navy','1a3054','felt'),('c7 cap','172b4b','felt'),('c7 trouser','23252f','felt'),('c7 belt','1d1f2a','leather'),('c7 gold','dca838','felt'),
                  ('c7 boot','222229','leather'),('c7 visor','0c0d12','leather'),('c7 hair','1f1b1f','hair')): mat(n,h,k)
    c=load('7 Suspicious Guard')
    head(c,.66,1.05,tris=4880,budget={'eye':1.7,'crown':2.2,'cap band':1.4,'visor':1.4})
    P=lambda pts:[(1000+100*x,Z(z)) for x,z in pts]
    # ---------- tunic
    with part(w_torso,2600):
        G=garment([(4.50,.40,.32),(4.30,.73,.50),(3.90,.86,.62),(3.50,.83,.62),(3.05,.81,.62),(2.75,.87,.67),(2.42,.95,.72)],droop=.08)
        G.build('tunic','c7 navy')
        G.ring('hem',Z(2.47),.14,.06,'c7 gold');G.ring('belt',Z(3.04),.22,.06,'c7 belt',.014)
        G.strip('front seam',[(0,Z(z)) for z in (2.93,2.8,2.65,2.52)],.016,.022,'c7 belt',off=.008)
        balls('buckle',[(G.pt(0,Z(3.04),.085),(.14,.062,.125))],'goldmetal')
        G.across('sash',P([(-.46,4.34),(-.30,4.12),(-.08,3.85),(.14,3.57),(.34,3.34),(.50,3.17),(.58,3.10)]),.16,.055,'c7 gold',.038)
        back=[(math.pi-math.asin(x),Z(z)) for x,z in ((-.62,4.30),(-.38,4.05),(-.08,3.75),(.22,3.45),(.52,3.18),(.66,3.08))]
        G.strip('sash back',back,.16,.055,'c7 gold',off=.038)
    # ---------- neck and stand collar
    with part(w_neck,120):
        c_=lin(SK);sculpt('neck',lambda Q:cone(Q,(0,.05,4.2),(0,0,4.8),.37,.34),(-.46,-.4,3.95),(.46,.5,5.0),.035,'skin',colfn=lambda v:np.tile(c_,(len(v),1)))
    with part(w_neck,700):
        N=garment([(4.62,.39,.43),(4.45,.45,.50),(4.27,.55,.55)])
        N.build('collar','c7 navy',.06)
        N.ring('collar edge',Z(4.59),.055,.04,'c7 gold',.01)
        N.strip('collar front',[(0,Z(z)) for z in (4.59,4.5,4.4,4.3)],.05,.035,'c7 gold',off=.014)
        for sg in (-1,1): N.strip('collar lapel %d'%sg,[(sg*.95,Z(4.54)),(sg*.6,Z(4.42)),(sg*.3,Z(4.32)),(sg*.06,Z(4.28))],.05,.04,'c7 gold',off=.016)
    # ---------- arms: gold-banded cuffs, hands
    SP=8
    for s in(1,-1):
        arm(s,[.33,.31,.27,.215],'c7 navy','c7 navy',.15,spread=SP,tris=550)
        sh,d=armline(s,SP);L=UP+FORE
        with part(w_arm(s,SP),260):
            for i,(back_,R) in enumerate(((.075,.248),(.29,.262))):
                S.lathe('arm band %d %d'%(i,s),[(R-.05,-.055),(R+.012,-.046),(R+.028,0),(R+.012,.046),(R-.05,.055)],'c7 gold',frame(sh+d*(L-back_),d),32)
    hands(SK,.52,1.28,spread=SP,tris=550,curl=(.35,.45,.5,.55))
    # ---------- epaulettes: ride on the shoulder bone
    for s in(1,-1):
        n='Left' if s>0 else 'Right'
        w=lambda p,n=n:{n+'Shoulder':.72,n+'UpperArm':.18,'Chest':.10}
        M=Matrix.Translation((s*.84,0,4.37))@Matrix.Rotation(math.radians(s*24),4,'Y')
        with part(w,620):
            sculpt('epaulette %d'%s,lambda Q:smax(ell(Q,(0,0,0),(.39,.36,.16)),-.04-Q[...,2],.05),(-.5,-.45,-.1),(.5,.45,.25),.022,'c7 gold',M=M)
            paths=[]
            for k in range(13):
                t=math.pi*(k/12)*1.25-math.pi*.625
                ca,sa=math.cos(t)*s,math.sin(t)
                pts=((.34*ca,.31*sa,.0),(.41*ca,.375*sa,-.07),(.43*ca,.39*sa,-.19))
                paths.append(([tuple(M@Vector(q)) for q in pts],[.040,.044,.038]))
            tubes('fringe %d'%s,paths,'c7 gold',.018,pad=.03,n=3)
            rim=[tuple(M@Vector((.375*math.cos(t),.345*math.sin(t),.0))) for t in np.linspace(0,math.tau,30,endpoint=False)]
            tubes('epaulette rim %d'%s,[(rim,[.042]*30)],'c7 gold',.018,closed=True,pad=.03,n=3)
    # ---------- trousers and boots
    with part(w_pelvis,450):
        def hips(Q):
            d=smin(cone(Q,(HX,0,2.72),(HX,0,2.2),.39,.34),cone(Q,(-HX,0,2.72),(-HX,0,2.2),.39,.34),.1)
            return smin(d,ell(Q,(0,0,2.66),(.74,.48,.30)),.18)
        sculpt('hips',hips,(-.9,-.65,1.8),(.9,.65,3.15),.035,'c7 trouser')
    for s in(1,-1):
        leg(s,[.36,.285,.25],'c7 trouser',top=2.45,cuff='c7 trouser',cuffw=.12,bot=.4,tris=380)
        ankle(s,.2,mt='c7 boot')
    feet(1.17,.35,.53,'c7 boot','c7 belt','c7 belt',tris=480)
