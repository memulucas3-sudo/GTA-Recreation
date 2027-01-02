class_name PropField extends Node3D
## Every street prop and plant near the player: one MultiMesh per kind and detail level, colliders close by, and breakage.
signal broke(kind: String, meta: Dictionary, xf: Transform3D, vel: Vector3)
const LAYER := 8
var world: CityWorld; var kinds := {}; var q := 1.0; var col_r := 46.0; var tree_near := 80.0
var bodies := {}; var rid_id := {}; var hurt := {}; var gone := {}; var loose: Array[LooseProp] = []; var max_loose := 28
var _task := -1; var _t := 0.0; var _f := Vector3.ZERO; var _snap := []; var _out := {}; var _col := PackedInt64Array(); var _dirty := false
class Kind:
	var name: String; var res: PropKind; var meta: Dictionary; var mm: Array = [null, null, null]; var sh: MultiMeshInstance3D = null; var cur: Array = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]; var d0 := 18.0; var d1 := 45.0; var d2 := 100.0; var solid := false; var tree := false; var soft := false; var shadow := 1; var shapes := {}
func setup() -> void:
	for f in ResourceLoader.list_directory("res://art/props/"):
		if not f.ends_with(".res"): continue
		var K := Kind.new(); K.name = f.get_basename(); K.res = load("res://art/props/" + f); K.meta = K.res.meta; var m := K.meta; var r := Vector3(float(m.hi[0]) - float(m.lo[0]), float(m.hi[1]) - float(m.lo[1]), float(m.hi[2]) - float(m.lo[2])).length() * 0.5; K.tree = m.phys == "tree"; K.soft = m.phys == "soft"; K.solid = not K.soft and ((m.get("box") is Array and m.box.size() > 0) or m.get("cyl") != null); K.shadow = 1 if (float(m.hi[1]) > 0.35) else 0
		K.set_meta("r", r); kinds[K.name] = K
	rescale(1.0)
func rescale(k: float) -> void:
	q = k
	for n in kinds:
		var K: Kind = kinds[n]; var r: float = K.get_meta("r")
		if K.tree: K.d0 = 27.0 * q; K.d1 = 1000.0; K.d2 = tree_near + 10.0
		elif K.meta.has("lod_of"): K.d0 = clampf(r * 14.0, 11.0, 24.0) * q; K.d1 = float(K.meta.mid) * q if K.meta.has("mid") else K.d0; K.d2 = float(K.meta.dist) * q
		else: var big := maxf(r - 2.5, 0.0); K.d0 = clampf(r * 9.0, 7.0, 26.0 + big * 6.0) * q; K.d1 = clampf(r * 22.0, 16.0, 70.0 + big * 22.0) * q; K.d2 = maxf(float(K.meta.dist) * q, 24.0)
	_dirty = true
func cell_added(ce: CityWorld.Cell) -> void:
	if gone.has(ce.key):
		for e in gone[ce.key]: ce.data.bufs[e.x] = _zero(ce.data.bufs[e.x], e.y)
	_dirty = true
func cell_removed(ce: CityWorld.Cell) -> void:
	if not world.index.has(ce.key): return
	var ci: int = world.index[ce.key]
	for id in bodies.keys():
		if id >> 32 == ci: _free_body(id)
	_dirty = true
func _zero(b: PackedFloat32Array, i: int) -> PackedFloat32Array:
	for k in 12:
		if k % 4 != 3: b[i * 16 + k] = 0.0
	return b
func _process(dt: float) -> void:
	_t -= dt
	if _task >= 0:
		if WorkerThreadPool.is_task_completed(_task) and Meter.turn(_t): WorkerThreadPool.wait_for_task_completion(_task); _task = -1; var t0 := Time.get_ticks_usec(); _apply(); Meter.lap("props", t0)
	elif _t <= 0.0 or _dirty: _t = 0.3; _dirty = false; _shoot(); _task = WorkerThreadPool.add_task(_work)
	for i in range(loose.size() - 1, -1, -1):
		var L := loose[i]
		if not is_instance_valid(L): loose.remove_at(i)
		elif L.life > 45.0 or L.global_position.distance_squared_to(world.focus) > 14400.0 or L.global_position.y < -8.0: L.queue_free(); loose.remove_at(i)
func _exit_tree() -> void:
	if _task >= 0: WorkerThreadPool.wait_for_task_completion(_task); _task = -1
	for id in bodies: PhysicsServer3D.free_rid(bodies[id])
	bodies.clear(); rid_id.clear()
func flush() -> void:
	if _task >= 0: WorkerThreadPool.wait_for_task_completion(_task); _task = -1
	_shoot(); _work(); _apply()
func _shoot() -> void:
	_f = world.focus + world.focus_vel * 0.35; _snap = []
	for c in world.cells: if world.index.has(c): var ce: CityWorld.Cell = world.cells[c]; var o := CityWorld.origin(c); _snap.append([world.index[c], o.x - 96.0, o.z - 96.0, ce.data.kinds, ce.data.bufs.duplicate(), ce.data.tiles])
func _work() -> void:
	var f := _f; var res := {}; var col := PackedInt64Array(); var cr2 := col_r * col_r
	for s in _snap:
		var x0: float = s[1]; var z0: float = s[2]; var mn := PackedFloat32Array(); var mx := PackedFloat32Array(); mn.resize(64); mx.resize(64); var cm := 1e9
		for t in 64:
			var ax := absf(f.x - x0 - (t % 8) * 24.0 - 12.0); var az := absf(f.z - z0 - (t / 8) * 24.0 - 12.0); var nx := maxf(ax - 12.0, 0.0); var nz := maxf(az - 12.0, 0.0); mn[t] = sqrt(nx * nx + nz * nz); mx[t] = sqrt((ax + 12.0) * (ax + 12.0) + (az + 12.0) * (az + 12.0)); cm = minf(cm, mn[t])
		var names: PackedStringArray = s[3]; var idb: int = int(s[0]) << 32
		for k in names.size():
			var K: Kind = kinds.get(names[k])
			if K == null or cm > K.d2: continue
			var d0 := K.d0; var d1 := K.d1; var d2 := K.d2; var buf: PackedFloat32Array = s[4][k]; var tl: PackedInt32Array = s[5][k]
			if not res.has(names[k]): res[names[k]] = [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
			var o: Array = res[names[k]]; var solid := K.solid; var i := 0; var n := tl.size()
			while i < n:
				var t := tl[i]; var a := tl[i + 1]; var b := tl[i + 2]; i += 3; var m := mn[t]
				if m >= d2: continue
				var M := mx[t]; var l0 := 0 if m < d0 else (1 if m < d1 else 2); var l1 := 0 if M < d0 else (1 if M < d1 else (2 if M < d2 else 3))
				if l0 == l1: o[l0].append_array(buf.slice(a * 16, b * 16))
				else:
					for j in range(a, b):
						var p := j * 16; var dx := buf[p + 3] - f.x; var dz := buf[p + 11] - f.z; var d := sqrt(dx * dx + dz * dz)
						if d < d2: o[0 if d < d0 else (1 if d < d1 else 2)].append_array(buf.slice(p, p + 16))
				if solid and m < col_r:
					for j in range(a, b):
						var p := j * 16; var dx := buf[p + 3] - f.x; var dz := buf[p + 11] - f.z
						if dx * dx + dz * dz < cr2 and buf[p + 5] != 0.0: col.append(idb | (k << 24) | j)
	_out = res; _col = col
func _apply() -> void:
	for n in kinds:
		var K: Kind = kinds[n]; var o = _out.get(n)
		for l in 3:
			var a: PackedFloat32Array = o[l] if o else PackedFloat32Array()
			if a == K.cur[l]: continue
			K.cur[l] = a.duplicate(); var c := a.size() / 16
			if K.mm[l] == null: K.mm[l] = _make(K, l)
			var mi: MultiMeshInstance3D = K.mm[l]; mi.visible = c > 0
			if l == 0 and K.tree and K.sh == null: K.sh = _make(K, 1); K.sh.name = K.name + "_shade"; K.sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # near trees throw the shadow of their lighter model
			if l == 0 and K.sh: K.sh.visible = c > 0
			if c == 0: continue
			var mm := mi.multimesh; var cap := maxi(nearest_po2(c), 8)
			if mm.instance_count < cap or mm.instance_count > cap * 4: mm.instance_count = cap
			a.resize(mm.instance_count * 16); mm.buffer = a; mm.visible_instance_count = c; mm.custom_aabb = AABB(_f - Vector3(260, 90, 260), Vector3(520, 220, 520))
			if l == 0 and K.sh: var sm := K.sh.multimesh; if sm.instance_count != mm.instance_count: sm.instance_count = mm.instance_count
			if l == 0 and K.sh: K.sh.multimesh.buffer = a; K.sh.multimesh.visible_instance_count = c; K.sh.multimesh.custom_aabb = mm.custom_aabb
	_bodies()
func _make(K: Kind, l: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = K.res.lods[l]; var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.name = "%s_%d" % [K.name, l]; mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	if K.shadow == 0 or l == 2 or (K.soft and l > 0): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi); return mi
func _bodies() -> void:
	var want := {}
	for id in _col: want[id] = true
	for id in bodies.keys():
		if not want.has(id): _free_body(id)
	for id in _col:
		if not bodies.has(id): _add_body(id)
func _free_body(id: int) -> void: var r: RID = bodies[id]; rid_id.erase(r); bodies.erase(id); PhysicsServer3D.free_rid(r)
func locate(id: int) -> Array:
	var c: CityWorld.Cell = world.cells.get(world.far.cells[id >> 32])
	if c == null: return []
	var k := (id >> 24) & 255; return [c, k, id & 0xFFFFFF, kinds[c.data.kinds[k]]]
static func xf_of(b: PackedFloat32Array, i: int) -> Transform3D: var p := i * 16; return Transform3D(Basis(Vector3(b[p], b[p + 4], b[p + 8]), Vector3(b[p + 1], b[p + 5], b[p + 9]), Vector3(b[p + 2], b[p + 6], b[p + 10])), Vector3(b[p + 3], b[p + 7], b[p + 11]))
func _shapes(K: Kind, sc: float) -> Array:
	var key := int(sc * 10.0 + 0.5)
	if K.shapes.has(key): return K.shapes[key]
	var o := []; var m := K.meta; var s := key / 10.0
	if m.get("cyl") != null: var c := CylinderShape3D.new(); c.radius = float(m.cyl[0]) * s; c.height = float(m.cyl[1]) * s; o.append([c, Transform3D(Basis(), Vector3(0, c.height * 0.5, 0))])
	elif m.get("box") is Array:
		for b in m.box: var x := BoxShape3D.new(); x.size = Vector3(maxf(float(b[3]), 0.02), maxf(float(b[4]), 0.02), maxf(float(b[5]), 0.02)) * 2.0 * s; o.append([x, Transform3D(Basis(), Vector3(float(b[0]), float(b[1]), float(b[2])) * s)])
	K.shapes[key] = o; return o
func _add_body(id: int) -> void:
	var L := locate(id)
	if L.is_empty(): return
	var t := xf_of(L[0].data.bufs[L[1]], L[2]); var sc := t.basis.get_scale().x
	if sc < 0.05: return
	var b := PhysicsServer3D.body_create(); PhysicsServer3D.body_set_mode(b, PhysicsServer3D.BODY_MODE_STATIC)
	for s in _shapes(L[3], sc): PhysicsServer3D.body_add_shape(b, s[0].get_rid(), s[1])
	PhysicsServer3D.body_set_state(b, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(t.basis.orthonormalized(), t.origin)); PhysicsServer3D.body_set_collision_layer(b, LAYER); PhysicsServer3D.body_set_collision_mask(b, 0); PhysicsServer3D.body_attach_object_instance_id(b, get_instance_id()); PhysicsServer3D.body_set_space(b, get_world_3d().space); bodies[id] = b; rid_id[b] = id
func kind_of(r: RID) -> Kind: return locate(rid_id[r])[3] if rid_id.has(r) and locate(rid_id[r]).size() else null
func xform_of(r: RID) -> Transform3D: var L := locate(rid_id[r]); return xf_of(L[0].data.bufs[L[1]], L[2])
## Break a prop loose. `vel` is the velocity it leaves with. Returns its kind, or null when it cannot break.
func smash(r: RID, vel: Vector3, at := Vector3.INF, quiet := false) -> Kind:
	if not rid_id.has(r): return null
	var id: int = rid_id[r]; var L := locate(id)
	if L.is_empty(): return null
	var K: Kind = L[3]; var ph: String = K.meta.phys
	if ph == "fix" or ph == "tree" or ph == "hedge": return null
	var ce: CityWorld.Cell = L[0]; var t := xf_of(ce.data.bufs[L[1]], L[2]); var cu := ce.data.bufs[L[1]].slice(L[2] * 16 + 12, L[2] * 16 + 16); ce.data.bufs[L[1]] = _zero(ce.data.bufs[L[1]], L[2])
	if not gone.has(ce.key): gone[ce.key] = []
	gone[ce.key].append(Vector2i(L[1], L[2])); _free_body(id); _hide_now(K, t.origin)
	if ph != "boom" and not K.meta.has("brk"): spawn_loose(K, t, Color(cu[0], cu[1], cu[2], cu[3]), vel, at)
	if not quiet: broke.emit(K.name, K.meta, t, vel)
	return K
func _hide_now(K: Kind, p: Vector3) -> void:
	for l in 3:
		var a: PackedFloat32Array = K.cur[l]
		for i in range(0, a.size(), 16):
			if absf(a[i + 3] - p.x) < 0.01 and absf(a[i + 11] - p.z) < 0.01 and absf(a[i + 7] - p.y) < 0.05:
				a = _zero(a, i / 16); K.cur[l] = a; var mm: MultiMesh = K.mm[l].multimesh; mm.set_instance_transform(i / 16, Transform3D(Basis().scaled(Vector3.ZERO), Vector3(0, -50, 0))); return
func spawn_loose(K: Kind, t: Transform3D, cu: Color, vel: Vector3, at := Vector3.INF) -> LooseProp:
	if loose.size() >= max_loose: loose[0].queue_free(); loose.remove_at(0)
	var b := LooseProp.new(); b.build(K, _shapes(K, t.basis.get_scale().x), t, cu); world.add_child(b); b.global_transform = Transform3D(t.basis.orthonormalized(), t.origin); b.reset_physics_interpolation(); b.linear_velocity = vel; var sp := vel.length()
	if K.meta.phys == "post": var ax := Vector3.UP.cross(vel.normalized()) if sp > 0.5 else Vector3.RIGHT; b.angular_velocity = ax * clampf(sp * 0.28, 0.6, 5.0)
	else: b.angular_velocity = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * minf(sp * 0.4, 7.0)
	loose.append(b); return b
func blast(c: Vector3, rad: float, power: float) -> void:
	for id in bodies.keys():
		if not bodies.has(id): continue
		var L := locate(id)
		if L.is_empty(): continue
		var p := xf_of(L[0].data.bufs[L[1]], L[2]).origin; var d := p.distance_to(c)
		if d < rad: smash(bodies[id], ((p - c).normalized() + Vector3.UP * 0.7) * power * (1.0 - d / rad) / clampf(float(L[3].meta.mass) / 90.0, 0.5, 6.0))
	for l in loose:
		if is_instance_valid(l): var d := l.global_position.distance_to(c); if d < rad: l.apply_central_impulse(((l.global_position - c).normalized() + Vector3.UP * 0.7) * power * (1.0 - d / rad) * l.mass * 0.6)
## All standing props of one kind near a point, as transforms
func find(kind: String, c: Vector3, r: float) -> Array[Transform3D]:
	var o: Array[Transform3D] = []
	for k in world.cells:
		if k == CityWorld.SHIP: continue
		var ce: CityWorld.Cell = world.cells[k]; var i: int = Array(ce.data.kinds).find(kind)
		if i < 0 or CityWorld.cdist(k, c) > r: continue
		var b: PackedFloat32Array = ce.data.bufs[i]
		for j in b.size() / 16:
			var d := Vector2(b[j * 16 + 3] - c.x, b[j * 16 + 11] - c.z)
			if d.length_squared() < r * r: var t := xf_of(b, j); if t.basis.x.length_squared() > 0.01: o.append(t)
	return o
