class_name FollowCam extends Camera3D
## Third-person camera: free orbit on foot, over the shoulder when aiming, a trailing chase view in vehicles.
var yaw := 0.0; var pitch := -0.12; var dist := 3.4; var at := Vector3.ZERO; var idle := 0.0; var shake := 0.0; var pl; var view := 0; var blend := 1.0; var side := 1.0; var kick := 0.0; var off := Vector3.ZERO; var cine := false; var roll := 0.0; var _d := 3.4; var _sh := Vector3.ZERO; var zoom := 1.0; var fov0 := 64.0; var shake_k := 1.0
func _ready() -> void: near = 0.08; far = 3200.0; fov = fov0; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; process_priority = 50
func add_shake(k: float) -> void: shake = minf(shake + k, 1.4)
func bump(n: float) -> void: kick += n
var pull := 0.0; var rough := 0.0; var jab_ := Vector3.ZERO; var tight := 0.0; var indoors := 0.0; var tipsy := 0.0; var sway := 0.0
func punch(d: Vector3, k: float) -> void: jab_ += d * 0.05 * k * shake_k; fov -= 1.6 * k
func _process(dt: float) -> void:
	if pl == null or cine:
		Vehicle.cam_pos = global_position; if pl and pl.faded: pl.fade(false)
		if pl and pl.input: pl.input.view(dt)          # nobody turns the view of a scene
		return
	zoom = lerpf(zoom, float(Arms.INFO[pl.gun].get("zoom", 1.0)) if pl.aiming else 1.0, 1.0 - exp(-12.0 * dt))
	var c: Controls = pl.input; idle += dt
	var turn := c.view(dt); if c.held or turn.length_squared() > 1e-7: idle = 0.0
	var k := 1.0 if not pl.aiming else 0.55 / maxf(zoom, 1.0); yaw -= turn.x * k; pitch = clampf(pitch - turn.y * k, -1.25, 1.05); var v: Vehicle = pl.car if pl.seated() else null; var want := 3.3; var h := Vector3(0, 1.52, 0); var sh := Vector3.ZERO; var fv := fov0; var base: Vector3
	if v:
		var f := v.global_basis.z; var sp := v.linear_velocity.length() if v.mode == Vehicle.PHYS else v.speed; var L := v.half().y; var fy := atan2(f.x, f.z); base = v.get_global_transform_interpolated() * Vector3(0, 0, v.mid_z()); h = Vector3(0, minf(float(v.M.H) * 0.78 + 0.35, 3.1), 0); want = L + [3.0, 5.0, 1.8][view % 3] + clampf(sp * 0.045, 0, 1.7)
		if v.mode == Vehicle.PHYS: pull = lerpf(pull, clampf(v._acc.dot(f) * 0.05, -0.45, 0.6), 1.0 - exp(-4.0 * dt)); want += pull; rough = lerpf(rough, clampf((sp - 24.0) / 40.0, 0.0, 1.0) * 0.16 + (clampf(sp * 0.02, 0.0, 0.3) if v.soft[0] + v.soft[1] > 0.0 and v.on_ground > 0 else 0.0), 1.0 - exp(-6.0 * dt))
		if v.speed > 5.0: fy += clampf(atan2(v.linear_velocity.dot(v.global_basis.x), v.speed), -0.7, 0.7) * 0.5          # in a slide it looks where the car is going, not where it points
		if v.speed < -1.5 and idle > 0.8: fy += PI
		if idle > 1.7 and (sp > 2.2 or pl.input.touch): var tp := -0.16 - asin(clampf(f.y, -1, 1)) * -0.75; yaw = lerp_angle(yaw, fy, 1.0 - exp(-(1.6 + minf(sp * 0.13, 3.2)) * dt)); pitch = lerpf(pitch, clampf(tp, -0.6, 0.35), 1.0 - exp(-2.0 * dt))
		fv = lerpf(fov0, 82.0, clampf((sp - 9.0) / 42.0, 0, 1)); base += v.linear_velocity * 0.0
	else:
		pull = 0.0; rough = 0.0; base = pl.get_global_transform_interpolated().origin + pl.cam_lift(); h.y = 1.52 if not pl.crouch else 1.12
		if pl.aiming: want = 1.75 if zoom < 1.5 else 0.45; sh = Vector3((0.66 if zoom < 1.5 else 0.30) * side, 0.14, 0); fv = 50.0 / zoom
		elif pl.down: want = 4.4
		elif pl.swing.size() or pl.guard: tight = 2.5; want = 2.85; sh = Vector3(0.46 * side, -0.06, 0); _brawl(dt)
		elif tight > 0.0: tight -= dt; want = 2.95; sh = Vector3(0.40 * side, -0.03, 0); _brawl(dt)
		else:
			sh = Vector3(0.24 * side, 0, 0); fv = fov0 + clampf(pl.vel().length() - 4.0, 0, 3) * 1.6
			if idle > 2.2 and pl.speed > 0.8 and pl.on_foot() and not pl.phone_up:          # with no thumb on the view it swings round behind the walker by itself, never when walking towards it
				var e := smoothstep(2.2, 3.6, idle); yaw += sin(wrapf(pl.yaw - yaw, -PI, PI)) * lerpf(0.45, 1.25, clampf(pl.speed / 5.5, 0.0, 1.0)) * e * dt; pitch = lerpf(pitch, -0.13, 1.0 - exp(-0.5 * e * dt))
	indoors = move_toward(indoors, 1.0 if Game.rooms and Game.rooms.here and v == null else 0.0, dt * 2.5)
	if indoors > 0.0 and not pl.aiming: want = lerpf(want, minf(want, 2.3), indoors); fv += 5.0 * indoors; sh.x += 0.12 * indoors * side
	if v == null and not pl.aiming and not pl.down: var nr := clampf(1.25 - _d / 1.6, 0.0, 1.0); sh.x += 0.32 * nr * side * (1.0 if indoors > 0.5 else 0.6); fv += 7.0 * nr          # hardly any room behind: past the shoulder instead of into the back
	if tipsy > 0.0:                             # a few too many: the world leans, and so does the road
		tipsy = maxf(tipsy - dt / 55.0, 0.0); sway += dt; var u := minf(tipsy / 4.0, 1.4); yaw += (sin(sway * 0.83) * 0.10 + sin(sway * 1.71 + 1.0) * 0.06) * u * dt; roll = lerpf(roll, (sin(sway * 0.61) * 0.075 + sin(sway * 1.13) * 0.035) * u, 1.0 - exp(-2.0 * dt)); fv += sin(sway * 0.9) * 4.0 * u
	elif absf(roll) > 0.0002: roll = lerpf(roll, 0.0, 1.0 - exp(-2.0 * dt))
	at = at.lerp(base + h, 1.0 - exp(-(26.0 if v or pl.aiming else 16.0) * dt)) if at.distance_to(base + h) < 6.0 else base + h
	_sh = _sh.lerp(sh, 1.0 - exp(-11.0 * dt)); kick = lerpf(kick, 0.0, 1.0 - exp(-10.0 * dt)); var b := Basis.from_euler(Vector3(pitch + kick, yaw + PI, 0)); var piv := at + b * Vector3(_sh.x, _sh.y, 0); dist = lerpf(dist, want, 1.0 - exp(-7.0 * dt)); var back := b.z
	var skip: Array[RID] = []
	if v: skip.append(v.get_rid())
	if Game.world:
		var s0 := Game.ray(at, piv + (piv - at).normalized() * 0.15, 1)
		if s0.size(): piv = at + (piv - at).normalized() * maxf(at.distance_to(s0.position) - 0.17, 0.04)
		var mask := 1 | (2 if v == null else 0); var lim := _reach(piv, b, mask, skip); var R = Game.rooms.here if Game.rooms and v == null else null
		if R:                                 # in a shop the lens stays inside with him: not in the open door, not in front of the glass
			var a_: Vector3 = R.at(piv); var dy: float = R.at(piv + back).y - a_.y
			if dy < -0.05: lim = minf(lim, lerpf(dist, maxf((a_.y - 0.42) / -dy, 0.45), smoothstep(0.55, 1.5, a_.y)))
		var soft := lim
		for a: float in [-0.35, 0.35]: var w := Game.ray(piv, piv + back.rotated(Vector3.UP, a) * dist, mask, skip); if w.size(): soft = minf(soft, maxf(piv.distance_to(w.position) + 0.4, lim * 0.6))          # sees a corner coming and moves up in good time
		_d = lerpf(_d, lim, 1.0 - exp(-26.0 * dt)) if _d > lim else lerpf(_d, soft, 1.0 - exp(-4.0 * dt)); var g := Game.world.height((piv + back * _d).x, (piv + back * _d).z) + 0.25; var q := piv + back * _d; if indoors < 0.5: q.y = maxf(q.y, g)
		var near_ := 0.34 * clampf(1.0 - _d / 1.4, 0.0, 1.0) if v == null and not pl.aiming else 0.0          # no room behind: it looks over the shoulder from a little higher up
		if near_ > 0.02: var top := Game.ray(q, q + Vector3(0, near_ + 0.2, 0), 1); q.y += near_ if top.is_empty() else maxf(top.position.y - q.y - 0.2, 0.0)
		pl.fade(v == null and _d < (0.62 if pl.faded else 0.52))
		position = q
	else: position = piv + back * dist
	jab_ = jab_.lerp(Vector3.ZERO, 1.0 - exp(-13.0 * dt)); position += jab_; shake = maxf(shake - dt * 1.9, 0.0); var t := Time.get_ticks_msec() * 0.001; var s := (shake * shake + rough * rough * 0.5) * 0.09 * shake_k; var j := Vector3(sin(t * 47.0), sin(t * 53.0 + 1.0), sin(t * 41.0 + 2.0)) * s; basis = b * Basis.from_euler(j + Vector3(0, 0, roll)); fov = lerpf(fov, fv, 1.0 - exp(-8.0 * dt)); Vehicle.cam_pos = global_position
## How far back from piv the camera may go with its whole front pane on this side of every wall
func _reach(piv: Vector3, b: Basis, mask: int, skip: Array[RID]) -> float:
	var lim := dist; var r := Game.ray(piv, piv + b.z * (dist + 0.35), mask, skip)
	if r.size(): lim = piv.distance_to(r.position) - clampf(0.17 / maxf(-b.z.dot(r.normal), 0.1), 0.17, 0.8)
	for o: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var e := b.x * o.x * 0.17 + b.y * o.y * 0.12; var f := piv + e * 0.25; var q := Game.ray(f, piv + e + b.z * (maxf(lim, 0.3) + 0.10), mask, skip)
		if q.size(): lim = minf(lim, f.distance_to(q.position) - 0.12)
	return clampf(lim, 0.22, dist)
## In a fight the view swings round until both can be seen, one beside the other, unless a thumb is steering it
func _brawl(dt: float) -> void:
	var foe: Node3D = pl.lock if is_instance_valid(pl.lock) else null
	if foe == null or idle < 0.45: return
	var d: Vector3 = foe.global_position - pl.global_position; d.y = 0.0; var l: float = d.length()
	if l < 0.25 or l > 4.5: return
	var fy := atan2(d.x, d.z); var a := wrapf(yaw - fy, -PI, PI) * side; var w := clampf(a, 0.55, 1.05)
	yaw = lerp_angle(yaw, fy + w * side, 1.0 - exp(-2.4 * dt)); pitch = lerpf(pitch, -0.17, 1.0 - exp(-1.2 * dt))
func aim_ray() -> Array: return [global_position, -global_basis.z]
func flat() -> Basis: return Basis(Vector3.UP, yaw)
