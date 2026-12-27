class_name Feet extends RefCounted
## What carries the player. The body is solid only from the knee up; everything lower is simply ground to step on, found by a bundle
## of rays under the soles. So nothing below the knee can ever stop anybody, whatever its shape, however narrow, from any angle.
const RISE := 0.49          # highest edge of ground taken in one's stride (the city has solid faces only above 0.45 m)
const PROP := 0.31          # highest prop stepped onto; benches and crates stay obstacles
const DROP := 0.47          # deepest one walked down without leaving the ground
const LEAN := 0.60          # steepest ground that holds a foot (53 degrees)
const ROUND := 0.06         # how much later an edge counts at the rim of the sole than in the middle: the foot rolls over it
var b: CharacterBody3D; var on := true; var n := Vector3.UP; var y := 0.0; var what: Object; var rid := RID(); var touched := []; var step := 0.0; var fresh := 2; var steep := false; var low := false
var _q := PhysicsRayQueryParameters3D.new(); var _p := PhysicsTestMotionParameters3D.new(); var _r := PhysicsTestMotionResult3D.new(); var _o := PackedVector2Array(); var _w: CharacterBody3D; var _t: CharacterBody3D; var _wc: CapsuleShape3D; var _tc: CapsuleShape3D; var _wedge := 0.0
func _init(body: CharacterBody3D) -> void:
	b = body; _q.hit_from_inside = false; _p.margin = 0.008; _p.recovery_as_collision = true; _p.max_collisions = 6
	for i in 8: _o.append(Vector2.from_angle(TAU * i / 8.0) * 0.17)
	_o.append(Vector2.ZERO)
	_w = _probe(1, 0.27, 0.42, 1.74); _t = _probe(2 | 8, 0.25, 0.27, 1.72); _wc = _w.get_child(0).shape; _tc = _t.get_child(0).shape
func _probe(mask: int, r: float, y0: float, y1: float) -> CharacterBody3D:
	var c := CharacterBody3D.new(); c.collision_layer = 0; c.collision_mask = mask; var s := CollisionShape3D.new(); var k := CapsuleShape3D.new(); k.radius = r; k.height = y1 - y0; s.shape = k; s.position.y = (y0 + y1) * 0.5; c.add_child(s); c.top_level = true; b.add_child(c); c.position = Vector3(0, -900, 0); return c
## Ducked people fit under things; standing up again needs room above
func duck(yes: bool) -> bool:
	if yes == low: return low
	if not yes and Game.ray(b.global_position + Vector3(0, 0.9, 0), b.global_position + Vector3(0, 1.76, 0), 1 | 2).size(): return true
	low = yes; var y1 := 1.18 if yes else 1.74; _wc.height = y1 - 0.42; (_w.get_child(0) as Node3D).position.y = (y1 + 0.42) * 0.5; _tc.height = y1 - 0.29; (_t.get_child(0) as Node3D).position.y = (y1 + 0.25) * 0.5; return low
func _hit(sp: PhysicsDirectSpaceState3D, p: Vector3, o: Vector2, dn: float) -> Dictionary:
	var a := Vector3(p.x + o.x, p.y + RISE, p.z + o.y); _q.from = a; _q.to = Vector3(a.x, p.y - dn, a.z); _q.collision_mask = 1; var h := sp.intersect_ray(_q)
	_q.from = Vector3(a.x, p.y + PROP, a.z); _q.collision_mask = 2 | 8; var k := sp.intersect_ray(_q)
	if k.size() and (h.is_empty() or k.position.y > h.position.y) and k.normal.y > LEAN and not _light(k): return k
	return h
## Light things are kicked, not climbed
func _light(h: Dictionary) -> bool:
	var F: PropField = Game.world.props if Game.world else null
	if F == null or h.collider != F: return false
	var K = F.kind_of(h.rid); return K != null and K.meta.phys == "loose" and float(K.meta.mass) <= 45.0 and K.name not in ["pallet", "mattress"]
## Looks for ground under the soles, from one step above them down to dn below; sets y, n and what
func look(p: Vector3, dn: float, v: Vector3) -> bool:
	var sp := b.get_world_3d().direct_space_state; var hv := Vector2(v.x, v.z); _o[8] = hv.normalized() * 0.20 if hv.length_squared() > 0.04 else Vector2.ZERO
	var c := _hit(sp, p, Vector2.ZERO, dn); var flat_: bool = c.size() > 0 and c.normal.y > LEAN; var hc: float = c.position.y if flat_ else -1e9; var best := hc; var who := c; var sx := 0.0; var sz := 0.0
	if flat_: sx = -c.normal.x / c.normal.y; sz = -c.normal.z / c.normal.y
	for i in 9:
		var o := _o[i]; if i == 8 and o == Vector2.ZERO: break
		var h := _hit(sp, p, o, dn); if h.is_empty() or h.normal.y < LEAN: continue
		var e: float = h.position.y
		if flat_: e = hc + maxf(e - (hc + sx * o.x + sz * o.y) - ROUND, 0.0)
		if e > best + 0.002: best = e; who = h
	if best < -1e8: steep = c.size() > 0; n = c.normal if steep else Vector3.UP; what = null; return false
	steep = false; y = best; n = c.normal if flat_ else who.normal; what = who.collider; rid = who.rid; return true
## One step of the clock: moves by b.velocity along the ground, or through the air
func go(dt: float) -> void:
	var p0 := b.global_position; touched.clear(); step = 0.0; if on: b.velocity.y = 0.0
	var m := b.velocity * dt; var ride := Vector3.ZERO
	if not is_instance_valid(what): what = null                                            # what he stood on may be gone by now
	if on and what is RigidBody3D:                             # on a car: it takes us along
		var k: RigidBody3D = what; ride = k.linear_velocity + k.angular_velocity.cross(p0 - k.global_position); ride.y = 0.0; if ride.length() > 0.03: m += ride * dt
	_slide(m); if on: _round(dt, p0)
	var p := b.global_position
	if on:
		if not look(p, DROP, b.velocity):
			if not _loaded(p): b.global_position = Vector3(p0.x, p0.y, p0.z); return
			on = false; b.velocity.y = -0.5 if steep else 0.0; b.velocity += ride; return
		var d := y - p.y
		if d > 0.03 and Game.ray(p + Vector3(0, 1.2, 0), p + Vector3(0, 1.76 + d if not low else 1.2 + d, 0), 1).size(): b.global_position = p0; b.velocity = Vector3.ZERO; return      # no headroom up there
		var s := d + (n.x * (p.x - p0.x) + n.z * (p.z - p0.z)) / n.y; b.global_position.y = y
		if fresh > 0: fresh -= 1
		elif absf(s) > 0.012: step = s
	else:
		_wedge = _wedge + dt if p.distance_squared_to(p0) < 4e-6 else 0.0
		if b.velocity.y <= 1.2 and look(p, 0.03, b.velocity):
			on = true; b.global_position.y = y
			if y - p.y > 0.10: step = y - p.y
		elif _wedge > 0.3: on = true; n = Vector3.UP; what = null; _wedge = 0.0             # jammed between steep faces: gets a foothold there
	if on: b.velocity.y = 0.0
## Nobody runs their nose into a lamp post. Whoever is stopped by something narrow, or by the edge of a doorway, slips past it on the nearer side.
var wish := Vector3.ZERO; var dodge := 0; var dodge_t := 0.0; var _rest := 0.0; var _f := PhysicsTestMotionParameters3D.new()          # wish = where the thumb wants to go, as a speed
const ASIDE := [0.16, 0.28, 0.40, 0.52, 0.64]
func _free(at: Vector3, m: Vector3) -> bool: _f.margin = 0.002; _f.from = Transform3D(Basis(), at); _f.motion = m; return not PhysicsServer3D.body_test_motion(_t.get_rid(), _f) and not PhysicsServer3D.body_test_motion(_w.get_rid(), _f)
func _round(dt: float, p0: Vector3) -> void:
	dodge_t -= dt; _rest -= dt; var top := wish.length(); if top < 0.6: return
	var d := wish / top; var p := b.global_position; if (p - p0).dot(d) > 0.4 * minf(top, 1.5) * dt: return
	var left_ := Vector3.UP.cross(d)
	if dodge_t <= 0.0:
		if _rest > 0.0: return
		var lean := 0.0; for t in touched: lean += (t[3] as Vector3).dot(left_)
		var o := p - d * 0.04; var open_ := {1: true, -1: true}; dodge = 0
		for w: float in ASIDE:
			for s: int in ([1, -1] if lean >= 0.0 else [-1, 1]):
				if not open_[s]: continue
				if not _free(o, left_ * s * w): open_[s] = false; continue
				if _free(o + left_ * s * w, d * 0.75): dodge = s; break
			if dodge != 0: break
		if dodge == 0: _rest = 0.15; return
	dodge_t = 0.25; var k := left_ * dodge * clampf(top * 0.8, 1.0, 3.4); _slide(k * dt); b.velocity = k * 0.4 + d * minf(top, 1.8)
func _loaded(p: Vector3) -> bool: return Game.world == null or Game.world.has_ground(p)
## Through water or air, without looking for ground
func drift(dt: float) -> void: on = false; touched.clear(); _slide(b.velocity * dt)
func leap() -> void: on = false; what = null
func put() -> void: on = true; fresh = 2; what = null; n = Vector3.UP; _wedge = 0.0
## A push from outside that respects walls
func shift(m: Vector3) -> void: var v := b.velocity; _slide(m); b.velocity = v
func _slide(m: Vector3) -> void:
	var v := b.velocity; var ns: Array[Vector3] = []; var at := b.global_position
	for i in 6:
		_p.from = Transform3D(Basis(), at); _p.motion = m; var hit := PhysicsServer3D.body_test_motion(_w.get_rid(), _p, _r); var tr := _r.get_travel(); if on: tr.y = 0.0
		var fr: Array[Vector3] = []; if hit: _take(fr)
		_p.motion = tr
		if PhysicsServer3D.body_test_motion(_t.get_rid(), _p, _r): tr = _r.get_travel(); fr.clear(); _take(fr); hit = true; if on: tr.y = 0.0
		at += tr
		if not hit: break
		m -= tr; if on: m.y = 0.0
		for q in fr:
			if on: q.y = 0.0
			if q.length_squared() < 0.03: continue
			q = q.normalized(); var new_ := true
			for k in ns: if k.dot(q) > 0.995: new_ = false; break
			if new_: ns.append(q)
		m = _clip(m, ns); v = _clip(v, ns)
		if m.length_squared() < 1e-8: break
	b.global_position = at; b.velocity = v; if ns.size(): wall_t = 0.25
var wall_t := 0.0
## What is left of a wish to move when a wall, a car or a thing stands in its way: nobody runs on the spot against a wall
func open(g: Vector3, dt: float) -> Vector3:
	wall_t -= dt
	if wall_t <= 0.0 or g.length_squared() < 0.01: return g
	_p.from = Transform3D(Basis(), b.global_position); _p.motion = g.normalized() * 0.10; var hit := PhysicsServer3D.body_test_motion(_w.get_rid(), _p, _r) or PhysicsServer3D.body_test_motion(_t.get_rid(), _p, _r)
	if not hit: return g
	wall_t = 0.25
	for k in _r.get_collision_count():
		var q := _r.get_collision_normal(k); q.y = 0.0
		if q.length_squared() > 0.3: q = q.normalized(); g -= q * minf(g.dot(q), 0.0)
	return g if g.length_squared() > 0.5 else Vector3.ZERO
func _take(fr: Array[Vector3]) -> void:
	for k in _r.get_collision_count(): var q := _r.get_collision_normal(k); fr.append(q); touched.append([_r.get_collider(k), _r.get_collider_rid(k), _r.get_collision_point(k), q])
## What is left of a movement when it may not go into any of these walls
func _clip(m: Vector3, ns: Array[Vector3]) -> Vector3:
	var free_ := true
	for q in ns: if m.dot(q) < -1e-6: free_ = false; break
	if free_: return m
	for q in ns:
		if m.dot(q) >= -1e-6: continue
		var c := m - q * m.dot(q) * 1.002; var ok := true
		for k in ns: if k != q and c.dot(k) < -1e-5: ok = false; break
		if ok: return c
	if not on and ns.size() >= 2: var d := ns[0].cross(ns[1]); if d.length_squared() > 0.001: d = d.normalized(); return d * m.dot(d)          # in the air one still slides down a corner
	return Vector3.ZERO
