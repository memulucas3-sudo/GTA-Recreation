class_name Player extends CharacterBody3D
## The person you play. On foot: walk, run, sprint, jump, climb, swim, crouch, fight, aim. In vehicles: drive or ride.
signal died(how: String); signal hurt(n: float); signal entered(v: Vehicle); signal left(v: Vehicle)
enum {FOOT, ENTER, CAR, EXIT, CLIMB, DOWNED, DEADS, SCENE, SWIM, RIDE}
var input: Controls; var rig: Rig; var cam: FollowCam; var state := FOOT; var yaw := 0.0; var want := 0.0; var ground := 0.0; var act := ""; var act_t := 0.0; var hurt_from := Vector3.ZERO; var hp := 100.0; var armor := 0.0; var stamina := 100.0; var max_hp := 100.0; var down := false; var aiming := false; var crouch := false; var car: Vehicle; var seat_i := 0; var target_car: Vehicle; var who := "jude"; var t := 0.0; var air := 0.0; var fall_v := 0.0; var lift := 0.0; var speed := 0.0; var noise := 0.0; var since_hurt := 99.0; var god := false; var cs: CollisionShape3D; var ragd: Object = null
var guns := {"fist": {ammo = 0, mag = 0}}; var gun := "fist"; var gun_node: Node3D; var fire_t := 0.0; var reload_t := 0.0; var combo := 0; var combo_t := -9.0; var swing := []; var lock: Node3D; var auto_aim := true; var recoil := 0.0; var holster := 0.0; var throwing := 0.0; var enter_t := 0.0; var victim: Ped; var spot := Vector3.ZERO; var climb_to := Vector3.ZERO; var climb_h := 0.0; var phone_up := false; var wet := 0.0; var lp := Vector3.ZERO; var stats := {foot = 0.0, drive = 0.0, shots = 0, downs = 0}
func _init() -> void:
	collision_layer = 4; collision_mask = 1 | 2 | 8; floor_max_angle = deg_to_rad(52); floor_snap_length = 0.32; cs = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.27; c.height = 1.72; cs.shape = c; cs.position.y = 0.88; add_child(cs); set_meta("player", true); platform_on_leave = CharacterBody3D.PLATFORM_ON_LEAVE_DO_NOTHING
func dress(lk: Dictionary) -> void:
	if rig == null: rig = Rig.new(lk, true); add_child(rig); rig.play("idle", 0.0); rig.upper()
	else: rig.dress(lk); rig.upper()
	if gun_node: _show_gun()
func on_foot() -> bool: return state in [FOOT, CLIMB, SWIM, ENTER, EXIT] and not down
func seated() -> bool: return state in [CAR, RIDE] or (state in [ENTER, EXIT] and enter_t > 0.55)
func vel() -> Vector3: return car.linear_velocity if car and seated() and car.mode == Vehicle.PHYS else velocity
func eye() -> Vector3: return global_position + Vector3(0, 1.6 if not crouch else 1.1, 0)
func gun_out() -> bool: return gun != "fist" and holster <= 0.0 and Game.arms != null and Game.arms.INFO[gun].kind != "melee"
func scary() -> bool: return gun_out() and (aiming or noise > 0.0)
func cam_lift() -> Vector3: return Vector3(0, lift, 0) + (rig.position * 0.0)
func busy() -> bool: return state != FOOT or down
func warp(p: Vector3, y := 0.0) -> void: global_position = p; velocity = Vector3.ZERO; yaw = y; want = y; rotation.y = y; ground = p.y; reset_physics_interpolation(); _aim_cam(y, p)
func _aim_cam(y: float, p: Vector3) -> void: if cam: cam.yaw = y; cam.at = p + Vector3(0, 1.5, 0)
func _physics_process(dt: float) -> void:
	t += dt; since_hurt += dt; noise -= dt; holster -= dt
	if input == null: return
	if state in [FOOT, SWIM]: _foot(dt)
	elif state == CAR: _drive(dt)
	elif state == RIDE: global_position = car.global_position if car else global_position
	elif state in [ENTER, EXIT]: _enter(dt)
	elif state == CLIMB: _climb(dt)
	elif state == DOWNED: _downed(dt)
	if since_hurt > 7.0 and hp > 0.0 and hp < max_hp * 0.5: hp = minf(hp + dt * 3.0, max_hp * 0.5)
	stats.foot += speed * dt if state == FOOT else 0.0
# ------------------------------------------------------------------ on foot
func _foot(dt: float) -> void:
	var m := input.move; var b := cam.flat() if cam else Basis(); var dir := b * Vector3(-m.x, 0, m.y); var mag := m.length(); var w := Game.world; var deep := w != null and global_position.y < -0.55 and w.height(global_position.x, global_position.z) < -0.9
	if deep and state == FOOT:
		state = SWIM; aiming = false; crouch = false
		if Game.fx: Game.fx.splash(global_position, 1.0)
	elif not deep and state == SWIM and w.height(global_position.x, global_position.z) > -0.9: state = FOOT
	if state == SWIM: _swim(dt, dir, mag); return
	var armed := gun_out(); var pad_aim := input.is_down("aim"); aiming = (pad_aim or (input.is_down("fire") and armed)) and gun != "fist" and reload_t <= 0.0 and act == "" and is_on_floor()
	if Game.arms and Game.arms.INFO[gun].kind in ["melee", "throw"]: aiming = false
	var sprint := input.is_down("run") and stamina > 1.0 and mag > 0.5 and not aiming and not crouch; var top := 0.0
	if mag > 0.05: top = 6.1 if sprint else lerpf(1.1, 3.5, clampf((mag - 0.25) / 0.6, 0, 1))
	if aiming: top = minf(top, 1.9)
	if crouch: top = minf(top, 1.5)
	if hp < 22.0: top = minf(top, 3.0)
	if act != "": top *= 0.25
	stamina = clampf(stamina + (-9.0 if sprint and speed > 4.0 else (12.0 if speed < 1.0 else 7.0)) * dt, 0, 100); var on := is_on_floor(); var hv := Vector3(velocity.x, 0, velocity.z); var tv := dir.normalized() * top if mag > 0.05 else Vector3.ZERO; hv = hv.lerp(tv, 1.0 - exp(-(10.0 if on else 1.6) * dt)); speed = hv.length(); velocity.x = hv.x; velocity.z = hv.z
	if on:
		if air > 0.18: _land()
		air = 0.0; velocity.y = -1.0
	else: air += dt; velocity.y -= 13.5 * dt; fall_v = minf(fall_v, velocity.y)
	if input.take("jump") and act == "":
		if not _try_climb() and on:
			velocity.y = 5.3 if speed < 3.0 else 5.0; air = 0.01; act = ""; crouch = false; stamina = maxf(stamina - 6.0, 0.0); rig.play("jump" if speed < 2.6 else "leap", 0.08, 1.0, true)
			if speed < 2.6: rig.seek(0.42)
	if input.take("crouch") and on: crouch = not crouch
	if on and speed > 0.4: _step(hv, dt)
	move_and_slide()
	if state != FOOT: return
	if aiming and cam: want = cam.yaw; yaw = lerp_angle(yaw, want, 1.0 - exp(-20.0 * dt))
	elif lock and act != "" and is_instance_valid(lock): var d := lock.global_position - global_position; want = atan2(d.x, d.z); yaw = lerp_angle(yaw, want, 1.0 - exp(-16.0 * dt))
	elif mag > 0.05: want = atan2(dir.x, dir.z); yaw = lerp_angle(yaw, want, 1.0 - exp(-(11.0 if speed < 4.5 else 7.0) * dt))
	rotation.y = yaw; _weapons(dt); _anim_foot(dt, hv)
	if input.take("car"): try_enter()
	lp = global_position
func _step(hv: Vector3, _dt: float) -> void:
	var f := hv.normalized(); var p := global_position; var r := Game.ray(p + f * 0.40 + Vector3(0, 0.52, 0), p + f * 0.40 - Vector3(0, 0.1, 0), 1 | 8)
	if r.is_empty() or r.normal.y < 0.75 or not is_on_wall(): return
	var h: float = r.position.y - p.y
	if h > 0.035 and h < 0.46: global_position.y += h + 0.01; lift -= h
func _land() -> void:
	var v := -fall_v; fall_v = 0.0
	if v > 13.0: damage((v - 12.0) * 9.0, global_position, Vector3(0, -1, 0), null, "fall")
	if hp <= 0.0: return
	if v > 9.0 and speed > 2.0: act = "roll"; act_t = Rig.length("roll"); rig.play("roll", 0.08, 1.0, true)
	elif v > 5.0: act = "land"; act_t = 0.34; rig.play("land", 0.06, 1.0, true)
	if Game.audio: Game.audio.step(global_position, 1.6)
func _anim_foot(dt: float, hv: Vector3) -> void:
	lift = lerpf(lift, 0.0, 1.0 - exp(-12.0 * dt)); rig.position.y = lift; var u := rig.upper()
	if act_t > 0.0:
		act_t -= dt
		if act_t <= 0.0: act = ""
	if act in ["roll", "land"] or (act != "" and act_t > 0.0): pass
	elif air > 0.12:
		if not (rig.clip in ["jump", "leap"]) or rig.done(): rig.play("fall", 0.25)
	elif aiming and speed > 0.3:
		var l := Basis(Vector3.UP, -yaw) * hv; var c := "walk"
		if absf(l.x) > absf(l.z) * 1.2: c = "left" if l.x > 0 else "right"
		elif l.z < 0: c = "back"
		rig.stride(c, speed, 0.2)
	elif aiming: rig.play("crouch" if crouch else "idle", 0.2)
	elif crouch and speed > 0.25: rig.stride("sneak", speed, 0.2)
	elif crouch: rig.play("crouch", 0.25)
	elif speed > 5.0: rig.stride("sprint", speed, 0.25)
	elif speed > 2.9: rig.stride("run" if speed > 3.9 else "jog", speed, 0.25)
	elif speed > 2.0: rig.stride("jog", speed, 0.25)
	elif speed > 0.2: rig.stride("walk_hurt" if hp < 22 else ("walk_f" if rig.female else "walk"), speed, 0.25)
	elif t - combo_t < 3.5 and gun == "fist": rig.play("fight", 0.25)
	else: rig.play("idle", 0.3)
	if aiming: var p := clampf(cam.pitch / deg_to_rad(55.0), -1, 1); u.pose(Arms.pose_of(gun), p, 0.12)
	elif reload_t > 0.0 or swing.size() or throwing > 0.0: pass
	elif armed_long() and act == "": u.play("carry", 0.25, false)
	elif phone_up: u.play("phone", 0.3, false)
	elif u.clip in ["aimp", "raimp", "tubep", "carry", "phone"] or u.done(): u.stop(0.22)
	if rig.lod == 0 and lock == null and cam and not aiming: var q := cam.global_position - cam.global_basis.z * 14.0; u.gaze = q if (Basis(Vector3.UP, -yaw) * (q - eye())).z > 0 and speed < 1.0 else Vector3.INF
	else: u.gaze = Vector3.INF
func armed_long() -> bool: return gun_out() and Game.arms.INFO[gun].get("two", false)
func _swim(dt: float, dir: Vector3, mag: float) -> void:
	var tv := dir * (1.6 if not input.is_down("run") else 2.4); velocity = velocity.lerp(Vector3(tv.x, (-0.42 - global_position.y) * 3.0, tv.z), 1.0 - exp(-3.0 * dt)); speed = Vector2(velocity.x, velocity.z).length(); wet = 1.0; move_and_slide(); air = 0; fall_v = 0
	if mag > 0.05: want = atan2(dir.x, dir.z); yaw = lerp_angle(yaw, want, 1.0 - exp(-4.0 * dt)); rotation.y = yaw
	if speed > 0.5: rig.play("swim", 0.4, clampf(speed / 1.6, 0.7, 1.5)); rig.position.y = lerpf(rig.position.y, 0.30, 0.1)
	else: rig.play("tread", 0.4); rig.position.y = lerpf(rig.position.y, 0.0, 0.1)
	rig.upper().stop()
	var L := near_ladder(); toward = toward + dt if L.size() and mag > 0.5 and dir.x > 0.6 else 0.0
	if L.size() and (toward > 0.35 or input.take("jump")): climb_ladder(L); return
	if input.take("jump"): _try_climb()
	input.take("car"); input.take("crouch")
var toward := 0.0; var rungs := []
## The quay ladders hang on a wall that faces west: [x of the wall, height of the quay, z]
func near_ladder() -> Array:
	for q: Array in Game.nav.g.places.get("ladders", []) if Game.nav else []:
		if absf(global_position.x - float(q[0])) < 3.8 and absf(global_position.z - float(q[2])) < 2.8: return q
	return []
func climb_ladder(q: Array) -> void:
	rungs = q; state = CLIMB; act_t = 0.0; toward = 0.0; velocity = Vector3.ZERO; cs.disabled = true; yaw = PI * 0.5; want = yaw; rig.upper().stop(0.1); rig.play("ladder", 0.25, 1.0, true); rig.position.y = 0.0; if Game.audio: Game.audio.at("splash", global_position, -8.0)
func _ladder(dt: float) -> void:
	act_t += dt; rotation.y = lerp_angle(rotation.y, yaw, 1.0 - exp(-10.0 * dt)); var x: float = rungs[0]; var top: float = rungs[1]; var p := global_position; p.x = lerpf(p.x, x - 0.54, 1.0 - exp(-9.0 * dt)); p.z = lerpf(p.z, float(rungs[2]), 1.0 - exp(-9.0 * dt))
	if act_t > 0.3: p.y += 0.63 * 1.6 * dt; rig.stride("ladder", 0.63 * 1.6, 0.2)
	global_position = p; wet = maxf(wet, 0.8)
	if p.y >= top - 1.12: climb_to = Vector3(x + 0.9, top, float(rungs[2])); climb_h = top - p.y; spot = Vector3(x - 0.36, p.y, float(rungs[2])); rungs = []; act_t = 0.0; rig.play("climb", 0.15, 1.15, true)
func _try_climb() -> bool:
	var f := Vector3(sin(yaw), 0, cos(yaw)); var p := global_position; var r := {}
	for h in [0.55, 0.95, 1.4]: r = Game.ray(p + Vector3(0, h, 0), p + Vector3(0, h, 0) + f * 0.95, 1 | 2 | 8); if r.size(): break
	if r.is_empty() or r.normal.dot(f) > -0.4: return false
	var o: Vector3 = Vector3(r.position.x, p.y, r.position.z) + f * 0.36; var d := Game.ray(o + Vector3(0, 2.75, 0), o + Vector3(0, 0.45, 0), 1 | 2 | 8)
	if d.is_empty() or d.normal.y < 0.7: return false
	var H: float = d.position.y - p.y
	if H < 0.5 or H > 2.5: return false
	if Game.ray(d.position + Vector3(0, 0.1, 0), d.position + Vector3(0, 1.6, 0), 1).size() or Game.ray(p + Vector3(0, 1.2, 0), p + Vector3(0, H + 0.8, 0), 1).size(): return false
	var n: Vector3 = r.normal; n.y = 0; yaw = atan2(-n.x, -n.z); want = yaw; rotation.y = yaw; state = CLIMB; climb_to = d.position; climb_h = H; act_t = 0.0; velocity = Vector3.ZERO; var back := Vector3(r.position.x, p.y, r.position.z) + n.normalized() * 0.36; spot = back; cs.disabled = true; crouch = false; rig.upper().stop(0.05); rig.play("climb", 0.1, 1.15, true); return true
func _climb(dt: float) -> void:
	if rungs.size(): _ladder(dt); return
	act_t += dt; var L := Rig.length("climb") / 1.15; global_position = global_position.lerp(spot, 0.25); rig.position.y = (climb_h - 1.15) * smoothstep(0.0, 0.32, act_t)
	if act_t >= L - 0.03: var f := Vector3(sin(yaw), 0, cos(yaw)); global_position = Vector3(spot.x, climb_to.y + 0.02, spot.z) + f * 0.74; rig.position.y = 0; cs.disabled = false; state = FOOT; velocity = f * 1.0; rig.play("idle", 0.0); rig.advance(0.001); reset_physics_interpolation(); act_t = 0.0
# ------------------------------------------------------------------ weapons
func _weapons(dt: float) -> void:
	fire_t -= dt; combo_t = combo_t if swing.is_empty() else t; recoil = lerpf(recoil, 0.0, 1.0 - exp(-6.0 * dt)); var A = Game.arms
	if A == null: return
	var I: Dictionary = A.INFO[gun]; var g: Dictionary = guns[gun]
	if swing.size():
		swing[1] -= dt
		if swing[1] <= 0.0 and not swing[3]: swing[3] = true; _connect_hit()
		swing[2] -= dt
		if swing[2] <= 0.0:
			swing = []; lock = null
			if gun != "fist": rig.upper().stop(0.2)
	if reload_t > 0.0:
		reload_t -= dt
		if reload_t <= 0.0: var n: int = mini(I.mag - g.mag, g.ammo); g.mag += n; g.ammo -= n; rig.upper().stop(0.15)
	if throwing > 0.0:
		var was := throwing; throwing -= dt
		if was > 0.52 and throwing <= 0.52: A.lob(self, gun, rig.bone("hand_r").origin, _throw_dir()); g.ammo -= 1
		if throwing <= 0.0:
			rig.upper().stop(0.2)
			if g.ammo <= 0: guns.erase(gun); gun = ""; select("fist")
	if input.take("next"): cycle(1)
	if input.take("reload") and I.kind == "gun" and g.mag < I.mag and g.ammo > 0 and reload_t <= 0.0: reload()
	if I.kind == "gun" or I.kind == "rocket":
		var pull: bool = input.is_down("fire") if I.get("auto", false) else input.take("fire")
		if pull and aiming and fire_t <= 0.0 and reload_t <= 0.0 and rig.mod.w > 0.75:
			if g.mag > 0: _shoot(I, g)
			elif g.ammo > 0: reload()
			else:
				fire_t = 0.4
				if Game.audio: Game.audio.at("click", global_position)
		elif pull and not aiming and not I.get("auto", false): input.press("fire")
	elif I.kind == "throw":
		if input.take("fire") and throwing <= 0.0 and g.ammo > 0: throwing = 0.95; want = cam.yaw; yaw = want; rig.upper().play("throw", 0.08, false, 1.0, true)
	elif input.take("fire") and (swing.is_empty() or swing[2] < 0.16) and is_on_floor() and act == "": _strike(I)
func _throw_dir() -> Vector3: var d: Vector3 = cam.aim_ray()[1]; return (d + Vector3.UP * 0.32).normalized()
func reload() -> void:
	if reload_t > 0.0: return
	var I: Dictionary = Game.arms.INFO[gun]; reload_t = Rig.length("rreload" if I.get("two", false) else "reload") * float(I.get("rl", 1.0)); rig.upper().play("rreload" if I.get("two", false) else "reload", 0.12, false, 1.0 / float(I.get("rl", 1.0)), true)
	if Game.audio: Game.audio.at("reload", global_position)
func _shoot(I: Dictionary, g: Dictionary) -> void:
	g.mag -= 1; fire_t = I.rate; noise = 2.5; stats.shots += 1; var r := cam.aim_ray(); var o: Vector3 = r[0]; var d: Vector3 = r[1]; var hit := Game.ray(o + d * 1.0, o + d * 220.0, 1 | 2 | 4 | 8 | 32, [get_rid()]); var tgt: Vector3 = hit.position if hit.size() else o + d * 220.0
	var as_: Vector3 = Game.arms.assist(o, d, self) if auto_aim else Vector3.INF
	if as_ != Vector3.INF: tgt = as_
	var mz: Vector3 = Game.arms.muzzle(gun_node); var sp := float(I.spread) * (0.55 if crouch else 1.0) * (1.0 + recoil * 1.4) * (1.35 if speed > 0.5 else 1.0); Game.arms.fire(self, gun, mz, (tgt - mz).normalized(), sp); recoil = minf(recoil + float(I.recoil) * 0.35, 1.5); rig.mod.kick = 1.0 * float(I.recoil); rig.mod.kick_up = 0.8 * float(I.recoil); cam.pitch += 0.010 * float(I.recoil); cam.yaw += randf_range(-0.004, 0.004) * float(I.recoil); cam.add_shake(0.10 * float(I.recoil))
	if Game.crowd: Game.crowd.alarm(global_position, 42.0)
	if Game.traffic: Game.traffic.panic(global_position, 34.0)
	if Game.law: Game.law.crime("shots", global_position)
	if g.mag == 0 and g.ammo > 0: get_tree().create_timer(0.25).timeout.connect(func(): if gun_out() and guns[gun].mag == 0: reload())
const COMBO := ["jab", "cross", "hook", "uppercut", "kick"]; const HIT_AT := {"jab": 0.13, "cross": 0.2, "hook": 0.26, "uppercut": 0.25, "kick": 0.42, "swing": 0.32}; const HURT := {"jab": 7.0, "cross": 10.0, "hook": 12.0, "uppercut": 15.0, "kick": 17.0}
func _strike(I: Dictionary) -> void:
	lock = _nearest_foe(2.6)
	if t - combo_t > 1.0: combo = 0
	var c: String = "swing" if I.kind == "melee" and gun != "fist" else COMBO[combo % 5]; combo += 1; combo_t = t; swing = [c, HIT_AT[c], Rig.length(c), false]
	if lock == null and input.move.length() < 0.1 and cam: want = cam.yaw
	if c == "swing": rig.upper().play("swing", 0.06, false, 1.0, true)
	else: act = c; act_t = Rig.length(c); rig.play(c, 0.06, 1.0, true); rig.upper().stop(0.05)
	if Game.audio: Game.audio.at("whoosh", global_position)
func _nearest_foe(r: float) -> Node3D:
	var b: Node3D = null; var bd := r; var f := Vector3(sin(yaw), 0, cos(yaw))
	for p: Ped in (Game.crowd.peds if Game.crowd else []):
		if p.state in [Ped.DEAD, Ped.RIDE] or (p.keep and p.team == "civ" and p.tag != ""): continue
		var d: Vector3 = p.global_position - global_position; var k := d.length() * (1.0 if d.normalized().dot(f) > -0.2 else 1.6)
		if k < bd: bd = k; b = p
	return b
func _connect_hit() -> void:
	var c: String = swing[0]; var f := Vector3(sin(yaw), 0, cos(yaw)); var I: Dictionary = Game.arms.INFO[gun]; var n: float = HURT.get(c, float(I.get("dmg", 10.0))); var done := false
	for p in Game.crowd.peds:
		if p.state in [Ped.DEAD, Ped.RIDE]: continue
		var d: Vector3 = p.global_position - global_position
		if d.length() > (1.35 if c != "kick" else 1.6) + (0.45 if c == "swing" else 0.0) or d.normalized().dot(f) < 0.35: continue
		var big := c in ["kick", "uppercut", "swing"]; p.damage(n, p.chest() + Vector3(0, 0.15, 0) - f * 0.2, f * (5.5 if big and p.hp - n < p.hp0 * 0.35 else 2.0) + Vector3.UP * (1.5 if big else 0.2), self, "blunt"); done = true; cam.add_shake(0.25)
		if Game.fx: Game.fx.impact(p.chest() + Vector3(0, 0.2, 0))
		if Game.audio: Game.audio.at("punch" if c != "swing" else "bat", global_position)
		if c != "swing": break
	if not done:
		var r := Game.ray(global_position + Vector3(0, 1.1, 0), global_position + Vector3(0, 1.0, 0) + f * 1.5, 2 | 8)
		if r.size(): Game.arms.strike(r, f, n * (3.0 if c == "swing" else 1.0), self)
func select(n: String) -> void:
	if not guns.has(n) or n == gun: return
	gun = n; reload_t = 0; throwing = 0; aiming = false; holster = 0.0; _show_gun()
	if rig.mod: rig.mod.stop(0.12)
	if Game.hud: Game.hud.weapon_changed()
func cycle(d: int) -> void: var o: Array = Game.arms.ORDER.filter(func(x): return guns.has(x)); select(o[posmod(o.find(gun) + d, o.size())])
func give_gun(n: String, ammo := -1, quiet := false) -> void:
	var I: Dictionary = Game.arms.INFO[n]; var a := ammo if ammo >= 0 else int(I.mag) * 3
	if guns.has(n): guns[n].ammo = mini(guns[n].ammo + a, int(I.get("max", 300)))
	else:
		guns[n] = {ammo = maxi(a - int(I.mag), 0) if I.kind in ["gun", "rocket"] else a, mag = mini(int(I.mag), a) if I.kind in ["gun", "rocket"] else 0}
		if not quiet: select(n)
	if Game.hud: Game.hud.weapon_changed()
func _show_gun() -> void:
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
	if rig and rig.mod: rig.mod.ik_on = false
	if gun != "fist" and Game.arms and rig and (not seated() or db_t > 0.0): gun_node = Game.arms.equip(rig, gun)
# ------------------------------------------------------------------ vehicles
func nearest_car(r := 4.6) -> Vehicle:
	var b: Vehicle = null; var bd := r
	for v in Vehicle.live:
		if v.dead or v.global_basis.y.y < 0.3 or v.global_position.distance_squared_to(global_position) > 120.0: continue
		var d := minf(v.door_spot(0).distance_to(global_position), v.door_spot(1).distance_to(global_position) + 0.8)
		if absf(v.global_position.y - global_position.y) < 2.2 and d < bd: bd = d; b = v
	return b
func try_enter(v: Vehicle = null) -> bool:
	if v == null: v = nearest_car()
	if v == null or v.dead or busy() or (v.speed if v.mode == Vehicle.ROAD else v.linear_velocity.length()) > 5.0: return false
	if v.owner_tag.begins_with("story_lock"):
		if Game.hud: Game.hud.toast("It's locked.")
		return false
	var occupied := v.driver == null and v.brain is RoadCar; seat_i = 0 if occupied or v.door_spot(0).distance_to(global_position) < v.door_spot(1).distance_to(global_position) + 2.6 else 1
	if _blocked(v, seat_i) and not occupied: seat_i = 1 - seat_i
	target_car = v; state = ENTER; enter_t = 0.0; act = "goto"; act_t = 2.2; aiming = false; crouch = false; reload_t = 0
	if v.brain is RoadCar: v.brain.hold = true
	return true
func _enter(dt: float) -> void:
	var v := target_car
	if v == null or v.mode == Vehicle.OFF or (v.dead and act != "in"): state = FOOT; act = ""; cs.disabled = false; enter_t = 0.0; return
	if act == "goto":
		act_t -= dt; var d := _way(v) - global_position; d.y = 0; velocity = d.normalized() * minf(4.2, d.length() * 6.0); velocity.y = -2.0; speed = Vector2(velocity.x, velocity.z).length()
		if speed > 0.3: want = atan2(d.x, d.z); yaw = lerp_angle(yaw, want, 0.25); rotation.y = yaw
		move_and_slide()
		if is_on_floor() and speed > 0.4: _step(Vector3(velocity.x, 0, velocity.z), dt)
		act = ""; _anim_foot(dt, velocity); act = "goto"
		if input.move.length() > 0.6 and act_t < 1.9:
			state = FOOT; act = ""
			if v.brain is RoadCar: v.brain.hold = false
		elif d.length() < 0.32 or (act_t < 0.0 and d.length() < 1.4): _open(v)
		elif act_t < 0.0: state = FOOT; act = ""
		return
	enter_t += dt
	if act == "yank":
		if enter_t > 0.95: act = "in"; enter_t = 0.0; _board(v)
	elif act == "in":
		if v.kind == "bike":
			_seat_pose(v, smoothstep(0.0, 0.4, enter_t))
			if enter_t > 0.42: _sit(v)
		else:
			var L := Rig.length("get_in"); _seat_pose(v, smoothstep(0.25, 0.65, enter_t / L))
			if enter_t > L * 0.72: v.set_door(seat_i, 0.0)
			if enter_t >= L and seat_i == 1: rig.play("drive", 0.25); rig.position = v.seat(1).lerp(v.seat(0), smoothstep(0.0, 0.4, enter_t - L))
			if enter_t >= L + 0.4 * seat_i: _sit(v)
	elif act == "out":
		if v.kind == "bike":
			_seat_pose(v, 1.0 - smoothstep(0.0, 0.35, enter_t))
			if enter_t > 0.37: _leave_done(v)
		else:
			var L := Rig.length("get_out"); _seat_pose(v, 1.0 - smoothstep(0.35, 0.75, enter_t / L))
			if enter_t > L - 0.05: _leave_done(v)
## Where the rig sits while climbing in (k 0 = standing beside the door, 1 = in the seat); the clip has the ground 0.44 m below the seat
func _seat_pose(v: Vehicle, k: float) -> void:
	var sx := 1.0 if seat_i == 0 else -1.0; var bike := v.kind == "bike"; var se := v.seat(0 if bike else seat_i); rig.position = Vector3(sx * (float(v.M.doors[0][0]) + 0.42 - (0.95 if not bike else 0.0)), 0.44 if not bike else 0.92, se.z).lerp(se, k)
## Point to walk to: round the car's corners first when the door is on the far side
func _way(v: Vehicle) -> Vector3:
	var goal := v.door_spot(seat_i); var l := v.global_transform.affine_inverse() * global_position; var sx := 1.0 if seat_i == 0 else -1.0; var h := v.half()
	if l.x * sx > h.x * 0.7: return goal
	var z := v.mid_z() + (h.y + 0.55) * (1.0 if l.z > v.mid_z() + h.y * 0.1 else -1.0)
	return v.global_transform * (Vector3(sx * (h.x + 0.5), 0, z) if absf(l.z - v.mid_z()) > h.y + 0.25 else Vector3(-sx * (h.x + 0.5), 0, z))
func _open(v: Vehicle) -> void:
	velocity = Vector3.ZERO; var other: bool = v.driver == null and v.brain is RoadCar and not v.dead; cs.disabled = true;  v.set_door(seat_i, 1.05 if v.kind != "bike" else 0.0)
	if Game.audio: Game.audio.at("door_open", v.global_position)
	if other:                                      # somebody is sitting there
		var c: RoadCar = v.brain; act = "yank"; enter_t = 0.0; victim = Game.crowd.spawn(c.look, v.door_spot(0)); Game.traffic.abandon(c); var y := v.global_rotation.y; victim.state = Ped.SCENE; victim.yaw = y; victim.want = y; victim.rotation.y = y; victim.global_position = v.global_transform * v.seat(0); victim.rig.play("dragged", 0.0, 1.0, true); var d := v.global_transform * v.seat(0) - global_position; yaw = atan2(d.x, d.z); rotation.y = yaw; rig.play("yank", 0.1, 1.0, true); victim.act_t = 0.95; victim.on_done = _thrown.bind(victim, v); victim.say("carjack", true)
		if Game.law: Game.law.crime("carjack", v.global_position, victim)
	else:
		Game.traffic.unslump(v); act = "in"; enter_t = 0.0; _board(v)
		if v.locked:
			v.locked = false
			if Game.law: Game.law.crime("theft", v.global_position)
func _thrown(p: Ped, v: Vehicle) -> void: p.global_position = v.global_transform * (v.seat(0) + Vector3(1.35, -v.seat(0).y, 0)); p.state = Ped.STAND; p.knock(v.global_basis.x * 2.4 + Vector3.UP * 0.6); p.brave = randf(); p.foe = self if p.brave > 0.75 else null; p.fear = 0.0
func _board(v: Vehicle) -> void:
	car = v; v.driver = self; v.brain = null
	if v.mode == Vehicle.ROAD: v.set_mode_(Vehicle.PHYS)
	v.sleeping = false; v.set_physics_process(true); v.hb = true
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
	remove_child(rig); v.vis.add_child(rig); rig.transform = Transform3D(); rig.upper().stop(0.05); rig.play("bike" if v.kind == "bike" else ("get_in" if seat_i == 0 else "get_in_r"), 0.14, 1.0, true); _seat_pose(v, 0.0); rig.reset_physics_interpolation()
func _sit(v: Vehicle) -> void:
	state = CAR; act = ""; v.engine = true; v.hb = false; lamp_auto = true; v.lights = Vehicle.night > 0.35; rig.position = v.seat(0); v.set_door(seat_i, 0.0); global_position = v.global_position
	if Game.audio: Game.audio.at("door_close", v.global_position); Game.audio.at("ignition", v.global_position)
	if cam: cam.idle = 2.0
	entered.emit(v)
	if Game.hud: Game.hud.vehicle_name(v)
	if v.owner_tag == "": v.owner_tag = "player"
func _drive(dt: float) -> void:
	var v := car
	if v == null or not is_instance_valid(v): state = FOOT; return
	global_position = v.global_position; yaw = v.global_rotation.y; speed = v.speed; v.thr = input.gas - (input.brake if v.speed < 1.2 else 0.0); v.brk = input.brake if v.speed >= 1.2 else 0.0; v.st = input.steer; v.hb = input.is_down("hand"); stats.drive += absf(v.speed) * dt
	if v.kind == "bike": rig.play("bars", 0.2); rig.seek(clampf(-v.steer / 0.5, -0.9, 0.9) * 0.5 + 0.5)
	else: rig.play("wheel", 0.2); rig.seek(clampf(-v.steer / 0.62, -0.9, 0.9) * 0.5 + 0.5)
	if input.take("horn"): v.horn = 0.45
	if input.is_down("horn"): v.horn = maxf(v.horn, 0.12)
	if input.take("lights"): v.lights = not v.lights; lamp_auto = false
	if lamp_auto and v.lights != (Vehicle.night > (0.30 if v.lights else 0.36)): v.lights = not v.lights
	_driveby(dt)
	if state != CAR: return
	if input.take("siren") and v.kind in ["police", "ambulance"]: v.siren = not v.siren
	if input.take("cam") and cam: cam.view += 1
	if input.take("car"): leave_car()
	if v.dead: damage(200.0, global_position, Vector3.UP * 5.0, null, "blast")
	elif v.global_basis.y.y < 0.2 and v.linear_velocity.length() < 1.0:
		act_t += dt
		if act_t > 2.0: act_t = 0; leave_car(true)
	else: act_t = 0.0
	if state == CAR and v.global_position.y < -1.6: leave_car(true)
const ONE_HAND := ["pistol", "revolver", "smg"]
var lamp_auto := true; var db_t := 0.0; var db_at := Vector3.INF
func can_driveby() -> bool: return state == CAR and gun in ONE_HAND and int(guns[gun].mag) + int(guns[gun].ammo) > 0
## Shooting from the driver's seat: the arm goes out of the window on the side you look at
func _driveby(dt: float) -> void:
	fire_t -= dt; recoil = lerpf(recoil, 0.0, 1.0 - exp(-6.0 * dt)); db_t -= dt; var A: Arms = Game.arms
	if A == null: return
	if input.take("next"):
		var o: Array = A.ORDER.filter(func(x: String) -> bool: return guns.has(x) and (x in ONE_HAND or x == "fist"))
		if o.size() > 1: select(o[posmod(o.find(gun) + 1, o.size())])
	if gun not in ONE_HAND: input.take("fire"); return
	var I: Dictionary = A.INFO[gun]; var g: Dictionary = guns[gun]; var v := car
	if reload_t > 0.0:
		reload_t -= dt
		if reload_t <= 0.0: var n: int = mini(I.mag - g.mag, g.ammo); g.mag += n; g.ammo -= n
	elif g.mag == 0 and g.ammo > 0: reload_t = 1.5; if Game.audio: Game.audio.at("reload", global_position)
	var pull: bool = input.is_down("fire") if I.get("auto", false) else input.take("fire"); var m := rig.upper()
	if pull: db_t = 1.4; if gun_node == null: _show_gun()
	if db_t <= 0.0:
		if gun_node: gun_node.get_parent().queue_free(); gun_node = null; m.stop(0.25)
		m.twist = lerpf(m.twist, 0.0, 1.0 - exp(-8.0 * dt)); return
	var r := cam.aim_ray(); var ro: Vector3 = r[0]; var rd: Vector3 = r[1]; var q := _drive_target(rd); db_at = q if q != Vector3.INF else ro + rd * 60.0
	var l := v.global_transform.affine_inverse() * db_at; var seat := v.seat(0); var s := 1.0 if l.x > 0.0 else -1.0; var yw := atan2(l.x - seat.x, l.z - seat.z); m.twist = lerp_angle(m.twist, clampf(yw, -2.4, 2.4), 1.0 - exp(-12.0 * dt)); m.pose("aimp", clampf(atan2(l.y - seat.y - 0.6, Vector2(l.x, l.z).length()) / 0.96, -1, 1), 0.12)
	if not pull or fire_t > 0.0 or reload_t > 0.0: return
	if g.mag <= 0:
		fire_t = 0.4; if Game.audio: Game.audio.at("click", global_position)
		return
	g.mag -= 1; fire_t = I.rate; noise = 2.5; stats.shots += 1; var from := v.global_transform * Vector3(s * (v.half().x + 0.2), seat.y + 0.62, seat.z + 0.15); A.fire(self, gun, from, (db_at - from).normalized(), float(I.spread) * (1.0 + recoil) + clampf(absf(v.speed) * 0.0009, 0.0, 0.022)); recoil = minf(recoil + float(I.recoil) * 0.3, 1.4); m.kick = float(I.recoil)
	if Game.crowd: Game.crowd.alarm(global_position, 42.0)
	if Game.traffic: Game.traffic.panic(global_position, 34.0)
	if Game.law: Game.law.crime("shots", global_position)
## The nearest hostile car or person roughly where you look
func _drive_target(d: Vector3) -> Vector3:
	if not auto_aim: return Vector3.INF
	var o := car.global_position + Vector3(0, 1.0, 0); var best := Vector3.INF; var bs := 1e9; var k := 0.80 if input.touch else 0.93; var df := Vector3(d.x, 0, d.z).normalized()
	for v in Vehicle.live:
		if v == car or v.dead or v.owner_tag not in ["law", "tally"]: continue
		var a := v.global_transform * Vector3(0, float(v.M.H) * 0.62, v.mid_z()) - o; var n := a.length(); var c := Vector3(a.x, 0, a.z).normalized().dot(df)
		if n < 65.0 and c > k and n * (1.6 - c) < bs: bs = n * (1.6 - c); best = o + a + v.linear_velocity * (n / 500.0)
	for p: Ped in Game.crowd.peds:
		if p.busy() or p.foe != self or p.state not in [Ped.SHOOT, Ped.FIGHT, Ped.CHASE]: continue
		var a := p.chest() - o; var n := a.length(); var c := Vector3(a.x, 0, a.z).normalized().dot(df)
		if n < 55.0 and c > k and n * (1.6 - c) < bs: bs = n * (1.6 - c); best = o + a
	return best
func leave_car(force := false) -> void:
	var v := car
	if v == null or state not in [CAR, RIDE]: return
	var sp := v.linear_velocity.length(); seat_i = 0 if state == CAR else 1
	if _blocked(v, 0): seat_i = 1
	db_t = 0.0; rig.upper().twist = 0.0; rig.upper().stop(0.1)
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
	v.set_meta("left", Time.get_ticks_msec()); target_car = v; v.thr = 0.0; v.st = 0.0; v.brk = 1.0 if sp < 8.0 else 0.0; v.hb = sp < 8.0
	if sp > 6.5 or force:                                             # bail out
		_detach(v, v.global_transform * (v.seat(0) + Vector3((1.5 if seat_i == 0 else -1.5), 0.0, 0))); state = FOOT; v.driver = null; v.hb = false; car = null; left.emit(v)
		if sp > 6.5: knock(v.linear_velocity * 0.85 + v.global_basis.x * (2.0 if seat_i == 0 else -2.0)); damage(sp * 0.8, global_position, Vector3.ZERO, null, "fall")
		return
	state = EXIT; act = "out"; enter_t = 0.0
	if Game.audio: Game.audio.at("door_open", v.global_position)
	if v.kind == "bike": rig.play("idle", 0.3)
	else: v.set_door(seat_i, 1.05); rig.position = v.seat(seat_i); rig.play("get_out" if seat_i == 0 else "get_out_r", 0.1, 1.0, true)
func _blocked(v: Vehicle, i: int) -> bool: var a := v.global_transform * (v.seat(0) + Vector3(0, 0.4, 0)); return Game.ray(a, v.door_spot(i) + Vector3(0, 0.6, 0), 1).size() > 0
func _detach(v: Vehicle, p: Vector3) -> void:
	if rig.get_parent() != self: rig.get_parent().remove_child(rig); add_child(rig)
	rig.transform = Transform3D(); var g := Game.ray(p + Vector3(0, 1.4, 0), p - Vector3(0, 2.5, 0), 1); global_position = g.position + Vector3(0, 0.03, 0) if g.size() else p; cs.disabled = false; velocity = v.linear_velocity * 0.3; yaw = v.global_rotation.y; want = yaw; rotation = Vector3(0, yaw, 0); reset_physics_interpolation(); air = 0; fall_v = 0; _show_gun()
func _leave_done(v: Vehicle) -> void:
	var y := v.global_rotation.y; _detach(v, v.door_spot(seat_i)); yaw = y - 2.18 if seat_i == 0 else y + 2.18; want = yaw; rotation.y = yaw; state = FOOT; act = ""; v.driver = null; v.engine = false; v.thr = 0; v.brk = 0; v.hb = true; v.set_door(seat_i, 0.0); car = null; rig.play("idle", 0.25); left.emit(v)
	if Game.audio: Game.audio.at("door_close", v.global_position)
func ride(v: Vehicle, i := 2) -> void:
	car = v; state = RIDE; cs.disabled = true
	if rig.get_parent(): rig.get_parent().remove_child(rig)
	v.vis.add_child(rig); rig.transform = Transform3D(Basis(), v.seat(i)); rig.play("ride", 0.0); rig.upper().stop(0.0)
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
func car_hit(dv: float, _other: Object) -> void:
	if cam: cam.add_shake(clampf(dv * 0.09, 0.05, 1.0))
	if dv > 6.0 and car: damage((dv - 6.0) * 2.6 * (2.0 if car.kind == "bike" else 1.0), global_position, Vector3.ZERO, null, "crash")
	if car and car.kind == "bike" and dv > 7.5 and state == CAR: leave_car(true); knock(vel() * 0.6 + Vector3.UP * 3.0 + Vector3(sin(yaw), 0, cos(yaw)) * dv * 0.6)
	if Game.mobile: Input.vibrate_handheld(int(clampf(dv * 14.0, 20, 180)))
# ------------------------------------------------------------------ health
func damage(n: float, at: Vector3, push: Vector3, by: Object = null, how := "bullet") -> void:
	if god or state in [DEADS, SCENE] or hp <= 0.0: return
	if (by is Ped or by is Vehicle) and how in ["bullet", "blunt"] and Game.law: n *= Game.law.hard if how == "bullet" else 0.35 + Game.law.hard
	if how in ["bullet", "blunt", "blast"] and armor > 0.0: var a := minf(armor, n * 0.75); armor -= a; n -= a
	hurt_from = (by.global_position - global_position) if by is Node3D and by != self else -push; hp -= n; since_hurt = 0.0; hurt.emit(n); stats.taken = stats.get("taken", 0.0) + n
	if cam: cam.add_shake(clampf(n * 0.02, 0.05, 0.6))
	if Game.fx and how == "bullet" and not seated(): Game.fx.blood(at, push)
	if rig: rig.fx(wet, clampf(1.0 - hp / max_hp, 0, 0.8) * (0.8 if how != "fall" else 0.5))
	if Game.audio and how != "crash": Game.audio.grunt(self, n)
	if hp <= 0.0: _die(push, how)
	elif on_foot() and state == FOOT and (push.length() > 5.5 and how in ["blast", "car", "blunt"]): knock(push)
	elif state == FOOT and n > 5.0 and how in ["blunt", "bullet"] and not aiming and act == "": rig.upper().play("hit_f", 0.05, false, 1.0, true)
func run_over(v: Vehicle, vv: Vector3, s: float) -> void:
	if state not in [FOOT, SWIM] or t < 1.0: return
	knock(vv * 0.7 + Vector3.UP * clampf(1.2 + s * 0.15, 1, 5)); damage(s * s * 0.16, global_position + Vector3.UP, Vector3.ZERO, v.driver, "car")
	if v.brain is RoadCar: v.brain.shock = 2.5
func knock(push: Vector3) -> void:
	if down or state in [DEADS, SCENE]: return
	down = true; aiming = false; swing = []; reload_t = 0; throwing = 0; act = ""; cs.set_deferred("disabled", true); state = DOWNED
	if rig.mod: rig.mod.stop(0.05); rig.mod.gaze = Vector3.INF
	ragd = Game.crowd.ragdoll(self, push) if Game.crowd else null; velocity = Vector3.ZERO; act_t = 0.0
	if ragd == null: act = "up"; act_t = Rig.length("up_back") - 0.2; rig.play("up_back", 0.1, 1.0, true)
func _downed(dt: float) -> void:
	if ragd == null and act == "up":
		act_t -= dt
		if act_t <= 0.0: act = ""; down = false; state = FOOT; cs.disabled = false; velocity = Vector3.ZERO; global_position.y += 0.03; reset_physics_interpolation()
func _die(push: Vector3, how: String) -> void:
	hp = 0.0; stats.downs += 1; aiming = false; var v := car
	if seated() and v: v.driver = null; v.thr = 0; _detach(v, v.global_transform * v.seat(0) + Vector3(0, 0.3, 0)); car = null
	var had := ragd; state = DEADS; cs.set_deferred("disabled", true); down = true; swing = []; reload_t = 0
	if rig.mod: rig.mod.stop(0.05); rig.mod.gaze = Vector3.INF
	if had == null: ragd = Game.crowd.ragdoll(self, push if push.length() > 1.0 else Vector3(sin(yaw), 0.2, cos(yaw)) * -1.6) if Game.crowd else null
	velocity = Vector3.ZERO; died.emit(how)
func revive(p: Vector3, y: float) -> void:
	for d in (Game.crowd.dolls.duplicate() if Game.crowd else []):
		if d.ped == self: d.clear_bodies(); d.queue_free(); Game.crowd.dolls.erase(d)
	ragd = null; down = false; state = FOOT; act = ""; hp = max_hp; armor = 0; stamina = 100; cs.disabled = false; wet = 0; rig.fx(); rig.transform = Transform3D(); rig.sk.reset_bone_poses(); rig.clip = ""; rig.play("idle", 0.0); warp(p, y); car = null; select("fist")
func _process(dt: float) -> void:
	if rig == null: return
	if wet > 0.0 and state != SWIM: wet = maxf(wet - dt * 0.02, 0.0)
	var d := cam.global_position.distance_to(rig.global_position) if cam else 3.0; rig.set_lod(0 if d < 16.0 else 1)
	if state == CAR: rig.ap.advance(dt); rig.mod.step(dt)
	elif state != DEADS or ragd != null: rig.advance(dt)
	RenderingServer.global_shader_parameter_set("g_player", Vector4(global_position.x, global_position.y, global_position.z, 0.75 if not seated() else 1.6))
