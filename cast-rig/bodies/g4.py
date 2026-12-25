from kit import *
def cores(col,size,scale):
    """the plain balls under the curls, rebuilt coarse (the line-up ones cannot be decimated far)"""
    piv=next(o for o in col.objects if o.type=='EMPTY' and 'HEAD' in o.name);k=size/scale**.5
    M=Matrix.Translation((0,-.03,4.5+.98*k))@Matrix.Scale(k,4)@piv.matrix_world.inverted()
    o=next(o for o in col.objects if o.type=='MESH' and o.name.endswith('curl cores'));v=np.array([tuple(M@o.matrix_world@p.co) for p in o.data.vertices]).reshape(-1,360,3)
    V=[];F=[];m,n=7,4
    for b in v:
        c=(b.max(0)+b.min(0))/2;r=(b.max(0)-b.min(0))/2*1.03;a=len(V);V.append(c+(0,0,r[2]))
        for j in range(1,n):
            t=math.pi*j/n;V+=[c+r*(math.sin(t)*math.cos(math.tau*i/m),math.sin(t)*math.sin(math.tau*i/m),math.cos(t)) for i in range(m)]
        V.append(c-(0,0,r[2]));e=len(V)-1
        for i in range(m):
            q=(i+1)%m;F+=[[a,a+1+i,a+1+q],[e,a+1+(n-2)*m+q,a+1+(n-2)*m+i]]
            F+=[[a+1+j*m+i,a+1+(j+1)*m+i,a+1+(j+1)*m+q,a+1+j*m+q] for j in range(n-2)]
    with part(w_head,9999):mesh('cores',V,F,o.data.materials[0].name.split('.')[0])
def forearm(s,skin,spread,tris):
    """one even taper with no swelling at the elbow"""
    sh,d=armline(s,spread);a,b,e=sh+d*.45,sh+d*UP,sh+d*(UP+FORE);c=lin(skin)
    with part(w_arm(s,spread),tris):sculpt("arm",lambda P:np.minimum(cone(P,a,b,.15,.135),cone(P,b,e,.135,.10)),np.minimum(a,e)-.3,np.maximum(a,e)+.3,.022,"skin",colfn=lambda v:np.tile(c,(len(v),1)))
def build():
    mat('c4 red','c22a28');mat('c4 green','1f6b50');mat('c4 pants','2f3540');mat('c4 white','cdc5b8');mat('c4 sole','c6bcab','leather');mat('c4 lace','bdb4a5','leather')
    SK='c98558';c=load('4 Shrugging Boy')
    head(c,.56,.93,tris=6000,skip=('curl cores',),budget={'eye':2.2,'hair':1.7,'badge':.8,'button':.8,'tongue':.25,'band':.6})
    cores(c,.56,.93)
    # ---- shirt
    G=garment([(4.45,.29,.26),(4.36,.52,.35),(4.18,.64,.40),(3.92,.55,.41),(3.35,.53,.40),(2.72,.63,.45)],wr=.02)
    with part(w_torso,1400):
        G.build('shirt','c4 red')
        G.ring('hem',Z(2.74),.12,.055,'c4 green')
        sculpt('shoulders',lambda P:smin(cone(P,(-.56,0,4.16),(.56,0,4.16),.23,.23),cone(P,(0,0,3.9),(0,0,4.3),.36,.24),.15),(-.9,-.45,3.5),(.9,.45,4.65),.03,'c4 red')
    with part(w_torso,230):
        # five-point star, drawn in one line, lying on the chest (character's left)
        cx,cz,R=.22,3.74,.19
        v=[(cx+R*math.sin(math.tau*i/5),cz+R*math.cos(math.tau*i/5)) for i in range(5)];path=[]
        for i in range(5):
            a,b=np.array(v[(2*i)%5]),np.array(v[(2*i+2)%5]);path+=[a+(b-a)*t for t in np.linspace(0,1,9)[:-1]]
        th=np.array([G.th(1000+100*x,Z(z)) for x,z in path]);py=np.array([Z(z) for x,z in path])
        ribbon('star',np.array([G.pt(t,p,.02) for t,p in zip(th,py)]),np.array([G.n(t,p) for t,p in zip(th,py)]),.048,.025,'c4 green',True)
    with part(w_neck,320):
        a=np.linspace(0,math.tau,33)[:-1]
        tubes('collar',[([(.30*math.sin(t),-.27*math.cos(t),4.43-.04*math.cos(t)) for t in a],[.058]*32)],'c4 green',.018,closed=True)
        sculpt('neck',lambda P:cone(P,(0,0,4.2),(0,0,4.75),.20,.19),(-.3,-.3,4.0),(.3,.3,4.95),.025,'skin',colfn=lambda v:np.tile(lin(SK),(len(v),1)))
    # ---- arms: short sleeve with green cuff, bare forearm
    for s in(1,-1):
        arm(s,[.24,.215,.19,.17],'c4 red','c4 green',.11,spread=3,upto=.4,tris=500)
        forearm(s,SK,3,360)
    hands(SK,.58,1.14,spread=3,tris=540)
    # ---- slim trousers, socks, trainers
    with part(w_pelvis,600):
        sculpt('hips',lambda P:smin(ell(P,(0,0,2.66),(.53,.36,.28)),np.minimum(cone(P,(.28,0,2.62),(.31,0,2.15),.27,.235),cone(P,(-.28,0,2.62),(-.31,0,2.15),.27,.235)),.1),(-.75,-.5,1.85),(.75,.5,3.05),.025,'c4 pants')
    for s in(1,-1):
        leg(s,[.275,.19,.145],'c4 pants',top=2.42,bot=.55,cuff='c4 pants',cuffw=.1,tris=390)
        with part(w_ankle(s),90):
            sculpt('sock',lambda P,s=s:cone(P,(s*HX,0,.26),(s*HX,0,.64),.11,.118),(s*HX-.2,-.2,.1),(s*HX+.2,.2,.8),.022,'c4 white')
    feet(1.12,.27,.43,'c4 white','c4 sole',lace='c4 lace',tris=480)
