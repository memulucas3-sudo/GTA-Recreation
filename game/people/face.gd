class_name Face extends RefCounted
## Life in a face close to the camera: quick blinks, small glances, eyes that reach their goal before the head does, moods that come and go.
## Works on what the head brings along: blend shapes blink, smile, mad, fear and the instance uniform i_gaze (radians to the left, up).
## The letters of people/feel.json, the same that told the voices how to speak: angry, shouting, panic, fear, begging, happy, grief, dying, pain, urgent, scornful, cold, proud, teasing, warm, dry
const FEEL := {"A": {"mad": 0.85}, "X": {"mad": 1.0}, "P": {"fear": 1.0}, "F": {"fear": 0.75}, "B": {"fear": 0.55}, "H": {"smile": 0.80}, "G": {"fear": 0.22}, "K": {"fear": 0.35}, "O": {"mad": 0.55, "fear": 0.35}, "U": {"fear": 0.25, "mad": 0.30}, "S": {"mad": 0.45}, "C": {"mad": 0.30}, "V": {"smile": 0.25}, "T": {"smile": 0.45}, "W": {"smile": 0.50}, "D": {"smile": 0.12}}
const HEAR := {"A": {"fear": 0.15}, "X": {"fear": 0.22}, "P": {"fear": 0.30}, "F": {"fear": 0.22}, "H": {"smile": 0.35}, "G": {"fear": 0.18}, "K": {"fear": 0.30}, "O": {"fear": 0.25}, "S": {"mad": 0.20}, "T": {"smile": 0.30}, "W": {"smile": 0.32}, "D": {"smile": 0.15}}
const CLOSE := 0.07; const HOLD := 0.03; const OPEN := 0.15
var rig: Rig; var r := RandomNumberGenerator.new(); var g := Vector2.ZERO; var to := Vector2.ZERO; var hop := 0.4; var wait := 1.5; var shut := -1.0; var twice := false; var said := Vector2(9, 9); var lid := -1.0
var base := {}; var push := {}; var now := {"smile": 0.0, "mad": 0.0, "fear": 0.0}; var sent := {"smile": 0.0, "mad": 0.0, "fear": 0.0}
func _init(rg: Rig) -> void: rig = rg; r.seed = hash(rg.get_instance_id()) + Time.get_ticks_usec(); wait = r.randf_range(0.6, 4.0)
## e = smile, mad or fear. secs 0 = stays until told otherwise
func mood(e: String, v: float, secs := 0.0) -> void:
	if secs > 0.0: push[e] = [v, secs]
	elif v > 0.0: base[e] = v
	else: base.erase(e)
## The face that goes with a spoken line; hears = the other one, who only listens
func feel(c: String, hears := false) -> void:
	base = ((HEAR if hears else FEEL).get(c, {}) as Dictionary).duplicate()
## A flinch: the eyes shut at once and open again
func flinch() -> void:
	if shut < 0.0: shut = 0.0
## Nobody at home any more
func rest() -> void: shut = -1.0; _lids(0.62); _look(Vector2(0.0, 0.10))
func step(dt: float) -> void:
	for e: String in now:
		var v := float(base.get(e, 0.0))
		if push.has(e): v = maxf(v, push[e][0]); push[e][1] -= dt; if push[e][1] <= 0.0: push.erase(e)
		now[e] = lerpf(now[e], v, 1.0 - exp(-(16.0 if v > now[e] else 5.0) * dt))
		if absf(now[e] - sent[e]) > 0.01: sent[e] = now[e]; rig.face(e, now[e])
	hop -= dt; wait -= dt; var head := rig.sk.get_bone_global_pose(5); var aim := Vector2.ZERO
	if rig.mod and rig.mod.gaze != Vector3.INF:
		var d := (rig.sk.global_transform * head).affine_inverse() * rig.mod.gaze - Vector3(0.0, 0.07, 0.09)
		if d.z > 0.0: aim = Vector2(clampf(atan2(d.x, d.z), -0.55, 0.55), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.35, 0.28))
		if hop <= 0.0: hop = r.randf_range(0.5, 2.2); to = Vector2(r.randfn(0.0, 0.035), r.randfn(0.0, 0.025))          # from one eye of the other to the other eye, to the mouth
	elif hop <= 0.0:
		var far := r.randf() < 0.25; to = Vector2(r.randfn(0.0, 0.24 if far else 0.06), r.randfn(-0.02, 0.09 if far else 0.035)).clamp(Vector2(-0.45, -0.28), Vector2(0.45, 0.20)); hop = r.randf_range(0.35, 1.1) if far else r.randf_range(0.5, 2.8)
		if far and r.randf() < 0.4: flinch()          # wide glances like to go with a blink
	g = g.move_toward(aim + to, dt * 8.0); _look(g)
	if wait <= 0.0 and shut < 0.0: shut = 0.0; twice = r.randf() < 0.12
	var b := 0.0
	if shut >= 0.0:
		shut += dt
		if shut < CLOSE: b = shut / CLOSE
		elif shut < CLOSE + HOLD: b = 1.0
		else: b = clampf(1.0 - (shut - CLOSE - HOLD) / OPEN, 0.0, 1.0); b = b * b * (3.0 - 2.0 * b)
		if shut >= CLOSE + HOLD + OPEN: shut = -1.0; wait = 0.10 if twice else r.randf_range(1.8, 6.0); twice = false
	_lids(maxf(b, clampf(-g.y * 0.9, 0.0, 0.28)))
func _look(v: Vector2) -> void:
	if (v - said).length_squared() > 0.000009: said = v; rig.mi.set_instance_shader_parameter("i_gaze", Vector4(v.x, v.y, 0.0, 0.0))
func _lids(v: float) -> void:
	if absf(v - lid) > 0.008 or v == 0.0 and lid != 0.0: lid = v; rig.face("blink", v)
