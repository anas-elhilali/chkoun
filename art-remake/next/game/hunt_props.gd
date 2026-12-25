extends RefCounted
const D="252d41"
const G="ffb735"
const S="bdd5e2"
const W="fff6e1"
const R="de332a"
const T="158a81"

static func build(w):
	var rack=w.make_node(w,Vector3.ZERO)
	rack.hide()
	for id in range(2001,2009):
		var p=w.make_node(rack,Vector3.ZERO)
		match id:
			2001:
				w.ball(p,S,0,.22,0,.5,.4,.5)
				w.cyl(p,G,0,.045,0,.16,.09,.78)
				w.cyl(p,G,0,.25,0,.252,.032)
				w.cyl(p,S,0,.4,0,.14,.12,1.26)
				w.cyl(p,G,0,.464,0,.19,.028)
				w.cyl(p,S,0,.52,0,.168,.1,.2)
				w.ball(p,G,0,.59,0,.088,.09,.088)
				var last=Vector3(.17,.17,0)
				for tip in [Vector3(.32,.19,0),Vector3(.41,.41,0),Vector3(.51,.47,0)]:
					w.beam(p,S,last,tip,.11-last.x*.16,.76)
					w.ball(p,G if tip.x<0 else S,tip.x,tip.y,0,.065,.065,.065)
					last=tip
				last=Vector3(-.13,.41,0)
				for tip in [Vector3(-.36,.46,0),Vector3(-.43,.31,0),Vector3(-.19,.13,0)]:
					w.beam(p,G,last,tip,.032)
					w.ball(p,G if tip.x<0 else S,tip.x,tip.y,0,.065,.065,.065)
					last=tip
			2002:
				w.box(p,R,0,.46,0,.56,.075,.53)
				for x in [-1,1]:
					for z in [-1,1]:w.beam(p,R,Vector3(x*.27,0,z*.26),Vector3(x*.22,.45,z*.21),.034,1.45)
					w.box(p,R,x*.26,.66,0,.07,.055,.51)
					w.box(p,R,x*.26,.57,.18,.055,.2,.065)
				for i in range(-2,3):w.box(p,R,i*.111,.7,-.26,.076,.53,.052,Vector3(-.12,0,0))
				w.box(p,R,0,.955,-.29,.55,.1,.065)
			2003:
				w.cyl(p,"87d6f4",0,.255,0,.133,.51)
				for y in [.055,.12,.43,.48]:w.cyl(p,"57acd9",0,y,0,.139,.024)
				w.cyl(p,"87d6f4",0,.564,0,.133,.112,.37)
				w.cyl(p,"164ba7",0,.65,0,.061,.073)
				w.cyl(p,"18539e",0,.275,0,.137,.186)
				for y in [.18,.37]:w.cyl(p,W,0,y,0,.139,.018)
				for side in [-1,1]:
					var label=Label3D.new()
					label.font=w.Display
					label.text="Sidi Ali"
					label.font_size=48
					label.pixel_size=.00142
					label.outline_size=0
					label.position=Vector3(0,.275,side*.142)
					label.rotation.y=PI if side<0 else 0
					p.add_child(label)
			2004:
				w.cyl(p,"17695d",0,.39,0,.25,.78,1.24)
				for y in [.065,.71,.8]:w.cyl(p,D,0,y,0,.327 if y>.5 else .27,.05)
				w.ball(p,T,0,.81,0,.64,.37,.64)
				w.box(p,D,0,.874,0,.34,.089,.64)
				for i in 12:
					var t=i*PI/6
					w.beam(p,T,Vector3(sin(t)*.25,.08,cos(t)*.25),Vector3(sin(t)*.3,.69,cos(t)*.3),.017)
			2005:
				w.ball(p,W,0,.232,0,.46,.46,.46,Vector3.ZERO,true)
				for i in 12:
					var y=1-(i+.5)/6.0
					var v=Vector3(sin(i*2.4)*sqrt(1-y*y),y,cos(i*2.4)*sqrt(1-y*y))
					var pt=Vector3.UP*.232+v*.219
					w.beam(p,D,pt-v*.011,pt+v*.012,.086,1,5)
			2006:
				w.box(p,"bc4129",0,.237,0,.432,.474,.235)
				w.ball(p,"ea562f",0,.46,0,.455,.37,.31)
				w.box(p,"ed632e",0,.26,.05,.45,.42,.2)
				w.box(p,D,0,.18,.17,.374,.244,.11)
				w.box(p,G,0,.25,.228,.338,.022,.01)
				w.box(p,W,0,.422,.155,.109,.083,.012)
				for x in [-.146,.146]:w.ball(p,D,x,.325,-.127,.106,.563,.18)
				w.box(p,D,0,.684,0,.14,.028,.042)
				for x in [-.06,.06]:w.box(p,D,x,.652,0,.024,.075,.042)
			2007:
				w.box(p,D,0,.1,0,.86,.2,.71)
				w.box(p,"c6cbd1",0,.62,0,.97,.94,.81)
				for y in [.31,.61,.91]:
					w.box(p,W,0,y,.416,.928,.274,.051)
					w.box(p,D,0,y+.054,.451,.33,.05,.03)
				w.box(p,D,0,1.22,0,.95,.274,.75)
				w.box(p,W,0,1.113,.18,.57,.035,.49)
				w.box(p,W,0,1.42,0,1.07,.17,.89)
				w.box(p,D,0,1.52,0,.95,.05,.76)
				w.box(p,"e7e3d6",0,1.6,0,.93,.12,.74)
				w.box(p,D,.24,1.45,.49,.47,.195,.15)
				w.box(p,"46e8ea",.18,1.454,.57,.25,.123,.02)
				w.ball(p,R,.4,1.45,.57,.066,.066,.04)
				w.box(p,"90a0ad",-.596,1.21,0,.39,.057,.56,Vector3(0,0,-.21))
			2008:
				for z in [-.55,.55]:
					for row in [[.226,D,.145],[.148,S,.156],[.078,T,.17]]:
						w.cyl(p,row[1],0,.226,z,row[0],row[2]).rotation.z=PI/2
				w.ball(p,T,0,.48,-.415,.46,.48,.8)
				w.ball(p,D,0,.725,-.38,.42,.16,.736)
				w.box(p,T,0,.291,0,.382,.1,.8)
				w.ball(p,T,0,.448,.55,.25,.128,.52)
				w.beam(p,T,Vector3(0,.32,.27),Vector3(0,.94,.49),.158,.67)
				w.beam(p,S,Vector3(0,.22,.55),Vector3(0,1,.43),.052)
				w.beam(p,D,Vector3(-.36,1,.43),Vector3(.36,1,.43),.037)
				w.ball(p,T,0,1,.48,.34,.3,.286)
				w.ball(p,"fff0a1",0,1,.574,.218,.22,.12)
				w.box(p,R,0,.56,-.8,.197,.085,.06)
				for x in [-.29,.29]:
					w.beam(p,D,Vector3(x,1,.43),Vector3(x,1.19,.43),.014)
					w.ball(p,S,x,1.19,.43,.145,.111,.04)
		var item={"parts":[],"home":Transform3D.IDENTITY}
		for node in p.get_children():
			if node is MeshInstance3D:
				var bounds=node.transform*node.get_aabb()
				item.bounds=bounds if not item.has("bounds") else item.bounds.merge(bounds)
			item.parts.append({"node":node,"offset":node.transform})
		w.loot[id]=item
