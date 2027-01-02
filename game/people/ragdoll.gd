class_name Ragdoll extends SkeletonModifier3D
## A limp body: eleven rigid pieces joined at the real joints. When it comes to rest a corpse is frozen in place and
## a living person blends into the matching get-up animation.
const PIECE := [[0, 3, 0.13, 14.0], [3, 4, 0.15, 21.0], [5, -1, 0.11, 5.0], [8, 9, 0.052, 2.4], [9, 10, 0.045, 1.8], [17, 18, 0.052, 2.4], [18, 19, 0.045, 1.8], [25, 26, 0.082, 8.0], [26, 27, 0.06, 4.6], [29, 30, 0.082, 8.0], [30, 31, 0.06, 4.6]]
const LINK := [[1, 0, 0], [2, 1, 1], [3, 1, 2], [4, 3, 3], [5, 1, 2], [6, 5, 4], [7, 0, 5], [8, 7, 6], [9, 0, 5], [10, 9, 6]]      # child, parent, joint style
var ped: Node3D; var rig: Rig; var sk: Skeleton3D; var parts: Array[RigidBody3D] = []; var joints: Array[Node] = []; var t := 0.0; var rest_t := 0.0; var live := true; var from := {}; var blend := 0.0; var on_rest := Callable()
func start(p, r: Rig, vel: Vector3, push: Vector3) -> void:
	ped = p; rig = r; sk = r.sk; sk.add_child(self); var world := Game.world; var T0 := sk.get_global_transform_interpolated()          # they fall from where they are seen
	var spin := Vector3(push.z, randf_range(-1, 1) * push.length() * 0.3, -push.x) * 0.55
	for q in PIECE:
		var b := RigidBody3D.new(); var n_ := parts.size(); b.collision_layer = 32 | (64 if n_ < 2 else 0) | (128 if n_ in [7, 8] else 0); b.collision_mask = 1 | 2 | 8 | (64 if n_ in [4, 6, 8, 10] else 0) | (128 if n_ in [9, 10] else 0); b.mass = q[3]; b.angular_damp = 2.2; b.linear_damp = 0.12; b.continuous_cd = true; var pm := PhysicsMaterial.new(); pm.friction = 0.85; pm.bounce = 0.02; b.physics_material_override = pm; var c := CollisionShape3D.new(); var o := sk.get_bone_global_rest(q[0]).origin; var e := sk.get_bone_global_rest(q[1]).origin if q[1] >= 0 else o + Vector3(0, 0.16, 0.02); var d := e - o
		if q[0] == 5: var s := SphereShape3D.new(); s.radius = 0.115; c.shape = s; c.position = Vector3(0, 0.085, 0.02)
		else:
			var s := CapsuleShape3D.new(); s.radius = q[2]; var more := 0.09 if q[0] in [9, 18] else 0.0; s.height = maxf(d.length() * 0.96 + more + (0.06 if q[0] in [26, 30] else 0.0), q[2] * 2.05); c.shape = s; c.position = d * 0.5 + d.normalized() * more * 0.5; var y := d.normalized(); var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized(); c.basis = Basis(x, y, x.cross(y))
			if q[0] in [0, 3]: c.basis = Basis(Vector3.UP, Vector3.RIGHT, Vector3.FORWARD); s.height = 0.36 if q[0] == 0 else 0.40; c.position = Vector3(0, 0.02 if q[0] == 0 else 0.10, 0.0)
		b.add_child(c); world.add_child(b); b.global_transform = (T0 * sk.get_bone_global_pose(q[0])).orthonormalized(); b.reset_physics_interpolation(); var h: float = b.global_position.y - ped.global_position.y; b.linear_velocity = vel + push * (0.55 + 0.5 * clampf(h / 1.4, 0, 1)); b.angular_velocity = spin.limit_length(7.0); b.set_meta("ped", p); b.set_meta("mid", c.position); parts.append(b)
	for l in LINK:
		var b := parts[l[0]]; var a := parts[l[1]]; var j: Joint3D; var bn: int = PIECE[l[0]][0]; var ab: int = PIECE[l[1]][0]; var qr := (a.global_basis.inverse() * b.global_basis).get_rotation_quaternion(); q0.append(qr); var real := b.global_transform
		if l[2] in [3, 4, 6]:
			var ax := Vector3.RIGHT if l[2] == 6 else (Vector3(0, -0.86, 0.5) if l[2] == 3 else Vector3(0, 0.86, -0.5)); var z := (a.global_basis * ax).normalized(); var da := (a.global_basis * (sk.get_bone_global_rest(bn).origin - sk.get_bone_global_rest(ab).origin)).normalized(); var db := (b.global_basis * (sk.get_bone_global_rest(PIECE[l[0]][1]).origin - sk.get_bone_global_rest(bn).origin)).normalized()
			var th := da.angle_to(db); var nz := da.cross(db)                # how far it is bent already, seen on the limb itself; it goes on bending in the plane it is bent in
			if nz.length() > 0.30 and nz.dot(z) > 0.0: z = nz.normalized()
			elif nz.dot(z) < 0.0: th = -th
			var h := HingeJoint3D.new(); h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true); h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, minf(0.06 - th, 0.0)); h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, maxf((2.15 if l[2] == 6 else 2.4) - th, 0.03)); j = h; world.add_child(j); var x := z.cross(Vector3.UP if absf(z.y) < 0.9 else Vector3.RIGHT).normalized(); j.global_transform = Transform3D(Basis(x, z.cross(x), z), b.global_position)
		else:
			var c := ConeTwistJoint3D.new(); var sw: float = [0.5, 0.6, 1.25, 0, 0, 1.45][l[2]]; if l[2] == 5: b.global_transform = Transform3D(a.global_basis * Basis(Vector3.LEFT, 0.78), real.origin)          # hips bend far to the front and hardly to the back: the middle of the cone points ahead
			c.set_param(ConeTwistJoint3D.PARAM_SWING_SPAN, sw); c.set_param(ConeTwistJoint3D.PARAM_TWIST_SPAN, [0.3, 0.6, 0.8, 0, 0, 0.5][l[2]]); j = c; world.add_child(j); var e := sk.get_bone_global_rest(PIECE[l[0]][1]).origin - sk.get_bone_global_rest(bn).origin if PIECE[l[0]][1] >= 0 else Vector3.UP; var x := (b.global_basis * e).normalized(); var y := x.cross(Vector3.FORWARD if absf(x.z) < 0.9 else Vector3.RIGHT).normalized(); j.global_transform = Transform3D(Basis(x, y, x.cross(y)), b.global_position)
		j.exclude_nodes_from_collision = true; j.node_a = j.get_path_to(a); j.node_b = j.get_path_to(b); joints.append(j)
		if l[2] == 5: b.global_transform = real
	_unsink(1.1, true)
## The streets only stop what comes from above: a limb that starts or slips below the surface would pull the whole body through it.
## Every piece found under the ground goes back on top.
func _unsink(reach: float, all := false) -> void:
	var sp := ped.get_world_3d().direct_space_state; var up := 0.0
	for i in parts.size():
		var b := parts[i]; var r: float = PIECE[i][2]; var e := sk.get_bone_global_rest(PIECE[i][1]).origin - sk.get_bone_global_rest(PIECE[i][0]).origin if PIECE[i][1] >= 0 else Vector3(0, 0.08, 0)
		for p: Vector3 in [b.global_position, b.global_transform * e]:
			var y := _floor_over(sp, p, reach, r * 0.6); if y == INF: continue
			var d: float = y + r * 0.95 - p.y
			if d <= 0.0: continue
			if all: up = maxf(up, d)
			elif d > r * 0.8 and sp.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3(0, 0.7, 0), 2)).is_empty(): b.global_position.y += d; b.linear_velocity.y = maxf(b.linear_velocity.y, 0.0); b.reset_physics_interpolation()
	if up > 0.0: for b in parts: b.global_position.y += up + 0.01; b.reset_physics_interpolation()
## The floor this point has slipped under (INF = none). The lowest surface above it counts, and none of them if there is a floor further down as well: then it lies under a table.
static func _floor_over(sp: PhysicsDirectSpaceState3D, p: Vector3, up: float, down: float) -> float:
	var y := INF; var top := p.y + up
	for k in 5:
		var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, top, p.z), p - Vector3(0, down, 0), 1))
		if h.is_empty(): break
		y = h.position.y; top = y - 0.015
		if top <= p.y - down: break
	if y == INF or y < p.y + 0.08: return y
	return INF if sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.01, 0), p - Vector3(0, 1.4, 0), 1)).size() else y
## Muscle tone. Whoever falls stiffens for a moment in the pose they had. The living then throw out their arms towards the ground, and once they have hit it they pull in
## arms and legs. The dead just give way, no two of them alike: one knee buckles, an arm flies up. After that the body is limp.
## Works on turning speeds instead of forces, so it can never shake itself up.
const CURL := [[Vector3.RIGHT, 0.30], [Vector3.RIGHT, 0.35], [Vector3(0.5, -0.4, 0.77), 0.9], [Vector3(0, -0.864, 0.503), 1.45], [Vector3(0.5, 0.4, -0.77), 0.9], [Vector3(0, 0.864, -0.503), 1.45], [Vector3.LEFT, 0.75], [Vector3.RIGHT, 1.05], [Vector3.LEFT, 0.55], [Vector3.RIGHT, 0.85]]
const ARM := Vector3(0.657, -0.754, 0.0)            # the left upper arm at rest, seen from the chest
const FLING := [Vector3(0.62, 0.72, 0.10), Vector3(0.96, 0.10, 0.10), Vector3(0.55, -0.80, 0.25), Vector3(0.05, -0.72, 0.68), Vector3(0.80, 0.45, -0.25)]          # where a limp arm may end up: beside the head, straight out, at the side, across the belly, thrown back
var q0: Array[Quaternion] = []; var limp: Array[Quaternion] = []; var landed := 0.0
func _go_limp() -> void:
	var side := 1.0 if randf() < 0.5 else -1.0; limp = []; var k1 := randf_range(0.8, 1.6); var k2 := randf_range(0.10, 0.60); var h1 := randf_range(0.35, 0.95); var h2 := randf_range(-0.05, 0.30)
	limp.append(Quaternion(Vector3.BACK, randf_range(-0.22, 0.22)) * Quaternion(Vector3.UP, randf_range(-0.30, 0.30)) * Quaternion(Vector3.RIGHT, randf_range(-0.05, 0.25))); limp.append(Quaternion(Vector3.UP, randf_range(-0.7, 0.7)) * Quaternion(Vector3.RIGHT, randf_range(-0.1, 0.4)))
	var far_ := randi() % FLING.size(); var near_ := (far_ + 1 + randi() % (FLING.size() - 1)) % FLING.size()
	for s: float in [1.0, -1.0]:
		var d: Vector3 = FLING[far_ if s == side else near_]; limp.append(Quaternion(ARM * Vector3(s, 1, 1), (d * Vector3(s, 1, 1)).normalized())); limp.append(Quaternion(Vector3(0, -0.864, 0.503) * s, randf_range(-0.30, 0.85)))
	for s: float in [1.0, -1.0]:
		var one := s == side; limp.append(Quaternion(Vector3.BACK, s * (randf_range(0.30, 0.55) if one else randf_range(0.05, 0.25))) * Quaternion(Vector3.LEFT, h1 if one else h2) * Quaternion(Vector3.UP, s * (randf_range(0.55, 1.0) if one else randf_range(0.0, 0.45)))); limp.append(Quaternion(Vector3.RIGHT, k1 if one else k2))
func _muscles() -> void:
	var alive: bool = ped.state != (Ped.DEAD if ped is Ped else Player.DEADS); var hold := (1.0 - smoothstep(0.08, 0.45, t)) * (0.22 if alive else 0.09); var w := 0.0; var goal_: Array[Quaternion] = []; var a1 := parts[1]
	if alive:
		if landed <= 0.0 and t > 0.12 and (t > 1.6 or a1.global_position.y - ped.global_position.y < 0.42 and a1.linear_velocity.y > -1.6): landed = t
		if landed <= 0.0:                      # still in the air: hands towards where the ground is coming from
			w = smoothstep(0.05, 0.22, t) * 0.13; var f := (parts[2].global_position - parts[0].global_position) * Vector3(1, 0, 1) + a1.linear_velocity * Vector3(0.12, 0, 0.12); f = a1.global_basis.inverse() * f.normalized() if f.length() > 0.05 else Vector3(0, 0, -1)
			for i in LINK.size(): goal_.append(q0[i] if i > 5 or i < 2 else Quaternion())
			goal_[1] = Quaternion(Vector3.RIGHT, 0.45 if f.z < 0.0 else -0.25)                              # chin to the chest going over backwards, head up going down forwards
			for s: float in [1.0, -1.0]:
				var d := Vector3(0.28 * s, -0.20, 0.94) * maxf(f.z, 0.0) + Vector3(0.62 * s, -0.42, -0.66) * maxf(-f.z, 0.0) + Vector3(0.97 * s, -0.05, 0.22) * maxf(f.x * s, 0.0) + Vector3(0.55 * s, -0.55, 0.62) * maxf(-f.x * s, 0.0); var o := 2 if s > 0.0 else 4
				goal_[o] = Quaternion(ARM * Vector3(s, 1, 1), d.normalized()); goal_[o + 1] = Quaternion(Vector3(0, -0.864, 0.503) * s, -0.35)
			for o: int in [6, 8]: goal_[o] = q0[o].slerp(Quaternion(Vector3.LEFT, 0.55), 0.6); goal_[o + 1] = q0[o + 1].slerp(Quaternion(Vector3.RIGHT, 0.75), 0.6)
		else:
			w = smoothstep(0.0, 0.25, t - landed) * (1.0 - smoothstep(0.7, 1.4, t - landed)) * 0.075
			for c: Array in CURL: goal_.append(Quaternion((c[0] as Vector3).normalized(), c[1]))
	else:
		if limp.is_empty(): _go_limp()
		w = smoothstep(0.06, 0.25, t) * lerpf(0.060, 0.022, smoothstep(0.7, 1.2, t)) * (1.0 - smoothstep(1.8, 2.8, t)); goal_ = limp
	var k := maxf(hold, w)
	if k < 0.01: return
	for i in LINK.size():
		var b := parts[LINK[i][0]]; var a := parts[LINK[i][1]]; var goal := q0[i]
		if w > 0.0: goal = goal.slerp(goal_[i], w / maxf(hold + w, 0.001))
		var e := (goal * (a.global_basis.inverse() * b.global_basis).get_rotation_quaternion().inverse()).normalized(); if e.w < 0.0: e = -e
		var ang := e.get_angle(); var turn := a.global_basis * e.get_axis() * ang * 9.0 if ang > 0.01 else Vector3.ZERO
		var dw := (a.angular_velocity + turn.limit_length(9.0) - b.angular_velocity) * k; b.angular_velocity += dw; b.linear_velocity += dw.cross(b.global_basis * (b.get_meta("mid") as Vector3)) * 0.8          # it turns about its joint, not about its own middle
## Struck down once more while still falling: the same body goes on falling, with the new push on top
func again(push: Vector3) -> void:
	t = minf(t, 0.12); was = now_.duplicate(); soft = t; rest_t = 0.0; lean_t = 0.0; landed = 0.0; limp = []; q0.clear()
	for l in LINK: q0.append((parts[l[1]].global_basis.inverse() * parts[l[0]].global_basis).get_rotation_quaternion())
	for b in parts: b.linear_velocity += push * 0.6
## Nobody stays on their feet dead. A body that only leans on something loses its grip, slips into the open and folds up at hips and knees.
var lean_t := 0.0; var slick := false; var open_ := Vector3.ZERO
const FOLD := {6: [Vector3.LEFT, 1.30], 7: [Vector3.RIGHT, 1.75], 8: [Vector3.LEFT, 1.05], 9: [Vector3.RIGHT, 1.45]}          # which joint of LINK, axis, angle
func _slump(dt: float) -> void:
	var hip := parts[0]; var p := hip.global_position; var up := (parts[1].global_position - p).normalized().y; var on := false
	if t > 0.3 and up > 0.45 and hip.linear_velocity.length() < 1.2: var h := ped.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p - Vector3(0, 1.3, 0), 1 | 2 | 8)); on = h.size() > 0 and p.y - h.position.y > 0.36
	lean_t = lean_t + dt if on else 0.0
	if on != slick: slick = on; for b in parts: b.physics_material_override.friction = 0.03 if on else 0.85
	if not on: return
	rest_t = 0.0
	if lean_t <= dt * 1.5 or fmod(lean_t, 0.8) < dt:
		open_ = Vector3.ZERO; var sp := ped.get_world_3d().direct_space_state
		for i in 10: var d := Vector3(sin(i * TAU / 10.0), 0, cos(i * TAU / 10.0)); var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + d * 1.1, 1 | 2 | 8)); open_ += d * (p.distance_to(h.position) if h.size() else 1.1)
		open_ = open_.normalized() if open_.length() > 0.2 else hip.global_basis.z * Vector3(1, 0, 1)
	hip.linear_velocity += (open_ * 5.0 - Vector3(0, 4.0, 0)) * dt * clampf(lean_t * 2.0, 0.3, 2.0)
	for i: int in FOLD:
		var b := parts[LINK[i][0]]; var a := parts[LINK[i][1]]; var e := (Quaternion(FOLD[i][0] as Vector3, FOLD[i][1]) * (a.global_basis.inverse() * b.global_basis).get_rotation_quaternion().inverse()).normalized(); if e.w < 0.0: e = -e
		if e.get_angle() > 0.05: b.angular_velocity = b.angular_velocity.lerp(a.angular_velocity + (a.global_basis * e.get_axis() * e.get_angle() * 6.0).limit_length(7.0), 0.14)
func hips() -> Vector3: return parts[0].global_position if parts.size() else rig.global_position
func _physics_process(dt: float) -> void:
	if not live or parts.is_empty(): return
	t += dt; var m := 0.0; _unsink(0.55); _muscles(); if parts.size(): _slump(dt)
	for b in parts: m = maxf(m, b.linear_velocity.length_squared())
	rest_t = rest_t + dt if m < 0.09 else 0.0; var p := parts[0].global_position; ped.global_position = Vector3(p.x, clampf(ped.global_position.y, p.y - 1.05, p.y - 0.08), p.z)          # stays on the ground under the hips, goes down with them when there is none, and up when a car throws them
	if p.y < -1.2: for b in parts: b.gravity_scale = 0.12; b.linear_damp = 2.5
	if rest_t > (1.0 if ped.state == (Ped.DEAD if ped is Ped else Player.DEADS) else (0.30 if ped is Player else 0.5)) or t > 7.0: _settle()
func _settle() -> void:
	live = false; ped.global_position = parts[0].global_position; ped.ground = ped.global_position.y - 0.1; ped.reset_physics_interpolation()
	if on_rest.is_valid(): on_rest.call(self)
func _process_modification_with_delta(_d: float) -> void:
	if parts.size():
		var inv := sk.get_global_transform_interpolated().affine_inverse(); var g := []          # the place it is drawn at, not the one of the last physics step
		for b in parts: g.append(inv * b.get_global_transform_interpolated())
		_pose(g)
	elif blend > 0.0:
		var e := blend * blend * (3.0 - 2.0 * blend)
		for i in from.o.size(): sk.set_bone_pose_rotation(i, Quaternion().slerp(from.o[i], e) * sk.get_bone_pose_rotation(i))          # what separated the two poses at the start fades: always the same way round
		sk.set_bone_pose_position(0, sk.get_bone_pose_position(0) + (from.d as Vector3) * e)
## Puts the skeleton where the pieces are. Only the trunk takes its place from them, everything else just turns about its joint: nothing is ever stretched.
## What the pieces do not know about (collar bones, the bend within the back, ankles, wrists) leaves the pose of the first moment little by little.
var was := {}; var now_ := {}; var soft := 0.0
const LOOSE := [1, 2, 4, 7, 16, 10, 19, 27, 31]
func _turn(i: int, q: Quaternion, e: float) -> void: var r: Quaternion = (was[i] as Quaternion).slerp(q, e); now_[i] = r; sk.set_bone_pose_rotation(i, r)
func _pose(g: Array) -> void:
	if was.is_empty(): for i: int in LOOSE: was[i] = sk.get_bone_pose_rotation(i)
	var e := smoothstep(0.0, 0.45, t - soft); var dn := sk.global_basis.inverse() * Vector3.DOWN
	for i: int in [7, 16]: _turn(i, Quaternion(), e)
	for k in 2:                             # nothing holds the ankles any more: the toes sink, flat on the ground when they are underneath; the hands hang from the wrists
		var toe := (g[8 + 2 * k] as Transform3D).basis.z.normalized().dot(dn); _turn(27 + 4 * k, Quaternion(Vector3.RIGHT, 0.42 + 0.72 * clampf(toe, 0.0, 1.0)), e); _turn(10 + 9 * k, Quaternion(Vector3(0, -0.864, 0.503) * (1.0 - 2.0 * k), 0.30), e)
	sk.set_bone_global_pose(0, g[0]); var a: Quaternion = (g[0] as Transform3D).basis.get_rotation_quaternion(); var c: Quaternion = (g[1] as Transform3D).basis.get_rotation_quaternion(); var rel := a.inverse() * c; if rel.w < 0.0: rel = -rel
	_turn(1, Quaternion().slerp(rel, 0.33), e); _turn(2, Quaternion().slerp(rel, 0.34), e); sk.set_bone_global_pose(3, g[1])
	var nk := c.inverse() * (g[2] as Transform3D).basis.get_rotation_quaternion(); if nk.w < 0.0: nk = -nk
	_turn(4, Quaternion().slerp(nk, 0.5), e)
	for i in range(2, PIECE.size()): var b: int = PIECE[i][0]; sk.set_bone_pose_rotation(b, (sk.get_bone_global_pose(sk.get_bone_parent(b)).basis.get_rotation_quaternion().inverse() * (g[i] as Transform3D).basis.get_rotation_quaternion()).normalized())
	if rig.drapes: rig.drape(0.03)
func clear_bodies() -> void:
	for j in joints: j.queue_free()
	for b in parts: b.queue_free()
	joints.clear(); parts.clear()
## Keeps the final pose in the skeleton itself, so that nothing has to run for a body on the ground
func bake() -> void:
	rig.halt()          # whatever they were doing when they fell must not go on: it would stand them up again
	var inv := sk.global_transform.affine_inverse(); var G := []
	for b in parts: G.append(inv * b.global_transform)
	_pose(G)
	clear_bodies(); queue_free()
## Starts a clip that begins on the ground so that the body stays where it lies: hips at hip, head towards hd
static func lay(who: Node3D, clip: String, hip: Vector3, hd: Vector3) -> void:
	var r: Rig = who.rig; var k := r.sk; r.transform = Transform3D(); r.play(clip, 0.0, 1.0, true); r.pose(); var p0 := k.get_bone_global_pose(0).origin; var h0 := k.get_bone_global_pose(5).origin - p0; var y := atan2(hd.x, hd.z) - atan2(h0.x, h0.z); who.yaw = y; who.want = y; who.rotation.y = y
	var o := hip - Basis(Vector3.UP, y) * Vector3(p0.x, 0, p0.z); var sp := who.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(hip + Vector3(0, 0.6, 0), hip - Vector3(0, 2, 0), 1)); who.ground = sp.position.y if sp.size() else hip.y - 0.1; who.global_position = Vector3(o.x, who.ground, o.z); who.reset_physics_interpolation(); r.anew()
## A boot or a bullet for somebody who is still falling or lying there limp
func kick(at: Vector3, push: Vector3) -> void:
	var b: RigidBody3D = null; var bd := 1e9
	for q in parts: var d := q.global_position.distance_to(at); if d < bd: bd = d; b = q
	if b: b.apply_impulse(push * minf(b.mass, 9.0), at - b.global_position); rest_t = 0.0
## Turns the resting pose into the start of whatever comes next: getting up, holding the wound, crawling
func rise() -> void:
	var up := parts[1].global_basis.z.y > 0.0; var hip := parts[0].global_position; var hd := parts[2].global_position - hip; var clip := "up_back" if up else "up_front"
	if ped is Ped: clip = ped.down_clip(up)
	else: ped.act = "up"; ped.act_t = Rig.length(clip) - 0.15
	var inv := sk.global_transform.affine_inverse(); var g := []
	for b in parts: g.append(inv * b.global_transform)
	_pose(g); _keep(); clear_bodies(); lay(ped, clip, hip, hd); _melt(0.45)
## Every bone as it is now, the hips in the world: what comes next grows out of it
func _keep() -> void:
	from = {r = [], w = sk.global_transform * sk.get_bone_global_pose(0)}
	for i in sk.get_bone_count(): from.r.append(sk.get_bone_pose_rotation(i))
func _melt(secs: float) -> void:
	var x := sk.global_transform.affine_inverse() * (from.w as Transform3D); from.d = x.origin - sk.get_bone_pose_position(0); from.r[0] = x.basis.get_rotation_quaternion(); from.o = []
	for i in from.r.size(): var o: Quaternion = ((from.r[i] as Quaternion) * sk.get_bone_pose_rotation(i).inverse()).normalized(); from.o.append(o if o.w >= 0.0 else -o)
	blend = 1.0; create_tween().tween_property(self, "blend", 0.0, secs).finished.connect(queue_free)
## From one thing on the ground to the next (from holding the wound to getting up): hips and head stay where they are
static func change(who: Node3D, clip: String) -> void:
	var d := Ragdoll.new(); d.ped = who; d.rig = who.rig; d.sk = who.rig.sk; d.live = false; d.sk.add_child(d); d._keep(); var h := d.rig.bone("pelvis").origin; lay(who, clip, h, d.rig.bone("head").origin - h); d._melt(0.40)
## The end of a take that has carried somebody away from where he lay: his place is now the one under his hips and he faces where they face. Nothing in the picture moves
static func arrive(who: Node3D) -> void:
	var r: Rig = who.rig
	if r.core == null: return
	var q: Vector3 = r.core.settle(r.k); var a := who.global_position + Vector3(0, 0.7, 0); var d := Vector3(q.x - a.x, 0, q.y - a.z)
	if d.length() > 0.02:
		var h := Game.ray(a, a + d + d.normalized() * 0.28, 1 | 2 | 8)
		if h.size(): d = d.normalized() * maxf(Vector2(h.position.x - a.x, h.position.z - a.z).length() - 0.28, 0.0)
	who.global_position += d; who.yaw = q.z; who.want = q.z; who.rotation.y = q.z; who.reset_physics_interpolation()
	if who is Player: who.carry -= d
