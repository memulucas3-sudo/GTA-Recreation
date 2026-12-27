extends SceneTree
## Writes pictures as plain bytes with all their smaller levels, exactly as the importer prepares them before it compresses: args = list.json: [{out, files: [...], size (0 = as it is), across, down, alpha, mips}]
func _init() -> void:
	for arg in OS.get_cmdline_user_args():
		for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(arg)):
			var o := FileAccess.open(q.out, FileAccess.WRITE); var n := 0; var last: Image
			for f: String in q.files:
				var im := Image.load_from_file(f); im.convert(Image.FORMAT_RGBA8); var s := int(q.size); var a := int(q.across); var d := int(q.down)
				if s > 0 and im.get_width() != s: im.resize(s, s, Image.INTERPOLATE_CUBIC if im.get_width() < s else Image.INTERPOLATE_LANCZOS)
				if q.alpha: im.fix_alpha_edges()
				var w := im.get_width() / a; var h := im.get_height() / d
				for y in d:
					for x in a:
						last = im.get_region(Rect2i(x * w, y * h, w, h)) if a * d > 1 else im
						if q.mips: last.generate_mipmaps()
						o.store_buffer(last.get_data()); n += 1
			o.close(); print("RAW ", q.out.get_file(), " ", n, " ", last.get_width(), " ", last.get_height(), " ", last.get_mipmap_count() + 1)
	quit()
