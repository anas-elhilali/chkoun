extends SceneTree
const Round=preload("res://match.gd")
func _initialize():
	var tally={}
	var miss=0
	var hits=0
	var base=int(OS.get_cmdline_user_args()[0])
	for r in range(base,base+7):
		seed(900+r)
		var g=Round.new()
		for i in 4:g.enter(-i-1,"b")
		g.enter(1,"x")
		g.members.erase(1)
		g.members[1]={"name":"h","points":0,"body":-1,"ai":true,"guard":false,"out":false,"score":0.0,"tags":0,"runs":0,"miss":0}
		g.members.erase(-4)
		g.settings.mode=2
		g.start()
		while g.phase=="play":g.step(0.033)
		tally[g.result]=tally.get(g.result,0)+1
		for m in g.members.values():
			miss+=m.miss
			hits+=m.tags
	print("ODDS ",tally," shoppers hit  ",miss," couriers hit ",hits)
	quit()
