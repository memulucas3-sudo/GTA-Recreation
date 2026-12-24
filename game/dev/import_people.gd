extends SceneTree
## build/people/*.bin -> res://art/people/*.res (parts) plus the two people materials
func _init() -> void:
	var src := ProjectSettings.globalize_path("res://").path_join("../build/people/"); var only := OS.get_cmdline_user_args(); var lay: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(src + "layers.json")) if FileAccess.file_exists(src + "layers.json") else {}; var rep := 0
	for n in ["person", "hair"]:
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n)
		for t in ["a", "b"]:
			if ResourceLoader.exists("res://art/tex/people_%s.png" % t): m.set_shader_parameter("t" + t, load("res://art/tex/people_%s.png" % t))
		ResourceSaver.save(m, "res://art/mat/%s.tres" % n)
	for fn in DirAccess.get_files_at(src):
		if not fn.ends_with(".bin") or fn == "anims.bin" or (only.size() and not only.has(fn.get_basename())): continue
		var f := FileAccess.open(src + fn, FileAccess.READ); f.get_32(); var hn := f.get_32(); var h: Dictionary = JSON.parse_string(f.get_buffer(hn).get_string_from_utf8()); var base := 8 + hn; var K := PersonPart.new(); K.meta = h.meta; K.layer = int(lay.get(fn.get_basename(), 0))
		for lod in h.lods:
			var d := {}
			for nm in lod:
				var s: Dictionary = lod[nm]; var rd := func(r: Array) -> PackedByteArray: f.seek(base + int(r[0])); return f.get_buffer(int(r[1]))
				var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = rd.call(s.P).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = rd.call(s.N).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = rd.call(s.U).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = rd.call(s.V).to_vector2_array(); a[Mesh.ARRAY_BONES] = rd.call(s.B).to_int32_array(); a[Mesh.ARRAY_WEIGHTS] = rd.call(s.W).to_float32_array(); a[Mesh.ARRAY_INDEX] = rd.call(s.I).to_int32_array(); var cb: PackedByteArray = rd.call(s.C); var col := PackedColorArray(); col.resize(int(s.n))
				for i in int(s.n): col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2], cb[i * 4 + 3])
				a[Mesh.ARRAY_COLOR] = col; d[nm] = a
				for e in ["blink", "smile", "mad", "fear"]:
					if s.has("X_" + e): d.get_or_add("shapes", {})[e] = rd.call(s["X_" + e]).to_vector3_array()
			K.lods.append(d)
		ResourceSaver.save(K, "res://art/people/" + fn.get_basename() + ".res", ResourceSaver.FLAG_COMPRESS); rep += 1
	print("people parts: ", rep); quit()
