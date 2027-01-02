extends SceneTree
## build/cars/*.bin -> res://art/cars/*.res
func _init() -> void:
	var body := ShaderMaterial.new(); body.shader = load("res://shaders/car.gdshader"); var glass := ShaderMaterial.new(); glass.shader = load("res://shaders/car_glass.gdshader")
	for n in ["car_a", "car_b"]:
		body.set_shader_parameter("t" + n[4], load("res://art/cars/%s.ctexarray" % n))
	ResourceSaver.save(body, "res://art/mat/car.tres"); ResourceSaver.save(glass, "res://art/mat/car_glass.tres"); body = load("res://art/mat/car.tres"); glass = load("res://art/mat/car_glass.tres")
	var src := ProjectSettings.globalize_path("res://").path_join("../build/cars/"); DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://art/cars")); var lay: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(src + "layers.json")) if FileAccess.file_exists(src + "layers.json") else {}; var only := OS.get_cmdline_user_args(); var rep := ""
	for fn in DirAccess.get_files_at(src):
		if not fn.ends_with(".bin") or (only.size() and not only.has(fn.get_basename())): continue
		var f := FileAccess.open(src + fn, FileAccess.READ); f.get_32(); var hn := f.get_32(); var h: Dictionary = JSON.parse_string(f.get_buffer(hn).get_string_from_utf8()); var base := 8 + hn; var K := CarKind.new(); K.meta = h.meta; K.meta.layers = lay.get(fn.get_basename(), [0, 0])
		lamps(K, h.lods[0].body, f, base)
		for lod in h.lods:
			var m := ArrayMesh.new()
			for nm in ["body", "glass"]:
				if not lod.has(nm): continue
				var s: Dictionary = lod[nm]; var rd := func(r: Array) -> PackedByteArray: f.seek(base + int(r[0])); return f.get_buffer(int(r[1]))
				var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = rd.call(s.P).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = rd.call(s.N).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = rd.call(s.U).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = rd.call(s.V).to_vector2_array(); a[Mesh.ARRAY_CUSTOM0] = rd.call(s.X).to_float32_array(); a[Mesh.ARRAY_INDEX] = rd.call(s.I).to_int32_array(); var cb: PackedByteArray = rd.call(s.C); var col := PackedColorArray(); col.resize(int(s.n))
				for i in int(s.n): col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2], cb[i * 4 + 3])
				a[Mesh.ARRAY_COLOR] = col; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); var i := m.get_surface_count() - 1; m.surface_set_name(i, nm); m.surface_set_material(i, body if nm == "body" else glass)
			K.lods.append(m)
		ResourceSaver.save(K, "res://art/cars/" + fn.get_basename() + ".res", ResourceSaver.FLAG_COMPRESS); rep += fn.get_basename() + " "
	print("cars: ", rep); quit()
## Where the left headlamp and the left rear lamp shine from: the middle of the foremost (hindmost) glass with that material
func lamps(K: CarKind, s: Dictionary, f: FileAccess, base: int) -> void:
	var rd := func(r: Array) -> PackedByteArray: f.seek(base + int(r[0])); return f.get_buffer(int(r[1]))
	var P: PackedVector3Array = rd.call(s.P).to_vector3_array(); var V: PackedVector2Array = rd.call(s.V).to_vector2_array(); var I: PackedInt32Array = rd.call(s.I).to_int32_array()
	for q: Array in [["head", 4, 1.0], ["tail", 5, -1.0]]:
		var far_ := -INF; var L := []
		for i in range(0, I.size(), 3):
			if int(V[I[i]].x) % 32 != int(q[1]): continue
			var c := (P[I[i]] + P[I[i + 1]] + P[I[i + 2]]) / 3.0; var n := (P[I[i + 1]] - P[I[i]]).cross(P[I[i + 2]] - P[I[i]]) * 0.5
			if c.x < -0.02 or absf(n.normalized().z) < 0.3: continue
			L.append([c, n.length()]); far_ = maxf(far_, c.z * float(q[2]))
		var m := Vector3.ZERO; var w := 0.0; var lo := Vector3.INF; var hi := -Vector3.INF
		for t: Array in L:
			if (t[0] as Vector3).z * float(q[2]) > far_ - 0.45: m += t[0] * float(t[1]); w += t[1]; lo = lo.min(t[0]); hi = hi.max(t[0])
		if w <= 0.0: K.meta[q[0]] = [0.0, 0.7, 0.0]; print(K.meta.get("kind", "?"), " has no ", q[0], " lamp"); continue
		m /= w; m.z = far_ * float(q[2]); K.meta[q[0]] = [snappedf(m.x, 0.001), snappedf(m.y, 0.001), snappedf(m.z, 0.001)]; print("  ", q[0], " ", K.meta[q[0]], "  from ", lo.snappedf(0.01), " to ", hi.snappedf(0.01))
