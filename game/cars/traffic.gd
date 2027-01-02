class_name Traffic extends Node3D
## Fills the streets around the player: moving cars, parked cars, drivers behind the wheel.
var world: CityWorld; var nav: Nav; var cars: Array[RoadCar] = []; var on := {}; var claims := {}; var pool: Array[Vehicle] = []; var time := 0.0; var clock := 0.0; var pace := 1.0; var target := 26; var density := 1.0; var center := Vector3.ZERO; var center_v := Vector3.ZERO; var hazards: Array = []; var _t := 0.0; var _pt := 0.0; var rig_pool: Array[Rig] = []; var enabled := true
var spots := {}; var taken := {}; var parked := {}; var mm := {}; var mm_at := Vector3.INF; var fk := PackedStringArray(); var fp := PackedVector3Array(); var fb: Array[PackedFloat32Array] = []; var fyaw := INF; var feye := Vector3.ZERO; var P: Array; var seed_ := 7
const MIX := {"downtown": {corvane = 5, taxi = 5, vantro = 2, serrano = 0.6, highmoor = 3, courier = 1.5, bus = 0.8, brawler = 0.8, pipkin = 2, kestrel = 0.8, police = 0.7}, "midtown": {corvane = 6, taxi = 3, pipkin = 4, highmoor = 3, haulette = 1.5, courier = 1.5, bus = 0.8, vantro = 1, brawler = 1, drover = 1, kestrel = 0.8, police = 0.5}, "oldquay": {pipkin = 6, corvane = 4, haulette = 2, taxi = 2, drover = 1, kestrel = 1.2, courier = 1, police = 0.3}, "beach": {vantro = 3, brawler = 2.5, pipkin = 4, corvane = 3, serrano = 0.8, kestrel = 1.6, taxi = 1.5, highmoor = 2, police = 0.4}, "northside": {corvane = 5, brawler = 2, drover = 2.5, pipkin = 3, haulette = 2, highmoor = 1.5, police = 0.6}, "industrial": {haulette = 5, drover = 4, hauler = 3, pell = 1.5, corvane = 2, courier = 1.5}, "port": {pell = 5, haulette = 3, drover = 3, hauler = 2, corvane = 1.5}, "suburb": {highmoor = 5, corvane = 5, pipkin = 4, drover = 2, vantro = 0.8, courier = 1, kestrel = 0.5}, "": {drover = 5, highmoor = 3, corvane = 3, hauler = 1.5, haulette = 1.5, brawler = 1}}
const FIXED := {"tow": "towline", "sedan": "corvane", "police": "police", "ambulance": "ambulance", "van": "haulette", "truck": "hauler", "pickup": "drover"}
func setup(w: CityWorld, n: Nav) -> void:
	world = w; nav = n; Vehicle.world = w; P = nav.g.places.park
	for i in P.size(): spots.get_or_add(Vector2i(floori(P[i][0] / 48.0), floori(P[i][2] / 48.0)), PackedInt32Array()).append(i)
static func district(p: Vector3) -> String: return Nav.district(p)
static func choose(mix: Dictionary, r: float) -> String:
	var t := 0.0
	for k in mix: t += mix[k]
	r *= t
	for k in mix:
		r -= mix[k]
		if r <= 0.0: return k
	return mix.keys()[0]
## Bodies and figures made behind the loading screen, so that none has to be built while somebody plays
func prewarm(n: int) -> void:
	for k: String in Vehicle.LABEL: if ResourceLoader.exists("res://art/cars/%s.res" % k): Vehicle.hull_of(k)
	var L: Array[Vehicle] = []; for i in n: L.append(take("corvane", Transform3D(Basis(), Vector3(0, -500, 0)), Vehicle.ROAD))
	for v in L: give(v)
	for i in 9: rig_pool.append(Rig.new(Looks.random(i % 6 * 7919 + 3, "midtown")))
func take(n: String, xf: Transform3D, m := Vehicle.PHYS, col = null) -> Vehicle:
	var v: Vehicle = pool.pop_back() if pool.size() else null
	if v == null: v = Vehicle.new(); add_child(v); v.crashed.connect(_crash)
	return v.setup(n, xf, m, col)
func give(v: Vehicle) -> void:
	if v.brain is RoadCar: var c: RoadCar = v.brain; c.free_road(); _unseat(c); cars.erase(c)
	if slumped.has(v):
		if slumped[v][0]: _rig_back(slumped[v][0])
		slumped.erase(v)
	v.brain = null; v.driver = null
	for r in v.riders.values(): if is_instance_valid(r) and r.has_method("left_behind"): r.left_behind()
	v.riders.clear(); v.set_mode_(Vehicle.OFF); if not pool.has(v): pool.append(v)
func _process(_dt: float) -> void: if fk.size(): _draw_parked()
## Cars with a siren that are on their way somewhere; everybody else makes room
var sirens: Array[Vehicle] = []; var sir_t := 0.0
func _physics_process(dt: float) -> void:
	sir_t -= dt
	if sir_t <= 0.0:
		sir_t = 0.2; sirens.clear()
		for v in Vehicle.live: if v.siren and not v.dead and absf(v.speed) > 2.5: sirens.append(v)
	if world == null or not enabled: return
	time += dt; clock = world.sky.clock if world.sky else time; _t -= dt; _pt -= dt
	var phys: Array[Vehicle] = []
	for v in Vehicle.live: if v.mode == Vehicle.PHYS and not v.sleeping and v.linear_velocity.length_squared() > 1.0: phys.append(v)
	for i in range(cars.size() - 1, -1, -1):
		var c := cars[i]; c.think_t -= dt
		if c.v.mode == Vehicle.ROAD:
			if c.think_t <= 0.0: c.think(0.125 - c.think_t); c.think_t = 0.125
			for v in phys: if v != c.v and _will_touch(v, c): c.wake(); break
			if c.v.mode == Vehicle.ROAD: c.road_step(dt)
		elif c.v.mode == Vehicle.PHYS and c.think_t <= 0.0 and c.chase == null: c.think(0.125 - c.think_t); c.think_t = 0.125
		var d := c.v.global_position.distance_to(center); if not c.keep and (d > 180.0 + center_v.length() * 1.2 or (d > 95.0 and (c.wait > 10.0 or c.v.dead) and not seen(c.v.global_position))): give(c.v)
	if _t <= 0.0 and Meter.turn(_t): _t = 0.2; _fill(); _riders()
	if _pt <= 0.0 and Meter.turn(_pt): _pt = 0.33; _park(); _tidy()
## Cars the player drove and left behind: the last three stay where they are, older ones go once nobody is near
func _tidy() -> void:
	var L: Array[Vehicle] = []
	for v in Vehicle.live:
		if v.owner_tag == "player" and v.driver == null and v.brain == null and v.mode != Vehicle.OFF: L.append(v)
	if L.size() < 2: return
	L.sort_custom(func(a: Vehicle, b: Vehicle) -> bool: return int(a.get_meta("left", 0)) > int(b.get_meta("left", 0)))
	for i in L.size():
		var v := L[i]; var d := v.global_position.distance_to(center)
		if d < (260.0 if i > 2 else 900.0) and not (v.dead and d > 110.0 and not seen(v.global_position)): continue
		if Game.econ and not Game.econ.cargo_of(v).is_empty(): continue
		v.owner_tag = ""; give(v); return
func _will_touch(v: Vehicle, c: RoadCar) -> bool:
	var rel := v.global_position - c.v.global_position
	if rel.length_squared() > 220.0: return false
	var vel := v.linear_velocity - c.dir * c.spd
	if vel.length_squared() < 0.6: return false
	var x := Vector3.UP.cross(c.dir); var h := c.v.half(); var o := v.half(); var f := v.global_basis.z; var ex := absf(f.dot(x)) * o.y + absf(f.dot(c.dir)) * o.x; var ez := absf(f.dot(c.dir)) * o.y + absf(f.dot(x)) * o.x
	for t in [0.0, 0.07, 0.14]: var q: Vector3 = rel + vel * t; if absf(q.dot(x)) < h.x + ex + 0.12 and absf(q.dot(c.dir) - c.v.mid_z()) < h.y + ez + 0.15: return true
	return false
func near_phys(c: RoadCar) -> bool:
	for v in Vehicle.live: if v != c.v and v.mode == Vehicle.PHYS and not v.sleeping and v.global_position.distance_squared_to(c.v.global_position) < 42.0: return true
	return false
## Nearest thing in the way: x gap, y its speed along our direction, z 1 if a person or stray vehicle
func ahead(c: RoadCar) -> Vector3:
	var o := c.v.global_position + c.dir * (c.v.half().y + c.v.mid_z()); var fw := c.dir; var x := Vector3.UP.cross(fw); var reach := 9.0 + c.spd * 2.3; var b := Vector3(1e9, 0, 0); var W := c.v.half().x
	if c.turn >= 0 or c.cum[c.cum.size() - 1] - c.s < 6.0: var a := c.at(c.s + 5.0) - c.at(c.s); a.y = 0; fw = (fw + a.normalized()).normalized(); x = Vector3.UP.cross(fw)
	for h in hazards:
		var d: Vector3 = h[0] - o; var z := d.dot(fw)
		if z < -0.5 or z > reach or absf(d.y) > 3.0: continue
		if absf(d.dot(x)) < W + float(h[2]) + 0.25 and z - float(h[2]) < b.x: b = Vector3(maxf(z - float(h[2]), 0.1), maxf((h[1] as Vector3).dot(fw), 0.0), 1.0)
	for v in Vehicle.live:
		if v == c.v or v.mode != Vehicle.PHYS: continue
		var d := v.global_position + v.global_basis.z * v.mid_z() - o; var z := d.dot(fw); var e := v.half(); var f := v.global_basis.z; var ez := absf(f.dot(fw)) * e.y + absf(f.dot(x)) * e.x; var ex := absf(f.dot(x)) * e.y + absf(f.dot(fw)) * e.x
		if z + ez < 0.0 or z - ez > reach or absf(d.y) > 3.0: continue
		if absf(d.dot(x)) < W + ex + 0.15 and z - ez < b.x: b = Vector3(maxf(z - ez, 0.1), maxf(v.linear_velocity.dot(fw), 0.0), 1.0)
	return b
func seen(p: Vector3) -> bool: var c := get_viewport().get_camera_3d(); return c != null and c.is_position_in_frustum(p) and c.global_position.distance_to(p) < 150.0
func _fill() -> void:
	var h: float = world.sky.hour if world.sky else 12.0; var tod := 1.0 if h > 7.0 and h < 20.0 else (0.92 if h >= 20.0 and h < 23.0 else (0.7 if h >= 23.0 or h < 1.0 else 0.4))
	if (h > 18.0 or h < 2.0) and Nav.district(center) == "casino": tod = 1.15
	var n := int(target * density * tod); var have := 0
	for c in cars: if not c.keep: have += 1
	if have >= n: return
	var R := clampf(138.0 + center_v.length() * 2.0, 138.0, 195.0); var ls := nav.lanes_in(center + center_v * 2.0, R); if ls.is_empty(): return
	var look: Vector3 = -Game.cam.global_basis.z if Game.cam else Vector3.ZERO; look.y = 0.0; look = look.normalized()
	for t in 4:
		var l := -1; var s := 0.0; var p := Vector3.ZERO; var best := 1e9
		for k in 4:                    # rather one that is going to come by, along the street the player looks down, than one that turns off somewhere behind the houses
			var l_ := ls[randi() % ls.size()]; if nav.len_[l_] < 14.0 or nav.exits(l_).is_empty(): continue
			var P := nav.lane_path(l_); var C := Nav.cumulate(P); var s_ := randf_range(4.0, nav.len_[l_] - 5.0); var p_ := RoadCar._on(P, C, s_); var d := p_.distance_to(center)
			if d < 58.0 or d > R + 20.0 or (d < minf(R - 14.0, 150.0) and seen(p_) and time > 2.0): continue
			var go := RoadCar._on(P, C, minf(s_ + 3.0, nav.len_[l_] - 0.5)) - p_; go.y = 0.0; go = go.normalized(); var to := center - p_; to.y = 0.0
			var by := absf(to.cross(go).y); var sc := randf(); if to.dot(go) > 0.0 and by < 26.0: sc -= 0.55
			if look.dot(-to) > 0.93 * d: sc -= 0.30
			if sc < best: best = sc; l = l_; s = s_; p = p_
		if l < 0: continue
		var ok := true
		for c: RoadCar in on.get(l, []): if absf(c.s - s) < 15.0: ok = false
		for v in Vehicle.live: if v.global_position.distance_squared_to(p) < 110.0: ok = false
		if not ok: continue
		var k := choose(MIX.get(district(p), MIX[""]), randf()); if k == "police" and Game.law and not Game.law.patrols(): k = "corvane"
		spawn(k, l, s); if cars.size() >= n: return
func spawn(k: String, l: int, s: float, col = null) -> RoadCar:
	var v := take(k, Transform3D(), Vehicle.ROAD, col); var c := RoadCar.new(self, v, l, s); c.spd = nav.speed(l) * 0.7; c.look = Looks.random(randi(), district(v.global_position)) if k != "police" else Looks.police(randi()); cars.append(c); return c
## People behind the wheel, only where you can see through the glass
func _riders() -> void:
	for c in cars:
		var near := c.v.cam_d < 30.0 and c.v.driver == null and not c.v.dead
		if c.rider == null and c.look.size() and c.v.cam_d < 80.0 and c.v.driver == null and not PeopleLib.ready_(c.look.parts): continue
		if near and c.rider == null and c.look.size():
			var r: Rig = rig_pool.pop_back() if rig_pool.size() else null
			if r == null and rig_pool.size() < 9: r = Rig.new(c.look)
			else: r.dress(c.look)
			c.rider = r; c.v.vis.add_child(r); r.position = c.v.seat(0) - Vector3(0, 0.0, 0); r.play("bike" if c.v.kind == "bike" else "drive", 0.0); r.advance(0.01); r.visible = true
		elif c.rider and (c.v.cam_d > 36.0 or c.v.driver): _unseat(c)
func _unseat(c: RoadCar) -> void: if c.rider: c.rider.get_parent().remove_child(c.rider); rig_pool.append(c.rider); c.rider = null
## Turns a car's mind off and leaves the vehicle where it is
func abandon(c: RoadCar) -> void:
	c.free_road(); _unseat(c); cars.erase(c); c.v.brain = null; c.v.engine = c.v.engine and not c.v.dead; c.v.thr = 0; c.v.brk = 0; c.v.hb = true; c.v.blink = 0; if c.v.mode == Vehicle.ROAD: c.v.set_mode_(Vehicle.PHYS, c.dir * c.spd)
	parked[-c.v.get_instance_id()] = c.v
func _crash(v: Vehicle, dv: float, at: Vector3, other: Object) -> void:
	if v.brain is RoadCar: v.brain.bumped(dv, other is Vehicle and other.driver != null and other.driver == Game.player)
	if Game.player and v.driver == Game.player and Game.player.has_method("car_hit"): Game.player.car_hit(dv, other, at)
## An AI driver was hit by the player: shrug it off, step out angry, or panic
func offended(c: RoadCar, dv: float) -> void: if Game.crowd and Game.crowd.has_method("road_rage"): Game.crowd.road_rage(c, dv)
## A bullet found the person at the wheel. Badly hurt: they slump on the horn and the car rolls out.
func shot_driver(c: RoadCar, dmg: float, by: Object) -> void:
	c.hp -= dmg; c.panic = 12.0; c.wake()
	if c.hp > 0.0: return
	var v := c.v; var r := c.rider; c.rider = null; abandon(c); v.hb = false; v.horn = 5.0; v.st = randf_range(-0.4, 0.4)
	slumped[v] = [r, c.look]
	if r: r.upper().stop(0.05); r.mod.slump = 1.0; r.mod.lean = randf_range(-0.25, 0.25)
	if Game.law and by == Game.player: Game.law.crime("kill", v.global_position)
var slumped := {}
## Somebody opens the door: the body rolls out onto the road
func unslump(v: Vehicle) -> void:
	if not slumped.has(v): return
	var e: Array = slumped[v]; slumped.erase(v)
	if e[0]: _rig_back(e[0])
	var p: Ped = Game.crowd.spawn(e[1], v.door_spot(0)); p.yaw = v.global_rotation.y; p.rotation.y = p.yaw; p.cash = randi_range(10, 90); var b := v.global_transform * Vector3(float(v.M.doors[0][0]) + 0.42 - 0.96, 0.0, v.seat(0).z); p.global_position = b; p.rig.play("jack_v", 0.0); p.rig.position = Vector3(0, 0.44, 0); p.rig.seek(1.2); p.die(v.global_basis.x * 1.6 + Vector3.UP * 0.4)
func _rig_back(r: Rig) -> void:
	if r.mod: r.mod.slump = 0.0; r.mod.lean = 0.0
	if r.get_parent(): r.get_parent().remove_child(r)
	rig_pool.append(r)
func panic(at: Vector3, r: float) -> void: for c in cars: if c.v.global_position.distance_to(at) < r and c.chase == null: c.panic = randf_range(4, 9)
# ------------------------------------------------------------------ parked cars
func spot_kind(i: int) -> String:
	var q: Array = P[i]; var fix := str(q[4]); if fix: return FIXED.get(fix, "corvane")
	var h := hash(i * 7919 + seed_); if h % 100 > 62: return ""
	return choose({"corvane": 5, "pipkin": 4, "highmoor": 3, "drover": 1.6, "haulette": 1, "vantro": 1, "brawler": 1, "kestrel": 0.7, "serrano": 0.25}, float((h / 100) % 1000) / 1000.0)
func spot_xf(i: int) -> Transform3D: var q: Array = P[i]; return Transform3D(Basis(Vector3.UP, q[3]), Vector3(q[0], q[1] + 0.02, q[2]))
func spot_col(i: int) -> Color: return Color(Vehicle.PAINTS[(hash(i * 104729 + seed_) / 7) % Vehicle.PAINTS.size()])
func _park() -> void:
	var near := minf(34.0 + center_v.length() * 1.0, 70.0); var want := {}
	for k in parked.keys():
		var v: Vehicle = parked[k]; if not is_instance_valid(v) or v.mode == Vehicle.OFF: parked.erase(k); continue
		var d := v.global_position.distance_to(center); if v.driver != null or v.brain != null or v.owner_tag != "": continue
		if d > near + 14.0 and (k >= 0 and v.still > 0.8 and v.hp >= v.hp0 and v.global_position.distance_to(spot_xf(k).origin) < 0.5): give(v); parked.erase(k); mm_at = Vector3.INF
		elif d > 150.0 or (d > 85.0 and not seen(v.global_position)):
			if k >= 0: taken[k] = time
			give(v); parked.erase(k)
	var c0 := Vector2i(floori(center.x / 48.0), floori(center.z / 48.0)); var n := 0
	for x in range(c0.x - 2, c0.x + 3):
		for z in range(c0.y - 2, c0.y + 3):
			for i: int in spots.get(Vector2i(x, z), PackedInt32Array()):
				if parked.has(i) or taken.has(i): continue
				var o := Vector3(P[i][0], P[i][1], P[i][2]); if o.distance_to(center) > near or n > 3: continue
				var k := spot_kind(i); if k == "" or not world.has_ground(o): continue
				n += 1; var v := take(k, spot_xf(i), Vehicle.PHYS, null if Vehicle.kind_res(k).meta.has("paint") else spot_col(i)); v.park(); v.locked = hash(i) % 3 == 0; parked[i] = v; mm_at = Vector3.INF
	for k in taken.keys(): if time - taken[k] > 240.0 and spot_xf(k).origin.distance_to(center) > 150.0: taken.erase(k)
	if mm_at.distance_to(center) > 10.0: _far_parked()
	_draw_parked()
func _far_parked() -> void:
	mm_at = center; fk.clear(); fp.clear(); fb.clear(); fyaw = INF; var c0 := Vector2i(floori(center.x / 48.0), floori(center.z / 48.0))
	for x in range(c0.x - 4, c0.x + 5):
		for z in range(c0.y - 4, c0.y + 5):
			for i: int in spots.get(Vector2i(x, z), PackedInt32Array()):
				if parked.has(i) or taken.has(i): continue
				var k := spot_kind(i); if k == "": continue
				var t := spot_xf(i); var d := t.origin.distance_to(center); if d > 175.0: continue
				var c := spot_col(i) if not Vehicle.kind_res(k).meta.has("paint") else Color(Vehicle.kind_res(k).meta.paint); c = c.srgb_to_linear(); var b := t.basis
				fk.append(k); fp.append(t.origin); fb.append(PackedFloat32Array([b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z, c.r, c.g, c.b, 1.0]))
## Shares the gathered cars out among the MultiMeshes: one per kind and detail level, and one more per kind (level 3) that only throws the shadows
func _draw_parked() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var eye := cam.global_position; var f := -cam.global_basis.z; var yaw := atan2(f.x, f.z); var steep := absf(f.y) > 0.8
	if fyaw != INF and absf(angle_difference(yaw, fyaw)) < 0.12 and feye.distance_to(eye) < 3.0: return
	fyaw = yaw; feye = eye; var h := Vector2(f.x, f.z).normalized(); var asp := get_viewport().get_visible_rect().size; var half := atan(tan(deg_to_rad(cam.fov) * 0.5) * asp.x / maxf(asp.y, 1.0)) + 0.30; var lim := cos(minf(half, 3.1)); var n1 := 40.0 * Vehicle.lod_k; var B := {}
	for i in fk.size():
		var q := Vector2(fp[i].x - eye.x, fp[i].z - eye.z); var d := q.length()
		if d > 14.0 and not steep and q.dot(h) < d * lim: continue
		var k := fk[i]; B.get_or_add(k + ("1" if d < n1 else "2"), PackedFloat32Array()).append_array(fb[i])
		if d < 46.0: B.get_or_add(k + "3", PackedFloat32Array()).append_array(fb[i])
	for key in mm: if not B.has(key): mm[key].visible = false
	for key: String in B:
		if not mm.has(key):
			var q := MultiMeshInstance3D.new(); var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_custom_data = true; var K := Vehicle.kind_res(key.left(-1)); m.mesh = K.lods[mini(int(key.right(1)), 2)]; q.multimesh = m; add_child(q); q.set_instance_shader_parameter("i_wheel", Vector4(0, 0, 0, 1)); q.set_instance_shader_parameter("i_tex", Vector4(K.meta.layers[0], K.meta.layers[1], -1, 0)); q.set_instance_shader_parameter("i_paint2", Color(K.meta.get("paint2", "#c9c7c0"))); q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if key.ends_with("3") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.custom_aabb = AABB(Vector3(-1700, -20, -4800), Vector3(6500, 500, 6500)); mm[key] = q
		var m2: MultiMesh = mm[key].multimesh; var a: PackedFloat32Array = B[key]; var n: int = a.size() / 16; var cap := maxi(nearest_po2(n), 4)
		if m2.instance_count < cap or m2.instance_count > cap * 4: m2.instance_count = cap
		a.resize(m2.instance_count * 16); m2.buffer = a; m2.visible_instance_count = n; mm[key].visible = true
