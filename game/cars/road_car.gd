class_name RoadCar extends RefCounted
## The mind of one AI car. On the road it slides along its lane; after a bump the same mind steers the simulated car back.
var v: Vehicle; var tr: Traffic; var lane := -1; var turn := -1; var path := PackedVector3Array(); var cum := PackedFloat32Array(); var s := 0.0; var seg := 0; var nxt := []; var spd := 0.0; var acc := 0.0; var pers := 1.0; var lat := 0.0; var rear := Vector3.ZERO; var dir := Vector3.FORWARD; var key := -1
var think_t := 0.0; var wait := 0.0; var shock := 0.0; var calm := 0.0; var claim := -1; var look := {}; var rider: Rig; var panic := 0.0; var stuck := 0.0; var back_ := 0.0; var honk := 0.0; var mood := 0.0; var chase: Object = null; var goal := Vector3.INF; var hold := false; var born := 0.0; var keep := false; var fare: Object = null; var gone_mad := false; var limit := 99.0; var hp := 55.0; var pull := 0.0; var side := 0.0
func _init(t: Traffic, veh: Vehicle, l: int, at: float) -> void: tr = t; v = veh; v.brain = self; pers = randf_range(0.86, 1.14); mood = randf(); think_t = randf() * 0.15; enter_lane(l, at); snap()
func enter_lane(l: int, at := 0.0) -> void: _leave(); lane = l; turn = -1; path = tr.nav.lane_path(l); cum = Nav.cumulate(path); s = at; seg = 0; _seek(); key = l; tr.on.get_or_add(key, []).append(self); pick()
func enter_turn() -> void:
	var over := s - cum[cum.size() - 1]; _leave(); turn = nxt[2]; path = tr.nav.turn_path(turn); cum = Nav.cumulate(path); s = maxf(over, 0.0); seg = 0; _seek(); key = 100000 + turn; tr.on.get_or_add(key, []).append(self)
func _leave() -> void: if key >= 0 and tr.on.has(key): tr.on[key].erase(self)
func free_road() -> void:
	_leave(); key = -1
	if claim >= 0 and tr.claims.get(claim, [null])[0] == self: tr.claims.erase(claim)
	claim = -1
func pick() -> void:
	var ex := tr.nav.exits(lane)
	if ex.is_empty(): nxt = []; return
	if goal != Vector3.INF:             # head for a place: take the exit whose route is shortest
		var e := tr.nav.nearest_lane(goal, Vector3.ZERO, 3); var ids := tr.nav.road.get_id_path(lane, e[0]) if e.size() else PackedInt64Array()
		if ids.size() > 1: for x in ex: if x[0] == ids[1]: nxt = x; return
	var w := []; var tot := 0.0
	for x in ex: var k: float = [3.0, 1.6, 1.2, 0.04][x[1]]; w.append(k); tot += k
	var r := randf() * tot
	for i in ex.size():
		r -= w[i]
		if r <= 0.0: nxt = ex[i]; return
	nxt = ex[-1]
func _seek() -> void: while seg < path.size() - 2 and cum[seg + 1] < s: seg += 1
func at(d: float) -> Vector3:
	var L := cum[cum.size() - 1]
	if d > L and nxt.size() and turn < 0: var p := tr.nav.turn_path(nxt[2]); var c := Nav.cumulate(p); return _on(p, c, d - L) if d - L < c[c.size() - 1] or p.size() < 2 else _on2(tr.nav.g.lane_off[nxt[0]], d - L - c[c.size() - 1])
	elif d > L and turn >= 0: return _on2(tr.nav.g.lane_off[nxt[0]], d - L)
	return _on(path, cum, d)
func _on2(o: int, d: float) -> Vector3: var a := tr.nav.g.lane_pts[o]; var b := tr.nav.g.lane_pts[o + 1]; return a + (b - a).normalized() * d
static func _on(p: PackedVector3Array, c: PackedFloat32Array, d: float) -> Vector3:
	var i := 0
	while i < p.size() - 2 and c[i + 1] < d: i += 1
	return p[i].lerp(p[i + 1], (d - c[i]) / maxf(c[i + 1] - c[i], 0.01)) if p.size() > 1 else p[0]
func snap() -> void: dir = (at(s + 0.5) - at(s)).normalized(); rear = at(s) - dir * (v.mount[0].z - v.mount[2].z); _pose(at(s)); v.reset_physics_interpolation()
func _pose(f: Vector3) -> void:
	var wb := v.mount[0].z - v.mount[2].z; var d := f - rear; dir = d / maxf(d.length(), 0.01); rear = f - dir * wb; var x := Vector3.UP.cross(dir).normalized(); v.global_transform = Transform3D(Basis(x, dir.cross(x), dir), rear - dir * v.mount[2].z)
func road_step(dt: float) -> void:
	spd = maxf(spd + acc * dt, 0.0); s += spd * dt; var L := cum[cum.size() - 1]
	if s >= L:
		if turn >= 0:
			if claim >= 0: if tr.claims.get(claim, [null])[0] == self: tr.claims.erase(claim)
			claim = -1; enter_lane(nxt[0], s - L)
		elif nxt.is_empty(): s = L; spd = 0.0; wait += dt; return
		else: enter_turn()
	while seg < path.size() - 2 and cum[seg + 1] < s: seg += 1
	var a := path[seg]; var b := path[mini(seg + 1, path.size() - 1)]; var f := a.lerp(b, clampf((s - cum[seg]) / maxf(cum[mini(seg + 1, path.size() - 1)] - cum[seg], 0.01), 0, 1))
	var pd := (b - a).normalized(); if absf(lat) > 0.005 or side != 0.0: lat = move_toward(lat, side, dt * minf(1.5, 0.05 + spd * 0.2 if side != 0.0 else 0.3 + spd * 0.12)); f += Vector3.UP.cross(pd) * lat
	if spd > 0.02 or v._pitch != 0.0: _pose(f)
	v.steer = clampf(lerpf(v.steer, dir.signed_angle_to((at(s + 2.0) + Vector3.UP.cross(pd) * lat - rear).normalized(), Vector3.UP) * 1.6, 0.25), -0.6, 0.6); v.speed = spd; v._pitch = lerpf(v._pitch, clampf(-acc * 0.0055, -0.035, 0.03), 1.0 - exp(-5.0 * dt)); v.vis.rotation.x = v._pitch; v.brk = 1.0 if acc < -0.8 or spd < 0.3 else 0.0; v.rpm = 0.2 + fmod(spd * 0.045, 0.55); v.load_ = clampf(acc * 0.4, 0, 1)
	if absf(v._pitch) < 0.0005 and spd < 0.02: v._pitch = 0.0
## Somebody with a siren wants to get past: over to the side of the road and wait. Returns the speed still allowed (99 = nobody near)
func _siren() -> float:
	var p := v.global_position; var x := Vector3.UP.cross(dir); var r := 99.0
	for o: Vehicle in tr.sirens:
		var d := o.global_position - p; var z := d.dot(dir)
		if o == v or absf(d.y) > 4.0 or z < -65.0 or z > 42.0 or absf(d.dot(x)) > 11.0: continue
		if -signf(z) * o.global_basis.z.dot(dir) * o.speed > 1.0 or absf(z) < 8.0: r = minf(r, 3.5 if absf(z) > 34.0 else 0.0)
	return r
const SIDE := [[-0.3, -0.6], [-0.3, -0.6], [-0.35], [-0.5], [-1.5], [-0.3, -1.2], [-1.4], [-0.3, -1.4]]          # room to the right, per kind of road and lane
## Decides acceleration. Runs about 8 times a second.
func think(dt: float) -> void:
	honk -= dt; panic -= dt; var L := cum[cum.size() - 1]; var left := L - s; var nav := tr.nav; var v0 := minf(nav.speed(lane) * pers * tr.pace * (1.7 if panic > 0 or gone_mad else 1.0), limit); var turny: float = [99.0, 5.6, 7.0, 3.6][nxt[1]] if nxt.size() else 0.0; if turn >= 0: v0 = minf(v0, turny * (1.4 if panic > 0 else 1.0) if turny < 90 else 12.0)
	elif turny < 90.0: v0 = minf(v0, sqrt(turny * turny + 4.6 * maxf(left - 1.0, 0.0)))
	v.blink = 0 if shock <= 0.0 else 3; pull -= dt; side = 0.0
	if tr.sirens.size() and turn < 0 and chase == null and not gone_mad:
		var w := _siren(); if w < 90.0: pull = 1.5; v0 = minf(v0, maxf(w, 0.05))
	if pull > 0.0 and turn < 0: var c_: Array = SIDE[nav.g.lane_info[lane * 8 + 5]]; side = c_[mini(nav.g.lane_info[lane * 8 + 1], c_.size() - 1)]
	if nxt.size() and (turn >= 0 or left < 32.0) and nxt[1] in [1, 2]: v.blink = 2 if nxt[1] == 1 else 1
	var gap := 1e9; var lv := 0.0
	for c: RoadCar in tr.on.get(key, []):
		if c != self and c.s > s and c.s - s < gap + c.v.half().y + v.half().y: gap = c.s - s - _len(c); lv = c.spd
	if gap > left - 4.0 and nxt.size():
		for k in ([100000 + int(nxt[2]), int(nxt[0])] if turn < 0 else [int(nxt[0])]):
			for c: RoadCar in tr.on.get(k, []): var g := left + c.s - _len(c) + (0.0 if k >= 100000 or turn >= 0 else 9.0); if g < gap: gap = g; lv = c.spd
	var hz := tr.ahead(self); if hz.x < gap: gap = hz.x; lv = hz.y
	if turn < 0 and nxt.size() and left < maxf(9.0, spd * spd / 6.0 + 6.0) and panic <= 0.0 and not gone_mad:
		if not _may_go(left): var g := left - 0.6; if g < gap: gap = g + 1.8; lv = 0.0
	elif turn < 0 and nxt.is_empty(): gap = minf(gap, left)
	if hold: gap = minf(gap, 1.1); lv = 0.0
	var a0 := minf(float(v.T.a) * 0.55, 2.6) * (1.6 if panic > 0 or gone_mad else 1.0); acc = a0 * (1.0 - pow(spd / maxf(v0, 0.5), 4.0))
	if gap < 200.0: var ss := 2.0 + maxf(0.0, spd * 1.05 + spd * (spd - lv) / (2.0 * sqrt(a0 * 3.2))); acc = minf(acc, a0 * (1.0 - pow(spd / maxf(v0, 0.5), 4.0) - pow(ss / maxf(gap, 0.35), 2.0)))
	acc = clampf(acc, -9.0, a0)
	if spd < 0.4 and gap < 6.0: wait += dt
	else: wait = maxf(wait - dt * 2.0, 0.0)
	if hz.z > 0.5 and spd < 1.5 and wait > 2.0 and honk <= 0.0: honk = randf_range(2.5, 6.0); v.horn = randf_range(0.25, 0.8)
	if turn < 0 and left > 22.0 and gap < 14.0 and lv < v0 * 0.6 and (wait > 1.2 or randf() < 0.02): change()
func _len(c: RoadCar) -> float: return c.v.half().y + v.half().y + (v.mount[0].z - v.mid_z()) * -1.0 + (c.v.mount[0].z - c.v.mid_z())
func _may_go(left: float) -> bool:
	var n := tr.nav.end_node(lane); var nd := tr.nav.g.node[n]; var k: int = nxt[1]
	for c: RoadCar in tr.on.get(int(nxt[0]), []): if c.s < 7.5 and c.spd < 1.2: return false                 # leave the junction clear
	if nd.z >= 0.0:
		var d := path[path.size() - 1] - path[path.size() - 2]; var ax := 0 if absf(d.z) > absf(d.x) else 1; var t := Nav.light_t(tr.clock, nd.z, ax)
		if t >= 19.0: return false
		if t >= 16.0: return left < spd * 1.1
		if k == 2 and t < 15.0: return not _oncoming(n, d.normalized())
		return true
	var c = tr.claims.get(n)
	if c == null or c[0] == self or not is_instance_valid(c[0].v) or tr.time > c[1]: tr.claims[n] = [self, tr.time + 7.0]; claim = n; return true
	return wait > 9.0
func _oncoming(n: int, d: Vector3) -> bool:
	for l: int in tr.nav.into.get(n, []):
		if l == lane: continue
		for c: RoadCar in tr.on.get(l, []): var r: float = c.cum[c.cum.size() - 1] - c.s; if r < 26.0 and c.dir.dot(d) < -0.6 and c.nxt.size() and c.nxt[1] != 2 and c.spd > 1.0: return true
	return false
func change() -> void:
	var g := tr.nav.g; var c := g.lane_info[lane * 8 + 2]; var i := g.lane_info[lane * 8 + 1]
	for o in ([1, -1] if randf() < 0.5 else [-1, 1]):
		var l: int = lane + o
		if i + o < 0 or i + o >= c or l < 0 or l >= tr.nav.lanes or g.lane_info[l * 8] != g.lane_info[lane * 8] or g.lane_info[l * 8 + 3] != g.lane_info[lane * 8 + 3]: continue
		var ok := true
		for x: RoadCar in tr.on.get(l, []): if absf(x.s - s) < 11.0 + spd: ok = false
		if not ok: continue
		var f := at(s); enter_lane(l, s); var p := at(s); var pd := (at(s + 1.0) - p).normalized(); s += (f - p).dot(pd); _seek(); lat = (f - p).dot(Vector3.UP.cross(pd)); wait = 0.0; return
## Hand over to physics, for instance just before somebody hits us
func wake() -> void: if v.mode == Vehicle.ROAD: v.vis.rotation.x = 0.0; v.engine = true; v.set_mode_(Vehicle.PHYS, dir * spd); calm = 0.0; stuck = 0.0; v.world = tr.world
func bumped(dv: float, by_player: bool) -> void: shock = clampf(1.0 + dv * 0.35, 1.0, 5.0); calm = 0.0; honk = 0.0; if by_player: tr.offended(self, dv)
## Steering a simulated car (called by Vehicle every physics tick)
## Driving where the ground is not solid
func glide(car: Vehicle, dt: float) -> void:
	var R: Racer = chase if chase is Racer else (chase.get("R") if chase else null)
	if R and R.path.size() > 2 and not R.hold and not R.done: R.slide(car, dt)
	elif chase == null and path.size() > 1: spd = car.going.length(); calm = 0.0; car.held = false; rear = car.global_position + car.global_basis.z * car.mount[2].z; car.set_mode_(Vehicle.ROAD); car.thr = 0.0
	else: car.going = Vector3.ZERO; car.speed = 0.0
func drive(car: Vehicle, dt: float) -> void:
	if chase and chase.has_method("chase_drive"): chase.chase_drive(self, car, dt); return
	shock -= dt; spd = maxf(car.speed, 0.0); var p := car.global_position + car.global_basis.z * car.mount[0].z
	if car.dead or car.global_basis.y.y < 0.4: car.thr = 0; tr.abandon(self); return
	var bs := s; var bd := 1e9                            # where on the path are we
	for k in 14: var q := s - 3.0 + k * 1.5; var e := at(q).distance_squared_to(p); if e < bd: bd = e; bs = q
	s = maxf(bs, 0.0); _seek(); var L := cum[cum.size() - 1]
	if s >= L - 0.4 and nxt.size():
		if turn < 0: enter_turn()
		else: enter_lane(nxt[0], 0.0)
	var want := car.steer_to(at(s + 4.0 + spd * 0.45))
	if shock > 0.0 and panic <= 0.0: car.thr = 0.0; car.brk = 0.8 if tr.sirens.is_empty() else 0.12; car.st = 0.0; car.blink = 3; return
	if back_ > 0.0: back_ -= dt; car.thr = -0.7; car.brk = 0.0; car.st = -want; return
	car.st = want; car.hb = false
	if acc > 0.0: car.thr = clampf(acc * 0.34 + 0.12, 0, 1); car.brk = 0.0
	else: car.thr = 0.0; car.brk = clampf(-acc * 0.16, 0.0, 1.0)
	stuck = stuck + dt if absf(car.speed) < 0.4 and acc > 0.4 else 0.0
	if stuck > 3.0: stuck = 0.0; back_ = 1.6
	var err := sqrt(bd); calm = calm + dt if err < 1.6 and absf(want) < 0.35 and car.global_basis.y.y > 0.97 and car.on_ground == 4 else 0.0
	if calm > 1.6 and not tr.near_phys(self):              # back onto the rails
		var pd := (at(s + 1.0) - at(s)).normalized(); lat = (p - at(s)).dot(Vector3.UP.cross(pd)); rear = car.global_position + car.global_basis.z * car.mount[2].z; car.linear_velocity = Vector3.ZERO; car.angular_velocity = Vector3.ZERO; car.set_mode_(Vehicle.ROAD); car.thr = 0.0
