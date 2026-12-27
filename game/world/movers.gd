class_name Movers extends Node3D
## What turns and nods in the landscape: wind turbines on the ridges, pump jacks in the basin, the jets of the fountains.
## The places come with the map (places "movers": kind, x, y, z, yaw, scale, speed, phase); only those in sight of the camera are moved.
const PIVOT := 3.88                                   # height of the beam's bearing on a pump jack
const CRANK := Vector3(0, 1.62, -1.95)                # its crank shaft, in front of the gearbox
class Rotor:
	var n: MeshInstance3D; var yaw := 0.0; var a := 0.0; var w := 0.0; var p := Vector3.ZERO; var red: MeshInstance3D
class Jack:
	var beam: MeshInstance3D; var crank: MeshInstance3D; var arms: Array[MeshInstance3D] = []; var rod: MeshInstance3D; var base := Transform3D(); var a := 0.0; var w := 1.0; var p := Vector3.ZERO
var rotors: Array[Rotor] = []; var jacks: Array[Jack] = []; var jets: Array = []; var water: MultiMeshInstance3D; var jet: ShaderMaterial; var _t := 0.0
func setup(list: Array) -> void:
	for c in get_children(): c.queue_free()
	rotors.clear(); jacks.clear(); jets.clear(); water = null
	for m in list:
		var p := Vector3(float(m[1]), float(m[2]), float(m[3])); var yaw := float(m[4]); var sc := float(m[5])
		match String(m[0]):
			"rotor": _rotor(p, yaw, sc, float(m[6]), float(m[7]))
			"pumpjack": _jack(p, yaw, float(m[6]), float(m[7]))
			"jet": jets.append([p, float(m[7]), sc])
	_fountains()
## All jets of all fountains together: upright cards whose shader lets the water rise and fall
func _fountains() -> void:
	if jets.is_empty(): return
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 1, 0)]); a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3]); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = m; mm.instance_count = jets.size(); var bb := AABB(jets[0][0], Vector3.ZERO)
	for i in jets.size(): var q: Vector3 = jets[i][0]; mm.set_instance_transform(i, Transform3D(Basis(), q)); mm.set_instance_custom_data(i, Color(float(jets[i][1]), 3.3 * float(jets[i][2]), 0, 0)); bb = bb.expand(q)
	mm.custom_aabb = bb.grow(6.0); jet = ShaderMaterial.new(); jet.shader = load("res://shaders/jet.gdshader"); jet.render_priority = 2
	water = MultiMeshInstance3D.new(); water.multimesh = mm; water.material_override = jet; water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; water.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(water)
func _mesh(kind: String, far: float, l := 0) -> MeshInstance3D:
	var k: PropKind = load("res://art/props/%s.res" % kind); var i := MeshInstance3D.new(); i.mesh = k.lods[l]; i.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; i.visibility_range_end = far; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; add_child(i); return i
func _rotor(p: Vector3, yaw: float, sc: float, w: float, ph: float) -> void:
	var r := Rotor.new(); r.n = _mesh("rotor", 3400.0); r.n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; r.yaw = yaw; r.a = ph * TAU; r.w = w; r.p = p; r.n.scale = Vector3.ONE * sc; rotors.append(r); r.n.transform = Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.BACK, r.a) * Basis.from_scale(Vector3.ONE * sc), p)
func _jack(p: Vector3, yaw: float, w: float, ph: float) -> void:
	var j := Jack.new(); j.base = Transform3D(Basis(Vector3.UP, yaw), p); j.p = p; j.a = ph * TAU; j.w = w; j.beam = _mesh("pumpbeam", 420.0); j.crank = _mesh("pumpcrank", 420.0)
	for s in 2: j.arms.append(_bar(0.055))
	j.rod = _bar(0.022); jacks.append(j); _pose(j)
## A plain steel bar of length 1 along +y, stretched between two points every frame.
func _bar(r: float) -> MeshInstance3D:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 6; st.set_color(Color(0.33, 0.29, 0.26, 1.0))
	for i in n:
		var a := TAU * i / n; var b := TAU * (i + 1) / n; var A := Vector3(cos(a), 0, sin(a)); var B := Vector3(cos(b), 0, sin(b)); var q := [[A, 0.0], [B, 0.0], [B, 1.0], [A, 0.0], [B, 1.0], [A, 1.0]]
		for v in q: st.set_normal(v[0]); st.set_uv(Vector2(0.1, v[1])); st.set_uv2(Vector2(0.0, 0.55)); st.add_vertex(v[0] * r + Vector3(0, v[1], 0))
	var m := MeshInstance3D.new(); m.mesh = st.commit(); m.material_override = load("res://art/mat/trim.tres"); m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; m.visibility_range_end = 160.0; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); return m
static func _span(n: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	var d := b - a; var l := maxf(d.length(), 0.01); var y := d / l; var x := y.cross(Vector3(0.31, 0.2, 0.93)).normalized(); n.transform = Transform3D(Basis(x, y * l, x.cross(y)), a)
func _pose(j: Jack) -> void:
	# crank pin on its circle; the beam follows through the connecting rods, the horse head lifts the polished rod
	var pin := CRANK + Vector3(0, -cos(j.a), sin(j.a)) * 0.55; var tail := -2.25; var dz := pin.z - tail; var rest := 1.70; var up := sqrt(maxf(rest * rest - dz * dz * 0.5, 0.1)); var tilt := clampf(asin(clampf((PIVOT - (pin.y + up)) / 2.25, -0.42, 0.42)), -0.42, 0.42)
	var b := Basis(Vector3.RIGHT, -tilt); j.beam.transform = j.base * Transform3D(b, Vector3(0, PIVOT, 0)); j.crank.transform = j.base * Transform3D(Basis(Vector3.RIGHT, -j.a), CRANK); var e := Vector3(0, PIVOT, 0) + b * Vector3(0, -0.08, tail)
	for s in 2: var x := -0.55 if s == 0 else 0.55; _span(j.arms[s], j.base * Vector3(x, pin.y, pin.z), j.base * Vector3(x * 0.9, e.y, e.z))
	var head := Vector3(0, PIVOT, 0) + b * Vector3(0, -0.55, 3.0); _span(j.rod, j.base * Vector3(0, 0.95, 3.02), j.base * Vector3(0, maxf(head.y, 1.2), 3.02))
func _process(dt: float) -> void:
	var c := Game.cam_pos(); var gust := 0.86 + 0.14 * sin(Time.get_ticks_msec() * 0.00021)
	for r in rotors:
		r.a = fmod(r.a + dt * r.w * gust, TAU)
		if r.p.distance_squared_to(c) < 11560000.0: r.n.basis = Basis(Vector3.UP, r.yaw) * Basis(Vector3.BACK, -r.a)
	for j in jacks:
		if j.p.distance_squared_to(c) > 176400.0: continue
		j.a = fmod(j.a + dt * j.w * 0.95, TAU); _pose(j)
	if water == null or Game.fx == null: return
	_t += dt
	if _t < 0.2: return
	_t = 0.0; var close := false
	for q: Array in jets:
		if (q[0] as Vector3).distance_squared_to(c) < 62500.0: close = true; break
	water.visible = close
	if not close: return
	var l: Color = Game.fx.lit; jet.set_shader_parameter("lit", Vector3(l.r, l.g, l.b)); jet.set_shader_parameter("shd", Vector3(l.r, l.g, l.b) * 0.46)
