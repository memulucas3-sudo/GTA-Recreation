extends Node3D
## Physics bench for every vehicle, no graphics: godot --headless --fixed-fps 60 dev/carbench.tscn
var vs: Array[Vehicle] = []; var t := 0.0; var R := {}; var phase := 0; var t0 := 0.0
func _ready() -> void:
	var f := StaticBody3D.new(); f.collision_layer = 1; var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(6000, 2, 6000); c.shape = b; c.position.y = -1; f.add_child(c); add_child(f); var i := 0
	for n in Vehicle.LABEL:
		var v := Vehicle.new(); add_child(v); v.setup(n, Transform3D(Basis(), Vector3(i * 60 - 500, 0.05, -2500))); v.engine = true; v.driver = self; vs.append(v); R[n] = {}; i += 1
	get_tree().create_timer(300).timeout.connect(get_tree().quit)
func _mark(r: Dictionary, v: Vehicle, sp: float) -> void:
	if not r.has("bz"): r.bz = v.global_position.z; r.bv = sp
	if sp < 0.5 and not r.has("bd"): r.bd = v.global_position.z - r.bz; r.dev = v.global_position.x
func _t100(r: Dictionary, sp: float) -> void:
	if sp > 27.8 and not r.has("t100"): r.t100 = t - 1.5
func _physics_process(dt: float) -> void:
	t += dt
	for v in vs:
		var r: Dictionary = R[v.id]; var sp := v.linear_velocity.length()
		if t < 1.5: v.thr = 0; r.y = v.global_position.y; r.pitch = rad_to_deg(asin(v.global_basis.z.y))
		elif t < 16.0: v.thr = 1.0; r.vmax = maxf(r.get("vmax", 0), sp); r.squat = minf(r.get("squat", 9), rad_to_deg(asin(v.global_basis.z.y))); _t100(r, sp)
		elif t < 26.0: v.thr = 0; v.brk = 1.0; _mark(r, v, sp)
		elif t < 31.0: v.brk = 0; v.thr = 0.8 if v.speed < 14 else 0.0
		elif t < 34.0: v.thr = 0.45; v.st = 1.0; r.roll = maxf(r.get("roll", 0), absf(rad_to_deg(asin(v.global_basis.x.y)))); r.yr = v.angular_velocity.y; r.lat = absf(r.yr * sp); r.cv = sp
		elif t < 37.0: v.st = 0; v.thr = 0.8 if v.speed < 17 else 0.1; r.str = v.angular_velocity.y; r.yaw0 = v.global_rotation.y
		elif t < 38.6: v.st = 1.0; v.hb = true; v.thr = 0.0; r.slip = maxf(r.get("slip", 0), v.slip); r.hby = rad_to_deg(angle_difference(r.yaw0, v.global_rotation.y)); r.up = v.global_basis.y.y
		elif t < 39.0: v.hb = false; v.st = 0
	if t > 39.0 and phase == 0:
		phase = 1; var i := 0
		for v in vs:
			var w := StaticBody3D.new(); w.collision_layer = 1; var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(20, 6, 1); c.shape = b; w.add_child(c); w.position = Vector3(i * 60 - 500, 3, 100); add_child(w); v.global_transform = Transform3D(Basis(), Vector3(i * 60 - 500, 0.02, 60)); v.linear_velocity = Vector3(0, 0, 20); v.angular_velocity = Vector3.ZERO; v.thr = 0; v.brk = 0; v.reset_physics_interpolation(); i += 1
	if t > 43.0:
		for v in vs:
			var r: Dictionary = R[v.id]; print("%-10s y%.3f pitch%.1f | 0-100 %4.1fs v15s %3.0fkm/h squat%.1f | brake from %3.0f in %3.0fm dev%.1f | turn v%.0f lat%.1f roll%.1f | hb yaw %4.0f slip%.2f up%.2f | wall 72km/h: hp %4.0f/%4.0f gone %d lid%s glass %d" % [v.id, r.y, r.pitch, r.get("t100", 0), r.vmax * 3.6, r.squat, r.bv * 3.6, r.get("bd", -1), r.get("dev", 0) - round((r.get("dev", 0) + 500) / 60) * 60 + 500, r.cv, r.lat, r.roll, r.hby, r.slip, r.up, v.hp, v.hp0, v.gone, v.loose_lid, v.glass])
		get_tree().quit()
