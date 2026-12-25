extends SceneTree
# Bot-only rounds: mode players guards rounds
const Round=preload("res://match.gd")
func _initialize():
	var a=Array(OS.get_cmdline_user_args()).map(func(v):return int(v))
	var tally={}
	var miss=0
	var hits=0
	var span=0.0
	var n=0
	var until=Time.get_ticks_msec()+38000
	while n<a[3] and Time.get_ticks_msec()<until:
		seed(900+n)
		var g=Round.new()
		for i in a[1]:g.enter(i+1,"p")
		for m in g.members.values():m.ai=true
		g.settings.mode=a[0]
		g.settings.guards=a[2]
		g.start()
		while g.phase=="play":g.step(0.033)
		tally[g.result]=tally.get(g.result,0)+1
		for m in g.members.values():
			miss+=m.miss
			hits+=m.tags
		span+=g.tick
		n+=1
	print("mode ",a[0]," players ",a[1]," guards ",a[2]," rounds ",n," ",tally," avg s ",roundi(span/n)," shoppers/round ",snappedf(float(miss)/n,0.01)," couriers/round ",snappedf(float(hits)/n,0.01))
	quit()
