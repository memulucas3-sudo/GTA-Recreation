class_name Fx extends Node3D
## All short-lived visuals: particles, rubble, decals, torn-off car parts, flashes, rain. Everything is pooled.
enum {SMOKE, FIRE, GLOW, FLAT}
const N := 1000; const NC := 240; const ND := 420; const BIG := AABB(Vector3(-2200, -100, -5200), Vector3(7400, 800, 7400))
var pm: MultiMesh; var pn := 0; var cm: MultiMesh; var cn := 0; var dm: MultiMesh; var dn := 0; var mp: ShaderMaterial; var mc: ShaderMaterial; var mr: ShaderMaterial; var rain: MultiMeshInstance3D; var now := 0.0; var q := 1.0; var lights: Array = []; var beams: MultiMesh; var blobs: MultiMesh; var unders: MultiMesh; var flares: MultiMesh; var spot_on := false; var parts: Array[RigidBody3D] = []; var growing := []; var jets := []; var fires := []; var skid := {}; var _lt := 0.0; var bolts := []; var lit := Color.WHITE; var max_parts := 14
func _ready() -> void:
	mp = _mat("fx"); mp.set_shader_parameter("tex", load("res://art/tex/fx.png")); mp.render_priority = 2; var quad := QuadMesh.new(); quad.size = Vector2.ONE; pm = _mm(quad, N, mp); mc = _mat("chunk"); cm = _mm(_rock(), NC, mc); var fl := PlaneMesh.new(); fl.size = Vector2.ONE; var md := _mat("fxdecal"); md.set_shader_parameter("tex", load("res://art/tex/fxd.png")); md.render_priority = 1; dm = _mm(fl, ND, md)
	mr = _mat("rain"); mr.render_priority = 3; var rm := _mm(quad, 1500, mr); rain = get_child(get_child_count() - 1); rain.visible = false
	for i in 700: rm.set_instance_transform(i, Transform3D(Basis(), Vector3(randf(), randf(), randf())))
	lights = [[Vector3.ZERO, Color.WHITE, 0.0, 1.0, 0.0, 1.0], [Vector3.ZERO, Color.WHITE, 0.0, 1.0, 0.0, 1.0]]; var fs := PlaneMesh.new(); fs.size = Vector2.ONE; fs.subdivide_depth = 5; beams = _mm(fs, 24, _mat("beam")); beams.visible_instance_count = 0; blobs = _mm(fl, 180, _mat("blob")); blobs.visible_instance_count = 0; unders = _mm(fl, 46, _mat("under")); unders.visible_instance_count = 0; var mf := _mat("flare"); mf.render_priority = 4; flares = _mm(_four(), 48, mf); flares.visible_instance_count = 0
	if Game.world and Game.world.props: Game.world.props.broke.connect(_broke)
func _mat(n: String) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n); return m
func _mm(mesh: Mesh, n: int, m: ShaderMaterial) -> MultiMesh:
	var k := MultiMesh.new(); k.transform_format = MultiMesh.TRANSFORM_3D; k.use_colors = true; k.use_custom_data = true; k.mesh = mesh; k.instance_count = n; k.custom_aabb = BIG; var z := Transform3D(Basis().scaled(Vector3.ZERO), Vector3(0, -90, 0))
	for i in n: k.set_instance_transform(i, z)
	var i3 := MultiMeshInstance3D.new(); i3.multimesh = k; i3.material_override = m; i3.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i3.physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF; i3.custom_aabb = BIG; add_child(i3); return k
## Four quads, numbered in UV2: the lamps of a car, front left and right, rear left and right
func _four() -> ArrayMesh:
	var P := PackedVector3Array(); var U := PackedVector2Array(); var X := PackedVector2Array(); var I := PackedInt32Array()
	for i in 4:
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]: P.append(Vector3(c.x - 0.5, c.y - 0.5, i - 1.5)); U.append(c); X.append(Vector2(i, 0))
		I.append_array([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3])
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_TEX_UV2] = X; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func _rock() -> ArrayMesh:
	var b := BoxMesh.new(); b.size = Vector3.ONE; var a := b.get_mesh_arrays(); var P: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	for i in P.size(): var h := hash(Vector3i(P[i] * 4.0)); P[i] *= 0.62 + 0.5 * float(h % 97) / 97.0
	a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_TEX_UV] = null; a[Mesh.ARRAY_TANGENT] = null; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
# ------------------------------------------------------------------ building blocks
## rot above 50 = streak along its flight, stretched by (rot - 50) percent of its speed
func emit(p: Vector3, v: Vector3, life: float, s0: float, s1: float, cell: int, mode: int, tint: Color, glow := 1.0, drag := 0.0, grav := 0.0, spin := 0.0, rot := INF, delay := 0.0) -> void:
	pm.set_instance_transform(pn, Transform3D(Basis(v, Vector3(now + delay, life, randf() * TAU if rot == INF else rot), Vector3(s0, s1, spin)), p)); pm.set_instance_color(pn, tint); pm.set_instance_custom_data(pn, Color(cell + 16 * mode + 0.25, glow, drag, grav)); pn = (pn + 1) % N
func chunk(p: Vector3, v: Vector3, size: float, col: Color, ground: float, metal := 0.0, life := 9.0) -> void:
	cm.set_instance_transform(cn, Transform3D(Basis(v, Vector3(now, life * randf_range(0.7, 1.2), ground), Vector3(size, randf_range(5, 16), randf() * 9.0)), p)); cm.set_instance_color(cn, Color(col.r, col.g, col.b, metal)); cn = (cn + 1) % NC
## cells: 0 masonry hole, 1 metal hole, 2 cracked glass, 3 scorch, 4/5 blood pool, 6 spatter, 7 tyre track, 8 oil, 11 rubble dust, 12 footprint
func decal(p: Vector3, n: Vector3, w: float, cell: int, tint := Color.WHITE, turn := INF, l := 0.0, rough := 0.9) -> int:
	var r := n.cross(Vector3.FORWARD if absf(n.z) < 0.8 else Vector3.RIGHT).normalized(); var f := r.cross(n); var a := randf() * TAU if turn == INF else turn; var x := r * cos(a) + f * sin(a); var z := x.cross(n); dm.set_instance_transform(dn, Transform3D(Basis(x * w, n, z * (l if l > 0.0 else w)), p + n * (0.012 + 0.006 * randf()))); dm.set_instance_color(dn, tint); dm.set_instance_custom_data(dn, Color(cell + 0.25, rough, 0, 0)); var i := dn; dn = (dn + 1) % ND; laid += 1; return i
var laid := 0                  # how many there have been: one that was laid less than ND ago is still there
## A short flash or flicker that lights the surroundings. Two can burn at once; the weaker one gives way.
func light(p: Vector3, col: Color, energy: float, rad: float, life: float) -> void:
	var b := 0 if lights[0][2] / lights[0][3] * lights[0][4] <= lights[1][2] / lights[1][3] * lights[1][4] else 1
	for i in 2: if lights[i][2] > 0.0 and lights[i][0].distance_to(p) < rad * 0.4: b = i
	lights[b] = [p, col, life, life, energy, rad]
var room_i := -2
## The nearest lamplit interior lends its light to everything standing in it.
var shop_room := []            # set by world/rooms.gd while somebody stands in or before a walk-in shop: [middle, long axis, half length, half width, floor y, ceiling y, light, distance]
func _rooms() -> void:
	var p := Game.cam_pos(); var b := -1; var bd: float = shop_room[7] if shop_room.size() else 110.0; var R: Array = Game.nav.g.places.get("rooms", [])
	for i in R.size(): var r: Array = R[i]; var d := Vector2(maxf(maxf(r[0] - p.x, p.x - r[2]), 0.0), maxf(maxf(r[1] - p.z, p.z - r[3]), 0.0)).length(); if d < bd: bd = d; b = i
	var id := b if b >= 0 else (-2 - int(shop_room[8]) if shop_room.size() else -1)
	if id == room_i: return
	room_i = id; var m := Vector2.ZERO; var u := Vector2.RIGHT; var hu := 1.0; var hv := 1.0; var y0 := 0.0; var y1 := -99.0; var c := Vector3.ZERO
	if b >= 0: var q: Array = R[b]; m = Vector2(q[0] + q[2], q[1] + q[3]) * 0.5; hu = (q[2] - q[0]) * 0.5; hv = (q[3] - q[1]) * 0.5; y0 = q[4] - 1.0; y1 = q[4] + q[5] - 0.05; c = Vector3(q[6], q[7], q[8]) * 2.3
	elif shop_room.size(): m = shop_room[0]; u = shop_room[1]; hu = shop_room[2]; hv = shop_room[3]; y0 = shop_room[4] - 0.4; y1 = shop_room[5]; c = shop_room[6] * 2.3
	RenderingServer.global_shader_parameter_set("g_in", Vector4(c.x, c.y, c.z, y1)); RenderingServer.global_shader_parameter_set("g_inb", Vector4(m.x, m.y, u.x / hu, u.y / hu)); RenderingServer.global_shader_parameter_set("g_ind", Vector4(-u.y / hv, u.x / hv, y0, 0.28))
func _lights(dt: float) -> void:
	for i in 2:
		var L: Array = lights[i]; if L[2] <= -1.0: continue
		L[2] -= dt; var e: float = L[4] * clampf(L[2] / L[3], 0.0, 1.0); var q: Vector3 = L[0]; var c: Color = L[1]
		RenderingServer.global_shader_parameter_set("g_l%d" % i, Vector4(q.x, q.y, q.z, L[5] if e > 0.0 else 0.0)); RenderingServer.global_shader_parameter_set("g_l%dc" % i, Vector4(c.r * e, c.g * e, c.b * e, 0))
		if L[2] <= 0.0: L[2] = -2.0
	var v: Vehicle = Game.player.car if Game.player else null; var on := v != null and v.lights and not v.dead and Vehicle.night > 0.05 and v.glass & 64 == 0
	if on or spot_on:
		spot_on = on
		if on: var f := v.get_global_transform_interpolated(); var p: Vector3 = f * Vector3(0, 0.68 if v.half().x < 1.1 else 0.95, float(v.M.L[0]) + 0.05); var d := f.basis.z; RenderingServer.global_shader_parameter_set("g_spot", Vector4(p.x, p.y, p.z, v.half().x * 0.72 if v.kind != "bike" else 0.0)); RenderingServer.global_shader_parameter_set("g_spotd", Vector4(d.x, d.y, d.z, 5.2 * Vehicle.night))
		else: RenderingServer.global_shader_parameter_set("g_spotd", Vector4.ZERO)
	_beams(dt); _flares(); _unders(); _blobs(); _rooms()
## Light pools on the road ahead of everybody else's headlamps. They lie on the road itself: its height under the near end, the middle, the far end and how it falls to the side
## go along as the colour of the instance; each car looks them up again every fourth picture
var lie := {}; var beat := 0
func _beams(_dt: float) -> void:
	var n := 0; beat += 1
	if lie.size() > 60: lie.clear()
	if Vehicle.night > 0.1:
		for v in Vehicle.live:
			if n >= 24: break
			if v.mode == Vehicle.OFF or v.dead or not (v.lights or (Vehicle.night > 0.35 and (v.engine or v.brain))) or v.cam_d > 130.0 or v.driver == Game.player and Game.player.car == v: continue
			var x := v.get_global_transform_interpolated() if v.mode == Vehicle.PHYS else v.global_transform; var L := 11.0; var id := v.get_instance_id(); var M := x * Transform3D(Basis.from_scale(Vector3(6.4, 1, L)), Vector3(0, 0, float(v.M.L[0]) + L * 0.5 - 0.3))
			if not lie.has(id) or (id + beat) % 4 == 0: lie[id] = Color(_dip(M, Vector3(0, 0, -0.5)), _dip(M, Vector3.ZERO), _dip(M, Vector3(0, 0, 0.5)), (_dip(M, Vector3(0.3, 0, 0)) - _dip(M, Vector3(-0.3, 0, 0))) / 0.6)
			beams.set_instance_transform(n, M); beams.set_instance_color(n, lie[id]); n += 1
	beams.visible_instance_count = n
## Light that spreads in the eye round the lamps of cars (shaders/flare.gdshader): at night all of them, by day whoever brakes
func _flares() -> void:
	var n := 0
	for v in Vehicle.live:
		if n >= 48: break
		var b := v._bits; if b <= 0 or not b & 3 or v.mode == Vehicle.OFF or v.dead or v.cam_d > 260.0: continue
		var x := (v.get_global_transform_interpolated() if v.mode == Vehicle.PHYS else v.global_transform) * v.vis.transform; var H: Array = v.M.head; var T: Array = v.M.tail
		flares.set_instance_transform(n, x); flares.set_instance_color(n, Color(H[0], H[1], H[2], 1.0 if b & 1 else 0.0)); flares.set_instance_custom_data(n, Color(T[0], T[1], T[2], (0.5 if b & 1 else 0.0) + (1.0 if b & 2 else 0.0))); n += 1
	flares.visible_instance_count = n
## The dark under and beside a car (shaders/under.gdshader). It lies on the road, not on the body, which dips and rolls on its springs
func _unders() -> void:
	var n := 0
	for v in Vehicle.live:
		if n >= 46: break
		if v.mode == Vehicle.OFF or v.cam_d > 95.0: continue
		var phys := v.mode == Vehicle.PHYS; var x := v.get_global_transform_interpolated() if phys else v.global_transform; var u := x.basis.y; if u.y < 0.5: continue
		var o := x.origin; var k := 0.96
		if phys and v.on_ground == 4:
			var a := v.hitp[0]; var b := v.hitp[1]; var c := v.hitp[2]; var d := v.hitp[3]; var m := (a + b + c + d) * 0.25; u = (a + b - c - d).cross(a + c - b - d).normalized(); if u.y < 0.0: u = -u
			if u.y > 0.5: o.y = m.y - (u.x * (o.x - m.x) + u.z * (o.z - m.z)) / u.y
		elif phys and v.on_ground < 2: k = 0.35
		var f := (x.basis.z - u * x.basis.z.dot(u)).normalized(); var h := v.half(); var w := h.x * 2.0 + 2.5; var l := h.y * 2.0 + 2.5
		unders.set_instance_transform(n, Transform3D(Basis(u.cross(f) * w, u, f * l), o + u * 0.03 + f * v.mid_z())); unders.set_instance_color(n, Color(0, 0, 0, k * clampf((95.0 - v.cam_d) / 20.0, 0.0, 1.0))); unders.set_instance_custom_data(n, Color(h.x, h.y, w, l)); n += 1
	unders.visible_instance_count = n
func _dip(M: Transform3D, q: Vector3) -> float: var p := M * q; return clampf(Game.world.height(p.x, p.z) - p.y, -0.6, 0.6)
## A shoe on the ground is darkest right under the sole; the patch fades as the foot lifts.
func _soles(n: int, rig: Rig, y0: float, a: float) -> int:
	var sk := rig.sk; var T := sk.get_global_transform_interpolated()          # where the figure is drawn, not where the last physics step left it
	for f: int in [27, 31]:
		var b := T * sk.get_bone_global_pose(f).origin; var t := T * sk.get_bone_global_pose(f + 1).origin; var h := minf(b.y - 0.10, t.y - 0.03) - y0; var k := a * clampf(1.0 - h / 0.20, 0.0, 1.0)
		if k < 0.03: continue
		var d := Vector2(t.x - b.x, t.z - b.z); var u := Vector3(d.x, 0.0, d.y).normalized() if d.length() > 0.02 else Vector3.FORWARD; var m := (b + t) * 0.5
		blobs.set_instance_transform(n, Transform3D(Basis(Vector3.UP.cross(u) * 0.34, Vector3.UP, u * 0.54), Vector3(m.x, y0 + 0.032, m.z))); blobs.set_instance_color(n, Color(0, 0, 0, k)); blobs.set_instance_custom_data(n, Color(0.02, 0.10, 0.34, 0.54)); n += 1
	return n
## Dark contact patches that keep people on the ground in shade and at night
func _blobs() -> void:
	var n := 0
	var P: Array = Game.crowd.peds if Game.crowd else []; var pl: Player = Game.player
	if pl and not pl.seated() and pl.feet.on: n = _soles(n, pl.rig, pl.global_position.y, 0.82)
	if pl and not pl.seated() and pl.feet.on: blobs.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(1.05, 1, 1.05)), pl.get_global_transform_interpolated().origin + Vector3(0, 0.03, 0))); blobs.set_instance_color(n, Color(0, 0, 0, 0.55)); blobs.set_instance_custom_data(n, Color(0.10, 0.10, 1.05, 1.05)); n += 1
	for p: Ped in P:
		if n >= 178: break
		if p.state == Ped.RIDE: continue
		var d := p.global_position.distance_to(Vehicle.cam_pos)
		if d > 45.0: continue
		if p.dead() or p.state == Ped.DOWN:
			if d < 26.0 and p.rig.visible: for q: Array in [["spine3", 0.72], ["pelvis", 0.70], ["head", 0.40], ["calf_l", 0.42], ["calf_r", 0.42]]:
				var b := p.rig.bone(q[0]).origin; var h := b.y - p.ground
				if h > 0.75 or n >= 178: continue
				blobs.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(q[1], 1, q[1])), Vector3(b.x, p.ground + 0.03, b.z))); blobs.set_instance_color(n, Color(0, 0, 0, 0.60 * clampf(1.0 - h / 0.75, 0, 1) * clampf((26.0 - d) / 6.0, 0, 1))); blobs.set_instance_custom_data(n, Color(0.06, 0.06, q[1], q[1])); n += 1
			continue
		if d < 17.0 and p.rig.visible and n < 160: n = _soles(n, p.rig, p.ground, 0.82 * clampf((17.0 - d) / 5.0, 0.0, 1.0))
		blobs.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(1.05, 1, 1.05)), p.global_position + Vector3(0, 0.03, 0))); blobs.set_instance_color(n, Color(0, 0, 0, 0.55 * clampf((45.0 - d) / 12.0, 0, 1))); blobs.set_instance_custom_data(n, Color(0.10, 0.10, 1.05, 1.05)); n += 1
	blobs.visible_instance_count = n
func floor_y(p: Vector3) -> float: var h := Game.ray(p + Vector3(0, 0.6, 0), p - Vector3(0, 12, 0), 1); return h.position.y if h.size() else p.y - 1.0
func far(p: Vector3, d := 90.0) -> bool: return p.distance_squared_to(Vehicle.cam_pos) > d * d
func n_(k: float) -> int: var x := k * q; return int(x) + int(randf() < x - int(x))
static func rv(k := 1.0) -> Vector3: return Vector3(randf_range(-k, k), randf_range(-k, k), randf_range(-k, k))
# ------------------------------------------------------------------ frame work
func _process(dt: float) -> void:
	now += dt; mp.set_shader_parameter("now", now); mc.set_shader_parameter("now", now); _lt -= dt
	_lights(dt)
	if _lt <= 0.0: _lt = 0.4; _light_level()
	for i in range(growing.size() - 1, -1, -1):
		var g: Array = growing[i]; g[2] += dt; var k: float = sqrt(minf(g[2] / 7.0, 1.0)); dm.set_instance_transform(g[0], (g[1] as Transform3D).scaled_local(Vector3(0.15 + 0.85 * k, 1, 0.15 + 0.85 * k)))
		if k >= 1.0: growing.remove_at(i)
	for i in range(late.size() - 1, -1, -1):
		late[i][0] -= dt
		if late[i][0] <= 0.0: var q: Array = late[i]; decal(q[1], q[2], q[3], q[4], Color(1, 1, 1, 0.92), INF, 0, q[5]); late.remove_at(i)
	for i in range(jets.size() - 1, -1, -1):
		_jet(jets[i], dt)
		if jets[i][1] <= 0.0: jets.remove_at(i)
	for i in range(fires.size() - 1, -1, -1):
		_burn(fires[i], dt)
		if fires[i][2] <= 0.0: fires.remove_at(i)
	for i in range(parts.size() - 1, -1, -1):
		if not is_instance_valid(parts[i]): parts.remove_at(i)
		elif now - float(parts[i].get_meta("t")) > 45.0: parts[i].queue_free(); parts.remove_at(i)
	_tyres(dt)
func _light_level() -> void:
	var s: SkyRig = Game.sky
	if s == null: return
	var a := Color(s.env.background_color).lerp(Color(0.6, 0.58, 0.55), 0.3); var e := s.env.ambient_light_energy; var sh := a * (0.16 + e * 0.17); var su := s.sun.light_color * s.sun.light_energy * 0.30; lit = Color(sh.r + su.r + 0.02, sh.g + su.g + 0.02, sh.b + su.b + 0.02); mp.set_shader_parameter("shd", Vector3(sh.r, sh.g, sh.b) * 0.75 + Vector3.ONE * 0.012); mp.set_shader_parameter("lit", Vector3(lit.r, lit.g, lit.b)); rain.visible = s.rain > 0.05 and (Game.rooms == null or Game.rooms.here == null); mr.set_shader_parameter("amount", clampf(s.rain * 1.2, 0, 1)); mr.set_shader_parameter("lit", Vector3(lit.r, lit.g, lit.b) * 0.8 + Vector3.ONE * 0.12)
	if rain.visible: mr.set_shader_parameter("now", now)
func _tyres(dt: float) -> void:
	if rain.visible: mr.set_shader_parameter("now", now)
	for v in Vehicle.live:
		if v.mode != Vehicle.PHYS or v.sleeping or v.cam_d > 80.0: continue
		var sp := v.linear_velocity.length(); var wetk: float = Game.sky.wet if Game.sky else 0.0
		for i in 4:
			var s: float = v.slide[i]; var key := v.get_instance_id() * 4 + i
			if s > 0.22 and wetk < 0.6:
				var p: Vector3 = v.hitp[i]; var L = skid.get(key)
				if L == null: skid[key] = p
				elif p.distance_to(L) > 0.42:
					var d: Vector3 = p - L
					if d.length() < 2.5: var n: Vector3 = v.hitn[i]; var f := d.normalized(); dm.set_instance_transform(dn, Transform3D(Basis(n.cross(f) * 0.20, n, f * (d.length() + 0.05)), (p + L) * 0.5 + n * 0.014)); dm.set_instance_color(dn, Color(1, 1, 1, clampf(s * 0.85, 0.15, 0.7))); dm.set_instance_custom_data(dn, Color(7.25, 0.9, 0, 0)); dn = (dn + 1) % ND
					skid[key] = p
				if s > 0.35 and randf() < s * dt * 30.0 * q: emit(p + Vector3(0, 0.12, 0), v.linear_velocity * 0.12 + rv(0.5) + Vector3(0, 0.7, 0), randf_range(0.8, 1.6), 0.35, 1.9, randi() % 3, SMOKE, Color(0.88, 0.88, 0.88, 0.34 * s + 0.08), 1.0, 1.2, -0.5, randf_range(-1, 1))
			elif skid.has(key): skid.erase(key)
			if sp > 6.0 and v.on_ground > 0 and randf() < dt * sp * 0.5 * q:
				var g := v.global_position
				if wetk > 0.35 and i > 1: emit(v.hitp[i], v.linear_velocity * 0.3 + Vector3(randf_range(-0.6, 0.6), 1.6, randf_range(-0.6, 0.6)), 0.5, 0.25, 1.0, 14, SMOKE, Color(0.8, 0.84, 0.88, 0.22), 1.0, 1.5, 3.0)
				elif i > 1 and v.cam_d < 60.0 and Nav.district(g) == "" and absf(g.y - Game.world.height(g.x, g.z)) < 0.6: emit(v.hitp[i], v.linear_velocity * 0.15 + Vector3(0, 0.6, 0) + rv(0.4), 1.3, 0.5, 2.4, 3, SMOKE, Color(0.62, 0.54, 0.42, 0.24), 1.0, 1.4)
# ------------------------------------------------------------------ hooks for vehicles, people and weapons
func dust(p: Vector3, k := 1.0) -> void: for i in n_(5 * k): emit(p + rv(0.4), rv(1.2) + Vector3(0, 0.6, 0), randf_range(0.7, 1.3), 0.4, 1.6, 3, SMOKE, Color(0.66, 0.60, 0.52, 0.34), 1.0, 2.0)
func puff(p: Vector3, col: Color, size := 1.0) -> void: for i in n_(3): emit(p, rv(0.5) + Vector3(0, 0.4, 0), 0.8, 0.12 * size, 0.7 * size, randi() % 4, SMOKE, col, 1.0, 2.0)
func sparks(p: Vector3, v: Vector3, n := 6) -> void: for i in n_(n): emit(p, v * randf_range(0.3, 1.0) + rv(3.0) + Vector3(0, 1.6, 0), randf_range(0.25, 0.7), 0.05, 0.02, 8, GLOW, Color(1.0, 0.72, 0.32), 3.4, 0.6, 9.0, 0, 53.0)
func crash(p: Vector3, dv: float, v: Vector3) -> void:
	if far(p, 120): return
	sparks(p, v * 0.4, clampf(dv * 2.0, 3, 22)); var g := p.y - 0.5
	for i in n_(clampf(dv * 0.8, 0, 12)): chunk(p + rv(0.3), v * randf_range(0.1, 0.5) + rv(2.6) + Vector3(0, 2.2, 0), randf_range(0.03, 0.11), Color(0.10, 0.10, 0.11), g, 1.0 if i % 2 else 0.0)
	if dv > 4.0: dust(p, clampf(dv * 0.15, 0.6, 2.0))
	if Game.audio: Game.audio.crash(p, dv)
	if Game.cam and dv > 5.0: Game.cam.add_shake(clampf((dv - 4.0) * 0.05, 0, 0.5) * clampf(1.0 - p.distance_to(Vehicle.cam_pos) / 30.0, 0, 1))
func glass(p: Vector3, v: Vector3) -> void:
	if far(p): return
	for i in n_(14): emit(p + rv(0.35), v * 0.6 + rv(2.0) + Vector3(0, 1.0, 0), randf_range(0.7, 1.3), randf_range(0.03, 0.10), 0.03, 12, FLAT, Color(0.72, 0.86, 0.88, 0.75), 1.5, 0.3, 10.0, randf_range(-14, 14))
	if Game.audio: Game.audio.at("glass", p)
func impact(p: Vector3) -> void: emit(p, Vector3.ZERO, 0.16, 0.15, 0.55, 9, GLOW, Color(1, 0.95, 0.85), 0.35); puff(p, Color(0.8, 0.78, 0.74, 0.25), 0.6)
func thud(p: Vector3, s: float) -> void:
	puff(p, Color(0.6, 0.55, 0.5, 0.3), 1.0)
	if Game.audio: Game.audio.at("thud", p, clampf(s * 0.8 - 6.0, -6, 6))
func blood(p: Vector3, d: Vector3) -> void: gore(p, d, 0.8)
## How much blood there is: 0 none, 1 normal, 1.7 heavy (settings)
var gore_k := 1.0; var late := []; var pools := []
const RED := Color(0.27, 0.010, 0.008, 0.92)
## A wound opens: a burst in the direction of the blow, drops that fall and leave spots where they land, and a spatter on whatever stands behind
func gore(p: Vector3, d: Vector3, k := 1.0) -> void:
	k *= gore_k
	if k <= 0.02 or far(p, 45): return
	var v := d.normalized(); var s := sqrt(k); emit(p, v * 0.8, 0.15, 0.07 * s, 0.40 * s, 13, SMOKE, RED, 1.0, 3.0, 1.0)
	for i in n_(2.0 * k): emit(p, v * randf_range(1.0, 2.6) * s + rv(0.7), randf_range(0.22, 0.42), 0.06, randf_range(0.16, 0.34) * s, 13, SMOKE, RED, 1.0, 2.2, 6.0)
	for i in n_(7.0 * k): emit(p, (v + rv(0.6)).normalized() * randf_range(1.2, 4.4) * s, randf_range(0.30, 0.60), 0.026, 0.020, 15, SMOKE, RED, 1.0, 0.5, 10.0)
	for i in mini(n_(2.5 * k), 7):
		var w := (v + rv(0.6)).normalized() * randf_range(0.5, 2.6) * s; var h := Game.ray(p, p + Vector3(w.x, 0, w.z) * 0.42 + Vector3(0, -2.4, 0), 1)
		if h.size(): late.append([0.25 + 0.05 * i, h.position, h.normal, randf_range(0.10, 0.30) * s, 13 if randf() < 0.7 else 6, 0.35])
	var b := Game.ray(p, p + (v + rv(0.2)) * 2.6, 1)
	if b.size() and b.normal.y < 0.7: decal(b.position, b.normal, randf_range(0.30, 0.62) * s, 6, Color(1, 1, 1, 0.92), INF, 0, 0.45); if k > 0.8: late.append([0.1, b.position + Vector3(0, -randf_range(0.1, 0.3), 0), b.normal, 0.35 * s, 13, 0.4])
## Sweat and spit that fly off a head when it is struck
func sweat(p: Vector3, d: Vector3, k := 1.0) -> void:
	if far(p, 25): return
	for i in n_(4.0 * k): emit(p, (d.normalized() + rv(0.7)).normalized() * randf_range(1.5, 4.0), randf_range(0.18, 0.36), 0.018, 0.012, 15, SMOKE, Color(0.86, 0.90, 0.95, 0.55), 1.0, 1.0, 9.0)
## What a dragged body leaves behind
func smear(p: Vector3, yaw: float) -> void:
	if gore_k <= 0.0 or far(p, 45): return
	var h := Game.ray(p + Vector3(0, 0.5, 0), p - Vector3(0, 0.8, 0), 1)
	if h.size(): decal(h.position, h.normal, randf_range(0.26, 0.38), 14, Color(1, 1, 1, 0.85), _along(h.normal, yaw), 0.50, 0.30)
## Turn of a decal on the ground that makes its length point along yaw
func _along(n: Vector3, yaw: float) -> float:
	var r := n.cross(Vector3.FORWARD if absf(n.z) < 0.8 else Vector3.RIGHT).normalized(); var f := r.cross(n); var d := Vector3(sin(yaw), 0, cos(yaw)); var x := d.cross(n).normalized() * -1.0; return atan2(x.dot(f), x.dot(r))
func drip(p: Vector3) -> void:
	if gore_k <= 0.0 or far(p, 35): return
	var h := Game.ray(p, p - Vector3(0, 2.2, 0), 1)
	if h.size(): decal(h.position, h.normal, randf_range(0.07, 0.17), 13, Color(1, 1, 1, 0.9), INF, 0, 0.35)
## → [where, how wide in the end], or nothing
static func spin(p: Vector3) -> float: return fposmod(p.x * 7.31 + p.z * 3.17, TAU)          # shape and turn of a pool follow from its place, so that it dries exactly where it was
static func blot(p: Vector3) -> int: return 4 + absi(int(p.x * 13.0)) % 2
func pool(p: Vector3) -> Array:
	if gore_k <= 0.0: return []
	var h := Game.ray(p + Vector3(0, 0.8, 0), p - Vector3(0, 1.5, 0), 1)
	if h.size() and h.normal.y > 0.8:
		var w := randf_range(1.1, 1.6) * (0.75 + 0.35 * gore_k); var i := decal(h.position, h.normal, w, blot(h.position), Color.WHITE, spin(h.position), 0, 0.44); growing.append([i, dm.get_instance_transform(i), 0.0]); pools.append([h.position, w * 0.42])
		if pools.size() > 12: pools.pop_front()
		return [h.position, w]
	return []
## Somebody puts a foot down: soles that went through blood leave prints for a while. who = anything with metadata
func sole(who: Object, p: Vector3, yaw: float, left_: bool) -> void:
	if gore_k <= 0.0: return
	for q in pools: if absf(p.y - q[0].y) < 0.4 and Vector2(p.x - q[0].x, p.z - q[0].z).length() < q[1]: who.set_meta("sole", 14); return
	var n: int = who.get_meta("sole", 0)
	if n <= 0: return
	who.set_meta("sole", n - 1); var s := Vector3(cos(yaw), 0, -sin(yaw)) * (0.10 if left_ else -0.10); var h := Game.ray(p + s + Vector3(0, 0.4, 0), p + s - Vector3(0, 0.6, 0), 1)
	if h.size(): decal(h.position, h.normal, 0.17, 15, Color(1, 1, 1, 0.95 * minf(n / 9.0, 1.0)), _along(h.normal, yaw), 0.32, 0.4)
func splash(p: Vector3, k := 1.0) -> void:
	for i in n_(14 * k): emit(p + Vector3(randf_range(-0.6, 0.6), 0, randf_range(-0.6, 0.6)) * k, rv(1.6) * k + Vector3(0, randf_range(2, 5) * sqrt(k), 0), randf_range(0.6, 1.1), 0.3 * k, 1.1 * k, 14, SMOKE, Color(0.86, 0.92, 0.95, 0.6), 1.0, 0.4, 9.0)
	if Game.audio: Game.audio.at("splash", p)
func engine_smoke(v: Vehicle, k: float, dt: float) -> void:
	if randf() > dt * (6.0 + 16.0 * (0.32 - k) * 3.0) * q: return
	var big := v.kind in ["bus", "van", "bigtruck"]; var p := v.global_transform * Vector3(randf_range(-0.4, 0.4), 0.95 if not big else 1.2, float(v.M.L[0]) - (0.6 if not big else 0.3)); var b := clampf((0.32 - k) * 4.0, 0, 1); emit(p, v.linear_velocity * 0.75 + Vector3(randf_range(-0.3, 0.3), 1.6, randf_range(-0.3, 0.3)), randf_range(1.2, 2.2), 0.3, 2.0, randi() % 3, SMOKE, Color(0.75, 0.75, 0.75, 0.35).lerp(Color(0.05, 0.05, 0.05, 0.75), b), 1.0, 0.7, -0.8, randf_range(-1, 1))
	if k < 0.12: emit(p + rv(0.25), v.linear_velocity * 0.9 + Vector3(0, 1.5, 0), randf_range(0.35, 0.6), 0.5, 0.9, 6, FIRE, Color(0.06, 0.05, 0.05, 0.95), 2.6, 0.3, -1.0, 0, randf_range(-0.2, 0.2))
func wreck_fire(v: Vehicle, dt: float) -> void: flames(v.global_transform * Vector3(0, 0.75, v.mid_z()), Vector2(v.half().x * 0.8, v.half().y * 0.75), v.global_basis, clampf(v.fire / 8.0, 0.2, 1.0), dt)
func flames(p: Vector3, half_: Vector2, b: Basis, k: float, dt: float) -> void:
	if far(p, 120): return
	if randf() < dt * 34.0 * k * q: var s := randf_range(0.7, 1.5) * (0.6 + 0.6 * k); emit(p + b * Vector3(randf_range(-half_.x, half_.x), randf_range(-0.2, 0.3), randf_range(-half_.y, half_.y)), Vector3(randf_range(-0.2, 0.2), randf_range(1.2, 2.4), randf_range(-0.2, 0.2)), randf_range(0.45, 0.85), s, s * 1.25, 6 if randf() < 0.6 else 4, FIRE, Color(0.05, 0.045, 0.04, 0.95), 2.7, 0.4, -1.2, 0, randf_range(-0.25, 0.25))
	if randf() < dt * 11.0 * k * q: emit(p + Vector3(0, 1.1, 0) + rv(0.4), Vector3(0.5, randf_range(2.0, 3.2), 0.2), randf_range(2.4, 3.8), 0.9, 4.2, randi() % 3, SMOKE, Color(0.055, 0.052, 0.05, 0.72), 1.0, 0.25, -0.2, randf_range(-0.6, 0.6))
	if randf() < dt * 6.0 * k: emit(p, Vector3(randf_range(-0.8, 0.8), randf_range(2, 4), randf_range(-0.8, 0.8)), randf_range(0.8, 1.6), 0.05, 0.02, 9, GLOW, Color(1, 0.45, 0.12), 4.0, 0.5, -0.5)
	if randf() < dt * 9.0: light(p + Vector3(0, 1.0, 0), Color(1.0, 0.48, 0.16), randf_range(1.6, 2.6) * k * (0.35 + Vehicle.night), 10.0, 0.22)
## A pool of burning fuel: [position, radius, time left, owner, tick]
func fire_pool(p: Vector3, r: float, t: float, by: Object = null) -> void: decal(p, Vector3.UP, r * 2.4, 3, Color(1, 1, 1, 0.85)); fires.append([p, r, t, by, 0.0])
func _burn(f: Array, dt: float) -> void:
	f[2] -= dt; f[4] -= dt; flames(f[0] + Vector3(0, 0.25, 0), Vector2(f[1], f[1]) * 0.7, Basis(), clampf(f[2] / 3.0, 0.25, 1.4), dt)
	if f[4] <= 0.0 and Game.arms: f[4] = 0.4; Game.arms.scorch(f[0], f[1], 9.0, f[3])
func explosion(p: Vector3, rad := 7.5, dmg := 420.0, by: Object = null, source: Object = null) -> void:
	if Game.amb: Game.amb.noise(p, 110.0)
	var k := rad / 7.5; var g := floor_y(p); var h := p.distance_to(Vehicle.cam_pos); light(p + Vector3(0, 1.5, 0), Color(1.0, 0.62, 0.28), 9.0 * k, 26.0 * k, 0.55); decal(Vector3(p.x, g, p.z), Vector3.UP, 6.5 * k, 3); emit(p, Vector3.ZERO, 0.20, 4.0 * k, 9.0 * k, 9, GLOW, Color(1, 0.86, 0.6), 2.4); emit(p + Vector3(0, 0.2, 0), Vector3.ZERO, 0.32, 1.5 * k, 13.0 * k, 11, GLOW, Color(0.9, 0.85, 0.75), 0.5)
	for i in n_(15): var d := (rv(1.0) + Vector3(0, 0.55, 0)).normalized(); emit(p + d * 0.5 * k, d * randf_range(2.5, 8.0) * k, randf_range(0.55, 1.15), 1.3 * k, randf_range(3.2, 5.2) * k, [4, 5, 7][i % 3], FIRE, Color(0.05, 0.045, 0.04, 1.0), 3.3, 2.6, -2.2, randf_range(-1.2, 1.2), INF, randf() * 0.07)
	for i in n_(13): var d := (rv(1.0) + Vector3(0, 0.6, 0)).normalized(); emit(p + d * 0.8 * k, d * randf_range(2.0, 5.5) * k + Vector3(0, 1.4, 0), randf_range(2.6, 4.6), 1.6 * k, randf_range(4.5, 7.5) * k, i % 3, SMOKE, Color(0.075, 0.07, 0.066, 0.82), 1.0, 1.5, -0.55, randf_range(-0.5, 0.5), INF, 0.12 + randf() * 0.2)
	for i in n_(12): var a := randf() * TAU; emit(Vector3(p.x, g + 0.3, p.z), Vector3(cos(a), 0.10, sin(a)) * randf_range(6, 12) * k, randf_range(0.9, 1.6), 0.8, 3.2 * k, 3, SMOKE, Color(0.58, 0.53, 0.46, 0.42), 1.0, 2.6)
	for i in n_(26): emit(p, (rv(1.0) + Vector3(0, 0.6, 0)).normalized() * randf_range(8, 22), randf_range(0.5, 1.3), 0.07, 0.03, 8, GLOW, Color(1.0, 0.62, 0.22), 4.5, 0.8, 9.0, 0, 52.4)
	for i in n_(28): chunk(p + rv(0.5), (rv(1.0) + Vector3(0, 0.9, 0)).normalized() * randf_range(4, 14), randf_range(0.05, 0.26), [Color(0.06, 0.055, 0.05), Color(0.16, 0.15, 0.14), Color(0.11, 0.10, 0.10)][i % 3], g + 0.02, float(i % 2), 12.0)
	for i in n_(4): var v := (rv(1.0) + Vector3(0, 1.1, 0)).normalized() * randf_range(7, 13); for j in 7: var t := j * 0.09; emit(p + v * t - Vector3(0, 5.0 * t * t, 0), v * 0.06, randf_range(1.0, 1.7), 0.28 + 0.05 * j, 1.1, j % 3, SMOKE, Color(0.12, 0.11, 0.10, 0.6), 1.0, 1.0, 0, 0, INF, t)
	if Game.cam: Game.cam.add_shake(clampf(1.35 - h / 55.0, 0, 1.2) * minf(k, 1.3))
	if Game.audio: Game.audio.blast(p, k)
	if Game.arms: Game.arms.blast(p, rad, dmg, by, source)
# ------------------------------------------------------------------ guns
func muzzle(p: Vector3, d: Vector3, k := 1.0) -> void:
	emit(p + d * 0.10 * k, d * 0.5, 0.06, 0.22 * k, 0.42 * k, 10, GLOW, Color(1.0, 0.80, 0.46), 3.0); emit(p + d * 0.22 * k, d * 6.0, 0.05, 0.16 * k, 0.12 * k, 8, GLOW, Color(1.0, 0.74, 0.40), 3.2, 0, 0, 0, 56.0); emit(p + d * 0.2, d * 1.4 + Vector3(0, 0.3, 0), 0.7, 0.10 * k, 0.55 * k, randi() % 3, SMOKE, Color(0.75, 0.75, 0.75, 0.16), 1.0, 2.5); light(p + d * 0.3, Color(1.0, 0.72, 0.38), 1.6 * k * (0.5 + Vehicle.night), 7.0 * k, 0.07)
func tracer(a: Vector3, b: Vector3) -> void: var d := b - a; var l := d.length(); if l > 6.0: emit(a + d / l * 2.0, d / l * 260.0, minf((l - 3.0) / 260.0, 0.6), 0.035, 0.03, 8, GLOW, Color(1.0, 0.84, 0.55), 2.2, 0, 0, 0, 51.2)
func casing(p: Vector3, side_: Vector3, big := false) -> void: chunk(p, side_ * randf_range(1.4, 2.4) + Vector3(0, randf_range(1.4, 2.2), 0) + rv(0.3), 0.022 if not big else 0.04, Color(0.62, 0.42, 0.14) if not big else Color(0.42, 0.05, 0.04), floor_y(p), 1.0, 6.0)
func bullet(p: Vector3, n: Vector3, d: Vector3, what: String) -> void:
	if far(p, 100): return
	var rf := d.bounce(n).normalized()
	match what:
		"car": sparks(p, rf * 5.0, 5); emit(p, n * 0.4, 0.08, 0.10, 0.26, 9, GLOW, Color(1, 0.8, 0.5), 2.0); puff(p, Color(0.5, 0.48, 0.46, 0.16), 0.35)
		"metal": sparks(p, rf * 5.0, 5); decal(p, n, 0.075, 1); emit(p, n * 0.4, 0.08, 0.08, 0.22, 9, GLOW, Color(1, 0.8, 0.5), 2.0)
		"dirt": for i in n_(4): emit(p, n * randf_range(1.0, 3.0) + rv(0.6), 0.6, 0.08, 0.5, 3, SMOKE, Color(0.42, 0.34, 0.25, 0.7), 1.0, 2.0, 5.0)
		"water": splash(p, 0.25)
		"wood":
			decal(p, n, 0.07, 0, Color(0.55, 0.42, 0.28))
			for i in n_(3): chunk(p, n * 2.0 + rv(1.2), 0.03, Color(0.45, 0.32, 0.18), p.y - 1.2)
		_:
			decal(p, n, randf_range(0.10, 0.16), 0, Color(0.95, 0.92, 0.88, 0.95))
			for i in n_(4): emit(p, n * randf_range(0.6, 2.4) + rv(0.4), randf_range(0.5, 0.9), 0.08, 0.55, 3, SMOKE, Color(0.72, 0.68, 0.62, 0.5), 1.0, 2.4, 0.4)
			for i in n_(3): chunk(p, n * randf_range(1, 3) + rv(1.2), randf_range(0.015, 0.045), Color(0.42, 0.39, 0.35), p.y - 1.4, 0, 4.0)
			if randf() < 0.3: sparks(p, rf * 4.0, 2)
# ------------------------------------------------------------------ props that break
func _broke(kind: String, m: Dictionary, xf: Transform3D, vel: Vector3) -> void:
	var p := xf.origin; var c := p + Vector3(0, minf(float(m.hi[1]) * 0.5, 1.2), 0)
	if far(p, 130): return
	var snd: String = m.get("snd", "metal"); dust(p, 0.6)
	if Game.audio: Game.audio.at({"metal": "clang", "wood": "crack", "plastic": "knock", "glass": "glass", "stone": "thud", "paper": "knock"}.get(snd, "knock"), p)
	if m.has("jet"): jets.append([p + Vector3(0, 0.25, 0), 26.0, 0.0])
	if m.has("spark"): sparks(p + Vector3(0, 0.3, 0), Vector3(0, 3, 0), 24); light(p + Vector3(0, 0.5, 0), Color(0.6, 0.8, 1.0), 3.0, 8.0, 0.25)
	if m.has("lamp"): glass(xf * Vector3(float(m.lamp[0]), float(m.lamp[1]), float(m.lamp[2])) if m.lamp is Array and m.lamp.size() > 2 else c, vel * 0.5)
	if m.phys == "boom": explosion(c, 6.0, 330.0, Game.player); return
	if m.has("brk") or snd == "wood":
		var col := Color(0.42, 0.30, 0.18) if snd == "wood" else (Color(0.5, 0.42, 0.3) if snd == "paper" else Color(0.22, 0.23, 0.24)); var s := Vector3(float(m.hi[0]) - float(m.lo[0]), float(m.hi[1]) - float(m.lo[1]), float(m.hi[2]) - float(m.lo[2]))
		for i in n_(clampf(s.length() * 9.0, 6, 22)): chunk(xf * Vector3(randf_range(m.lo[0], m.hi[0]), randf_range(m.lo[1], m.hi[1]), randf_range(m.lo[2], m.hi[2])), vel * randf_range(0.2, 0.8) + rv(2.2) + Vector3(0, 1.6, 0), randf_range(0.05, 0.22) * clampf(s.length() * 0.6, 0.6, 1.6), col * randf_range(0.7, 1.2), p.y + 0.02, 0.0, 14.0)
	elif snd == "glass": glass(c, vel * 0.5)
func _jet(j: Array, dt: float) -> void:
	j[1] -= dt; var p: Vector3 = j[0]; var k := clampf(j[1] / 4.0, 0.15, 1.0)
	if far(p, 90): return
	if randf() < dt * 44.0 * q: emit(p + rv(0.05), Vector3(randf_range(-0.6, 0.6), 9.5 * k, randf_range(-0.6, 0.6)), 1.45 * k + 0.2, 0.30, 1.5, 14, SMOKE, Color(0.84, 0.91, 0.95, 0.55), 1.0, 0.0, 13.0, 0)
	if randf() < dt * 12.0 * q: emit(p + Vector3(randf_range(-1.2, 1.2), 0, randf_range(-1.2, 1.2)), Vector3(0, 0.5, 0), 0.7, 0.4, 1.6, 14, SMOKE, Color(0.84, 0.91, 0.95, 0.35), 1.0, 1.0)
	j[2] -= dt
	if j[2] <= 0.0:
		j[2] = 0.3
		for v in Vehicle.live: if v.mode == Vehicle.PHYS and Vector2(v.global_position.x - p.x, v.global_position.z - p.z).length() < 2.2 and v.fire > 0.0 and not v.dead: v.fire = 0.0; v.hp = maxf(v.hp, v.hp0 * 0.13)
## A panel torn off a car
func car_part(v: Vehicle, part: int, c: Vector3, s: Vector3) -> void:
	if far(v.global_position, 110): return
	if parts.size() >= max_parts: parts[0].queue_free(); parts.remove_at(0)
	var b := RigidBody3D.new(); b.collision_layer = 16; b.collision_mask = 1 | 16; b.mass = 14.0; b.set_meta("t", now); b.angular_damp = 0.6; var cs := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = s.max(Vector3.ONE * 0.08); cs.shape = x; b.add_child(cs); var m := MeshInstance3D.new(); m.mesh = v.K.lods[0]; m.position = -c; m.custom_aabb = AABB(c - s, s * 2.0); b.add_child(m); m.set_instance_shader_parameter("i_paint", v.paint); m.set_instance_shader_parameter("i_paint2", v.paint2); m.set_instance_shader_parameter("i_state", Vector4(0, 0, v.dirt, v.burnt)); m.set_instance_shader_parameter("i_tex", Vector4(v.M.layers[0], v.M.layers[1], part, v.glass)); m.set_instance_shader_parameter("i_wheel", Vector4.ZERO)
	Game.world.add_child(b); b.global_transform = v.global_transform * Transform3D(Basis(), c); b.reset_physics_interpolation(); var o := (v.global_basis * Vector3(c.x, 0, c.z - v.mid_z())).normalized(); b.linear_velocity = v.linear_velocity * 0.75 + o * randf_range(1.5, 3.5) + Vector3(0, randf_range(1.5, 4.0) * (2.2 if v.dead else 1.0), 0); b.angular_velocity = rv(5.0); parts.append(b)
