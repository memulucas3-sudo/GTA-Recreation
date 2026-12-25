class_name FollowCam extends Camera3D
## Third-person camera: free orbit on foot, over the shoulder when aiming, a trailing chase view in vehicles.
var yaw := 0.0; var pitch := -0.12; var dist := 3.4; var at := Vector3.ZERO; var idle := 0.0; var shake := 0.0; var pl; var view := 0; var blend := 1.0; var side := 1.0; var kick := 0.0; var off := Vector3.ZERO; var cine := false; var roll := 0.0; var _d := 3.4; var _sh := Vector3.ZERO; var zoom := 1.0; var fov0 := 64.0; var shake_k := 1.0
func _ready() -> void: near = 0.08; far = 3200.0; fov = fov0; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; process_priority = 50
func add_shake(k: float) -> void: shake = minf(shake + k, 1.4)
func bump(n: float) -> void: kick += n
var jab_ := Vector3.ZERO; var tight := 0.0; var indoors := 0.0; var tipsy := 0.0; var sway := 0.0
func punch(d: Vector3, k: float) -> void: jab_ += d * 0.05 * k * shake_k; fov -= 1.6 * k
func _process(dt: float) -> void:
	if pl == null or cine: Vehicle.cam_pos = global_position; return
	zoom = lerpf(zoom, float(Arms.INFO[pl.gun].get("zoom", 1.0)) if pl.aiming else 1.0, 1.0 - exp(-12.0 * dt))
	var c: Controls = pl.input; idle += dt
	if c.look.length_squared() > 1e-7: idle = 0.0
	var k := 1.0 if not pl.aiming else 0.55 / maxf(zoom, 1.0); yaw -= c.look.x * k; pitch = clampf(pitch - c.look.y * k, -1.25, 1.05); c.look = Vector2.ZERO; var v: Vehicle = pl.car if pl.seated() else null; var want := 3.3; var h := Vector3(0, 1.52, 0); var sh := Vector3.ZERO; var fv := fov0; var base: Vector3
	if v:
		var f := v.global_basis.z; var sp := v.linear_velocity.length() if v.mode == Vehicle.PHYS else v.speed; var L := v.half().y; var fy := atan2(f.x, f.z); base = v.get_global_transform_interpolated() * Vector3(0, 0, v.mid_z()); h = Vector3(0, minf(float(v.M.H) * 0.78 + 0.35, 3.1), 0); want = L + [3.0, 5.0, 1.8][view % 3] + clampf(sp * 0.045, 0, 1.7)
		if v.speed < -1.5 and idle > 0.8: fy += PI
		if idle > 1.1 and (sp > 2.2 or pl.input.touch): var tp := -0.16 - asin(clampf(f.y, -1, 1)) * -0.75; yaw = lerp_angle(yaw, fy, 1.0 - exp(-(1.6 + minf(sp * 0.13, 3.2)) * dt)); pitch = lerpf(pitch, clampf(tp, -0.6, 0.35), 1.0 - exp(-2.0 * dt))
		fv = lerpf(fov0, 82.0, clampf((sp - 9.0) / 42.0, 0, 1)); base += v.linear_velocity * 0.0
	else:
		base = pl.get_global_transform_interpolated().origin + pl.cam_lift(); h.y = 1.52 if not pl.crouch else 1.12
		if pl.aiming: want = 1.75 if zoom < 1.5 else 0.45; sh = Vector3((0.66 if zoom < 1.5 else 0.30) * side, 0.14, 0); fv = 50.0 / zoom
		elif pl.down: want = 4.4
		elif pl.swing.size() or pl.guard: tight = 2.5; want = 2.85; sh = Vector3(0.46 * side, -0.06, 0); _brawl(dt)
		elif tight > 0.0: tight -= dt; want = 2.95; sh = Vector3(0.40 * side, -0.03, 0); _brawl(dt)
		else: sh = Vector3(0.24 * side, 0, 0); fv = fov0 + clampf(pl.vel().length() - 4.0, 0, 3) * 1.6
	indoors = move_toward(indoors, 1.0 if Game.rooms and Game.rooms.here and v == null else 0.0, dt * 2.5)
	if indoors > 0.0 and not pl.aiming: want = lerpf(want, minf(want, 2.3), indoors); fv += 5.0 * indoors; sh.x += 0.12 * indoors * side
	if tipsy > 0.0:                             # a few too many: the world leans, and so does the road
		tipsy = maxf(tipsy - dt / 55.0, 0.0); sway += dt; var u := minf(tipsy / 4.0, 1.4); yaw += (sin(sway * 0.83) * 0.10 + sin(sway * 1.71 + 1.0) * 0.06) * u * dt; roll = lerpf(roll, (sin(sway * 0.61) * 0.075 + sin(sway * 1.13) * 0.035) * u, 1.0 - exp(-2.0 * dt)); fv += sin(sway * 0.9) * 4.0 * u
	elif absf(roll) > 0.0002: roll = lerpf(roll, 0.0, 1.0 - exp(-2.0 * dt))
	at = at.lerp(base + h, 1.0 - exp(-(26.0 if v or pl.aiming else 16.0) * dt)) if at.distance_to(base + h) < 6.0 else base + h
	_sh = _sh.lerp(sh, 1.0 - exp(-11.0 * dt)); kick = lerpf(kick, 0.0, 1.0 - exp(-10.0 * dt)); var b := Basis.from_euler(Vector3(pitch + kick, yaw + PI, 0)); var piv := at + b * Vector3(_sh.x, _sh.y, 0); dist = lerpf(dist, want, 1.0 - exp(-7.0 * dt)); var back := b.z
	var skip: Array[RID] = []
	if v: skip.append(v.get_rid())
	if Game.world:
		var s0 := Game.ray(at, piv + (piv - at).normalized() * 0.15, 1)
		if s0.size(): piv = at + (piv - at) * 0.3
		var r := Game.ray(piv, piv + back * (dist + 0.25), 1 | (2 if v == null else 0), skip); var lim := dist
		if r.size(): lim = maxf(piv.distance_to(r.position) - 0.25, 0.35)
		_d = lim if lim < _d else lerpf(_d, lim, 1.0 - exp(-5.0 * dt)); var g := Game.world.height((piv + back * _d).x, (piv + back * _d).z) + 0.25; var q := piv + back * _d; if indoors < 0.5: q.y = maxf(q.y, g)
		position = q
	else: position = piv + back * dist
	jab_ = jab_.lerp(Vector3.ZERO, 1.0 - exp(-13.0 * dt)); position += jab_; shake = maxf(shake - dt * 1.9, 0.0); var t := Time.get_ticks_msec() * 0.001; var s := shake * shake * 0.09 * shake_k; var j := Vector3(sin(t * 47.0), sin(t * 53.0 + 1.0), sin(t * 41.0 + 2.0)) * s; basis = b * Basis.from_euler(j + Vector3(0, 0, roll)); fov = lerpf(fov, fv, 1.0 - exp(-8.0 * dt)); Vehicle.cam_pos = global_position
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
