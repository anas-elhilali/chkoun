extends SceneTree
const Round=preload("res://match.gd")
func _initialize():
	seed(4)
	var g=Round.new()
	for i in 8:g.enter(i+1,"p")
	g.settings.density=2
	g.settings.length=3
	g.start()
	g.seconds=120
	var ts=[]
	for i in 1500:
		var a=Time.get_ticks_usec()
		g.step(0.0166)
		g.snapshot(1)
		ts.append((Time.get_ticks_usec()-a)/1000.0)
	ts.sort()
	print("rules work ms median ",ts[750]," 99% ",ts[1485]," worst ",ts[-1])
	quit()
