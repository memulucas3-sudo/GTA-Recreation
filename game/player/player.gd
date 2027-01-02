class_name Player extends CharacterBody3D
## The person you play. On foot: walk, run, sprint, jump, climb, swim, crouch, fight, aim. In vehicles: drive or ride.
signal died(how: String); signal hurt(n: float); signal entered(v: Vehicle); signal left(v: Vehicle)
enum {FOOT, ENTER, CAR, EXIT, CLIMB, DOWNED, DEADS, SCENE, SWIM, RIDE}
var input: Controls; var rig: Rig; var cam: FollowCam; var state := FOOT; var yaw := 0.0; var want := 0.0; var ground := 0.0; var act := ""; var act_t := 0.0; var hurt_from := Vector3.ZERO; var hp := 100.0; var armor := 0.0; var stamina := 100.0; var max_hp := 100.0; var down := false; var aiming := false; var pull_t := 0.0; var up_t := 0.0; var crouch := false; var car: Vehicle; var seat_i := 0; var target_car: Vehicle; var who := "jude"; var t := 0.0; var air := 0.0; var fall_v := 0.0; var lift := 0.0; var speed := 0.0; var noise := 0.0; var since_hurt := 99.0; var god := false; var cs: CollisionShape3D; var ragd: Object = null; var feet: Feet
var guns := {"fist": {ammo = 0, mag = 0}}; var gun := "fist"; var gun_node: Node3D; var fire_t := 0.0; var reload_t := 0.0; var combo := 0; var combo_t := -9.0; var swing := []; var lock: Node3D; var auto_aim := true; var recoil := 0.0; var holster := 0.0; var throwing := 0.0; var enter_t := 0.0; var victim: Ped; var spot := Vector3.ZERO; var climb_to := Vector3.ZERO; var climb_h := 0.0; var phone_up := false; var wet := 0.0; var lp := Vector3.ZERO; var stats := {foot = 0.0, drive = 0.0, shots = 0, downs = 0}
func _init() -> void:
	collision_layer = 4; collision_mask = 1 | 2 | 8; cs = CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.27; c.height = 1.72; cs.shape = c; cs.position.y = 0.88; add_child(cs); set_meta("player", true); feet = Feet.new(self)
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
var carry := Vector3.ZERO          # set down somewhere else without anything moving in the picture: the camera catches up gently
func cam_lift() -> Vector3: return Vector3(0, lift, 0) + carry
func busy() -> bool: return state != FOOT or down
## Solid again two physics steps after being put somewhere: moved while solid, the body would strike everything near it with the speed of the jump
func solid() -> void: cs.disabled = true; solid_in = 3; feet.put(); lift = 0.0
var solid_in := 0
## The camera is as good as inside the head: body and weapon only cast their shadow
var faded := false
func fade(on: bool) -> void:
	if on == faded: return
	faded = on; rig.ghost(on)
	if gun_node: gun_node.visible = not on
func warp(p: Vector3, y := 0.0) -> void:
	if state == CLIMB or state == SWIM:                            # off the ladder, out of the water: whoever is put somewhere else starts on his feet
		rungs = []; state = FOOT; act = ""; act_t = 0.0; climb_go = 0.0; rig.position = Vector3.ZERO; solid()
		if rig.core: rig.state(Vector3.ZERO, y); rig.roam(Moves.MEN, 0.0)
	elif not cs.disabled: solid()
	global_position = p; velocity = Vector3.ZERO; yaw = y; want = y; rotation.y = y; ground = p.y; reset_physics_interpolation(); _aim_cam(y, p)
func _aim_cam(y: float, p: Vector3) -> void: if cam: cam.yaw = y; cam.at = p + Vector3(0, 1.5, 0)
func _physics_process(dt: float) -> void:
	t += dt; since_hurt += dt; noise -= dt; holster -= dt
	if solid_in > 0:
		solid_in -= 1
		if solid_in == 0 and state in [FOOT, SWIM, SCENE] and not down: cs.disabled = false
	if input == null: return
	if state != FOOT and rig and rig.core == null and rig.get_parent() == self and (lean_ != Vector2.ZERO or rig.mod and rig.mod.legs > 0.0): lean_ = Vector2.ZERO; turn = 0.0; rig.rotation = Vector3.ZERO; rig.upper().plant(1.0, false, 0.0)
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
	var armed := gun_out(); var pad_aim := input.is_down("aim"); aiming = (pad_aim or ((input.is_down("fire") or pull_t > 0.0 or up_t > 0.0) and armed)) and gun != "fist" and reload_t <= 0.0 and act == "" and feet.on
	if Game.arms and Game.arms.INFO[gun].kind in ["melee", "throw"]: aiming = false
	guard = pad_aim and (gun == "fist" or Game.arms != null and Game.arms.INFO[gun].kind == "melee") and act == "" and feet.on and stamina > 4.0
	var sprint := input.is_down("run") and stamina > 1.0 and mag > 0.5 and not aiming and not crouch; var top := 0.0
	if mag > 0.05:
		if rig.core:                                           # a walk or a jog: nobody moves at the speeds in between
			if mag > (0.56 if jogs else 0.64) != jogs: jogs = not jogs
			top = 5.8 if sprint else (lerpf(2.9, 3.6, clampf((mag - 0.6) / 0.35, 0, 1)) if jogs else lerpf(0.9, 1.6, clampf((mag - 0.15) / 0.45, 0, 1)))
		else: top = 6.1 if sprint else lerpf(1.1, 3.5, clampf((mag - 0.25) / 0.6, 0, 1))
	if aiming: top = minf(top, 1.9)
	if guard: top = minf(top, 1.2)
	if crouch: top = minf(top, 1.5)
	if hp < 22.0: top = minf(top, 3.0)
	if act == "land" and mag > 0.3 and act_t < land_t: act = ""; act_t = 0.0                    # whoever wants on does not wait until he stands straight again
	if act != "" and act != "hop": top *= 0.25
	stamina = clampf(stamina + (-9.0 if sprint and speed > 4.0 else (12.0 if speed < 1.0 else 7.0)) * dt, 0, 100); var on := feet.on; var hv := Vector3(velocity.x, 0, velocity.z)
	if on and top > 0.0: var fn := feet.n; top *= clampf(1.0 + 0.8 * (fn.x * dir.x + fn.z * dir.z) / maxf(fn.y, 0.4) / maxf(mag, 0.1), 0.5, 1.12)          # uphill costs speed
	var own := aiming or guard or (act != "" and act != "hop") or mo != ""; hv = _go(dt, hv, dir, mag, top, own) if on else hv.lerp(dir.normalized() * top if mag > 0.05 else hv, 1.0 - exp(-1.6 * dt)); if mo != "": hv = _motion(dt)
	if act == "roll" and on: hv = Vector3(sin(yaw), 0, cos(yaw)) * lerpf(2.2, 4.6, clampf(act_t / 0.95, 0, 1))
	speed = hv.length(); velocity.x = hv.x; velocity.z = hv.z
	if on:
		if air > 0.18: _land()
		air = 0.0; velocity.y = 0.0; hop = "" if act != "hop" else hop
	else: air += dt; velocity.y -= 13.5 * dt; fall_v = minf(fall_v, velocity.y)
	if input.take("jump") and act == "":
		if not _try_climb() and on: _hop()
	if act == "hop":
		hop_in -= dt
		if hop_in <= 0.0: _leave()
	if input.take("crouch") and on: crouch = not crouch
	crouch = feet.duck(crouch)
	var p0 := global_position; var was_ := speed_; feet.wish = dir.normalized() * top if mag > 0.05 and mo == "" else Vector3.ZERO; feet.go(dt); feet.wish = Vector3.ZERO; lift -= feet.step; speed_ = lerpf(was_, minf(speed, Vector2(global_position.x - p0.x, global_position.z - p0.z).length() / dt), 1.0 - exp(-24.0 * dt)); speed = speed_          # what the legs show is what the body really does
	if state != FOOT: return
	if aiming and cam: want = cam.yaw; yaw = lerp_angle(yaw, want, 1.0 - exp(-20.0 * dt))
	elif lock and act == "strike" and is_instance_valid(lock) and not swing.is_empty() and not swing[3]: var d := Brawl.spot(lock, global_position) - global_position; want = atan2(d.x, d.z); yaw = lerp_angle(yaw, want, 1.0 - exp(-18.0 * dt))
	elif act in ["strike", "reel"]: pass
	elif (guard or fight_t > 0.0 and mag < 0.05 and gun_out() == false) and _nearest_foe(3.6) != null: var d := _nearest_foe(3.6).global_position - global_position; want = atan2(d.x, d.z); yaw = lerp_angle(yaw, want, 1.0 - exp(-9.0 * dt))
	elif mag > 0.05: want = atan2(dir.x, dir.z); if own or not on: yaw = lerp_angle(yaw, want, 1.0 - exp(-(9.0 if on else 3.0) * dt))
	rotation.y = yaw; _touching(hv); _jostle(dt, hv); _weapons(dt); _anim_foot(dt, hv)
	if input.take("car"): try_enter()
	lp = global_position
## Legs have weight: the body turns first and walks where it faces, speed is built up and has to be braked away again
var turn := 0.0; var push_t := 0.0; var speed_ := 0.0; var jogs := false; var lift0 := 0.0
func _go(dt: float, hv: Vector3, dir: Vector3, mag: float, top: float, own: bool) -> Vector3:
	if rig.core:
		var g := feet.open(dir.normalized() * top, dt) if mag > 0.05 else Vector3.ZERO; var to := cam.yaw if aiming and cam else (want if own else ((atan2(g.x, g.z) if g else atan2(dir.x, dir.z)) if mag > 0.05 else yaw))
		rig.state(hv, yaw); var q := rig.drive(dt, g, to); turn = q.w
		if not own: yaw = q.z; want = to
		return Vector3(q.x, 0.0, q.y)
	var sp := hv.length()
	if own:                                             # sidestepping: the eyes stay on something else
		turn = 0.0; return hv.move_toward(dir.normalized() * top if mag > 0.05 else Vector3.ZERO, (12.0 if mag > 0.05 else 15.0) * dt)
	if mag < 0.05: turn = move_toward(turn, 0.0, dt * 60.0); yaw += turn * dt; return hv.move_toward(Vector3.ZERO, (9.5 + sp * 0.6) * dt)
	var da := wrapf(atan2(dir.x, dir.z) - yaw, -PI, PI); var rate := lerpf(13.0, 4.4, clampf(sp / 6.0, 0.0, 1.0)); turn = move_toward(turn, clampf(da * 9.0, -rate, rate), dt * 90.0); yaw += turn * dt
	var al := cos(wrapf(atan2(dir.x, dir.z) - yaw, -PI, PI)); var goal := top * clampf(0.35 + 0.65 * al, 0.16, 1.0)
	if al < -0.3 and sp > 2.4: goal = 0.4                 # turning right round at a run: plant the feet first
	sp = move_toward(maxf(sp, minf(goal, 0.7)), goal, ((8.0 if sp < 3.5 else 4.6) if goal > sp else 12.0) * dt)
	var f := Vector3(sin(yaw), 0, cos(yaw)); var was := hv.normalized() if hv.length() > 0.3 else f; if was.dot(f) < -0.9: was = f
	return was.slerp(f, 1.0 - exp(-15.0 * dt)).normalized() * sp
## Light things in the way get kicked aside, heavy ones stop you
func _touching(hv: Vector3) -> void:
	var F: PropField = Game.world.props if Game.world else null; if F == null or hv.length() < 0.5: return
	var L := feet.touched.duplicate(); var f := hv.normalized(); var h := Game.ray(global_position + Vector3(0, 0.13, 0), global_position + Vector3(0, 0.13, 0) + f * (0.30 + hv.length() * 0.03), 8)
	if h.size(): L.append([h.collider, h.rid, h.position, h.normal])                    # what the shins meet: small things on the ground
	for c: Array in L:
		if absf(c[3].y) > 0.6 or c[0] != F: continue
		var K = F.kind_of(c[1]); if K == null or K.meta.phys != "loose" or float(K.meta.mass) > 45.0 or K.name in ["pallet", "mattress"]: continue
		var m := float(K.meta.mass); var k := clampf(1.15 - m / 60.0, 0.35, 1.1); var n_ := F.loose.size(); F.smash(c[1], hv * k + Vector3.UP * 0.5 * k, c[2], true); if F.loose.size() > 0 and (F.loose.size() > n_ or n_ == F.max_loose): F.loose[-1].pass_by(self)
		if Game.audio: Game.audio.at("knock" if K.meta.get("snd", "") != "metal" else "clang", c[2], -9.0 if hv.length() < 3.0 else -4.0)
		var left_ := 1.0 - clampf(m / 70.0, 0.05, 0.5); velocity.x = hv.x * left_; velocity.z = hv.z * left_
		if m > 14.0 and hv.length() > 3.0: rig.upper().jolt(Vector3(0, 0, -1), 0.45, true)
		return
## Other people are solid: a walk nudges them aside, a run throws them off their stride, a sprint knocks them over
func _jostle(dt: float, hv: Vector3) -> void:
	push_t -= dt; if Game.crowd == null or down: return
	for p: Ped in Game.crowd.peds:
		var d := p.global_position - global_position
		if absf(d.x) > 0.6 or absf(d.z) > 0.6 or absf(d.y) > 1.3 or p.state in [Ped.DEAD, Ped.DOWN, Ped.RIDE] or p == victim: continue
		d.y = 0.0; var l := d.length(); if l > 0.54: continue
		var n := d / l if l > 0.02 else Vector3(sin(yaw), 0, cos(yaw)); var hard := (hv - Vector3(p.vel.x, 0, p.vel.z)).dot(n); var fixed: bool = p.keep or p.state == Ped.SCENE or p.tag == "keeper" or p.act == "up"
		if p.foe == self and p.state == Ped.FIGHT or mo != "" and hard < 3.0: continue           # fighters keep their own distance
		if not fixed: p._shove(n * (0.54 - l) * 0.7)
		feet.shift(-n * (0.54 - l) * (1.0 if fixed else 0.3)); var into := maxf(hv.dot(n), 0.0)
		if into > 0.0: var sd := Vector3(-n.z, 0, n.x); velocity += sd * (1.0 if hv.dot(sd) >= 0.0 else -1.0) * into * 0.55 - n * into * (1.0 if fixed else 0.35)       # and round them
		if hard < 1.0 or push_t > 0.0 or fixed: continue
		push_t = 0.7; var q := Basis(Vector3.UP, -p.yaw) * n; var me := Basis(Vector3.UP, -yaw) * -n; rig.upper().jolt(me, clampf(hard * 0.14, 0.2, 0.9)); if cam: cam.add_shake(clampf(hard * 0.05, 0.0, 0.3))
		if Game.audio: Game.audio.at("drop" if hard > 4.3 else "punch", (p.chest() + eye()) * 0.5, -13.0 + minf(hard, 6.0) * 1.3, 0.85)
		if hard < 2.5:
			p.rig.upper().jolt(q, 0.5); p.wary = 5.0; if randf() < 0.5: p.say("bump")
		elif hard < 4.5 or p.hp0 > 90.0 or randf() < 0.3: velocity *= 0.6; p.perform("stagger" if q.z < -0.5 else ("hit_b" if q.z > 0.5 else ("hit_l" if q.x < 0.0 else "hit_r")), 0.0, 0.07); p.rig.upper().jolt(q, 0.8); p.shoved(self, false)
		else: velocity *= 0.4; p.knock(n * hard * 0.62 + Vector3.UP * 0.7); p.shoved(self, true); if Game.audio: Game.audio.cry(self, "effort", 0.8)
		return
func _land() -> void:
	var v := -fall_v; fall_v = 0.0; var was := hop; hop = ""
	if v > 13.0: damage((v - 12.0) * 9.0, global_position, Vector3(0, -1, 0), null, "fall")
	if hp <= 0.0: return
	if rig.core: _give(v, was)
	elif v > 9.0 and speed > 2.0: act = "roll"; act_t = Rig.length("roll"); rig.play("roll", 0.08, 1.0, true)
	elif v > 5.0: act = "land"; act_t = 0.34; rig.play("land", 0.06, 1.0, true)
	if Game.audio:
		Game.audio.step(global_position, 1.6)
		if v > 7.0: Game.audio.at("drop", global_position, -6.0); Game.audio.cry(self, "ugh", 0.8)
	if v > 4.0 and cam: cam.bump(clampf(v * 0.012, 0.0, 0.16)) if cam.has_method("bump") else null
# ------------------------------------------------------------------ jumping and landing
## Recorded jumps (tools/art/motionpack.py, HOPS): the legs push first, then the body leaves the ground and the flight is shown at the pace
## at which it really flies; at the end the legs reach for the ground and give way under the weight.
const PULL := 13.5
var hop := ""; var hop_in := 0.0; var hop_v := 0.0; var hop_end := 0.0; var land_t := 0.0
func _hop() -> void:
	crouch = false; stamina = maxf(stamina - 6.0, 0.0); hop_v = _clear(4.5)
	if rig.core == null: hop_in = 0.0; act = "hop"; rig.play("jump" if speed < 2.6 else "leap", 0.08, 1.0, true); rig.seek(0.42 if speed < 2.6 else 0.0); return
	var slow := speed < 1.7; hop = ("hop" if slow else (["hop_run", "hop_run_b", "hop_far"][randi() % 3] if speed > 4.2 else "hop_run_b")); var up := Rig.hit_at(hop)
	act = "hop"; act_t = 0.0; rig.upper().stop(0.12); hop_in = maxf(up - rig.cue(hop, up - (0.26 if slow else 0.15), up - (0.17 if slow else 0.06), 0.13), 0.02)
func _leave() -> void:
	act = ""; velocity.y = hop_v; feet.leap(); air = 0.01; fall_v = 0.0; var T := 2.0 * hop_v / PULL; hop_end = T + 0.24
	if rig.core: rig.core.pace(rig.k, (Rig.reach(hop) - Rig.hit_at(hop)) / T)
	if Game.audio and randf() < 0.4: Game.audio.cry(self, "effort", 1.5)
## A fence in the way is jumped as high as it takes
func _clear(v: float) -> float:
	var f := Vector3(sin(yaw), 0, cos(yaw)); var p := global_position
	for h: float in [0.5, 0.75, 1.0, 1.2]:
		var r := Game.ray(p + Vector3(0, h, 0), p + Vector3(0, h, 0) + f * (1.1 + speed * 0.35), 1 | 2 | 8)
		if r.is_empty(): continue
		var o: Vector3 = Vector3(r.position.x, p.y, r.position.z) + f * 0.04; var d := Game.ray(o + Vector3(0, 1.75, 0), o + Vector3(0, 0.3, 0), 1 | 2 | 8)
		if d.size(): v = maxf(v, sqrt(2.0 * PULL * maxf(d.position.y - p.y - 0.30, 0.0)))
	return minf(v, 5.3)
## The ground is there again: how deep the knees give and what follows depends on how hard it came
func _give(v: float, was: String) -> void:
	var c := rig.core; act = ""; act_t = 0.0
	if v > 9.0 and speed > 2.0: act = "roll"; act_t = 0.95; rig.cue("m_roll", 0.48, 0.60, 0.16, 1.05, 0)
	elif v > 7.2 and speed < 2.0: act = "land"; act_t = 1.05; land_t = 0.55; rig.cue("m_jump-land", 0.04, 0.10, 0.10, 1.2, 0); c.put(rig.k, Moves.DIP, 1.0)
	elif speed < 1.3: act = "land"; act_t = 0.62; land_t = 0.42; var d := Rig.reach("hop"); rig.cue("hop", d - 0.03, d + 0.03, 0.12); c.put(rig.k, Moves.DIP, clampf((v - 3.5) * 0.9, 0.0, 4.0))
	else: velocity.x *= 0.88; velocity.z *= 0.88; rig.roam(Moves.MEN, 0.14); c.put(rig.k, Moves.DIP, clampf(v * 0.85 - 0.5, 0.0, 6.0) if was != "" or v > 2.5 else 0.6)
var lean_ := Vector2.ZERO; var pace_ := 0.0
func _anim_foot(dt: float, hv: Vector3) -> void:
	if rig.core: _anim_core(dt, hv); return
	lift = lerpf(lift, 0.0, 1.0 - exp(-12.0 * dt)); rig.position.y = lift; var u := rig.upper(); var sky := air > 0.12 or not feet.on and rig.clip in ["jump", "leap"]; var on := not sky; var f := Vector3(sin(yaw), 0, cos(yaw)); var a := (hv.dot(f) - pace_) / maxf(dt, 0.001); pace_ = hv.dot(f)
	var tip := Vector2(clampf(a * 0.013, -0.13, 0.12) + clampf(speed - 3.0, 0.0, 3.0) * 0.016, clampf(turn * speed * 0.0105, -0.20, 0.20)) if on and mo == "" and act == "" else Vector2.ZERO; lean_ = lean_.lerp(tip, 1.0 - exp(-8.0 * dt)); rig.rotation = Vector3(lean_.x, 0, -lean_.y); u.plant(dt, on and mo == "" and act != "roll", global_position.y + rig.position.y)
	if act_t > 0.0:
		act_t -= dt
		if act_t <= 0.0: act = ""; mo = ""
	if act in ["roll", "land"] or (act != "" and act_t > 0.0): pass
	elif sky:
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
	elif fight_t > 0.0 and gun in ["fist", "bat"]: rig.play("fight" if gun == "fist" else "bat_ready", 0.25)
	else: rig.play("idle", 0.3)
	if aiming: var p := clampf(cam.pitch / deg_to_rad(55.0), -1, 1); u.pose(Arms.pose_of(gun), p, 0.12)
	elif reload_t > 0.0 or swing.size() or throwing > 0.0: pass
	elif guard: u.play("block", 0.09, false)
	elif armed_long() and act == "": u.play("carry", 0.25, false)
	elif phone_up: u.play("phone", 0.3, false)
	elif u.clip in ["aimp", "raimp", "tubep", "carry", "phone", "block"] or u.done(): u.stop(0.22)
	if rig.lod == 0 and lock == null and cam and not aiming: var q := cam.global_position - cam.global_basis.z * 14.0; u.gaze = q if (Basis(Vector3.UP, -yaw) * (q - eye())).z > 0 and speed < 1.0 else Vector3.INF
	else: u.gaze = Vector3.INF
## The same on the motion core: it knows where the body is and wants to go, and finds the steps for it
func _anim_core(dt: float, hv: Vector3) -> void:
	lift0 = lift; lift = lerpf(lift, 0.0, 1.0 - exp(-12.0 * dt)); var u := rig.upper(); var sky := air > 0.12 or not feet.on and hop != ""; var on := not sky
	rig.fist = 1.0 if gun == "fist" and (fight_t > 0.0 or guard or swing.size()) and act == "" else 0.0
	u.plant(dt, on and act != "roll", global_position.y + lift); rig.core.put(rig.k, Moves.BANK, clampf(turn * speed * 0.009, -0.16, 0.16) if on and mo == "" and act == "" and speed > 1.8 else 0.0)
	if act_t > 0.0:
		act_t -= dt
		if act_t <= 0.0: act = ""; mo = ""
	if act in ["roll", "land", "hop"] or (act != "" and act_t > 0.0): pass
	elif sky:
		if hop == "" and rig.clip != "m_freefall": var d := Rig.reach("hop"); hop = "hop"; hop_end = 0.62; rig.cue(hop, d - 0.16, d - 0.08, 0.30, 0.2)          # walked off an edge: the legs reach down
		if rig.clip != "m_freefall":
			if rig.core.time(rig.k) > Rig.reach(hop) - 0.035: rig.core.pace(rig.k, 0.0)                                            # legs out, waiting for the ground
			if air > hop_end: rig.play("m_freefall", 0.35)
	elif crouch: rig.roam(Moves.CROUCH, 0.25)
	elif aiming or guard: rig.roam(Moves.MEN | Moves.SIDE, 0.2)
	elif speed < 0.3 and fight_t > 0.0 and gun in ["fist", "bat"]: rig.play("fight" if gun == "fist" else "bat_ready", 0.25)
	else: rig.roam(Moves.HURT if hp < 22.0 and speed_ < 1.5 else Moves.MEN)
	if aiming: var p := clampf(cam.pitch / deg_to_rad(55.0), -1, 1); u.pose(Arms.pose_of(gun), p, 0.12)
	elif reload_t > 0.0 or swing.size() or throwing > 0.0: pass
	elif guard: u.play("block", 0.09, false)
	elif armed_long() and act == "": u.play("carry", 0.25, false)
	elif phone_up: u.play("phone", 0.3, false)
	elif u.clip in ["aimp", "raimp", "tubep", "carry", "phone", "block"] or u.clip != "" and u.done(): u.stop(0.22)
	if rig.lod == 0 and lock == null and cam and not aiming: var q := cam.global_position - cam.global_basis.z * 14.0; u.gaze = q if (Basis(Vector3.UP, -yaw) * (q - eye())).z > 0 and speed < 1.0 else Vector3.INF
	else: u.gaze = Vector3.INF
## Wind up, step in and let go (the hand opens 0.88 s into the recording); on the move only the upper body does it
func _throw() -> void:
	throwing = 0.95; want = cam.yaw; yaw = want
	if rig.core == null: rig.upper().play("throw", 0.08, false, 1.0, true); return
	throwing = 1.02
	if speed < 0.6 and feet.on and not crouch: act = "throw"; act_t = 1.02; rig.upper().stop(0.1); rig.cue("m_grenade-throw", 0.13, 0.13, 0.13, 1.5, 0)
	else: rig.upper().play("m_grenade-throw", 0.12, false, 1.5, true); rig.core.up_set(rig.k, 3, 0.13)
func armed_long() -> bool: return gun_out() and Game.arms.INFO[gun].get("two", false)
func _swim(dt: float, dir: Vector3, mag: float) -> void:
	var tv := dir * (1.6 if not input.is_down("run") else 2.4); velocity = velocity.lerp(Vector3(tv.x, (-0.42 - global_position.y) * 3.0, tv.z), 1.0 - exp(-3.0 * dt)); speed = Vector2(velocity.x, velocity.z).length(); wet = 1.0; feet.drift(dt); air = 0; fall_v = 0
	if mag > 0.05: want = atan2(dir.x, dir.z); yaw = lerp_angle(yaw, want, 1.0 - exp(-4.0 * dt)); rotation.y = yaw
	var core := rig.core != null; hop = ""
	if speed > 0.5: rig.play("m_swim-fwd" if core else "swim", 0.4, clampf(speed / 1.6, 0.7, 1.5)); rig.position.y = lerpf(rig.position.y, 0.12 if core else 0.30, 1.0 - exp(-5.0 * dt))
	else: rig.play("m_swim-idle" if core else "tread", 0.4); rig.position.y = lerpf(rig.position.y, -1.20 if core else 0.0, 1.0 - exp(-5.0 * dt))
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
	rungs = q; state = CLIMB; act_t = 0.0; toward = 0.0; velocity = Vector3.ZERO; cs.disabled = true; yaw = PI * 0.5; want = yaw; rig.upper().stop(0.1); rig.play("m_climb-ladder" if rig.core else "ladder", 0.25, 1.48 if rig.core else 1.0, true); rig.position.y = 0.0; lift = 0.0; lift0 = 0.0; if Game.audio: Game.audio.at("splash", global_position, -8.0)
func _ladder(dt: float) -> void:
	act_t += dt; rotation.y = lerp_angle(rotation.y, yaw, 1.0 - exp(-10.0 * dt)); var x: float = rungs[0]; var top: float = rungs[1]; var p := global_position; p.x = lerpf(p.x, x - 0.54, 1.0 - exp(-9.0 * dt)); p.z = lerpf(p.z, float(rungs[2]), 1.0 - exp(-9.0 * dt))
	if act_t > 0.3:
		p.y += 0.63 * 1.6 * dt
		if rig.core == null: rig.stride("ladder", 0.63 * 1.6, 0.2)
	global_position = p; wet = maxf(wet, 0.8)
	if p.y >= top - 1.12: climb_to = Vector3(x + 0.9, top, float(rungs[2])); climb_h = top - p.y; spot = Vector3(x - (0.60 if rig.core else 0.36), p.y, float(rungs[2])); rungs = []; act_t = 0.0; _grip_edge()
func _try_climb() -> bool:
	var f := Vector3(sin(yaw), 0, cos(yaw)); var p := global_position; var r := {}
	for h in [0.55, 0.95, 1.4]: r = Game.ray(p + Vector3(0, h, 0), p + Vector3(0, h, 0) + f * (0.95 + minf(speed, 6.0) * 0.09), 1 | 2 | 8); if r.size(): break
	if r.is_empty() or r.normal.dot(f) > -0.4: return false
	var o: Vector3 = Vector3(r.position.x, p.y, r.position.z) + f * 0.36; var d := Game.ray(o + Vector3(0, 2.75, 0), o + Vector3(0, 0.45, 0), 1 | 2 | 8)
	if d.is_empty() or d.normal.y < 0.7: return false
	var H: float = d.position.y - p.y
	if H < 0.5 or H > 2.5: return false
	if Game.ray(d.position + Vector3(0, 0.1, 0), d.position + Vector3(0, 1.6, 0), 1).size() or Game.ray(p + Vector3(0, 1.2, 0), p + Vector3(0, H + 0.8, 0), 1).size(): return false
	var n: Vector3 = r.normal; n.y = 0; yaw = atan2(-n.x, -n.z); want = yaw; rotation.y = yaw; state = CLIMB; climb_to = d.position; climb_h = H; act_t = 0.0; velocity = Vector3.ZERO; var back := Vector3(r.position.x, p.y, r.position.z) + n.normalized() * 0.36; spot = back; cs.disabled = true; crouch = false; hop = ""; rig.upper().stop(0.05); climb_go = speed; _grip_edge(); return true
## Up over an edge: low ones are vaulted with one hand and a foot, high ones are gripped, pulled up to and climbed. The recordings carry their
## own way up and ahead ("way": x left, y ahead, z height of the lower foot), stretched to the height of this edge
var climb_c := ""; var climb_t := 0.0; var climb_go := 0.0; var climb_0 := Vector3.ZERO; var climb_y := 0.0
func _grip_edge() -> void:
	if rig.core == null: rig.play("climb", 0.1, 1.15, true); return
	lift = 0.0; lift0 = 0.0; rig.position.y = 0.0; climb_y = global_position.y; climb_c = "vault" if climb_h < 1.32 else "ledge"; var f := Vector3(sin(yaw), 0, cos(yaw)); climb_t = 0.0
	if climb_c == "ledge":                                       # where in the recording the lower foot is as far below the edge as now
		while climb_t < 1.6 and rig.core.way(Moves.id.ledge, climb_t).z < Rig.reach("ledge") - climb_h: climb_t += 0.02
	spot = Vector3(spot.x, climb_y, spot.z) - f * ((0.72 if climb_c == "vault" else 0.27) - 0.36); climb_0 = global_position; climb_t = rig.cue(climb_c, climb_t, climb_t + (0.05 if climb_c == "vault" else 0.0), 0.16, _climb_pace(), -1 if climb_c == "vault" else 0); act_t = climb_t
	if Game.audio: Game.audio.cry(self, "effort", 1.0)
func _climb_pace() -> float: return 0.80 if climb_c == "vault" else 1.75
func _climb(dt: float) -> void:
	if rungs.size(): _ladder(dt); return
	if rig.core == null:
		act_t += dt; var L := Rig.length("climb") / 1.15; global_position = global_position.lerp(spot, 0.25); rig.position.y = (climb_h - 1.15) * smoothstep(0.0, 0.32, act_t)
		if act_t >= L - 0.03: var g := Vector3(sin(yaw), 0, cos(yaw)); global_position = Vector3(spot.x, climb_to.y + 0.02, spot.z) + g * 0.74; rig.position.y = 0; solid(); state = FOOT; velocity = g * 1.0; rig.play("idle", 0.0); rig.advance(0.001); reset_physics_interpolation(); act_t = 0.0
		return
	var f := Vector3(sin(yaw), 0, cos(yaw)); var low := climb_c == "vault"; climb_t += dt * _climb_pace(); var w: Vector3 = rig.core.way(Moves.id[climb_c], climb_t); var w0: Vector3 = rig.core.way(Moves.id[climb_c], act_t); var top := Rig.reach(climb_c)
	var h := w.z * climb_h / top if low else maxf(w.z - (top - climb_h), 0.0); climb_0 = climb_0.lerp(spot, 1.0 - exp(-14.0 * dt)) if climb_0.distance_to(spot) < 0.25 else climb_0.move_toward(spot, maxf(climb_go, 2.4) * 1.2 * dt); rotation.y = lerp_angle(rotation.y, yaw, 1.0 - exp(-16.0 * dt))
	global_position = Vector3(climb_0.x, climb_y + minf(h, climb_h), climb_0.z) + f * (w.y - w0.y + (0.0 if low else 0.24 * smoothstep(1.0, 1.9, climb_t)))
	if climb_t >= (0.60 if low else 2.30):
		global_position.y = climb_to.y + 0.01; solid(); state = FOOT; act = ""; act_t = 0.0; fall_v = 0.0; air = 0.0; var go := input.move.length() > 0.3 if input else false; velocity = f * ((clampf(climb_go, 1.6, 3.4) if go else 1.0) if low else (0.8 if go else 0.0)); speed = velocity.length(); speed_ = speed
		rig.state(velocity, yaw); rig.roam(Moves.MEN, 0.30)
# ------------------------------------------------------------------ weapons
func _weapons(dt: float) -> void:
	fire_t -= dt; combo_t = combo_t if swing.is_empty() else t; recoil = lerpf(recoil, 0.0, 1.0 - exp(-6.0 * dt)); var A = Game.arms
	if A == null: return
	var I: Dictionary = A.INFO[gun]; var g: Dictionary = guns[gun]
	fight_t -= dt; poise -= dt; counter -= dt
	if swing.size() and rig.stop_t <= 0.0:
		swing[1] -= dt
		if swing[1] <= 0.0 and not swing[3]: swing[3] = true; _connect_hit()
		swing[2] -= dt
		if swing[2] <= 0.0:
			swing = []; lock = null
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
		var auto: bool = I.get("auto", false); pull_t = maxf(pull_t - dt, 0.0); up_t = maxf(up_t - dt, 0.0)
		if not auto and input.take("fire"): pull_t = 0.5                     # a tap is remembered until the gun is up
		var pull: bool = input.is_down("fire") if auto else pull_t > 0.0
		if pull and aiming and fire_t <= 0.0 and reload_t <= 0.0 and rig.mod.w > 0.75:
			pull_t = 0.0; up_t = 0.8
			if g.mag > 0: _shoot(I, g)
			elif g.ammo > 0: reload()
			else:
				fire_t = 0.4
				if Game.audio: Game.audio.at("click", global_position)
	elif I.kind == "throw":
		if input.take("fire") and throwing <= 0.0 and g.ammo > 0: _throw()
	elif feet.on and (act == "" or (act == "strike" and swing.size() and swing[3] and swing[1] < -(0.10 + 0.05 * Brawl.weight(swing[0])))) and input.take("fire"): guard = false; _strike(I)
func _throw_dir() -> Vector3: var d: Vector3 = cam.aim_ray()[1]; return (d + Vector3.UP * 0.32).normalized()
func reload() -> void:
	if reload_t > 0.0: return
	var I: Dictionary = Game.arms.INFO[gun]; reload_t = Rig.length("rreload" if I.get("two", false) else "reload") * float(I.get("rl", 1.0)); rig.upper().play("rreload" if I.get("two", false) else "reload", 0.12, false, 1.0 / float(I.get("rl", 1.0)), true)
	if Game.audio: Game.audio.reload(gun, global_position)
func _shoot(I: Dictionary, g: Dictionary) -> void:
	g.mag -= 1; fire_t = I.rate; noise = 2.5; stats.shots += 1; var r := cam.aim_ray(); var o: Vector3 = r[0]; var d: Vector3 = r[1]; var hit := Game.ray(o + d * 1.0, o + d * 220.0, 1 | 2 | 4 | 8 | 32, [get_rid()]); var tgt: Vector3 = hit.position if hit.size() else o + d * 220.0
	var as_: Vector3 = Game.arms.assist(o, d, self) if auto_aim else Vector3.INF
	if as_ != Vector3.INF: tgt = as_
	var mz: Vector3 = Game.arms.muzzle(gun_node); var sp := float(I.spread) * (0.55 if crouch else 1.0) * (1.0 + recoil * 1.4) * (1.35 if speed > 0.5 else 1.0); var near := tgt.distance_to(eye()) < 3.5; Game.arms.fire(self, gun, mz, (tgt - (eye() if near else mz)).normalized(), sp, eye() if near else Vector3.INF); recoil = minf(recoil + float(I.recoil) * 0.35, 1.5); rig.mod.kick = 1.0 * float(I.recoil); rig.mod.kick_up = 0.8 * float(I.recoil); cam.pitch += 0.010 * float(I.recoil); cam.yaw += randf_range(-0.004, 0.004) * float(I.recoil); cam.add_shake(0.10 * float(I.recoil))
	if Game.crowd: Game.crowd.alarm(global_position, 42.0)
	if Game.traffic: Game.traffic.panic(global_position, 34.0)
	if Game.law: Game.law.crime("shots", global_position)
	if g.mag == 0 and g.ammo > 0: get_tree().create_timer(0.25).timeout.connect(func(): if gun_out() and guns[gun].mag == 0: reload())
# ------------------------------------------------------------------ fists, boots and bars
var runs: Array = []; var guard := false; var counter := 0.0; var mo := ""; var mo_t := 0.0; var mo_w := 0.0; var poise := 0.0; var fight_t := 0.0; var beat := 0
func in_fight() -> bool: return fight_t > 0.0
var said_t := 0.0
## A remark in the heat of the moment, not too often and never over somebody in the story
func mutter(kind: String, chance := 0.5) -> void:
	if t < said_t or randf() > chance or Game.story and Game.story.speaking: return
	var q := Lines.hero(kind, who); var n: float = 1.2 + String(q[0]).length() * 0.05; said_t = t + 7.0
	if Game.audio and Game.audio.has_clip(q[1]): n = maxf(Game.audio.voice(q[1], self), 0.5)
	if Game.hud: Game.hud.speak(self, q[0], n + 0.4)
## One more blow. What it is depends on the run so far and on the state of the one in front of you.
func _strike(_I: Dictionary) -> void:
	lock = _nearest_foe(3.1); var bat := gun != "fist"; var c := ""; var l := 9.0; var low := lock != null and Brawl.lying(lock); var e := Vector3.ZERO
	if lock: e = Brawl.spot(lock, global_position) - global_position; e.y = 0.0; l = e.length()
	if low and l > 2.1: lock = null; low = false; l = 9.0
	if t - combo_t > 0.75 or runs.is_empty() or combo >= runs.size(): combo = 0; var n := Brawl.RUNS.filter(func(q: Array) -> bool: return q != runs); runs = n[randi() % n.size()]
	if low: c = "chop" if bat else ("punt" if l > 1.15 or randf() < 0.35 else "stomp")
	elif bat: c = "swing" if gun == "bat" else "club"
	elif counter > 0.0: c = ["uppercut", "haymaker"][randi() % 2]
	elif lock is Ped and lock.daze > 0.0: c = ["haymaker", "uppercut", "kick"][randi() % 3]
	elif l < 0.60 and beat % 2 == 1: c = "knee"
	else: c = runs[combo]
	combo += 1; beat += 1; combo_t = t; fight_t = 4.0; swing = [c, Rig.hit_at(c), Rig.length(c), false]; mo = c; mo_t = 0.0; mo_w = Brawl.warp(c, l) if lock and l < 3.1 else (0.6 if input.move.length() > 0.3 else 0.0)
	if lock: want = atan2(e.x, e.z)
	elif input.move.length() < 0.1 and cam: want = cam.yaw
	act = "strike"; act_t = Rig.length(c); stamina = maxf(stamina - (3.0 if Brawl.weight(c) < 2 else 6.0), 0.0); rig.play(c, 0.07, 1.0, true); rig.upper().stop(0.05)
	if Game.audio:
		Game.audio.at("whoosh", global_position + Vector3(0, 1.2, 0), 2.0 if bat else -1.0, 0.8 if bat else randf_range(0.95, 1.15))
		if randf() < [0.22, 0.45, 0.85][Brawl.weight(c)]: Game.audio.cry(self, "effort", 0.6)
## Speed over the ground while a whole-body clip has the say
func _motion(dt: float) -> Vector3:
	if rig.stop_t > 0.0: return Vector3.ZERO
	var d := rig.way_step(mo, mo_t, mo_t + dt, yaw) / dt
	if swing.size() and not swing[3]: d += Vector3(sin(yaw), 0, cos(yaw)) * mo_w
	d = Brawl.room(self, lock if is_instance_valid(lock) else null, d * dt, mo) / dt; mo_t += dt
	if mo_t >= Rig.length(mo): mo = ""
	return d
func _nearest_foe(r: float) -> Node3D:
	var b: Node3D = null; var bd := r; var m := input.move; var f := (cam.flat() * Vector3(-m.x, 0, m.y)).normalized() if m.length() > 0.3 and cam else Vector3(sin(yaw), 0, cos(yaw))
	for p: Ped in (Game.crowd.peds if Game.crowd else []):
		if p.state in [Ped.DEAD, Ped.RIDE] or (p.keep and p.team == "civ" and p.tag != ""): continue
		var d: Vector3 = Brawl.spot(p, global_position) - global_position; d.y *= 0.5; var k := d.length() * (1.0 if d.normalized().dot(f) > 0.3 else (1.4 if d.normalized().dot(f) > -0.3 else 1.9)) + (0.9 if p.state == Ped.DOWN else 0.0)
		if k < bd: bd = k; b = p
	return b
func _connect_hit() -> void:
	var c: String = swing[0]; var f := Vector3(sin(yaw), 0, cos(yaw)); var bat := gun != "fist"; var n: float = float(Game.arms.INFO[gun].dmg) * (1.2 if c == "chop" else 1.0) if bat else float(Brawl.BLOW[c][0]); var R := Rig.reach(c) + (0.55 if bat else 0.42); var L := []; var floor_ := Brawl.zone(c) == "floor"
	if counter > 0.0: n *= 1.6; counter = 0.0
	if stamina < 8.0: n *= 0.7
	if Game.econ: n *= 1.0 + 0.06 * Game.econ.perk("fit")
	for p: Ped in Game.crowd.peds:
		if p.state in [Ped.DEAD, Ped.RIDE] or Brawl.lying(p) != floor_: continue
		var d := Brawl.spot(p, global_position) - global_position
		if absf(d.y) > 1.3: continue
		d.y = 0.0; var l := d.length()
		if l < R and (l < 0.3 or d.normalized().dot(f) > (0.35 if not bat else 0.1)): L.append([l - (1.0 if p == lock else 0.0), p])
	L.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	for i in mini(L.size(), 2 if bat and not floor_ else 1):
		var p: Ped = L[i][1]; var k := 1.9 if p.daze > 0.0 else 1.0; Brawl.land(self, p, c, f, n * k * (1.0 if i == 0 else 0.6))
		if p.state == Ped.DEAD and Brawl.weight(c) == 2 and not _others(9.0): Game.slow(0.30, 0.75)
		if p.state == Ped.DEAD: mutter("kill", 0.4)
		elif p.state == Ped.DOWN and not floor_: mutter("fight", 0.45)
	if L.is_empty():
		var r := Game.ray(global_position + Vector3(0, 1.1, 0), global_position + Vector3(0, 1.0, 0) + f * (1.2 if not bat else 1.7), 2 | 8)
		if r.size(): Game.arms.strike(r, f, n * (3.0 if bat else 1.0), self); rig.stop(0.05); cam.add_shake(0.2)
## Is anybody else still after you?
func _others(r: float) -> bool:
	for p: Ped in Game.crowd.peds: if p.foe == self and p.state in [Ped.CHASE, Ped.FIGHT, Ped.SHOOT] and p.global_position.distance_to(global_position) < r: return true
	return false
## A blow stopped with the forearms: costs a little breath, and opens the other one up for a moment
func guarded(n: float, c: String, by: Object) -> void:
	hp = maxf(hp - n * 0.10, 1.0); stamina = maxf(stamina - 6.0 - 3.0 * Brawl.weight(c), 0.0); since_hurt = 0.0; fight_t = 4.0; counter = 0.75; lock = by as Node3D; rig.upper().jolt(Vector3(0, 0, -1), 0.35); cam.add_shake(0.14)
	if stamina <= 0.0: guard = false; _reel("cross", -Vector3(sin(yaw), 0, cos(yaw)))
## What a blow does to your own body
func _reel(c: String, push: Vector3) -> void:
	var w := Brawl.weight(c); var l := Basis(Vector3.UP, -yaw) * Vector3(push.x, 0, push.z).normalized(); var gut := Brawl.zone(c) == "gut"; rig.upper().jolt(l, 0.5 + 0.35 * w, gut); fight_t = 4.0
	if state != FOOT: return
	if w == 2 and (hp < max_hp * 0.28 or push.length() > 4.4 and randf() < 0.45): knock(push * 1.5 + Vector3.UP * 0.8); return
	if w == 0 or poise > 0.0 or (act == "strike" and w < 2): return
	var q: String = "hit_b" if l.z > 0.5 else ("hit_g" if gut else ["hit_r", "hit_f", "hit_l"][int(Brawl.BLOW[c][2]) + 1]); swing = []; reload_t = 0.0; act = "reel"; act_t = minf(Rig.length(q), 0.42 + 0.18 * w); poise = act_t + 1.1; mo = q; mo_t = 0.0; rig.play(q, 0.06, 1.0, true)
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
	if gun_node and faded: gun_node.visible = false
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
	if _blocked(v, seat_i): seat_i = 1 - seat_i
	target_car = v; state = ENTER; enter_t = 0.0; act = "goto"; act_t = 3.0; aiming = false; crouch = false; reload_t = 0
	if v.brain is RoadCar: v.brain.hold = true
	return true
func _enter(dt: float) -> void:
	var v := target_car
	if v == null or not is_instance_valid(v) or v.mode == Vehicle.OFF or (v.dead and act != "in"): _break_off(); return
	if act == "goto":
		act_t -= dt; var d := _way(v) - global_position; d.y = 0; act = ""; var hv := _go(dt, Vector3(velocity.x, 0, velocity.z), d, 1.0, clampf(d.length() * 3.0, 1.2, 3.4), false); velocity = Vector3(hv.x, 0, hv.z); speed = hv.length(); rotation.y = yaw          # the same legs as always: a turn, a few steps, slower near the door
		feet.go(dt); lift -= feet.step
		_anim_foot(dt, hv); act = "goto"
		if input.move.length() > 0.6 and act_t < 2.7:
			state = FOOT; act = ""
			if v.brain is RoadCar: v.brain.hold = false
		elif d.length() < 0.36 or (act_t < 0.0 and d.length() < 1.4): _open(v)
		elif act_t < 0.0: state = FOOT; act = ""
		return
	enter_t += dt
	if act == "haul":                                                  # both play their half of one scene that is tied to the car
		var g := _beside(v); var q := enter_t * HAUL; rig.position = g
		if victim: victim.rig.position = v.seat(0).lerp(g, smoothstep(0.62, 1.34, q)); victim.global_position = v.global_transform * Vector3(g.x, 0.0, g.z)
		if victim and q >= Rig.hit_at("jack_v"): _fling(v, v.global_basis * Vector3(0.45, 0.0, -0.9) * 2.3)
		if q >= Rig.length("jack_a") - 0.05: act = "in"; enter_t = 0.0; _board(v)
	elif act == "boot":                                                # off the bike
		if victim and enter_t >= Rig.hit_at("kick"):
			var d := (v.global_transform * v.seat(0) - global_position) * Vector3(1, 0, 1); var p := victim; _fling(v, d.normalized() * 3.6 + Vector3.UP * 0.9); cam.add_shake(0.35)
			if Game.audio: Game.audio.at("kick", p.chest())
			if Game.fx: Game.fx.sweat(p.chest(), d, 2.0)
		if enter_t >= Rig.length("kick") - 0.1: act = "in"; enter_t = 0.0; _board(v)
	elif act == "smash":                                               # locked: the elbow goes through the window
		if v.locked and enter_t >= Rig.hit_at("cross"):
			v.locked = false; v._glass(3 if seat_i == 0 else 11); v.alarm = 16.0; v.set_door(seat_i, 1.05); cam.add_shake(0.18); rig.upper().jolt(Vector3(0, 0, -1), 0.3)
			if Game.audio: Game.audio.at("glass", v.door_spot(seat_i) + Vector3(0, 1, 0))
			if Game.law: Game.law.crime("theft", v.global_position)
		if enter_t >= 0.55: act = "in"; enter_t = 0.0; _board(v)
	elif act == "in":
		if v.kind == "bike":
			_seat_pose(v, smoothstep(0.0, 0.4, enter_t))
			if enter_t > 0.42: _sit(v)
		else:
			var L := Rig.length("get_in") / BOARD; _seat_pose(v, smoothstep(0.50, 1.12, enter_t * BOARD))
			if enter_t > L * 0.72 and v.door_to[seat_i] > 0.0:
				v.set_door(seat_i, 0.0)
				if Game.audio: Game.audio.at("door_close", v.global_position)
			if enter_t >= L and seat_i == 1: rig.play("drive", 0.25); rig.position = v.seat(1).lerp(v.seat(0), smoothstep(0.0, 0.4, enter_t - L))
			if enter_t >= L + 0.4 * seat_i: _sit(v)
	elif act == "out":
		if v.kind == "bike":
			_seat_pose(v, 1.0 - smoothstep(0.0, 0.35, enter_t))
			if enter_t > 0.37: _leave_done(v)
		else:
			var L := Rig.length("get_out"); _seat_pose(v, smoothstep(0.50, 1.12, (L - enter_t) * float(Rig.info["get_out"][2])))
			if enter_t > L - 0.05: _leave_done(v)
## Where the rig sits while climbing in (k 0 = standing beside the door, 1 = in the seat); the clip has the ground 0.44 m below the seat
func _seat_pose(v: Vehicle, k: float) -> void:
	var sx := 1.0 if seat_i == 0 else -1.0; var bike := v.kind == "bike"; var se := v.seat(0 if bike else seat_i); rig.position = (_beside(v) if not bike else Vector3(sx * (float(v.M.doors[0][0]) + 0.42), 0.92, se.z)).lerp(se, k)
## Where a clip that starts beside the car has its origin (hips on the seat of a car of ordinary height, the street 0.44 m below)
func _beside(v: Vehicle) -> Vector3: return Vector3((1.0 if seat_i == 0 else -1.0) * (float(v.M.doors[0][0]) + 0.42 - 0.96), 0.44, v.seat(seat_i).z)
## Point to walk to: round the car's corners first when the door is on the far side
func _way(v: Vehicle) -> Vector3:
	var goal := v.door_spot(seat_i); var l := v.global_transform.affine_inverse() * global_position; var sx := 1.0 if seat_i == 0 else -1.0; var h := v.half()
	if l.x * sx > h.x * 0.7: return goal
	var z := v.mid_z() + (h.y + 0.55) * (1.0 if l.z > v.mid_z() + h.y * 0.1 else -1.0)
	return v.global_transform * (Vector3(sx * (h.x + 0.5), 0, z) if absf(l.z - v.mid_z()) > h.y + 0.25 else Vector3(-sx * (h.x + 0.5), 0, z))
const HAUL := 1.06; const BOARD := 1.16
func _open(v: Vehicle) -> void:
	velocity = Vector3.ZERO; cs.disabled = true; enter_t = 0.0; mo = ""; swing = []; guard = false
	if v.driver == null and v.brain is RoadCar and not v.dead: _haul(v); return
	Game.traffic.unslump(v)
	if v.locked and Game.econ and Game.econ.perk("lock") > 0.0: v.locked = false; Game.hud.toast("Picked the lock", "lock"); if Game.audio: Game.audio.at("click", v.global_position)
	if v.locked: act = "smash"; yaw = v.global_rotation.y + (-PI * 0.5 if seat_i == 0 else PI * 0.5); want = yaw; rotation.y = yaw; rig.play("cross", 0.12, 1.0, true); return
	if v.kind != "bike":
		v.set_door(seat_i, 1.05)
		if Game.audio: Game.audio.at("door_open", v.global_position)
	act = "in"; _board(v)
## Somebody is sitting there. They get dragged out by the jacket; off a bike they get a boot.
func _haul(v: Vehicle) -> void:
	var c: RoadCar = v.brain; var p: Ped = Game.crowd.spawn(c.look, v.door_spot(0)); victim = p; var y := v.global_rotation.y; Game.traffic.abandon(c); _empty(v); var bike := v.kind == "bike"
	p.state = Ped.SCENE; p.act_t = 30.0; p.keep = true; p.yaw = y; p.want = y; p.rotation.y = y; p.cs.disabled = true; p.vel = Vector3.ZERO; p.remove_child(p.rig); v.vis.add_child(p.rig); p.rig.transform = Transform3D(Basis(), v.seat(0)); p.rig.play("bike" if bike else "drive", 0.0, 1.0, true); p.rig.pose(); p.say("carjack", true)
	if Game.law: Game.law.crime("carjack", v.global_position, p)
	mutter("jack", 0.6)
	if seat_i == 1 and not bike: _fling(v, -v.global_basis.z * 1.5); act = "in"; v.set_door(1, 1.05); _board(v); return        # the driver's door is against a wall
	if bike:
		act = "boot"; var d := v.global_transform * v.seat(0) - global_position; yaw = atan2(d.x, d.z); want = yaw; rotation.y = yaw; rig.play("kick", 0.10, 1.0, true)
		if Game.audio: Game.audio.at("whoosh", global_position + Vector3(0, 1, 0))
	else:
		act = "haul"; p.rig.play("jack_v", 0.12, HAUL, true); v.set_door(0, 1.05); _mount(v, 0.26); rig.position = _beside(v); rig.play("jack_a", 0.0, HAUL, true); rig.reset_physics_interpolation()
		if Game.audio: Game.audio.at("door_open", v.global_position); Game.audio.at("whoosh", v.global_position + Vector3(0, 1, 0), -6.0, 0.8)
	p.rig.reset_physics_interpolation()
## Whoever else sits in there jumps out on their own
func _empty(v: Vehicle) -> void:
	for i in v.riders.keys():
		var o: Object = v.riders[i]
		if o is Ped and not o.keep: Game.crowd.unride(o, Ped.STAND); o.brave = 0.0; o.fear = 0.0; o.scare(global_position, 1.4)
## The driver leaves the hands: from here on the body falls by itself
func _fling(v: Vehicle, push: Vector3) -> void:
	var p := victim; victim = null
	if p == null or not is_instance_valid(p) or p.rig.get_parent() == p: return
	var r := p.rig; var x := r.global_transform; r.get_parent().remove_child(r); p.add_child(r); r.global_transform = x; var h := r.bone("pelvis").origin; var g := Game.ray(h + Vector3(0, 0.5, 0), h - Vector3(0, 2.6, 0), 1); p.ground = g.position.y if g.size() else v.global_position.y; p.yaw = v.global_rotation.y; p.want = p.yaw; p.rotation.y = p.yaw; p.global_position = Vector3(h.x, p.ground, h.z); r.global_transform = x; p.reset_physics_interpolation(); r.reset_physics_interpolation()
	p.solid(); p.keep = false; p.state = Ped.STAND; p.brave = randf(); p.foe = self if p.brave > 0.55 else null; p.fear = 0.0; p.hp = minf(p.hp, p.hp0 * 0.8); p.vel = v.linear_velocity; p.knock(push)
	if Game.audio: get_tree().create_timer(0.22).timeout.connect(func() -> void: if is_instance_valid(p): Game.audio.at("drop", p.global_position))
## The car is gone or on fire: everybody back on their own feet
func _break_off() -> void:
	var v := target_car
	if victim and is_instance_valid(v): _fling(v, Vector3.UP)
	victim = null
	if rig.get_parent() != self: _detach(v, v.door_spot(seat_i))
	state = FOOT; act = ""; solid(); enter_t = 0.0; car = null
## Hands the rig over to the car; the pose of this moment melts into whatever plays next
func _mount(v: Vehicle, secs: float) -> void:
	rig.upper().stop(0.08); rig.mod.melt(secs)
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
	if rig.get_parent() != v.vis: rig.get_parent().remove_child(rig); v.vis.add_child(rig)
	rig.transform = Transform3D()
func _board(v: Vehicle) -> void:
	car = v; v.driver = self; v.brain = null; enter_t = 0.0
	if v.mode == Vehicle.ROAD: v.set_mode_(Vehicle.PHYS)
	v.sleeping = false; v.set_physics_process(true); v.hb = true; _mount(v, 0.24); rig.play("bike" if v.kind == "bike" else ("get_in" if seat_i == 0 else "get_in_r"), 0.0, BOARD, true); _seat_pose(v, 0.0); rig.reset_physics_interpolation()
func _sit(v: Vehicle) -> void:
	state = CAR; act = ""; v.engine = true; v.hb = false; lamp_auto = true; v.lights = Vehicle.night > 0.35; rig.position = v.seat(0); v.set_door(seat_i, 0.0); global_position = v.global_position
	if Game.audio: Game.audio.at("ignition", v.global_position)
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
	elif g.mag == 0 and g.ammo > 0: reload_t = 1.5; if Game.audio: Game.audio.reload(gun, global_position)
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
	rig.transform = Transform3D(); var g := Game.ray(p + Vector3(0, 1.4, 0), p - Vector3(0, 2.5, 0), 1); global_position = g.position + Vector3(0, 0.03, 0) if g.size() else p; solid(); velocity = v.linear_velocity * 0.3; yaw = v.global_rotation.y; want = yaw; rotation = Vector3(0, yaw, 0); reset_physics_interpolation(); air = 0; fall_v = 0; _show_gun()
func _leave_done(v: Vehicle) -> void:
	# the figure stays where the last picture of the clip had it, standing beside the door; the player takes over place and heading from it
	var h := rig.bone("pelvis"); var f := h.basis.z; var y := atan2(f.x, f.z); var at := v.door_spot(seat_i); var p := Vector3(h.origin.x, at.y, h.origin.z); rig.mod.melt(0.34)
	_detach(v, p if p.distance_to(at) < 0.9 else at); yaw = y; want = yaw; rotation.y = yaw; reset_physics_interpolation(); state = FOOT; act = ""; v.driver = null; v.engine = false; v.thr = 0; v.brk = 0; v.hb = true; v.set_door(seat_i, 0.0); car = null; rig.play("idle", 0.25); left.emit(v)
	if Game.audio: Game.audio.at("door_close", v.global_position)
func ride(v: Vehicle, i := 2) -> void:
	car = v; state = RIDE; cs.disabled = true
	if rig.get_parent(): rig.get_parent().remove_child(rig)
	v.vis.add_child(rig); rig.transform = Transform3D(Basis(), v.seat(i)); rig.play("ride", 0.0); rig.upper().stop(0.0)
	if gun_node: gun_node.get_parent().queue_free(); gun_node = null
var slowed := -99.0
func car_hit(dv: float, _other: Object, at := Vector3.INF) -> void:
	if cam: cam.add_shake(clampf(dv * 0.09, 0.05, 1.0))
	if car and dv > 1.6 and at != Vector3.INF:
		var d := at - car.global_position; d.y = 0.0; d = d.normalized(); rig.upper().jolt(car.global_basis.inverse() * d, clampf(dv * 0.11, 0.2, 1.3)); if cam: cam.punch(d * clampf(dv, 0.0, 14.0) * 0.9, clampf(dv * 0.12, 0.2, 1.4))
	if dv > 11.0 and car and Game.time - slowed > 6.0: slowed = Game.time; Game.slow(0.32, 0.20)
	if dv > 6.0 and car: damage((dv - 6.0) * 2.6 * (2.0 if car.kind == "bike" else 1.0), global_position, Vector3.ZERO, null, "crash")
	if car and car.kind == "bike" and dv > 7.5 and state == CAR: leave_car(true); knock(vel() * 0.6 + Vector3.UP * 3.0 + Vector3(sin(yaw), 0, cos(yaw)) * dv * 0.6)
	if Game.mobile: Input.vibrate_handheld(int(clampf(dv * 14.0, 20, 180)))
# ------------------------------------------------------------------ health
func damage(n: float, at: Vector3, push: Vector3, by: Object = null, how := "bullet", blow := "") -> void:
	if god or state in [DEADS, SCENE] or hp <= 0.0: return
	if (by is Ped or by is Vehicle) and how in ["bullet", "blunt"] and Game.law: n *= Game.law.hard if how == "bullet" else 0.35 + Game.law.hard
	if how in ["bullet", "blunt", "blast"] and armor > 0.0: var a := minf(armor, n * 0.75); armor -= a; n -= a
	if n > 15.0 and hp > n: mutter("hurt", 0.3)
	hurt_from = (by.global_position - global_position) if by is Node3D and by != self else -push; hp -= n; since_hurt = 0.0; hurt.emit(n); stats.taken = stats.get("taken", 0.0) + n
	if cam and blow == "": cam.add_shake(clampf(n * 0.02, 0.05, 0.6))
	if rig and not seated():
		match how:
			"bullet":
				rig.wound_at(at, randf_range(0.030, 0.045), 1)
				if Game.fx: Game.fx.gore(at, push, 1.0)
			"blunt": if n > 7.0 and hp < max_hp * 0.8 and Brawl.has(blow) and Brawl.zone(blow) == "head": rig.wound("head", Vector3(randf_range(-0.03, 0.03), randf_range(0.03, 0.11), 0.09), randf_range(0.030, 0.050), 0, 4.0)
			"car", "blast", "fall": for i in 2: rig.wound(["head", "spine2", "thigh_l", "farm_r", "spine3"][randi() % 5], Vector3(randf_range(-0.04, 0.04), randf_range(0.0, 0.10), 0.08), randf_range(0.04, 0.08), 0, 3.0)
		rig.fx(wet, clampf(0.55 - hp / max_hp, 0.0, 0.32))
	if Game.audio and n > 2.5:
		if how == "bullet": Game.audio.at("gore", at, -5.0, 1.12)
		if hp > 0.0: Game.audio.cry(self, "ow" if n > 13.0 or how in ["bullet", "blast", "fire"] else "ugh", 0.45)
		else: Game.audio.cry(self, "die", 0.0)
	if hp <= 0.0: _die(push * (1.6 if blow != "" else 1.0), how)
	elif blow != "": _reel(blow, push)
	elif on_foot() and state == FOOT and (push.length() > 5.5 and how in ["blast", "car", "blunt"]): knock(push)
	elif state == FOOT and how == "bullet": rig.upper().jolt(Basis(Vector3.UP, -yaw) * Vector3(push.x, 0, push.z).normalized(), 0.7, true)
	elif state == FOOT and n > 5.0 and how == "blunt" and not aiming and act == "": rig.upper().play("hit_f", 0.05, false, 1.0, true)
func run_over(v: Vehicle, vv: Vector3, s: float) -> void:
	if state not in [FOOT, SWIM] or t < 1.0: return
	knock(vv * 0.7 + Vector3.UP * clampf(1.2 + s * 0.15, 1, 5)); damage(s * s * 0.16, global_position + Vector3.UP, Vector3.ZERO, v.driver, "car")
	if v.brain is RoadCar: v.brain.shock = 2.5
func knock(push: Vector3) -> void:
	if down or state in [DEADS, SCENE]: return
	if state == ENTER and act != "goto":
		if car: car.driver = null
		_break_off()
	down = true; aiming = false; guard = false; swing = []; mo = ""; reload_t = 0; throwing = 0; act = ""; cs.set_deferred("disabled", true); state = DOWNED
	if rig.mod: rig.mod.stop(0.05); rig.mod.gaze = Vector3.INF
	ragd = Game.crowd.ragdoll(self, push) if Game.crowd else null; velocity = Vector3.ZERO; act_t = 0.0
	if ragd == null: act = "up"; act_t = Rig.length("up_back") - 0.2; rig.play("up_back", 0.1, 1.0, true)
func _downed(dt: float) -> void:
	if ragd == null and act == "up":
		act_t -= dt
		if act_t <= 0.0: act = ""; down = false; state = FOOT; Ragdoll.arrive(self); solid(); velocity = Vector3.ZERO; global_position.y += 0.03; reset_physics_interpolation()
func _die(push: Vector3, how: String) -> void:
	hp = 0.0; stats.downs += 1; aiming = false; var v := car
	if state == ENTER and not (seated() and v): _break_off()
	if seated() and v: v.driver = null; v.thr = 0; _detach(v, v.global_transform * v.seat(0) + Vector3(0, 0.3, 0)); car = null
	var had := ragd; state = DEADS; cs.set_deferred("disabled", true); down = true; swing = []; mo = ""; guard = false; act = ""; reload_t = 0
	if rig.mod: rig.mod.stop(0.05); rig.mod.gaze = Vector3.INF
	if had == null: ragd = Game.crowd.ragdoll(self, push if push.length() > 1.0 else Vector3(sin(yaw), 0.2, cos(yaw)) * -1.6) if Game.crowd else null
	velocity = Vector3.ZERO; died.emit(how)
func revive(p: Vector3, y: float) -> void:
	for d in (Game.crowd.dolls.duplicate() if Game.crowd else []):
		if d.ped == self: d.clear_bodies(); d.queue_free(); Game.crowd.dolls.erase(d)
	ragd = null; down = false; state = FOOT; act = ""; mo = ""; swing = []; fight_t = 0.0; rig.heal(); hp = max_hp; armor = 0; stamina = 100; solid(); wet = 0; rig.fx(); rig.transform = Transform3D(); rig.sk.reset_bone_poses(); rig.clip = ""; rig.play("idle", 0.0); warp(p, y); car = null; select("fist")
var _grim := 0.0
func _process(dt: float) -> void:
	if rig == null: return
	carry *= exp(-4.0 * dt)
	if wet > 0.0 and state != SWIM: wet = maxf(wet - dt * 0.02, 0.0)
	if rig.wounds.size() and hp > max_hp * 0.9: rig.heal()
	rig.near(Game.cam_pos().distance_to(rig.global_position) * Game.zoom(), 16.0, 999.0)
	if state != SCENE and state != DEADS: var grim := maxf(0.45 if fight_t > 0.0 else (0.25 if aiming else 0.0), 0.5 if hp < 22.0 else 0.0); if grim != _grim: _grim = grim; rig.mood("mad", grim)
	if rig.core and rig.get_parent() == self and not rig.held:
		var g := get_global_transform_interpolated(); rig.stand(g.origin, atan2(g.basis.z.x, g.basis.z.z), velocity)
		if state == FOOT or state == ENTER: rig.position.y = lerpf(lift0, lift, Engine.get_physics_interpolation_fraction())
	if state == CAR: rig.advance(dt)
	elif state != DEADS or ragd != null: rig.advance(dt)
	RenderingServer.global_shader_parameter_set("g_player", Vector4(global_position.x, global_position.y, global_position.z, 0.75 if not seated() else 1.6))
