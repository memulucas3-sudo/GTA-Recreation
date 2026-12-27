class_name StoryKit extends Node
## Building blocks for missions: goals, places to reach, people, cars, enemies, dialogue, cutscenes, towing, racing.
## Every wait hangs on the running job's own clock. Dropping the job frees that clock, and the whole sequence ends with it.
class Run extends Node:
	signal tick(dt: float)
	var t := 0.0
	var fails: Array[Callable] = []
	func _physics_process(dt: float) -> void: t += dt; tick.emit(dt)
const NAMES := {"abena": "Abena", "mama": "Mrs Osei", "tully": "Tully", "nadia": "Nadia", "haran": "Inspector Haran", "pell": "Pell", "crow": "Crow", "tallya": "Tallyman", "tallyb": "Tallyman"}
const TINT := {"lead": "#e8b04a", "sib": "#7fc7bd", "abena": "#d9a05a", "mama": "#d9a05a", "tully": "#e07a5a", "nadia": "#b79ad6", "haran": "#8fb4d9", "pell": "#c9c2b0", "crow": "#d25a3c", "tallya": "#d25a3c", "tallyb": "#d25a3c"}
var auto_pick := 0; var script_ := {}; var felt := {}; var run: Run; var idle: Run; var job := {}; var people := {}; var foes: Array[Ped] = []; var cars: Array[Vehicle] = []; var things: Array[Node] = []; var packs: Array = []; var joint: PinJoint3D; var towed: Vehicle; var auto := 0; var speaking := 0; var _t := 0.0; var mouth := 0.0; var in_scene := false; var skip := false; var skip_all := false; var press_t := -1.0; var _gun := ""; var guards: Array[Dictionary] = []; var alarm := false; var sus := 0.0; var pilot: Racer; var auto_t := 0.0; var cut := {}; var folk: Array[Ped] = []
var P: Player:
	get: return Game.player
var H: Hud:
	get: return Game.hud
signal never
func _ready() -> void:
	script_ = JSON.parse_string(FileAccess.get_file_as_string("res://missions/script.json")); felt = JSON.parse_string(FileAccess.get_file_as_string("res://people/feel.json")); idle = Run.new(); add_child(idle)
func clock() -> Run: return run if run else idle
## One physics step of the running job; never comes back once the job is over
func step_() -> float:
	if run == null: await never
	return await run.tick
func sib() -> String: return "wren" if P.who == "jude" else "jude"
func fill(s: String) -> String: return s.replace("{lead}", P.who.capitalize()).replace("{sib}", sib().capitalize())
func name_of(n: String) -> String: return P.who.capitalize() if n == "lead" else (sib().capitalize() if n == "sib" else String(NAMES.get(n, n)))
# ------------------------------------------------------------------ waiting
func wait(s: float) -> void:
	var r := clock(); var t := 0.0
	while t < s: t += float(await r.tick)
func until(f: Callable) -> void:
	var r := clock()
	while not f.call(): await r.tick
# ------------------------------------------------------------------ goals and markers
func goal(s: String) -> void: H.goal(s)
func mark(w, ic := "flag", label := "", col := UI.BRASS, route := true) -> void:
	H.blip("goal", w, ic, col, true, label, true)
	if route: H.guide(w if w is Vector3 else w.global_position, col)
func unmark() -> void:
	H.unblip("goal")
	if not H.way_mark: H.unguide()
func beacon(p: Vector3, r: float, col := UI.BRASS) -> MeshInstance3D:
	var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = r; c.bottom_radius = r; c.height = 2.4; c.cap_top = false; c.cap_bottom = false; c.radial_segments = 40; m.mesh = c; m.material_override = _beacon_mat(); m.set_instance_shader_parameter("tint", col); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; Game.world.add_child(m); m.global_position = p + Vector3(0, 1.15, 0); things.append(m); return m
static var _bm: ShaderMaterial
static func _beacon_mat() -> ShaderMaterial:
	if _bm == null: _bm = ShaderMaterial.new(); _bm.shader = load("res://shaders/beacon.gdshader")
	return _bm
func ground(p: Vector3, up := 2.0) -> Vector3: var h := Game.ray(p + Vector3(0, up, 0), p - Vector3(0, 8, 0), 1); return h.position if h.size() else Vector3(p.x, maxf(Game.world.height(p.x, p.z), -0.5) if p.y < 0.1 else p.y, p.z)
## Go somewhere. o: car (must be in it), foot, stop, ring (false = none), icon, label, any (any vehicle)
func reach(p: Vector3, r := 4.0, o := {}) -> void:
	var c := clock(); var ring: MeshInstance3D = null; mark(p, o.get("icon", "flag"), o.get("label", "")); auto_t = 0.0
	while true:
		if ring == null and o.get("ring", true) and P.global_position.distance_to(p) < 150.0: ring = beacon(ground(p), minf(r, 6.0))
		var q := P.global_position; var ok: bool = Vector2(q.x - p.x, q.z - p.z).length() < r and absf(q.y - p.y) < o.get("tall", 4.0)
		if o.has("car"): ok = ok and P.car == o.car and P.state == Player.CAR
		if o.get("any", false): ok = ok and P.state == Player.CAR
		if o.get("foot", false): ok = ok and P.state == Player.FOOT
		if o.get("stop", false): ok = ok and P.vel().length() < 1.8
		if ok: break
		if o.has("car") and P.car != o.car and P.state == Player.FOOT and is_instance_valid(o.car): H.blip("ride", o.car, "car", UI.TIDE, true, "", true)
		else: H.unblip("ride")
		if auto: _auto_go(p, o)
		await c.tick
	H.unblip("ride"); unmark()
	if ring: things.erase(ring); ring.queue_free()
	if Game.audio: Game.audio.ui("mark")
## Get into a particular car
func board(v: Vehicle, s := "") -> void:
	var c := clock(); if s: goal(s)
	if P.car == v and P.state == Player.CAR: return
	mark(v, "car", "", UI.TIDE, P.global_position.distance_to(v.global_position) > 60.0); v.locked = false; var t := 0.0
	while P.car != v or P.state != Player.CAR:
		t += float(await c.tick)
		if auto and t > 0.5: seat(v)
	unmark()
func seat(v: Vehicle) -> void:
	if P.car == v: return
	if P.seated(): P.leave_car(true)
	P.seat_i = 0; P._board(v); P.cs.disabled = true; P._sit(v)
func _auto_go(p: Vector3, o: Dictionary) -> void:
	auto_t += get_physics_process_delta_time(); var car: Vehicle = o.get("car", P.car if P.seated() else null); if auto_t < 0.4: return
	if car and P.car != car: seat(car)
	if auto == 1 or car == null or not P.seated():
		if P.seated() and not o.get("foot", false):
			if Game.world.has_ground(p):
				var was := car.global_position; car.global_position = ground(p) + Vector3(0, 0.3, 0)
				if towed and is_instance_valid(towed): towed.global_position += car.global_position - was; towed.linear_velocity = Vector3.ZERO; towed.reset_physics_interpolation()
				car.linear_velocity = Vector3.ZERO; car.angular_velocity = Vector3.ZERO; car.reset_physics_interpolation()
				if towed == null: car.global_basis = Basis(Vector3.UP, car.global_rotation.y)
			else: Game.world.prime(p)
		else:
			if P.seated(): P.leave_car(true)
			if P.state == Player.FOOT:
				if not Game.world.has_ground(p): Game.world.prime(p)
				P.warp(ground(p) + Vector3(0, 0.05, 0), P.yaw)
	else:                                             # drive there for real
		if pilot == null or pilot.path[pilot.path.size() - 1].distance_to(p) > 40.0: var w := Game.nav.route(car.global_position, p, car.global_basis.z); w.append(p); pilot = Racer.new().line(w, 6.5, 26.0)
		var u := pilot.wheel(car, get_physics_process_delta_time()); P.input.pilot = [maxf(u[0], 0.0), maxf(u[1], -u[0]), u[2]]
		if pilot.done: P.input.pilot = [0.0, 1.0, 0.0]; if car.speed < 1.0 and car.global_position.distance_to(p) > 5.0: car.global_position = ground(p) + Vector3(0, 0.4, 0); car.reset_physics_interpolation()
# ------------------------------------------------------------------ people
func look_of(n: String) -> Dictionary:
	match n:
		"tallya": return Looks.tallyman(11)
		"tallyb": return Looks.tallyman(24)
		"sib": return Looks.cast(sib())
		"mama": var d := Looks.cast("mama"); d.kind = "ped"; return d
	return Looks.cast(n)
## Stand somebody somewhere, ready for a scene
func put(n: String, p: Vector3, yaw := 0.0, clip := "idle") -> Ped:
	var o = _person(n)
	if o == null or o.dead(): o = Game.crowd.spawn(look_of(n), p, Ped.SCENE); o.set_meta("cast", n); people[n] = o; o.rig.upper()
	if o.state == Ped.RIDE: Game.crowd.unride(o, Ped.SCENE)
	if o.has_meta("sore"): o.remove_meta("sore")
	o.floor_hp = 0.0; o.keep = true; o.state = Ped.SCENE; o.act_t = 0.0; o.vel = Vector3.ZERO; o.team = "ally" if n not in ["tallya", "tallyb", "crow", "pell", "mama"] else "civ"; o.foe = null; o.talkable = n not in ["tallya", "tallyb", "crow", "pell"]; var g := ground(p); o.global_position = g; o.ground = g.y; turn(o, yaw); o.rig.play(clip, 0.25); o.reset_physics_interpolation(); return o
func gone(n: String) -> void:
	var o := _person(n); people.erase(n)
	if o: Game.crowd.remove(o)
## People are pooled: whoever answers must still be that person
func _person(n: String) -> Ped:
	var o = people.get(n)
	return o if o != null and is_instance_valid(o) and o.get_meta("cast", "") == n and Game.crowd.peds.has(o) else null
func who(n: String) -> Node3D: return P if n == "lead" else _person(n)
func turn(o: Node3D, y: float) -> void:
	if o is Ped: o.yaw = y; o.want = y; o.rotation.y = y
	else: P.yaw = y; P.want = y; P.rotation.y = y
func look_at_(o: Node3D, p: Vector3) -> void: var d := p - o.global_position; if Vector2(d.x, d.z).length() > 0.2: turn(o, atan2(d.x, d.z))
## A Tallyman. o: hp, skill, armor, calm (true = not after you yet), floor (gives up instead of dying), look
func foe(p: Vector3, gun := "", o := {}) -> Ped:
	var q: Ped = Game.crowd.spawn(o.get("look", Looks.tallyman(randi() % 99999)), ground(p), Ped.STAND); q.team = "tally"; q.keep = true; q.talkable = false; q.hp0 = o.get("hp", 70.0); q.hp = q.hp0; q.floor_hp = o.get("floor", 0.0); q.skill = o.get("skill", 0.72); q.armor = o.get("armor", 0.0); q.tag = "hostile"; q.set_meta("foe", 1); q.cash = randi_range(15, 90); if gun: q.arm(gun)
	if o.has("yaw"): turn(q, o.yaw)
	foes.append(q); H.blip("f%d" % q.get_instance_id(), q, "enemy", UI.RUST)
	if not o.get("calm", false): q.foe = P; q.state = Ped.CHASE
	return q
func is_out(q) -> bool: return not is_instance_valid(q) or not q.has_meta("foe") or q.state in [Ped.DEAD, Ped.SURRENDER] or not Game.crowd.peds.has(q) or q.has_meta("gave_up")
func beaten(L: Array, s := "", o := {}) -> void:
	var c := clock(); var t := 0.0; if s: goal(s)
	while true:
		var n := 0; for q in L: if not is_out(q): n += 1
		if L.size() > 1 and o.get("count", true): H.gauge("foes", "LEFT", str(n), -1.0, UI.RUST)
		if n == 0: break
		t += float(await c.tick)
		if auto and t > 1.0: t = 0.6; for q in L: if not is_out(q): q.damage(60.0, q.chest(), Vector3.UP, P, "bullet"); break
	H.ungauge("foes")
func rouse(L: Array) -> void: for q in L: if not is_out(q): q.foe = P; q.state = Ped.CHASE
func friend(n: String, p: Vector3, gun := "") -> Ped:
	var o := put(n, p); o.team = "ally"; o.state = Ped.FOLLOW; o.hp0 = 260.0; o.hp = 260.0; o.floor_hp = 30.0; o.skill = 1.0; if gun: o.arm(gun)
	return o
# ------------------------------------------------------------------ cars
func car(n: String, p: Vector3, yaw := 0.0, col = null, park := true) -> Vehicle:
	for o in Vehicle.live.duplicate(): if o.global_position.distance_to(p) < 4.5 and o.driver == null and (o.owner_tag == "" or o.owner_tag == "player" and o != P.car): Game.traffic.give(o)
	var v: Vehicle = Game.traffic.take(n, Transform3D(Basis(Vector3.UP, yaw), ground(p, 3.0) + Vector3(0, 0.08, 0)), Vehicle.PHYS, col); v.owner_tag = "story"; if park: v.park()
	cars.append(v); return v
func keep_alive(v: Vehicle, why: String) -> void: run.fails.append(func() -> String: return why if not is_instance_valid(v) or v.dead or v.mode == Vehicle.OFF else "")
func protect(o: Ped, why: String) -> void: run.fails.append(func() -> String: return why if not is_instance_valid(o) or o.dead() else "")
func timer(label: String, secs: float, why: String) -> void:
	var t0 := run.t
	run.fails.append(func() -> String:
		var l := secs - (run.t - t0); H.gauge("time", label, "%d:%02d" % [int(maxf(l, 0)) / 60, int(maxf(l, 0)) % 60], l / secs, UI.RUST if l < 15.0 else UI.SALT); return why if l <= 0.0 else "")
func no_timer() -> void: H.ungauge("time"); if run: run.fails = run.fails.slice(0, maxi(run.fails.size() - 1, 0))
## A lane spot near a point: [position, yaw], at the kerb
func kerb(p: Vector3, side := 0.0) -> Array: var e: Array = Game.nav.nearest_lane(Vector3(p.x, Game.world.height(p.x, p.z), p.z), Vector3.ZERO, 60.0); var d: Vector3 = e[4]; return [e[3] + Vector3(-d.z, 0, d.x) * side, atan2(d.x, d.z)]
# ------------------------------------------------------------------ towing
func hook_point(t: Vehicle) -> Vector3: return t.global_transform * Vector3(0, 0.75, t.mid_z() - t.half().y - 0.25)
func nose(v: Vehicle, back := false) -> Vector3: return v.global_transform * Vector3(0, 0.45, v.mid_z() + v.half().y * (-1.0 if back else 1.0))
func can_hook(t: Vehicle, v: Vehicle) -> int:
	var h := hook_point(t); for k in 2: if h.distance_to(nose(v, k == 1)) < 1.9 and t.speed > -3.0 and absf(t.speed) < 1.5: return k
	return -1
func hook(t: Vehicle, v: Vehicle, end := 0) -> void:
	var r := clock(); v.set_mode_(Vehicle.PHYS); v.engine = false; v.hb = false; v.freeze = true; towed = v; var from := v.global_transform; var k := 0.0; var lift := 0.42; var wb: float = v.half().y * 1.7; t.hb = true
	if Game.audio: Game.audio.at("winch", hook_point(t))
	while k < 1.0:
		k = minf(k + float(await r.tick) / 1.4, 1.0); var b := t.global_basis; var f := b.z if end == 0 else -b.z; var up := Vector3.UP; f.y = 0; f = f.normalized(); var a := asin(clampf(lift / wb, 0, 0.5)) * (1.0 if end == 0 else -1.0); var g := Basis(up.cross(f), up, f) * Basis(Vector3.RIGHT, -a); var pin := hook_point(t); var to := Transform3D(g, pin - g * Vector3(0, 0.45, v.mid_z() + v.half().y * (1.0 if end == 0 else -1.0))); v.global_transform = from.interpolate_with(to, smoothstep(0, 1, k)); v.reset_physics_interpolation()
	v.freeze = false; v.sleeping = false; v.linear_velocity = Vector3.ZERO; v.angular_velocity = Vector3.ZERO; v.set_physics_process(true); joint = PinJoint3D.new(); joint.exclude_nodes_from_collision = true; Game.world.add_child(joint); joint.global_position = hook_point(t); joint.node_a = joint.get_path_to(t); joint.node_b = joint.get_path_to(v); t.hb = false
	if Game.audio: Game.audio.at("clang", hook_point(t))
func unhook() -> void:
	if joint and is_instance_valid(joint): joint.queue_free()
	joint = null; if towed and is_instance_valid(towed) and towed.mode == Vehicle.PHYS: towed.hb = true
	towed = null
## Back up to a car and pull it onto the hook
func fetch(t: Vehicle, v: Vehicle, s: String) -> void:
	var c := clock(); goal(s); mark(v, "hook"); auto_t = 0.0; v.blink = 3
	while true:
		var k := can_hook(t, v) if P.car == t else -1
		if k >= 0:
			Game.act.spot("hook", t.global_position, 9.0, "Drop the hook", "hook", func(): job["hook"] = k, {car = true, prio = 3.0})
			if job.has("hook"): job.erase("hook"); Game.act.drop("hook"); unmark(); v.blink = 0; await hook(t, v, k); return
		else: Game.act.drop("hook")
		if auto:
			auto_t += 0.0167; if auto_t > 1.0: if P.car != t: seat(t)
			if auto_t > 1.0: var f := v.global_basis.z; t.global_transform = Transform3D(Basis(Vector3.UP, v.global_rotation.y), v.global_position + f * (v.half().y + v.mid_z() + t.half().y - t.mid_z() + 0.35) + Vector3(0, 0.1, 0)); t.linear_velocity = Vector3.ZERO; t.reset_physics_interpolation(); if auto_t > 2.0: job["hook"] = 0
		await c.tick
# ------------------------------------------------------------------ talking
## [speaker, text, clip]
func line(key: String, i: int) -> Array:
	var q: Array = script_[key][i]; var c := "%s_%d" % [key, i]; if q[0] in ["lead", "sib"] or String(q[1]).contains("{"): c += "_j" if P.who == "jude" else "_w"
	return [q[0], fill(q[1]), c]
## How a line of the story is meant (one letter, see Face.FEEL)
func feeling(key: String, i: int) -> String: var f: String = felt.story.get(key, ""); return f[i] if i < f.length() else "N"
func utter(q: Array, p: Node3D = null) -> float:
	var n: String = q[1]; var T := maxf(1.0 + n.length() * 0.058, 1.5); var near := p != null and (p == P or p.global_position.distance_to(P.global_position) < 30.0)
	if Game.audio and Game.audio.has_clip(q[2]): T = Game.audio.voice(q[2], p if near else null, not near) + 0.25
	H.say(name_of(q[0]), n, T + 0.2, Color(TINT.get(q[0], "#e8b04a"))); if p is Ped: p.speak = T - 0.2; p.last_said = Time.get_ticks_msec() * 0.001 + T
	elif p == P: mouth = T - 0.2
	return T if auto == 0 else 0.25
## Lines spoken while you play. i >= 0 picks one of several.
func talk(key: String, i := -1) -> void:
	var r := clock(); var my := randi() | 1
	while speaking != 0: await r.tick
	speaking = my; var L: Array = script_[key]
	for k in (range(L.size()) if i < 0 else [i % L.size()]):
		var q := line(key, k); var T := utter(q, who(q[0]) if q[0] == "lead" or _near(q[0]) else null); var t := 0.0
		while t < T: t += float(await r.tick)
	if speaking == my: speaking = 0
func any(key: String) -> void: talk(key, randi())
func _near(n: String) -> bool: var o := who(n); return o != null and o.global_position.distance_to(P.global_position) < 30.0
func ask(who_: String, opts: Array) -> int:
	if auto: return mini(auto_pick, opts.size() - 1)
	return await H.screens.choose(name_of(who_), opts)
# ------------------------------------------------------------------ cutscenes
## How somebody moves while saying a line, by its feeling (people/feel.json), and how the others stand there
const ACT := {"A": "talk_x talk_e", "X": "talk_x", "P": "talk_e talk_x", "F": "talk_c talk_d", "B": "talk_d talk_e", "H": "talk_d talk_b talk_e", "G": "hear_d talk_c", "K": "hear_d", "O": "hear_d", "U": "talk_e talk_d", "S": "hear_b talk_b", "C": "hear_b talk_c", "V": "talk_d talk_b", "M": "talk_c hear_b", "T": "talk_b talk_d hear_b", "W": "talk talk_c", "D": "talk_c talk hear_b", "E": "talk talk_b talk_c", "N": "talk talk_c"}
const HEAR := ["hear", "hear_c", "hear_d", "hear_b"]
## marks: name → [position, yaw, clip]. "lead" is the player. o: open (stay in the scene afterwards), still (no fade in)
func scene(key: String, marks := {}, o := {}) -> void:
	var r := clock(); if not in_scene: await _open(marks, o)
	elif marks.size(): _place(marks)
	var L: Array = script_[key]; var prev := ""
	for i in L.size():
		var q := line(key, i); var sp := who(q[0]); var li: Node3D = null
		if prev != "" and prev != q[0]: li = who(prev)
		for z in range(i + 1, L.size()): if li == null and L[z][0] != q[0]: li = who(L[z][0])
		for n in _cast(): if li == null and n != sp: li = n
		if sp: _cutto(sp, li, i, L.size(), q[1])
		var cast := _cast(); var moves: PackedStringArray = ACT.get(feeling(key, i), "talk talk_c").split(" ")
		for nr in cast.size():
			var n: Node3D = cast[nr]; var rg: Rig = n.rig
			if n == sp: rg.play(moves[(i + hash(key)) % moves.size()], 0.45, 1.0, true)
			elif not rg.clip.begins_with("hear") and rg.clip not in ["listen", "idle", "idle_b", "idle_f", "idle_old", "lean", "sit"]: rg.play(HEAR[(nr + hash(key)) % HEAR.size()], 0.6)
			rg.upper().gaze = ((sp if n != sp else li) as Node3D).global_position + Vector3(0, 1.58, 0) if (sp if n != sp else li) else Vector3.INF
			rg.feel(feeling(key, i), n != sp)
		if i == 0 and not auto: H.hint("Tap to go on. Hold to skip." if P.input.touch else "Space: next line. Hold to skip.", 3.0)
		var T := utter(q, sp); var t := 0.0; skip = false; prev = q[0]
		while t < T and not skip and not skip_all: var dt := float(await r.tick); t += dt; _drift(dt)
		if skip_all: break
	if Game.audio and Game.audio.has_method("hush"): Game.audio.hush()
	H.said = {}; if not o.get("open", false): await _shut(o)
func _cast() -> Array:
	var a := []; for n in cut.get("who", []): var o := who(n); if o: a.append(o)
	return a
func _place(marks: Dictionary) -> void:
	for n in marks:
		var m: Array = marks[n]; var clip: String = m[2] if m.size() > 2 else HEAR[(hash(n) + marks.size()) % 3]
		if n == "lead":
			if P.seated(): P.leave_car(true)
			if P.down: P.revive(P.global_position, P.yaw)
			P.state = Player.SCENE; P.velocity = Vector3.ZERO; P.aiming = false; P.act = ""; P.global_position = ground(m[0]) + Vector3(0, 0.02, 0); turn(P, m[1]); P.reset_physics_interpolation(); P.rig.position = Vector3.ZERO; P.rig.play(clip, 0.2)
		else: put(n, m[0], m[1], clip)
	cut.who = marks.keys() if not cut.has("who") else cut.who + marks.keys().filter(func(x): return not cut.who.has(x))
func _open(marks: Dictionary, o: Dictionary) -> void:
	var r := clock(); in_scene = true; skip_all = false; P.input.locked = true; P.input.clear(); cut = {side = 1.0 if randf() < 0.5 else -1.0}; H.fade(1.0, 0.3); await wait(0.35 if not auto else 0.05); H.letterbox(true); _gun = P.gun; if P.gun != "fist": P.select("fist")
	if marks.has("lead"): var m: Vector3 = marks.lead[0]; if m.distance_to(P.global_position) > 60.0 or not Game.world.has_ground(m): await Game.main.place(m, 0.0); if not is_instance_valid(r): await never
	_place(marks); _clear_around(P.global_position); Game.cam.cine = true; await wait(0.12); H.fade(0.0, 0.45)
	if o.has("hour"): Game.sky.hour = o.hour; Game.sky._sky_t = 0.0
func _shut(_o := {}) -> void:
	H.fade(1.0, 0.28); await wait(0.32 if not auto else 0.05); leave_scene(); H.fade(0.0, 0.45)
## Back to playing, whatever happened
func leave_scene() -> void:
	if not in_scene: return
	for n in _cast(): (n.rig as Rig).feel("N")
	in_scene = false; cut = {}; H.letterbox(false); Game.cam.cine = false; P.input.locked = false; P.input.clear(); mouth = 0.0
	if P.state == Player.SCENE: P.state = Player.FOOT
	P.rig.play("idle", 0.2); P.rig.upper().gaze = Vector3.INF; Game.cam.yaw = P.yaw; Game.cam.pitch = -0.12; Game.cam.at = P.global_position + Vector3(0, 1.5, 0)
	if _gun != "" and P.guns.has(_gun) and P.gun == "fist" and _gun != "fist": P.select(_gun)
func _clear_around(p: Vector3) -> void:
	for q in Game.crowd.peds.duplicate(): if not q.keep and q.global_position.distance_to(p) < 9.0 and q.state != Ped.RIDE: Game.crowd.remove(q)
func head(o: Node3D) -> Vector3: return o.rig.bone("head").origin + Vector3(0, 0.07, 0) if o.rig else o.global_position + Vector3(0, 1.6, 0)
## Pick a camera for whoever talks: wide first, then over shoulders and close-ups, always from the same side
func _cutto(sp: Node3D, li: Node3D, i: int, n: int, _s: String) -> void:
	var a := head(sp); var b: Vector3 = head(li) if li else a + Vector3(sin(sp.rotation.y), 0, cos(sp.rotation.y)) * 1.6; var d := a - b; d.y = 0; var l := maxf(d.length(), 0.6); d = d.normalized(); var s: float = cut.side; var x := Vector3.UP.cross(d) * s; var kind: int = 0 if i == 0 or (i == n - 1 and n > 5) else [1, 2, 1, 3, 2][(i + hash(sp.name)) % 5]; var pos: Vector3; var to: Vector3; var fv := 40.0
	match kind:
		0:
			var c := Vector3.ZERO; var k := _cast(); for q in k: c += head(q)
			c /= maxf(k.size(), 1); pos = c + x * (2.3 + l * 0.75) - d * 0.8 + Vector3(0, 0.12, 0); to = c - Vector3(0, 0.22, 0); fv = 46.0
		1: pos = b - d * 0.62 + x * 0.46 + Vector3(0, 0.10, 0); to = a + x * -0.10 - Vector3(0, 0.06, 0); fv = 36.0 if l < 2.4 else 30.0
		2: pos = a - d * 1.25 + x * 0.55 + Vector3(0, 0.02, 0); to = a - x * 0.10 - Vector3(0, 0.05, 0); fv = 34.0
		3: pos = a - d * 1.9 + x * 1.0 - Vector3(0, 0.30, 0); to = a - Vector3(0, 0.12, 0); fv = 38.0
	for t in 6:                                      # nothing between the lens and the face
		var h := Game.ray(to, pos, 1 | 2); if h.is_empty(): break
		if t == 2: x = -x; pos = a - d * 1.3 + x * 0.6
		elif t == 4: pos = a - d * 0.95 + x * 0.15 + Vector3(0, 0.1, 0)
		else: pos = to + (h.position - to) * 0.82
	var g := ground(pos, 0.5).y; pos.y = maxf(pos.y, g + 0.4); cut.pos = pos; cut.to = to; cut.fov = fv; cut.mv = x * 0.035 + d * (-0.02 if kind != 0 else 0.03); Game.cam.fov = fv; Game.cam.look_at_from_position(pos, to)
	for q in _cast(): (q.rig as Rig).visible = (head(q).distance_to(pos) > 0.42)
func _drift(dt: float) -> void: if cut.has("pos"): cut.pos += cut.mv * dt; Game.cam.look_at_from_position(cut.pos, cut.to); lamp(cut.to, cut.pos)
## A soft lamp beside the lens, as on a film set: at night a face has to be readable. By day it stays off
func lamp(face: Vector3, lens: Vector3, k := 0.5, side := 1.0) -> void:
	var n: float = clampf(float(Game.sky.lit) * 1.1, 0.0, 1.0) * k; if n < 0.02 or Game.fx == null: return
	var d := lens - face; d.y = 0.0; d = d.normalized(); Game.fx.light(face + d * 1.5 + d.cross(Vector3.UP) * 1.2 * side + Vector3(0, 0.5, 0), Color(1.0, 0.86, 0.68), n, 4.4, 0.2)
func shot(pos: Vector3, to: Vector3, fv := 50.0, mv := Vector3.ZERO) -> void: cut.pos = pos; cut.to = to; cut.mv = mv; Game.cam.fov = fv; Game.cam.look_at_from_position(pos, to)
func _input(e: InputEvent) -> void:
	if not in_scene or (H.screens and H.screens.open_): return
	var on: bool = (e is InputEventScreenTouch or e is InputEventMouseButton or e is InputEventJoypadButton or (e is InputEventKey and not e.echo and e.physical_keycode in [KEY_SPACE, KEY_ENTER, KEY_E])); if not on: return
	if e.pressed: press_t = Time.get_ticks_msec() * 0.001
	elif press_t > 0.0: if Time.get_ticks_msec() * 0.001 - press_t < 0.6: skip = true
	if not e.pressed: press_t = -1.0
# ------------------------------------------------------------------ sneaking
## People who walk a round and notice you. pts: places they walk between
func guard(q: Ped, pts: Array) -> void: guards.append({p = q, pts = pts, i = 0, w = randf_range(0.5, 3.0)}); q.gait = 1.15
func _watch(dt: float) -> void:
	if guards.is_empty(): return
	var see := 0.0
	for g in guards:
		var q: Ped = g.p; if is_out(q) or q.state == Ped.DOWN: continue
		if q.foe != null: if alarm or q.age - float(g.get("hit", q.age)) > 2.2: alarm = true
		if q.foe != null: g.hit = g.get("hit", q.age); continue
		if alarm: q.foe = P; q.state = Ped.CHASE; continue
		if q.state == Ped.STAND and g.pts.size() > 1:
			g.w -= dt; if g.w <= 0.0: g.w = randf_range(2.0, 5.0); g.i = (g.i + 1) % g.pts.size(); q.go(g.pts[g.i])
		var d := P.global_position - q.global_position; var l := d.length(); var far := (17.0 if not P.crouch else 9.0) * (0.8 if Game.sky.night > 0.5 else 1.0)
		if P.noise > 0.0 and l < 45.0: alarm = true
		if l < far and absf(d.y) < 4.0 and (Vector3(sin(q.yaw), 0, cos(q.yaw)).dot(d.normalized()) > 0.38 or l < 1.6) and Game.ray(q.chest() + Vector3(0, 0.35, 0), P.global_position + Vector3(0, 0.7 if P.crouch else 1.3, 0), 1 | 2 | 8).is_empty(): see = maxf(see, 1.5 - l / far)
		elif l < 5.0 and P.vel().length() > 3.4: see = maxf(see, 0.5)
	sus = clampf(sus + (see * 1.35 if see > 0.0 else -0.22) * dt, 0, 1)
	if sus > 0.02 and not alarm: H.gauge("sus", "NOTICED", "%d%%" % int(sus * 100), sus, UI.BRASS if sus < 0.6 else UI.RUST)
	else: H.ungauge("sus")
	if sus >= 1.0: alarm = true
# ------------------------------------------------------------------ racing
func circuit(pts: Array) -> PackedVector3Array:
	var o := PackedVector3Array(); var h := Vector3.ZERO
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]; var b: Vector3 = pts[i + 1]; a.y = Game.world.height(a.x, a.z); b.y = Game.world.height(b.x, b.z); if o.size(): a = o[o.size() - 1]
		var r := Game.nav.route(a, b, h); if r.size() < 2: continue
		if o.size():
			var f := 1
			while f < r.size() - 2 and r[f].distance_to(o[o.size() - 1]) < 14.0: f += 1
			r = r.slice(f)
		o.append_array(r); h = (o[o.size() - 1] - o[o.size() - 2]).normalized()
	return o
## Races through the points; returns the finishing place (1 = won). o: kinds, skill, cols, top
func race(pts: Array, n: int, o := {}) -> int:
	var c := clock(); var path := circuit(pts); var L: float = Nav.cumulate(path)[-1]; var me := Racer.new().line(path, 8.5, 70.0, true); var R: Array[Racer] = []; var kinds: Array = o.get("kinds", ["vantro", "brawler", "corvane", "vantro", "serrano"]); var dens: float = Game.traffic.density; Game.traffic.density = dens * 0.35; job["dens"] = dens; H.fade(1.0, 0.3); await wait(0.4); var car_: Vehicle = P.car
	for x in Game.traffic.cars.duplicate(): if x.v.global_position.distance_to(path[0]) < 90.0 and not x.keep: Game.traffic.give(x.v)
	for i in n + 1:
		var s := 52.0 - i * 6.5; var a := me.at(s); var d := (me.at(s + 2.0) - a).normalized(); var side := Vector3(-d.z, 0, d.x) * (1.7 if i % 2 else -1.5); var xf := Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), ground(a + side, 3.0) + Vector3(0, 0.1, 0))
		if i == n: car_.global_transform = xf; car_.linear_velocity = Vector3.ZERO; car_.angular_velocity = Vector3.ZERO; car_.reset_physics_interpolation(); Game.cam.yaw = xf.basis.get_euler().y; continue
		var v: Vehicle = Game.traffic.take(kinds[i % kinds.size()], xf, Vehicle.PHYS, Color(["#8c1c13", "#1d3a5f", "#b98a1a", "#2f5d50", "#d9d4c5"][i % 5])); v.owner_tag = "race"; v.engine = true; cars.append(v); var r := Racer.new().line(path, 7.6 + float(o.get("skill", 0.0)) * 2.4, 70.0, true); r.lane = signf(1.7 if i % 2 else -1.5) * -1.2; r.v = v; r.hold = true; r.name = Looks.FIRST_M[(i * 5 + 3) % 16]; var rc := RoadCar.new(Game.traffic, v, Game.nav.nearest_lane(xf.origin, d, 1)[0], 0.0); rc.free_road(); v.global_transform = xf; v.reset_physics_interpolation(); rc.chase = r; rc.keep = true; rc.look = Looks.tallyman(i + 40) if o.get("gang", false) else Looks.random(i * 77 + 5, "northside"); Game.traffic.cars.append(rc); r.rc = rc; R.append(r); H.blip("race%d" % i, v, "enemy", UI.RUST)
	car_.engine = true; P.input.locked = true; H.fade(0.0, 0.5); await wait(1.2)
	for k in ["3", "2", "1"]:
		H.big(k, "", 0.85, UI.BRASS); if Game.audio: Game.audio.ui("tick")
		await wait(0.9 if not auto else 0.1)
	H.big("GO", "", 1.0, UI.TIDE); if Game.audio: Game.audio.ui("go")
	P.input.locked = false; for r in R: r.hold = false
	var N := maxi(int(L / 260.0), 3); var cp := 1; var ring: MeshInstance3D = null; var t0 := c.t; var foot := 0.0; var place := 1; var done_ := 0; var ordr := []
	while cp <= N:
		var g := me.spot(L * cp / N); if ring == null: ring = beacon(ground(g, 3.0), 7.0, UI.TIDE if cp < N else UI.BRASS); mark(g, "flag", "Finish" if cp == N else "", UI.BRASS, false); H.guide(g, UI.TIDE)
		var dt := float(await c.tick); var p := P.global_position; me.track(p); done_ = 0
		if Vector2(p.x - g.x, p.z - g.z).length() < 13.0 and absf(me.s - L * cp / N) > 30.0: me.seek(L * cp / N)          # came by a short cut: the gate says how far along it is
		place = 1
		for r in R:
			var ps := r.s if not r.done else L + 50.0 - ordr.find(r); if ps > me.s: place += 1
			if r.done and not ordr.has(r): ordr.append(r); r.finish = c.t - t0
			var gap := me.s - r.s; r.k = clampf(1.0 + gap * 0.0011, 0.84, 1.09 + float(o.get("skill", 0.0)) * 0.05); r.v.boost = clampf((gap - 90.0) * 0.006, 0.0, 0.7)
		if Vector2(p.x - g.x, p.z - g.z).length() < 13.0:
			cp += 1; things.erase(ring); ring.queue_free(); ring = null; if Game.audio: Game.audio.ui("mark")
			if o.has("mid") and cp == N / 2 + 1: talk(o.mid)
			if o.has("last") and cp == N: talk(o.last)
		H.gauge("pos", "PLACE", "%d / %d" % [place, n + 1], -1.0, UI.TIDE if place == 1 else UI.SALT); H.gauge("cp", "GATE", "%d / %d" % [mini(cp, N), N], float(cp - 1) / N); H.gauge("rt", "TIME", "%d:%02d" % [int(c.t - t0) / 60, int(c.t - t0) % 60])
		foot = foot + dt if P.car != car_ else 0.0; if foot > 14.0: place = 99; break
		if auto and P.car == car_:
			if auto == 1: var w := ground(g, 3.0) + Vector3(0, 0.2, 0); car_.global_position = w; car_.reset_physics_interpolation()
			else:
				if pilot == null or pilot.path != me.path: pilot = Racer.new().line(path, 8.8, 70.0, true)
				var u := pilot.wheel(car_, dt); P.input.pilot = [maxf(u[0], 0.0), maxf(u[1], -u[0]), u[2]]
	if auto == 1: place = 1
	if auto: Game.world.prime(P.global_position)
	job["race_t"] = c.t - t0; for k in ["pos", "cp", "rt"]: H.ungauge(k)
	unmark(); P.input.pilot = []; for i in R.size(): H.unblip("race%d" % i)
	for r in R: r.k = 0.6; r.rc.chase = null; r.rc.keep = false; if is_instance_valid(r.v) and not r.v.dead: Game.traffic.abandon(r.rc)
	if ring: things.erase(ring); ring.queue_free()
	Game.traffic.density = dens; job.erase("dens"); return place
# ------------------------------------------------------------------ housekeeping, ten times a second
func _physics_process(dt: float) -> void:
	if P == null or H == null: return
	mouth -= dt; if P.rig and P.rig.mod: P.rig.mod.talk = (0.35 + 0.65 * absf(sin(Time.get_ticks_msec() * 0.017) * sin(Time.get_ticks_msec() * 0.0073))) if mouth > 0.0 else 0.0
	if press_t > 0.0 and in_scene and Time.get_ticks_msec() * 0.001 - press_t > 0.85: skip_all = true; press_t = -1.0
	for k in packs: k.step(dt)
	_watch(dt); _t -= dt; if _t > 0.0: return
	_t = 0.1
	for q in foes.duplicate():
		if not is_instance_valid(q) or q.dead() or not Game.crowd.peds.has(q):
			foes.erase(q); if is_instance_valid(q): H.unblip("f%d" % q.get_instance_id()); q.keep = false
		elif q.floor_hp > 0.0 and q.hp <= q.floor_hp + 0.1 and (q.state != Ped.DOWN or q.ragd == null): _yield(q)          # beaten on the ground counts as well: he gets up and is done with it
	if run: for f in run.fails.duplicate(): var s: String = f.call(); if s != "": _failed(s); return
func _yield(q: Ped) -> void:
	foes.erase(q); H.unblip("f%d" % q.get_instance_id()); q.set_meta("gave_up", true); q.foe = null; q.floor_hp = 1.0 if q.look.get("kind", "") == "crow" else 0.0; q.hp = 30.0; q.drop_gun(); q.tag = ""; q.rig.upper().stop(0.2)
	if q.has_meta("kneel"):
		if q.state != Ped.DOWN: q.state = Ped.SURRENDER
	else:
		q.team = "civ"; q.brave = 0.4; q.keep = false
		if q.state != Ped.DOWN: q.brave = 0.9; q.scare(P.global_position, 4.0)
func _failed(_s: String) -> void: pass
func clean() -> void:
	unhook(); guards.clear(); alarm = false; sus = 0.0; speaking = 0; for k in packs: k.stop()
	packs.clear(); for q in foes: if is_instance_valid(q): H.unblip("f%d" % q.get_instance_id()); q.keep = false; q.foe = null; q.floor_hp = 0.0; if not q.busy(): q.state = Ped.STAND
	foes.clear(); for m in things: if is_instance_valid(m): m.queue_free()
	things.clear()
	for v in cars:
		if not is_instance_valid(v) or v.mode == Vehicle.OFF or v.owner_tag not in ["story", "race"]: continue
		v.owner_tag = "" if v != P.car else "player"; v.locked = false; v.blink = 0
		if v.brain is RoadCar:
			v.brain.chase = null; v.brain.keep = false
			if not v.dead: Game.traffic.abandon(v.brain)
		elif v.driver == null: Game.traffic.parked[-v.get_instance_id()] = v
	cars.clear(); if job.has("dens"): Game.traffic.density = job.dens
	for q in folk: if is_instance_valid(q) and Game.crowd.peds.has(q): q.keep = false; q.talkable = true; if q.state == Ped.SCENE: q.state = Ped.STAND
	folk.clear()
	for n in people: var o := _person(n); if o: o.keep = false
	for g in H.gauges.keys(): H.ungauge(g)
	for b in H.blips.keys(): if b.begins_with("race") or b.begins_with("pack") or b in ["goal", "ride"]: H.unblip(b)
	unmark(); H.goal(""); Game.act.drop("hook"); Game.law.enabled = true; pilot = null; P.input.pilot = []; leave_scene()
