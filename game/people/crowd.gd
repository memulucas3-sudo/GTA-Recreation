class_name Crowd extends Node3D
## People on the pavements: who is out depends on district and hour. Also ragdolls, run-overs, tempers and gossip.
var world: CityWorld; var nav: Nav; var peds: Array[Ped] = []; var pool: Array[Ped] = []; var dolls: Array[Ragdoll] = []; var target := 30; var density := 1.0; var center := Vector3.ZERO; var center_v := Vector3.ZERO; var _t := 0.0; var _h := 0.0; var max_dolls := 4; var enabled := true; var benches := {}; var corpses: Array[Ped] = []
const BUSY := {"downtown": 1.25, "midtown": 1.0, "oldquay": 1.15, "beach": 1.3, "northside": 0.75, "industrial": 0.4, "port": 0.35, "suburb": 0.55, "": 0.12,
	"close": 0.9, "oldcity": 1.1, "villas": 0.5, "casino": 1.35, "wells": 0.7, "ranch": 0.35, "mainst": 0.8, "village": 0.5, "strip": 0.4}
var feel: CharacterBody3D; var mp := PhysicsTestMotionParameters3D.new(); var mr := PhysicsTestMotionResult3D.new()       # one body to feel ahead for everybody
func setup(w: CityWorld, n: Nav) -> void:
	world = w; nav = n; feel = CharacterBody3D.new(); feel.collision_layer = 0; feel.collision_mask = 1 | 2 | 8; var c := CollisionShape3D.new(); var k := CapsuleShape3D.new(); k.radius = 0.26; k.height = 1.3; c.shape = k; c.position.y = 1.04; feel.add_child(c); add_child(feel); feel.position = Vector3(0, -900, 0); mp.margin = 0.02; mp.recovery_as_collision = false
## A passer-by whose clothes lie ready. Five at a time are being sewn on the helper thread; nothing yet = try again in a moment
var stock := {}
func fresh(dist: String, want := "", at := Vector3.INF, but := "") -> Dictionary:
	var L: Array = stock.get_or_add(dist + want, []); var got := {}; var twin := {}
	while L.size() < 5: L.append(Looks.random(randi(), dist, -1, want))
	for lk: Dictionary in L:
		if not PeopleLib.ready_(lk.parts) or got.size() or lk.parts[0] == but: continue
		if at.is_finite() and _faces(lk.parts[0], at): twin = lk                              # that face is standing right there already
		else: got = lk
	if got.is_empty(): got = twin
	if got.size(): L.erase(got); L.append(Looks.random(randi(), dist, -1, want)); if at.is_finite(): unlike(got, at)
	if stock.size() > 6: stock = {dist + want: L}
	return got
func _faces(head: String, at: Vector3) -> bool:
	for p in peds: if p.look.parts[0] == head and p.global_position.distance_squared_to(at) < 260.0: return true
	return false
## Nobody meets himself: the same garment gets another colour if somebody within 36 m wears it in this one
func unlike(lk: Dictionary, at: Vector3) -> Dictionary:
	if not lk.has("top"): return lk
	var used := []
	for p in peds: if p.look.get("top", "") == lk.top and p.global_position.distance_squared_to(at) < 1300.0: used.append(p.look.col[2])
	if lk.col[2] in used: Looks.recolour(lk, used)
	return lk
## The same for people whose looks somebody else decides (police, gang). The first call for a kind orders two outfits, and from then on two always hang ready
var rack := {}; var _rt := 0.0
func ready_look(make: Callable) -> Dictionary:
	var L: Array = rack.get_or_add(make.get_method(), [make, [], Game.time]); L[2] = Game.time
	for lk: Dictionary in L[1]: if PeopleLib.has(lk.parts): L[1].erase(lk); return lk
	var first: Dictionary = make.call(randi())
	if PeopleLib.has(first.parts): return first
	for i in 7: var lk: Dictionary = make.call(randi()); if PeopleLib.has(lk.parts): return lk
	return first
func _racks() -> void:
	if not rack.has("police"): rack.police = [Looks.police, [], Game.time]                  # an officer can be called for at any moment
	for k: String in rack:
		var L: Array = rack[k]; if k != "police" and Game.time - float(L[2]) > 90.0: continue
		while L[1].size() < 2: L[1].append(L[0].call(randi()))
		for lk: Dictionary in L[1]: PeopleLib.ready_(lk.parts)                                  # orders it, or marks it as still wanted
## A troop of bodies made behind the loading screen, so that none has to be built while somebody plays
func prewarm(n: int) -> void:
	for i in n: var p := Ped.new(); add_child(p); p.setup(Looks.random(i % 6 * 7919 + 3, ["midtown", "port", "beach", "downtown", "suburb", "oldquay"][i % 6]), Vector3(0, -400, 0)); p.retire(); pool.append(p)
func get_ped() -> Ped:
	if pool.size(): return pool.pop_back()
	var p := Ped.new(); add_child(p); return p
func spawn(lk: Dictionary, at: Vector3, st := Ped.STAND) -> Ped: var p := get_ped(); p.setup(lk, at, st); peds.append(p); return p
## forget = true: a body that is not to lie there again later
func remove(p: Ped, forget := false) -> void:
	for d in dolls.duplicate():
		if d.ped != p: continue
		if p.state == Ped.DEAD and d.live and not forget: d.bake()
		d.clear_bodies(); d.queue_free(); dolls.erase(d)
	if p.state == Ped.DEAD and not forget and p.visible: _remember(p)
	peds.erase(p); corpses.erase(p); blood.erase(p); p.retire()
	for b in bodies: if b.ped == p: b.ped = null
	if not pool.has(p): pool.append(p)
func _physics_process(dt: float) -> void:
	if world == null: return
	PeopleLib.poll(); _t -= dt; _h -= dt; var hz := []
	for p in peds: if p.state != Ped.DEAD and p.state != Ped.RIDE: hz.append([p.global_position, p.vel, 0.3])
	if Game.player and Game.player.on_foot(): hz.append([Game.player.global_position, Game.player.vel(), 0.35])
	if Game.traffic: Game.traffic.hazards = hz
	_run_over()
	for d in dolls.duplicate(): if not is_instance_valid(d) or (not d.live and d.parts.is_empty()): dolls.erase(d)
	if _t <= 0.0 and enabled and Meter.turn(_t): _t = 0.12; _populate()
	_rt -= dt
	if _rt <= 0.0: _rt = 1.0; _racks()
	_bt -= dt
	if _bt <= 0.0: _bt = 0.35; _bodies()
func _populate() -> void:
	var closed := world.sky != null and (world.sky.hour < 6.8 or world.sky.hour > 23.2)
	for i in range(peds.size() - 1, -1, -1):
		var p := peds[i]
		if p.keep or p.room >= 0: continue
		var d := p.global_position.distance_to(center); var lim := 92.0 + center_v.length()
		if p.stall != "" and p.state == Ped.STAND and closed and not _seen(p.global_position): remove(p); continue
		if d > lim or (d > 55.0 and p.state != Ped.DEAD and not _seen(p.global_position) and d > 70.0) or (d > 46.0 and p.state == Ped.WALK and p.act == "" and randf() < 0.007 and _behind(p.global_position)) or (p.state == Ped.DEAD and d > 80.0 and not _seen(p.global_position)): remove(p)
	var h: float = world.sky.hour if world.sky else 12.0; var tod := 1.0 if h > 8.0 and h < 19.0 else (0.8 if h >= 19.0 and h < 23.5 else 0.28); var dist := Nav.district(center)
	if dist in ["beach", "oldquay", "casino"] and (h >= 19.0 or h < 2.0): tod = 1.0 if dist != "casino" else 1.2
	if world.sky and world.sky.rain > 0.3: tod *= 0.85
	var n := int(target * density * tod * float(BUSY.get(dist, 0.5))); var have := 0
	for p in peds: if not p.keep and p.room < 0 and p.state != Ped.DEAD: have += 1
	if not closed and _sellers(n): return
	if have < n + 9 and _hangers(h): return
	if have >= n: return
	var fast := center_v.length() > 8.0; var first := Game.time <= 3.0; var ids := nav.walks_in(center + center_v * 1.6, 45.0 if fast else 9.0, 82.0)
	if ids.is_empty(): return
	var look: Vector3 = -Game.cam.global_basis.z if Game.cam else Vector3.ZERO; look.y = 0.0; look = look.normalized(); var eye: Vector3 = Game.cam_pos(); var open := h > 7.5 and h < 21.5
	var was := peds.size()
	for t in 6 if first else 3:
		if peds.size() > was and not first: return                      # one arrival at a time
		if not fast and open and Game.rooms and randf() < (0.15 if first else 0.40):
			if _from_door(dist, look): if peds.size() >= n: return
			continue
		var i := -1; var bs := 1e9
		for k in 7:                                    # rather near than far, rather ahead than behind: the street the player looks along is the one that must live
			var j := ids[randi() % ids.size()]; var q := nav.g.walk[j]; var d := q.distance_to(center); var ahead := look.dot((q - center) / maxf(d, 0.1)); var sc := randf() if fast else absf(d - 24.0) * (1.0 if ahead > 0.35 else 1.8) + randf() * 26.0
			if sc >= bs or not first and d < 75.0 and not _hidden(q, eye) or not world.has_ground(q) or _taken(q): continue
			bs = sc; i = j
		if i < 0: continue
		_scene_at(i, nav.g.walk[i], dist, h)
		if peds.size() >= n: return
## Market people: from the morning to the late evening somebody stands behind the stalls near by, always the same face at the same stall.
## Whoever is killed there is missed for three days, then somebody else has taken the stall over (bereft: until when, how many so far)
const POST := Vector3(0.2, 0.0, -0.88)
var stalls := {}; var bereft := {}; var cramped := {}
static func stall_key(t: Transform3D) -> String: return "%d,%d" % [roundi(t.origin.x), roundi(t.origin.z)]
func seller(t: Transform3D) -> Ped:
	var k := stall_key(t); var o = stalls.get(k)
	if o == null or not is_instance_valid(o) or o.stall != k or o.fear > 0.0 or not o.state in [Ped.STAND, Ped.TALK]: return null
	return o if o.global_position.distance_to(t * POST) < 1.2 else null
func _sellers(n: int) -> bool:
	if world.props == null: return false
	var L: Array[Transform3D] = world.props.find("stall", center, 88.0)
	if L.is_empty(): return false
	var c := center; var eye: Vector3 = Game.cam_pos(); L.sort_custom(func(a: Transform3D, b: Transform3D) -> bool: return a.origin.distance_squared_to(c) < b.origin.distance_squared_to(c))
	var most := clampi(int(n * 0.4), 3, 12); var near := {}                      # the nearest stalls are the ones to be served
	for t in L:
		var k := stall_key(t)
		if cramped.has(k) or Past.now() < float(bereft.get(k, [0.0, 0])[0]): continue
		near[k] = t
		if near.size() >= most: break
	var have := 0; var spare: Ped = null; var sd := 0.0                          # who could be done without: the farthest at a stall that is not among them, with nobody looking
	for p in peds:
		if p.stall == "" or p.state == Ped.DEAD: continue
		have += 1; var d := p.global_position.distance_to(c)
		if p.state == Ped.STAND and not near.has(p.stall) and d > sd and not _seen(p.global_position): spare = p; sd = d
	for k: String in near:
		var t: Transform3D = near[k]; var o = stalls.get(k)
		if o != null and is_instance_valid(o) and o.stall == k: continue
		var q := t * POST; var b: Array = bereft.get(k, [0.0, 0])
		if not world.has_ground(q) or (Game.time > 3.0 and not _hidden(q, eye)): continue
		var up := Vector3(0, 1.0, 0)
		if Game.ray(t * Vector3(-0.1, 0, -0.5) + up, t * Vector3(-0.1, 0, -1.2) + up, 1 | 2 | 8).size() or Game.ray(t * Vector3(0.5, 0, -0.5) + up, t * Vector3(0.5, 0, -1.2) + up, 1 | 2 | 8).size(): cramped[k] = true; continue
		var s := absi(hash(k)); var lk := Looks.random(s % 100000 + int(b[1]) * 10007, Nav.district(q), -1, "keeper:" + ["grocer", "grocer", "cafe", "hardware"][s % 4])
		if not PeopleLib.ready_(lk.parts): continue
		if have >= most:
			if spare == null: return false
			remove(spare)
		var p := spawn(lk, q); p.stall = k; p.yaw = atan2(t.basis.z.x, t.basis.z.z); p.want = p.yaw; p.rotation.y = p.yaw; p.talkable = false; p.act = (["idle", "idle_b", "idle_c"] if lk.sex == 1 else ["idle", "idle_f"])[s % 2]; stalls[k] = p; return true
	return false
## Out of the camera's sight: beside or behind it, or a house stands in between. There somebody can turn up without anybody seeing it happen
func _hidden(q: Vector3, eye: Vector3) -> bool:
	if not _seen(q): return true
	var a := Game.ray(eye, q + Vector3(0, 1.75, 0), 1); return a.size() > 0 and Game.ray(eye, q + Vector3(0, 0.9, 0), 1).size() > 0
func _taken(q: Vector3) -> bool:
	for p in peds: if p.global_position.distance_squared_to(q) < 7.0: return true
	return false
## Somebody who has done his shopping steps out of a door of the neighbourhood and walks on
func _from_door(dist: String, look: Vector3) -> bool:
	var e: Array = Game.rooms.exit_near(center, 13.0, 58.0, look); if e.is_empty() or _taken(e[0]) or not world.has_ground(e[0]): return false
	var i := nav.near_walk(e[1]); if i < 0 or nav.g.walk[i].distance_to(e[1]) > 9.0: return false
	var lk := fresh(dist, "", e[0]); if lk.is_empty(): return false
	var p := spawn(lk, e[0]); p.yaw = e[2]; p.want = p.yaw; p.rotation.y = p.yaw; p.off = randf_range(-0.9, 0.9); p.act = "phone" if randf() < 0.12 else ""; p.path = PackedVector3Array([e[1]]); p.pi = 0; p.snug = true; p.gait = randf_range(1.05, 1.3); p.state = Ped.GOTO; p.stuck = 0.0; p.out = e[1]
	p.on_done = func() -> void: p.snug = false; p.start_walk(i)
	return true
## Far behind one's back nobody is missed: those walkers come back in further ahead
func _behind(q: Vector3) -> bool:
	if Game.cam == null: return false
	var f: Vector3 = -Game.cam.global_basis.z; var d := q - center; f.y = 0.0; d.y = 0.0; return f.normalized().dot(d.normalized()) < -0.25
## Places with a life of their own away from the pavements: centre, radius, how many people, who
const HANG := [[Vector3(-456.9, 6.3, 223.5), 21.0, 7, "oldquay"], [Vector3(209, 10.4, -65), 34.0, 6, "midtown"], [Vector3(188, 10.4, -30), 22.0, 4, "beach"], [Vector3(232, 10.4, -98), 22.0, 4, "suburb"], [Vector3(-136, 3.9, 775), 9.0, 5, "beach"], [Vector3(-136, 3.9, 815), 9.0, 4, "beach"], [Vector3(-136, 3.9, 860), 9.0, 4, "beach"], [Vector3(-136, 3.9, 902), 11.0, 5, "beach"],
	[Vector3(487, 10.8, -10), 15.0, 4, "port"], [Vector3(470, 10.8, -50), 12.0, 3, "port"], [Vector3(-1015, 3.4, 90), 16.0, 4, "port"], [Vector3(-1015, 3.4, -60), 16.0, 3, "port"], [Vector3(-930, 3.4, -210), 18.0, 3, "port"], [Vector3(-985, 3.4, 345), 14.0, 3, "port"], [Vector3(699, 10.2, 137.7), 7.0, 2, "suburb"], [Vector3(-575, 16.5, -455), 7.0, 2, "port"], [Vector3(459, 4.4, 408), 7.0, 2, "beach"], [Vector3(-176, 18.5, -421), 7.0, 2, "midtown"],
	[Vector3(-250, 2.6, 712), 26.0, 5, "beach"], [Vector3(20, 2.6, 712), 26.0, 5, "beach"], [Vector3(180, 2.6, 712), 24.0, 4, "beach"], [Vector3(378, 157.4, -1329), 9.0, 2, "suburb"], [Vector3(-516, 91.9, -940), 14.0, 2, "port"], [Vector3(1257, 62.1, -1030), 16.0, 3, "port"]]
var hang: Array = []
func _hangers(h: float) -> bool:
	if hang.is_empty():
		hang = HANG.duplicate()
		for x in range(-380, 1100, 80):              # and all along the waterline
			if absi(x + 136) < 30: continue
			for z in range(700, 1000, 6):
				if world.height(x, z) < 1.7: hang.append([Vector3(x, world.height(x, z - 14), z - 14), 20.0, 4, "beach"]); break
		for q: Dictionary in Game.nav.all_():            # squares, sights, farms and forecourts out in the county
			var p: Vector3 = q.pos; var many: int = {"sight": 5, "lookout": 2, "farm": 2, "fuel": 2, "hotel": 2}.get(q.kind, 0)
			if many and County.outside(p.x, p.z): var d_ := Nav.district(p); hang.append([p + Vector3(sin(q.yaw), 0, cos(q.yaw)) * 5.0, 15.0 if q.kind == "sight" else 9.0, many + (2 if d_ != "" and q.kind == "sight" else 0), d_])
	for i in hang.size():
		var g: Array = hang[i]; var c: Vector3 = g[0]; var d := c.distance_to(center); if d > 80.0 + g[1]: continue
		var n := 0; for p in peds: if p.hang == c: n += 1
		if n >= int(ceil(float(g[2]) * density * (1.0 if h > 7.5 and h < 21.0 else 0.35))): continue
		for t in 5:
			var a := randf() * TAU; var q := c + Vector3(cos(a), 0, sin(a)) * sqrt(randf()) * float(g[1]); var s := PhysicsRayQueryParameters3D.create(q + Vector3(0, 2.4, 0), q - Vector3(0, 3.5, 0), 1 | 2 | 8); var hit := get_viewport().world_3d.direct_space_state.intersect_ray(s)
			if hit.is_empty() or hit.normal.y < 0.8 or not world.has_ground(q) or (q.distance_to(center) < 60.0 and Game.time > 3.0 and _seen(q)) or q.distance_to(center) > 90.0: continue
			var lk := fresh(g[3], "", q); if lk.is_empty(): return true
			var p := spawn(lk, hit.position); p.hang_r = g[1]; p.hang = c; p.yaw = randf() * TAU; p.want = p.yaw; p.linger(); return true
	return false
func _seen(p: Vector3) -> bool: var c := get_viewport().get_camera_3d(); return c != null and c.is_position_in_frustum(p + Vector3.UP) and c.global_position.distance_to(p) < 75.0
## One walker, a pair chatting, somebody on the phone, a jogger, a person on a bench...
func _scene_at(i: int, q: Vector3, dist: String, h: float) -> void:
	var r := randf(); var night := h < 6.0 or h > 21.0
	if r < 0.14:
		var bn := world.props.find("bench", center, 60.0) if world.props else []
		for b: Transform3D in bn:
			var k := Vector3i(b.origin)
			if benches.has(k) and is_instance_valid(benches[k]) and benches[k].state == Ped.SIT and benches[k].visible: continue
			if b.origin.distance_to(center) < 30.0 and _seen(b.origin): continue
			var lk := fresh(dist, "", b.origin); if lk.is_empty(): return
			var p := spawn(lk, b.origin); p.sit(b); benches[k] = p; return
	if r < 0.30:
		var la := fresh(dist, "", q); var lb := fresh(dist, "", q, la.parts[0]) if la.size() else {}; if lb.is_empty(): return
		var ang := randf() * TAU; var o := Vector3.ZERO
		for t in 8:                                                                             # room for two: no wall, no lamp post between or behind them
			var o_ := Vector3(sin(ang + t * 0.8), 0, cos(ang + t * 0.8)); var e := q + Vector3(0, 0.9, 0)
			if Game.ray(e, e + o_ * 1.45, 1 | 2 | 8).is_empty() and Game.ray(e + o_ * 1.45, e, 1).is_empty(): o = o_ * 1.05; break
		if o == Vector3.ZERO: return
		var a := spawn(la, q); var b := spawn(unlike(lb, q), q + o); a.chat(b, ["talk_c", "talk", "talk_b", "talk_d"][randi() % 4]); b.chat(a, ["listen", "hear", "hear_b", "hear_c"][randi() % 4]); return
	var jog := dist in ["beach", "suburb"] and r < 0.5 and h > 5.5 and h < 20.0; var lk := fresh(dist, "jog" if jog else "", q); if lk.is_empty(): return
	var p := spawn(lk, q); p.off = randf_range(-0.9, 0.9)
	if jog: p.gait = randf_range(2.6, 3.0)
	elif r < 0.40: p.act = ["phone", "text", "smoke", "idle_b"][randi() % 4]; p.state = Ped.STAND; p.wary = 20.0; return
	elif r < 0.52: p.act = "phone"
	elif night and dist in ["beach", "oldquay"] and r < 0.60: p.walk_clip = "walk_drunk"; p.gait = 0.65
	var to := center + Vector3(randf_range(-22.0, 22.0), 0, randf_range(-22.0, 22.0)); var v := to - q                       # most come towards the place where the player is
	if randf() < 0.7 and v.length() > 6.0: p.yaw = atan2(v.x, v.z); p.want = p.yaw
	p.start_walk(i)
func recovered(p: Ped) -> void:
	if p.has_meta("gave_up") and p.has_meta("kneel"): p.state = Ped.SURRENDER; return
	if p.room >= 0 and Game.rooms and p.team == "civ" and not (p.foe and p.brave > 0.55 and not p.hurting()): Game.rooms.recovered(p); return
	if p.team != "civ": p.state = Ped.CHASE if p.foe else Ped.STAND; return
	if p.foe and p.brave > 0.55 and not p.hurting(): p.state = Ped.CHASE; return
	if p.age - p.hurt_at < 14.0: p.fear = 0.0; p.brave = maxf(p.brave, 0.25); p.scare(Game.player.global_position, 1.2); return          # gets away as well as the legs allow
	var i := nav.near_walk(p.global_position)
	if i >= 0: p.act = ""; p.start_walk(i)
## Cars against people, whoever drives
func _run_over() -> void:
	for v in Vehicle.live:
		var vel := v.linear_velocity if v.mode == Vehicle.PHYS else v.global_basis.z * v.speed; var s := vel.length()
		if s < 2.6 or v.cam_d > 110.0: continue
		var h := v.half(); var inv := v.global_transform.affine_inverse()
		for p in peds:
			if p.state in [Ped.DEAD, Ped.RIDE, Ped.DOWN] or p.global_position.distance_squared_to(v.global_position) > 90.0: continue
			var q := inv * p.global_position; if absf(q.x) < h.x + 0.2 and absf(q.z - v.mid_z()) < h.y + 0.25 and absf(q.y) < 1.6: hit_by(v, p, vel, s)
		var P = Game.player
		if P and P.on_foot() and not P.down: var q: Vector3 = inv * P.global_position; if absf(q.x) < h.x + 0.2 and absf(q.z - v.mid_z()) < h.y + 0.25 and q.y > -1.0 and q.y < float(v.M.H) * 0.6: P.run_over(v, vel, s)
func hit_by(v: Vehicle, p: Ped, vel: Vector3, s: float) -> void:
	var by: Object = v.driver if v.driver else null; var push := vel * 0.75 + Vector3.UP * clampf(1.4 + s * 0.2, 1.5, 6.5) + v.global_basis.x * randf_range(-1.5, 1.5)
	if Game.fx: Game.fx.thud(p.chest(), s)
	p.damage(s * s * 0.34 if v.kind != "bike" else s * s * 0.2, p.chest(), push, by, "car")
	if p.state != Ped.DEAD and p.state != Ped.DOWN: p.knock(push)
	if v.mode == Vehicle.PHYS: v.linear_velocity *= 0.97 if v.mass > 1000 else 0.8
	if v.brain is RoadCar: v.brain.shock = 3.0
## Passengers: seats 1..3 of any vehicle
func ride(p: Ped, v: Vehicle, i: int) -> void:
	p.state = Ped.RIDE; p.seat_v = v; v.riders[i] = p; p.cs.disabled = true; p.vel = Vector3.ZERO; p.remove_child(p.rig); v.vis.add_child(p.rig); p.rig.transform = Transform3D(Basis(), v.seat(i)); p.rig.play("ride" if v.kind != "bike" else "bike", 0.0); p.rig.advance(0.01); p.rig.reset_physics_interpolation()
	if p.gun_node: p.gun_node.get_parent().visible = false
	if p.rig.mod: p.rig.mod.stop(0.0)
	v.set_door(i, 0.7); get_tree().create_timer(0.7).timeout.connect(func(): if is_instance_valid(v): v.set_door(i, 0.0))
func unride(p: Ped, st := Ped.STAND) -> void:
	var v := p.seat_v; if v == null: return
	var i: int = v.riders.find_key(p) if v.riders.find_key(p) != null else 1; v.riders.erase(i); v.vis.remove_child(p.rig); p.add_child(p.rig); p.rig.transform = Transform3D(); p.seat_v = null; var s := v.door_spot(i); var h := Game.ray(s + Vector3(0, 1.2, 0), s - Vector3(0, 3, 0), 1); p.global_position = h.position if h.size() else s; p.ground = p.global_position.y; p.yaw = v.global_rotation.y; p.want = p.yaw; p.rotation.y = p.yaw; p.solid(); p.state = st; p.rig.play(p.idle_clip, 0.0); p.reset_physics_interpolation(); p.rig.reset_physics_interpolation(); v.set_door(i, 0.8); get_tree().create_timer(0.8).timeout.connect(func(): if is_instance_valid(v): v.set_door(i, 0.0))
	if p.gun_node: p.gun_node.get_parent().visible = true
func ragdoll(p, push: Vector3) -> Ragdoll:
	if p is Ped and is_instance_valid(p.ragd) and p.ragd is Ragdoll and p.ragd.live and p.ragd.parts.size(): p.ragd.again(push); return p.ragd          # hit again on the way down
	if p.global_position.distance_to(center) > 60.0: return null
	if dolls.size() >= max_dolls: var o := dolls[0]; if is_instance_valid(o) and o.live: o._settle()
	var d := Ragdoll.new(); d.on_rest = _rested; d.start(p, p.rig, p.vel if p is Ped else p.vel(), push); dolls.append(d); return d
func _rested(d: Ragdoll) -> void:
	dolls.erase(d)
	if d.parts.is_empty(): return
	if d.ped is Ped and d.ped.state == Ped.DEAD: d.bake(); _remember(d.ped)
	elif d.ped is Player and d.ped.state == Player.DEADS: d.bake()          # the hero stays down as well, until the hospital
	else: d.rise()
	d.ped.ragd = null
func on_death(p: Ped, by: Object) -> void:
	p.set_meta("died", Past.now()); corpses.append(p); if p.room >= 0 and Game.rooms: Game.rooms.died(p)
	if p.stall != "": bereft[p.stall] = [Past.now() + 72.0, int(bereft.get(p.stall, [0, 0])[1]) + 1]
	if corpses.size() > 8:
		var o := corpses[0]
		if not o.keep and o.room < 0 and not _seen(o.global_position): bodies = bodies.filter(func(b: Body) -> bool: return b.ped != o); remove(o, true)
	if p.cash > 0 and by == Game.player and Game.arms: Game.arms.drop_cash(p.global_position, p.cash)
	alarm(p.global_position, 22.0, 1.2)
	if Game.fx: get_tree().create_timer(1.6).timeout.connect(_bleed_out.bind(p))
func _bleed_out(p: Ped) -> void:
	if not is_instance_valid(p) or p.state != Ped.DEAD: return
	var q: Array = Game.fx.pool(p.rig.bone("spine2").origin); if q.is_empty(): return
	q.append(Game.fx.laid); blood[p] = q
	for b in bodies: if b.ped == p: b.pool = q
	if p.room >= 0 and Game.rooms: Game.rooms.stain(p.room, q[0], q[1])
# ------------------------------------------------------------------ the dead stay where they fell
## A body out of sight is put away, but it lies there again when somebody comes back within a few hours. In a shop the shop's own time counts.
class Body:
	var look: Dictionary; var at := Vector3.ZERO; var yaw := 0.0; var pose := PackedFloat32Array(); var t := 0.0; var room := -1; var boss := false; var fx := Vector4.ZERO; var cuts: Array = []; var pool: Array = []; var ped: Ped
const LIE := 3.0
var bodies: Array[Body] = []; var blood := {}; var _bt := 0.0
func _remember(p: Ped) -> void:
	if p.keep and p.room < 0 and p.team != "police": return              # people of the story go when their scene is over
	for q in bodies: if q.ped == p: return
	var b := Body.new(); var sk := p.rig.sk; b.look = p.look; b.at = p.global_position; b.yaw = p.rotation.y; b.t = float(p.get_meta("died")) if p.has_meta("died") else Past.now(); b.room = p.room; b.boss = p.tag == "keeper"; b.ped = p; b.pool = blood.get(p, [])
	if b.room >= 0 and Game.rooms: var R: Rooms.Room = Game.rooms.live.get(b.room); if R == null or not R.has(b.at, 0.3): b.room = -1            # fell in the street
	var f = p.rig.mi.get_instance_shader_parameter("i_fx"); if f is Vector4: b.fx = f
	b.cuts = p.rig.wounds.duplicate(true); var base := Transform3D(Basis(Vector3.UP, b.yaw), b.at) * Transform3D(Basis(), sk.position)
	for i in sk.get_bone_count():
		var x := sk.get_bone_pose(i); if i == 0: x = base.affine_inverse() * (sk.global_transform * x)
		var r := x.basis.get_rotation_quaternion(); b.pose.append_array([x.origin.x, x.origin.y, x.origin.z, r.x, r.y, r.z, r.w])
	bodies.append(b); if bodies.size() > 14: bodies.pop_front()
func _bodies() -> void:
	var h := Past.now()
	for i in range(bodies.size() - 1, -1, -1):
		var b := bodies[i]; var d := b.at.distance_to(center)
		if h - b.t > (LIE if b.room < 0 else Past.FRESH):
			if b.ped == null or d > 30.0 and not _seen(b.at): if b.ped: remove(b.ped)
			if b.ped == null: bodies.remove_at(i)
			continue
		if b.ped or d > 70.0 or corpses.size() >= 8: continue
		if b.room >= 0 and not (Game.rooms and Game.rooms.live.has(b.room)): continue
		_lay(b); return
func _lay(b: Body) -> void:
	var p := spawn(b.look, b.at, Ped.DEAD); var sk := p.rig.sk; b.ped = p; p.hp = 0.0; p.cash = 0; p.solid_in = 0; p.cs.disabled = true; p.yaw = b.yaw; p.want = b.yaw; p.rotation.y = b.yaw; p.room = b.room; p.age = 2.0; p.ground = b.at.y - 0.1
	p.rig.halt(); var n := mini(sk.get_bone_count(), b.pose.size() / 7)
	for i in n: var k := i * 7; sk.set_bone_pose_position(i, Vector3(b.pose[k], b.pose[k + 1], b.pose[k + 2])); sk.set_bone_pose_rotation(i, Quaternion(b.pose[k + 3], b.pose[k + 4], b.pose[k + 5], b.pose[k + 6]).normalized())
	p.rig.mi.set_instance_shader_parameter("i_fx", b.fx); if b.cuts.size(): p.rig.wounds.assign(b.cuts.duplicate(true)); p.rig._bleed(0.0)
	p.reset_physics_interpolation(); corpses.append(p)
	if b.pool.size() > 2 and Game.fx and Game.fx.gore_k > 0.0 and (Game.fx.laid < int(b.pool[2]) or Game.fx.laid - int(b.pool[2]) > Game.fx.ND - 20): Game.fx.decal(b.pool[0], Vector3.UP, b.pool[1], Fx.blot(b.pool[0]), Color(0.8, 0.74, 0.72), Fx.spin(b.pool[0]), 0.0, 0.35); b.pool[2] = Game.fx.laid
	if b.room >= 0: var R: Rooms.Room = Game.rooms.live[b.room]; R.folk.append(p); if b.boss: R.keeper = p; p.tag = "keeper"
func save() -> Array:
	var L := []
	for b in bodies: L.append([b.look, b.at, b.yaw, b.pose, b.t, b.room, b.boss, b.fx, b.cuts, b.pool])
	return L
func restore(L: Array) -> void:
	bodies.clear()
	for q: Array in L: var b := Body.new(); b.look = q[0]; b.at = q[1]; b.yaw = q[2]; b.pose = q[3]; b.t = q[4]; b.room = q[5]; b.boss = q[6]; b.fx = q[7]; b.cuts = q[8]; b.pool = q[9]; bodies.append(b)
	for b in bodies: if b.pool.size() > 2: b.pool[2] = -9999
## Frighten everyone around a point
func alarm(at: Vector3, r: float, k := 1.0) -> void: for p in peds: if p.team == "civ" and not p.busy() and not (p.keep and p.state == Ped.SCENE) and p.global_position.distance_to(at) < r: p.scare(at, k)
func road_rage(c: RoadCar, dv: float) -> void:
	var v := c.v
	if v.kind in ["bus", "bike", "police"] or v.dead or dv < 2.0 or c.mood > 0.42: return
	if c.mood > 0.24: c.panic = 8.0; return
	get_tree().create_timer(1.0).timeout.connect(_confront.bind(c))
func _confront(c: RoadCar) -> void:
	if not is_instance_valid(c.v) or c.v.brain != c or c.v.linear_velocity.length() > 3.0 or c.v.dead: return
	var p := bail(c); p.brave = 1.0; p.foe = Game.player; p.state = Ped.CHASE; p.say("angry", true)
## The driver of an AI car gets out
func bail(c: RoadCar) -> Ped:
	var v := c.v; var p := spawn(c.look, v.door_spot(0)); p.yaw = v.global_rotation.y; p.want = p.yaw; v.set_door(0, 1.0)
	if Game.traffic: Game.traffic.abandon(c)
	return p
