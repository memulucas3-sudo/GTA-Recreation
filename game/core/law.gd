class_name Law extends Node
## Heat: who saw what, who comes for you, and how to lose them. Also the brain of everyone who fights on foot.
signal changed(level: int)
signal detained
const PTS := {"assault": 0.22, "kill": 0.9, "shots": 0.14, "carjack": 0.55, "theft": 0.4, "blast": 0.95, "cop": 0.9, "copkill": 1.5, "robbery": 0.55, "vandal": 0.2}
const STEP := [0.5, 1.4, 2.8, 4.6, 7.0]; const EVADE := [9.0, 15.0, 23.0, 32.0, 42.0]; const CARS := [1, 2, 3, 4, 5]
var heat := 0.0; var level := 0; var top := 0; var enabled := true; var hidden := 0.0; var searching := false; var last_pos := Vector3.ZERO; var units: Array[Unit] = []; var cops: Array[Ped] = []; var reports := []; var hard := 0.42; var blocks_t := 20.0; var known_car: Vehicle; var hold := 0.0; var _t := 0.0; var _cool := {}; var _see_i := 0; var spawn_t := 0.0; var beat_t := 6.0; var busy := false; var contact := false
func _ready() -> void:
	Game.player.died.connect(func(_how): _knocked_out())
func radius() -> float: return 70.0 + 38.0 * level
func evade_left() -> float: return maxf(EVADE[level - 1] * (0.65 if Game.econ and Game.econ.perk("scanner") > 0.0 else 1.0) * (0.55 if known_car and Game.player.car != known_car else 1.0) - hidden, 0.0) if level > 0 else 0.0
# ------------------------------------------------------------------ crimes and witnesses
func crime(kind: String, pos: Vector3, victim: Object = null) -> void:
	if not enabled or busy: return
	var gang := false
	if victim is Ped:
		if victim.team == "police": kind = "copkill" if kind == "kill" else ("cop" if kind == "assault" else kind)
		elif victim.team != "civ": gang = true
		elif victim.foe == Game.player and kind == "assault": return      # they started it
	var now: float = Game.time; var wait: float = {"shots": 2.0, "assault": 1.2, "cop": 1.5, "blast": 1.0}.get(kind, 0.1)
	if now - float(_cool.get(kind, -99.0)) < wait: return
	_cool[kind] = now; var p: float = PTS.get(kind, 0.2) * (0.35 if gang else 1.0)
	if kind in ["cop", "copkill"] or level > 0 and (_cop_near(pos, 80.0) or not searching) or _cop_near(pos, 55.0, true): add(p); return
	var w: Ped = null; var bd := 34.0                     # somebody has to call it in
	for q: Ped in Game.crowd.peds:
		if q.team != "civ" or q == victim or q.busy() or q.state in [Ped.CHASE, Ped.FIGHT]: continue
		var d := q.global_position.distance_to(pos); if d < bd and Game.ray(q.chest(), pos + Vector3(0, 1.2, 0), 1).is_empty(): bd = d; w = q
	var town := Nav.district(pos) != ""
	if w: reports.append([randf_range(4.5, 8.0), p, w, pos, kind])
	elif kind in ["shots", "blast"] and town: reports.append([randf_range(5.0, 9.0), p, null, pos, kind])
	elif reports.size(): reports[0][1] += p * 0.5
func add(p: float) -> void:
	if not enabled: return
	heat = minf(heat + p, 8.5); hidden = 0.0; searching = false; last_pos = Game.player.global_position; _level()
func _level() -> void:
	var l := 0
	for i in 5: if heat >= STEP[i]: l = i + 1
	if l == level: return
	if level == 0: contact = false
	if l > level: spawn_t = 1.5 if level == 0 else minf(spawn_t, 1.0); known_car = Game.player.car; top = maxi(top, l)
	level = l; changed.emit(l)
	if Game.audio and l > 0: Game.audio.ui("heat")
func set_level(l: int) -> void: heat = STEP[l - 1] + 0.05 if l > 0 else 0.0; hidden = 0.0; searching = false; last_pos = Game.player.global_position; _level()
func clear(quiet := false) -> void:
	heat = 0.0; reports.clear(); hidden = 0.0; searching = false; hold = 0.0; _level()
	for u in units.duplicate(): u.leave()
	for c in cops: if c.state != Ped.DEAD: c.foe = null; if not c.busy(): _walk_off(c)
	if not quiet and Game.hud: Game.hud.toast("You lost them", "heat")
func _cop_near(pos: Vector3, r: float, must_see := false) -> bool:
	for c in cops: if c.state != Ped.DEAD and c.global_position.distance_to(pos) < r and (not must_see or Game.ray(c.chest(), pos + Vector3(0, 1.2, 0), 1).is_empty()): return true
	for v in Vehicle.live: if v.kind == "police" and v.brain and v.global_position.distance_to(pos) < r and (not must_see or Game.ray(v.global_position + Vector3(0, 1.4, 0), pos + Vector3(0, 1.2, 0), 1).is_empty()): return true
	return false
func patrols() -> bool:
	var n := 0
	for c in Game.traffic.cars: if c.v.kind == "police": n += 1
	return n < 2 and level == 0
# ------------------------------------------------------------------ the loop
func _physics_process(dt: float) -> void:
	var P: Player = Game.player; _t -= dt; beat_t -= dt
	if P == null: return
	for i in range(reports.size() - 1, -1, -1):
		var r: Array = reports[i]; r[0] -= dt; var w: Ped = r[2]
		if w and is_instance_valid(w):
			if w.state == Ped.DEAD or w.state == Ped.DOWN or w.state == Ped.COWER and randf() < dt * 0.2: reports.remove_at(i); continue
			if r[0] < 3.2 and w.state == Ped.FLEE and w.global_position.distance_to(r[3]) > 16.0: w.state = Ped.STAND; w.act = "phone"; w.fear = 6.0; w.think = 3.0
		if r[0] <= 0.0:
			reports.remove_at(i); add(maxf(r[1], 0.5 if heat <= 0.0 and r[4] != "assault" else r[1])); last_pos = r[3]
			if level > 0 and Game.hud: Game.hud.toast("Someone called it in", "heat")
	if level > 0: _pursue(dt, P)
	else:
		heat = maxf(heat - dt * 0.012, 0.0)
		if beat_t <= 0.0: beat_t = 5.0; _beat(P)
	if _t <= 0.0: _t = 0.5; _tidy(P)
func _sees(P: Player) -> bool:
	# one ray per tick, going round everybody who could see
	var L := []
	for u in units: if is_instance_valid(u.v) and u.rc: L.append(u.v.global_position + Vector3(0, 1.4, 0))
	for c in cops: if not c.busy(): L.append(c.chest() + Vector3(0, 0.35, 0))
	if L.is_empty(): return false
	_see_i = (_see_i + 1) % L.size(); var a: Vector3 = L[_see_i]; var b := P.global_position + Vector3(0, 1.2 if not P.crouch else 0.8, 0); var far := 95.0 if P.seated() else 62.0
	if a.distance_to(b) > far * (0.75 if Game.sky.night > 0.5 else 1.0): return false
	return Game.ray(a, b, 1).is_empty() or Game.rooms != null and Game.rooms.sees(a, b)
func _pursue(dt: float, P: Player) -> void:
	if P.state == Player.DEADS or busy: return
	if _sees(P):
		contact = true; hidden = 0.0; last_pos = P.global_position; known_car = P.car if P.seated() else known_car
		if searching:
			searching = false
			if Game.audio: Game.audio.ui("spotted")
	else:
		var out := P.global_position.distance_to(last_pos) > radius(); hidden += dt * (1.9 if out else 1.0) * (0.35 if hidden < 2.0 else 1.0) * (1.0 if contact else 0.45)
		if hidden < 3.0: last_pos = P.global_position + P.vel() * 0.5            # word goes round by radio: they stay on the trail for a while
		else: searching = true
		if evade_left() <= 0.0: clear(); return
	spawn_t -= dt; blocks_t -= dt
	if spawn_t <= 0.0:
		spawn_t = [3.2, 2.6, 2.1, 1.7, 1.4][level - 1]; var n := 0
		for u in units: if u.rc and not u.v.dead: n += 1
		if n < CARS[level - 1] and Game.traffic.enabled: _dispatch(P)
	if level >= 4 and blocks_t <= 0.0 and P.seated() and P.car.speed > 9.0 and not searching: blocks_t = 26.0; _roadblock(P)
	# arrest: an officer close to someone who has stopped fighting back
	var near := false
	if level <= 3:
		for c in cops:
			if c.busy() or c.foe != P: continue
			var l := c.global_position.distance_to(P.global_position if not P.seated() else P.car.door_spot(0))
			if l < (1.75 if not P.seated() else 1.5) and (P.vel().length() < 1.6 or P.down): near = true
	hold = hold + dt if near and not (P.gun_out() and P.aiming) else maxf(hold - dt * 2.0, 0.0)
	if hold > (1.15 if P.seated() else 0.8): _detain(P)
func _tidy(P: Player) -> void:
	for u in units.duplicate():
		if not is_instance_valid(u.v) or u.v.dead or u.rc == null and u.v.global_position.distance_to(P.global_position) > 170.0: u.drop()
		elif u.v.global_position.distance_to(P.global_position) > (230.0 if level and P.vel().length() < 14.0 else 165.0): u.drop(true)
	for c in cops.duplicate():
		if not is_instance_valid(c) or not Game.crowd.peds.has(c): cops.erase(c); continue
		if c.state == Ped.DEAD: cops.erase(c); continue
		if c.keep and c.global_position.distance_to(P.global_position) > (110.0 if c.foe else 70.0) and not Game.crowd._seen(c.global_position): cops.erase(c); Game.crowd.remove(c)
## Officers walking a beat when all is quiet
func _beat(P: Player) -> void:
	if Nav.district(P.global_position) == "" or cops.size() >= 2 or randf() < 0.55: return
	var L: PackedInt32Array = Game.nav.walks_in(P.global_position, 38.0, 62.0); if L.is_empty(): return
	var i := L[randi() % L.size()]; if Game.crowd._seen(Game.nav.g.walk[i]): return
	var c := officer(Game.nav.g.walk[i], 0); c.start_walk(i)
func officer(at: Vector3, lv: int) -> Ped:
	var c: Ped = Game.crowd.spawn(Game.crowd.ready_look(Looks.police), at, Ped.STAND); c.team = "police"; c.keep = true; c.hp0 = 80.0 if lv < 4 else 110.0; c.hp = c.hp0; c.armor = 25.0 if lv < 4 else 70.0; c.skill = 0.75 + 0.12 * lv; c.gait = 1.25; c.cash = 0; c.talkable = true; c.walk_clip = "walk"; cops.append(c); return c
func _arms_for(c: Ped, i: int) -> void:
	var g: String = "" if level < 2 and not Game.player.scary() else ("pistol" if level < 3 else (["pistol", "shotgun"][i % 2] if level == 3 else ["smg", "rifle"][i % 2]))
	if g != "" and c.gun == "": c.arm(g)
# ------------------------------------------------------------------ sending cars
## [lane, distance along it] for a car that should turn up nearby without being seen to appear
static func lane_for(P: Player, near := 60.0, far := 165.0) -> Array:
	var c := P.global_position + P.vel() * 3.0; var best := []; var bs := -1e9
	for l in Game.nav.lanes_in(c, 150.0):
		if Game.nav.len_[l] < 16.0: continue
		var path: PackedVector3Array = Game.nav.lane_path(l); var k := randf_range(6.0, Game.nav.len_[l] - 6.0); var q := RoadCar._on(path, Nav.cumulate(path), k); var d := q.distance_to(P.global_position)
		if d < near or d > far or Game.traffic.seen(q) and d < 125.0: continue
		var s := -absf(d - 88.0) * 0.5 + randf() * 22.0 + ((q - P.global_position).normalized().dot(P.vel()) * 1.5 if P.seated() else 0.0) + 26.0 * (path[path.size() - 1] - path[0]).normalized().dot((P.global_position - q).normalized())          # better one that is already driving our way
		for v in Vehicle.live: if v.global_position.distance_squared_to(q) < 90.0: s = -1e9
		if s > bs: bs = s; best = [l, k]
	return [] if bs < -1e8 else best
func _dispatch(P: Player) -> void:
	var best := lane_for(P); if best.is_empty(): return
	var rc: RoadCar = Game.traffic.spawn("police", best[0], best[1]); rc.keep = true; rc.wake(); var u := Unit.new(); u.setup(self, rc); units.append(u)
func _roadblock(P: Player) -> void:
	var e: Array = Game.nav.nearest_lane(P.global_position, P.car.global_basis.z, 1); if e.is_empty(): return
	var l: int = e[0]; var left: float = 125.0 + float(e[1]); var guard := 0
	while left > Game.nav.len_[l] and guard < 8:
		left -= Game.nav.len_[l]; guard += 1; var X: Array = Game.nav.exits(l); if X.is_empty(): return
		var st := X.filter(func(x): return x[1] == 0); l = (st if st.size() else X)[0][0]
	var path: PackedVector3Array = Game.nav.lane_path(l); var cum := Nav.cumulate(path); var k := clampf(left, 6.0, Game.nav.len_[l] - 6.0); var q := RoadCar._on(path, cum, k); var d := (RoadCar._on(path, cum, k + 1.0) - q).normalized(); var r := Vector3(-d.z, 0, d.x)
	if Game.traffic.seen(q) and q.distance_to(P.global_position) < 90.0: return
	for v in Vehicle.live: if v.global_position.distance_to(q) < 9.0 and v.brain is RoadCar and not v.brain.keep: Game.traffic.give(v)
	for i in 2:
		var at := q - r * (0.6 + 5.4 * i) + d * randf_range(-0.6, 0.6); var h := Game.ray(at + Vector3(0, 4, 0), at - Vector3(0, 6, 0), 1); if h.is_empty(): continue
		var v: Vehicle = Game.traffic.take("police", Transform3D(Basis(Vector3.UP, atan2(r.x, r.z) + randf_range(-0.2, 0.2) + (PI if i else 0.0)), h.position + Vector3(0, 0.08, 0)), Vehicle.PHYS); v.siren = true; v.engine = true; v.hb = true; v.owner_tag = "law"; Game.traffic.parked[-v.get_instance_id()] = v
		for j in 1 + int(level > 4):
			var c := officer(h.position + d * (2.0 + 0.4 * j) + r * (0.8 - 1.6 * j), level); _arms_for(c, i + j); c.foe = P; c.state = Ped.SHOOT; c.spot = c.global_position; c.move_t = 12.0; c.duck = 1.0
	if Game.hud: Game.hud.toast("Roadblock ahead", "heat")
# ------------------------------------------------------------------ a patrol car with its crew
class Unit extends RefCounted:
	var law; var rc: RoadCar; var v: Vehicle; var crew := 2; var R := Racer.new(); var direct := false; var pt := 0.0; var stuck := 0.0; var back := 0.0; var still := 0.0; var shoot := 1.5; var wander := Vector3.INF; var going := false; var bs := 0.0; var seed_ := randi(); var about := 0.0; var ab_t := 0.0; var ab_side := 1.0; var ab_dir := Vector3.ZERO; var ab_rest := 0.0
	func setup(l, r: RoadCar) -> void: law = l; rc = r; v = r.v; rc.chase = self; rc.free_road(); v.siren = l is Law; v.blink = 0; v.lights = true; v.owner_tag = "law" if l is Law else "tally"; pt = 0.0
	func leave() -> void:                       # back to normal traffic
		if rc and is_instance_valid(v) and not v.dead:
			v.siren = false; rc.chase = null; rc.keep = false; var e: Array = Game.nav.nearest_lane(v.global_position, v.global_basis.z, 1)
			if e.size(): rc.enter_lane(e[0], e[1])
			else: Game.traffic.abandon(rc)
		law.units.erase(self)
	func drop(gone := false) -> void:
		if gone and rc and is_instance_valid(v) and not Game.traffic.seen(v.global_position): rc.chase = null; Game.traffic.give(v)
		elif rc and is_instance_valid(v): rc.chase = null; rc.keep = false; if not v.dead: Game.traffic.abandon(rc)
		rc = null; law.units.erase(self)
	func chase_drive(_rc: RoadCar, car: Vehicle, dt: float) -> void:
		var P: Player = Game.player; var p := car.global_position; var sp := car.speed; var tv: Vector3 = P.vel(); var on_foot := not P.seated(); var goal: Vector3 = P.global_position + tv * 0.35 if not law.searching else law.last_pos
		if law.searching:
			if wander == Vector3.INF or p.distance_to(wander) < 14.0: var a := randf() * TAU; wander = law.last_pos + Vector3(cos(a), 0, sin(a)) * randf_range(20, law.radius())
			goal = wander
		else: wander = Vector3.INF
		if car.dead or car.global_basis.y.y < 0.35: _out(true); return
		var d := goal - p; d.y = 0.0; var l := d.length(); pt -= dt; var stop := false; var vmax: float = 31.0 + law.level * 1.6; var want := 0.0
		plan_t += dt; var on_line: bool = not direct and R.path.size() > 2 and not R.done and R.lost < 6.0 and R.cum[R.cum.size() - 1] - R.s > 14.0
		if pt <= 0.0 or (not direct and not on_line):
			direct = l < 60.0 and absf(goal.y - p.y) < 4.0; pt = 0.9 + randf() * 0.4; var side := Vector3.UP.cross(d).normalized() * (car.half().x + 0.25)
			for q in [-1.0, 1.0]: if direct and not Game.ray(p + side * q + Vector3(0, 0.8, 0), goal + side * q * minf(l * 0.05, 1.0) + Vector3(0, 0.8, 0), 1).is_empty(): direct = false          # wide enough for the whole car
			if direct: pt = 0.2; R.path = PackedVector3Array()
			if not direct and (not on_line or plan_t > 5.0 or goal.distance_to(plan_to) > 16.0):
				var h := car.global_basis.z; var w := Game.nav.route(p, goal, h); ab_rest -= 1.0
				if on_line and w.size() > 2 and Geometry3D.get_closest_point_to_segment(p, w[0], w[mini(2, w.size() - 1)]).distance_to(p) > 5.0 and about == 0.0: return _along(car, P, tv, l, vmax, dt)          # in the middle of a junction: first finish what we are doing
				plan_t = 0.0; plan_to = goal
				if sp < 17.0 and about == 0.0 and ab_rest <= 0.0:                    # is the way back much shorter? then turn round in the street
					var w2 := Game.nav.route(p, goal, -h); if w2.size() > 2 and Nav.cumulate(w2)[-1] + 45.0 < (Nav.cumulate(w)[-1] if w.size() > 2 else 1e9): w = w2; _begin_about(car, (w2[mini(3, w2.size() - 1)] - w2[0]).normalized())
				if w.size() > 2: R.line(w, 8.4, vmax, false, 260.0)
				else: direct = true
		if about != 0.0 and _about(car, dt): return
		if not direct:                             # along the streets: brakes for the corners, passes whoever is in the way
			return _along(car, P, tv, l, vmax, dt)
		want = car.steer_to(goal); var q := car.global_transform.affine_inverse() * goal; var ang := atan2(q.x, q.z); vmax = lerpf(vmax, 7.5, clampf((absf(ang) - 0.1) / 0.8, 0, 1))
		if law.searching: vmax = minf(vmax, 13.0)
		elif on_foot or tv.length() < 1.2: vmax = minf(vmax, sqrt(maxf(2.0 * 5.5 * (l - 8.5), 0.0))); stop = l < 10.5
		elif l < 11.0: vmax = minf(vmax, tv.length() + (7.0 if law.level >= 3 else 0.5))
		# keep off walls and other cars
		var o := p + Vector3(0, 0.65, 0) + car.global_basis.z * car.half().y * 0.8; var f := car.global_basis.z; var reach := 4.0 + maxf(sp, 0.0) * 0.75; var skip: Array[RID] = [car.get_rid()]
		if P.car: skip.append(P.car.get_rid())
		var hc := Game.ray(o, o + f * reach, 1 | 2, skip)
		if hc.size() and hc.normal.y < 0.6:
			var hl := Game.ray(o, o + f.rotated(Vector3.UP, 0.45) * reach, 1 | 2, skip); var hr := Game.ray(o, o + f.rotated(Vector3.UP, -0.45) * reach, 1 | 2, skip); var a := o.distance_to(hl.position) if hl.size() else reach; var b := o.distance_to(hr.position) if hr.size() else reach; var dc := o.distance_to(hc.position)
			want = clampf(want * 0.4 + (1.0 if a > b else -1.0) * clampf(1.3 - dc / reach, 0.2, 1.0), -1, 1); vmax = minf(vmax, maxf(sqrt(maxf(11.0 * (dc - 1.5), 0.0)), 3.5))
		if back > 0.0:
			back -= dt; car.thr = -0.85; car.brk = 0.0; car.st = -want; car.hb = false; return
		car.st = want; car.hb = false
		if sp > vmax + 1.0: car.thr = 0.0; car.brk = clampf((sp - vmax) * 0.16, 0.15, 1.0)
		else: car.thr = clampf((vmax - sp) * 0.3, 0.0, 1.0); car.brk = 0.0
		if stop: car.thr = 0.0; car.brk = 1.0; car.st = want
		stuck = stuck + dt if absf(sp) < 0.7 and car.thr > 0.25 else 0.0
		if stuck > 1.1: stuck = 0.0; back = 1.3
		still = still + dt if stop and absf(sp) < 1.0 else 0.0
		if still > 0.35: _out(false); return
		_lean_out(car, P, tv, l, dt)
	var plan_t := 9.0; var plan_to := Vector3.ZERO
	func _along(car: Vehicle, P: Player, tv: Vector3, l: float, vmax: float, dt: float) -> void:
		R.skip_ = P.car; R.top = 17.0 if law.searching else vmax; R.bold = true; R.k = (0.9 + 0.04 * law.level) * (1.0 if l < 90.0 else 1.12); var o := R.wheel(car, dt); car.thr = o[0]; car.brk = o[1]; car.st = o[2]; car.hb = o[3]; back = 0.0; stuck = 0.0; still = 0.0
		if R.jam > 5.0 and not Game.traffic.seen(car.global_position) or R.jam > 12.0: R.put(car)
		_lean_out(car, P, tv, l, dt)
	func _begin_about(car: Vehicle, d: Vector3) -> void:
		about = 1.0; ab_t = 0.0; ab_dir = d; ab_rest = 6.0; var o := car.global_position + Vector3(0, 0.8, 0); var x := car.global_basis.x; var a := Game.ray(o, o + x * 9.0, 1); var b := Game.ray(o, o - x * 9.0, 1); ab_side = 1.0 if a.is_empty() or b.size() and o.distance_to(a.position) >= o.distance_to(b.position) else -1.0
	## Turning round in the street: a handbrake spin; out of sight the car simply faces the other way
	func _about(car: Vehicle, dt: float) -> bool:
		var ang := car.global_basis.z.signed_angle_to(ab_dir, Vector3.UP); ab_t += dt
		if absf(ang) < 0.45 or ab_t > 3.0: about = 0.0; car.hb = false; R.track(car.global_position); return false
		if ab_t < 0.1 and not Game.traffic.seen(car.global_position) and _room(car, R.at(R.s + 5.0)): about = 0.0; R.put(car); return true
		car.hb = true; car.thr = 0.5; car.brk = 0.0; car.st = ab_side; var w := car.angular_velocity; w.y = move_toward(w.y, ab_side * clampf(absf(ang) * 2.2, 1.0, 2.8), dt * 10.0); car.angular_velocity = w
		var v_ := car.linear_velocity; car.linear_velocity = Vector3(move_toward(v_.x, ab_dir.x * 3.0, dt * 7.0), v_.y, move_toward(v_.z, ab_dir.z * 3.0, dt * 7.0)); return true
	func _room(car: Vehicle, at: Vector3) -> bool:
		for o: Vehicle in Vehicle.live: if o != car and o.global_position.distance_squared_to(at) < 30.0: return false
		return true
	## The passenger shoots from level three
	func _lean_out(car: Vehicle, P: Player, tv: Vector3, l: float, dt: float) -> void:
		shoot -= dt
		if law.level >= 3 and shoot <= 0.0 and not law.searching and l < 34.0 and crew > 1:
			shoot = randf_range(0.28, 0.6) if randf() < 0.72 else randf_range(1.2, 2.2); var from := car.global_transform * (car.seat(1) + Vector3(-0.55, 0.45, 0.35)); var aim := P.global_position + Vector3(0, 0.9 if P.seated() else 1.2, 0) + tv * 0.05
			if Game.ray(from, aim, 1).is_empty(): Game.arms.fire(car, "pistol", from, (aim - from).normalized(), 0.035 + 0.0012 * l)
	## Crew on the street
	func _out(hurt: bool) -> void:
		var P: Player = Game.player; var n := crew
		for i in n:
			var c: Ped = law.officer(v.door_spot(i), law.level); c.yaw = v.global_rotation.y; c.want = c.yaw; c.foe = P; c.state = Ped.CHASE; law._arms_for(c, i); c.cover = v.global_position
			if hurt: c.damage(20.0, c.chest(), Vector3.ZERO)
			if i == 0: c.say("freeze" if law is Law else "angry", true)
			if not v.dead: v.set_door(i, 0.9)
		crew = 0; var r := rc; rc = null; r.chase = null; r.keep = false; Game.traffic.abandon(r); if not v.dead: v.siren = law is Law; v.engine = true
		law.units.erase(self)
# ------------------------------------------------------------------ consequences
func _detain(P: Player) -> void:
	hold = 0.0; busy = true
	if P.seated(): P.leave_car(true)
	P.state = Player.SCENE; P.aiming = false; P.velocity = Vector3.ZERO; P.down = false
	if P.ragd: P.revive(P.global_position, P.yaw); P.state = Player.SCENE
	P.select("fist"); P.rig.play("handsup", 0.2)
	for c in cops: if not c.busy(): c.foe = null; c.state = Ped.STAND; if c.gun: c.arm("")
	detained.emit(); await _curtain("DETAINED", "Port Maren Police", 2.6)
	var a: Dictionary = Game.nav.poi("police", P.global_position); if Game.econ: Game.econ.booked(P)
	await _wake_up(P, a)
func _knocked_out() -> void:
	busy = true; await _curtain("KNOCKED OUT", "", 3.4)
	var P: Player = Game.player; var a: Dictionary = Game.nav.poi("hospital", P.global_position); if Game.econ: Game.econ.treated(P)
	await _wake_up(P, a)
func _curtain(a: String, b: String, t: float) -> void:
	if Game.story: Game.story.player_out(a)
	if Game.hud: Game.hud.big(a, b, t + 1.0); Game.hud.fade(1.0, 1.1, t)
	await get_tree().create_timer(t + 1.2).timeout
func _wake_up(P: Player, a: Dictionary) -> void:
	heat = 0.0; reports.clear(); searching = false; hidden = 0.0; _level()
	for u in units.duplicate(): u.drop(true)
	for c in cops.duplicate(): if c.keep: cops.erase(c); Game.crowd.remove(c)
	P.revive(a.pos, a.yaw); P.state = Player.SCENE; await Game.main.place(a.pos, a.yaw); await get_tree().create_timer(0.4).timeout; P.state = Player.FOOT; busy = false
	if Game.hud: Game.hud.fade(0.0, 0.8)
	if Game.econ: Game.econ.bill()
# ------------------------------------------------------------------ fighting on foot
func _walk_off(c: Ped) -> void:
	if c.gun and c.team == "police": c.arm("")
	c.duck = 0.0; var i: int = Game.nav.near_walk(c.global_position); if i >= 0: c.start_walk(i)
	else: c.state = Ped.STAND
static func mid(f: Object) -> Vector3:
	if f is Player: return f.car.global_transform * (f.car.seat(0) + Vector3(0, 0.35, 0)) if f.seated() and f.car else f.global_position + Vector3(0, 1.15 if not f.crouch else 0.75, 0)
	return f.chest() if f is Ped else (f as Node3D).global_position + Vector3(0, 1, 0)
static func out(f: Object) -> bool: return f == null or not is_instance_valid(f) or (f is Player and f.state == Player.DEADS) or (f is Ped and (f.state == Ped.DEAD or f.state == Ped.SURRENDER))
func fighter(p: Ped, dt: float) -> void:
	p.los_t -= dt; p.move_t -= dt
	if p.state == Ped.FOLLOW and out(p.foe): _follow(p, dt); return
	if out(p.foe): _done(p); return
	var f = p.foe; var fp: Vector3 = f.global_position; var d := fp - p.global_position; d.y = 0; var l := d.length(); var v: Vehicle = f.car if f is Player and f.seated() else null
	if p.team == "police" and f == Game.player and level == 0: p.foe = null; _walk_off(p); return
	if p.team == "police" and f == Game.player and searching: _hunt(p, dt); return
	if p.los_t <= 0.0:
		p.los_t = 0.28 + randf() * 0.1; var skip: Array[RID] = [p.body.get_rid()]
		if v: skip.append(v.get_rid())
		var h := Game.ray(p.chest() + Vector3(0, 0.3, 0), mid(f), 1 | 2 | 8, skip); p.los = h.is_empty() or Game.rooms != null and h.collider is StaticBody3D and Game.rooms.sees(p.chest() + Vector3(0, 0.3, 0), mid(f)); p.seen_t = p.age if p.los else p.seen_t
	if p.gun != "" and Game.arms.INFO[p.gun].kind != "melee": _gunner(p, f, d, l, v, dt)
	else: _brawler(p, f, d, l, v, dt)
func _done(p: Ped) -> void:
	p.foe = null; p.duck = 0.0
	if p.room >= 0 and p.team == "civ" and Game.rooms: Game.rooms.recovered(p); return
	if p.rig.mod: p.rig.mod.stop(0.3)
	if p.team == "civ":
		var i: int = Game.nav.near_walk(p.global_position); if i >= 0: p.act = ""; p.start_walk(i)
		else: p.state = Ped.STAND
	elif p.team == "police" and level == 0: _walk_off(p)
	else:
		p.state = Ped.STAND; p.vel = Vector3.ZERO; var best: Object = null; var bd := 40.0       # next one, if there is a side to be on
		for q: Ped in Game.crowd.peds:
			if q.state != Ped.DEAD and enemies(p, q): var e := q.global_position.distance_to(p.global_position); if e < bd: bd = e; best = q
		if best == null and p.tag == "hostile" and not out(Game.player) and Game.player.global_position.distance_to(p.global_position) < 45.0: best = Game.player
		if best: p.foe = best; p.state = Ped.CHASE
static func enemies(a: Ped, b: Ped) -> bool: return a != b and a.team != b.team and a.team != "civ" and b.team != "civ" and not (a.team == "ally" and b.team == "police" and Game.law.level == 0) and not (a.team == "police" and b.team == "ally" and Game.law.level == 0)
func _hunt(p: Ped, dt: float) -> void:
	if p.move_t <= 0.0 or p.spot == Vector3.INF or p.global_position.distance_to(p.spot) < 1.5: var a := randf() * TAU; p.move_t = randf_range(4, 8); p.spot = last_pos + Vector3(cos(a), 0, sin(a)) * randf_range(2, 16)
	if p.rig.mod and p.rig.mod.w > 0.1: p.rig.mod.stop(0.4)
	p.duck = 0.0; p.state = Ped.CHASE; p._steer(p.spot, 2.6, dt)
static func fp_y(f: Object) -> float: return (f as Node3D).global_position.y
func _brawler(p: Ped, f: Object, d: Vector3, l: float, v: Vehicle, dt: float) -> void:
	var cop: bool = p.team == "police"
	if cop and f == Game.player:
		if level >= 2 or Game.player.scary() or p.hp < p.hp0 * 0.7: _arms_for(p, p.look.seed); if p.gun: return
		if l < 9.0 and p.hushed() > 6.0: p.say("freeze")
	if v:                                              # reach the door
		var s := v.door_spot(0); var e := p.global_position.distance_to(s); p.state = Ped.CHASE
		if p.team == "civ" and p.hushed() > 4.5: p.say("robbed", true)
		if v.speed > 6.0 and l > 30.0 and not cop: _done(p); return
		p._steer(s, 4.6 if e > 1.0 else 1.0, dt); return
	if l > 45.0 and not cop: _done(p); return
	var dy := absf(fp_y(f) - p.global_position.y); var low := Brawl.lying(f as Node3D); p.circle -= dt
	if low: d = Brawl.spot(f as Node3D, p.global_position) - p.global_position; d.y = 0.0; l = d.length()
	var near := (1.12 if p.gun == "" else 1.45) if p.circle <= 0.0 else 2.4                     # those whose turn it isn't keep a few steps away
	if low: near = 0.75
	if l > near + 0.35: p.state = Ped.CHASE; p._steer(p.global_position + d, clampf(1.2 + (l - near) * 2.4, 1.4, 4.7 if not cop else 5.1), dt)
	else:
		var go := Vector3.ZERO; p.state = Ped.FIGHT; p.want = atan2(d.x, d.z)
		if l < near - 0.35: go = d.normalized() * -0.95
		elif p.circle > 0.0: go = Vector3(d.z, 0, -d.x).normalized() * (0.75 if p.look.seed % 2 else -0.75)
		if p.core: p.wish = go
		else: p.vel = p.vel.lerp(go, 1.0 - exp(-8.0 * dt))
	if cop and f == Game.player and level <= 3 and not Game.player.scary(): return                        # they want to arrest, not to brawl
	if p.cd > 0.0 or p.hurt_t > 0.0 or l > near + 0.55 or dy > 1.3 or f is Ped and f.state == Ped.DEAD: return
	if f == Game.player:                                # never more than two at once
		var n := 0
		for q: Ped in Game.crowd.peds: if q != p and q.foe == f and q.striking: n += 1
		if n >= (2 if p.skill > 1.1 else 1): p.cd = 0.3; p.circle = randf_range(0.7, 1.7); return
	var c := ""
	if low: c = "chop" if p.gun else ["punt", "stomp"][randi() % 2]; p.cd = randf_range(1.2, 2.0)
	elif p.gun: c = "swing" if p.gun == "bat" else "club"; p.cd = randf_range(1.5, 2.6) / clampf(p.skill, 0.6, 1.6)
	else:
		if p.run_.is_empty(): p.run_ = Brawl.RUNS[randi() % Brawl.RUNS.size()].slice(0, 1 + randi() % 3)
		c = p.run_.pop_front(); p.cd = 0.1 if p.run_.size() else randf_range(1.0, 2.1) / clampf(p.skill, 0.6, 1.6)
		if p.run_.is_empty() and randf() < 0.4: p.circle = randf_range(1.0, 2.0)
	if randf() < 0.25: p.say("angry")
	p.strike(c, f)
func _gunner(p: Ped, f: Object, d: Vector3, l: float, v: Vehicle, dt: float) -> void:
	var I: Dictionary = Game.arms.INFO[p.gun]; var best: float = {"shotgun": 6.5, "smg": 9.0, "rifle": 15.0, "marksman": 28.0}.get(p.gun, 11.0); var m := p.rig.upper()
	if p.reload_t > 0.0:
		p.reload_t -= dt; if not p.core: p.vel *= 0.9
		if p.reload_t <= 0.0: p.ammo = int(I.mag); m.stop(0.15)
		return
	var moving := false
	if p.post != Vector3.INF: p.spot = p.post; p.move_t = 1.0                       # told to hold a place
	if p.spot != Vector3.INF:
		var e := p.global_position.distance_to(p.spot)
		if e > 0.7 and p.move_t > -4.0: moving = true
	if p.move_t <= 0.0 and not moving or l > best * 2.4 or (not p.los and p.age - p.seen_t > 2.2 and p.move_t < 2.0):
		if p.post == Vector3.INF and (p.spot == Vector3.INF or p.move_t <= 0.0): p.spot = _spot(p, f, best); p.move_t = randf_range(3.0, 6.5); moving = true
	var close: bool = p.los and l < best * 1.9
	if moving and not (close and p.burst > 0):
		p.state = Ped.CHASE; p.duck = 0.0; p.aim_acc = 0.0; p._steer(p.spot, 4.3 if l > best * 1.6 or p.hp < p.hp0 * 0.5 else 3.0, dt)
		if m.want > 0.0 and not m.clip.begins_with("hit"): m.play("carry", 0.25) if I.get("two", false) else m.stop(0.25)
		return
	p.state = Ped.SHOOT; if not p.core: p.vel = p.vel.lerp(Vector3.ZERO, 1.0 - exp(-12.0 * dt))
	p.want = atan2(d.x, d.z); var a := mid(f); var e := p.chest() + Vector3(0, 0.25, 0); var pitch := atan2(a.y - e.y, maxf(l, 0.5))
	if p.duck > 0.0 and p.cd > 0.45: p.aim_acc = 0.0; if m.want > 0.0: m.stop(0.2); return                                       # behind cover between bursts
	if not p.los:
		p.aim_acc = 0.0
		if p.move_t > 1.0 and p.duck <= 0.0: p.move_t = 0.0
		return
	m.pose(Arms.pose_of(p.gun), clampf(pitch / 0.96, -1, 1), 0.16); p.aim_acc += dt
	if p.team == "police" and level <= 2 and f == Game.player and not Game.player.scary() and v == null and l < 14.0 and Game.player.since_hurt > 3.0 and heat < 2.2:      # held at gunpoint
		if p.hushed() > 5.0: p.say("freeze")
		if l > 1.5: p.spot = p.global_position + d.normalized() * maxf(l - 1.2, 0.2); p.move_t = 1.5; p._steer(p.spot, 2.2, dt)
		return
	if p.cd <= 0.0 and p.aim_acc > 0.45 and p.hurt_t <= 0.0:
		if p.burst <= 0: p.burst = {"smg": randi_range(4, 8), "rifle": randi_range(3, 6), "shotgun": 1, "marksman": 1, "revolver": randi_range(1, 2)}.get(p.gun, randi_range(2, 4))
		var mz: Vector3 = Game.arms.muzzle(p.gun_node); var vel: Vector3 = f.vel() if f is Player else f.vel; var off := (0.024 + 0.0011 * l) * (1.75 - clampf(p.skill, 0.4, 1.4)) * (1.0 + minf(vel.length(), 14.0) * 0.10) * (1.5 if p.aim_acc < 1.0 else 1.0); var o := p.chest() + Vector3(0, 0.25, 0); var near := l < 4.0; Game.arms.fire(p, p.gun, mz, (a + vel * l / 240.0 - (o if near else mz)).normalized(), float(I.spread) + off, o if near else Vector3.INF); m.kick = float(I.recoil); m.kick_up = 0.7 * float(I.recoil); p.ammo -= 1; p.burst -= 1; p.cd = float(I.rate) * randf_range(1.05, 1.5)
		if p.burst <= 0: p.cd = randf_range(0.8, 1.9) / clampf(p.skill, 0.6, 1.5)
		if p.ammo <= 0: var c := "rreload" if I.get("two", false) else "reload"; p.reload_t = Rig.length(c) * 1.1; m.play(c, 0.12, false, 0.9, true); p.burst = 0; Game.audio.reload(p.gun, p.chest())
## A place to shoot from: near the wanted distance, preferably behind something low
func _spot(p: Ped, f: Object, best: float) -> Vector3:
	var o: Vector3 = f.global_position; var w := p.global_position; var out_ := w; var bs := -1e9; p.duck = 0.0; var ang := atan2(w.x - o.x, w.z - o.z)
	for i in 9:
		var a := ang + (i - 4) * 0.30 + randf_range(-0.1, 0.1); var r := best * randf_range(0.75, 1.25); var q := o + Vector3(sin(a), 0, cos(a)) * r; var h := Game.ray(q + Vector3(0, 3.0, 0), q - Vector3(0, 5.0, 0), 1)
		if h.is_empty() or h.normal.y < 0.7 or absf(h.position.y - w.y) > 3.5: continue
		q = h.position; var t := mid(f); var clear_ := Game.ray(q + Vector3(0, 1.45, 0), t, 1 | 8).is_empty(); var low := Game.ray(q + Vector3(0, 0.65, 0), q + Vector3(0, 0.65, 0) + (t - q).normalized() * 1.6, 1 | 2 | 8); var s := -q.distance_to(w) * 0.35 + (8.0 if clear_ else -10.0) + (7.0 if low.size() and clear_ else 0.0) - absf(q.distance_to(o) - best) * 0.4
		if Game.ray(w + Vector3(0, 0.8, 0), q + Vector3(0, 0.8, 0), 1 | 2).size(): s -= 4.0
		for c in Game.crowd.peds: if c != p and c.team == p.team and c.global_position.distance_to(q) < 1.6: s -= 6.0
		if s > bs: bs = s; out_ = q; p.duck = 1.0 if low.size() and clear_ else 0.0
	return out_
## Friends stay close, ride along and pick fights with whoever picks one with you
func _follow(p: Ped, dt: float) -> void:
	var P: Player = Game.player; var d := P.global_position - p.global_position; var l := d.length()
	if p.los_t <= 0.0:
		p.los_t = 0.4
		if p.gun:
			for q: Ped in Game.crowd.peds:
				if q.state != Ped.DEAD and q.foe != null and enemies(p, q) and q.global_position.distance_to(p.global_position) < 32.0: p.foe = q; return
	if P.seated() and P.car:
		var v := P.car
		if v.speed < 3.0:
			for i in range(1, int(v.M.seats)):
				if v.riders.has(i): continue
				var s := v.door_spot(i); if p.global_position.distance_to(s) < 1.1: Game.crowd.ride(p, v, i)
				else: p._steer(s, 4.4, dt)
				return
	elif l > 60.0 and not Game.crowd._seen(p.global_position): p.global_position = P.global_position - Vector3(sin(P.yaw), 0, cos(P.yaw)) * 4.0; p.ground = p.global_position.y
	if l > 3.4: p._steer(P.global_position - d.normalized() * 2.2, clampf(1.2 + (l - 3.0) * 0.9, 1.3, 5.2), dt)
	elif not p.core: p.vel = p.vel.lerp(Vector3.ZERO, 1.0 - exp(-8.0 * dt))
