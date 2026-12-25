extends Node3D
## Physics bench for every vehicle, no graphics: godot --headless --fixed-fps 60 --path . dev/carbench.tscn [-- names]
var vs: Array[Vehicle] = []; var t := 0.0; var R := {}; var n0 := {}; var walls := false; var ph := -1; var P := []
const GAP := 90.0
func _ready() -> void:
	var f := StaticBody3D.new(); f.collision_layer = 1; var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(9000, 2, 9000); c.shape = b; c.position.y = -1; f.add_child(c); add_child(f); var i := 0; var only := OS.get_cmdline_user_args()
	for n in Vehicle.LABEL:
		if only.size() and n not in only: continue
		var v := Vehicle.new(); add_child(v); v.setup(n, home(i, -2500)); v.engine = true; v.driver = self; vs.append(v); R[n] = {}; i += 1
	# name, seconds, start speed (m/s, -1 = go on as it is)
	P = [["settle", 1.5, 0.0], ["launch", 14.0, 0.0], ["brake", 6.0, 27.8], ["coast", 9.0, 27.8], ["step", 3.0, 20.0], ["fast", 3.0, 33.0], ["slow", 3.0, 7.0], ["slalom", 4.0, 25.0], ["hand", 1.1, 18.0], ["save", 2.2, -1.0], ["power", 3.0, 8.0], ["kerb", 2.0, 12.0], ["wall", 3.0, 20.0]]
	get_tree().create_timer(200).timeout.connect(get_tree().quit)
func home(i: int, z := 0.0) -> Transform3D: return Transform3D(Basis(), Vector3(i * GAP - 600.0, 0.02, z))
func deg(x: float) -> float: return rad_to_deg(x)
func up(r: Dictionary, k: String, x: float) -> void: r[k] = maxf(r.get(k, -1e9), x)
func _box(p: Vector3, s: Vector3) -> void: var w := StaticBody3D.new(); w.collision_layer = 1; var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = s; c.shape = b; w.add_child(c); w.position = p; add_child(w)
func _next() -> void:
	ph += 1; t = 0.0
	if ph >= P.size(): _report(); get_tree().quit(); return
	var sp: float = P[ph][2]; var nm: String = P[ph][0]
	if nm == "kerb": for i in vs.size(): _box(home(i, 60).origin + Vector3(0, 0.075, 0), Vector3(40, 0.15, 30))
	if nm == "wall": for i in vs.size(): _box(home(i, 640).origin + Vector3(0, 3, 0), Vector3(20, 6, 1))
	for i in vs.size():
		var v := vs[i]; v.thr = 0.0; v.brk = 0.0; v.st = 0.0; v.hb = false; v.reset_damage(); v.hp = v.hp0
		if sp >= 0.0:
			var x := home(i, {"kerb": 25.0, "wall": 590.0, "launch": -2500.0}.get(nm, 1000.0 + ph * 120.0)); v.global_transform = x; v.angular_velocity = Vector3.ZERO; v.linear_velocity = Vector3(0, 0, sp); v._last_v = v.linear_velocity; v.steer = 0.0; v.sleeping = false; v.still = 0.0; v.gear = clampi(1 + int(5.0 * sp / float(v.T.top)), 1, 5); n0[v.id] = x.origin
func _physics_process(dt: float) -> void:
	if ph < 0 or t >= P[ph][1]: _next()
	if ph >= P.size(): return
	t += dt; var nm: String = P[ph][0]
	for v in vs:
		var r: Dictionary = R[v.id]; var sp := v.linear_velocity.length(); var b := v.global_basis; var pit := deg(asin(b.z.y)); var rol := deg(asin(b.x.y)); var beta := deg(atan2(v.linear_velocity.dot(b.x), maxf(absf(v.linear_velocity.dot(b.z)), 0.5))); var lat := absf(v._acc.dot(b.x))
		match nm:
			"settle": r.y = v.global_position.y; r.p0 = pit
			"launch":
				v.thr = 1.0; up(r, "squat", pit)
				if sp > 27.8 and not r.has("t100"): r.t100 = t
				r.v14 = sp
			"brake":
				v.brk = 1.0; up(r, "dive", -pit)
				if sp < 0.3 and not r.has("bd"): r.bd = v.global_position.z - n0[v.id].z; r.bt = t
			"coast": r.co = sp
			"step", "fast", "slow":
				v.st = 1.0; v.thr = 0.35 if nm != "slow" else 0.25
				if t > 0.6: up(r, nm + "_a", lat)
				if lat > {"step": 7.0, "fast": 7.0, "slow": 5.0}[nm] and not r.has(nm + "_t"): r[nm + "_t"] = t
				up(r, nm + "_r", absf(rol)); up(r, nm + "_b", absf(beta)); r[nm + "_v"] = sp; r[nm + "_yr"] = v.angular_velocity.y; r[nm + "_d"] = v.global_position.distance_to(n0[v.id])
			"slalom": v.st = 1.0 if fmod(t, 1.4) < 0.7 else -1.0; v.thr = 0.3; up(r, "sl_r", absf(rol)); up(r, "sl_b", absf(beta)); up(r, "sl_up", 1.0 - b.y.y)
			"hand": v.st = 1.0; v.hb = true; r.h_yaw = absf(deg(b.get_euler().y)); up(r, "h_b", absf(beta)); r.h_v = sp
			"save": v.st = 0.0; v.hb = false; v.thr = 0.4; r.sv_yr = absf(v.angular_velocity.y); r.sv_b = absf(beta); r.sv_v = sp
			"power": v.st = 1.0; v.thr = 1.0; up(r, "pw_b", absf(beta)); r.pw_v = sp; r.pw_yr = absf(v.angular_velocity.y)
			"kerb": v.thr = 0.2; up(r, "k_a", (v.linear_velocity.y - r.get("k_v", 0.0)) / dt / 13.5); r.k_v = v.linear_velocity.y; up(r, "k_p", absf(pit)); up(r, "k_h", v.global_position.y); r.k_air = r.get("k_air", 0.0) + (dt if v.on_ground == 0 else 0.0)
			"wall": r.w_hp = v.hp / v.hp0; r.w_up = b.y.y; r.w_yaw = absf(deg(b.get_euler().y))
func _report() -> void:
	print("name       y     | 0-100 squat v14 | brake100 dive | coast9 | STEP72 lat t7  roll beta | FAST119 lat t7  roll beta v | SLOW25 lat t5 yr | SLAL roll beta tip | HAND yaw beta v -> SAVE yr beta v | POWER beta yr v | KERB g pitch h air | WALL hp up yaw")
	for v in vs: var r: Dictionary = R[v.id]; print("%-9s %6.3f | %4.1f  %3.1f  %3.0f | %3.0fm %3.1fs %3.1f | %3.0f | %4.1f %.2f %3.1f %4.1f | %4.1f %.2f %3.1f %4.1f %2.0f | %4.1f %.2f %.2f | %3.1f %4.1f %.2f | %3.0f %3.0f %2.0f -> %.2f %3.0f %2.0f | %3.0f %.2f %2.0f | %3.1f %3.1f %.2f %.2f | %.2f %.2f %3.0f" % [v.id, r.y, r.get("t100", 0), r.squat, r.v14 * 3.6, r.get("bd", 0), r.get("bt", 0), r.dive, r.co * 3.6, r.step_a, r.get("step_t", 9), r.step_r, r.step_b, r.fast_a, r.get("fast_t", 9), r.fast_r, r.fast_b, r.fast_v, r.slow_a, r.get("slow_t", 9), r.slow_yr, r.sl_r, r.sl_b, r.sl_up, r.h_yaw, r.h_b, r.h_v, r.sv_yr, r.sv_b, r.sv_v, r.pw_b, r.pw_yr, r.pw_v, r.k_a, r.k_p, r.k_h, r.k_air, r.w_hp, r.w_up, r.w_yaw])
