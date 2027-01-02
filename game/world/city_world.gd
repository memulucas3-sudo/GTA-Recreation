class_name CityWorld extends Node3D
## Owns everything that makes up Port Maren: skyline, streamed cells, props, plants, grass, sea and sky.
signal cell_loaded(key: Vector2i)
const CELL := 192.0
var root := "res://world/"                             # test pictures of a single town read from res://world_part/
const SHIP := Vector2i(99, 99)                         # the Calder Rose is a piece of her own, so that she can go down
const SHIP_AT := Vector3(-1072.6, 0, 115)
var sunk := 0.0
var shells := {}; var ring := {}; var skins := []; var ring_at := Vector2i(9999, 9999); var far: FarData; var graph: CityGraph; var county: County; var earth: Material; var groups := {}; var hid := {}; var sky: SkyRig; var props: PropField; var water: MeshInstance3D; var grass: MultiMeshInstance3D; var grass_mat: ShaderMaterial; var tree_nodes: Array[MultiMeshInstance3D] = []; var tree_mat: ShaderMaterial
var cells := {}; var index := {}; var far_ground := {}; var pending := {}; var wish: Array[Vector2i] = []; var build_q: Array = []
var focus := Vector3.ZERO; var focus_vel := Vector3.ZERO; var radius := 200.0; var col_radius := 120.0; var _t := 0.0; var active := true
class Cell:
	var key: Vector2i; var data: CellData; var node: Node3D; var body: StaticBody3D; var parts := 0; var faces: Array[PackedVector3Array] = []; var todo: Array[int] = []
static func key_of(p: Vector3) -> Vector2i: return Vector2i(int(floor((p.x + 1536.0) / CELL)), int(floor((p.z + 1536.0) / CELL)))
static func cdist(c: Vector2i, p: Vector3) -> float:
	if c == SHIP: return Vector2(maxf(absf(p.x - SHIP_AT.x) - 16.0, 0.0), maxf(absf(p.z - SHIP_AT.z) - 82.0, 0.0)).length()
	var dx := maxf(maxf(-1536.0 + c.x * CELL - p.x, p.x + 1536.0 - (c.x + 1) * CELL), 0.0); var dz := maxf(maxf(-1536.0 + c.y * CELL - p.z, p.z + 1536.0 - (c.y + 1) * CELL), 0.0); return sqrt(dx * dx + dz * dz)
static func origin(c: Vector2i) -> Vector3: return SHIP_AT if c == SHIP else Vector3(-1536.0 + (c.x + 0.5) * CELL, 0, -1536.0 + (c.y + 0.5) * CELL)
func setup() -> void:
	graph = load(root + "graph.res"); far = load(root + "far.res"); county = load(root + "county.res"); earth = load("res://art/mat/terrain.tres"); sky = SkyRig.new(); add_child(sky); props = PropField.new(); props.world = self; add_child(props); props.setup(); props.broke.connect(_lost)
	for i in far.cells.size():
		var c := far.cells[i]; index[c] = i
		for m in [far.base[i], far.ground[i]]:
			if m == null: continue
			var mi := MeshInstance3D.new(); mi.mesh = m; mi.position = origin(c); add_child(mi)
			if m == far.ground[i]: far_ground[c] = mi; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			else: shells[c] = mi
	for i in far.groups.size():
		if far.group_mesh[i] == null: continue
		var gi := far.groups[i]; var mi := MeshInstance3D.new(); mi.mesh = far.group_mesh[i]; mi.position = Vector3(County.X0 + (gi.x + 0.5) * 4.0 * CELL, 0, County.Z0 + (gi.y + 0.5) * 4.0 * CELL); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); groups[gi] = mi
	if ResourceLoader.exists(root + "occ.res"): var oc := OccluderInstance3D.new(); oc.occluder = preload("res://world/occluder.gd").roomy(load(root + "occ.res")); add_child(oc)          # what stands behind houses and hills is not drawn
	_far_trees(); _lamps(); _signals(); _water(); _grass()
## Houses are painted from near to far: four copies of their materials, each a step later in the order of drawing (see Boot.order)
func _rings() -> void:
	var k := key_of(focus); if k == ring_at: return
	ring_at = k
	if skins.is_empty(): for r in 4: var f: Material = load("res://art/mat/facade.tres").duplicate(); var o: Material = load("res://art/mat/roof.tres").duplicate(); f.render_priority = -38 + r * 9 - (1 if r > 1 else 0); o.render_priority = f.render_priority + 1; skins.append({"facade": f, "roof": o})
	for c: Vector2i in shells:
		var d := maxi(absi(c.x - k.x), absi(c.y - k.y)); var r := 0 if d < 2 else (1 if d < 3 else (2 if d < 6 else 3)); if ring.get(c, -1) == r: continue
		ring[c] = r; var mi: MeshInstance3D = shells[c]
		for s in mi.mesh.get_surface_count(): mi.set_surface_override_material(s, skins[r][(mi.mesh as ArrayMesh).surface_get_name(s)])
## The coarse ground of a cell makes way for the fine one, and comes back
func _cover(c: Vector2i, on: bool) -> void:
	if far_ground.has(c): far_ground[c].visible = not on; return
	var g := Vector2i(c.x >> 2, (c.y + 16) >> 2); if not groups.has(g): return
	var b := 1 << ((c.x & 3) + 4 * ((c.y + 16) & 3)); hid[g] = (int(hid.get(g, 0)) | b) if on else (int(hid.get(g, 0)) & ~b); groups[g].set_instance_shader_parameter("hide", hid[g])
func height(x: float, z: float) -> float:
	if County.outside(x, z): return county.height(x, z)
	if x > -1062.0 and x < -1059.0 and z > -603.0 and z < 655.0: x = -1062.0 if x < -1060.0 else -1059.0          # the quay wall is a clean edge, not a slope
	var h := graph.height; var u := clampf((x + 1536.0) / 3.0, 0.0, 1023.99); var v := clampf((z + 1536.0) / 3.0, 0.0, 1023.99); var i := int(u); var j := int(v); var fx := u - i; var fz := v - j; var k := j * 1025 + i
	return lerpf(lerpf(h[k], h[k + 1], fx), lerpf(h[k + 1025], h[k + 1026], fx), fz)
var lamps: MultiMeshInstance3D; var lamp_at := {}
## Halo and light cone of every street lamp in the city, one draw call, only at night
func _lamps() -> void:
	if far.lamps.is_empty(): return
	var P := PackedVector3Array(); var U := PackedVector2Array(); var V := PackedVector2Array(); var I := PackedInt32Array()
	for q in 2:
		var o := P.size(); I.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]: P.append(Vector3(c.x - 0.5, -c.y, 0)); U.append(c); V.append(Vector2(q, 0))
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = V; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var w := ShaderMaterial.new(); w.shader = load("res://shaders/lampglow.gdshader"); m.surface_set_material(0, w)
	var n := far.lamps.size() / 4; var b := PackedFloat32Array(); b.resize(n * 12); var L := far.lamps
	for i in n: var q := i * 12; var h := L[i * 4 + 3]; b[q] = h; b[q + 3] = L[i * 4]; b[q + 5] = h; b[q + 7] = L[i * 4 + 1]; b[q + 10] = h; b[q + 11] = L[i * 4 + 2]; lamp_at.get_or_add(Vector2i(int(L[i * 4] / 4.0), int(L[i * 4 + 2] / 4.0)), []).append(i)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m; mm.instance_count = n; mm.buffer = b; mm.custom_aabb = AABB(Vector3(-1600, -50, -4700), Vector3(6300, 700, 6300)); lamps = MultiMeshInstance3D.new(); lamps.multimesh = mm; lamps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; lamps.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(lamps)
## Glow of all traffic lights, one draw call (dev/signals.gd lists their heads)
var signals: MultiMeshInstance3D; var signal_at := {}
func _signals() -> void:
	var L := FileAccess.get_file_as_bytes("res://world/signals.bin").to_float32_array(); var n := L.size() / 5; if n == 0: return
	var m := QuadMesh.new(); m.size = Vector2.ONE; var w := ShaderMaterial.new(); w.shader = load("res://shaders/signalglow.gdshader"); w.render_priority = 4; m.material = w; var b := PackedFloat32Array(); b.resize(n * 16)
	for i in n:
		var q := i * 16; var o := i * 5; var c := cos(L[o + 3]); var s := sin(L[o + 3]); b[q] = c; b[q + 2] = s; b[q + 3] = L[o]; b[q + 5] = 1.0; b[q + 7] = L[o + 1]; b[q + 8] = -s; b[q + 10] = c; b[q + 11] = L[o + 2]; b[q + 12] = L[o + 4]
		signal_at.get_or_add(Vector2i(int(L[o] / 8.0), int(L[o + 2] / 8.0)), []).append(i)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = m; mm.instance_count = n; mm.buffer = b; mm.custom_aabb = AABB(Vector3(-1600, -50, -4700), Vector3(6300, 700, 6300)); signals = MultiMeshInstance3D.new(); signals.multimesh = mm; signals.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; signals.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(signals)
## A lamp that has been knocked over goes dark
func _lost(kind: String, _m: Dictionary, xf: Transform3D, _v: Vector3) -> void:
	if kind.begins_with("lamp") or kind == "stall": lamp_out(xf.origin)
	elif kind.begins_with("signal") and signals:
		var c := Vector2i(int(xf.origin.x / 8.0), int(xf.origin.z / 8.0))
		for x in range(-1, 2):
			for z in range(-1, 2):
				for i: int in signal_at.get(c + Vector2i(x, z), []):
					var h := xf.affine_inverse() * signals.multimesh.get_instance_transform(i).origin; if h.x > -7.0 and h.x < 0.2 and absf(h.z) < 0.5: signals.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(0, -400, 0)))
func lamp_out(p: Vector3) -> void:
	var c := Vector2i(int(p.x / 4.0), int(p.z / 4.0))
	for x in range(-1, 2):
		for z in range(-1, 2):
			for i: int in lamp_at.get(c + Vector2i(x, z), []):
				var t := lamps.multimesh.get_instance_transform(i); if Vector2(t.origin.x - p.x, t.origin.z - p.z).length() < 2.9: lamps.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(p.x, -400.0, p.z)))
func _far_trees() -> void:
	var qm := ArrayMesh.new(); var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 1, 0)]); a[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK, Vector3.BACK]); a[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]); a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 2, 1, 0, 3, 2]); qm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	tree_mat = ShaderMaterial.new(); tree_mat.render_priority = 6; tree_mat.shader = load("res://shaders/treefar.gdshader"); tree_mat.set_shader_parameter("ta", load("res://art/tex/tree_a.png")); tree_mat.set_shader_parameter("tb", load("res://art/tex/tree_b.png")); tree_mat.set_shader_parameter("height", PackedFloat32Array([14.337548966217, 13.4756814949036, 12.86322, 17.4123684677124, 17.493, 14.484, 8.93826, 7.84184639167786, 12.0462, 8.2059])); qm.surface_set_material(0, tree_mat); var bl := {}
	for i in far.cells.size():
		var t := far.trees[i]; var b := Vector2i(far.cells[i].x >> 2, (far.cells[i].y + 16) >> 2); var buf: PackedFloat32Array = bl.get(b, PackedFloat32Array())
		for k in range(0, t.size(), 6): buf.append_array([1, 0, 0, t[k], 0, 1, 0, t[k + 1], 0, 0, 1, t[k + 2], t[k + 4], t[k + 5], t[k + 3], fposmod(sin(t[k] * 12.9898 + t[k + 2] * 78.233) * 43758.5453, 1.0)])
		bl[b] = buf
	for b in bl:
		if bl[b].is_empty(): continue
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = qm; mm.instance_count = bl[b].size() / 16; mm.buffer = bl[b]; var o := origin(Vector2i(b.x * 4, b.y * 4 - 16)) - Vector3(96, 0, 96); mm.custom_aabb = AABB(o + Vector3(-12, -5, -12), Vector3(792, 320, 792)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; mi.visibility_range_end = 1500.0; add_child(mi); tree_nodes.append(mi)
func _water() -> void:
	var P := PackedVector3Array(); var I := PackedInt32Array(); var n := 40; var rg := 22
	for r in rg + 1:
		var R := 6000.0 * pow(float(r) / rg, 3.2)
		for k in n: var an := TAU * k / n; P.append(Vector3(cos(an) * R, 0, sin(an) * R))
	for r in rg:
		for k in n: var a := r * n + k; var b := r * n + (k + 1) % n; I.append_array([a, a + n, b, b, a + n, b + n])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = P; var N := PackedVector3Array(); N.resize(P.size()); N.fill(Vector3.UP); arr[Mesh.ARRAY_NORMAL] = N; arr[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	water = MeshInstance3D.new(); water.mesh = m; var wm := ShaderMaterial.new(); wm.render_priority = 60; wm.shader = load("res://shaders/water.gdshader"); wm.set_shader_parameter("hmap", load("res://art/tex/shore.png")); wm.set_shader_parameter("hmap2", load("res://art/tex/shore2.png")); water.material_override = wm; water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; water.extra_cull_margin = 16000; water.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(water)
func _grass() -> void:
	var im := Image.create_from_data(1025, 1025, false, Image.FORMAT_RF, graph.height.to_byte_array()); grass_mat = ShaderMaterial.new(); grass_mat.render_priority = 4; grass_mat.shader = load("res://shaders/grass.gdshader"); grass_mat.set_shader_parameter("ta", load("res://art/tex/grassy.res")); grass_mat.set_shader_parameter("hf", ImageTexture.create_from_image(im)); grass_mat.set_shader_parameter("dens", load("res://art/tex/grass.png")); grass_mat.set_shader_parameter("dens2", load("res://art/tex/grass2.png")); grass_mat.set_shader_parameter("hf2", ImageTexture.create_from_image(Image.create_from_data(County.N, County.N, false, Image.FORMAT_RF, county.h.to_byte_array())))
	grass = MultiMeshInstance3D.new(); grass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; grass.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(grass); set_grass(4200, 56.0)
func set_grass(n: int, span: float) -> void:
	grass.visible = n > 0
	if n <= 0: return
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var I := PackedInt32Array()
	for q in 2:
		var d := Vector3(cos(q * PI / 2.0), 0, sin(q * PI / 2.0)) * 1.0; var o := P.size(); P.append_array([-d, d, d + Vector3.UP, -d + Vector3.UP]); U.append_array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]); I.append_array([o, o + 2, o + 1, o, o + 3, o + 2])
		for k in 4: N.append(Vector3.UP)
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); m.surface_set_material(0, grass_mat); grass_mat.set_shader_parameter("span", span)
	var b := PackedFloat32Array(); b.resize(n * 16); var r := RandomNumberGenerator.new(); r.seed = 7
	for i in n: var k := i * 16; b[k] = 1; b[k + 5] = 1; b[k + 10] = 1; b[k + 12] = r.randf(); b[k + 13] = r.randf(); b[k + 14] = float(i) / n; b[k + 15] = r.randf()
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = m; mm.instance_count = n; mm.buffer = b; mm.custom_aabb = AABB(Vector3(-2000, -50, -5000), Vector3(7000, 700, 7000)); grass.multimesh = mm
func _process(dt: float) -> void:
	if not active: return
	var c := get_viewport().get_camera_3d()
	if c: water.global_position = Vector3(c.global_position.x, 0, c.global_position.z)
	_t -= dt
	if _t <= 0.0: _t = 0.2; _want(); _rings()
	_poll(); _feed(); _build(1)
func _want() -> void:
	var p := focus + focus_vel * 1.2; var k := key_of(p); var n := int(ceil(radius / CELL)) + 1; wish.clear()
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			var c := k + Vector2i(i, j)
			if not (index.has(c) or county.has(c)) or cells.has(c) or pending.has(c) or minf(cdist(c, p), cdist(c, focus)) > radius: continue
			wish.append(c)
	if not cells.has(SHIP) and not pending.has(SHIP) and cdist(SHIP, focus) < radius + 170.0: wish.append(SHIP)
	wish.sort_custom(func(a, b): return cdist(a, focus) < cdist(b, focus))
	for c in cells.keys():
		var keep := radius + (220.0 if c == SHIP else 50.0)
		if cdist(c, focus) > keep and cdist(c, p) > keep: _drop(c)
		else:
			var ce: Cell = cells[c]; var near := minf(cdist(c, focus), cdist(c, p)) < col_radius
			if near and ce.body == null and not build_q.has(ce): build_q.append(ce)
			elif not near and ce.body != null and cdist(c, focus) > col_radius + 60.0: ce.body.queue_free(); ce.body = null; ce.parts = 0
## One piece of the city at a time: several loader threads at once can lock each other out for good. pending[c] = [still loading, task that grows the land, what was loaded, the grown land]
func _file(c: Vector2i) -> String: return root + "cells/c_%d_%d.res" % [c.x, c.y]
func _feed() -> void:
	if pending.is_empty() and wish.size(): var c: Vector2i = wish.pop_front(); _ask(c)
func _ask(c: Vector2i) -> void:
	var q := [index.has(c) or c == SHIP, -1, null, []]; pending[c] = q
	if q[0]: ResourceLoader.load_threaded_request(_file(c), "", false, ResourceLoader.CACHE_MODE_IGNORE)
	if county.has(c): var box: Array = q[3]; var land := county; q[1] = WorkerThreadPool.add_task(func() -> void: box.append_array(land.grow(c)))
func _poll() -> void:
	for c: Vector2i in pending.keys():
		var q: Array = pending[c]
		if q[0]:
			var st := ResourceLoader.load_threaded_get_status(_file(c))
			if st == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
			q[0] = false
			if st == ResourceLoader.THREAD_LOAD_LOADED: q[2] = ResourceLoader.load_threaded_get(_file(c))
		if q[1] >= 0:
			if not WorkerThreadPool.is_task_completed(q[1]): continue
			WorkerThreadPool.wait_for_task_completion(q[1]); q[1] = -1
		pending.erase(c); var t0 := Time.get_ticks_usec(); _add(c, q[2], q[3]); Meter.lap("city block", t0); return
func _add(c: Vector2i, d: CellData, land := []) -> void:
	if d == null and land.is_empty(): return
	if d == null: d = CellData.new()
	var ce := Cell.new(); ce.key = c; ce.data = d; ce.node = Node3D.new(); ce.node.position = origin(c); add_child(ce.node); cells[c] = ce; ce.faces.append_array(d.faces)
	if d.mesh: var mi := MeshInstance3D.new(); mi.mesh = d.mesh; ce.node.add_child(mi)
	for t in d.trims: var mi := MeshInstance3D.new(); mi.mesh = t; ce.node.add_child(mi)
	if d.room: var ri := MeshInstance3D.new(); ri.mesh = d.room; ri.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ri.visibility_range_end = 95.0; ce.node.add_child(ri)
	if c == SHIP: _cargo(ce); ce.node.transform = ship_xf(); return
	if land.size():
		var gm := ArrayMesh.new(); gm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, land[0], [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); gm.surface_set_material(0, earth); var gi := MeshInstance3D.new(); gi.mesh = gm; ce.node.add_child(gi); ce.faces.append_array(land[1])
	_cover(c, true); props.cell_added(ce); cell_loaded.emit(c)
## Containers on her hatches move with her
func _cargo(ce: Cell) -> void:
	for i in ce.data.kinds.size():
		var K: PropField.Kind = props.kinds.get(ce.data.kinds[i]); if K == null: continue
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = K.res.lods[mini(1, K.res.lods.size() - 1)]; mm.instance_count = ce.data.bufs[i].size() / 16; mm.buffer = ce.data.bufs[i]; mm.custom_aabb = AABB(Vector3(-14, 0, -80), Vector3(28, 24, 160)); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; ce.node.add_child(mi)
## Her place at the quay; sunk 0..1 = stern first, then the whole ship settles on the harbour bed with a list to seaward
func ship_xf() -> Transform3D:
	if sunk <= 0.0: return Transform3D(Basis(), SHIP_AT)
	var s := smoothstep(0.0, 1.0, sunk); var pv := Vector3(0, 2, 0); var b := Basis.from_euler(Vector3(0.062 * smoothstep(0.0, 0.45, sunk) - 0.040 * smoothstep(0.45, 1.0, sunk), 0, 0.215 * smoothstep(0.12, 1.0, sunk)))
	return Transform3D(b, SHIP_AT + Vector3(-0.8 * s, -6.4 * s, 0) + pv - b * pv)
func set_sunk(k: float) -> void:
	sunk = clampf(k, 0.0, 1.0); var ce: Cell = cells.get(SHIP); if ce: ce.node.transform = ship_xf()
func _drop(c: Vector2i) -> void:
	var ce: Cell = cells[c]; build_q.erase(ce); ce.node.queue_free(); cells.erase(c)
	if c != SHIP: props.cell_removed(ce)
	if ce.body: ce.body = null
	if c != SHIP: _cover(c, false)
func _build(n: int) -> void:
	var t0 := Time.get_ticks_usec(); if build_q.is_empty(): return
	if n == 1 and cdist(build_q[0].key, focus) < 30.0: n = 5                  # nearly there: hurry
	while (n > 0 or Time.get_ticks_usec() - t0 < 900) and build_q.size():
		var ce: Cell = build_q[0]
		if ce.body == null:                                                   # the pieces nearest to the player come first
			ce.body = StaticBody3D.new(); ce.body.collision_layer = 1; ce.body.collision_mask = 0; ce.parts = 0; ce.node.add_child(ce.body); ce.todo.clear(); var o := focus - ce.node.position; var L := []
			for i in ce.faces.size():
				if ce.faces[i].is_empty(): ce.parts += 1; continue
				var m := (ce.faces[i][0] + ce.faces[i][ce.faces[i].size() / 2]) * 0.5; L.append([-Vector2(m.x - o.x, m.z - o.z).length(), i])
			L.sort()
			for q: Array in L: ce.todo.append(q[1])
		if ce.todo.size():
			var s := ConcavePolygonShape3D.new(); s.set_faces(ce.faces[ce.todo.pop_back()]); ce.parts += 1; var cs := CollisionShape3D.new(); cs.shape = s; var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; b.add_child(cs); ce.body.add_child(b); n -= 1
		if ce.todo.is_empty(): build_q.pop_front()
	Meter.lap("collision", t0)
func prime(p: Vector3, col := true) -> void:
	## Loads everything around p at once (start of game, teleports, screenshots).
	focus = p; focus_vel = Vector3.ZERO; _want()
	for c: Vector2i in pending.keys():
		var q: Array = pending[c]; var d: CellData = q[2]
		if q[0]: d = ResourceLoader.load_threaded_get(_file(c))
		if q[1] >= 0: WorkerThreadPool.wait_for_task_completion(q[1])
		pending.erase(c); _add(c, d, q[3])
	for c: Vector2i in wish.duplicate():
		if cells.has(c): continue
		var d: CellData = null
		if index.has(c) or c == SHIP: d = ResourceLoader.load(_file(c), "", ResourceLoader.CACHE_MODE_IGNORE)
		_add(c, d, county.grow(c) if county.has(c) else [])
	wish.clear()
	if col: _want(); _build(1000)
	props.flush()
func has_ground(p: Vector3) -> bool: return _solid(key_of(p)) and (p.y < 5.0 or cdist(SHIP, p) > 1.0 or _solid(SHIP))
func _solid(k: Vector2i) -> bool: var c: Cell = cells.get(k); return c.body != null and c.parts >= c.faces.size() if c != null else not (index.has(k) or county.has(k) or k == SHIP)       # nothing to wait for out at sea
