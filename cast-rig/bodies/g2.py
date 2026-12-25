from kit import *
import numpy as np
def build():
    mat('c2 mustard','d9a520');mat('c2 wine','6e2030');mat('c2 charcoal','343740');mat('c2 red','a8242c','leather');mat('c2 bag','6a2430','leather')
    SK='b8734a';sk=lin(SK);c=load('2 Hoops Girl')
    head(c,.60,1.03,extra=('puff','headband','hoop','tendril','curl top'),tris=5800,dz=.07,budget={'puff':.45,'teeth':.6,'eye':1.5})
    # long neck
    with part(w_neck,260):
        sculpt('neck',lambda P:smin(cone(P,A(0,.05,4.15),A(0,.02,4.8),.19,.16),ell(P,(0,.02,4.16),(.34,.21,.16)),.12),(-.45,-.35,3.9),(.45,.35,4.95),.022,'skin',colfn=lambda v:np.tile(sk,(len(v),1)))
    # tunic with side slit (character's right)
    with part(w_robe,2200):
        G=garment([(4.34,.27,.22),(4.24,.52,.33),(3.95,.55,.37),(3.55,.45,.32),(3.15,.54,.38),(2.7,.68,.46),(2.15,.77,.52)],slit=(-.72,Z(2.75),.10),wr=.016)
        G.build('tunic','c2 mustard')
        G.ring('neckline',Z(4.33),.09,.05,'c2 wine',.008)
        G.ring('hem',Z(2.19),.14,.05,'c2 wine',.006)
        for s,n in((1,'a'),(-1,'b')):
            G.strip('slit trim '+n,[(-.72+s*(float(G.gap(Z(z)))+.045),Z(z)) for z in(2.73,2.6,2.45,2.3,2.19)],.075,.05,'c2 wine',off=.01)
        G.stitch('stitching',[[(a,Z(2.34)) for a in np.linspace(-.45,1.6,9)],[(a,Z(2.34)) for a in np.linspace(-1.05,-2.6,7)]],'stitch_gold')
    # crossbody strap: right shoulder to the bag on the left hip, front and back
    BX,BY,BZ=.45,-.56,2.62
    with part(w_torso,420):
        for n,pts,sg in (('front',[(-.36,4.26),(-.24,4.0),(-.04,3.66),(.18,3.28),(.34,2.98),(.42,2.85)],1),('back',[(-.36,4.26),(-.22,3.96),(0,3.6),(.24,3.2),(.45,2.85),(.56,2.65)],-1)):
            q=spline(pts,10);th=np.array([G.th(1000+100*x,Z(z)) for x,z in q])
            if sg<0: th=np.pi-th
            py=np.array([Z(z) for x,z in q]);ribbon('strap '+n,G.pt(th,py,.035),G.n(th,py),.11,.045,'c2 wine')
        top=spline([G.pt(G.th(964,Z(4.26)),Z(4.26),.04),(-.40,0,4.335),G.pt(np.pi-G.th(964,Z(4.26)),Z(4.26),.04)],8)
        ribbon('strap shoulder',top,[unit((-.25,p[1]*2,1)) for p in top],.11,.045,'c2 wine')
    with part(lambda p:{'Hips':.65,'LeftUpperLeg':.35},620):
        M=Matrix.Translation((BX,BY,BZ-.06))@Matrix.Rotation(math.radians(24),4,'Z')@Matrix.Rotation(math.radians(6),4,'Y')@Matrix.Scale(.92,4)
        sculpt('bag',lambda P:smax(box(P,(0,0,-.02),(.28,.14,.30),.13),ell(P,(0,0,.03),(.33,.22,.42)),.05),(-.36,-.25,-.4),(.36,.25,.4),.016,'c2 bag',M=M)
        sculpt('bag flap',lambda P:smax(smax(box(P,(0,-.04,.11),(.295,.155,.20),.12),ell(P,(0,0,.11),(.33,.24,.28)),.04),-(P[...,2]+.1*(1-(P[...,0]/.28)**2)-.0),.03),(-.36,-.3,-.2),(.36,.2,.4),.014,'c2 bag',M=M)
        balls('bag stud',[(np.array(M@Vector((.02,-.205,-.01))),(.055,.035,.055))],'goldmetal')
        balls('strap ring',[(np.array(M@Vector((-.06,-.04,.32))),(.075,.07,.075))],'c2 bag')
    for s in(1,-1):
        arm(s,[.19,.21,.165,.14],'c2 mustard','c2 wine',.15,spread=9,tris=640)
        leg(s,[.26,.185,.145],'c2 charcoal',top=2.66,bot=.56,tris=480)
        ankle(s,.105,SK,tris=140)
    with part(w_pelvis,260):sculpt('hips',lambda P:ell(P,(0,.01,2.66),(.56,.31,.31)),(-.65,-.4,2.3),(.65,.4,3.0),.03,'c2 charcoal')
    hands(SK,.56,1.03,spread=9,tris=640)
    feet(1.12,.25,.36,'c2 red','cream',tris=520)
