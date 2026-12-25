from kit import *
def build():
    mat('c1 green','145f4b');mat('c1 red','c0202b');mat('c1 shirt','4a5468');SK='cf9466';c=load('1 Fez Uncle')
    head(c,.68,.95,tris=5200)
    with part(w_robe,3000):
        G=garment([(4.40,.50,.42),(4.24,.70,.54),(3.95,.82,.65),(3.5,.87,.77),(2.95,.92,.86),(2.3,.98,.90),(1.7,1.05,.93),(1.10,1.14,.97)],droop=.05)
        G.build('djellaba','c1 green');G.ring('hem',Z(1.12),.14,.05,'gold');G.strip('placket',[(0,Z(z)) for z in(1.14,2,3,3.9)],.12,.06,'gold')
        it=[]
        for z in(3.75,3.55,3.4,3.18):
            q=G.pt(0,Z(z),.07);it+=[(q+A(dx,0,0),(.055,.045,.045)) for dx in(-.09,.09)]+[(q,(.08,.03,.028))]
        balls('frogs',it,'gold')
        G.stitch('stitch',[[(t,Z(1.3)),(t*.96,Z(2.2)),(t*.8,Z(3.7))] for t in(-1.1,-.18,.18,1.1)]+[[(a,Z(1.27)) for a in np.linspace(.2,1.1,5)],[(-a,Z(1.27)) for a in np.linspace(.2,1.1,5)]],'stitch_gold')
    neckwear(c,['hood'],(204,262),(0,0,4.30),tris=1250)
    neckwear(c,['shirt'],(204,262),(0,.12,4.08),tris=250)
    for s in(1,-1):
        arm(s,[.35,.34,.31,.23],'c1 green','gold',.12,spread=8)
        leg(s,[.33,.31,.27],'navy',top=1.35,tris=220)
    hands(SK,.58,1.25,spread=8)
    feet(1.2,.31,.45,'shoe_yellow','shoe_yellow')
