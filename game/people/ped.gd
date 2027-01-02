class_name Ped extends Node3D
## Anyone on foot who is not the player: passers-by, officers, gang members, named characters.
enum {WALK, STAND, WAIT, TALK, FLEE, COWER, FIGHT, SHOOT, CHASE, DOWN, DEAD, RIDE, SCENE, GOTO, SIT, SURRENDER, FOLLOW}
signal died(p: Ped, by: Object)
var rig: Rig; var look := {}; var state := WALK; var hp := 60.0; var hp0 := 60.0; var body: AnimatableBody3D; var cs: CollisionShape3D; var vel := Vector3.ZERO; var yaw := 0.0; var want := 0.0; var gait := 1.2; var walk_clip := "walk"; var idle_clip := "idle"; var age := 0.0
var hang := Vector3.INF; var hang_r := 0.0; var hang_t := 0.0
var a := -1; var b := -1; var off := 0.0; var to := Vector3.ZERO; var think := 0.0; var dist := 0.0; var phase := 0; var cd := 0.0; var fear := 0.0; var brave := 0.0; var foe: Object = null; var ground := 0.0; var gt := 0.0; var team := "civ"; var path := PackedVector3Array(); var pi := 0; var speak := 0.0; var act := ""; var act_t := 0.0; var gun := ""; var gun_node: Node3D; var ammo := 0; var burst := 0; var seat_v: Vehicle; var keep := false; var home := Vector3.INF; var wary := 0.0; var last_said := -99.0; var hurt_t := 0.0; var aim_acc := 0.0; var cash := 0; var talkable := true; var tag := ""; var cover := Vector3.INF; var stuck := 0.0; var tight := 0.0; var dodge := 0.0; var dodge_t := 0.0; var trail := PackedVector3Array(); var ti := 0; var trail_t := 0.0; var on_done := Callable(); var gaze_t := 0.0; var greet := false; var melee := ""; var armor := 0.0; var skill := 1.0; var ragd: Object = null; var los := false; var los_t := 0.0; var seen_t := 0.0; var move_t := 0.0; var spot := Vector3.INF; var duck := 0.0; var reload_t := 0.0; var hit_t := 0.0; var swing := ""; var _low := false; var floor_hp := 0.0; var post := Vector3.INF
## room = number of the shop this person belongs to at the moment (world/rooms.gd), snug = takes corners closely, stool = sits higher than a chair
var room := -1; var snug := false; var stool := false
## stall = the market stall whose owner this is (people/crowd.gd)
var stall := ""
## mo = a whole-body clip that has the say (a blow, a reaction), mo_w = extra speed that carries a blow to its target; daze = out on the feet; lie_t = still on the ground
var mo := ""; var mo_t := 0.0; var mo_w := 0.0; var mo_len := 0.0; var striking := false; var mark: Node3D; var daze := 0.0; var dazed_at := -99.0; var poise := 0.0; var lie_t := 0.0; var lame := false; var gutshot := false; var hurt_at := -99.0; var run_: Array = []; var drip_at := Vector3.INF; var circle := 0.0
func _init() -> void:
	body = AnimatableBody3D.new(); body.sync_to_physics = false; body.collision_layer = 4; body.collision_mask = 0; cs = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.27; c.height = 1.74; cs.shape = c; cs.position.y = 0.88; body.add_child(cs); add_child(body); body.set_meta("ped", self)
func setup(lk: Dictionary, p: Vector3, st := WALK) -> Ped:
	look = lk
	if rig == null: rig = Rig.new(lk); add_child(rig)
	else: rig.dress(lk); rig.sk.reset_bone_poses()
	var r := RandomNumberGenerator.new(); r.seed = int(lk.get("seed", 1)) + 5; hp0 = 60.0; hp = hp0; state = st; team = "civ"; brave = r.randf(); gait = r.randf_range(0.92, 1.22) * (0.8 if lk.old else 1.0); foe = null; fear = 0; room = -1; snug = false; out = Vector3.INF; stool = false; stall = ""; brolly = ["brolly", "brolly", "brolly_b", "brolly_r", "brolly_g", "", "", ""][r.randi() % (6 if lk.old else 8)]; if thing_n and is_instance_valid(thing_n): thing_n.queue_free()
	thing_n = null; thing = ""; rig.grasp = ["", ""]; vel = Vector3.ZERO; age = 0; hang = Vector3.INF; hang_t = 0.0; think = r.randf() * 0.3; gun = ""; ammo = 0; act = ""; keep = false; tag = ""; on_done = Callable(); home = Vector3.INF; talkable = true; path.clear(); trail.clear(); dodge_t = 0.0; tight = 0.0; stuck = 0.0; dist = 0.0; wary = 0; armor = 0; skill = 1.0; cash = r.randi_range(4, 60) + (r.randi_range(40, 180) if "suit_m" in lk.parts or "blazer_f" in lk.parts else 0); melee = ""; ragd = null; seat_v = null; greet = false; cd = 0; los = false; los_t = 0; seen_t = 0; move_t = 0; spot = Vector3.INF; duck = 0; reload_t = 0; swing = ""; burst = 0; aim_acc = 0; cover = Vector3.INF; floor_hp = 0.0; post = Vector3.INF; mo = ""; striking = false; mark = null; daze = 0.0; dazed_at = -99.0; poise = 0.0; lie_t = 0.0; lame = false; gutshot = false; hurt_at = -99.0; run_ = []; drip_at = Vector3.INF; circle = 0.0; hurt_t = 0.0; guard_t = 0.0; remove_meta("foe"); remove_meta("cast"); remove_meta("breaker"); remove_meta("gave_up"); remove_meta("kneel"); remove_meta("talk"); remove_meta("sore")
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
	var f: bool = lk.sex == 0; walk_clip = "walk_old" if lk.old else (["walk_f", "walk_c", "walk_f"][r.randi() % 3] if f else ["walk", "walk_b", "walk_c", "walk"][r.randi() % 4]); idle_clip = "idle_old" if lk.old else (["idle", "idle_f"][r.randi() % 2] if f else ["idle", "idle_b", "idle_c"][r.randi() % 3]); global_position = p; ground = p.y; yaw = r.randf() * TAU; want = yaw; rotation.y = yaw; visible = true; process_mode = Node.PROCESS_MODE_INHERIT; solid(); rig.fx(); rig.rotation = Vector3.ZERO; rig.position = Vector3.ZERO
	if rig.mod: rig.mod.w = 0.0; rig.mod.want = 0.0; rig.mod.gaze = Vector3.INF
	rig.play(idle_clip if st != WALK else walk_clip, 0.0); rig.seek(r.randf() * 0.9); rig.anew(); fresh_ = true; reset_physics_interpolation(); return self
var fresh_ := false          # just put here: whoever did it may still have turned them afterwards
## Becomes solid again two physics steps after being put somewhere: a body that is moved while solid strikes everything near it with the speed of the jump
func solid() -> void: cs.disabled = true; solid_in = 3
var solid_in := 0
## What the hands hold follows what somebody does: a telephone, a cup, a cigarette, and an umbrella as soon as it rains
var thing := ""; var thing_n: BoneAttachment3D; var brolly := ""; var _tt := 0.0
func _things(dt: float, d: float) -> void:
	_tt -= dt
	if _tt > 0.0: return
	_tt = 0.25; var want_ := ""
	if d < 46.0 and gun == "" and state in [WALK, GOTO, WAIT, STAND, TALK, SIT]:
		var c_ := rig.clip if state == SIT else act
		if c_ in ["phone", "text", "smoke", "drink", "sit_phone"]: want_ = c_
		elif state != SIT and wet() and brolly: want_ = brolly
	if want_ == "phone" and rig.mod and rig.mod.clip == "m_idle-talkingphone": want_ = rig.mod.clip
	if want_ == thing: return
	if thing_n and is_instance_valid(thing_n):
		if state in [FLEE, COWER, FIGHT, DOWN, DEAD, SURRENDER] and thing != "": _spill()
		else: thing_n.queue_free()
	thing_n = null; thing = want_; rig.grasp = ["", ""]
	if want_ != "": thing_n = Game.arms.give(rig, want_)
## Whoever gets a fright lets go of it: it falls, tips over and stays there for a while
func _spill() -> void:
	var o: Node3D = thing_n.get_child(0); var T := o.global_transform; thing_n.remove_child(o); thing_n.queue_free(); Game.world.add_child(o); o.global_transform = T; o.reset_physics_interpolation(); var big := thing.begins_with("brolly"); var y := ground + (0.40 if big else 0.02); var q := Quaternion(Vector3(cos(yaw), 0, -sin(yaw)), 1.9 if big else 1.4) * T.basis.orthonormalized().get_rotation_quaternion(); var p1 := Vector3(T.origin.x + vel.x * 0.2, y, T.origin.z + vel.z * 0.2)
	var tw := o.create_tween(); tw.set_parallel(); tw.tween_property(o, "global_position", p1, 0.55 if big else 0.42).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); tw.tween_property(o, "quaternion", q, 0.6 if big else 0.42); tw.set_parallel(false); tw.tween_interval(14.0); tw.tween_callback(o.queue_free)
## Out in the rain
func wet() -> bool: return Game.sky.rain > 0.2 and room < 0 and not snug
func retire() -> void: visible = false; process_mode = Node.PROCESS_MODE_DISABLED; cs.disabled = true; solid_in = 0; state = STAND; position.y = -400
func sit(b: Transform3D) -> void:
	state = SIT; var side := (randf() - 0.5) * 0.7; global_position = b * Vector3(side, 0, 0.05); yaw = atan2(b.basis.z.x, b.basis.z.z); want = yaw; rotation.y = yaw; ground = global_position.y; rig.play(["sit", "sit_b", "sit_phone"][randi() % 3], 0.0); reset_physics_interpolation()
func chat(o: Ped, clip: String) -> void:
	state = TALK; act = clip; var d := o.global_position - global_position; yaw = atan2(d.x, d.z); want = yaw; rotation.y = yaw; rig.play(clip, 0.0); wary = 30.0
func dead() -> bool: return state == DEAD
func hurting() -> bool: return lame or hp < hp0 * 0.35
func busy() -> bool: return state in [DOWN, DEAD, RIDE, SCENE]
func chest() -> Vector3: return global_position + Vector3(0, 1.25 if state != COWER and not _low else (0.6 if state == COWER else 0.85), 0)
## what comes out of the throat before, or instead of, words: [cry, how often]
const CRY := {"scream": ["yell", 0.55], "help": ["yell", 0.25], "pain": ["ow", 0.55], "shot": ["ow", 0.5], "die": ["die", 0.72], "moan": ["ugh", 0.35]}
func say(kind: String, force := false) -> void:
	var now := Time.get_ticks_msec() * 0.001
	if now - last_said < 2.5 and not force:
		if kind in ["pain", "shot"] and Game.audio: Game.audio.cry(self, "ugh", 0.55)
		return
	last_said = now
	if CRY.has(kind) and Game.audio and randf() < CRY[kind][1]:
		var n: float = Game.audio.cry(self, CRY[kind][0], 0.0)
		if n > 0.0: speak = n; return
	tell(Lines.pick(kind, look))
func hushed() -> float: return Time.get_ticks_msec() * 0.001 - last_said
## Say one particular line: [text, clip name]
func tell(q: Array, secs := 0.0) -> float:
	if q[0] == "": return 0.0
	var n: float = 0.9 + String(q[0]).length() * 0.055; if Game.audio: n = maxf(Game.audio.voice(q[1], self), 0.0) + 0.3 if Game.audio.has_clip(q[1]) else n
	n = maxf(n, secs); speak = n; if Game.hud and dist < 14.0: Game.hud.speak(self, q[0], n + 0.5)
	return n
func start_walk(i: int) -> void:
	var q: Vector3 = Game.nav.g.walk[i]
	if Vector2(q.x - global_position.x, q.z - global_position.z).length() > 2.0: go(q, false, start_walk.bind(i)); return       # get to the pavement first, by a way that exists
	a = i; b = -1; state = WALK; _next()
func _next() -> void:
	var g: CityGraph = Game.nav.g; var ed: Array = Game.nav.wadj.get(b if b >= 0 else a, []); var from := a; if b >= 0: a = b
	if ed.is_empty(): b = a; return
	var best = null; var bs := -9.0; var h := (g.walk[a] - g.walk[from]).normalized() if from != a else Vector3(sin(yaw), 0, cos(yaw))
	for e in ed:
		if e[0] == from and ed.size() > 1: continue
		var s := (g.walk[e[0]] - g.walk[a]).normalized().dot(h) * 1.1 + randf() * 1.3 - (0.55 if e[1] else 0.0); if s > bs: bs = s; best = e
	if best == null: best = ed[0]
	b = best[0]; phase = int(best[2]) if best[1] else -1; lane = best[3]; _aim_at()
func _aim_at() -> void: var g: CityGraph = Game.nav.g; var d := g.walk[b] - g.walk[a]; to = g.walk[b] + Vector3.UP.cross(d.normalized()) * (clampf(off, -lane.x, lane.y) if lane.x + lane.y > 0.0 else (lane.y - lane.x) * 0.5)
var lane := Vector2(0.9, 0.9)          # how far to either side of the way there is room for a body
func go(p: Vector3, run := false, done := Callable()) -> void:
	state = GOTO; on_done = done; gait = 3.4 if run else 1.25; path = PackedVector3Array([p]) if clear_to(p) else _route(p); if path.is_empty() or path[-1].distance_to(p) > 0.4: path.append(p)
	pi = 0
func _route(p: Vector3) -> PackedVector3Array:
	var W := Game.rooms; if W and dist < 60.0 and (W.at(global_position) or W.at(p)): return W.route(global_position, p)
	return Game.nav.walk_route(global_position, p)
## Wander about inside a circle: stroll to a spot, linger, stroll on
func roam(c: Vector3, r: float) -> void:
	hang = c; hang_r = r; var g := gait
	for t in 6:
		var a_ := randf() * TAU; var p := c + Vector3(cos(a_), 0, sin(a_)) * sqrt(randf()) * r; p.y = global_position.y
		if p.distance_to(global_position) < 2.5 or not clear_to(p): continue
		go(p, false, linger); gait = g if g > 0.4 and g < 1.8 else 1.15; return
	linger()
func linger() -> void:
	if hang == Vector3.INF: return
	state = STAND; act = ["idle", "idle_b", "phone", "text", "smoke", "idle_f"][randi() % 6]; hang_t = randf_range(4.0, 16.0)
func clear_to(p: Vector3) -> bool: var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 0.8, 0), p + Vector3(0, 0.8, 0), 1 | 2); return get_world_3d().direct_space_state.intersect_ray(q).is_empty()
func _steer(p: Vector3, sp: float, dt: float) -> float:
	var d := p - global_position; d.y = 0; var l := d.length()
	if state in [CHASE, FIGHT, SHOOT, FOLLOW]: d = _way(p, dt) - global_position; d.y = 0
	if d.length() > 0.05: want = atan2(d.x, d.z)
	if dodge_t > 0.0: dodge_t -= dt; want += dodge * 1.15
	if core: wish = Vector3(sin(want), 0, cos(want)) * minf(sp, l * 2.6); return l
	vel = vel.lerp(Vector3(sin(want), 0, cos(want)) * minf(sp, l * 5.0), 1.0 - exp(-7.0 * dt)); return l
var wish := Vector3.ZERO; var core := false
## Coming out of a painted door: the spot on the pavement before it. Until it is reached this body stands inside the house and may go nowhere else
var out := Vector3.INF
## Where to head right now to end up at p: straight there when nothing is in between, else round the houses along the pavements
var cornering := 0.9
func _way(p: Vector3, dt: float) -> Vector3:
	trail_t -= dt
	if trail_t <= 0.0:
		trail_t = randf_range(0.4, 0.6)
		if global_position.distance_to(p) < 1.7 or clear_to(p): trail.clear()
		elif trail.is_empty() or ti >= trail.size() or trail[-1].distance_to(p) > 9.0:
			trail = _route(p); ti = 0; cornering = 0.36 if Game.rooms and (Game.rooms.at(global_position, 0.8) or Game.rooms.at(p, 0.8)) else 0.9
			for k in 4: if ti + 1 < trail.size() and clear_to(trail[ti + 1]): ti += 1
	while ti < trail.size() and Vector2(trail[ti].x - global_position.x, trail[ti].z - global_position.z).length() < cornering: ti += 1
	return trail[ti] if ti < trail.size() else p
## Moves by d the way a body does: stops at walls, cars and fixed things and slides along them
func _shove(d: Vector3) -> void:
	var c: Crowd = Game.crowd; if c == null or dist > 75.0: global_position += d; return
	var at := global_position; var l := d.length(); var m := c.mp; var r := c.mr; var rid := c.feel.get_rid()
	for k in 3:
		m.from = Transform3D(Basis(), at); m.motion = d
		if not PhysicsServer3D.body_test_motion(rid, m, r): at += d; break
		at += r.get_travel(); var n := r.get_collision_normal(); n.y = 0.0
		if n.length_squared() < 0.02: break
		n = n.normalized(); var rest := r.get_remainder(); d = rest.slide(n); d.y = 0.0
		if d.length() < rest.length() * 0.3 and dodge_t <= 0.0:              # head-on: turn to the side that is open
			var t := Vector3(-n.z, 0, n.x); var ok := clear_to(at + t * 1.8); dodge_t = 0.5
			if ok != clear_to(at - t * 1.8): dodge = 1.0 if ok else -1.0
			elif dodge == 0.0: dodge = 1.0 if randf() < 0.5 else -1.0
		if d.length_squared() < 1e-7: break
	at.y = global_position.y; var mv := (at - global_position).limit_length(l + 0.02); at = global_position + mv          # out of something solid step by step, not in one leap
	if mv.length_squared() > 1e-8:                                                        # a plinth or sill lifts the feeler over itself and into the wall: the middle of a body never comes nearer than 20 cm to a wall it moves towards
		var o := global_position + Vector3(0, 0.85, 0); var h: Dictionary = Game.ray(o, o + mv + mv.normalized() * 0.2, 1)
		if h.size() and absf(h.normal.y) < 0.6:
			mv = mv.slide(Vector3(h.normal.x, 0.0, h.normal.z).normalized()); mv.y = 0.0
			if mv.length_squared() < 1e-8 or Game.ray(o, o + mv + mv.normalized() * 0.2, 1).size(): mv = Vector3.ZERO
			at = global_position + mv
	var went := Vector2(mv.x, mv.z).length(); global_position = at; stuck = stuck + get_physics_process_delta_time() if went < l * 0.3 else maxf(stuck - 0.01, 0.0)
func _physics_process(dt: float) -> void:
	age += dt; think -= dt; cd -= dt; hurt_t -= dt; speak -= dt; wary -= dt; var P = Game.player
	if solid_in > 0:
		solid_in -= 1
		if solid_in == 0 and state != DEAD and state != RIDE and rig.get_parent() == self: cs.disabled = false
	if state == DEAD or state == RIDE: return
	if state == DOWN: _down(dt); return
	poise -= dt; daze -= dt
	if guard_t > 0.0:
		guard_t -= dt
		if guard_t < 0.6 and rig.mod and rig.mod.clip == "block": rig.mod.stop(0.2)
	if mo != "" and state != SCENE: _motion(dt); return
	if state == SIT:
		if think <= 0.0: think = 0.3; _think()
		return
	if state != SCENE:
		if think <= 0.0: think = 0.22 + randf() * 0.06; _think()
		_move(dt)
	elif act_t > 0.0:
		act_t -= dt
		if act_t <= 0.0: _finish()
# ------------------------------------------------------------------ whole-body moves: blows, reactions, lying on the ground
func perform(c: String, secs := 0.0, fade := 0.07) -> void: mo = c; mo_t = 0.0; mo_len = secs if secs > 0.0 else Rig.length(c); striking = false; rig.play(c, fade, 1.0, true)
## Throws a blow at somebody; it lands when the clip says so, if they are still there
func strike(c: String, at: Node3D) -> void:
	var d := Brawl.spot(at, global_position) - global_position; d.y = 0.0; want = atan2(d.x, d.z); perform(c); striking = true; mark = at; mo_w = Brawl.warp(c, d.length()); vel = Vector3.ZERO; rig.upper().stop(0.06)
	if Game.audio:
		Game.audio.at("whoosh", chest(), 1.0 if gun != "" else -2.0, 0.8 if gun != "" else randf_range(0.95, 1.15))
		if randf() < [0.2, 0.4, 0.75][Brawl.weight(c)]: Game.audio.cry(self, "effort", 0.8)
func _motion(dt: float) -> void:
	if rig.stop_t > 0.0: return
	var t1 := mo_t + dt; var h := Rig.hit_at(mo) if striking else 99.0; var d := rig.way_step(mo, mo_t, t1, yaw)
	if striking and mo_t < h: d += Vector3(sin(yaw), 0, cos(yaw)) * mo_w * dt; yaw = lerp_angle(yaw, want, 1.0 - exp(-14.0 * dt))
	else: want = yaw
	d = Brawl.room(self, mark if striking else (foe if is_instance_valid(foe) and foe is Node3D else null), d, mo)
	if d.length_squared() > 1e-8:
		_shove(d); gt -= dt
		if gt <= 0.0: gt = 0.07; _ground()
	vel = Vector3.ZERO; global_position.y = lerpf(global_position.y, ground, 1.0 - exp(-14.0 * dt)); rotation.y = yaw
	if striking and mo_t < h and t1 >= h: _connect()
	mo_t = t1
	if mo_t < mo_len - 0.04: return
	striking = false; mo = ""
	if daze > 0.3: perform("stun", daze, 0.25); daze = mo_len          # out on the feet
func _connect() -> void:
	if not is_instance_valid(mark) or Brawl.lying(mark) != (Brawl.zone(mo) == "floor"): return
	var d := Brawl.spot(mark, global_position) - global_position; var f := Vector3(sin(yaw), 0, cos(yaw)); var y := absf(d.y); d.y = 0.0; var l := d.length()
	if y > 1.3 or l > Rig.reach(mo) + 0.45 or l > 0.3 and d.normalized().dot(f) < 0.3: return
	Brawl.land(self, mark, mo, f, float(Game.arms.INFO[gun].dmg) * 0.55 if gun != "" else float(Brawl.BLOW[mo][0]) * 0.85 * clampf(skill, 0.7, 1.3))
var guard_t := 0.0
## Catches a blow on the forearms (only those who can fight, and never two heavy ones in a row)
func wards(c: String) -> bool: return state == FIGHT and mo == "" and gun == "" and daze <= 0.0 and guard_t <= 0.0 and Brawl.zone(c) == "head" and Brawl.weight(c) < 2 and randf() < clampf((skill - 0.75) * 0.55 + 0.06, 0.0, 0.4)
func guarded(n: float, c: String, by: Object) -> void:
	guard_t = 1.1; hp = maxf(hp - n * 0.12, floor_hp + 1.0); foe = by; cd = minf(cd, 0.45); rig.upper().play("block", 0.05, false); rig.mod.jolt(Vector3(0, 0, -1), 0.4 + 0.2 * Brawl.weight(c)); vel = -Vector3(sin(yaw), 0, cos(yaw)) * 0.8
## Lying there: holding the wound, dragging yourself away, or getting back up
func _down(dt: float) -> void:
	if ragd != null: return                                        # still falling
	match act:
		"lie", "crawl":
			lie_t -= dt
			if act == "crawl":
				var P: Node3D = foe if is_instance_valid(foe) and foe is Node3D else Game.player; var w := global_position - P.global_position; want = atan2(w.x, w.z); yaw = rotate_toward(yaw, want, 0.7 * dt); rotation.y = yaw; _shove(Vector3(sin(yaw), 0, cos(yaw)) * 0.40 * dt); gt -= dt
				if gt <= 0.0: gt = 0.12; _ground()
				global_position.y = lerpf(global_position.y, ground, 1.0 - exp(-10.0 * dt))
				if Game.fx and rig.wounds.size() and (drip_at == Vector3.INF or drip_at.distance_to(global_position) > 0.34): drip_at = global_position; Game.fx.smear(global_position, yaw)
			if speak <= 0.0 and randf() < dt * 0.35: say("beg" if act == "crawl" or Game.player.global_position.distance_to(global_position) < 3.0 else "moan")
			if lie_t <= 0.0: _rise()
		"up":
			act_t -= dt
			if act_t <= 0.0: act = ""; state = STAND; Ragdoll.arrive(self); Game.crowd.recovered(self)
		_: act = "up"; act_t = Rig.length("up_back") - 0.2; rig.play("up_back", 0.1, 1.0, true)
func _rise() -> void:
	var c := "up_front" if act == "crawl" else "up_back"; Ragdoll.change(self, c); act = "up"; act_t = Rig.length(c) - 0.15
## What a fallen person does once the body has come to rest: the clip to melt into
func down_clip(back: bool) -> String:
	var k := hp / hp0; var q := 1.0 if team == "civ" else 0.5
	if back and (k < 0.75 or randf() < 0.4): act = "lie"; lie_t = randf_range(1.1, 2.4) * (1.7 - k) * q; return "lie_hurt"
	if not back and k < 0.5 and (team == "civ" or randf() < 0.4): act = "crawl"; lie_t = randf_range(3.0, 6.0) * q; drip_at = Vector3.INF; return "crawl"
	var c := "up_back" if back else "up_front"; act = "up"; act_t = Rig.length(c) - 0.15; return c
func _finish() -> void:
	var c := on_done; on_done = Callable()
	if c.is_valid(): c.call()
func _move(dt: float) -> void:
	var sp := 0.0; core = rig.core != null and dist < 90.0; wish = Vector3.ZERO
	match state:
		WALK:
			if b >= 0 and (_steer(to, gait * (1.32 if brolly == "" and wet() else 1.0), dt) < 0.55 or a >= 0 and a != b and (Game.nav.g.walk[b] - Game.nav.g.walk[a]).dot(to - global_position) < 0.0):
				_next()
				if phase >= 0 and not _may_cross(): state = WAIT
		WAIT:
			if not core: vel = vel.lerp(Vector3.ZERO, 0.2)
			if _may_cross(): state = WALK
		STAND, TALK, SURRENDER, COWER:
			if not core: vel = vel.lerp(Vector3.ZERO, 1.0 - exp(-9.0 * dt))
			if state == STAND and hang != Vector3.INF and foe == null and fear <= 0.0:
				hang_t -= dt
				if hang_t <= 0.0: act = ""; roam(hang, hang_r)
		FLEE:
			if pi < path.size():
				if _steer(path[pi], 4.3 * clampf(gait, 0.8, 1.1) if not (hurting() or gutshot) else 1.25, dt) < (0.9 if not snug else 0.4): pi += 1
			elif not core: vel = vel.lerp(Vector3.ZERO, 1.0 - exp(-6.0 * dt))
		GOTO:
			if pi < path.size():
				if _steer(path[pi], gait, dt) < (0.35 if pi == path.size() - 1 else (0.9 if not snug else 0.3)): pi += 1
			else:
				state = STAND; if not core: vel = Vector3.ZERO
				_finish()
		CHASE, FIGHT, SHOOT, FOLLOW: _combat(dt)
	if core:
		if hurt_t > 0.0: wish *= 0.4
		rig.core.put(rig.k, Moves.ACC, 0.62 if wish.length_squared() < 4.5 and vel.length_squared() < 4.5 else 1.0); rig.state(vel, yaw); var q := rig.drive(dt, wish, want); vel = Vector3(q.x, 0.0, q.y); yaw = q.z
	elif hurt_t > 0.0: vel *= 0.6
	if vel.length_squared() > 0.004:
		gt -= dt; tight -= dt
		var p0 := global_position
		if out != Vector3.INF and Vector2(out.x - p0.x, out.z - p0.z).length() < 0.7: out = Vector3.INF; if state == FLEE: snug = false
		if state == WALK and tight <= 0.0: global_position += Vector3(vel.x, 0, vel.z) * dt
		else:
			_shove(Vector3(vel.x, 0, vel.z) * dt)
			if core: var v0 := vel.length(); vel = (global_position - p0) / dt; vel.y = 0.0; vel = vel.limit_length(v0)                  # what a wall left of it: being pushed out of one adds no speed
		if gt <= 0.0: gt = 0.07 if dist < 40.0 else 0.2; _ground()
	global_position.y = lerpf(global_position.y, ground, 1.0 - exp(-14.0 * dt)); rotation.y = yaw
	if not core: yaw = lerp_angle(yaw, want, 1.0 - exp(-8.0 * dt)); rotation.y = yaw
func _ground() -> void:
	var w: CityWorld = Game.world; var p := global_position; var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.75, 0), p - Vector3(0, 1.6, 0), 1); var h := get_world_3d().direct_space_state.intersect_ray(q); ground = h.position.y if h.size() else w.height(p.x, p.z)
func _may_cross() -> bool:
	if phase < 0: return true
	var t := Nav.light_t(Game.world.sky.clock, phase % 100, phase / 100); return t > 19.5 and t < 33.0
func _think() -> void:
	var P = Game.player; if P == null: return
	var near: float = global_position.distance_to(P.global_position)
	if state == WALK and dist < 60.0 and vel.length_squared() > 0.1:                # something in the way: step round it
		var f := vel.normalized(); var o := global_position + Vector3(0, 0.55, 0); var h := Game.ray(o, o + f * 1.5, 1 | 2 | 8)
		if h.size():
			tight = 1.0
			if dodge_t <= 0.0: var n: Vector3 = h.normal; dodge = 1.0 if Vector3.UP.cross(f).dot(n) >= 0.0 else -1.0; dodge_t = 0.55
	match state:
		WALK, STAND, WAIT, TALK, SIT:
			if near < 5.0 and P.scary() and team == "civ" and fear <= 0.0: scare(P.global_position, 1.0)
			elif near < 2.2 and P.vel().length() > 3.2 and wary <= 0.0 and P.on_foot(): wary = 6.0; say("bump")
			gaze_t -= 0.25
			if near < 6.0 and dist < 14.0 and rig.lod == 0 and P.on_foot(): rig.upper().gaze = P.eye(); gaze_t = 1.0
			elif rig.mod and gaze_t <= 0.0: rig.mod.gaze = Vector3.INF
		FLEE:
			fear -= 0.25
			if fear <= 0.0: state = STAND; Game.crowd.recovered(self)
			elif pi >= path.size() or stuck > 0.8: _flee_from(home if home != Vector3.INF else P.global_position)
		COWER:
			fear -= 0.25
			if fear <= 0.0: state = STAND; Game.crowd.recovered(self)
func scare(at: Vector3, k := 1.0) -> void:
	if busy() or team != "civ" or state == SURRENDER: return
	if tag == "keeper" and room >= 0 and Game.rooms: Game.rooms.spook(self, at); return
	var first := fear <= 0.0; fear = maxf(fear, randf_range(6, 12) * k); home = at
	if first: say("scream" if randf() < 0.6 else "help")
	if brave < 0.22 and k >= 1.0 and out == Vector3.INF: state = COWER; vel = Vector3.ZERO
	elif room >= 0 and Game.rooms and Game.rooms.escape(self, at): pass
	else: state = FLEE; _flee_from(at)
## Runs along the pavements, at every corner the way that leads further from the trouble
func _flee_from(at: Vector3) -> void:
	if room >= 0 and Game.rooms and Game.rooms.escape(self, at): return
	var nv: Nav = Game.nav; var g: CityGraph = nv.g; var p := global_position; stuck = 0.0; path.clear(); pi = 0; var cur := -1; var bs := -1e9
	if out != Vector3.INF: path.append(out); cur = nv.near_walk(out, 2)                          # first of all out of the door
	if cur < 0: for i in nv.walks_in(p, 0.0, 17.0): var q := g.walk[i]; var sc := q.distance_to(at) * 0.7 - q.distance_to(p) + randf() * 2.0; if sc > bs and clear_to(q): bs = sc; cur = i
	if cur < 0: cur = nv.near_walk(p, 2)
	if cur < 0: var d := (p - at); d.y = 0.0; path.append(p + d.normalized() * 18.0); return
	var was := -1
	for k in 7:
		path.append(g.walk[cur] + Vector3(randf_range(-0.6, 0.6), 0, randf_range(-0.6, 0.6))); var best := -1; bs = -1e9
		for e in nv.wadj.get(cur, []):
			if e[0] == was: continue
			var sc := g.walk[e[0]].distance_to(at) + randf() * 5.0 - (4.0 if e[1] else 0.0); if sc > bs: bs = sc; best = e[0]
		if best < 0: break
		was = cur; cur = best
	a = cur; b = cur
func _combat(_dt: float) -> void: if Game.law: Game.law.fighter(self, _dt)
# ------------------------------------------------------------------ getting hurt
## head = 2.6x, arms and legs less. by = who did it; push = velocity given to the body when it goes down; blow = the clip of a blow with fist, boot or bar
func damage(n: float, at: Vector3, push: Vector3, by: Object = null, how := "bullet", blow := "") -> void:
	if state == DEAD or state == RIDE and how != "blast": return
	var k := 1.0; var part := ""
	if how == "bullet" and dist < 70.0:
		part = rig.wound_at(at, randf_range(0.028, 0.045), 1)
		if part in ["head", "jaw", "neck"]: k = 2.6
		elif part.get_slice("_", 0) in ["uarm", "farm", "hand", "calf", "foot"]: k = 0.65
	elif how == "bullet" and at.y > global_position.y + 1.5: k = 2.6
	if armor > 0.0: var c := minf(armor, n * k * 0.7); armor -= c; n = maxf(n * k - c, 1.0); k = 1.0
	hp = maxf(hp - n * k, floor_hp); hurt_at = age
	if how == "bullet" and Game.fx:
		Game.fx.gore(at, push, 2.4 if k > 2.0 else 1.1)
		if Game.audio: Game.audio.at("gore", at, 0.0 if k > 2.0 else -5.0, 1.0 if k > 2.0 else 1.15)
	elif Brawl.has(blow):
		var bat: bool = Brawl.BLOW[blow][4] == "bat"
		if Brawl.zone(blow) != "gut" and (hp < hp0 * 0.78 or bat): rig.wound("head", Vector3(randf_range(-0.045, 0.045), randf_range(0.02, 0.13), 0.085), randf_range(0.035, 0.055) * (1.35 if bat else 1.0), 0, 3.0)
	elif how in ["car", "blast"]: for i in 3: rig.wound(["head", "spine2", "spine3", "thigh_l", "thigh_r", "farm_l", "calf_r"][randi() % 7], Vector3(randf_range(-0.05, 0.05), randf_range(-0.08, 0.10), randf_range(-0.09, 0.09)), randf_range(0.05, 0.10), 0, 2.0)
	rig.fx(0.0, clampf(0.60 - hp / hp0, 0.0, 0.40), 1.0 if how == "blast" or how == "fire" else 0.0)
	if by == Game.player and Game.law: Game.law.crime("assault" if hp > 0 else "kill", global_position, self)
	if by == Game.player and Game.hud and how in ["bullet", "blunt", "blade", "blast"]: Game.hud.hitmark(hp <= 0.0)
	if by == Game.player and hp > 0.0:
		if room >= 0 and Game.rooms: Game.rooms.hurt(self)
		if has_meta("sore"): var c: Callable = get_meta("sore"); c.call(self)
	var l := Basis(Vector3.UP, -yaw) * Vector3(push.x, 0, push.z).normalized() if push.length() > 0.05 else Vector3(0, 0, -1)
	if hp <= 0.0: die(push * (1.2 if blow != "" else 1.0), by)
	elif state == DOWN:
		rig.upper().jolt(l, 0.7); lie_t = maxf(lie_t, minf(lie_t + 0.7, 2.6)); say("shot" if how == "bullet" else "pain")
		if ragd is Ragdoll: ragd.kick(at, push * 1.2)
	elif how in ["car", "blast"] or blow == "" and push.length() > 5.0: knock(push)
	elif state != RIDE and state != SCENE:
		say("shot" if how == "bullet" else "pain"); hurt_t = 0.35
		if blow != "": _reel(blow, push, l)
		elif how == "bullet": _shot(part, push, l, n * k)
		else: rig.upper().jolt(l, 0.6)
	if hp > 0.0 and team == "civ" and by: _react(by)
	if by and hp > 0 and team != "civ" and _who(by):
		foe = _who(by)
		if state in [STAND, WALK, TALK, WAIT, GOTO]: state = CHASE
## A blow: heavier ones and tired bodies go down, the rest throws you off your feet for a few steps
func _reel(c: String, push: Vector3, l: Vector3) -> void:
	var w := Brawl.weight(c); var gut := Brawl.zone(c) == "gut"; var k := hp / hp0; rig.upper().jolt(l, 0.6 + 0.45 * w, gut); var tough := skill > 1.15 or hp0 > 90.0
	if daze > 0.0 and w > 0 or w == 2 and randf() < (0.75 if k < 0.45 else 0.20) * (0.6 if tough else 1.0): knock(push * 1.1 + Vector3.UP * (1.7 if c == "uppercut" else 0.7)); return
	if poise > 0.0 and w < 2: return
	if tough and w < 2 and randf() < 0.35: return                       # shrugs it off
	var q: String = "hit_b" if l.z > 0.5 else ("hit_g" if gut else ["hit_r", "hit_f", "hit_l"][int(Brawl.BLOW[c][2]) + 1])
	if w == 2 and l.z < 0.5 and randf() < 0.55: q = "stagger"
	perform(q, minf(Rig.length(q), 0.38) if w == 0 else 0.0, 0.06); poise = 0.5 if tough else 0.12; hurt_t = mo_len
	if not gut and w > 0 and k < 0.45 and age - dazed_at > 9.0 and randf() < 0.6: dazed_at = age; daze = mo_len + 2.4
## A bullet: legs give way, hands let go, and a hit in the belly is something you hold on to
func _shot(part: String, push: Vector3, l: Vector3, n: float) -> void:
	var b := part.get_slice("_", 0); rig.upper().jolt(l, clampf(0.5 + n * 0.02, 0.5, 1.4), b in ["spine1", "spine2", "pelvis"])
	if b in ["thigh", "calf", "foot"]:
		lame = true
		if randf() < 0.55: knock(push * 0.5); return
	elif b in ["farm", "hand", "uarm"] and gun != "" and floor_hp <= 0.0 and randf() < 0.45: drop_gun(); say("shot", true)
	elif b in ["spine1", "spine2", "pelvis"] and randf() < 0.5: gutshot = true
	if n > 45.0 and randf() < 0.5: knock(push * 1.1); return
	if poise > 0.0: return
	perform("hit_b" if l.z > 0.3 else ("hit_g" if gutshot and randf() < 0.6 else "hit_f"), 0.42 if n < 30.0 else 0.0, 0.05); poise = 0.7; hurt_t = mo_len
## Run into by somebody: swear at them, square up to them, or get away
func shoved(by: Node3D, hard: bool) -> void:
	wary = 6.0
	if team in ["police", "ally"] or keep:
		say("bump", true); if team == "police" and hard and Game.law: Game.law.crime("assault", global_position, self)
	elif hard and brave > 0.6 or brave > 0.86: foe = by; if state != DOWN: state = CHASE
	if team == "civ": say("angry" if hard or randf() < 0.4 else "bump", true)
## Nobody fights a car: it is the person at the wheel they are after
static func _who(by: Object) -> Object:
	if by is Vehicle: by = by.driver
	return by if by is Player or by is Ped else null
func _react(by: Object) -> void:
	if state == DOWN: foe = _who(by); return
	by = _who(by) if by is Vehicle and by.driver else by
	if brave > 0.72 and by == Game.player and Game.player.gun_out() == false: foe = by; state = CHASE; say("angry", true)
	else: scare((by as Node3D).global_position if by is Node3D else global_position, 1.3)
func knock(push: Vector3) -> void:
	if state == DEAD: return
	state = DOWN; act = ""; mo = ""; striking = false; daze = 0.0; vel = Vector3.ZERO; ragd = Game.crowd.ragdoll(self, push) if Game.crowd else null
	if ragd == null: rig.transform = Transform3D()
func die(push: Vector3, by: Object = null) -> void:
	if state == DEAD: return
	state = DEAD; hp = 0; mo = ""; striking = false; vel = Vector3.ZERO; cs.set_deferred("disabled", true); say("die", true); drop_gun()
	if rig.mod: rig.mod.stop(0.1); rig.mod.gaze = Vector3.INF
	ragd = Game.crowd.ragdoll(self, push) if Game.crowd else null
	if ragd == null: rig.play("lie_back", 0.35)
	died.emit(self, by)
	if Game.crowd: Game.crowd.on_death(self, by)
func arm(w: String) -> void:
	gun = w
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
	if rig.mod: rig.mod.ik_on = false
	if w and Game.arms: gun_node = Game.arms.equip(rig, w); ammo = Game.arms.INFO[w].mag
func drop_gun() -> void:
	if gun != "" and Game.arms: Game.arms.drop(gun, global_position + Vector3(0, 0.6, 0), 1 + ammo)
	gun = ""
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
# ------------------------------------------------------------------ animation
func _process(dt: float) -> void:
	var new_ := fresh_
	if fresh_: fresh_ = false; rotation.y = yaw; reset_physics_interpolation(); rig.anew()
	if state == DEAD and ragd == null and age > 1.0 and rig.done(): var e := global_position.distance_to(Game.cam_pos()) * Game.zoom(); rig.near(e); return
	dist = global_position.distance_to(Game.cam_pos()) * Game.zoom(); var d := dist; rig.near(d); _things(dt, d)
	if core and mo == "" and _easy(): _stroll()
	elif state not in [DOWN, DEAD, RIDE, SCENE, SIT] and mo == "":
		var v := Vector2(vel.x, vel.z).length()
		if state == COWER: rig.play("cower", 0.3)
		elif state == SURRENDER: rig.play("handsup", 0.25)
		elif state == FIGHT and v > 0.22: var q := Basis(Vector3.UP, -yaw) * vel; rig.stride(("left" if q.x > 0.0 else "right") if absf(q.x) > absf(q.z) else ("back" if q.z < 0.0 else walk_clip), v, 0.2); rig.upper().play("fight" if gun == "" else "bat_ready", 0.2, false)
		elif v > 3.6: rig.stride("run" if v < 5.0 else "sprint", v)
		elif v > 2.0: rig.stride("jog", v)
		elif v > 0.25: rig.stride("gutwalk" if gutshot else ("walk_hurt" if hurting() else (walk_clip if act != "phone" else "walk_phone")), v, 0.3)
		elif state == TALK and act: rig.play(act, 0.35)
		elif state == FIGHT: rig.play("fight" if gun == "" else ("bat_ready" if gun == "bat" else "fight"), 0.2)
		elif not (state == STAND and act): rig.play(idle_clip, 0.35)
		else: rig.play(act, 0.35)
		if rig.mod and rig.mod.clip in ["fight", "bat_ready"] and not (state == FIGHT and v > 0.22): rig.mod.stop(0.2)
		if duck > 0.0 and v < 0.25 and state in [SHOOT, CHASE]: rig.play("crouch", 0.22)
	var low := duck > 0.0 and state == SHOOT and vel.length_squared() < 0.1
	if low != _low: _low = low; (cs.shape as CapsuleShape3D).height = 1.2 if low else 1.74; cs.position.y = 0.61 if low else 0.88
	if rig.mod: rig.mod.talk = (0.35 + 0.65 * absf(sin(age * 17.0) * sin(age * 7.3 + 1.0))) if speak > 0.0 else 0.0
	if act_t > 0.0 and rig.mod and state not in [DOWN, SCENE]:
		act_t -= dt
		if act_t <= 0.0 and rig.mod.clip.begins_with("hit"): rig.mod.stop(0.15)
	rig.fist = 1.0 if state == FIGHT and gun == "" else 0.0
	if rig.core and rig.get_parent() == self and not rig.held: var g := global_transform if new_ else get_global_transform_interpolated(); rig.stand(g.origin, atan2(g.basis.z.x, g.basis.z.z), vel)
	rig.advance(dt, 1 if d < 42.0 or rig.core == null and d < 26.0 else (2 if d < 80.0 else 4))
## Walking, waiting, standing about: the motion core finds the steps and the natural way to stand, arms and head may do something of their own
const WAITS := ["", "idle", "idle_b", "idle_c", "idle_f", "idle_old"]
const HANDS := ["phone", "text", "smoke", "drink", "talk", "talk_b", "talk_c", "talk_d", "talk_e", "listen", "hear", "hear_b", "hear_c", "hear_d", "point", "shrug", "wave", "use", "give"]
func _easy() -> bool:
	if duck > 0.0 and vel.length_squared() < 0.06: return false
	if state in [WALK, GOTO, WAIT, FLEE, CHASE, SHOOT, FOLLOW]: return true
	return state == FIGHT and vel.length_squared() > 0.05 or state in [STAND, TALK] and (act in WAITS or act in HANDS)
func _stroll() -> void:
	var v := vel.length()
	var st := Moves.MEN
	if v < 1.7: st = Moves.GUT if gutshot else (Moves.HURT if hurting() else (Moves.DRUNK if walk_clip == "walk_drunk" else (Moves.OLD if look.old else Moves.MEN)))          # how somebody walks who has been hit, has drunk or is old
	rig.roam(st | (Moves.SIDE if state in [FIGHT, SHOOT] else (Moves.CASUAL if state == WAIT else 0)))          # at a red light feet get restless
	if state == FIGHT: rig.upper().play("fight" if gun == "" else "bat_ready", 0.2, false)
	elif act in HANDS and state in [WALK, GOTO, STAND, TALK]: rig.upper().play("m_idle-talkingphone" if act == "phone" and state in [STAND, TALK] and brave > 0.35 else act, 0.35, false)
	elif thing.begins_with("brolly"): rig.upper().pose("drink", -0.835, 0.35, false)
	elif rig.mod and (rig.mod.clip in ["fight", "bat_ready", "m_idle-talkingphone"] or rig.mod.clip in HANDS): rig.mod.stop(0.3)
