extends SceneTree

func _initialize():
	call_deferred("check_music")

func check_music():
	var sound=load("res://sound.gd").new()
	root.add_child(sound)
	var menu=sound.beds.music_menu.node
	var cue=sound.beds.music_round.node
	var crowd=sound.beds.ambience_market.node
	var failed=false
	for row in [[false,0,true,false],[true,90,false,false],[true,31,false,false],
			[true,30,false,true],[true,10,false,true],[false,0,true,false],
			[true,12,false,true],[true,0,false,false],[true,90,false,false]]:
		for frame in 6:
			sound.mood(row[0],0.5,false,0.05,row[1])
		if menu.playing!=row[2] or cue.playing!=row[3] or not crowd.playing:
			printerr("Unexpected music at ",row)
			failed=true
		if row[1]==12 and cue.get_playback_position()<17.9:failed=true
		if row[1]==30:
			cue.stop()
			sound.mood(true,0.5,false,0.05,30)
			if cue.playing:failed=true
			sound.mood(true,0.5,false,0.2,31)
	if cue.stream.loop or not menu.stream.loop:failed=true
	print("Music timing passed: ",not failed)
	sound.shutdown()
	await create_timer(0.25).timeout
	sound.queue_free()
	await process_frame
	quit(1 if failed else 0)
