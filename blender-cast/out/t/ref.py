import re
def sub(f,prs):
    s=open(f,encoding='utf8').read()
    for a,b in prs:
        assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b)
    open(f,'w',encoding='utf8').write(s)
sub('sculpt.py',[
# --- shoes: rounded toe box, level instep, upright heel
("""        d=ell(P,(0,-L+w*1.05,.02),(w*.97,w*1.1,h*.66))
        d=smin(d,ell(P,(0,-L*.42,.02),(w*.8,L*.42,h*.95)),.16)
        d=smin(d,ell(P,(0,-w*.8,.05),(w*.77,w*.8,h*1.02)),.1)
""","""        t=np.clip((P[...,1]+L*.80)/(L*.48),0,1);H=h*(.70+.30*t*t*(3-2*t))
        d=smax(out2(P,-.012),(P[...,2]-H)*.93,min(.30,h*.72))
"""),
("        s=np.abs(ell(P,(0,-L-.02,h*.35),(w*1.25,L*.46,h*1.3)))       # vamp seam groove",
 "        s=np.abs(P[...,1]+L*.56-.30*w*(P[...,0]/w)**2*2)       # vamp seam groove"),
("        return d+.018*np.exp(-(s/.014)**2)*(P[...,2]>st)",
 "        return d+.016*np.exp(-(s/.016)**2)*(P[...,2]>st)+.012*np.exp(-((P[...,2]-st-.012)/.014)**2)"),
("        for y,z in ((-L*.50,.93),(-L*.60,.82)):\n            p.append((([(-w*.42,y,h*z*.86),(0,y-.02,h*z*1.02),(w*.42,y,h*z*.86)],[.03]*3))".replace('((([','(([') ,
 "        for y,z in ((-L*.40,.985),(-L*.50,.90)):\n            p.append(([(-w*.45,y+.02,h*z*.84),(-w*.22,y,h*z*.97),(w*.22,y,h*z*.97),(w*.45,y+.02,h*z*.84)],[.03]*4))"),
# --- cloth: soft undulation in garments
("        q=1+s.folds[0]*","        c=s.wr*(np.sin(3*th+py*.045+s.top)*np.sin(py*.085+2*th)+.7*np.sin(5*th-py*.06+1.3)*k)\n        off=off+c*np.clip(k*5,0,1)\n        q=1+s.folds[0]*"),
("folds=(0,0),cy=0):\n","folds=(0,0),cy=0,wr=.017):\n        s.wr=wr\n"),
# --- cloth: pinched creases inside bends and stacked above cuffs
("def sleeve(","""def crease(P,c,d,ins,amp,rng,freq=11,ph=0):
    \"\"\"soft valleys running round a limb with axis d, deepest on the side `ins`\"\"\"
    q=P-A(*c);u=q@A(*d);side=q@A(*ins);lat=q@A(*np.cross(d,ins))
    v=(1-np.abs(np.sin(u*freq+ph+.9*np.sin(lat*5+ph)+side*1.6)))**2.2
    return amp*v*np.exp(-(u/rng)**2)*np.clip(.55+side*1.7,.12,1)
def sleeve("""),
("    def ex(P,s):\n","""    di,do=unit(elbow-q[max(0,len(q)//2-6)]),unit(q[min(len(q)-1,len(q)//2+6)]-elbow);dj=unit(di+do);ins=do-di
    bend=min(1,np.linalg.norm(ins)*1.3);ins=ins-dj*(ins@dj);front=np.array((.25,-1,.1));front=unit(front-d*(front@d))
    ins=unit(ins) if np.linalg.norm(ins)>.08 else unit(np.array((0,-1.,0))-dj*(-dj[1]))
    def ex(P,s):
        m=.10*max(r)
        s=s+crease(P,elbow,dj,ins,m*(.35+bend),.30,11,1.0)+crease(P,end-d*(.18+cuffw*.5),d,front,m*.75,.20,12,pts[0][0])
"""),
("        if wr:  # creases gathered inside the elbow\n            e=np.linalg.norm(P-elbow.astype(np.float32),axis=-1); s=s+wr*np.exp(-(e/.38)**2)*np.sin(P[...,2]*24+P[...,0]*11)\n",""),
])
sub('cast/c2.py',[
("        g=np.abs(np.sin(an*4+pol*2.2))\n        return l-r+.019*(1-g)**2",
 "        g=np.abs(np.sin(an*1.5+pol*2.6+seed));e=np.minimum(1,pol*3)\n        return l-r+.050*(1-g)**2.2*e-.005*np.sin(an*12+pol*20.8)*e"),
("        ph=t*math.tau*3\n        pts=q+amp*(np.cos(ph)[:,None]*U+np.sin(ph)[:,None]*V)*np.minimum(1,t*4)[:,None]\n        tubes(name,[(pts,list(np.interp(t,[0,.8,1],[rad,rad*.85,rad*.3])))],'c2 hair',.012,n=1)",
 "        L=[]\n        for k in range(3):   # three locks twisted into one soft curl\n            ph=t*math.tau*1.3+k*math.tau/3;tp=np.interp(t,[0,.35,.8,1],[.9,1,.7,.15])\n            L.append((q+rad*.42*tp[:,None]*(np.cos(ph)[:,None]*U+np.sin(ph)[:,None]*V),list(rad*.72*tp)))\n        tubes(name,L,'c2 hair',.011,n=1)"),
("[(415,128),(395,150),(390,178),(380,192),(384,208),(394,214)],.3,.05,.065","[(412,122),(396,142),(392,164),(380,180),(376,197),(384,210),(393,204)],.3,.05,.078"),
("[(408,140),(405,165),(412,190),(408,204)],.42,.028,.028","[(410,136),(403,158),(408,178),(402,192)],.42,.028,.05"),
("[(510,122),(526,136),(530,154),(541,165),(537,175)],.22,.035,.062","[(508,118),(522,132),(526,148),(539,155),(544,168),(536,176)],.22,.035,.072"),
("[(494,102),(512,97),(524,108),(517,117)],.45,.008,.055","[(488,98),(504,103),(518,109),(526,100),(518,94)],.45,.008,.07"),
])
sub('cast/c4.py',[
("        for k in range(9):\n            a=a0+k/8*5.4;q=r*(1-.35*k/8)","        for k in range(9):\n            a=a0+k/8*4.3;q=r*(1-.45*k/8)"),
("paths.append((pts,[tr]*7+[tr*.85,tr*.6]))","paths.append((pts,[tr*.8,tr,tr*1.05,tr*1.05,tr,tr*.92,tr*.8,tr*.6,tr*.3]))"),
("curl(c+rng.uniform(-.02,.02,3),(x,y,z-.2),.13,.088);blobs.append((c,.11))\n        curl(c+rng.uniform(-.13,.13,3),(x,y,z-.2),.10,.074)",
 "curl(c*1.03+rng.uniform(-.02,.02,3),(x,y,z-.2),.135,.112);blobs.append((c,.14))"),
("    sculpt('pelvis',lambda P:ell(P,W(958,408,0),(.55,.36,.3)),W(890,370,-.5),W(1025,450,.5),.025,'c4 pants')",
 "    la=[W(933,405,-.02),W(938,440,-.03),W(942,470,-.05)];lb=[W(982,405,.0),W(990,440,.06),W(995,470,.12)]\n    sculpt('hips',lambda P:smin(smin(tube(P,la,[.30,.275,.235]),tube(P,lb,[.30,.275,.235]),.12),ell(P,W(958,402,0),(.54,.36,.24)),.15),W(890,365,-.6),W(1035,500,.6),.022,'c4 pants')"),
])
sub('cast/c5.py',[("for py in (320,338)]","for py in (334,349)]"),("folds=(.055,9)","folds=(.075,9)")])
