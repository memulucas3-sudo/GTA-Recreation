class_name Vehicle extends RigidBody3D
## Any car, truck, bus or motorbike. Forward is +Z and the driver sits on +X.
## OFF = pooled, ROAD = moved along lanes by Traffic (cheap), PHYS = simulated: ray suspension, tyre slip, damage.
signal crashed(v: Vehicle, dv: float, at: Vector3, other: Object)
signal wrecked(v: Vehicle)
enum {OFF, ROAD, PHYS}
## a: launch acceleration, vp: speed where power becomes the limit, top: m/s, mu: grip, pk: slip angle where the tyres hold best, br: braking, cg: centre of gravity height, hz: suspension frequency, dr: driven axle, hp: strength
const TUNE := {
	"car": {a = 4.6, vp = 13.0, top = 47.0, mu = 0.90, br = 9.0, cg = 0.52, hz = 1.18, dr = "f", hp = 1000.0, st = 34.0, pk = 0.14},
	"taxi": {a = 4.6, vp = 13.0, top = 48.0, mu = 0.90, br = 9.0, cg = 0.52, hz = 1.12, dr = "f", hp = 1100.0, st = 35.0, pk = 0.145},
	"police": {a = 6.2, vp = 16.0, top = 59.0, mu = 1.02, br = 10.6, cg = 0.48, hz = 1.36, dr = "r", hp = 1300.0, st = 35.0, pk = 0.125},
	"sport": {a = 6.8, vp = 17.0, top = 66.0, mu = 1.08, br = 11.2, cg = 0.40, hz = 1.55, dr = "r", hp = 950.0, st = 34.0, pk = 0.115},
	"super": {a = 9.0, vp = 20.0, top = 79.0, mu = 1.24, br = 12.8, cg = 0.34, hz = 1.8, dr = "a", hp = 900.0, st = 33.0, pk = 0.10},
	"muscle": {a = 8.6, vp = 14.0, top = 61.0, mu = 0.92, br = 8.8, cg = 0.52, hz = 1.16, dr = "r", hp = 1150.0, st = 36.0, pk = 0.15},
	"suv": {a = 4.4, vp = 13.0, top = 49.0, mu = 0.87, br = 8.6, cg = 0.70, hz = 1.2, dr = "a", hp = 1300.0, st = 34.0, pk = 0.15},
	"truck": {a = 4.3, vp = 12.0, top = 46.0, mu = 0.86, br = 8.4, cg = 0.66, hz = 1.28, dr = "a", hp = 1350.0, st = 34.0, pk = 0.15},
	"tow": {a = 4.0, vp = 11.0, top = 42.0, mu = 0.86, br = 8.2, cg = 0.68, hz = 1.28, dr = "r", hp = 1600.0, st = 36.0, pk = 0.15},
	"van": {a = 3.5, vp = 11.0, top = 41.0, mu = 0.83, br = 8.0, cg = 0.74, hz = 1.22, dr = "f", hp = 1250.0, st = 36.0, pk = 0.155},
	"ambulance": {a = 4.6, vp = 13.0, top = 48.0, mu = 0.88, br = 8.8, cg = 0.72, hz = 1.28, dr = "r", hp = 1500.0, st = 36.0, pk = 0.15},
	"bus": {a = 2.3, vp = 9.0, top = 30.0, mu = 0.80, br = 6.8, cg = 0.92, hz = 1.1, dr = "r", hp = 2600.0, st = 42.0, pk = 0.15},
	"bigtruck": {a = 2.6, vp = 9.0, top = 33.0, mu = 0.80, br = 7.0, cg = 0.95, hz = 1.15, dr = "r", hp = 2200.0, st = 40.0, pk = 0.15},
	"bike": {a = 7.8, vp = 18.0, top = 61.0, mu = 0.95, br = 9.5, cg = 0.42, hz = 1.9, dr = "r", hp = 500.0, st = 32.0}}
const ONLY := {"pipkin": {a = 4.0, top = 42.0, st = 37.0}, "courier": {a = 3.8}}
const LABEL := {"corvane": "Corvane", "taxi": "Corvane Cab", "police": "Corvane Interceptor", "pipkin": "Pipkin", "vantro": "Vantro GT", "serrano": "Serrano", "highmoor": "Highmoor", "drover": "Drover", "towline": "Calloway Tow", "haulette": "Haulette", "courier": "Pilot Courier", "ambulance": "Maren Medical", "brawler": "Brawler", "bus": "Maren Transit", "hauler": "Fathom Hauler", "pell": "Pell Hauler", "kestrel": "Kestrel"}
const PRICE := {"corvane": 14500, "taxi": 12000, "police": 21000, "pipkin": 8200, "vantro": 46000, "serrano": 118000, "highmoor": 27500, "drover": 19800, "towline": 24000, "haulette": 15500, "courier": 15000, "ambulance": 26000, "brawler": 33500, "bus": 38000, "hauler": 31000, "pell": 31000, "kestrel": 11800}
const PAINTS := ["#8c1c13", "#1d3a5f", "#20242a", "#c9c7c0", "#7b7f82", "#3d4a3a", "#5b2333", "#a8741a", "#d9d4c5", "#26485a", "#4b4f54", "#6b1f1f", "#2f5d50", "#b5b8ba", "#101214", "#70543a"]
static var _kinds := {}; static var _hulls := {}; static var live: Array[Vehicle] = []; static var cam_pos := Vector3.ZERO; static var world: CityWorld; static var night := 0.0
var id := ""; var K: CarKind; var M := {}; var T := {}; var kind := ""; var mode := OFF
var vis: Node3D; var mi: MeshInstance3D; var sh: MeshInstance3D; static var lod_k := 1.0; var cs: Array[CollisionShape3D] = []; var lod := -1; var cam_d := 0.0
var thr := 0.0; var brk := 0.0; var st := 0.0; var hb := false               # inputs: throttle -1..1, brake, steer (+ = left), handbrake
var steer := 0.0; var speed := 0.0; var rpm := 0.0; var gear := 1; var load_ := 0.0; var on_ground := 0; var slip := 0.0; var air := 0.0; var lean := 0.0
var mount: Array[Vector3] = []; var share := [0.25, 0.25, 0.25, 0.25]; var comp := [0.0, 0.0, 0.0, 0.0]; var spin := [0.0, 0.0]; var slide := [0.0, 0.0, 0.0, 0.0]; var hitp: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]; var hitn: Array[Vector3] = [Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP]; var tyre := [1.0, 1.0, 1.0, 1.0]
var door := [0.0, 0.0, 0.0, 0.0]; var door_to := [0.0, 0.0, 0.0, 0.0]; var loose_door := [false, false, false, false]; var lid := [0.0, 0.0, 0.0, 0.0]; var lid_v := [0.0, 0.0]; var lid_to := [0.0, 0.0]; var loose_lid := [false, false]; var gone := 0; var glass := 0; var dents: Array[Vector4] = []; var hurt := [0.0, 0.0, 0.0, 0.0]
var hp := 1000.0; var hp0 := 1000.0; var fire := 0.0; var burnt := 0.0; var dead := false; var dirt := 0.15; var paint := Color.WHITE; var paint2 := Color.WHITE
var driver: Object; var riders := {}; var brain: Object; var owner_tag := ""; var locked := false; var engine := false; var lights := false; var blink := 0; var siren := false; var horn := 0.0; var alarm := 0.0; var still := 0.0; var last_hit := -99.0; var last_by: Object; var age := 0.0; var _last_v := Vector3.ZERO; var _acc := Vector3.ZERO; var _touch := 0.0; var _dirty := true; var _ray := PhysicsRayQueryParameters3D.new(); var wet := 1.0; var spot_i := -1; var tuned := {}; var _bits := -1; var _pitch := 0.0; var boost := 0.0

static func kind_res(n: String) -> CarKind:
	if not _kinds.has(n): _kinds[n] = load("res://art/cars/%s.res" % n)
	return _kinds[n]
static func hull_of(n: String) -> Array:
	if not _hulls.has(n):
		var a := []
		for k in ["hull", "hull2"]:
			var pts := PackedVector3Array()
			for p in kind_res(n).meta.get(k, []): pts.append(Vector3(p[0], p[1], p[2]))
			if pts.size() > 3 and pts[0].y < 8.0: var c := ConvexPolygonShape3D.new(); c.points = pts; a.append(c)
		var m: Dictionary = kind_res(n).meta
		if m.has("L2"): var b := BoxShape3D.new(); b.size = Vector3(m.W * 2.0 + 0.06, float(m.H2) - 1.0, float(m.L2[0]) - float(m.L2[1])); b.margin = 0.03; a.append([b, Vector3(0, 1.0 + b.size.y * 0.5, (float(m.L2[0]) + float(m.L2[1])) * 0.5)])
		_hulls[n] = a
	return _hulls[n]
func _init() -> void:
	collision_layer = 0; collision_mask = 0; freeze = true; contact_monitor = true; max_contacts_reported = 6; can_sleep = true; continuous_cd = false; linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; linear_damp = 0.0; angular_damp = 0.5; center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	var pm := PhysicsMaterial.new(); pm.friction = 0.28; pm.bounce = 0.08; physics_material_override = pm; vis = Node3D.new(); add_child(vis); mi = MeshInstance3D.new(); mi.layers = 1 | 8; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; vis.add_child(mi); sh = MeshInstance3D.new(); sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; vis.add_child(sh); _ray.collision_mask = 1 | 16; _ray.hit_from_inside = false
	for i in 3: var c := CollisionShape3D.new(); c.disabled = true; cs.append(c); add_child(c)
	sleeping_state_changed.connect(func(): if mode == PHYS and not sleeping: still = 0.0; set_physics_process(true))
func setup(n: String, xf: Transform3D, m := PHYS, col = null, col2 = null) -> Vehicle:
	id = n; K = kind_res(n); M = K.meta; kind = M.kind; T = TUNE[kind].duplicate(); T.merge(ONLY.get(n, {}), true); mass = M.mass; hp0 = T.hp; hp = hp0; mount.clear(); tuned = {}
	for w in M.wheels: mount.append(Vector3(w[0], w[1], w[2]))
	var zf := mount[0].z; var zr := mount[2].z; var zc := lerpf(zr, zf, 0.53 if T.dr == "f" else (0.44 if kind == "super" else 0.49)); var f := (zc - zr) / (zf - zr); share = [f * 0.5, f * 0.5, (1 - f) * 0.5, (1 - f) * 0.5]; center_of_mass = Vector3(0, T.cg, zc)
	var L := float(M.L[0]) - float(M.get("L2", M.L)[1]); var W := float(M.W) * 2.0; var H: float = 1.3 * float(T.cg) / 0.46; inertia = Vector3(H * H + L * L, (W * W + L * L) * 0.86, (W * W + H * H) * 1.25) * mass / 12.0; if kind == "bike": inertia = Vector3(48, 40, 24)
	var hs := hull_of(n)
	for i in 3:
		var on := i < hs.size(); cs[i].disabled = not on
		if on: cs[i].shape = hs[i] if hs[i] is Shape3D else hs[i][0]; cs[i].position = Vector3.ZERO if hs[i] is Shape3D else hs[i][1]
	paint = Color(col) if col != null else Color("#cf9a2e") if n == "taxi" else Color(M.paint if M.has("paint") else PAINTS[randi() % PAINTS.size()]); paint2 = Color(col2) if col2 != null else Color(M.get("paint2", "#c9c7c0")); reset_damage(); thr = 0; brk = 0; st = 0; hb = false; steer = 0; speed = 0; driver = null; brain = null; owner_tag = ""; locked = false; engine = m == ROAD; blink = 0; siren = false; lights = false; spot_i = -1; age = 0.0; boost = 0.0; riders.clear(); comp = [0.0, 0.0, 0.0, 0.0]; gear = 1; rpm = 0.0; _bits = -1; lod = -1; vis.transform = Transform3D(); lean = 0.0; _last_v = Vector3.ZERO; last_by = null
	mi.set_instance_shader_parameter("i_paint", paint); mi.set_instance_shader_parameter("i_paint2", paint2); mi.set_instance_shader_parameter("i_susp", Vector4.ZERO); global_transform = xf; reset_physics_interpolation(); visible = true; process_mode = Node.PROCESS_MODE_INHERIT; if not live.has(self): live.append(self)
	set_mode_(m); return self
func set_mode_(m: int, vel := Vector3.ZERO) -> void:
	mode = m; collision_layer = 2 if m != OFF else 0; collision_mask = (1 | 2 | 8 | 16) if m == PHYS else 0
	if m == ROAD: freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC; freeze = true; set_physics_process(false)
	elif m == PHYS: freeze = false; linear_velocity = vel; angular_velocity = Vector3.ZERO; _last_v = vel; sleeping = false; set_physics_process(true); still = 0.0
	else: freeze = true; visible = false; process_mode = Node.PROCESS_MODE_DISABLED; live.erase(self); position = Vector3(0, -500, 0)
func park() -> void: engine = false; hb = true; thr = 0.0; still = 0.3; linear_velocity = Vector3.ZERO; angular_velocity = Vector3.ZERO; set_physics_process(true)      # settles on its springs, then falls asleep by itself
func reset_damage() -> void:
	hp = hp0; fire = 0; burnt = 0; dead = false; gone = 0; glass = 0; alarm = 0.0; dents.clear(); hurt = [0.0, 0.0, 0.0, 0.0]; door = [0.0, 0.0, 0.0, 0.0]; door_to = [0.0, 0.0, 0.0, 0.0]; lid_to = [0.0, 0.0]; loose_door = [false, false, false, false]; lid = [0.0, 0.0, 0.0, 0.0]; loose_lid = [false, false]; tyre = [1.0, 1.0, 1.0, 1.0]; _dirty = true
	for i in 6: mi.set_instance_shader_parameter("i_d%d" % i, Vector4.ZERO)
func label() -> String: return LABEL.get(id, id.capitalize())
func seat(i := 0) -> Vector3: var s: Array = M.seat; var x: float = s[0]; var z := -float(s[2]); return Vector3(x if i % 2 == 0 else -x, s[1], z - (0.86 if i > 1 else 0.0)) if kind != "bike" else Vector3(0, s[1] + (0.06 if i else 0.0), z - 0.34 * i)
## Ground point beside a door, facing the car
func door_spot(i := 0) -> Vector3: var d: Array = M.doors[0]; var sx := 1.0 if i % 2 == 0 else -1.0; return global_transform * Vector3(sx * (float(d[0]) + 0.42), 0.1, seat(i).z + (0.10 if kind != "bike" else 0.0))
func half() -> Vector2: return Vector2(M.W, (float(M.L[0]) - float(M.get("L2", M.L)[1])) * 0.5)
func mid_z() -> float: return (float(M.L[0]) + float(M.get("L2", M.L)[1])) * 0.5
# ------------------------------------------------------------------ driving
## Grip over slip angle: builds up with the angle, peaks at `p` (radians) and then lets go little by little
static func _bite(a: float, p: float) -> float: return sin(1.52 * atan(1.67 * a / p))
var held := false; var going := Vector3.ZERO; var dazed := 0.0; var shift_t := 0.0; var soft := [0.0, 0.0, 0.0, 0.0]; var spun := 0.0
func _physics_process(dt: float) -> void:
	if mode != PHYS: return
	var manned := driver != null or brain != null; if can_sleep == manned: can_sleep = not manned          # the engine puts whatever stands still for half a second to sleep: not with somebody at the wheel
	if sleeping:
		if not manned: set_physics_process(false); return
		sleeping = false
	if on_ground == 0 and linear_velocity.length_squared() < 4.0 and Engine.get_physics_frames() % 20 == 0:      # squeezed through the road by something: back up
		var up_ := Game.ray(global_position + Vector3(0, 2.6, 0), global_position, 1)
		if up_.size() and up_.normal.y > 0.7 and up_.position.y > global_position.y + 0.3: global_position.y = up_.position.y + 0.25; linear_velocity = Vector3.ZERO; reset_physics_interpolation()
	if world and not world.has_ground(global_position + linear_velocity * 0.3):          # streets are only solid near the player: beyond that a car runs on rails, or waits
		if not held: held = true; freeze = true; going = linear_velocity
		if brain and brain.has_method("glide"): brain.glide(self, dt)
		return
	if held: held = false; freeze = false; linear_velocity = going; angular_velocity = Vector3.ZERO; _last_v = going; age = 0.0; reset_physics_interpolation()
	if brain and brain.has_method("drive"): brain.drive(self, dt)
	var b := global_basis; var up := b.y; var fwd := b.z; var v := linear_velocity; var com := global_transform * center_of_mass; var g := 13.5; var om := TAU * float(T.hz); var w2 := om * om; var space := get_world_3d().direct_space_state
	speed = v.dot(fwd); var av := absf(speed); var bike := kind == "bike"; var mine := driver is Player; dazed = maxf(dazed - dt, 0.0); shift_t = maxf(shift_t - dt, 0.0)
	_acc = _acc.lerp((v - _last_v) / dt, 0.25); _last_v = v
	var mu0: float = float(T.mu) * (1.0 + float(tuned.get("tyres", 0)) * 0.06) * (lerpf(1.0, 0.80, clampf(wet, 0, 1)) if world and world.sky and world.sky.wet > 0.2 else 1.0) * lerpf(1.0, 0.5, clampf(dazed * 2.0, 0.0, 1.0)); var pk: float = T.get("pk", 0.135); var span := mount[0].z - mount[2].z
	# steering: the wheels turn as far as the tyres can use at this speed, take a moment to get there, and are led into a slide by themselves
	var most := minf(deg_to_rad(float(T.st)), atan(span * float(T.mu) * g * 0.94 / maxf(av * av, 1.0)) + (0.045 + (0.13 if hb else 0.0) if not bike else 0.004)); var beta := clampf(atan2(v.dot(b.x), maxf(av, 1.0)), -0.9, 0.9) * signf(speed); var want := st * absf(st) ** 0.25 * most
	if av > 5.0 and on_ground > 1 and not bike: want = clampf(want + beta * lerpf(0.30, 0.85, smoothstep(0.10, 0.42, absf(beta))), -0.66, 0.66)
	most_ = most; steer = move_toward(steer, want, dt * (most + absf(beta) * 0.8) / lerpf(0.17, 0.30, clampf(av / 40.0, 0.0, 1.0)) * (1.6 if signf(want - steer) == -signf(steer) else 1.0))
	var gas := thr if engine and not dead else 0.0; var stop := brk
	if gas < 0.0 and speed > 1.2: stop = maxf(stop, -gas); gas = 0.0
	elif gas > 0.0 and speed < -1.2: stop = maxf(stop, gas); gas = 0.0
	var tune_: float = float(tuned.get("engine", 0)); var top: float = float(T.top) * (1.0 + tune_ * 0.05) + boost * 12.0; var a0: float = float(T.a) * (1.0 + tune_ * 0.12 + boost * 0.8); var acc := minf(a0, a0 * float(T.vp) / maxf(av, 0.5)) * gas * clampf(hp / hp0 * 1.6, 0.45, 1.0) * (0.15 if shift_t > 0.0 else 1.0)
	if gas < 0.0: acc = 0.0 if speed < -11.0 else a0 * 0.62 * gas
	var drag := a0 * float(T.vp) / pow(top, 3.0); _gears(dt, av, gas, top); on_ground = 0; slip = 0.0; spun = 0.0; var hold := absf(gas) < 0.04 and av < 1.4; var look_ := Engine.get_physics_frames() % 6 == 0 and Game.audio != null and cam_d < 90.0
	for i in 4:
		var m := mount[i]; var R := m.y; var front := i < 2; var ms: float = mass * share[i]; var last: float = comp[i]; var hp_ := Vector3.ZERO; var n := Vector3.UP; var c := -9.0
		for j in ([0, 1, -1] if mine and not bike else [0]):                       # the tyre is round: it feels the kerb before its middle gets there
			var o := global_transform * (m + Vector3(0, 0.30, 0.62 * R * j)); _ray.from = o; _ray.to = o - up * (0.30 + R + 0.13); _ray.exclude = [get_rid()]; var h := space.intersect_ray(_ray)
			if h.is_empty() or h.normal.dot(up) < 0.25: continue
			var cj := 0.30 + R - o.distance_to(h.position) - (0.215 * R if j != 0 else 0.0)
			if cj > c: c = cj; hp_ = h.position; n = h.normal
		if c < -0.13: comp[i] = move_toward(last, -0.13, dt * 2.5); slide[i] = 0.0; continue
		on_ground += 1
		if look_: soft[i] = 1.0 if Game.audio.surface(hp_) == "grass" else 0.0
		var so: float = soft[i]
		if so > 0.0 and av > 2.0: c += sin(hp_.x * 5.1 + i) * sin(hp_.z * 4.3 + i * 2.0) * 0.022 * minf(av * 0.12, 1.0)
		c = minf(clampf(c, last - 5.0 * dt, last + 3.6 * dt) if last > -0.129 else c, 0.24); comp[i] = c; var cv := clampf((c - last) / dt, -2.6, 2.6)
		var N := clampf(ms * (g * maxf(up.y, 0.0) + w2 * c + 2.0 * om * (0.34 if cv > 0.0 else 0.50) * cv + (w2 * 7.0 * (c - 0.12) if c > 0.12 else 0.0)), 0.0, ms * g * 5.0); hitp[i] = hp_; hitn[i] = n
		apply_force(n * N, hp_ - global_position)
		var wf := fwd.rotated(up, steer) if front else fwd; wf = (wf - n * wf.dot(n)).normalized(); var ws := n.cross(wf); var vc := v + angular_velocity.cross(hp_ - com); var vl := vc.dot(ws); var vf := vc.dot(wf); var Nm := minf(N, ms * g * 2.2)
		var cap: float = mu0 * (0.45 + 0.55 * tyre[i]) * Nm * clampf(1.10 - 0.10 * N / (ms * g), 0.85, 1.08) * (1.0 - 0.30 * so) * (1.0 if front else 1.04); var fx := 0.0; var fy := 0.0; var over := 0.0; var lock := hb and not front
		if lock:                                                                    # a standing wheel just rubs, against whatever way it is dragged
			var vm := sqrt(vl * vl + vf * vf); var F := minf(cap * (0.62 if av > 2.0 else 0.95), vm * ms / dt * 0.5) / maxf(vm, 0.01); fx = -vf * F; fy = -vl * F if not bike else clampf(-vl * ms / dt * 0.5, -cap * 0.75, cap * 0.75); slide[i] = clampf(vm * 0.16 - 0.3, 0.0, 1.0)
		else:
			var drv: float = 0.5 if T.dr == "a" else (1.0 if (T.dr == "f") == front else 0.0)
			fx = acc * mass * drv * 0.5 - signf(vf) * minf(stop * float(T.br) * ms * (1.14 if front else 0.84), absf(vf) * ms / dt * 0.8) - vf * ms * (0.010 + 0.05 * so) - (signf(vf) * ms * (0.7 * (1.0 - tyre[i]) + 0.5 * so) if av > 1.0 else 0.0)
			if absf(gas) < 0.05 and engine and av > 1.5: fx -= signf(vf) * mass * drv * 0.5 * (0.25 + 0.95 * rpm)          # foot off: the engine holds back
			if hold: fx = -clampf(vf * ms / dt * 0.6, -cap * 0.7, cap * 0.7)
			var push := absf(fx) / maxf(cap, 1.0); fx = clampf(fx, -cap, cap) if not bike else clampf(fx, -cap * 0.8, cap * 0.8)
			if bike: fy = clampf(-vl * ms / dt * 0.5, -cap, cap)
			else:
				var ang := atan2(absf(vl), absf(vf) + 0.5); var lat := cap * _bite(ang, pk * (1.0 if front else 0.92)); lat = minf(lat, sqrt(maxf(cap * cap - fx * fx, cap * cap * (0.30 if push > 1.0 else 0.50)))); fy = -signf(vl) * minf(lat, absf(vl) * ms / dt * 0.5)
				over = maxf(ang / pk - 1.35, 0.0) * 0.45 * clampf(absf(vl) * 0.6, 0.0, 1.0)
			if push > 1.02 and drv > 0.0 and gas != 0.0 and not bike: spun = maxf(spun, minf((push - 1.0) * 3.0, 1.0)); over = maxf(over, minf((push - 1.0) * 2.4, 0.8) * (1.0 if av < 16.0 else 0.4))
			elif stop > 0.9 and av > 9.0 and push > 0.9: over = maxf(over, 0.22)
			slide[i] = clampf(over, 0.0, 1.0)
		slip = maxf(slip, slide[i]); apply_force(wf * fx + ws * fy, hp_ + up * (float(T.cg) * (float(T.get("rl", 0.05)) if not bike else 1.0)) - global_position)
	if not bike:                                                 # anti-roll keeps the lean soft but shallow
		for ax in 2:
			var i := ax * 2; var d: float = (comp[i] - comp[i + 1]) * mass * w2 * float(T.get("ar", 0.05))
			if comp[i] > -0.12 or comp[i + 1] > -0.12: apply_force(up * d, b * mount[i]); apply_force(-up * d, b * mount[i + 1])
	apply_central_force(-v * v.length() * drag * mass); var over_top := av - top; if over_top > 0.0 and gas > 0.0: apply_central_force(-fwd * signf(speed) * over_top * mass)
	if on_ground == 0:
		air += dt; var lv := up.cross(Vector3.UP); apply_torque(Vector3(lv.x, 0, lv.z) * inertia.x * (2.2 if air > 0.25 else 0.6) - angular_velocity * inertia.x * 0.5)
	else:
		if air > 0.45 and v.y < -4.0 and Game.fx: Game.fx.dust(hitp[2], 1.0)
		air = 0.0; apply_central_force(-up * mass * minf(av * av * 0.0016, 3.0))     # a little downforce
		if not bike: apply_torque(-up * angular_velocity.dot(up) * inertia.y * lerpf(0.25, 1.9, smoothstep(0.35, 0.95, absf(beta)) * (1.0 - 0.6 * absf(st))))      # a spin dies down instead of going round for ever
	if bike: _balance(dt, b, av)
	if av > 3.0: _props(dt, v)
	still = still + dt if v.length_squared() < 0.02 and angular_velocity.length_squared() < 0.02 and absf(thr) < 0.05 else 0.0
	if still > 0.8:
		linear_velocity = Vector3.ZERO; angular_velocity = Vector3.ZERO; if driver == null and brain == null: sleeping = true; set_physics_process(false)          # a car with somebody thinking in it stays awake
	if global_position.y < -14.0: hp = 0.0
	if world and global_position.y + 0.9 < 0.0 and world.height(global_position.x, global_position.z) < -0.6: _drown(dt)
## Steering input that takes the car through a point: the circle that touches the rear axle and runs through it
var most_ := 0.5
func steer_to(p: Vector3) -> float:
	var q := global_transform.affine_inverse() * p; var z := q.z - mount[2].z
	if z < 0.5: return signf(q.x) if q.x != 0.0 else 1.0
	var w := atan((mount[0].z - mount[2].z) * 2.0 * q.x / (q.x * q.x + z * z)) * 1.12; return signf(w) * pow(clampf(absf(w) / maxf(most_, 0.01), 0.0, 1.0), 0.8)
func _drown(dt: float) -> void:
	engine = false; apply_central_force(Vector3(0, mass * 9.5, 0) - linear_velocity * mass * 1.6); apply_torque(-angular_velocity * inertia.x * 1.5); if not dead: hp = maxf(hp - 160.0 * dt, 1.0)
func _balance(dt: float, b: Basis, av: float) -> void:
	if driver == null and brain == null:          # nobody on it: it leans to the left on its side stand until something knocks it over
		var tip := asin(clampf(b.x.y, -1, 1)); lean = lerpf(lean, 0.0, 1.0 - exp(-5.0 * dt)); vis.rotation.z = lean
		if absf(tip) < 0.55 and av < 2.5 and not dead: apply_torque(b.z * (-(tip + 0.10) * 130.0 - angular_velocity.dot(b.z) * 17.0) * inertia.z)
		return
	var out_ := atan2(linear_velocity.dot(b.x), maxf(av, 1.0)); if av > 2.0 and absf(out_) > 0.12: apply_torque(b.y * (clampf(out_ - signf(out_) * 0.12, -0.8, 0.8) * 26.0 - angular_velocity.dot(b.y) * 5.0) * inertia.y)          # a sliding back wheel swings out, it does not come round
	var roll := asin(clampf(b.x.y, -1, 1)); apply_torque(b.z * (-roll * 130.0 - angular_velocity.dot(b.z) * 17.0) * inertia.z); lean = lerpf(lean, clampf(-steer * av * av / 13.5 / maxf(mount[0].z - mount[2].z, 1.0), -0.72, 0.72), 1.0 - exp(-7.0 * dt)); vis.rotation.z = lean
func _gears(dt: float, av: float, gas: float, top: float) -> void:
	const R := [0.0, 0.17, 0.32, 0.5, 0.72, 1.0]; var k := av / top; gear = clampi(gear, 1, 5)
	if gear < 5 and k > R[gear] * 0.96: gear += 1; load_ = 0.0; shift_t = (0.10 if kind in ["sport", "super", "police", "bike"] else (0.30 if kind in ["bus", "bigtruck"] else 0.16)) if gas > 0.3 else 0.0
	elif gear > 1 and k < R[gear - 1] * 0.72: gear -= 1
	var lo: float = R[gear - 1] * 0.62; var r: float = 0.18 + 0.82 * clampf((k - lo) / (R[gear] - lo), 0.0, 1.05); if absf(gas) > 0.6 and av < 6.0: r = maxf(r, 0.45 + 0.3 * absf(gas) * (0.5 + slip))
	if hb and absf(gas) > 0.3: r = maxf(r, 0.8)
	rpm = lerpf(rpm, r if engine else 0.0, 1.0 - exp(-9.0 * dt)); load_ = lerpf(load_, absf(gas), 1.0 - exp(-8.0 * dt))
## Street furniture gives way before the crash solver sees a wall
func _props(dt: float, v: Vector3) -> void:
	if world == null or world.props == null: return
	var q := PhysicsShapeQueryParameters3D.new(); var h := half(); var bx: BoxShape3D = _box(); bx.size = Vector3(h.x * 2.0 + 0.1, 1.1, h.y * 2.0 + 0.1); q.shape = bx; q.transform = global_transform.translated_local(Vector3(0, 0.85, mid_z())).translated(v * dt * 2.4); q.collision_mask = 8
	for r in get_world_3d().direct_space_state.intersect_shape(q, 6):
		var P = world.props.kind_of(r.rid)
		if P == null: continue
		var ph: String = P.meta.phys; var sp := v.length(); var pm := float(P.meta.mass); var need: float = {"post": 5.0, "loose": 0.5, "boom": 6.0, "hedge": 4.0, "soft": 0.0}.get(ph, 999.0) + pm / mass * 2.0
		if sp < need: continue
		var at: Vector3 = world.props.xform_of(r.rid).origin; world.props.smash(r.rid, v, at + Vector3(0, 0.5, 0)); var loss := clampf(pm / mass * 0.9 + (0.05 if ph == "post" else 0.0), 0.0, 0.45); linear_velocity -= v * loss; _last_v = linear_velocity
		var lp := global_transform.affine_inverse() * at; lp.y = 0.55; if ph != "soft" and sp * loss > 0.4: hit(clampf(sp * loss * 1.4 + (1.5 if ph == "post" else 0.0), 0, 9), _surface(lp), null)
static var _bx: BoxShape3D
static func _box() -> BoxShape3D:
	if _bx == null: _bx = BoxShape3D.new()
	return _bx
func _surface(p: Vector3) -> Vector3: var h := half(); return Vector3(clampf(p.x, -h.x, h.x), clampf(p.y, 0.35, 1.2), clampf(p.z, mid_z() - h.y, mid_z() + h.y))
# ------------------------------------------------------------------ damage
func _integrate_forces(s: PhysicsDirectBodyState3D) -> void:
	var n := s.get_contact_count(); scrape = maxf(scrape - s.step, 0.0)
	if n == 0: return
	var J := Vector3.ZERO; var at := Vector3.ZERO; var tot := 0.0; var other: Object = null
	for i in n:
		var o := s.get_contact_collider_object(i); if o is RigidBody3D and o.collision_layer & 32: continue          # a body under the wheels dents nothing
		var j := s.get_contact_impulse(i); var l := j.length(); J += j; at += s.get_contact_local_position(i) * l; tot += l; if l > 0.0 and other == null: other = o
	if tot <= 0.0: return
	at /= tot; var dv := J.length() / mass; _touch = Time.get_ticks_msec() * 0.001
	if dv > 1.3 and age > 0.3: call_deferred("_bang", dv, at, other)
	elif linear_velocity.length_squared() > 9.0: scrape = 0.22
	if dv <= 1.3 and linear_velocity.length_squared() > 30.0 and Game.fx and randf() < 0.35: Game.fx.call_deferred("sparks", at, linear_velocity * 0.4, 2)
var scrape := 0.0                       # seconds of metal still dragging along something
func _bang(dv: float, at: Vector3, other: Object) -> void:
	if mode != PHYS: return
	if dv > 3.5: dazed = maxf(dazed, clampf(dv * 0.045, 0.15, 0.75))           # knocked sideways: the tyres scrabble for a moment
	last_hit = Time.get_ticks_msec() * 0.001; hit(dv, _surface(global_transform.affine_inverse() * at), other); crashed.emit(self, dv, at, other)
	if Game.fx: Game.fx.crash(at, dv, linear_velocity)
	if dv > 1.6 and lod == 0:                                                       # whoever sits inside is thrown towards the blow
		var d := global_basis.inverse() * (at - global_position); d.y = 0.0; d = d.normalized()
		for q in riders.values(): if is_instance_valid(q) and q.get("rig"): q.rig.upper().jolt(d, clampf(dv * 0.11, 0.2, 1.3))
	if dv > 3.2 and Game.rooms: Game.rooms.shake(at, 1.3, linear_velocity + (at - global_position).normalized() * 3.0, driver)
func hit(dv: float, lp: Vector3, other: Object) -> void:
	if dead: return
	var tough := 1.0 + float(tuned.get("armour", 0)) * 0.35; var d := dv / tough; hp -= maxf(d - 1.2, 0.0) * 21.0; if other is Vehicle and other.driver: last_by = other.driver
	if d > 1.6: _dent(lp, clampf(d * 0.016, 0.03, 0.24))
	var f := lp.z - (mid_z() + half().y); var r := lp.z - (mid_z() - half().y); var big := kind in ["bus", "bigtruck"]; var bike := kind == "bike"
	if bike: return
	if f > -0.9:
		hurt[0] += d; if hurt[0] > 5.0: glass |= 64
		if hurt[0] > 7.0 and not (gone & 128): lid[2] = clampf(lid[2] + (0.10 if lp.x > 0 else -0.10), -0.16, 0.16)
		if hurt[0] > 17.0: drop(7)
		if hurt[0] > 10.0: loose_lid[0] = true
		if hurt[0] > 30.0 and randf() < 0.5: drop(5)
		if d > 9.0: _glass(1)
	elif r < 0.9:
		hurt[1] += d; if hurt[1] > 5.0: glass |= 128
		if hurt[1] > 7.0 and not (gone & 256): lid[3] = clampf(lid[3] + (0.10 if lp.x > 0 else -0.10), -0.16, 0.16)
		if hurt[1] > 17.0: drop(8)
		if hurt[1] > 11.0: loose_lid[1] = true
		if d > 8.0: _glass(2)
	if absf(lp.x) > float(M.W) - 0.3 and absf(f) > 0.7:
		var k := (0 if lp.x > 0 else 1) + (0 if lp.z > seat(2).z + 0.4 or int(M.seats) < 4 else 2); hurt[2 + k % 2] += d; if d > 4.0: _glass(3 + k / 2 + (0 if lp.x > 0 else 8))
		if d > 6.5 and not big: loose_door[k] = true
		if hurt[2 + k % 2] > 20.0 and not big: drop(1 + k)
	_dirty = true
func _glass(bit: int) -> void:
	if glass & (1 << bit): return
	glass |= 1 << bit; _dirty = true; if Game.fx: var h := half(); var p := {1: Vector3(0, 1.15, 0.8), 2: Vector3(0, 1.15, -1.3)}.get(bit, Vector3(h.x if bit < 8 else -h.x, 1.1, 0.2)) as Vector3; Game.fx.glass(global_transform * p, linear_velocity)
func _dent(lp: Vector3, s: float) -> void:
	for i in dents.size(): if Vector3(dents[i].x, dents[i].y, dents[i].z).distance_to(lp) < 0.55: dents[i].w = minf(dents[i].w + s * 0.6, 0.36); mi.set_instance_shader_parameter("i_d%d" % i, dents[i]); return
	var d := Vector4(lp.x, lp.y, lp.z, s); var k := dents.size()
	if k < 6: dents.append(d)
	else:
		k = 0
		for i in 6: if dents[i].w < dents[k].w: k = i
		dents[k] = d
	mi.set_instance_shader_parameter("i_d%d" % k, d)
## Tears a part off and leaves it bouncing on the road
func drop(part: int) -> void:
	if gone & (1 << part) or kind == "bike": return
	gone |= 1 << part; _dirty = true; var W := float(M.W); var dz: float = M.doors[0][2]; var c := Vector3.ZERO; var s := Vector3(0.12, 0.9, 1.0)
	match part:
		1, 2, 3, 4: c = Vector3(W if part % 2 else -W, 0.8, dz - 0.5 - (1.0 if part > 2 else 0.0))
		5: c = Vector3(0, 0.95, float(M.L[0]) - 0.7); s = Vector3(1.3, 0.08, 0.9)
		6: c = Vector3(0, 0.98, float(M.L[1]) + 0.4); s = Vector3(1.2, 0.1, 0.7)
		7: c = Vector3(0, 0.48, float(M.L[0]) - 0.1); s = Vector3(W * 1.8, 0.28, 0.25)
		8: c = Vector3(0, 0.48, float(M.L[1]) + 0.1); s = Vector3(W * 1.8, 0.28, 0.25)
		_: c = mount[clampi(part - 9, 0, 3)]; s = Vector3(0.22, c.y * 1.9, c.y * 1.9)
	if Game.fx: Game.fx.car_part(self, part, c, s)
## Bullets, blasts and fire. at/dir in world space
func damage(n: float, at := Vector3.INF, dir := Vector3.ZERO, by: Object = null, blast := false) -> void:
	if dead: return
	if by: last_by = by
	hp -= n / (1.0 + float(tuned.get("armour", 0)) * 0.35); _dirty = true
	if mode == PHYS and sleeping: sleeping = false; set_physics_process(true)
	if at != Vector3.INF and not blast:
		var p := global_transform.affine_inverse() * at; _dent(_surface(p), 0.03)
		for i in 4:
			if p.distance_to(mount[i]) < mount[i].y + 0.06 and tyre[i] > 0.5:
				tyre[i] = 0.0
				if Game.fx: Game.fx.puff(at, Color(0.8, 0.8, 0.8, 0.5), 0.6)
				if Game.audio: Game.audio.at("pop", at)
				return
		if p.y > 0.92 * float(M.H) * 0.72:
			if absf(p.x) > float(M.W) - 0.42: _glass((3 if p.z > seat(2).z + 0.3 else 4) + (0 if p.x > 0 else 8))
			elif p.z > 0.0: _glass(1)
			else: _glass(2)
		elif p.z > float(M.L[0]) - 0.35: glass |= 64
	elif blast:
		for k in 4: loose_door[k] = loose_door[k] or n > 250.0
		loose_lid[0] = true; _glass(1); _glass(2); _glass(3); _glass(11)
func explode(by: Object = null) -> void:
	if dead: return
	if by: last_by = by
	dead = true; hp = 0.0; fire = 14.0; burnt = 1.0; engine = false; siren = false; glass = 0xFFFF; if mode != PHYS: set_mode_(PHYS, linear_velocity)
	sleeping = false; set_physics_process(true)
	for p in [1, 2, 5, 6, 3, 4]: if randf() < 0.62 and not (p in [3, 4] and int(M.seats) < 4): drop(p)
	linear_velocity += Vector3(randf_range(-1.5, 1.5), 6.2, randf_range(-1.5, 1.5)); angular_velocity += Vector3(randf_range(-2.4, 2.4), randf_range(-1, 1), randf_range(-2.8, 2.8)); _dirty = true; wrecked.emit(self)
	if Game.fx: Game.fx.explosion(global_position + Vector3(0, 0.8, 0), 7.5, 420.0, last_by, self)
func set_col() -> void: mi.set_instance_shader_parameter("i_paint", paint); mi.set_instance_shader_parameter("i_paint2", paint2)
func fix() -> void: reset_damage(); hp = hp0; _dirty = true
# ------------------------------------------------------------------ looks
func _process(dt: float) -> void:
	if mode == OFF: return
	age += dt; cam_d = global_position.distance_to(cam_pos); var l := 0 if cam_d < (24.0 * lod_k if driver == null or brain != null else 60.0) else (1 if cam_d < 58.0 * lod_k else 2)
	if l != lod: lod = l; mi.mesh = K.lods[l]; sh.visible = l < 2; sh.mesh = K.lods[mini(l + 1, 2)]; _dirty = true
	if not dead:
		if hp < hp0 * 0.32 and Game.fx and cam_d < 90.0: Game.fx.engine_smoke(self, hp / hp0, dt)
		if hp < hp0 * 0.12: fire += dt; hp -= hp0 * 0.017 * dt; if hp <= 0.0: explode()
	elif fire > 0.0: fire -= dt; if Game.fx and cam_d < 120.0: Game.fx.wreck_fire(self, dt)
	if alarm > 0.0:
		alarm -= dt; blink = 3; if fmod(alarm, 0.8) > 0.4: horn = maxf(horn, 0.06)
		if alarm <= 0.0 or dead or engine and driver and alarm < 9.0: alarm = 0.0; blink = 0
	if horn > 0.0: horn -= dt
	var bits := (1 if lights or night > 0.35 and (engine or brain) else 0) | (2 if engine and (brk > 0.05 or (thr < 0 and speed > 1) or hb) else 0) | (4 if engine and speed < -0.4 else 0) | (8 if blink & 1 else 0) | (16 if blink & 2 else 0) | (32 if siren else 0) | (64 if engine and kind in ["taxi", "bus"] and riders.size() < 2 else 0)
	if dead: bits = 0
	if cam_d > 85.0 and not _dirty and bits == _bits: return
	var u := speed if mode != PHYS or sleeping else linear_velocity.dot(global_basis.z); var r := mount[0].y; spin[0] = fmod(spin[0] + u / r * dt, TAU); if not (hb and mode == PHYS and absf(u) > 1.0): spin[1] = fmod(spin[1] + (u / mount[2].y + (absf(thr) * slip * 24.0 if T.dr != "f" else 0.0)) * dt, TAU)
	mi.set_instance_shader_parameter("i_wheel", Vector4(steer, spin[0], spin[1], 0))
	if lod < 2:
		if mode == PHYS: mi.set_instance_shader_parameter("i_susp", Vector4(comp[0] - 0.07 * (1 - tyre[0]), comp[1] - 0.07 * (1 - tyre[1]), comp[2] - 0.07 * (1 - tyre[2]), comp[3] - 0.07 * (1 - tyre[3])))
		_flap(dt)
	if bits != _bits or _dirty: _bits = bits; mi.set_instance_shader_parameter("i_state", Vector4(bits, gone, dirt, burnt)); mi.set_instance_shader_parameter("i_tex", Vector4(M.layers[0], M.layers[1], -1.0, glass)); mi.set_instance_shader_parameter("i_door", Vector4(door[0], door[1], door[2], door[3])); mi.set_instance_shader_parameter("i_lid", Vector4(lid[0], lid[1], lid[2], lid[3])); _dirty = false; if lod < 2: _shade()
## The shadow mesh follows doors, lids and lost parts, but not every turn of the wheels
func _shade() -> void: sh.set_instance_shader_parameter("i_state", Vector4(0, gone, 0, 0)); sh.set_instance_shader_parameter("i_tex", Vector4(M.layers[0], M.layers[1], -1.0, glass)); sh.set_instance_shader_parameter("i_door", Vector4(door[0], door[1], door[2], door[3])); sh.set_instance_shader_parameter("i_lid", Vector4(lid[0], lid[1], lid[2], lid[3])); sh.set_instance_shader_parameter("i_wheel", Vector4(steer, 0, 0, 0))
func _flap(dt: float) -> void:
	var b := global_basis; var al := _acc.dot(b.x); var af := _acc.dot(b.z)
	for i in 4:
		var sx := 1.0 if i % 2 == 0 else -1.0
		if loose_door[i] and mode == PHYS: door_to[i] = clampf(door[i] + clampf(-al * sx * 0.03 - af * 0.02 - speed * 0.012 * door[i], -0.12, 0.12) + 0.01, 0.0, 1.15)
		if absf(door[i] - door_to[i]) > 0.002: door[i] = lerpf(door[i], door_to[i], 1.0 - exp(-11.0 * dt)); _dirty = true
	for i in 2:
		if not loose_lid[i] and absf(lid[i] - lid_to[i]) > 0.002: lid[i] = lerpf(lid[i], lid_to[i], 1.0 - exp(-6.0 * dt)); _dirty = true
		if loose_lid[i]: var push := (absf(speed) * 0.045 if i == 0 else 0.25); var to := clampf(push + 0.06 * sin(age * 13.0) * minf(absf(speed) * 0.1, 1.0), 0.04, 1.0); if absf(lid[i] - to) > 0.004: lid[i] = lerpf(lid[i], to, 1.0 - exp(-5.0 * dt)); _dirty = true
func set_lid(i: int, a: float) -> void: lid_to[i] = a
func set_door(i: int, a: float) -> void: door_to[i % 4] = a; if a < 0.01 and loose_door[i % 4]: loose_door[i % 4] = false
