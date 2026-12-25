extends SceneTree
# Package the existing game icon at the sizes used by Windows Explorer.
func _initialize():
	var svg=FileAccess.get_file_as_string("res://Fez.svg")
	var sizes=[16,24,32,48,64,128,256]
	var images=[]
	var out=FileAccess.open("res://Fez.ico",FileAccess.WRITE)
	out.store_16(0)
	out.store_16(1)
	out.store_16(sizes.size())
	var offset=6+16*sizes.size()
	for width in sizes:
		var pixels=Image.new()
		if pixels.load_svg_from_string(svg,float(width)/128.0)!=OK:
			quit(1)
			return
		var png=pixels.save_png_to_buffer()
		images.append(png)
		out.store_8(width%256)
		out.store_8(width%256)
		out.store_16(0)
		out.store_16(1)
		out.store_16(32)
		out.store_32(png.size())
		out.store_32(offset)
		offset+=png.size()
	for png in images:out.store_buffer(png)
	out.close()
	quit()

