extends SceneTree
## godot --headless --path . -s dev/import_mip.gd -- <file.mip> <res://target.res> : a picture that brings its own small copies (so that leaves, blades and hairs keep their cover far away), packed as ASTC 4x4
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var f := FileAccess.open(a[0], FileAccess.READ); var w := f.get_32(); var h := f.get_32(); var im := Image.create_from_data(w, h, true, Image.FORMAT_RGBA8, f.get_buffer(f.get_length() - 8)); var e := im.compress(Image.COMPRESS_ASTC, Image.COMPRESS_SOURCE_GENERIC, Image.ASTC_FORMAT_4x4)
	print(a[1], " ", w, "x", h, " levels ", im.get_mipmap_count(), " format ", im.get_format(), " err ", e, " save ", ResourceSaver.save(ImageTexture.create_from_image(im), a[1], ResourceSaver.FLAG_COMPRESS)); quit()
