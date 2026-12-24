class_name Racer extends RefCounted
## Drives a car along a fixed line as fast as its tyres allow. Race rivals, getaway cars and the automatic test driver use it.
var path := PackedVector3Array(); var cum := PackedFloat32Array(); var vmax := PackedFloat32Array(); var i := 0; var s := 0.0; var k := 1.0; var top := 60.0; var hold := false; var done := false; var stuck := 0.0; var back := 0.0; var lane := 0.0; var lane_to := 0.0; var av_t := 0.0; var name := ""; var v: Vehicle; var rc: RoadCar; var finish := 0.0; var jump := 0; var lost := 0.0; var jam := 0.0
func line(p: PackedVector3Array, grip := 8.5, top_ := 60.0) -> Racer:
	var c := Nav.cumulate(p); var L := c[c.size() - 1]; var n := maxi(int(L / 4.0), 2); var j := 0; path = PackedVector3Array(); i = 0; s = 0.0; top = top_
	for q in n + 1:
		var d := L * q / n
		while j < p.size() - 2 and c[j + 1] < d: j += 1
		path.append(p[j].lerp(p[mini(j + 1, p.size() - 1)], (d - c[j]) / maxf(c[mini(j + 1, p.size() - 1)] - c[j], 0.01)))
	for r in 3:
		var q := path.duplicate()
		for e in range(1, path.size() - 1): path[e] = (q[e - 1] + q[e] * 2.0 + q[e + 1]) * 0.25
	cum = Nav.cumulate(path); vmax.resize(path.size())
	for e in path.size():
		var a := path[maxi(e - 2, 0)]; var b := path[e]; var d := path[mini(e + 2, path.size() - 1)]; var u := Vector2(b.x - a.x, b.z - a.z); var w := Vector2(d.x - b.x, d.z - b.z); var ang := absf(u.angle_to(w)) if u.length() > 0.1 and w.length() > 0.1 else 0.0
		vmax[e] = minf(sqrt(grip * (u.length() + w.length()) * 0.5 / maxf(ang, 0.001)), top_)
	for e in range(path.size() - 2, -1, -1): vmax[e] = minf(vmax[e], sqrt(vmax[e + 1] * vmax[e + 1] + 2.0 * 6.0 * (cum[e + 1] - cum[e])))
	return self
## Moves the progress marker along; returns the distance from the line
func track(p: Vector3) -> float:
	var bd := 1e18; var b := i
	for e in range(maxi(i - 2, 0), mini(i + 14, path.size() - 1)):
		var q := Geometry3D.get_closest_point_to_segment(p, path[e], path[e + 1]); var d := q.distance_squared_to(p); if d < bd: bd = d; b = e; s = cum[e] + q.distance_to(path[e])
	i = b; if s > cum[cum.size() - 1] - 6.0: done = true
	return sqrt(bd)
## Shortens the line: the car stops there, pulled over to the right. Returns [position, yaw]
func stop_at(d: float, side := 2.2) -> Array:
	i = 0; var a := at(d); var h := (at(d + 3.0) - at(d - 3.0)).normalized(); var n := path.size()
	while n > 4 and cum[n - 1] > d: n -= 1
	path.resize(n); cum.resize(n); vmax.resize(n); var x := Vector3(-h.z, 0, h.x)
	for e in range(maxi(n - 8, 1), n): path[e] += x * side * (1.0 - (n - 1 - e) / 8.0)
	for e in range(n - 1, -1, -1): vmax[e] = minf(vmax[e], sqrt(2.0 * 4.0 * maxf(cum[n - 1] - cum[e] - 5.0, 0.4)))
	return [a + x * side, atan2(h.x, h.z)]
func at(d: float) -> Vector3:
	var e := i
	while e < path.size() - 2 and cum[e + 1] < d: e += 1
	return path[e].lerp(path[e + 1], clampf((d - cum[e]) / maxf(cum[e + 1] - cum[e], 0.01), 0, 1))
## Any point of the line, also behind the car
func spot(d: float) -> Vector3:
	var lo := 0; var hi := cum.size() - 1
	while hi - lo > 1:
		var m := (lo + hi) / 2
		if cum[m] < d: lo = m
		else: hi = m
	return path[lo].lerp(path[hi], clampf((d - cum[lo]) / maxf(cum[hi] - cum[lo], 0.01), 0, 1))
func limit(d: float) -> float:
	var e := i
	while e < path.size() - 2 and cum[e + 1] < d: e += 1
	return vmax[e]
## → [throttle, brake, steer, handbrake]
func wheel(car: Vehicle, dt: float) -> Array:
	var p := car.global_position; var sp := car.speed; lost = track(p); av_t -= dt
	if hold: return [0.0, 1.0, 0.0, true]
	if back > 0.0: back -= dt; var bq := car.global_transform.affine_inverse() * at(s + 9.0); return [-0.9, 0.0, -signf(bq.x) * 0.85, false]
	var ahead := 5.0 + maxf(sp, 0.0) * 0.52; var g := at(s + ahead); var d := (at(s + ahead + 2.0) - g).normalized(); var x := Vector3.UP.cross(d)
	if av_t <= 0.0:                                   # look for something in the way
		av_t = 0.12; var o := p + Vector3(0, 0.7, 0) + car.global_basis.z * (car.half().y + car.mid_z() + 0.1); var f := car.global_basis.z; var reach := 5.0 + maxf(sp, 0.0) * 0.95; var skip: Array[RID] = [car.get_rid()]; var h := Game.ray(o, o + f * reach, 2 | 1, skip); var w := car.half().x * 0.9
		if h.is_empty(): h = Game.ray(o + car.global_basis.x * w, o + car.global_basis.x * w + f * reach, 2, skip)
		if h.is_empty(): h = Game.ray(o - car.global_basis.x * w, o - car.global_basis.x * w + f * reach, 2, skip)
		if h.size() and h.collider is Vehicle:
			var side: float = car.global_basis.x.dot(h.collider.global_position - p); lane_to = clampf(lane + (-3.2 if side > 0.0 else 3.2), -4.2, 4.2)
		elif randf() < 0.12: lane_to = lane_to * 0.5
	var tight := clampf((minf(limit(s + 6.0), limit(s + ahead + 8.0)) - 7.0) / 12.0, 0.15, 1.0)        # no swerving in tight corners
	lane = move_toward(lane, lane_to * tight, dt * (3.4 if tight > 0.6 else 7.0)); g += x * lane
	var q := car.global_transform.affine_inverse() * g; var ang := atan2(q.x, q.z); var want := clampf(ang * 2.3, -1, 1); var vm := minf(limit(s + maxf(sp, 0.0) * 0.32), top) * k; vm = minf(vm, lerpf(60.0, 8.0, clampf((absf(ang) - 0.12) / 0.9, 0, 1)))
	stuck = stuck + dt if absf(sp) < 0.8 else maxf(stuck - dt, 0.0)
	jam = jam + dt if absf(sp) < 2.0 else maxf(jam - dt * 2.0, 0.0)
	if stuck > 1.5: stuck = 0.0; back = 1.5; lane_to = -lane_to if lane_to != 0.0 else 2.5
	if sp > vm + 0.8: return [0.0, clampf((sp - vm) * 0.17, 0.12, 1.0), want, false]
	return [clampf((vm - sp) * 0.34, 0.08, 1.0), 0.0, want, false]
func chase_drive(_rc: RoadCar, car: Vehicle, dt: float) -> void:
	if car.dead: car.thr = 0.0; return
	if done and not hold: car.thr = 0.0; car.brk = 0.5; car.st = 0.0; track(car.global_position); return
	var o := wheel(car, dt); car.thr = o[0]; car.brk = o[1]; car.st = o[2]; car.hb = o[3]
	if lost > 16.0 or car.global_basis.y.y < 0.3: jump += 1
	else: jump = 0
	if (jump > 260 or jam > 5.0) and not Game.traffic.seen(car.global_position) or jam > 11.0: put(car)
## Set the car back on its line (only when nobody is looking)
func put(car: Vehicle) -> void:
	jump = 0; jam = 0.0; back = 0.0; lane = 0.0; lane_to = 0.0; var a := at(s + 5.0); var b := at(s + 8.0); var d := (b - a).normalized(); var h := Game.ray(a + Vector3(0, 3, 0), a - Vector3(0, 5, 0), 1); var y: float = h.position.y if h.size() else a.y; car.global_transform = Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), Vector3(a.x, y + 0.15, a.z)); car.linear_velocity = d * 9.0; car.angular_velocity = Vector3.ZERO; car.reset_physics_interpolation()
