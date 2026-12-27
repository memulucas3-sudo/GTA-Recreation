extends SceneTree
## build/props/*.bin -> res://art/props/*.res with three detail levels. Args: optional kind names, "plants" for the vegetation folder.
func _init() -> void:
	var mats := {trim = load("res://art/mat/trim.tres"), atlas = load("res://art/mat/atlas.tres"), chain = load("res://art/mat/chain.tres")}
	for k in ["leaf", "bark", "ground"]:
		if ResourceLoader.exists("res://art/mat/%s.tres" % k): mats[k] = load("res://art/mat/%s.tres" % k)
	var set_ := OS.get_environment("SET") if OS.has_environment("SET") else "props"; if set_ == "arms": mats.trim = load("res://art/mat/held.tres")
	var src := ProjectSettings.globalize_path("res://").path_join("../build/%s/" % set_); var dst := "res://art/%s/" % set_; DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dst)); var only := OS.get_cmdline_user_args(); var t0 := Time.get_ticks_msec(); var rep := ""
	for fn in DirAccess.get_files_at(src):
		var kind := fn.get_basename()
		if only.size() and not only.has(kind): continue
		var f := FileAccess.open(src + fn, FileAccess.READ); f.get_32(); var hn := f.get_32(); var h: Dictionary = JSON.parse_string(f.get_buffer(hn).get_string_from_utf8()); var base := 8 + hn; var sf := []
		for nm in h.s:
			var s: Dictionary = h.s[nm]; var rd := func(r: Array) -> PackedByteArray: f.seek(base + int(r[0])); return f.get_buffer(int(r[1]))
			var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = rd.call(s.P).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = rd.call(s.N).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = rd.call(s.U).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = rd.call(s.V).to_vector2_array(); a[Mesh.ARRAY_INDEX] = rd.call(s.I).to_int32_array(); var cb: PackedByteArray = rd.call(s.C); var col := PackedColorArray(); col.resize(int(s.n))
			for i in int(s.n): col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2], cb[i * 4 + 3])
			a[Mesh.ARRAY_COLOR] = col; sf.append([nm, a])
		var pk := PropKind.new(); pk.meta = h.meta
		if h.meta.has("lod_of"):                      # hand-built levels: surfaces named trim@0, leaf@1 ...
			for l in 3:
				var m := ArrayMesh.new()
				for q in sf:
					var nm: Array = q[0].split("@")
					if int(nm[1]) == l: add(m, nm[0], q[1], mats)
				pk.lods.append(m)
		else:
			var im := ImporterMesh.new()
			for q in sf: im.add_surface(Mesh.PRIMITIVE_TRIANGLES, q[1], [], {}, null, q[0])
			im.generate_lods(60.0, 25.0, [])
			for l in 3:
				var m := ArrayMesh.new(); var frac: float = [1.0, 0.36, 0.12][l]
				for i in im.get_surface_count():
					var a := im.get_surface_arrays(i); var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var full := idx.size()
					if l > 0:
						for k in im.get_surface_lod_count(i):
							var c := im.get_surface_lod_indices(i, k)
							if c.size() >= mini(int(full * frac), 36) or c.size() >= full * frac * 0.6: idx = c
							if c.size() <= full * frac: break
					add(m, im.get_surface_name(i), compact(a, idx), mats)
				pk.lods.append(m)
		if set_ == "props" and not kind.begins_with("tree_") and not kind.begins_with("palm"):
			for l in 2: shade(pk.lods[l], pk.lods[l + 1])
		ResourceSaver.save(pk, dst + kind + ".res", ResourceSaver.FLAG_COMPRESS); rep += "%s %s | " % [kind, "/".join(pk.lods.map(func(m): return str(tri(m))))]
	print(rep); print((Time.get_ticks_msec() - t0) / 1000.0, " s"); quit()
## Shadow shape of m made from the lighter mesh lo: positions only, one surface for each surface of m and the same bounding boxes (the engine unpacks both with the box of m)
func shade(m: ArrayMesh, lo: ArrayMesh) -> void:
	var sh := ArrayMesh.new()
	for i in m.get_surface_count():
		var P: PackedVector3Array = m.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]; var bb := AABB(P[0], Vector3.ZERO)
		for v in P: bb = bb.expand(v)
		var V := PackedVector3Array(); var I := PackedInt32Array(); var j := -1
		for k in lo.get_surface_count(): if lo.surface_get_name(k) == m.surface_get_name(i): j = k
		if j >= 0:
			var a := lo.surface_get_arrays(j); V = a[Mesh.ARRAY_VERTEX]; I = a[Mesh.ARRAY_INDEX]
			for q in V.size(): V[q] = V[q].clamp(bb.position, bb.end)
		else: I = PackedInt32Array([0, 0, 0])
		V.append(bb.position); V.append(bb.end); var o := []; o.resize(Mesh.ARRAY_MAX); o[Mesh.ARRAY_VERTEX] = V; o[Mesh.ARRAY_INDEX] = I; sh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	m.shadow_mesh = sh
func tri(m: ArrayMesh) -> int:
	var n := 0
	for i in m.get_surface_count(): n += m.surface_get_array_index_len(i) / 3
	return n
func add(m: ArrayMesh, nm: String, a: Array, mats: Dictionary) -> void: m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); var i := m.get_surface_count() - 1; m.surface_set_name(i, nm); m.surface_set_material(i, mats[nm])
func compact(a: Array, idx: PackedInt32Array) -> Array:
	var mp := {}; var o := []; o.resize(Mesh.ARRAY_MAX); var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var V := PackedVector2Array(); var C := PackedColorArray(); var I := PackedInt32Array()
	for i in idx:
		if not mp.has(i): mp[i] = P.size(); P.append(a[0][i]); N.append(a[1][i]); C.append(a[3][i]); U.append(a[4][i]); V.append(a[5][i])
		I.append(mp[i])
	o[0] = P; o[1] = N; o[3] = C; o[4] = U; o[5] = V; o[Mesh.ARRAY_INDEX] = I; return o
