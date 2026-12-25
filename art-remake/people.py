# Builds the Chkoun cast. Run: blender -b --python people.py
# Authored in Godot space: x right, y up, +z is the way the face points. Metres.
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
SKIN,PLAIN,STRIPE,SHINY=1.0,0.7,0.4,0.1   # vertex alpha tells the shader what a surface is
def hexc(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
class P:
    def __init__(s,v,f,c,m=PLAIN): s.v=np.array(v,float);s.f=f;s.c=c;s.m=m
    def at(s,p): s.v=s.v+np.array(p);return s
    def rot(s,x=0,y=0,z=0,o=(0,0,0)):
        M=np.array(Euler((x,y,z)).to_matrix());o=np.array(o);s.v=(s.v-o)@M.T+o;return s
    def keep(s,fn):
        s.f=[f for f in s.f if fn(s.v[f].mean(0))]
        u=sorted({i for f in s.f for i in f});m={a:b for b,a in enumerate(u)}
        s.v=s.v[u];s.f=[[m[i] for i in f] for f in s.f];return s
def lathe(rings,c,m=PLAIN,seg=36,fold=0,caps=True,seed=0,ph=0):
    """rings: (y,rx,rz[,cx,cz])  fold: strength at first ring, fading upward"""
    v=[];f=[];n=len(rings);y0=rings[0][0];y1=rings[-1][0]
    for r in rings:
        y,rx,rz=r[:3];cx,cz=(r[3],r[4]) if len(r)>3 else (0,0)
        k=max(0,1-(y-y0)/max(1e-6,(y1-y0)*.72))**1.3*fold
        for i in range(seg):
            a=math.tau*i/seg
            q=1+k*(math.sin(6*a+seed)+.6*math.sin(10*a+seed*2.1)+.35*math.sin(15*a+seed))
            v.append((cx+rx*q*math.sin(a),y,cz+rz*q*math.cos(a)))
    for j in range(n-1):
        for i in range(seg):
            a=j*seg+i;b=j*seg+(i+1)%seg;f.append([a,b,b+seg,a+seg])
    if caps:
        f.append(list(range(seg))[::-1]);f.append([(n-1)*seg+i for i in range(seg)])
    return P(v,f,c,m)
def smooth(rings,k=4):
    a=np.array([list(r)+[0]*(5-len(r)) for r in rings],float);out=[]
    for i in range(len(a)-1):
        p0,p1,p2,p3=a[max(0,i-1)],a[i],a[i+1],a[min(len(a)-1,i+2)]
        for j in range(k):
            t=j/k;out.append(tuple(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)))
    out.append(tuple(a[-1]));return out
def ell(p,r,c,m=PLAIN,seg=18,n=11):
    if max(r)<.021: seg,n=(6,4) if max(r)<.0125 else (8,5)
    rg=[(math.cos(math.pi*(1-j/n))*r[1],max(1e-4,math.sin(math.pi*j/n))*r[0],max(1e-4,math.sin(math.pi*j/n))*r[2]) for j in range(n+1)]
    return lathe(rg,c,m,seg).at(p)
def tube(pts,rad,c,m=PLAIN,seg=8,k=5,flat=1.0):
    pts=[tuple(p) for p in pts];rs=rad if isinstance(rad,(list,tuple)) else [rad]*len(pts)
    if max(rs)<.0125: seg=min(seg,5);k=min(k,3)
    q=smooth([(*p,r) for p,r in zip(pts,rs)],k);v=[];f=[];N=len(q);up=None
    for i,s in enumerate(q):
        a=Vector(q[max(0,i-1)][:3]);b=Vector(q[min(N-1,i+1)][:3]);t=(b-a).normalized()
        if up is None: up=t.orthogonal().normalized() if abs(t.z)>.8 else Vector((0,0,1))
        up=(up-t*up.dot(t)).normalized();w=t.cross(up)
        for j in range(seg):
            g=math.tau*j/seg;e=Vector(s[:3])+(w*math.cos(g)+up*math.sin(g)*flat)*max(.0008,s[3]);v.append(tuple(e))
    for i in range(N-1):
        for j in range(seg):
            a=i*seg+j;b=i*seg+(j+1)%seg;f.append([a,b,b+seg,a+seg])
    f.append(list(range(seg))[::-1]);f.append([(N-1)*seg+j for j in range(seg)])
    return P(v,f,c,m)
def mesh(p):
    me=bpy.data.meshes.new("t");me.from_pydata([(x,-z,y) for x,y,z in p.v],[],p.f);me.update();return me
def blend(ps,c,m,vox=.011,it=5,dec=.32):
    """Melt overlapping forms into one soft surface."""
    v=[];f=[]
    for p in ps:
        o=len(v);v+=list(map(tuple,p.v));f+=[[i+o for i in q] for q in p.f]
    ob=bpy.data.objects.new("b",mesh(P(v,f,c)));bpy.context.collection.objects.link(ob)
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free()
    r=ob.modifiers.new("r","REMESH");r.mode="VOXEL";r.voxel_size=vox
    s=ob.modifiers.new("s","SMOOTH");s.factor=.5;s.iterations=it
    d=ob.modifiers.new("d","DECIMATE");d.ratio=dec
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh()
    out=P([(q.co.x,q.co.z,-q.co.y) for q in me.vertices],[list(q.vertices) for q in me.polygons],c,m)
    e.to_mesh_clear();bpy.data.objects.remove(ob);return out

def hand(sk,s,y=-.55):
    k=[ell((0,y-.045,0),(.027,.052,.043),sk)]
    for i in range(4): k.append(tube([(0,y-.07,.029-i*.02),(.0,y-.115,.031-i*.021),(-s*.012,y-.15+abs(i-1.3)*.006,.029-i*.02)],[.0135,.013,.0105],sk))
    k.append(tube([(0,y-.02,.03),(-s*.01,y-.06,.062),(-s*.015,y-.093,.064)],[.015,.0145,.011],sk))
    k.append(ell((0,y,0),(.025,.05,.027),sk))
    return blend(k,sk,SKIN,.0075,2,.45)
def sleeve(c,t,m,wide=.098,L=.53):
    a=lathe(smooth([(-L,wide,wide*1.12),(-L*.72,wide*.87,wide*.95),(-L*.4,.078,.084),(-.12,.082,.092),(-.02,.074,.09),(.03,.05,.07),(.05,.012,.016)]),c,m,24,.035,seed=2)
    b=lathe([(-L-.007,wide*.93,wide*1.05),(-L-.007,wide*1.05,wide*1.17),(-L+.022,wide*1.04,wide*1.15)],t,PLAIN,24,.02,False,2)
    return [a,b]
def babouche(c,sole="4b2c20"):
    k=[ell((0,-.80,.025),(.05,.038,.09),c),ell((0,-.812,.105),(.044,.026,.075),c),tube([(0,-.81,.15),(0,-.805,.19),(0,-.79,.212)],[.028,.014,.004],c)]
    return [blend(k,c,PLAIN,.01,3,.4),lathe([(-.86,.052,.128),(-.842,.056,.134),(-.83,.05,.125)],hexc(sole),PLAIN,20).at((0,0,.05))]
def shoe(c,sole):
    k=[ell((0,-.79,.0),(.05,.055,.07),c),ell((0,-.812,.09),(.053,.034,.088),c)]
    o=[blend(k,c,PLAIN,.01,3,.4),lathe([(-.86,.055,.135),(-.832,.061,.142),(-.822,.055,.135)],hexc(sole),PLAIN,20).at((0,0,.045))]
    for i in range(3): o.append(tube([(-.028,-.767-i*.009,.045+i*.022),(.028,-.767-i*.009,.045+i*.022)],.005,hexc(sole)))
    return o
def leg(c,r=.072,end=.052): return [lathe(smooth([(-.79,end,end),(-.62,end*1.12,end*1.12),(-.42,r*.95,r),(-.2,r*1.08,r*1.15),(.02,r*1.12,r*1.2)]),c,PLAIN,18)]

def head(o):
    sk=hexc(o["skin"]);lady=o.get("lady");w=o.get("w",1.0);old=o.get("old");young=o.get("young")
    k=[ell((0,.262,-.012),(.178*w,.19,.188),sk),ell((0,.142,.035),(.13*w,.128,.132),sk),ell((0,.062,.075),(.062*w,.04,.06),sk),lathe([(-.1,.07,.07),(.12,.066,.066)],sk)]
    for s in(-1,1):
        k+=[ell((s*.078*w,.158,.105),(.06,.052,.055),sk),ell((s*.18*w,.212,-.012),(.02,.048,.033),sk),ell((s*.062,.283,.135),(.062,.02,.036),sk)]
    n=.72 if lady or young else o.get("nose",1.0)
    k+=[tube([(0,.272,.158),(0,.225,.186),(0,.187,.205+.014*n)],[.014,.018*n,.024*n],sk),ell((0,.182,.204+.012*n),(.03*n,.025*n,.027*n),sk)]
    for s in(-1,1): k.append(ell((s*.025*n,.177,.194),(.017*n,.016*n,.02*n),sk))
    out=[blend(k,sk,SKIN,.0095,4,.34)]
    ink=hexc("1d1416");hair=hexc(o.get("hair","241a18"));iris=hexc(o.get("iris","4a2a18"));white=hexc("f7f0e4")
    lidc=[x*(.62 if lady else .85) for x in sk]
    for s in(-1,1):
        x=s*.071;y=.226;z=.142
        out+=[ell((x,y,z),(.036,.036,.032),white,SHINY),ell((x-s*.002,y-.001,z+.0205),(.0235,.025,.0135),iris,SHINY),ell((x-s*.002,y-.001,z+.028),(.0135,.0145,.0078),ink,SHINY),ell((x+.007,y+.009,z+.0335),(.0045,.005,.003),white,SHINY,8,6)]
        cut=.3 if not old else .02
        out.append(ell((x,y,z),(.041,.0395,.0365),lidc,SKIN).keep(lambda q,y=y,cut=cut:q[1]-y>.0395*cut))
        out.append(ell((x,y,z),(.0395,.039,.035),sk,SKIN).keep(lambda q,y=y:q[1]-y<-.0395*.66))
        if lady:
            out.append(tube([(x-s*.034,y+.012,z+.02),(x,y+.018,z+.037),(x+s*.036,y+.012,z+.02),(x+s*.05,y+.022,z+.008)],[.002,.0045,.005,.001],ink))
        b=o.get("brow",.0105)
        out.append(tube([(x-s*.036,.279+o.get("frown",0),.179),(x,.293,.178),(x+s*.045,.279,.147)],[b*.8,b,b*.35],hexc(o.get("browc",o.get("hair","241a18"))),flat=.65))
    lip=hexc("a8323c") if lady else [sk[0]*.72,sk[1]*.5,sk[2]*.48]
    sm=o.get("smile",.008)
    out.append(tube([(-.043,.123+sm,.158),(-.02,.118,.17),(0,.1165,.1735),(.02,.118,.17),(.043,.123+sm,.158)],[.002,.0055,.0062,.0055,.002],lip,SKIN))
    out.append(tube([(-.03,.11+sm*.5,.161),(0,.104,.17),(.03,.11+sm*.5,.161)],[.002,.0078,.002],lip,SKIN))
    hc=o.get("cover")
    if hc is None:
        k=ell((0,.27,-.022),(.193*w,.2,.197),hair).keep(lambda q:(q[2]<.03+max(0,q[1]-.3)*1.1 and q[1]>.15) and not(q[2]>-.05 and q[1]<.24))
        out.append(k)
        for s in(-1,1): out.append(ell((s*.18*w,.245,.035),(.012,.055,.02),hair))
    if o.get("tache"):
        t=o["tache"]
        for s in(-1,1): out.append(tube([(0,.147,.186),(s*.032,.143,.187),(s*.066,.128,.163),(s*.09,.137+t*.012,.135)],[.012,.0165*t,.0115*t,.002],hair))
    if o.get("beard"):
        L=o["beard"]
        k=[ell((0,.072,.085),(.082*w,.05+.03*L,.068),hair),ell((0,.045-.05*L,.1),(.05,.06+.055*L,.045),hair)]
        for s in(() if o.get("cover") else (-1,1)): k+=[tube([(s*.163*w,.21,.02),(s*.146*w,.13,.055),(s*.08*w,.076,.112)],[.014,.028,.036],hair)]
        out.append(blend(k,hair,PLAIN,.01,3,.35))
    if hc:
        c=hexc(hc);peak=o.get("peak",0)
        # A real cloth hood with an opening around the face
        ow,oh=(.128,.158) if not peak else (.15,.178);oy=.205 if not peak else .215
        r=(.207,.223,.217) if not peak else (.225,.235,.235)
        sh=ell((0,.245,-.02),r,c,STRIPE if peak else PLAIN,44,30)
        for v in sh.v:
            if peak and v[2]<0: v[1]+=.18*max(0,(v[1]-.3)/.18)*min(1,-v[2]/.12);v[2]-=.10*max(0,(v[1]-.3)/.18)
            v*=1+.012*math.sin(v[1]*42+v[0]*13)
        sh.keep(lambda q:not(q[2]>0 and (q[0]/ow)**2+((q[1]-oy)/oh)**2<1) and q[1]>.03)
        out.append(sh)
        rim=[]
        for i in range(25):
            a=math.tau*i/24;x=ow*1.03*math.sin(a);y=oy+oh*1.03*math.cos(a)
            zz=max(0,1-(x/r[0])**2-((y-.245)/r[1])**2)**.5*r[2]-.02;rim.append((x,y,zz))
        out.append(tube(rim,.0135,c if not peak else hexc(o["trim"]),PLAIN,8,2))
        out.append(lathe(smooth([(-.15,.2,.165,0,-.005),(-.09,.18,.155,0,0),(-.02,.135,.13,0,0),(.05,.125,.14,0,.0),(.12,.15,.15,0,-.03)]),c,STRIPE if peak else PLAIN,36,.05,False,1.2))
        if not peak:
            for j in range(3): out.append(tube([(-.13,.07-j*.03,.075),(0,.035-j*.034,.147+j*.012),(.14,.075-j*.03,.07)],.0125,[x*(.9-.07*j) for x in c]))
            out.append(tube([(-.1,.37,.1),(0,.386,.128),(.1,.37,.1)],.008,hexc("ffd98a"),SHINY))
    out+=hat(o,w)
    return out
def hat(o,w):
    h=o.get("hat");r=[]
    if h=="fez":
        red=hexc("a81f2b");dk=hexc("701420")
        r=[lathe(smooth([(.335,.171,.178),(.37,.17,.177),(.47,.147,.152),(.488,.139,.144)],3),red,PLAIN,40),lathe([(.488,.139,.144),(.496,.128,.133),(.4965,.001,.001)],red,PLAIN,40),lathe([(.333,.174,.181),(.347,.175,.182),(.352,.171,.178)],dk,PLAIN,40),
           tube([(0,.498,0),(.07,.505,-.03),(.135,.487,-.07),(.158,.42,-.09)],.005,hexc("16110f"))]
        for i in range(9): r.append(tube([(.158,.425,-.09),(.16+.012*math.sin(i*.7),.38,-.092+.012*math.cos(i*.7)),(.162+.019*math.sin(i*.7),.325,-.094+.019*math.cos(i*.7))],[.005,.0055,.003],hexc("16110f"),seg=5))
        r.append(ell((.158,.424,-.09),(.013,.013,.013),hexc("e0a93a"),SHINY));z=(0,0,-.012)
    elif h=="straw":
        s=hexc("d9ab5a");d=hexc("b98439")
        prof=[(.335,.36,.355),(.342,.33,.325),(.352,.25,.25),(.357,.187,.193),(.42,.168,.172),(.475,.13,.135),(.498,.06,.065),(.503,.002,.002)]
        r=[lathe(smooth(prof,3),s,PLAIN,48,.02),lathe([(.333,.36,.355),(.35,.19,.195)],d,PLAIN,48,.02,False)]
        for i in range(5): r.append(tube([((.345-i*.034)*math.sin(a),.343+i*.0035,(.34-i*.032)*math.cos(a)) for a in np.linspace(0,math.tau,25)],.0042,d,seg=5,k=1))
        r.append(lathe([(.36,.189,.195),(.4,.18,.185)],hexc("8c2430"),PLAIN,40,0,False))
        for i in range(8):
            a=math.tau*i/8;r.append(ell((.182*math.sin(a),.38,.188*math.cos(a)),(.013,.013,.013),hexc("1f6d74")))
    elif h=="cap":
        c=hexc("c22333");sh=ell((0,.302,-.015),(.196,.172,.2),c,PLAIN,32,20).keep(lambda q:q[1]>.296);r=[sh,tube([(0,.47,-.015),(0,.478,-.015)],.013,hexc("15744a"))]
        b=ell((0,.304,-.2),(.125,.014,.115),hexc("15744a"));r.append(b)
        for i in range(6):
            a=math.pi*i/3;r.append(tube([(.199*math.sin(a)*math.cos(t),.302+.174*math.sin(t),-.015+.203*math.cos(a)*math.cos(t)) for t in(0,.4,.8,1.2,1.5)],.0022,hexc("7d1420"),seg=5))
    elif h=="gnawa":
        c=hexc("20303f");r=[ell((0,.29,-.012),(.197,.205,.2),c,PLAIN,32,20).keep(lambda q:q[1]>.3)]
        for y,s,nn in((.315,.2,18),(.365,.188,16),(.415,.158,13)):
            for i in range(nn):
                a=math.tau*i/nn;r.append(ell((s*math.sin(a),y,s*1.015*math.cos(a)-.012),(.011,.0085,.0095),hexc("fff3dc"),SHINY,8,6))
            r.append(tube([(s*math.sin(a),y+.022,s*1.01*math.cos(a)-.012) for a in np.linspace(0,math.tau,25)],.0055,hexc("d0402f"),k=1,seg=6))
        r.append(tube([(0,.49,-.012),(.03,.55,-.03),(.13,.52,-.09),(.215,.4,-.11)],.006,hexc("d0402f")))
        for i in range(8): r.append(tube([(.215,.405,-.11),(.217+.02*math.sin(i*.8),.33,-.112+.02*math.cos(i*.8))],[.006,.003],hexc("d0402f"),seg=5))
    elif h=="police":
        c=hexc("223f66");r=[lathe(smooth([(.335,.186,.192),(.385,.187,.193),(.41,.225,.23,0,.0),(.44,.236,.243,0,0),(.46,.215,.222,0,-.005),(.468,.02,.02,0,-.01)],4),c,PLAIN,40),lathe([(.338,.19,.196),(.378,.191,.197)],hexc("0a0f18"),SHINY,40,0,False),tube([(-.185,.352,.05),(0,.347,.2),(.185,.352,.05)],.006,hexc("e4ad3c"),SHINY)]
        v=ell((0,.327,.165),(.155,.012,.105),hexc("07090d"),SHINY,28,8).rot(.22,0,0,(0,.33,.12));r.append(v)
        r+=[ell((0,.405,.212),(.026,.03,.012),hexc("e4ad3c"),SHINY),ell((0,.405,.222),(.013,.015,.007),hexc("b3202c"),SHINY)]
        for s in(-1,1): # aviators
            g=ell((s*.069,.22,.171),(.049,.041,.014),hexc("0a0d12"),SHINY).rot(0,s*.22,0,(s*.069,.22,.171));r+=[g,tube([(s*.112,.235,.165),(s*.18,.235,.05),(s*.187,.22,-.01)],.0045,hexc("e4ad3c"),SHINY)]
        r.append(tube([(-.03,.236,.189),(0,.241,.198),(.03,.236,.189)],.0045,hexc("e4ad3c"),SHINY))
    return r

ROBE=[(-.69,.30,.265),(-.45,.268,.235),(-.15,.225,.2),(.1,.208,.172),(.32,.226,.162),(.44,.232,.15),(.51,.185,.128),(.55,.125,.105),(.585,.085,.082)]
def rz(y,prof):
    p=[(a[0],a[2]) for a in prof];return float(np.interp(y,[a[0] for a in p],[a[1] for a in p]))
def scaled(prof,w): return [(y,a*(1+(w-1)*(1 if y<.4 else .4)),b*(1+(w-1)*(1.35 if -.3<y<.25 else .5))) for y,a,b in prof]
def djellaba(o):
    c=hexc(o["coat"]);t=hexc(o["trim"]);pr=scaled(ROBE,o.get("w",1));sd=o["i"]*1.7
    out=[lathe(smooth(pr,6),c,STRIPE if o.get("stripe",1) else PLAIN,60,.042,seed=sd)]
    y,a,b=pr[0];out.append(lathe([(y-.004,a*.99,b*.99),(y-.004,a*1.015,b*1.017),(y+.03,a*1.008,b*1.01)],t,PLAIN,60,.042,False,sd))
    out.append(tube([(0,yy,rz(yy,pr)+.003) for yy in(.555,.45,.3,.15,0,-.12)],.0085,t,flat=.6))
    for s in(-1,1): out.append(tube([(s*.02,yy,rz(yy,pr)+.0005) for yy in(.54,.45,.3,.15,0,-.12)],.0035,t,seg=5))
    for i in range(9): out.append(ell((0,.49-i*.052,rz(.49-i*.052,pr)+.012),(.0095,.0095,.0075),t,PLAIN,8,6))
    if not o.get("peak") and not o.get("cover"):
        k=[tube([(-.02,.555,.105),(-.115,.575,.04),(-.115,.575,-.06),(0,.555,-.135),(.115,.575,-.06),(.115,.575,.04),(.02,.555,.105)],[.018,.034,.042,.052,.042,.034,.018],c),
           ell((0,.46,-.17),(.12,.13,.052),c),tube([(0,.42,-.185),(0,.30,-.19),(0,.2,-.175)],[.085,.048,.008],c)]
        out.append(blend(k,c,STRIPE,.012,5,.35))
        out.append(tube([(-.095,.56,-.172),(0,.548,-.222),(.095,.56,-.172)],.0075,t))
    if o.get("belt"):
        g=hexc("d9a035");y=.09;a=.214*o.get("w",1);b=rz(y,pr)
        out.append(lathe([(y-.04,a*1.05,b*1.06),(y-.03,a*1.075,b*1.09),(y+.03,a*1.065,b*1.08),(y+.04,a*1.03,b*1.05)],g,SHINY,48,0,False))
        for i in range(16):
            q=math.tau*i/16;out.append(ell((a*1.07*math.sin(q),y,b*1.09*math.cos(q)),(.014,.017,.012),hexc("b8303c" if i%2 else "1f7f78"),SHINY,8,6))
        out.append(ell((0,y,b*1.09),(.045,.045,.018),g,SHINY))
    if o.get("satchel"):
        l=hexc("6e3b20");out.append(tube([(-.12,.52,.02),(-.05,.42,.17),(.1,.18,.19),(.235,-.03,.06)],.013,l,flat=.4));out.append(tube([(-.12,.52,.0),(-.03,.4,-.2),(.12,.15,-.21),(.235,-.03,-.04)],.013,l,flat=.4))
        out.append(blend([ell((.262,-.12,.01),(.042,.09,.105),l),ell((.255,-.16,.01),(.045,.07,.11),l)],l,PLAIN,.012,3,.4));out.append(ell((.305,-.12,.01),(.008,.015,.015),hexc("e0a93a"),SHINY))
    return out
def jersey(o):
    c=hexc("c22333");g=hexc("15744a");w=hexc("fff1dc");pr=[(-.09,.182,.142),(.05,.178,.138),(.25,.195,.142),(.4,.222,.14),(.47,.21,.128),(.515,.15,.108),(.54,.115,.095),(.565,.082,.078)]
    out=[lathe(smooth(pr,6),c,PLAIN,48,.022,seed=.6),lathe([(-.095,.18,.14),(-.095,.186,.146),(-.065,.184,.144)],g,PLAIN,48,.022,False,.6),lathe([(.545,.099,.092),(.572,.09,.087),(.575,.08,.078)],g,PLAIN,32,0,False)]
    f=rz(.3,pr)
    star=[];pts=[(math.sin(i*math.tau*2/5)*.036+.085,.35+math.cos(i*math.tau*2/5)*.036) for i in range(6)];pts=[(x,y,rz(y,pr)*math.sqrt(1-(x/.21)**2)+.002) for x,y in pts]
    out.append(tube(pts,.0042,g,k=1,seg=5))
    # number 10 on the back
    for a in([(.05,.4),(.05,.18)],[(-.075,.39),(-.03,.4),(-.015,.29),(-.03,.18),(-.075,.19),(-.09,.29),(-.075,.39)]):
        out.append(tube([(x,y,-rz(y,pr)*math.sqrt(max(0,1-(x/.2)**2))-.002) for x,y in a],.0135,w,k=6,flat=.35))
    out.append(lathe(smooth([(-.16,.158,.132),(-.06,.172,.136),(.0,.17,.13)]),hexc("1b2027"),PLAIN,32))
    return out
def uniform(o):
    c=hexc("2a4a74");n=hexc("0b1018");g=hexc("e4ad3c");pr=[(-.2,.216,.178),(-.08,.198,.165),(.05,.19,.155),(.25,.215,.16),(.4,.236,.154),(.475,.222,.136),(.515,.165,.118),(.54,.125,.102),(.575,.085,.082)]
    out=[lathe(smooth(pr,6),c,PLAIN,48,.018),lathe([(.535,.112,.1),(.585,.09,.09)],hexc("10203a"),PLAIN,32,0,False),lathe([(-.02,.199,.166),(-.02,.206,.173),(.04,.204,.17),(.04,.196,.162)],n,SHINY,48,0,False),ell((0,.01,.17),(.034,.027,.011),g,SHINY)]
    out.append(tube([(-.17,.46,.09),(-.08,.33,.162),(.06,.16,.171),(.17,.03,.1)],.03,hexc("f2b521"),flat=.22));out.append(tube([(-.17,.46,-.08),(-.08,.33,-.166),(.06,.16,-.176),(.17,.03,-.1)],.03,hexc("f2b521"),flat=.22))
    for i in range(5): out.append(ell((0,.45-i*.085,rz(.45-i*.085,pr)+.004),(.0115,.0115,.008),g,SHINY,8,6))
    for s in(-1,1):
        out+=[lathe([(-.006,.055,.05),(.01,.055,.05),(.012,.05,.045)],g,PLAIN,16).rot(0,0,-s*.42).at((s*.185,.505,0)),ell((s*.1,.32,.152),(.042,.006,.008),n)]
        for q in range(7): out.append(tube([(s*(.222),.488,-.04+q*.0133),(s*.238,.452,-.044+q*.0147)],.0045,g,seg=5))
    out+=[ell((.1,.37,.15),(.021,.026,.009),g,SHINY),ell((-.215,-.05,.02),(.03,.055,.035),n),tube([(-.225,-.01,.02),(-.23,.06,.03)],.008,n)]
    return out
CAST=[
 dict(coat="2fa398",trim="f0d28a",skin="d79a6b",hat="fez",tache=1.25,w=1.16,shoes="e0a53a",frown=-.003),
 dict(coat="e0a63e",trim="5a341c",skin="b87b50",hat="straw",beard=.25,tache=1.0,w=1.0,shoes="8a4a26",satchel=1,nose=1.15),
 dict(coat="e0694c",trim="ffd98a",skin="e8b88c",lady=1,cover="f3e2c4",stripe=0,belt=1,w=.93,shoes="d9a035",iris="5a6a2c",smile=.014),
 dict(coat="c22333",trim="15744a",skin="a86c45",young=1,hat="cap",w=.95,shoes="f2efe8",jersey=1,smile=.016),
 dict(coat="a96a50",trim="e8cfa0",skin="d9a377",cover="a96a50",peak=1,beard=1.0,tache=1.1,hair="e9e4da",old=1,w=1.07,shoes="f0cf52",nose=1.2,brow=.0135),
 dict(coat="efe3c8",trim="2b6f9c",skin="8a5638",hat="gnawa",beard=.05,w=1.02,shoes="b5472c",stripe=0,smile=.013),
 dict(coat="2a4a74",trim="e4ad3c",skin="c98d5e",hat="police",tache=1.5,w=1.08,shoes="0d0f13",guard=1,frown=-.012,smile=-.004,brow=.013)]
TINTS={}
def build(i,o):
    o["i"]=i;sk=hexc(o["skin"]);c=hexc(o["coat"]);t=hexc(o["trim"]);m=STRIPE if o.get("stripe",1) else PLAIN
    parts={"body":(jersey(o) if o.get("jersey") else uniform(o) if o.get("guard") else djellaba(o)),"head":head(o)}
    sx=.186+(o.get("w",1)-1)*.1
    for n,s in(("arm0",-1),("arm1",1)):
        if o.get("jersey"):
            a=[lathe(smooth([(-.24,.075,.08),(-.1,.077,.083),(0,.072,.08),(.05,.045,.055),(.06,.01,.01)]),c,PLAIN,24,.02),lathe([(-.245,.073,.078),(-.245,.079,.084),(-.215,.078,.083)],t,PLAIN,24,.02,False),lathe(smooth([(-.56,.03,.033),(-.42,.04,.043),(-.3,.043,.046),(-.2,.046,.05)]),sk,SKIN,18)]
            if s<0: a.append(lathe([(-.53,.037,.04),(-.5,.038,.041)],hexc("15181d"),SHINY,18))
        elif o.get("guard"): a=sleeve(c,t,PLAIN,.062)
        else: a=sleeve(c,t,m,.106 if o.get("lady") else .096)
        parts[n]=a+[hand(sk,s)]
    pants=hexc("1b2027" if o.get("jersey") else "14243a") if o.get("jersey") or o.get("guard") else [x*.55 for x in c]
    for n in("leg0","leg1"):
        L=leg(pants,.08 if o.get("jersey") or o.get("guard") else .062,.056 if o.get("jersey") or o.get("guard") else .042)
        if o.get("jersey"): L+=[tube([((-1 if n=="leg0" else 1)*r,y,0) for r,y in((.092,0),(.088,-.2),(.079,-.42),(.066,-.62),(.059,-.76))],.008,hexc("c22333"))]
        s=shoe(hexc(o["shoes"]),"d9dde0" if o.get("jersey") else "050608") if o.get("jersey") or o.get("guard") else babouche(hexc(o["shoes"]))
        parts[n]=L+s
    for q in parts["head"]: q.v=q.v*1.1
    place={"body":(0,.87,0),"head":(0,1.47,0),"arm0":(-sx,1.345,0),"arm1":(sx,1.345,0),"leg0":(-.088,.86,0),"leg1":(.088,.86,0)}
    finish("c%d_"%i,parts,place)
def finish(pre,parts,place,rays=28,reach=.42,dark=.5):
    allv=[];allf=[]
    for n,ps in parts.items():
        for p in ps:
            k=len(allv);allv+=[Vector(q) for q in p.v+np.array(place[n])];allf+=[[a+k for a in f] for f in p.f]
    bvh=BVHTree.FromPolygons(allv,allf);rnd=random.Random(4);dirs=[]
    for _ in range(rays):
        d=Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1)));dirs.append(d.normalized())
    import bmesh
    for n,ps in parts.items():
        v=[];f=[];col=[]
        for p in ps:
            k=len(v);v+=list(map(tuple,p.v));f+=[[a+k for a in q] for q in p.f];col+=[(*p.c,p.m)]*len(p.v)
        me=mesh(P(v,f,0));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.shade_smooth()
        ca=me.color_attributes.new("Col","FLOAT_COLOR","POINT");o=Vector(place[n])
        for vert in me.vertices:
            nn=vert.normal;nn=Vector((nn.x,nn.z,-nn.y));q=Vector(v[vert.index])+o+nn*.006;hit=0
            for d in dirs:
                e=d if d.dot(nn)>0 else -d
                h=bvh.ray_cast(q,(e+nn*.35).normalized(),reach)
                if h[0] is not None: hit+=1-h[3]/reach
            k=1-(1-dark)*min(1,hit/rays*1.25);c=col[vert.index]
            ca.data[vert.index].color=(c[0]*k,c[1]*k,c[2]*k,c[3])
        me.color_attributes.active_color=ca;me.color_attributes.render_color_index=0
        ob=bpy.data.objects.new(pre+n,me);bpy.context.collection.objects.link(ob)
        TINTS[pre]=TINTS.get(pre,0)+len(me.polygons)
for i,o in enumerate(CAST): build(i,o)
print("TRIS",TINTS)
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE,"game","people.glb"),export_format="GLB",export_yup=True,export_vertex_color="ACTIVE",export_all_vertex_colors=False,export_materials="NONE",export_animations=False) if False else None
def export(path):
    kw=dict(filepath=path,export_format="GLB",export_yup=True,export_animations=False)
    props=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if "export_vertex_color" in props: kw["export_vertex_color"]="ACTIVE"
    if "export_active_vertex_color_when_no_material" in props: kw["export_active_vertex_color_when_no_material"]=True
    bpy.ops.export_scene.gltf(**kw)
export(os.path.join(HERE,"game","people.glb"))
