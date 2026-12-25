from kit import *
import numpy as np
def w_coat(p):
    """like w_robe, but the two open fronts share the legs more evenly so the opening does not tear apart"""
    d=w_torso(p,1.);k=ss(.0,.09,-p.y)
    if k<=0:return d
    l0=ss(-.11,.11,p.x);l1=ss(-.23,.23,p.x);l=l0+(l1-l0)*k
    for b in('UpperLeg','LowerLeg'):
        t=d.get('Left'+b,0)+d.get('Right'+b,0)
        if t>0:d['Left'+b]=t*l;d['Right'+b]=t*(1-l)
    return d
def build():
    mat('c3 grey','55575c');mat('c3 rasp','a83a5c');mat('c3 cream','cbc0ac');mat('c3 trim','e3d6bd');mat('c3 burgundy','5a1f2c')
    SK='d39a76';sk=lin(SK);c=load('3 Giggling Hijabi')
    head(c,.62,.95,tris=5500,budget={'hood':2.5,'eye':1.5})
    neckwear(c,['wrap a','wrap b','wrap c'],(706,258),(0,0,4.37),tris=1100,scale=.86)
    # the hanging tail, remodelled flat on the chest (her right)
    with part(w_neck,380):
        tubes('tail',[([(-.40,-.30,4.30),(-.47,-.45,4.02),(-.46,-.47,3.75),(-.42,-.44,3.52),(-.40,-.40,3.36)],[.14,.16,.155,.11,.05])],'c3 cream',.022,pad=.06)
        tubes('tail fold',[([(-.31,-.48,4.08),(-.33,-.56,3.82),(-.35,-.55,3.62),(-.39,-.50,3.45)],[.06,.085,.07,.03])],'c3 cream',.02,pad=.05)
    with part(w_neck,120):
        sculpt('neck',lambda P:cone(P,A(0,.05,4.1),A(0,.02,4.75),.19,.17),(-.3,-.25,3.9),(.3,.3,4.95),.025,'skin',colfn=lambda v:np.tile(sk,(len(v),1)))
    with part(w_coat,2300):
        G=garment([(4.40,.32,.25),(4.25,.58,.37),(3.9,.60,.40),(3.5,.52,.36),(3.15,.52,.37),(2.75,.68,.48),(2.2,.78,.55),(1.70,.85,.58)],droop=.05,slit=(0,Z(3.05),.19),wr=.016)
        G.build('coat','c3 rasp')
        G.ring('hem',Z(1.75),.14,.055,'c3 trim',.008)
        for s,n in((1,'a'),(-1,'b')):
            G.strip('front '+n,[(s*(float(G.gap(Z(z)))+.06),Z(z)) for z in(3.1,2.9,2.65,2.35,2.05,1.85,1.74)],.09,.055,'c3 trim',off=.01)
        G.strip('placket',[(0,Z(z)) for z in(3.95,3.7,3.45,3.15)],.085,.05,'c3 trim',off=.008)
        G.ring('belt',Z(3.12),.18,.08,'c3 trim',.022)
        G.stitch('stitching',[[(s*a,Z(z)) for a,z in((.45,3.0),(.45,2.4),(.45,1.93),(.9,1.92),(1.4,1.92))] for s in(1,-1)],'stitch_pale')
    with part(w_coat,200):
        cp=G.pt(.02,Z(3.12),.12);u=np.array((1.,0,0));w=np.array((0,0,1.))
        pts=[cp+u*a+w*b for a,b in((-.13,-.1),(0,-.115),(.13,-.1),(.145,0),(.13,.1),(0,.115),(-.13,.1),(-.145,0))]
        tubes('buckle',[(pts,[.034]*8)],'goldmetal',.009,closed=True,pad=.04)
    for s in(1,-1):
        arm(s,[.20,.21,.17,.15],'c3 rasp','c3 trim',.16,spread=9,tris=640)
        leg(s,[.26,.215,.185],'c3 burgundy',top=2.66,bot=.40,cuff='c3 burgundy',cuffw=.1,tris=480)
        ankle(s,.11,SK,tris=80)
    with part(w_pelvis,220):sculpt('hips',lambda P:ell(P,(0,.01,2.66),(.52,.30,.30)),(-.6,-.4,2.3),(.6,.4,3.0),.03,'c3 burgundy')
    hands(SK,.56,1.03,spread=9,tris=640)
    feet(1.12,.26,.37,'shoe_yellow','cream',tris=520)
