extends SceneTree
## build/rooms/*.bin -> art/rooms/*.res.  godot --headless --path . -s dev/import_rooms.gd [-- names]
func _init() -> void:
	var src := ProjectSettings.globalize_path("res://").path_join("../build/rooms/"); DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://art/rooms")); var only := OS.get_cmdline_user_args(); var n := 0; var by := 0
	var mats := {}
	for k in ["room", "pane", "trim"]: mats[k] = load("res://art/mat/%s.tres" % k)
	for f in DirAccess.get_files_at(src):
		if not f.ends_with(".bin") or (only.size() and not only.has(f.get_basename())): continue
		var fa := FileAccess.open(src + f, FileAccess.READ); fa.get_32(); var hn := fa.get_32(); var h: Dictionary = JSON.parse_string(fa.get_buffer(hn).get_string_from_utf8()); var K := RoomKind.new(); K.meta = h.meta; var o := 8 + hn
		var get_ := func(nm: String, mat: String, squash: bool) -> ArrayMesh:
			if not h.s.has(nm): return null
			var s: Dictionary = h.s[nm]; var b := func(r: Array) -> PackedByteArray: fa.seek(o + int(r[0])); return fa.get_buffer(int(r[1]))
			var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = b.call(s.P).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = b.call(s.N).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = b.call(s.U).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = b.call(s.V).to_vector2_array(); a[Mesh.ARRAY_INDEX] = b.call(s.I).to_int32_array()
			var cb: PackedByteArray = b.call(s.C); var col := PackedColorArray(); col.resize(int(s.n))
			for i in int(s.n): col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2], cb[i * 4 + 3])
			a[Mesh.ARRAY_COLOR] = col; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES if squash else 0); m.surface_set_material(0, mats[mat]); return m
		if f.begins_with("front_"): K.mesh = get_.call("trim0", "trim", true); K.glass = get_.call("pane0", "pane", false); K.door = get_.call("trim1", "trim", true); K.door_glass = get_.call("pane1", "pane", false); K.low = get_.call("trim2", "trim", true); K.glass_low = get_.call("pane2", "pane", false)
		else: K.mesh = get_.call("room", "room", false); K.low = get_.call("room1", "room", false); K.glass = get_.call("pane", "pane", false)
		var p := "res://art/rooms/%s.res" % f.get_basename(); ResourceSaver.save(K, p, ResourceSaver.FLAG_COMPRESS); n += 1; by += FileAccess.get_file_as_bytes(p).size()
	print("rooms ", n, "  MB ", by / 1e6); quit()
