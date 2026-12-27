extends SceneTree
## Writes every packed resource again without Godot's own 4 KB packing: -- <list file> <target folder>. The app file packs them as a whole afterwards, which is a quarter smaller.
## On the way every number loses the digits nobody can see (a sixteenth of a millimetre on people, four millimetres on collision walls), because what repeats itself packs better.
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var n := 0; var bad := 0; var t := [0, 0]
	for p: String in FileAccess.get_file_as_string(a[0]).split("\n", false):
		var r: Resource = ResourceLoader.load("res://" + p, "", ResourceLoader.CACHE_MODE_IGNORE); var o: String = a[1] + "/" + p
		DirAccess.make_dir_recursive_absolute(o.get_base_dir())
		if r is PersonPart: _part(r)
		elif r is CellData: _cell(r)
		elif r is CarKind or r is PropKind:
			for m: ArrayMesh in r.lods: _mesh(m, 4096.0)
		elif r is CityGraph: r.lane_pts = v3(r.lane_pts, 128.0); r.turn_pts = v3(r.turn_pts, 128.0)
		elif r is County: r.h = f1(r.h, 128.0)
		elif r is FarData: _far(r)
		if r and "height" in r and r.height is PackedFloat32Array: r.height = f1(r.height, 128.0)
		if r and "walk" in r and r.walk is PackedVector3Array: r.walk = v3(r.walk, 128.0)
		for q in ["mesh", "low"]:
			if r and p.begins_with("art/rooms/") and q in r and r.get(q) is ArrayMesh: _mesh(r.get(q), 1024.0)
		if r == null or ResourceSaver.save(r, o) != OK: bad += 1; print("cannot rewrite ", p)
		else: n += 1
	print("rewritten ", n, " bad ", bad); quit(1 if bad else 0)
static func v3(a: PackedVector3Array, k: float) -> PackedVector3Array:
	for i in a.size(): var v := a[i] * k; a[i] = Vector3(roundf(v.x), roundf(v.y), roundf(v.z)) / k
	return a
static func v2(a: PackedVector2Array, k: float) -> PackedVector2Array:
	for i in a.size(): var v := a[i] * k; a[i] = Vector2(roundf(v.x), roundf(v.y)) / k
	return a
static func f1(a: PackedFloat32Array, k: float) -> PackedFloat32Array:
	for i in a.size(): a[i] = roundf(a[i] * k) / k
	return a
func _part(r: PersonPart) -> void:
	for d: Dictionary in r.lods:
		for s: String in d:
			if s.begins_with("shapes"):
				for e: String in d[s]:
					if d[s][e] is PackedVector3Array: d[s][e] = v3(d[s][e], 1024.0 if e.begins_with("n_") else 32768.0)
				continue
			var a: Array = d[s]; a[Mesh.ARRAY_VERTEX] = v3(a[Mesh.ARRAY_VERTEX], 16384.0); a[Mesh.ARRAY_NORMAL] = v3(a[Mesh.ARRAY_NORMAL], 1024.0); a[Mesh.ARRAY_TEX_UV] = v2(a[Mesh.ARRAY_TEX_UV], 16384.0)
			if a[Mesh.ARRAY_TANGENT] != null:
				var T: PackedFloat32Array = a[Mesh.ARRAY_TANGENT]; a[Mesh.ARRAY_TANGENT] = f1(T, 512.0)
			var W: PackedFloat32Array = f1(a[Mesh.ARRAY_WEIGHTS], 1024.0)
			for i in range(0, W.size(), 4): W[i] = 1.0 - W[i + 1] - W[i + 2] - W[i + 3]
			a[Mesh.ARRAY_WEIGHTS] = W; var C: PackedColorArray = a[Mesh.ARRAY_COLOR]
			for i in C.size(): var c := C[i]; C[i] = Color(roundf(c.r * 256.0) / 256.0, roundf(c.g * 256.0) / 256.0, roundf(c.b * 256.0) / 256.0, roundf(c.a * 256.0) / 256.0)
			a[Mesh.ARRAY_COLOR] = C
## Meshes whose places are stored as plain floats: only those are rounded, everything else in them stays as it is
func _mesh(m: ArrayMesh, k: float) -> void:
	if m == null: return
	var S: Array = m.get("_surfaces"); var hit := false
	for s: Dictionary in S:
		if int(s.format) & (Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES | Mesh.ARRAY_FLAG_USE_2D_VERTICES): continue
		var b: PackedByteArray = s.vertex_data; var n: int = int(s.vertex_count) * 12; var f := f1(b.slice(0, n).to_float32_array(), k).to_byte_array(); f.append_array(b.slice(n)); s.vertex_data = f; hit = true
	if hit: m.set("_surfaces", S)
## Trees seen from far away: a MultiMesh buffer
func _far(r: FarData) -> void:
	var T: Array[PackedFloat32Array] = []
	for b in r.trees: T.append(f1(b, 128.0))
	r.trees = T
func _cell(r: CellData) -> void:
	var F: Array[PackedVector3Array] = []
	for f in r.faces: F.append(v3(f, 256.0))
	r.faces = F; var B: Array[PackedFloat32Array] = []
	for b in r.bufs:
		for i in range(0, b.size(), 16):
			for z in 16: var k := 256.0 if z == 3 or z == 7 or z == 11 else 2048.0 if z < 12 else 1024.0; b[i + z] = roundf(b[i + z] * k) / k
		B.append(b)
	r.bufs = B
