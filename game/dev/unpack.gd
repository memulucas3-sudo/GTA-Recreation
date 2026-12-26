extends SceneTree
## Writes every packed resource again without Godot's own 4 KB packing: -- <list file> <target folder>. The app file packs them as a whole afterwards, which is a quarter smaller.
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var n := 0; var bad := 0
	for p: String in FileAccess.get_file_as_string(a[0]).split("\n", false):
		var r: Resource = ResourceLoader.load("res://" + p, "", ResourceLoader.CACHE_MODE_IGNORE); var o: String = a[1] + "/" + p
		DirAccess.make_dir_recursive_absolute(o.get_base_dir())
		if r == null or ResourceSaver.save(r, o) != OK: bad += 1; print("cannot rewrite ", p)
		else: n += 1
	print("rewritten ", n, " bad ", bad); quit(1 if bad else 0)
