extends SceneTree
func _init() -> void:
	for a in OS.get_cmdline_user_args():
		for k in [[Image.ASTC_FORMAT_4x4, "4"], [Image.ASTC_FORMAT_8x8, "8"]]:
			var im := Image.load_from_file(a); im.convert(Image.FORMAT_RGBA8); im.compress(Image.COMPRESS_ASTC, Image.COMPRESS_SOURCE_GENERIC, k[0]); im.decompress(); im.convert(Image.FORMAT_RGBA8); im.save_png(a.get_basename() + "_" + k[1] + ".png")
	quit()
