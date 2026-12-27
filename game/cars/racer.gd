class_name Racer extends RefCounted
## Drives a car along a fixed line as fast as its tyres allow. Race rivals, getaway cars and the automatic test driver use it.
var path := PackedVector3Array(); var cum := PackedFloat32Array(); var vmax := PackedFloat32Array(); var i := 0; var s := 0.0; var k := 1.0; var top := 60.0; var hold := false; var done := false; var stuck := 0.0; var back := 0.0; var lane := 0.0; var lane_to := 0.0; var av_t := 0.0; var name := ""; var v: Vehicle; var rc: RoadCar; var finish := 0.0; var jump := 0; var lost := 0.0; var jam := 0.0
var rl := PackedFloat32Array(); var rr := PackedFloat32Array(); var gap_v := 99.0          # free road left and right of the line; speed allowed by whoever is in front
## wide = use the whole width of the road (races); otherwise the car keeps to the lane it was given. reach = only the first part of the way
func line(p: PackedVector3Array, grip := 8.5, top_ := 60.0, wide := false, reach := 1e9) -> Racer:
	var c := Nav.cumulate(p); var L := minf(c[c.size() - 1], reach); var n := maxi(int(L / 4.0), 2); var j := 0; path = PackedVector3Array(); i = 0; s = 0.0; top = top_; done = false
	for q in n + 1:
		var d := L * q / n
		while j < p.size() - 2 and c[j + 1] < d: j += 1
		path.append(p[j].lerp(p[mini(j + 1, p.size() - 1)], (d - c[j]) / maxf(c[mini(j + 1, p.size() - 1)] - c[j], 0.01)))
	for r in 3:
		var q := path.duplicate()
		for e in range(1, path.size() - 1): path[e] = (q[e - 1] + q[e] * 2.0 + q[e + 1]) * 0.25
	rl.resize(path.size()); rr.resize(path.size()); rl.fill(2.6); rr.fill(0.6)
	if wide: _width(); _relax()
	cum = Nav.cumulate(path); vmax.resize(path.size())
	for e in path.size():
		var a := path[maxi(e - 2, 0)]; var b := path[e]; var d := path[mini(e + 2, path.size() - 1)]; var u := Vector2(b.x - a.x, b.z - a.z); var w := Vector2(d.x - b.x, d.z - b.z); var ang := absf(u.angle_to(w)) if u.length() > 0.1 and w.length() > 0.1 else 0.0
		vmax[e] = minf(sqrt(grip * (u.length() + w.length()) * 0.5 / maxf(ang, 0.001)), top_)
	for e in range(path.size() - 2, -1, -1): vmax[e] = minf(vmax[e], sqrt(vmax[e + 1] * vmax[e + 1] + 2.0 * 6.0 * (cum[e + 1] - cum[e])))
	return self
## How far the middle of a car may stray to the left and right of each lane: [left, right] per road class (blvd, ave, st, lane, rural, hwy, ramp) and lane
const ROOM := [[[0.8, 4.6], [4.4, 1.3]], [[4.4, 4.0], [7.8, 0.7]], [[3.7, 0.6]], [[3.6, 0.7]], [[4.0, 1.1]], [[1.0, 5.0], [4.7, 1.4]], [[2.0, 2.0]], [[1.2, 4.9], [4.7, 1.6]]]
func _width() -> void:
	var N := Game.nav; var g: CityGraph = N.g; var n := path.size(); var D := PackedVector3Array(); var on := PackedByteArray(); on.resize(n)
	for e in n:
		var d := path[mini(e + 1, n - 1)] - path[maxi(e - 1, 0)]; d.y = 0.0; d = d.normalized(); D.append(d); var q := N.nearest_lane(path[e], d, 0); rl[e] = 2.4; rr[e] = 0.5; on[e] = 0
		if q.is_empty() or q[2] > 0.7 or (q[4] as Vector3).dot(d) < 0.93: continue          # on a crossing
		var c: Array = ROOM[g.lane_info[q[0] * 8 + 5]]; var r: Array = c[mini(g.lane_info[q[0] * 8 + 1], c.size() - 1)]; rl[e] = r[0]; rr[e] = r[1]; on[e] = 1
	var e := 0
	while e < n:                                    # straight on over a crossing: no more room than the roads on both sides have
		if on[e]: e += 1; continue
		var b := e
		while b < n and not on[b]: b += 1
		if e > 0 and b < n and D[e - 1].dot(D[b]) > 0.8:
			for q in range(e, b): rl[q] = minf(rl[e - 1], rl[b]); rr[q] = minf(rr[e - 1], rr[b])
		e = b
	var L := rl.duplicate(); var R_ := rr.duplicate()
	for q in n:                                     # the road narrows a little before the narrow part
		for o in [-2, -1, 1, 2]: var k: int = clampi(q + o, 0, n - 1); if on[k] and on[q]: rl[q] = minf(rl[q], L[k]); rr[q] = minf(rr[q], R_[k])
## Bends the line as gently as the road allows: out, in to the apex, out again
func _relax() -> void:
	var n := path.size(); var base := path.duplicate(); var N := PackedVector3Array(); var x := PackedFloat32Array(); x.resize(n)
	for e in n: var d := base[mini(e + 1, n - 1)] - base[maxi(e - 1, 0)]; d.y = 0.0; N.append(Vector3.UP.cross(d.normalized()))
	for lv in [[4, 30], [2, 30], [1, 24]]:
		var h: int = lv[0]
		for it in int(lv[1]):
			for e in range(h * 2, n - h * 2):
				var q := (path[e - h] + path[e + h]) * 0.66667 - (path[e - h * 2] + path[e + h * 2]) * 0.16667; x[e] = clampf(lerpf(x[e], (q - base[e]).dot(N[e]), 0.9), -rr[e], rl[e]); path[e] = base[e] + N[e] * x[e]
	for e in n: rl[e] = maxf(rl[e] - x[e], 0.0); rr[e] = maxf(rr[e] + x[e], 0.0)
	var W := Game.world
	for e in n: var g := W.height(base[e].x, base[e].z); if absf(g - base[e].y) < 0.9: path[e].y = base[e].y + W.height(path[e].x, path[e].z) - g          # streets slope sideways too
## Moves the progress marker along; returns the distance from the line
func track(p: Vector3) -> float:
	var bd := 1e18; var b := i
	for e in range(maxi(i - 2, 0), mini(i + 14, path.size() - 1)):
		var q := Geometry3D.get_closest_point_to_segment(p, path[e], path[e + 1]); var d := q.distance_squared_to(p); if d < bd: bd = d; b = e; s = cum[e] + q.distance_to(path[e])
	i = b; if s > cum[cum.size() - 1] - 6.0: done = true
	return sqrt(bd)
func seek(d: float) -> void: i = clampi(cum.bsearch(d) - 1, 0, path.size() - 2); s = d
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
	var p := car.global_position; var sp := car.speed; lost = track(p); av_t -= dt; var u := maxf(sp, 0.0)
	if hold: return [0.0, 1.0, 0.0, true]
	if back > 0.0: back -= dt; var bq := car.global_transform.affine_inverse() * at(s + 9.0); return [-0.9, 0.0, -signf(bq.x) * 0.85, false]
	if av_t <= 0.0: av_t = 0.1; _look_out(car, u)
	var ahead := 4.0 + u * 0.42; var g := at(s + ahead); var d := (at(s + ahead + 2.0) - g).normalized(); var x := Vector3.UP.cross(d); lane = move_toward(lane, lane_to, dt * (2.4 + u * 0.07)); g += x * clampf(lane, -rr[i], rl[i])
	var q := car.global_transform.affine_inverse() * g; var ang := atan2(q.x, q.z); var want := car.steer_to(g); var vm := minf(minf(limit(s + u * 0.2), top) * k, gap_v); vm = minf(vm, lerpf(60.0, 6.5, clampf((absf(ang) - 0.25) / 0.8, 0, 1)))
	stuck = stuck + dt if absf(sp) < 0.8 and (gap_v > 2.0 or jam > 3.5) else maxf(stuck - dt, 0.0)
	jam = jam + dt if absf(sp) < 2.0 else maxf(jam - dt * 2.0, 0.0)
	if stuck > 1.5: stuck = 0.0; back = 1.4; lane_to = clampf(-lane_to if lane_to != 0.0 else 2.5, -rr[i], rl[i])
	if sp > vm + 0.6: return [0.0, clampf((sp - vm) * 0.22, 0.1, 1.0), want, false]
	return [clampf((vm - sp) * 0.45, 0.05, 1.0) * (1.0 - 0.35 * absf(want)) if vm > 0.5 else 0.0, 0.0 if vm > 0.5 else 1.0, want, false]
## Finds a way past the cars ahead, or slows down behind them. Everything is reckoned along and across the line, where they will be when we get there
func _look_out(car: Vehicle, u: float) -> void:
	gap_v = 99.0; var p := car.global_position; var f := car.global_basis.z; var hl := car.half().y; var hw := car.half().x + 0.35; var reach := 14.0 + u * 2.0; var O := []
	for o: Vehicle in Vehicle.live:
		if o == car or o == skip_ or o.mode == Vehicle.OFF: continue
		var d := o.global_position - p; if d.length_squared() > reach * reach or absf(d.y) > 4.0 or d.dot(f) < -hl: continue
		var vo := o.global_basis.z * o.speed; var along := vo.dot(f); var near := u - along; var gap := maxf(d.dot(f) - hl - (absf(o.global_basis.z.dot(f)) * o.half().y + absf(o.global_basis.x.dot(f)) * o.half().x), 0.0)
		if near < 0.5 and gap > 2.5 or gap > near * 2.6 + 3.0: continue
		var t := clampf(gap / maxf(near, 1.0), 0.0, 2.6); var L := _across(o.global_position + vo * t)
		if absf(L[0]) < 9.0: var x: Vector3 = L[1]; O.append([L[0], absf(o.global_basis.x.dot(x)) * o.half().x + absf(o.global_basis.z.dot(x)) * o.half().y + hw, gap, along, t])
	if O.is_empty(): lane_to = 0.0; return
	var e := mini(i + 2, path.size() - 1); var lo := -maxf(rr[i], rr[e]); var hi := maxf(rl[i], rl[e]); var T: Array[float] = [0.0, lane, lo, hi]; var best := lane; var bc := 1e9; var ok := false
	for o in O: T.append(o[0] - o[1] - 0.1); T.append(o[0] + o[1] + 0.1)
	for c in T:
		if c < lo - 0.01 or c > hi + 0.01: continue
		var cl := 9.0
		for o in O: cl = minf(cl, absf(c - o[0]) - o[1])
		var cost := absf(c - lane) + absf(c) * 0.35 + (0.0 if cl >= 0.0 else 50.0 - cl * 20.0)
		if cost < bc: bc = cost; best = c; ok = cl >= 0.0
	lane_to = best
	for o in O:
		var need := maxf(o[1] - absf(lane - o[0]), 0.0) / (2.4 + u * 0.07)          # seconds until the car is clear of it
		if not ok and absf(best - o[0]) < o[1]: gap_v = minf(gap_v, maxf(o[3], 0.0) + sqrt(11.0 * maxf(o[2] - 1.6, 0.0)))
		elif need > o[4]: gap_v = minf(gap_v, maxf(o[3], 0.0) + maxf(o[2] - 1.0, 0.0) / maxf(need, 0.25))
	if bold and jam > 1.0: gap_v = maxf(gap_v, 4.5)                    # the police shove their way through
var skip_: Vehicle = null; var bold := false
## [distance left of the line, direction across it] for a place near the part ahead
func _across(p: Vector3) -> Array:
	var bd := 1e18; var r := [99.0, Vector3.RIGHT]
	for e in range(maxi(i - 2, 0), mini(i + 22, path.size() - 1)):
		var q := Geometry3D.get_closest_point_to_segment(p, path[e], path[e + 1]); var d := q.distance_squared_to(p)
		if d < bd: bd = d; var x := Vector3.UP.cross(path[e + 1] - path[e]).normalized(); r = [(p - q).dot(x), x]
	return r
## Along the line without wheels on the ground, for as long as nobody is near enough to see it
func slide(car: Vehicle, dt: float) -> void:
	var L := cum[cum.size() - 1]; while i < path.size() - 2 and cum[i + 1] < s: i += 1
	var sp := move_toward(maxf(car.going.length(), 2.0), minf(limit(s + 3.0), top) * k, 6.5 * dt); s = minf(s + sp * dt, L); if s > L - 6.0: done = true
	var a := at(s); var d := at(minf(s + 3.0, L)) - at(maxf(s - 1.0, cum[i])); d = d.normalized() if d.length() > 0.2 else car.global_basis.z; var x := Vector3.UP.cross(d).normalized(); lost = 0.0; jam = 0.0; stuck = 0.0
	car.speed = sp; car.going = d * sp; car.global_transform = Transform3D(Basis(x, d.cross(x), d), a + x * lane + Vector3(0, 0.03, 0))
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
