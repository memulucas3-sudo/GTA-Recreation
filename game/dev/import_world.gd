extends SceneTree
## Converts build/world/cells/*.bin into engine resources. Run: godot --headless --path game -s dev/import_world.gd [-- c_7_9 ...]
## With the word "part" the quick build of a single town goes into its own folder: res://world_part
var base := "res://world/"; var from := "../build/world/"; var suf := ""
var mats := {}
func _init() -> void:
	var only := Array(OS.get_cmdline_user_args())
	if only.has("part"): only.erase("part"); base = "res://world_part/"; suf = "_part"
	var DST := base + "cells/"; DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DST)); make_materials()
	if "mats" in only: quit(); return
	var far := FarData.new(); var t0 := Time.get_ticks_msec(); var n := 0; var src := ProjectSettings.globalize_path("res://").path_join(from + "cells" + suf + "/"); var bytes := 0; var maxf := 0; var maxp := 0
	if only.is_empty():
		for old in DirAccess.get_files_at(DST): if not FileAccess.file_exists(src + old.get_basename().replace("c_99_99", "ship") + ".bin"): DirAccess.remove_absolute(DST + old)
	for f in DirAccess.get_files_at(src):
		var key := f.get_basename()
		if only.size() and only[0] != "far" and not only.has(key): continue
		if key.begins_with("far_"):
			if only.is_empty() or only[0] == "far": var g := read(src + f); far.groups.append(Vector2i(int(key.split("_")[1]), int(key.split("_")[2]))); far.group_mesh.append(build(g, ["far"], true))
			continue
		var isl := key == "ship"; var ij := Vector2i(99, 99) if isl else Vector2i(int(key.split("_")[1]), int(key.split("_")[2])); if isl: key = "c_99_99"
		var d := read(src + f)
		var m := build(d, ["ground", "terrain", "decal", "atlas"], true); var c := CellData.new(); c.mesh = m
		for k in 4: var tq := build(d, ["trim%d" % k], true); if tq: c.trims.append(tq)
		c.room = build(d, ["room"], false)
		if d.h.x.has("col"):
			var fa := blob(d, d.h.x.col).to_vector3_array(); maxf = maxi(maxf, fa.size() / 3); var pt := []; for i in 36: pt.append(PackedVector3Array())                      # pieces of 32 m, so that no single one takes long to build
			for i in range(0, fa.size(), 3): var m3 := (fa[i] + fa[i + 1] + fa[i + 2]) / 3.0; pt[clampi(int((m3.x + 96.0) / 32.0), 0, 5) + 6 * clampi(int((m3.z + 96.0) / 32.0), 0, 5)].append_array(fa.slice(i, i + 3))
			for a: PackedVector3Array in pt: c.faces.append(a); maxp = maxi(maxp, a.size() / 3)
		var ft := PackedFloat32Array()
		for k in d.h.x:
			if not k.begins_with("p:"): continue
			var a: PackedFloat32Array = blob(d, d.h.x[k]).to_float32_array(); var kind: String = k.substr(2); var cnt := a.size() / 9; var order := []; var cx := 0.0 if isl else -1536.0 + (ij.x + 0.5) * 192.0; var cz := 0.0 if isl else -1536.0 + (ij.y + 0.5) * 192.0
			for i in cnt: order.append([clampi(int((a[i * 9 + 2] + 96.0) / 24.0), 0, 7) * 8 + clampi(int((a[i * 9] + 96.0) / 24.0), 0, 7), i])
			order.sort(); var b := PackedFloat32Array(); b.resize(cnt * 16); var tl := PackedInt32Array(); var last := -1; var pal: Array = PAL.get(kind, [])
			for n_ in cnt:
				var o: int = order[n_][1] * 9; var q := n_ * 16; var sc := a[o + 4]; var co := cos(a[o + 3]) * sc; var si := sin(a[o + 3]) * sc; var x := a[o] + cx; var z := a[o + 2] + cz; var c3 := Color(a[o + 5], a[o + 6], a[o + 7])
				if order[n_][0] != last: last = order[n_][0]; tl.append_array([last, n_, n_])
				tl[tl.size() - 1] = n_ + 1
				if pal.size() and c3.r > 0.97 and c3.g > 0.97 and c3.b > 0.97: c3 = Color(pal[absi(hash(Vector2i(int(x * 3.0), int(z * 3.0)))) % pal.size()]).srgb_to_linear()
				b[q] = co; b[q + 2] = si; b[q + 3] = x; b[q + 5] = sc; b[q + 7] = a[o + 1]; b[q + 8] = -si; b[q + 10] = co; b[q + 11] = z; b[q + 12] = c3.r; b[q + 13] = c3.g; b[q + 14] = c3.b; b[q + 15] = a[o + 8]
				if FT.has(kind): ft.append_array([x, a[o + 1], z, sc, float(FT[kind]), a[o + 3]])
				if lens(kind).size():
					for hd: Array in lens(kind): far.lamps.append_array([x + co * float(hd[0]) + si * float(hd[2]), a[o + 1] + sc * float(hd[1]), z - si * float(hd[0]) + co * float(hd[2]), sc * float(hd[1])])
			c.kinds.append(kind); c.bufs.append(b); c.tiles.append(tl)
		if not (only.size() and only[0] == "far"): ResourceSaver.save(c, DST + key + ".res", ResourceSaver.FLAG_COMPRESS); bytes += FileAccess.get_file_as_bytes(DST + key + ".res").size()
		if isl: n += 1; continue
		var bm := build(d, ["facade", "roof"], true); far.holes.append(holes(bm, ij))
		far.cells.append(ij); far.base.append(bm); far.ground.append(build(d, ["far"], true)); far.trees.append(ft); n += 1
	if only.is_empty() or only[0] == "far": ResourceSaver.save(far, base + "far.res", ResourceSaver.FLAG_COMPRESS)
	print("cells ", n, "  MB ", bytes / 1e6, "  max collision tris ", maxf, " in one piece ", maxp, "  ", (Time.get_ticks_msec() - t0) / 1000.0, " s"); quit()
## The packed corners of the shop fronts that make way for walk-in rooms, so that the game can fold them away and bring them back
var shops_ := {}
func holes(m: ArrayMesh, c: Vector2i) -> PackedByteArray:
	if shops_.is_empty():
		shops_[Vector2i(-9, -9)] = []
		for s: Array in JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join(from + "maps" + suf + "/places.json"))).get("shops", []): shops_.get_or_add(Vector2i(int(s[8]), int(s[9])), []).append([int(s[10]), int(s[11])])
	var out := PackedByteArray()
	if not shops_.has(c): return out
	var q: Dictionary = RenderingServer.mesh_get_surface(m.get_rid(), 0); var v: PackedByteArray = q.vertex_data
	for s: Array in shops_[c]: out.append_array(v.slice(s[0] * 8, (s[0] + s[1] * 4) * 8))
	return out
## where the light comes out of a lamp (the double one has two heads)
var lens_ := {}
func lens(kind: String) -> Array:
	if not lens_.has(kind):
		var r := []; var f := "res://art/props/%s.res" % kind
		if kind.begins_with("lamp") and ResourceLoader.exists(f): var K: PropKind = load(f); var l: Array = K.meta.get("lamp", []); if l.size(): r.append(l); if kind == "lamp_double": r.append([l[0], l[1], -float(l[2])])
		if kind == "stall": r.append([0.0, 2.16, 0.2])
		lens_[kind] = r
	return lens_[kind]
## how readily the paint on a wall flakes off, how strongly run-off shows on it
const CLAD := {"red": [0.0, 0.45], "mixed": [0.0, 0.45], "buff": [0.0, 0.65], "dark": [0.0, 0.35], "painted": [1.0, 0.75], "blotchy": [0.55, 0.95], "fine": [0.35, 1.0], "stained": [0.5, 0.9], "concrete": [0.0, 1.0], "soiled": [0.0, 0.85], "stone": [0.0, 0.85], "ashlar": [0.0, 0.8], "boards": [0.6, 0.6], "sheet": [0.45, 0.9], "oldsheet": [0.3, 0.8], "blocks": [0.0, 0.7]}
const FT := {"tree_plane": 0, "tree_maple": 1, "tree_birch": 2, "tree_oak": 3, "tree_pine": 4, "tree_spruce": 5, "tree_cypress": 6, "tree_apple": 7, "palm": 8, "palm_b": 9}
const PAL := {"newsbox": ["#913430", "#2f527e", "#ad8d33", "#376649", "#ccc9be"], "vending": ["#93322f", "#2c4e7a", "#25706f", "#262a2c"], "milkcrate": ["#35598a", "#943a35", "#6d7174", "#b0943d", "#3a6a4c"], "scooter": ["#8eaca7", "#9e483d", "#ccc4ad", "#303335", "#607890", "#b08741"], "dumpster": ["#385b47", "#364c5f", "#4d4f51", "#5b493a"], "wheelie": ["#375841", "#2d2f31", "#334e67", "#584a3d"], "mailbox": ["#295861", "#71332e", "#3f4345", "#4c6747", "#c7c3b7"], "patio": ["#7f3832", "#d6cdba", "#355848", "#2f445b", "#ae8448"], "container40": ["#743c34", "#304a65", "#385f4b", "#a0683d", "#6c7072", "#bebaaf", "#582e37", "#2d6970", "#97813d"]}          # calmed: faded by sun and salt
func read(p: String) -> Dictionary:
	var f := FileAccess.open(p, FileAccess.READ); f.get_32(); var n := f.get_32(); var h: Dictionary = JSON.parse_string(f.get_buffer(n).get_string_from_utf8()); return {h = h, f = f, o = 8 + n}
func blob(d: Dictionary, r: Array) -> PackedByteArray: d.f.seek(d.o + int(r[0])); return d.f.get_buffer(int(r[1]))
func build(d: Dictionary, names: Array, squash: bool) -> ArrayMesh:
	var m := ArrayMesh.new(); var sh := ArrayMesh.new(); var special := false
	for nm in names:
		if not d.h.s.has(nm): continue
		var s: Dictionary = d.h.s[nm]; var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = blob(d, s.P).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = blob(d, s.N).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = blob(d, s.U).to_vector2_array(); a[Mesh.ARRAY_TEX_UV2] = blob(d, s.V).to_vector2_array(); a[Mesh.ARRAY_INDEX] = blob(d, s.I).to_int32_array()
		var cb := blob(d, s.C); var col := PackedColorArray(); col.resize(int(s.n))
		for i in int(s.n): col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2], cb[i * 4 + 3])
		var lods := {}
		for l in s.get("L", []): lods[float(l[0])] = blob(d, [l[1], l[2]]).to_int32_array()
		# the engine leaves out a level that is no smaller than the full one; an empty extra triangle in the full list keeps the levels of mesh and shadow in step
		var full := PackedInt32Array(a[Mesh.ARRAY_INDEX])
		if lods.size(): var i_ := PackedInt32Array(full); i_.append_array([full[0], full[0], full[0]]); a[Mesh.ARRAY_INDEX] = i_
		a[Mesh.ARRAY_COLOR] = col; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], lods, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES if squash else 0); var i := m.get_surface_count() - 1; m.surface_set_name(i, nm); m.surface_set_material(i, mats[nm.rstrip("0123")])
		# the shape used for shadows: positions only, without the small parts; it has to keep the bounding box and the number of levels of the surface it stands for
		var S := []
		for r in s.get("S", []): S.append(blob(d, r).to_int32_array())
		if S.size() or nm in ["ground", "decal"]: special = true
		if nm in ["ground", "decal"] and S.is_empty(): S = [PackedInt32Array([0, 0, 0])]
		if S.is_empty(): S = [full]
		var at := {}; var P: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var V := PackedVector3Array(); var J := []
		for l: PackedInt32Array in S:
			var o := PackedInt32Array(); o.resize(l.size())
			for q in l.size():
				var v := P[l[q]]; var n_: int = at.get(v, -1)
				if n_ < 0: n_ = V.size(); at[v] = n_; V.append(v)
				o[q] = n_
			J.append(o)
		var bb := AABB(P[0], Vector3.ZERO)
		for v in P: bb = bb.expand(v)
		V.append(bb.position); V.append(bb.end); var b := []; b.resize(Mesh.ARRAY_MAX); b[Mesh.ARRAY_VERTEX] = V; var j0 := PackedInt32Array(J[0]); j0.append_array([0, 0, 0]); b[Mesh.ARRAY_INDEX] = j0; var k_ := 0; var sl := {}
		for key in lods: k_ += 1; sl[key] = J[mini(k_, J.size() - 1)]
		sh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], sl, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES if squash else 0)
	if special: m.shadow_mesh = sh
	return m if m.get_surface_count() else null
func make_materials() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://art/mat")); var T := "res://art/tex/"
	var defs := {ground = ["ground", {ta = "ground_a.png", tb = "ground_b.png"}], terrain = ["terrain", {ta = "ground_a.png", tb = "ground_b.png"}], decal = ["decal", {tex = "marks.png"}], trim = ["kit", {ta = "kit_a.png", tb = "kit_b.png"}], roof = ["kit", {ta = "kit_a.png", tb = "kit_b.png"}], held = ["kit", {ta = "kit_a.png", tb = "kit_b.png"}], atlas = ["atlas", {tex = "signs.png"}], facade = ["facade", {ta = "facade_a.png", tb = "facade_b.png", wa = "wall_a.png", wb = "wall_b.png", rooms = "rooms.png"}], far = ["far", {}], chain = ["chain", {tex = "chainlink.png"}], leaf = ["leaf", {ta = "leaf_a.res", tb = "leaf_b.png"}], room = ["room", {ta = "kit_a.png", tb = "kit_b.png", goods = "goods.png"}], pane = ["pane", {}], bark = ["bark", {ta = "bark_a.png", tb = "bark_b.png"}]}
	for k in defs:
		var p := "res://art/mat/%s.tres" % k; var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % defs[k][0])
		for u in defs[k][1]: m.set_shader_parameter(u, load(T + defs[k][1][u]))
		if k == "facade":
			var ti: Array = JSON.parse_string(FileAccess.get_file_as_string("res://../build/tiles.json")); var cv: Array = JSON.parse_string(FileAccess.get_file_as_string("res://../build/coverage.json")); var v := PackedVector4Array()
			for i in 48: v.append(Vector4(ti[i].w, ti[i].h, cv[i][0], cv[i][1]))
			m.set_shader_parameter("tile", v)
			var wj: Array = JSON.parse_string(FileAccess.get_file_as_string("res://../build/walls.json")); var cl := PackedVector4Array()
			for i in 16: var c_: Array = CLAD.get(wj[i].name, [0.0, 0.7]); cl.append(Vector4(wj[i].m, c_[0], c_[1], 0.0))
			m.set_shader_parameter("clad", cl)
		if k == "decal": m.render_priority = 1
		if k == "held": m.set_shader_parameter("soil", 0.0)
		if k == "roof": m.set_shader_parameter("street", 0.10)
		ResourceSaver.save(m, p); mats[k] = load(p)
