extends SceneTree
## build/people/*.bin -> res://art/people/*.res (parts) plus the two people materials
func _init() -> void:
	var src := ProjectSettings.globalize_path("res://").path_join("../build/people/"); var only := OS.get_cmdline_user_args(); var lay: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(src + "layers.json")) if FileAccess.file_exists(src + "layers.json") else {}; var rep := 0; var und: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(src + "under.json")) if FileAccess.file_exists(src + "under.json") else {}
	for n in ["person"]:
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n)
		for t in ["a", "b"]:
			if FileAccess.file_exists("res://art/people/people_%s.ctexarray" % t): m.set_shader_parameter("t" + t, load("res://art/people/people_%s.ctexarray" % t))
		if n == "person": m.set_shader_parameter("tf", load("res://art/hero/fabric.png"))
		ResourceSaver.save(m, "res://art/mat/%s.tres" % n)
	for fn in DirAccess.get_files_at(src):
		if not fn.ends_with(".bin") or fn == "anims.bin" or (only.size() and not only.has(fn.get_basename())): continue
		var f := FileAccess.open(src + fn, FileAccess.READ); f.get_32(); var hn := f.get_32(); var h: Dictionary = JSON.parse_string(f.get_buffer(hn).get_string_from_utf8()); var base := 8 + hn; var K := PersonPart.new(); K.meta = h.meta; if und.has(fn.get_basename()): K.meta.under = und[fn.get_basename()]
		if und.has(fn.get_basename() + "#waist"): K.meta.waist = und[fn.get_basename() + "#waist"]
		if und.has(fn.get_basename() + "#rim"): K.meta.rim = und[fn.get_basename() + "#rim"]
		K.layer = int(lay.get(fn.get_basename(), 0))
		for lod in h.lods:
			var d := {}
			for nm in lod:
				var s: Dictionary = lod[nm]; var rd := func(r: Array) -> PackedByteArray: f.seek(base + int(r[0])); return f.get_buffer(int(r[1]))
				var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = rd.call(s.P).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = rd.call(s.N).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = rd.call(s.U).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = rd.call(s.V).to_vector2_array(); a[Mesh.ARRAY_BONES] = rd.call(s.B).to_int32_array(); a[Mesh.ARRAY_WEIGHTS] = rd.call(s.W).to_float32_array(); _slim(K.meta, a); _twist(K.meta, a)
				if s.has("G"): a[Mesh.ARRAY_TANGENT] = rd.call(s.G).to_float32_array()
				a[Mesh.ARRAY_INDEX] = rd.call(s.I).to_int32_array(); var cb: PackedByteArray = rd.call(s.C); var col := PackedColorArray(); col.resize(int(s.n))
				for i in int(s.n): col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2], cb[i * 4 + 3])
				a[Mesh.ARRAY_COLOR] = col; d[nm] = a
				for e in ["blink", "smile", "mad", "fear"]:
					if s.has("X_" + e): d.get_or_add("shapes" if nm == "body" else "shapes:" + nm, {})[e] = rd.call(s["X_" + e]).to_vector3_array()
					if s.has("Y_" + e): d["shapes" if nm == "body" else "shapes:" + nm]["n_" + e] = rd.call(s["Y_" + e]).to_vector3_array()
			K.lods.append(d)
		ResourceSaver.save(K, "res://art/people/" + fn.get_basename() + ".res", ResourceSaver.FLAG_COMPRESS); rep += 1
	print("people parts: ", rep); quit()

## Forearms follow the turn of the wrist along their length, shoulders keep back from the turn of the upper arm: bones of their own share the skin
var J := {}
func _twist(meta: Dictionary, a: Array) -> void:
	if J.is_empty(): J = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../build/people/skeleton.json")))
	var Q: Array = J.m if float(meta.get("sex", 1)) > 0.5 else J.f; var P: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var B: PackedInt32Array = a[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]; var at := func(i: int) -> Vector3: return Vector3(Q[i][0], Q[i][1], Q[i][2])
	var E := {}; for b in [8, 9, 17, 18]: E[b] = [at.call(b), at.call(b + 1) - at.call(b)]
	for i in P.size():
		for q in 4:
			var b := B[i * 4 + q]; var w := W[i * 4 + q]
			if w < 0.02 or not E.has(b): continue
			var d: Vector3 = E[b][1]; var t: float = (P[i] - E[b][0]).dot(d) / d.length_squared(); var fore := b == 9 or b == 18; var s: float = smoothstep(0.06, 0.92, t) if fore else 1.0 - smoothstep(0.02, 0.62, t); var x := (33 if b < 16 else 47) + (1 if fore else 0)
			if s < 0.03: continue
			var o := 0; for z in 4: if W[i * 4 + z] < W[i * 4 + o]: o = z
			if s > 0.97: B[i * 4 + q] = x; continue
			if o == q or W[i * 4 + o] > minf(s, 1.0 - s) * w:
				if s > 0.5: B[i * 4 + q] = x
			else:
				B[i * 4 + o] = x; W[i * 4 + o] = w * s; W[i * 4 + q] = w * (1.0 - s); var n := 0.0; for z in 4: n += W[i * 4 + z]
				for z in 4: W[i * 4 + z] /= n
	a[Mesh.ARRAY_BONES] = B; a[Mesh.ARRAY_WEIGHTS] = W
## Arms 2.4 cm further in and 8 mm lower on every male part, fading out towards the breastbone and the ribs (peoplepack.py moves the joints alike)
func _slim(meta: Dictionary, a: Array) -> void:
	if int(meta.get("sex", 1)) != 1 or not str(meta.get("kind", "")) in ["top", "skin", "head"]: return
	var P: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var N: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; var B: PackedInt32Array = a[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	for i in P.size():
		var arm := 0.0; var head := 0.0
		for q in 4:
			var b := B[i * 4 + q]; var w := W[i * 4 + q]
			if (b >= 8 and b <= 15) or (b >= 17 and b <= 24) or b >= 33: arm += w
			elif b == 5 or b == 6: head += w
		var p := P[i]; var x := absf(p.x); var g := smoothstep(0.05, 0.185, x) * smoothstep(1.16, 1.40, p.y) * (1.0 - head); var k := maxf(minf(arm, 1.0), g)
		if k <= 0.0: continue
		P[i] = p - Vector3(signf(p.x) * 0.024 * k, 0.008 * k, 0)
		if x < 0.20 and p.y > 1.30 and k < 0.98: N[i] = Vector3(N[i].x * 1.12, N[i].y, N[i].z).normalized()
	a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N
