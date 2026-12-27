class_name Ambient extends Node3D
## Small life around the player that no job needs: gulls, pigeons and crows, paper and leaves on the wind, steam from the manholes, moths round the lamps, fireflies, sails on the bay, airliners.
const NS := 10; const NF := 16; const NL := 44; const NM := 28
## Open places where birds come down: middle, reach, kind (0 gull, 1 pigeon, 2 crow)
const DOWN := [[Vector3(-456.9, 6.3, 223.5), 17.0, 1], [Vector3(-440, 6.3, 205), 9.0, 1], [Vector3(209, 10.4, -65), 26.0, 1], [Vector3(188, 10.4, -30), 16.0, 1], [Vector3(232, 10.4, -98), 18.0, 2], [Vector3(-136, 3.9, 800), 8.0, 0], [Vector3(-136, 3.9, 880), 8.0, 0], [Vector3(-136, 3.9, 906), 9.0, 0], [Vector3(-1015, 3.4, 90), 14.0, 0], [Vector3(-1015, 3.4, -60), 14.0, 0], [Vector3(-930, 3.4, -210), 14.0, 0],
	[Vector3(-985, 3.4, 345), 12.0, 0], [Vector3(-200, 2.2, 712), 24.0, 0], [Vector3(60, 2.2, 716), 24.0, 0], [Vector3(300, 2.2, 716), 24.0, 0], [Vector3(381, 6.8, 190), 9.0, 1], [Vector3(-516, 91.9, -925), 18.0, 2], [Vector3(-602, 7.5, 58), 7.0, 1]]
class Bird:
	var p := Vector3.ZERO; var v := Vector3.ZERO; var yaw := 0.0; var pitch := 0.0; var roll := 0.0; var st := 0; var t := 0.0; var ph := 0.0; var flap := 0.0; var fold := 0.0; var kind := 0; var k := 1.0; var home := Vector3.ZERO; var a := 0.0; var r := 0.0; var h := 0.0; var w := 1.0; var go := Vector3.INF; var late := 0.0; var on := false
class Bit:
	var p := Vector3(0, -50, 0); var v := Vector3.ZERO; var e := Vector3.ZERO; var s := Vector3.ZERO; var g := 0.0; var rest := false; var thr := 0.7; var c := 0; var t := 0.0; var k := 0.3; var on := false; var tint := 1.0
var downs: Array = []; var now := 0.0; var eye := Vector3.ZERO; var me := Vector3.ZERO; var wind := Vector2(0.96, 0.29); var gust := 0.5; var sky_b: Array[Bird] = []; var fl: Array = []; var bits: Array[Bit] = []; var bm: MultiMesh; var lm: MultiMesh; var mm: MultiMesh; var sc := Vector3.INF; var fast: Array = []; var trees := PackedVector3Array(); var lamps := PackedVector3Array(); var holes := PackedVector3Array(); var _t := 0.0; var _tt := 0.0; var _st := 0.0; var _n := 0; var boats: Array = []; var plane: MeshInstance3D; var plane_t := 40.0; var plane_v := Vector3.ZERO; var loud := []
func _ready() -> void:
	bm = _mm(_bird_mesh(), NS + NF, "bird"); lm = _mm(_sheet(), NL, "litter"); (get_child(1) as MultiMeshInstance3D).material_override.set_shader_parameter("tex", load("res://art/tex/drift.png")); var q := QuadMesh.new(); q.size = Vector2.ONE; mm = _mm(q, NM, "mote", true)
	for i in NS: sky_b.append(Bird.new())
	for i in 2:
		var L := []; for j in NF / 2: L.append(Bird.new())
		fl.append({c = Vector3.INF, birds = L, i = -1, away = 0.0, next = 0.0})
	for i in NL: var b := Bit.new(); b.thr = randf_range(0.45, 0.95); bits.append(b)
	for p in Game.nav.g.places.get("manholes", []): if hash(Vector2(p[0], p[1])) % 4 == 0: holes.append(Vector3(p[0], Game.world.height(p[0], p[1]) + 0.03, p[1]))
	downs = DOWN.duplicate()
	for pl: Dictionary in Game.nav.all_():            # out in the county: pigeons in the squares, crows on the farms, gulls on the cliffs
		var c: Vector3 = pl.pos; if not County.outside(c.x, c.z) or not (pl.kind in ["sight", "farm", "lookout", "light"]): continue
		var wet: bool = Game.world.height(c.x + 160.0, c.z) < 0.5 or Game.world.height(c.x - 160.0, c.z) < 0.5 or Game.world.height(c.x, c.z + 160.0) < 0.5 or Game.world.height(c.x, c.z - 160.0) < 0.5
		downs.append([c + Vector3(sin(pl.yaw), 0, cos(pl.yaw)) * 7.0, 15.0, 0 if wet else (1 if Nav.district(c) != "" else 2)])
	_fleet()
func _mm(mesh: Mesh, n: int, sh: String, colours := false) -> MultiMesh:
	var k := MultiMesh.new(); k.transform_format = MultiMesh.TRANSFORM_3D; k.use_custom_data = not colours; k.use_colors = colours; k.mesh = mesh; k.instance_count = n; var big := AABB(Vector3(-2600, -100, -5400), Vector3(8000, 900, 8000)); k.custom_aabb = big; var i := MultiMeshInstance3D.new(); i.multimesh = k; var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh); i.material_override = m; i.custom_aabb = big; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF; add_child(i); return k
## A shot, a blast or a crash: birds within reach go up
func noise(at: Vector3, r: float) -> void: loud = [at, r, now + 0.4]
func _process(dt: float) -> void:
	if Game.player == null or Game.world == null: return
	dt = minf(dt, 0.1); now += dt; eye = Game.cam_pos(); me = Game.player.global_position; _t -= dt; _tt -= dt
	gust = clampf(0.50 + 0.26 * sin(now * 0.13) + 0.20 * sin(now * 0.37 + 1.3) + 0.10 * sin(now * 0.91) + Game.sky.rain * 0.45 + Game.sky.blow * 0.6, 0.05, 1.6); RenderingServer.global_shader_parameter_set("g_wind", Vector4(1.0, 0.3, 0.28 + gust * 0.5, 0.0))
	if _t <= 0.0:
		_t = 0.12; fast.clear()
		for v in Vehicle.live: if v.mode != Vehicle.OFF and absf(v.speed) > 4.0 and v.cam_d < 60.0: fast.append([v.global_position, v.global_basis.z * v.speed])
	if _tt <= 0.0: _tt = 1.7; _look_round()
	_birds(dt); _litter(dt); _steam(dt); _motes(); _afar(dt)
## Where the closest broad-leaved trees and street lamps stand
func _look_round() -> void:
	trees.clear(); lamps.clear(); var W: CityWorld = Game.world
	for c in W.cells:
		var o := CityWorld.origin(c); if absf(o.x - me.x) > 136.0 or absf(o.z - me.z) > 136.0: continue
		var d: CellData = W.cells[c].data
		for i in d.kinds.size():
			var n := d.kinds[i]; var tree := n in ["tree_plane", "tree_maple", "tree_birch", "tree_oak", "tree_apple"]; var K: PropField.Kind = W.props.kinds.get(n); if K == null or not (tree or K.meta.has("lamp")): continue
			var b := d.bufs[i]; var L := Vector3.ZERO; if not tree: L = Vector3(float(K.meta.lamp[0]), float(K.meta.lamp[1]), float(K.meta.lamp[2])) if K.meta.lamp is Array and K.meta.lamp.size() > 2 else Vector3(0, 5, 0)
			for j in range(0, b.size(), 16):
				var x := b[j + 3] - me.x; var z := b[j + 11] - me.z; if x * x + z * z > (1500.0 if tree else 700.0) or b[j + 5] == 0.0: continue
				if tree: trees.append(Vector3(b[j + 3], b[j + 7], b[j + 11]))
				else: lamps.append(Vector3(b[j] * L.x + b[j + 1] * L.y + b[j + 2] * L.z + b[j + 3], b[j + 4] * L.x + b[j + 5] * L.y + b[j + 6] * L.z + b[j + 7], b[j + 8] * L.x + b[j + 9] * L.y + b[j + 10] * L.z + b[j + 11]))
	var A := Array(lamps); A.sort_custom(func(a, b): return a.distance_squared_to(me) < b.distance_squared_to(me)); lamps = PackedVector3Array(A.slice(0, 3))
# ------------------------------------------------------------------ birds
func _birds(dt: float) -> void:
	if sc == Vector3.INF or sc.distance_to(Vector3(me.x, sc.y, me.z)) > 270.0: _new_sky()
	var n := 0; var dark: float = Game.sky.night
	for b in sky_b:
		b.on = b.on and (b.kind == 0 or dark < 0.85); b.a += b.w * dt; var o := b.p; b.p = sc + Vector3(cos(b.a) * b.r, b.h + sin(b.a * 1.7 + b.ph) * 3.0, sin(b.a) * b.r * 0.72); _aim(b, (b.p - o) / maxf(dt, 0.001), dt); b.t -= dt
		if b.t <= 0.0: b.late = 0.0 if b.late > 0.5 else 1.0; b.t = randf_range(1.0, 2.4) if b.late > 0.5 else (randf_range(2.0, 5.5) if b.kind == 0 else randf_range(0.4, 1.2))
		b.flap = move_toward(b.flap, b.late, dt * 2.5); b.fold = 0.0; _beat(b, dt); _put(n, b); n += 1
	for F: Dictionary in fl:
		if now > F.next and (F.c == Vector3.INF or F.c.distance_to(me) > 120.0): F.next = now + 1.3; _new_flock(F)
		var scared := false
		for b: Bird in F.birds:
			if b.on: scared = _bird(b, F, dt) or scared
			_put(n, b); n += 1
		if scared and now > F.away: F.away = now + 6.0; if Game.audio: Game.audio.at("flutter", F.c)
func _new_sky() -> void:
	var d := Nav.district(me); var gulls: bool = d in ["port", "beach", "oldquay", "mainst"] or Game.world.height(me.x + 120.0, me.z) < 0.0 or Game.world.height(me.x, me.z + 160.0) < 0.0; var kind := 0 if gulls else (2 if d in ["suburb", "", "villas", "wells", "ranch", "strip", "village"] else 1); var a := randf() * TAU; var q := me + Vector3(cos(a), 0, sin(a)) * randf_range(50.0, 110.0); sc = Vector3(q.x, maxf(Game.world.height(q.x, q.z), 0.0) + (24.0 if kind == 0 else 30.0), q.z)
	for i in NS: var b := sky_b[i]; b.kind = kind; b.k = [1.15, 0.72, 0.9][kind] * randf_range(0.9, 1.1); b.on = i < [NS, NS, 5][kind]; b.a = randf() * TAU if kind != 1 else 1.0 + i * 0.045 * (1 + i % 3); b.r = randf_range(16.0, 62.0) if kind != 1 else 44.0 + (i % 4) * 1.6; b.h = randf_range(-7.0, 20.0) if kind != 1 else 6.0 + (i % 3) * 1.2; b.w = [randf_range(5.5, 8.5) * (1 if i % 3 else -1), 11.0, randf_range(6.0, 9.0)][kind] / b.r; b.ph = randf() * TAU
func _new_flock(F: Dictionary) -> void:
	F.c = Vector3.INF; var best := -1; var bd := 1e9
	for i in downs.size():
		var d: float = downs[i][0].distance_to(me); if d > 105.0 or d >= bd or fl.any(func(q): return q.i == i) or (d < 34.0 and Game.crowd and Game.crowd._seen(downs[i][0])): continue
		best = i; bd = d
	F.i = best
	if best < 0:
		for b: Bird in F.birds: b.on = false
		return
	var D: Array = downs[best]; var a := randf() * TAU; var c: Vector3 = D[0] + Vector3(cos(a), 0, sin(a)) * float(D[1]) * sqrt(randf()) * 0.8; var h: Dictionary = Game.ray(c + Vector3(0, 4, 0), c - Vector3(0, 3, 0), 1) if Game.world.has_ground(c) else {}
	if h.is_empty() or absf(h.position.y - c.y) > 1.6:                     # no floor there yet: try again in a moment
		F.i = -1; for b: Bird in F.birds: b.on = false
		return
	F.c = h.position; F.away = 0.0; var j := 0; var many: int = [5, 8, 3][int(D[2])]
	for b: Bird in F.birds: b.on = j < many; j += 1; b.kind = D[2]; b.k = [1.05, 0.62, 0.85][b.kind] * randf_range(0.92, 1.08); b.home = _floor(F.c + Vector3(randfn(0, 1.5), 0, randfn(0, 1.5)), 1.5); b.on = b.on and absf(b.home.y - F.c.y) < 0.6; b.p = b.home; b.st = 1; b.fold = 1.0; b.flap = 0.0; b.yaw = randf() * TAU; b.pitch = 0.0; b.roll = 0.0; b.t = randf() * 3.0; b.go = Vector3.INF; b.ph = randf() * TAU; b.on = b.on and Game.sky.night < 0.8
func _floor(p: Vector3, up: float) -> Vector3: var h: Dictionary = Game.ray(p + Vector3(0, up, 0), p - Vector3(0, 6, 0), 1); return h.position if h.size() else Vector3(p.x, maxf(Game.world.height(p.x, p.z), 0.0), p.z)
## One bird of a flock on the ground or on its way up and back; true when it takes fright now
func _bird(b: Bird, F: Dictionary, dt: float) -> bool:
	var fright := false; b.t -= dt
	match b.st:
		1:
			var d := b.p.distance_to(me); var from := me; var danger: bool = d < (2.6 if Game.player.crouch else (4.2 if Game.player.velocity.length() < 2.6 else 6.5)) and Game.player.visible
			for f in fast: if f[0].distance_to(b.p + f[1] * -0.25) < 7.0: danger = true; from = f[0]
			if loud.size() and now < loud[2] and loud[0].distance_to(b.p) < loud[1]: danger = true; from = loud[0]
			if danger or (now < F.away - 5.6 and randf() < dt * 9.0): b.late = randf() * 0.28; b.st = 4; b.a = atan2(b.p.x - from.x, b.p.z - from.z) + randfn(0, 0.45)
			elif b.go != Vector3.INF:
				var q := b.go - b.p; q.y = 0.0; var l := q.length(); if l < 0.05: b.go = Vector3.INF; b.t = randf_range(0.3, 1.6)
				else: b.yaw = lerp_angle(b.yaw, atan2(q.x, q.z), 1.0 - exp(-9.0 * dt)); b.p += q / l * minf(0.42 * dt, l); b.pitch = 0.10 * sin(now * 17.0 + b.ph)
			elif b.t <= 0.0:
				if randf() < 0.45: b.go = b.home + Vector3(randfn(0, 0.9), 0, randfn(0, 0.9)); b.go.y = b.p.y
				b.t = randf_range(1.0, 3.4); b.late = float(randf() < 0.65)
			else: var want := (0.95 * absf(sin(b.t * 6.0)) if b.late > 0.5 and b.t < 1.05 else 0.0); b.pitch = lerpf(b.pitch, want, 1.0 - exp(-16.0 * dt))
		4:
			b.late -= dt
			if b.late <= 0.0: b.st = 2; b.t = randf_range(9.0, 15.0); b.v = Vector3(sin(b.a), 0, cos(b.a)) * 3.0 + Vector3(0, 4.2, 0); b.h = b.home.y + randf_range(12.0, 21.0); b.w = 1.0 if randf() < 0.5 else -1.0; b.r = randf_range(12.0, 19.0); fright = true
		2:
			b.fold = move_toward(b.fold, 0.0, dt * 6.0); b.flap = 1.0; b.pitch = lerpf(b.pitch, 0.0, dt * 4.0); var to: Vector3 = F.c - b.p; to.y = 0.0; var d := maxf(to.length(), 0.1); var tan := Vector3(to.z, 0, -to.x) / d * b.w; var want := tan * 8.5 + to / d * clampf((d - b.r) * 0.8, -6.0, 8.0); want.y = clampf((b.h - b.p.y) * 0.9, -2.0, 5.0); b.v = b.v.lerp(want, 1.0 - exp(-1.7 * dt)); b.p += b.v * dt; _aim(b, b.v, dt)
			if b.t <= 0.0:
				if me.distance_to(b.home) > 15.0 and Game.sky.night < 0.85: b.st = 3
				else: b.t = randf_range(3.0, 6.0); if me.distance_to(b.p) > 95.0: b.on = false
		3:
			var to := b.home + Vector3(0, clampf(b.p.distance_to(b.home) * 0.22, 0.0, 4.0), 0) - b.p; var d := b.p.distance_to(b.home); b.v = b.v.lerp(to.normalized() * clampf(d * 1.1, 0.9, 8.5), 1.0 - exp(-2.6 * dt)); b.p += b.v * dt; b.flap = 1.0 if d < 5.0 or b.v.y > -0.5 else 0.25; _aim(b, b.v, dt)
			if d < 0.35: b.st = 1; b.p = b.home; b.roll = 0.0; b.pitch = 0.0; b.t = randf() * 2.0; b.go = Vector3.INF
			elif me.distance_to(b.home) < 6.0: b.st = 2; b.t = 7.0
	if b.st == 1: b.fold = move_toward(b.fold, 1.0, dt * 4.0); b.flap = move_toward(b.flap, 0.0, dt * 5.0)
	_beat(b, dt); return fright
func _aim(b: Bird, v: Vector3, dt: float) -> void:
	var f := Vector2(v.x, v.z).length(); if f < 0.2: return
	var y := atan2(v.x, v.z); var turn := angle_difference(b.yaw, y); b.yaw = lerp_angle(b.yaw, y, 1.0 - exp(-8.0 * dt)); b.roll = lerpf(b.roll, clampf(-turn / maxf(dt, 0.004) * 0.22, -0.75, 0.75), 1.0 - exp(-3.0 * dt)); b.pitch = lerpf(b.pitch, clampf(-atan2(v.y, f) * 0.7, -0.7, 0.6), 1.0 - exp(-5.0 * dt))
func _beat(b: Bird, dt: float) -> void: b.ph = fmod(b.ph + dt * [17.0, 46.0, 26.0][b.kind] * (0.35 + 0.65 * b.flap), TAU * 64.0)
func _put(i: int, b: Bird) -> void:
	if not b.on: bm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ZERO), Vector3(0, -60, 0))); return
	var k := b.k * (smoothstep(1.8, 3.4, b.p.distance_to(Game.cam_pos())) if b.fold < 0.5 else 1.0)          # nothing flaps right in front of the lens
	bm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(b.pitch, b.yaw, b.roll)).scaled_local(Vector3.ONE * maxf(k, 0.001)), b.p + Vector3(0, 0.125 * b.k * b.fold, 0))); bm.set_instance_custom_data(i, Color(b.ph, b.flap, b.kind, b.fold))
# ------------------------------------------------------------------ paper and leaves
func _litter(dt: float) -> void:
	var w := Vector3(wind.x, 0, wind.y) * gust * 4.2; var n := int(NL * clampf(Game.fx.q if Game.fx else 1.0, 0.4, 1.0)); lm.visible_instance_count = n if Game.rooms == null or Game.rooms.here == null else 0
	for i in n:
		var b := bits[i]; var d2 := (b.p - me).length_squared(); b.t -= dt
		if not b.on or d2 > 2300.0:
			if (i + _n) % 6 == 0: _drop(b, not b.on)
			continue
		for f in fast:
			var q: Vector3 = b.p - f[0]; if q.y < 2.0 and q.x * q.x + q.z * q.z < 7.5: b.v = f[1] * randf_range(0.2, 0.42) + Vector3(randfn(0, 1.0), randf_range(1.2, 3.0), randfn(0, 1.0)); b.rest = false; b.s = Vector3(randfn(0, 6), randfn(0, 4), randfn(0, 6))
		if b.rest:
			if gust > b.thr and b.t <= 0.0: b.rest = false; b.v = w * randf_range(0.3, 0.7) + Vector3(0, randf_range(0.5, 1.7) * gust, 0); b.s = Vector3(randfn(0, 5), randfn(0, 3), randfn(0, 5)); b.t = randf_range(0.6, 3.0)
			else: continue
		else:
			b.v += (w * (1.0 if b.p.y > b.g + 0.1 else 0.55) - Vector3(b.v.x, 0, b.v.z)) * dt * 1.1; b.v.y = maxf(b.v.y - 3.0 * dt, -1.0 + 0.35 * sin(now * 3.1 + i)); b.v.x += sin(now * 2.3 + i * 1.7) * dt * 1.6; b.p += b.v * dt; b.e += b.s * dt
			if (i + _n) % 24 == 0: var y := _floor(b.p, 1.2).y; b.g = y if y < b.p.y + 0.5 else b.g
			if b.p.y <= b.g + 0.012:
				b.p.y = b.g + 0.012; b.v.y = absf(b.v.y) * 0.45 if gust > b.thr * 0.8 else 0.0
				if gust < b.thr * 0.8 or b.t <= 0.0: b.v *= exp(-5.0 * dt); b.e.x = lerp_angle(b.e.x, 0.0, 0.2); b.e.z = lerp_angle(b.e.z, 0.0, 0.2); b.s *= 0.9; if b.v.length_squared() < 0.02 and absf(angle_difference(b.e.x, 0.0)) < 0.05: b.rest = true; b.e.x = 0.0; b.e.z = 0.0; b.t = randf_range(1.0, 7.0)
		lm.set_instance_transform(i, Transform3D(Basis.from_euler(b.e).scaled_local(Vector3.ONE * b.k), b.p))
	_n += 1
## Puts a scrap on the pavement near by, or a leaf into the crown of a tree
func _drop(b: Bit, first: bool) -> void:
	var d := Nav.district(me); var leaf := randf() < ({"suburb": 0.92, "midtown": 0.45, "oldquay": 0.4, "beach": 0.2, "port": 0.12, "industrial": 0.2, "": 1.0, "villas": 0.9, "village": 0.7, "close": 0.8, "casino": 0.05, "wells": 0.1, "ranch": 0.1, "strip": 0.2}.get(d, 0.35) as float) and trees.size() > 0
	if leaf: var t := trees[randi() % trees.size()]; b.c = [4, 5, 6][(int(t.x) + randi() % 2) % 3]; b.k = randf_range(0.13, 0.20); b.p = t + Vector3(randfn(0, 1.5), randf_range(3.0, 5.2), randfn(0, 1.5)); b.v = Vector3.ZERO; b.rest = false; b.s = Vector3(randfn(0, 3), randfn(0, 2), randfn(0, 3)); b.g = Game.world.height(b.p.x, b.p.z)
	else:
		var W: PackedInt32Array = Game.nav.walks_in(me, 5.0 if first else 24.0, 44.0); if W.is_empty(): b.on = false; return
		var q: Vector3 = Game.nav.g.walk[W[randi() % W.size()]]; var h := _floor(q + Vector3(randfn(0, 1.4), 0, randfn(0, 1.4)), 2.5); if absf(h.y - q.y) > 0.5: b.on = false; return
		b.c = [0, 0, 1, 2, 2, 3, 3, 7][randi() % 8]; b.k = [0.50, 0.30, 0.22, 0.26, 0, 0, 0, 0.40][b.c]; b.p = h + Vector3(0, 0.012, 0); b.g = h.y; b.v = Vector3.ZERO; b.rest = true; b.e = Vector3(0, randf() * TAU, 0)
	b.on = true; b.t = randf() * 4.0; b.tint = randf_range(0.75, 1.0); var i := bits.find(b); lm.set_instance_custom_data(i, Color(b.c, [0.35, 0.3, 0.5, 0.6, 0.5, 0.45, 0.5, 0.9][b.c], b.tint, 0)); lm.set_instance_transform(i, Transform3D(Basis.from_euler(b.e).scaled_local(Vector3.ONE * b.k), b.p))
# ------------------------------------------------------------------ steam, moths, fireflies
func _steam(dt: float) -> void:
	_st -= dt; if _st > 0.0 or Game.fx == null: return
	_st = 0.17; var h: float = Game.sky.hour; if h > 9.5 and h < 18.0 and Game.sky.rain < 0.2: return
	var k := 0
	for p in holes:
		var d := p.distance_squared_to(eye); if d > 5600.0: continue
		k += 1; if k > 4: break
		Game.fx.emit(p + Vector3(randfn(0, 0.12), 0.05, randfn(0, 0.12)), Vector3(wind.x * gust * 0.5 + randfn(0, 0.1), randf_range(0.65, 1.0), wind.y * gust * 0.5 + randfn(0, 0.1)), randf_range(2.4, 3.6), 0.30, randf_range(1.5, 2.3), randi() % 3, Fx.SMOKE, Color(0.80, 0.82, 0.86, 0.13), 1.0, 0.25, 0.0, randfn(0, 0.5))
func _motes() -> void:
	var dark: float = smoothstep(0.55, 0.9, Game.sky.night); mm.visible_instance_count = NM if dark > 0.0 else 0; if dark <= 0.0: return
	var green := trees.size() > 3 and Nav.district(me) in ["suburb", "midtown", "", "villas", "village"]
	for i in NM:
		var s := float(i) * 1.37; var p := Vector3(0, -60, 0); var c := Color(0, 0, 0, 0); var z := 0.02
		if i < 18 and lamps.size() > i / 6: var L := lamps[i / 6]; p = L + Vector3(sin(now * (2.1 + s * 0.13) + s) * (0.25 + 0.05 * (i % 6)), -0.12 + 0.22 * sin(now * (3.3 + s * 0.1) + s * 2.0), cos(now * (2.6 + s * 0.09) + s * 1.7) * (0.25 + 0.06 * (i % 5))); c = Color(1.0, 0.85, 0.6, 0.55 * dark); z = 0.035
		elif i >= 18 and green and Game.sky.rain < 0.1: var t := trees[(i * 7) % trees.size()]; p = t + Vector3(sin(now * 0.31 + s * 3.0) * 3.0, 0.9 + 0.5 * sin(now * 0.7 + s), cos(now * 0.27 + s * 2.0) * 3.0); c = Color(0.65, 1.0, 0.18, 0.9 * dark * smoothstep(0.35, 0.8, sin(now * 1.6 + s * 5.0))); z = 0.07
		mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * z), p)); mm.set_instance_color(i, c)
# ------------------------------------------------------------------ boats and airliners
const LOOPS := [["sail", -136.0, 1250.0, 300.0, 130.0, 0.0], ["sail", 250.0, 1210.0, 260.0, 110.0, 2.1], ["sail", -520.0, 1120.0, 240.0, 120.0, 4.0], ["sail", -1330.0, 60.0, 110.0, 400.0, 1.0], ["sail", 760.0, 1290.0, 240.0, 120.0, 5.2], ["sail", 2900.0, 1010.0, 330.0, 130.0, 1.3], ["sail", 2380.0, 1180.0, 280.0, 130.0, 4.4], ["ferry", -500.0, 1330.0, 900.0, 90.0, 0.6]]
func _fleet() -> void:
	var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/sail.gdshader"); var M := {"sail": [_sailboat(Color("#e9e6dc")), _sailboat(Color("#1d3b52"))], "ferry": [_ferry()]}
	for i in LOOPS.size(): var L: Array = LOOPS[i]; var m := _node(M[L[0]][i % M[L[0]].size()], sm); boats.append([m, L, L[5]])
	plane = _node(_airliner(), sm); plane.visible = false; plane.set_instance_shader_parameter("i_blink", Vector4(1, 0.3, 0, 0))
func _node(m: Mesh, mat: Material) -> MeshInstance3D: var i := MeshInstance3D.new(); i.mesh = m; i.material_override = mat; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF; add_child(i); return i
func _afar(dt: float) -> void:
	for q in boats:
		var L: Array = q[1]; var m: MeshInstance3D = q[0]; var sail: bool = L[0] == "sail"; var v := (2.4 + 1.6 * gust) if sail else 5.5; var a: float = q[2]; var t := Vector2(-sin(a) * L[3], cos(a) * L[4]); q[2] = fmod(a + v * dt / maxf(t.length(), 20.0), TAU); var p := Vector3(L[1] + cos(a) * L[3], 0.0, L[2] + sin(a) * L[4]); m.visible = p.distance_to(eye) < 1500.0; if not m.visible: continue
		var f := t.normalized(); var side := f.x * wind.y - f.y * wind.x; var y := atan2(f.x, f.y)
		m.global_transform = Transform3D(Basis.from_euler(Vector3(0.022 * sin(now * 0.9 + L[5]), y, (side * 0.20 * gust if sail else 0.0) + 0.03 * sin(now * 0.7 + L[5] * 3.0))), p + Vector3(0, 0.10 * sin(now * 0.8 + L[5]) - 0.05, 0))
	plane_t -= dt
	if plane.visible:
		plane.global_position += plane_v * dt
		if plane.global_position.distance_to(eye) > 2900.0 and plane_t < 0.0: plane.visible = false; plane_t = randf_range(120.0, 300.0)
	elif plane_t <= 0.0: var a := randf() * TAU; plane_v = Vector3(sin(a), 0.02, cos(a)) * 105.0; var side := Vector3(cos(a), 0, -sin(a)) * randfn(0, 420.0); plane.global_transform = Transform3D(Basis(Vector3.UP, a), Vector3(eye.x, 430.0, eye.z) + side - plane_v.normalized() * 2500.0); plane.visible = true; plane_t = 20.0
# ------------------------------------------------------------------ models
class Shape:
	var P := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var U := PackedVector2Array(); var I := PackedInt32Array()
	## the normal always points away from mid; the usual mid lies far below, so decks and wings face up and walls face outwards
	func face(a: Array, c: Color, uv := [], mid := Vector3(0, -60, 0)) -> void:
		var n: Vector3 = (a[2] - a[0]).cross(a[1] - a[0]).normalized(); var o := P.size(); var m := Vector3.ZERO
		for v: Vector3 in a: m += v / a.size()
		if n.dot(m - mid) < 0.0: n = -n
		for i in a.size(): P.append(a[i]); N.append(n); C.append(c); U.append(uv[i] if uv.size() else Vector2.ZERO)
		for i in range(1, a.size() - 1): I.append_array([o, o + i, o + i + 1])
	func box(lo: Vector3, hi: Vector3, c: Color) -> void:
		var v := func(x: int, y: int, z: int) -> Vector3: return Vector3(hi.x if x else lo.x, hi.y if y else lo.y, hi.z if z else lo.z)
		for f in [[[0,1,0],[0,1,1],[1,1,1],[1,1,0]], [[0,0,1],[1,0,1],[1,1,1],[0,1,1]], [[1,0,0],[0,0,0],[0,1,0],[1,1,0]], [[1,0,1],[1,0,0],[1,1,0],[1,1,1]], [[0,0,0],[0,0,1],[0,1,1],[0,1,0]]]: face(f.map(func(q): return v.call(q[0], q[1], q[2])), c, [], (lo + hi) * 0.5)
	## skin over rings of equal size; smooth normals
	func loft(R: Array, c: Callable, uv := Callable()) -> void:
		var n: int = R[0].size(); var o := P.size()
		for i in R.size():
			for j in n: var p: Vector3 = R[i][j]; var a: Vector3 = R[mini(i + 1, R.size() - 1)][j] - R[maxi(i - 1, 0)][j]; var b: Vector3 = R[i][(j + 1) % n] - R[i][(j + n - 1) % n]; var nn := b.cross(a).normalized(); P.append(p); N.append(nn); C.append(c.call(i, j)); U.append(uv.call(i, j) if uv.is_valid() else Vector2.ZERO)
		for i in R.size() - 1:
			for j in n: var a := o + i * n + j; var b := o + i * n + (j + 1) % n; I.append_array([a, b, a + n, b, b + n, a + n])
	func mesh() -> ArrayMesh: var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func _sheet() -> ArrayMesh:
	var s := Shape.new()
	for i in 3: for j in 2: var x0 := i / 3.0; var x1 := (i + 1) / 3.0; var y0 := j / 2.0; var y1 := (j + 1) / 2.0; var U := [Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)]; s.face(U.map(func(u): return Vector3(u.x - 0.5, 0, u.y - 0.5)), Color.WHITE, U)
	return s.mesh()
func _bird_mesh() -> ArrayMesh:
	var s := Shape.new()
	var ring := func(z: float, rx: float, ry: float, y: float) -> Array: return range(8).map(func(j): var a: float = j * TAU / 8.0; return Vector3(cos(a) * rx, y + sin(a) * ry, z))
	var L := [[-0.25, 0.010, 0.006, 0.006], [-0.17, 0.036, 0.026, 0.002], [-0.06, 0.056, 0.050, -0.004], [0.04, 0.060, 0.058, -0.006], [0.11, 0.045, 0.045, 0.006], [0.150, 0.031, 0.034, 0.022], [0.185, 0.030, 0.033, 0.034], [0.212, 0.022, 0.024, 0.034], [0.230, 0.008, 0.009, 0.030]]; var part := [0, 0, 0, 0, 5, 5, 7, 7, 7]
	s.loft(L.map(func(q): return ring.call(q[0], q[1], q[2], q[3])), func(i, _j): return Color(part[i] / 8.0, 0, 0), func(i, _j): return Vector2(0, clampf((i - 4) * 0.5, 0, 1)))
	for x in [-1.0, 1.0]: s.face([Vector3(0.008 * x, 0.034, 0.224), Vector3(0, 0.024, 0.272), Vector3(0, 0.022, 0.224)], Color(3 / 8.0, 0, 0)); s.face([Vector3(0.008 * x, 0.034, 0.224), Vector3(0, 0.037, 0.226), Vector3(0, 0.024, 0.272)], Color(3 / 8.0, 0, 0))
	s.face([Vector3(-0.022, 0.006, -0.20), Vector3(0.022, 0.006, -0.20), Vector3(0.062, 0.002, -0.35), Vector3(0, 0.002, -0.365), Vector3(-0.062, 0.002, -0.35)], Color(4 / 8.0, 0, 0), [Vector2(0, 0), Vector2(0, 0), Vector2(0, 1), Vector2(0, 1), Vector2(0, 1)])
	var W := [[0.04, 0.095, -0.085, 1], [0.16, 0.125, -0.075, 1], [0.28, 0.140, -0.050, 1], [0.28, 0.140, -0.050, 2], [0.42, 0.105, -0.045, 2], [0.54, 0.045, -0.050, 2], [0.62, -0.025, -0.060, 2]]
	for x in [-1.0, 1.0]:
		for i in W.size() - 1:
			if W[i][3] != W[i + 1][3]: continue
			var a: Array = W[i]; var b: Array = W[i + 1]; var am: float = lerpf(a[1], a[2], 0.38); var bm_: float = lerpf(b[1], b[2], 0.38); var u0: float = (a[0] - 0.04) / 0.58; var u1: float = (b[0] - 0.04) / 0.58; var c := Color(a[3] / 8.0, 0, 0); s.face([Vector3(a[0] * x, 0, a[1]), Vector3(b[0] * x, 0, b[1]), Vector3(b[0] * x, 0.012, bm_), Vector3(a[0] * x, 0.012, am)], c, [Vector2(u0, 0), Vector2(u1, 0), Vector2(u1, 0.38), Vector2(u0, 0.38)]); s.face([Vector3(a[0] * x, 0.012, am), Vector3(b[0] * x, 0.012, bm_), Vector3(b[0] * x, 0, b[2]), Vector3(a[0] * x, 0, a[2])], c, [Vector2(u0, 0.38), Vector2(u1, 0.38), Vector2(u1, 1), Vector2(u0, 1)])
		for q in [Vector3(1, 0, 0), Vector3(0, 0, 1)]: s.face([Vector3(0.022 * x, -0.05, 0) - q * 0.005, Vector3(0.022 * x, -0.05, 0) + q * 0.005, Vector3(0.022 * x, -0.123, 0.006) + q * 0.004, Vector3(0.022 * x, -0.123, 0.006) - q * 0.004], Color(6 / 8.0, 0, 0))
		s.face([Vector3(0.022 * x - 0.016, -0.123, 0.032), Vector3(0.022 * x + 0.016, -0.123, 0.032), Vector3(0.022 * x, -0.122, -0.012)], Color(6 / 8.0, 0, 0))
	return s.mesh()
func _hull(s: Shape, T: Array, col: Color, red: Color) -> void:      # stations [z, half beam at the deck, half beam at the waterline, deck height, draught]
	s.loft(T.map(func(q): return [Vector3(-q[1], q[3], q[0]), Vector3(-lerpf(q[1], q[2], 0.45), q[3] * 0.45, q[0]), Vector3(-q[2], 0.0, q[0] * 0.985), Vector3(0, -q[4], q[0] * 0.94), Vector3(q[2], 0.0, q[0] * 0.985), Vector3(lerpf(q[1], q[2], 0.45), q[3] * 0.45, q[0]), Vector3(q[1], q[3], q[0])]), func(_i, j): return red if j == 3 else col)
func _sailboat(col: Color) -> ArrayMesh:
	var s := Shape.new(); _hull(s, [[-4.6, 1.05, 0.75, 0.95, 0.15], [-2.5, 1.45, 1.20, 0.90, 0.5], [0.0, 1.55, 1.30, 0.92, 0.6], [2.6, 1.05, 0.75, 1.05, 0.45], [4.9, 0.04, 0.02, 1.25, 0.05]], col, Color("#5b1f1a"))
	s.face([Vector3(-1.05, 0.94, -4.6), Vector3(-1.45, 0.90, -2.5), Vector3(-1.55, 0.92, 0), Vector3(-1.05, 1.04, 2.6), Vector3(0, 1.24, 4.85), Vector3(1.05, 1.04, 2.6), Vector3(1.55, 0.92, 0), Vector3(1.45, 0.90, -2.5), Vector3(1.05, 0.94, -4.6)], Color("#a77a4a")); s.box(Vector3(-0.75, 0.9, -1.2), Vector3(0.75, 1.5, 1.7), Color("#e6e2d6")); s.box(Vector3(-0.77, 1.12, -0.9), Vector3(0.77, 1.36, 1.3), Color("#26343a"))
	s.box(Vector3(-0.07, 0.9, 1.0), Vector3(0.07, 12.4, 1.14), Color("#c8ccca")); s.box(Vector3(-0.05, 2.1, -3.6), Vector3(0.05, 2.2, 1.0), Color("#c8ccca")); var w := Color("#f1ede0")
	for i in 5: # main sail with a belly, jib in front
		var a := i / 5.0; var b := (i + 1) / 5.0
		var L := func(t: float, k: float) -> Vector3: var top := lerpf(2.25, 12.2, t); return Vector3(0.55 * sin(k * PI) * (1.0 - t * 0.6) * 0.7, top, lerpf(0.95, lerpf(-3.55, 0.7, pow(t, 1.15)), k))
		var J := func(t: float, k: float) -> Vector3: return Vector3(0.6 * sin(k * PI) * (1.0 - t) * 0.7, lerpf(1.35, 10.6, t), lerpf(lerpf(4.7, 1.25, t), lerpf(1.6, 1.2, t), k))
		for k in 3: s.face([L.call(a, k / 3.0), L.call(a, (k + 1) / 3.0), L.call(b, (k + 1) / 3.0), L.call(b, k / 3.0)], w); s.face([J.call(a, k / 3.0), J.call(a, (k + 1) / 3.0), J.call(b, (k + 1) / 3.0), J.call(b, k / 3.0)], w * 0.97)
	s.box(Vector3(-0.09, 12.4, 0.98), Vector3(0.09, 12.6, 1.16), Color(1, 0.95, 0.8, 1.0)); return _dull(s, Color(1, 0.95, 0.8))
## Colours are square-rooted for the shader and only the lamp colours keep alpha 1
func _dull(s: Shape, lamp: Color) -> ArrayMesh:
	for i in s.C.size(): var c := s.C[i]; var on := absf(c.r - lamp.r) + absf(c.g - lamp.g) + absf(c.b - lamp.b) < 0.02; var l := c.srgb_to_linear(); s.C[i] = Color(sqrt(l.r), sqrt(l.g), sqrt(l.b), 1.0 if on else 0.0)
	return s.mesh()
func _ferry() -> ArrayMesh:
	var s := Shape.new(); var lamp := Color(1, 0.86, 0.6); _hull(s, [[-23.0, 4.6, 4.0, 3.0, 1.2], [-14.0, 5.2, 4.9, 3.0, 1.8], [8.0, 5.2, 4.8, 3.0, 1.8], [17.0, 3.9, 3.0, 3.4, 1.6], [24.5, 0.15, 0.08, 4.4, 0.2]], Color("#1f5a63"), Color("#6b2019"))
	s.face([Vector3(-4.6, 3, -23), Vector3(-5.2, 3, -14), Vector3(-5.2, 3, 8), Vector3(-3.9, 3.4, 17), Vector3(0, 4.35, 24.2), Vector3(3.9, 3.4, 17), Vector3(5.2, 3, 8), Vector3(5.2, 3, -14), Vector3(4.6, 3, -23)], Color("#8a8f8c")); var cream := Color("#ece6d4")
	s.box(Vector3(-4.7, 3.0, -20), Vector3(4.7, 5.8, 11), cream); s.box(Vector3(-4.9, 5.8, -21), Vector3(4.9, 6.0, 12.5), Color("#c9c3b2")); s.box(Vector3(-3.8, 6.0, -14), Vector3(3.8, 8.6, 8.5), cream); s.box(Vector3(-4.1, 8.6, -15), Vector3(4.1, 8.8, 9.6), Color("#c9c3b2")); s.box(Vector3(-2.8, 8.8, 2.5), Vector3(2.8, 11.0, 7.2), cream); s.box(Vector3(-3.0, 11.0, 2.2), Vector3(3.0, 11.2, 7.6), Color("#c9c3b2"))
	for x in [-1.0, 1.0]:
		for i in 13: var z := -18.4 + i * 2.2; s.face([Vector3(4.73 * x, 4.0, z), Vector3(4.73 * x, 4.0, z + 1.3), Vector3(4.73 * x, 5.1, z + 1.3), Vector3(4.73 * x, 5.1, z)], lamp)
		for i in 9: var z := -12.6 + i * 2.2; s.face([Vector3(3.83 * x, 6.9, z), Vector3(3.83 * x, 6.9, z + 1.4), Vector3(3.83 * x, 8.0, z + 1.4), Vector3(3.83 * x, 8.0, z)], lamp)
		s.box(Vector3(4.2 * x - 0.8, 8.9, -11), Vector3(4.2 * x + 0.8, 10.2, -5.5), Color("#c4561f"))
	s.face([Vector3(-2.6, 9.7, 7.23), Vector3(2.6, 9.7, 7.23), Vector3(2.6, 10.6, 7.23), Vector3(-2.6, 10.6, 7.23)], Color("#1c2a30")); s.box(Vector3(-1.1, 8.8, -4.5), Vector3(1.1, 13.4, -1.6), Color("#b0462a")); s.box(Vector3(-1.14, 12.3, -4.56), Vector3(1.14, 13.1, -1.54), Color("#22282a")); s.box(Vector3(-0.08, 11.2, 4.6), Vector3(0.08, 15.2, 4.76), Color("#dcd8cc")); s.box(Vector3(-0.15, 15.2, 4.5), Vector3(0.15, 15.5, 4.85), lamp); return _dull(s, lamp)
func _airliner() -> ArrayMesh:
	var s := Shape.new(); var lamp := Color(1, 1, 0.98)
	var ring := func(z: float, r: float, y: float) -> Array: return range(10).map(func(j): var a: float = j * TAU / 10.0; return Vector3(cos(a) * r, y + sin(a) * r, z))
	var w := Color("#e4e6e8")
	s.loft([ring.call(-19.0, 0.3, 1.1), ring.call(-13.0, 1.3, 0.5), ring.call(-7.0, 1.95, 0.0), ring.call(11.0, 1.95, 0.0), ring.call(16.0, 1.5, -0.2), ring.call(18.5, 0.5, -0.5)], func(i, j): return Color("#1f5a63") if i < 2 else (w if j in range(0, 6) else Color("#c2c7ca")))
	for x in [-1.0, 1.0]: s.face([Vector3(1.6 * x, -0.9, 5.5), Vector3(17.0 * x, 0.5, -4.2), Vector3(17.0 * x, 0.5, -5.8), Vector3(5.5 * x, -0.6, -1.4), Vector3(1.6 * x, -0.9, -1.8)], Color("#b9bfc3")); s.face([Vector3(0.6 * x, 1.0, -14.2), Vector3(6.2 * x, 1.4, -18.0), Vector3(6.2 * x, 1.4, -19.0), Vector3(0.6 * x, 1.0, -18.0)], Color("#b9bfc3")); s.box(Vector3(5.6 * x - 1.0, -2.6, 1.0), Vector3(5.6 * x + 1.0, -0.8, 5.2), Color("#d9dcde")); s.box(Vector3(17.0 * x - 0.3, 0.35, -5.6), Vector3(17.0 * x + 0.3, 0.75, -4.6), lamp)
	s.face([Vector3(0, 1.7, -12.5), Vector3(0, 7.4, -18.2), Vector3(0, 7.4, -20.2), Vector3(0, 1.4, -18.6)], Color("#1f5a63")); s.box(Vector3(-0.3, -2.3, 0.5), Vector3(0.3, -1.9, 1.2), lamp); return _dull(s, lamp)
