from sculpt import *
import sculpt as S
NAME='3 Giggling Hijabi'
def build():
    S.felt('c3 grey','55575c');S.felt('c3 rasp','a83a5c');S.felt('c3 cream','cbc0ac',bump=.4);S.felt('c3 trim','e3d6bd');S.felt('c3 burgundy','5a1f2c')
    SK='d39a76';sk=lin(SK)
    gap=.24;T0=.2
    G=Garment([(258,703,40,26),(280,704,60,38),(330,704,54,35),(378,700,50,33),(420,697,65,42),(470,695,76,49),(510,693,82,53)],droop=.06,slit=(T0,388,gap))
    G.build('coat','c3 rasp')
    # trims: hem and both front edges
    G.ring('hem',505,.14,.055,'c3 trim',.006)
    for s,n in ((1,'a'),(-1,'b')):
        G.strip('front '+n,[(T0+s*(float(G.gap(p))+.055),p) for p in (384,400,425,450,475,495,510)],.085,.055,'c3 trim',off=.008)
    G.strip('placket',[(T0,p) for p in (300,330,360,390)],.085,.05,'c3 trim',off=.006)
    G.ring('belt',377,.17,.08,'c3 trim',.02)
    c=G.pt(.12,377,.11);n=G.n(.12,377);u=unit(np.cross((0,0,1),n));u=u if u[0]>0 else -u;w=np.array((0,0,1.))
    pts=[c+u*a+w*b for a,b in ((-.12,-.095),(0,-.11),(.12,-.095),(.135,0),(.12,.095),(0,.11),(-.12,.095),(-.135,0))]
    tubes('buckle',[(pts,[.033]*8)],'goldmetal',.009,closed=True,pad=.04)
    G.stitch('stitching',[[(T0+.45,p) for p in (394,440,494)]+[(T0+.9,495),(T0+1.35,495)],[(T0-.45,p) for p in (394,440,494)]+[(T0-.9,495),(T0-1.35,495)]],'stitch_pale')
    sculpt('chest',lambda P:ell(P,W(704,272,0),(.45,.25,.3)),W(650,235,-.35),W(760,310,.35),.025,'c3 rasp')
    # trousers, ankles, shoes
    for n,x0,x1 in (('R',676,672),('L',720,723)):
        sleeve('trouser '+n,[W(x0+2,455,-.05),W(x0,520,-.05),W(x1,575,-.05),W(x1,630,-.05)],[.25,.23,.2,.185],'c3 burgundy',vox=.022)
        sculpt('cuff '+n,lambda P:tube(P,[W(x1,625,-.05),W(x1,633,-.05)],.2),W(x1-25,610,-.3),W(x1+25,645,.2),.014,'c3 burgundy')
        sculpt('ankle '+n,lambda P:cone(P,W(x1,625,-.05),W(x1,655,-.03),.11,.11),W(x1-16,615,-.2),W(x1+16,665,.12),.016,'skin',colfn=lambda v:np.tile(sk,(len(v),1)))
    shoe('shoe R',foot(682,678,-.3,-28),.73,.23,.36,'shoe_yellow');shoe('shoe L',foot(718,678,-.3,32),.73,.23,.36,'shoe_yellow')
    # head
    h=Head((711,203),.3,.62,21,16,skin=SK,ex=.43,ez=.13,er=.28,jaw=.84,jawz=-.43,jawr=.64,ears=False,cheek=.44,nose=(.16,.15,.13),nz=-.17,blush=.75,rednose=.45,freckles=.55,
        lash=True,lidL=(.06,.28),lidR=(.13,.32),low=(.25,.1),gaze=(.55,.05),lips='9a4438',mouth=dict(x=.16,z=-.55,w=.36,c=.2,h=.17,t=.05,teeth=.6))
    h.strands('brow R',[(-.70,.45,.03),(-.54,.57,.065),(-.34,.58,.07),(-.18,.49,.04)],'brow',.012,3)
    h.strands('brow L',[(.18,.55,.04),(.34,.66,.07),(.52,.68,.065),(.70,.57,.03)],'brow',.012,3)
    # hijab: hood around the face opening
    def opening(P):
        x=P[...,0]-.02;z=P[...,2]+.2
        b=np.where(z>0,1.08,.98);return 1-np.sqrt((x/.89)**2+(z/b)**2)
    def hood(P):
        d=smin(h.skull(P)-.2,ell(P,(0,.22,.46),(1.23,1.12,1.18)),.25)
        d=smin(d,ell(P,(0,.2,-.55),(1.05,.85,.8)),.3)
        cut=np.minimum(opening(P)*.8,.25-P[...,1])
        d=smax(d,cut,.07)
        r=np.sqrt((P[...,0]-.02)**2+(P[...,2]+.2)**2)
        return d+.075*(1-np.abs(np.sin(r*8.5+P[...,1]*2.2+P[...,0]*.7)))**3*np.clip((r-1.0)/.15,0,1)
    sculpt('hijab hood',hood,(-1.6,-1.5,-1.5),(1.6,1.6,1.7),.026,'c3 cream',h.e)
    def loop(a,b,zc,t0,t1,off,n=22):
        p=[]
        for t in np.linspace(t0,t1,n):
            x=.02+a*math.sin(t);z=zc+b*math.cos(t)
            y=float(np.atleast_1d(h.sy(x,z))[0])
            if abs(y+.2)<.02: y=-.28
            p.append((x,min(y,-.1)-off,z))
        return p
    def smoothy(p):
        p=np.array(p)
        for _ in range(8): p[1:-1,1]=(p[:-2,1]+2*p[1:-1,1]+p[2:,1])/4
        return p
    tubes('hijab inner fold',[(smoothy(loop(.93,1.09,-.2,-2.75,2.75,.05,34)),[.095]*34)],'c3 cream',.022,h.e)
    tubes('hijab outer fold',[(smoothy(loop(1.13,1.31,-.17,-2.5,1.3,.08,28)),list(np.interp(np.linspace(0,1,28),[0,.15,.8,1],[.08,.16,.14,.04])))],'c3 cream',.024,h.e)
    balls('under cap',[],'hair',h.e) if False else None
    h.shell('under cap',lambda P:np.maximum(np.maximum(.84+.0*P[...,0]-P[...,2],P[...,1]+.2),opening(P)*-1),'c3 grey',.035,vox=.018)
    # neck wraps
    def wrap(name,px,r):
        tubes(name,[([W(a,b,d) for a,b,d in px],r)],'c3 cream',.02,pad=.06)
    wrap('wrap a',[(648,212,.4),(658,248,.66),(690,272,.76),(722,272,.74),(752,250,.58),(765,212,.3)],[.09,.15,.18,.18,.14,.08])
    wrap('wrap b',[(640,228,.2),(646,266,.5),(676,294,.6),(714,298,.56),(748,282,.4),(766,252,.15)],[.1,.17,.18,.17,.15,.1])
    wrap('wrap c',[(766,230,0),(755,262,-.3),(705,272,-.45),(652,262,-.3),(638,232,0)],[.15,.17,.18,.17,.15])
    wrap('tail',[(652,235,.35),(645,268,.55),(645,300,.55),(636,325,.5),(631,350,.46),(632,360,.44)],[.13,.16,.17,.15,.12,.06])
    wrap('tail fold',[(662,250,.62),(652,285,.7),(648,315,.64),(640,345,.56)],[.06,.09,.08,.03])
    # arms
    sleeve('sleeve R',[W(662,272,0),W(646,315,.15),W(653,354,.42),W(678,332,.68),W(696,306,.88)],[.19,.2,.19,.17,.15],'c3 rasp','c3 trim',.15,vox=.02,wr=.008,stitch='stitch_pale')
    sleeve('sleeve L',[W(748,270,0),W(772,312,.15),W(771,355,.42),W(755,335,.68),W(740,313,.9)],[.19,.2,.19,.17,.15],'c3 rasp','c3 trim',.15,vox=.02,wr=.008,stitch='stitch_pale')
    for nm,wp,tp,sg,am in (('R',(699,291,.95),(712,237,1.08),1,(682,325,.72)),('L',(736,296,.96),(732,240,1.09),-1,(752,332,.72))):
        w=W(*wp);hand('hand '+nm,w,W(*tp)-w,(.45*sg,1,0),.66,sg,(.02,.06,.1,.14),-.02,.1,.42,col=sk,arm=W(*am),fat=1.0)
