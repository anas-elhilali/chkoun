from kit import *
SPREAD=9
def w_dress(p):
    """long open dress: left and right legs blend over a wide band so the open front does not tear"""
    z=p.z;a=ss(.80,.96,z);b=ss(.96,1.12,z);d={'Hips':1-a,'Spine':a*(1-b),'Chest':a*b}
    g=1-ss(.62,.90,z)
    if g>0:
        l=ss(-.30,.30,p.x);k=(1-ss(.34,.56,z))*(.55+.3*ss(-.1,.1,p.y));d['Hips']*=1-g
        for n,q in(('Left',l),('Right',1-l)):d[n+'UpperLeg']=g*q*(1-k);d[n+'LowerLeg']=g*q*k
    nk=ss(1.27,1.35,z);d['Chest']*=1-.5*nk;d['Neck']=.5*nk*a*b;return d
def build():
    mat('c5 teal','2a8f92');mat('c5 violet','564c7a');mat('c5 sand','dcb77c');mat('c5 pants','443c63')
    SK='c08a68';c=load('5 Grandma')
    head(c,.64,.90,tris=6200,budget={'eye':2.,'catchlight':.1,'scarf head':2.9,'fold':1.1,'under':.4,'lens':.5,'arm ':.3,'bridge':.12,'lashes':.45,'mouth':.6,'lip':.5})
    # ---- dress, open below the belt
    BZ=2.98
    G=garment([(4.44,.34,.30),(4.28,.64,.44),(3.95,.77,.53),(3.45,.78,.56),(BZ,.80,.58),(2.55,.90,.66),(1.75,1.05,.74),(.92,1.17,.82)],droop=.08,folds=(.06,9),slit=(0,Z(BZ-.08),.075))
    with part(w_dress,2600):
        G.build('dress','c5 violet')
        G.ring('hem',Z(.94),.13,.055,'c5 sand')
        for s in(-1,1):
            py=np.linspace(Z(BZ-.08),Z(.95),36);th=s*(G.gap(py)+.04);G.strip('front trim %d'%s,np.stack([th,py],1),.08,.048,'c5 sand')
        st=[]
        for s in(-1,1):
            py=np.linspace(Z(BZ-.2),Z(1.12),18);st.append(list(zip(s*(G.gap(py)+.13),py)))
            st.append([(s*t,Z(1.09)) for t in np.linspace(.2,1.45,10)])
        G.stitch('stitching',st,'stitch_gold')
    with part(w_torso,700):
        sculpt('chest',lambda P:smin(cone(P,(-.55,0,4.10),(.55,0,4.10),.28,.28),cone(P,(0,0,3.2),(0,0,4.0),.45,.40),.2),(-1,-.65,2.6),(1,.65,4.55),.04,'c5 violet')
        G.ring('belt',Z(BZ),.18,.085,'c5 sand',.035)
        q=G.pt(0,Z(BZ),.13);a=np.linspace(0,math.tau,25)[:-1]
        tubes('buckle',[([q+A(.17*np.sign(math.cos(t))*abs(math.cos(t))**.7,0,.12*np.sign(math.sin(t))*abs(math.sin(t))**.7) for t in a],[.04]*24)],'goldmetal',.014,closed=True)
        balls('buckle boss',[(q+A(0,.03,0),(.13,.05,.08))],'c5 sand')
        G.strip('placket',[(0,Z(z)) for z in(4.3,3.9,3.5,3.08)],.12,.045,'c5 violet',off=.012)
        for s in(-1,1):G.strip('placket trim %d'%s,[(s*.085,Z(z)) for z in(4.2,3.7,3.1)],.028,.022,'c5 sand',off=.035)
        balls('buttons',[(G.pt(0,Z(z),.09),(.065,.045,.065)) for z in(3.62,3.34)],'goldmetal')
    # ---- neck wraps from the line-up, then the tail lying down the back
    neckwear(c,['neck wrap','wrap 1','wrap 2','wrap 3'],(1236,262),(0,.08,4.55),tris=1100)
    with part(w_torso,340):
        P_=spline([(.20,.62,4.80),(.52,.64,4.35),(.74,.57,3.90),(.78,.62,3.45),(.72,.70,3.02)],8);n=len(P_);t=np.linspace(0,1,n)
        ribbon('scarf tail',P_,np.tile((0,1,0),(n,1)),np.interp(t,[0,.3,.8,1],[.45,.60,.50,.28]),.14,'c5 teal')
        for off in(-.1,.09):
            q=P_[5:-3]+np.array((off,.095,0));tubes('tail fold %d'%int(off>0),[(q[::4],[.042]*len(q[::4]))],'c5 teal',.02)
    # ---- arms, hands, legs, shoes
    for s in(1,-1):
        arm(s,[.33,.30,.26,.19],'c5 violet','c5 sand',.15,spread=SPREAD,tris=530)
        leg(s,[.26,.24,.215],'c5 pants',top=1.75,bot=.34,tris=220)
    hands(SK,.58,1.2,spread=SPREAD,tris=470)
    feet(1.15,.30,.46,'shoe_yellow','c5 sand',tris=420)
