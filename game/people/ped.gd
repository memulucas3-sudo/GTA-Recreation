class_name Ped extends Node3D
## Anyone on foot who is not the player: passers-by, officers, gang members, named characters.
enum {WALK, STAND, WAIT, TALK, FLEE, COWER, FIGHT, SHOOT, CHASE, DOWN, DEAD, RIDE, SCENE, GOTO, SIT, SURRENDER, FOLLOW}
signal died(p: Ped, by: Object)
var rig: Rig; var look := {}; var state := WALK; var hp := 60.0; var hp0 := 60.0; var body: AnimatableBody3D; var cs: CollisionShape3D; var vel := Vector3.ZERO; var yaw := 0.0; var want := 0.0; var gait := 1.2; var walk_clip := "walk"; var idle_clip := "idle"; var age := 0.0
var hang := Vector3.INF; var hang_r := 0.0; var hang_t := 0.0
var a := -1; var b := -1; var off := 0.0; var to := Vector3.ZERO; var think := 0.0; var dist := 0.0; var phase := 0; var cd := 0.0; var fear := 0.0; var brave := 0.0; var foe: Object = null; var ground := 0.0; var gt := 0.0; var team := "civ"; var path := PackedVector3Array(); var pi := 0; var speak := 0.0; var act := ""; var act_t := 0.0; var gun := ""; var gun_node: Node3D; var ammo := 0; var burst := 0; var seat_v: Vehicle; var keep := false; var home := Vector3.INF; var wary := 0.0; var last_said := -99.0; var hurt_t := 0.0; var aim_acc := 0.0; var cash := 0; var talkable := true; var tag := ""; var cover := Vector3.INF; var stuck := 0.0; var tight := 0.0; var dodge := 0.0; var dodge_t := 0.0; var trail := PackedVector3Array(); var ti := 0; var trail_t := 0.0; var on_done := Callable(); var gaze_t := 0.0; var greet := false; var melee := ""; var armor := 0.0; var skill := 1.0; var ragd: Object = null; var los := false; var los_t := 0.0; var seen_t := 0.0; var move_t := 0.0; var spot := Vector3.INF; var duck := 0.0; var reload_t := 0.0; var hit_t := 0.0; var swing := ""; var _low := false; var floor_hp := 0.0; var post := Vector3.INF
func _init() -> void:
	body = AnimatableBody3D.new(); body.sync_to_physics = false; body.collision_layer = 4; body.collision_mask = 0; cs = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.27; c.height = 1.74; cs.shape = c; cs.position.y = 0.88; body.add_child(cs); add_child(body); body.set_meta("ped", self)
func setup(lk: Dictionary, p: Vector3, st := WALK) -> Ped:
	look = lk
	if rig == null: rig = Rig.new(lk); add_child(rig)
	else: rig.dress(lk)
	var r := RandomNumberGenerator.new(); r.seed = int(lk.get("seed", 1)) + 5; hp0 = 60.0; hp = hp0; state = st; team = "civ"; brave = r.randf(); gait = r.randf_range(0.92, 1.22) * (0.8 if lk.old else 1.0); foe = null; fear = 0; vel = Vector3.ZERO; age = 0; hang = Vector3.INF; hang_t = 0.0; think = r.randf() * 0.3; gun = ""; ammo = 0; act = ""; keep = false; tag = ""; on_done = Callable(); home = Vector3.INF; talkable = true; path.clear(); trail.clear(); dodge_t = 0.0; tight = 0.0; stuck = 0.0; dist = 0.0; wary = 0; armor = 0; skill = 1.0; cash = r.randi_range(4, 60) + (r.randi_range(40, 180) if "suit_m" in lk.parts or "blazer_f" in lk.parts else 0); melee = ""; ragd = null; seat_v = null; greet = false; cd = 0; los = false; los_t = 0; seen_t = 0; move_t = 0; spot = Vector3.INF; duck = 0; reload_t = 0; swing = ""; burst = 0; aim_acc = 0; cover = Vector3.INF; floor_hp = 0.0; post = Vector3.INF; remove_meta("foe"); remove_meta("cast"); remove_meta("breaker"); remove_meta("gave_up"); remove_meta("kneel"); remove_meta("talk")
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
	var f: bool = lk.sex == 0; walk_clip = "walk_old" if lk.old else (["walk_f", "walk_c", "walk_f"][r.randi() % 3] if f else ["walk", "walk_b", "walk_c", "walk"][r.randi() % 4]); idle_clip = "idle_old" if lk.old else (["idle", "idle_f"][r.randi() % 2] if f else ["idle", "idle_b", "idle_c"][r.randi() % 3]); global_position = p; ground = p.y; yaw = r.randf() * TAU; want = yaw; rotation.y = yaw; visible = true; process_mode = Node.PROCESS_MODE_INHERIT; cs.disabled = false; rig.fx(); rig.rotation = Vector3.ZERO; rig.position = Vector3.ZERO
	if rig.mod: rig.mod.w = 0.0; rig.mod.want = 0.0; rig.mod.gaze = Vector3.INF
	rig.play(idle_clip if st != WALK else walk_clip, 0.0); rig.seek(r.randf() * 0.9); reset_physics_interpolation(); return self
func retire() -> void: visible = false; process_mode = Node.PROCESS_MODE_DISABLED; cs.disabled = true; state = STAND; position.y = -400
func sit(b: Transform3D) -> void:
	state = SIT; var side := (randf() - 0.5) * 0.7; global_position = b * Vector3(side, 0, 0.05); yaw = atan2(b.basis.z.x, b.basis.z.z); want = yaw; rotation.y = yaw; ground = global_position.y; rig.play(["sit", "sit_b", "sit_phone"][randi() % 3], 0.0); reset_physics_interpolation()
func chat(o: Ped, clip: String) -> void:
	state = TALK; act = clip; var d := o.global_position - global_position; yaw = atan2(d.x, d.z); want = yaw; rotation.y = yaw; rig.play(clip, 0.0); wary = 30.0
func dead() -> bool: return state == DEAD
func busy() -> bool: return state in [DOWN, DEAD, RIDE, SCENE]
func chest() -> Vector3: return global_position + Vector3(0, 1.25 if state != COWER and not _low else (0.6 if state == COWER else 0.85), 0)
func say(kind: String, force := false) -> void:
	var now := Time.get_ticks_msec() * 0.001; if now - last_said < 2.5 and not force: return
	last_said = now
	tell(Lines.pick(kind, look))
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
	b = best[0]; phase = int(best[2]) if best[1] else -1; _aim_at()
func _aim_at() -> void: var g: CityGraph = Game.nav.g; var d := g.walk[b] - g.walk[a]; to = g.walk[b] + Vector3.UP.cross(d.normalized()) * off
func go(p: Vector3, run := false, done := Callable()) -> void:
	state = GOTO; on_done = done; gait = 3.4 if run else 1.25; path = PackedVector3Array([p]) if clear_to(p) else Game.nav.walk_route(global_position, p); if path.is_empty() or path[-1].distance_to(p) > 0.4: path.append(p)
	pi = 0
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
	vel = vel.lerp(Vector3(sin(want), 0, cos(want)) * minf(sp, l * 5.0), 1.0 - exp(-7.0 * dt)); return l
## Where to head right now to end up at p: straight there when nothing is in between, else round the houses along the pavements
func _way(p: Vector3, dt: float) -> Vector3:
	trail_t -= dt
	if trail_t <= 0.0:
		trail_t = randf_range(0.4, 0.6)
		if global_position.distance_to(p) < 1.7 or clear_to(p): trail.clear()
		elif trail.is_empty() or ti >= trail.size() or trail[-1].distance_to(p) > 9.0:
			trail = Game.nav.walk_route(global_position, p); ti = 0
			for k in 4: if ti + 1 < trail.size() and clear_to(trail[ti + 1]): ti += 1
	while ti < trail.size() and Vector2(trail[ti].x - global_position.x, trail[ti].z - global_position.z).length() < 0.9: ti += 1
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
	at.y = global_position.y; var went := Vector2(at.x - global_position.x, at.z - global_position.z).length(); global_position = at; stuck = stuck + get_physics_process_delta_time() if went < l * 0.3 else maxf(stuck - 0.01, 0.0)
func _physics_process(dt: float) -> void:
	age += dt; think -= dt; cd -= dt; hurt_t -= dt; speak -= dt; wary -= dt; var P = Game.player
	if state == DEAD or state == RIDE: return
	if state == DOWN:
		if ragd == null and act == "": act = "up"; act_t = Rig.length("up_back") - 0.2; rig.play("up_back", 0.1, 1.0, true)
		elif act == "up":
			act_t -= dt
			if act_t <= 0.0: act = ""; state = STAND; Game.crowd.recovered(self)
		return
	if state == SIT:
		if think <= 0.0: think = 0.3; _think()
		return
	if state != SCENE:
		if think <= 0.0: think = 0.22 + randf() * 0.06; _think()
		_move(dt)
	elif act_t > 0.0:
		act_t -= dt
		if act_t <= 0.0: _finish()
func _finish() -> void:
	var c := on_done; on_done = Callable()
	if c.is_valid(): c.call()
func _move(dt: float) -> void:
	var sp := 0.0
	match state:
		WALK:
			if b >= 0 and (_steer(to, gait, dt) < 0.55 or a >= 0 and a != b and (Game.nav.g.walk[b] - Game.nav.g.walk[a]).dot(to - global_position) < 0.0):
				_next()
				if phase >= 0 and not _may_cross(): state = WAIT
		WAIT:
			vel = vel.lerp(Vector3.ZERO, 0.2)
			if _may_cross(): state = WALK
		STAND, TALK, SURRENDER, COWER:
			vel = vel.lerp(Vector3.ZERO, 1.0 - exp(-9.0 * dt))
			if state == STAND and hang != Vector3.INF and foe == null and fear <= 0.0:
				hang_t -= dt
				if hang_t <= 0.0: act = ""; roam(hang, hang_r)
		FLEE:
			if pi < path.size():
				if _steer(path[pi], 4.3 * clampf(gait, 0.8, 1.1), dt) < 0.9: pi += 1
			else: vel = vel.lerp(Vector3.ZERO, 1.0 - exp(-6.0 * dt))
		GOTO:
			if pi < path.size():
				if _steer(path[pi], gait, dt) < (0.35 if pi == path.size() - 1 else 0.9): pi += 1
			else: vel = Vector3.ZERO; state = STAND; _finish()
		CHASE, FIGHT, SHOOT, FOLLOW: _combat(dt)
	if hurt_t > 0.0: vel *= 0.6
	if vel.length_squared() > 0.004:
		gt -= dt; tight -= dt
		if state == WALK and tight <= 0.0: global_position += Vector3(vel.x, 0, vel.z) * dt
		else: _shove(Vector3(vel.x, 0, vel.z) * dt)
		if gt <= 0.0: gt = 0.07 if dist < 40.0 else 0.2; _ground()
	global_position.y = lerpf(global_position.y, ground, 1.0 - exp(-14.0 * dt)); yaw = lerp_angle(yaw, want, 1.0 - exp(-8.0 * dt)); rotation.y = yaw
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
	var first := fear <= 0.0; fear = maxf(fear, randf_range(6, 12) * k); home = at
	if first: say("scream" if randf() < 0.6 else "help")
	if brave < 0.22 and k >= 1.0: state = COWER; vel = Vector3.ZERO
	else: state = FLEE; _flee_from(at)
## Runs along the pavements, at every corner the way that leads further from the trouble
func _flee_from(at: Vector3) -> void:
	var nv: Nav = Game.nav; var g: CityGraph = nv.g; var p := global_position; stuck = 0.0; path.clear(); pi = 0; var cur := -1; var bs := -1e9
	for i in nv.walks_in(p, 0.0, 17.0): var q := g.walk[i]; var sc := q.distance_to(at) * 0.7 - q.distance_to(p) + randf() * 2.0; if sc > bs and clear_to(q): bs = sc; cur = i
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
## head = 2.6x. by = who did it; push = velocity given to the body when it goes down
func damage(n: float, at: Vector3, push: Vector3, by: Object = null, how := "bullet") -> void:
	if state == DEAD or state == RIDE and how != "blast": return
	var k := 1.0
	if how == "bullet" and at.y > global_position.y + 1.5: k = 2.6
	if armor > 0.0: var c := minf(armor, n * k * 0.7); armor -= c; n = maxf(n * k - c, 1.0); k = 1.0
	hp = maxf(hp - n * k, floor_hp)
	if Game.fx and how in ["bullet", "blade"]: Game.fx.blood(at, push)
	rig.fx(0.0, clampf(1.0 - hp / hp0, 0.0, 0.85), 1.0 if how == "blast" or how == "fire" else 0.0)
	if by == Game.player and Game.law: Game.law.crime("assault" if hp > 0 else "kill", global_position, self)
	if by == Game.player and Game.hud and how in ["bullet", "blunt", "blade", "blast"]: Game.hud.hitmark(hp <= 0.0)
	if hp <= 0.0: die(push, by)
	else:
		if how in ["car", "blast"] or push.length() > 5.0: knock(push)
		else:
			hurt_t = 0.35; rig.upper().play(["hit_f", "hit_l", "hit_b"][randi() % 3] if (push.dot(Vector3(sin(yaw), 0, cos(yaw))) < 0) else "hit_b", 0.06, false, 1.0, true); say("pain"); act_t = 0.4
		if team == "civ" and by: _react(by)
	if by and hp > 0 and team != "civ":
		foe = by
		if state in [STAND, WALK, TALK, WAIT, GOTO]: state = CHASE
func _react(by: Object) -> void:
	if state == DOWN: foe = by; return
	if brave > 0.72 and by == Game.player and Game.player.gun_out() == false: foe = by; state = CHASE; say("angry", true)
	else: scare((by as Node3D).global_position if by is Node3D else global_position, 1.3)
func knock(push: Vector3) -> void:
	if state == DEAD: return
	state = DOWN; act = ""; vel = Vector3.ZERO; ragd = Game.crowd.ragdoll(self, push) if Game.crowd else null
	if ragd == null: act = "up"; act_t = Rig.length("up_back") - 0.2; rig.play("up_back", 0.1, 1.0, true)
func die(push: Vector3, by: Object = null) -> void:
	if state == DEAD: return
	state = DEAD; hp = 0; vel = Vector3.ZERO; cs.set_deferred("disabled", true); say("die", true); drop_gun()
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
	if state == DEAD and ragd == null and age > 1.0 and rig.done(): return
	dist = global_position.distance_to(Game.cam_pos()) * Game.zoom(); var d := dist; rig.set_lod(0 if d < 11.0 else (1 if d < 30.0 else 2))
	if state not in [DOWN, DEAD, RIDE, SCENE, SIT]:
		var v := Vector2(vel.x, vel.z).length()
		if state == COWER: rig.play("cower", 0.3)
		elif state == SURRENDER: rig.play("handsup", 0.25)
		elif v > 3.6: rig.stride("run" if v < 5.0 else "sprint", v)
		elif v > 2.0: rig.stride("jog", v)
		elif v > 0.25: rig.stride("walk_hurt" if hp < hp0 * 0.35 else (walk_clip if act != "phone" else "walk_phone"), v, 0.3)
		elif state == TALK and act: rig.play(act, 0.35)
		elif state in [FIGHT] and gun == "": rig.play("fight", 0.2)
		elif not (state == STAND and act): rig.play(idle_clip, 0.35)
		else: rig.play(act, 0.35)
		if duck > 0.0 and v < 0.25 and state in [SHOOT, CHASE]: rig.play("crouch", 0.22)
	var low := duck > 0.0 and state == SHOOT and vel.length_squared() < 0.1
	if low != _low: _low = low; (cs.shape as CapsuleShape3D).height = 1.2 if low else 1.74; cs.position.y = 0.61 if low else 0.88
	if rig.mod: rig.mod.talk = (0.35 + 0.65 * absf(sin(age * 17.0) * sin(age * 7.3 + 1.0))) if speak > 0.0 else 0.0
	if act_t > 0.0 and rig.mod and state not in [DOWN, SCENE]:
		act_t -= dt
		if act_t <= 0.0 and rig.mod.clip.begins_with("hit"): rig.mod.stop(0.15)
	rig.advance(dt, 1 if d < 26.0 else (2 if d < 45.0 else 4))
