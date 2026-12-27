class_name Ragdoll extends SkeletonModifier3D
## A limp body: eleven rigid pieces joined at the real joints. When it comes to rest a corpse is frozen in place and
## a living person blends into the matching get-up animation.
const PIECE := [[0, 3, 0.13, 14.0], [3, 4, 0.15, 21.0], [5, -1, 0.11, 5.0], [8, 9, 0.052, 2.4], [9, 10, 0.045, 1.8], [17, 18, 0.052, 2.4], [18, 19, 0.045, 1.8], [25, 26, 0.082, 8.0], [26, 27, 0.06, 4.6], [29, 30, 0.082, 8.0], [30, 31, 0.06, 4.6]]
const LINK := [[1, 0, 0], [2, 1, 1], [3, 1, 2], [4, 3, 3], [5, 1, 2], [6, 5, 4], [7, 0, 5], [8, 7, 6], [9, 0, 5], [10, 9, 6]]      # child, parent, joint style
var ped: Node3D; var rig: Rig; var sk: Skeleton3D; var parts: Array[RigidBody3D] = []; var joints: Array[Node] = []; var t := 0.0; var rest_t := 0.0; var live := true; var from := {}; var blend := 0.0; var on_rest := Callable()
func start(p, r: Rig, vel: Vector3, push: Vector3) -> void:
	ped = p; rig = r; sk = r.sk; sk.add_child(self); var world := Game.world; var spin := Vector3(push.z, randf_range(-1, 1) * push.length() * 0.3, -push.x) * 0.55
	for q in PIECE:
		var b := RigidBody3D.new(); b.collision_layer = 32; b.collision_mask = 1 | 2 | 8; b.mass = q[3]; b.angular_damp = 2.2; b.linear_damp = 0.12; b.continuous_cd = true; var pm := PhysicsMaterial.new(); pm.friction = 0.85; pm.bounce = 0.02; b.physics_material_override = pm; var c := CollisionShape3D.new(); var o := sk.get_bone_global_rest(q[0]).origin; var e := sk.get_bone_global_rest(q[1]).origin if q[1] >= 0 else o + Vector3(0, 0.16, 0.02); var d := e - o
		if q[0] == 5: var s := SphereShape3D.new(); s.radius = 0.115; c.shape = s; c.position = Vector3(0, 0.085, 0.02)
		else:
			var s := CapsuleShape3D.new(); s.radius = q[2]; s.height = maxf(d.length() * 0.96 + (0.06 if q[0] in [26, 30] else 0.0), q[2] * 2.05); c.shape = s; c.position = d * 0.5; var y := d.normalized(); var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized(); c.basis = Basis(x, y, x.cross(y))
			if q[0] in [0, 3]: c.basis = Basis(Vector3.UP, Vector3.RIGHT, Vector3.FORWARD); s.height = 0.36 if q[0] == 0 else 0.40; c.position = Vector3(0, 0.02 if q[0] == 0 else 0.10, 0.0)
		b.add_child(c); world.add_child(b); b.global_transform = (sk.global_transform * sk.get_bone_global_pose(q[0])).orthonormalized(); b.reset_physics_interpolation(); var h: float = b.global_position.y - ped.global_position.y; b.linear_velocity = vel + push * (0.55 + 0.5 * clampf(h / 1.4, 0, 1)); b.angular_velocity = spin.limit_length(7.0); b.set_meta("ped", p); parts.append(b)
	for l in LINK:
		var b := parts[l[0]]; var a := parts[l[1]]; var j: Joint3D; var bn: int = PIECE[l[0]][0]; var ab: int = PIECE[l[1]][0]; var qr := (a.global_basis.inverse() * b.global_basis).get_rotation_quaternion(); q0.append(qr); var real := b.global_transform
		if l[2] in [3, 4, 6]:
			var ax := Vector3.RIGHT if l[2] == 6 else (Vector3(0, -0.86, 0.5) if l[2] == 3 else Vector3(0, 0.86, -0.5)); var th := wrapf(2.0 * atan2(Vector3(qr.x, qr.y, qr.z).dot(ax), qr.w), -PI, PI); var h := HingeJoint3D.new(); h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true); h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, -th - 0.02); h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, maxf(2.35 - th, 0.05)); j = h; world.add_child(j); var z := (a.global_basis * ax).normalized(); var x := z.cross(Vector3.UP if absf(z.y) < 0.9 else Vector3.RIGHT).normalized(); j.global_transform = Transform3D(Basis(x, z.cross(x), z), b.global_position)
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
## Muscle tone. Whoever falls stiffens for a moment in the pose they had, the living then pull in arms and legs and curl up a little; after that the body is limp.
## Works on turning speeds instead of forces, so it can never shake itself up.
const CURL := [[Vector3.RIGHT, 0.30], [Vector3.RIGHT, 0.35], [Vector3(0.5, -0.4, 0.77), 0.9], [Vector3(0, -0.864, 0.503), 1.45], [Vector3(0.5, 0.4, -0.77), 0.9], [Vector3(0, 0.864, -0.503), 1.45], [Vector3.LEFT, 0.75], [Vector3.RIGHT, 1.05], [Vector3.LEFT, 0.55], [Vector3.RIGHT, 0.85]]
var q0: Array[Quaternion] = []
func _muscles() -> void:
	var alive: bool = ped.state != Ped.DEAD; var hold := (1.0 - smoothstep(0.10, 0.55, t)) * (0.42 if alive else 0.20); var curl := smoothstep(0.15, 0.5, t) * (1.0 - smoothstep(1.1, 1.9, t)) * 0.16 if alive else 0.0; var k := maxf(hold, curl)
	if k < 0.01: return
	for i in LINK.size():
		var b := parts[LINK[i][0]]; var a := parts[LINK[i][1]]; var goal := q0[i]
		if curl > 0.0: goal = goal.slerp(Quaternion((CURL[i][0] as Vector3).normalized(), CURL[i][1]), curl / maxf(hold + curl, 0.001))
		var e := (goal * (a.global_basis.inverse() * b.global_basis).get_rotation_quaternion().inverse()).normalized(); if e.w < 0.0: e = -e
		var ang := e.get_angle(); var turn := a.global_basis * e.get_axis() * ang * 9.0 if ang > 0.01 else Vector3.ZERO
		b.angular_velocity = b.angular_velocity.lerp(a.angular_velocity + turn.limit_length(9.0), k)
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
	rest_t = rest_t + dt if m < 0.09 else 0.0; var p := parts[0].global_position; ped.global_position = Vector3(p.x, ped.global_position.y, p.z) if absf(ped.global_position.y - p.y) < 0.6 else p - Vector3(0, 0.1, 0)
	if p.y < -1.2: for b in parts: b.gravity_scale = 0.12; b.linear_damp = 2.5
	if rest_t > (0.7 if ped.state != Ped.DEAD else 1.0) or t > 7.0: _settle()
func _settle() -> void:
	live = false; ped.global_position = parts[0].global_position; ped.ground = ped.global_position.y - 0.1; ped.reset_physics_interpolation()
	if on_rest.is_valid(): on_rest.call(self)
func _process_modification_with_delta(_d: float) -> void:
	if parts.size():
		var inv := sk.global_transform.affine_inverse(); var g := []
		for b in parts: g.append(inv * b.get_global_transform_interpolated())
		_pose(g)
	elif blend > 0.0:
		var e := blend * blend * (3.0 - 2.0 * blend)
		for i in from.r.size(): sk.set_bone_pose_rotation(i, sk.get_bone_pose_rotation(i).slerp(from.r[i], e))
		sk.set_bone_pose_position(0, sk.get_bone_pose_position(0).lerp(from.p, e))
## Puts the skeleton where the pieces are. Only the trunk takes its place from them, everything else just turns about its joint: nothing is ever stretched.
func _pose(g: Array) -> void:
	for i in [10, 19, 27, 31, 7, 16]: sk.set_bone_pose_rotation(i, Quaternion())
	sk.set_bone_global_pose(0, g[0]); var a: Quaternion = (g[0] as Transform3D).basis.get_rotation_quaternion(); var c: Quaternion = (g[1] as Transform3D).basis.get_rotation_quaternion(); var rel := a.inverse() * c; if rel.w < 0.0: rel = -rel
	sk.set_bone_pose_rotation(1, Quaternion().slerp(rel, 0.33)); sk.set_bone_pose_rotation(2, Quaternion().slerp(rel, 0.34)); sk.set_bone_global_pose(3, g[1])
	var nk := c.inverse() * (g[2] as Transform3D).basis.get_rotation_quaternion(); if nk.w < 0.0: nk = -nk
	sk.set_bone_pose_rotation(4, Quaternion().slerp(nk, 0.5))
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
	var o := hip - Basis(Vector3.UP, y) * Vector3(p0.x, 0, p0.z); var sp := who.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(hip + Vector3(0, 0.6, 0), hip - Vector3(0, 2, 0), 1)); who.ground = sp.position.y if sp.size() else hip.y - 0.1; who.global_position = Vector3(o.x, who.ground, o.z); who.reset_physics_interpolation()
## A boot or a bullet for somebody who is still falling or lying there limp
func kick(at: Vector3, push: Vector3) -> void:
	var b: RigidBody3D = null; var bd := 1e9
	for q in parts: var d := q.global_position.distance_to(at); if d < bd: bd = d; b = q
	if b: b.apply_impulse(push * minf(b.mass, 9.0), at - b.global_position); rest_t = 0.0
## Turns the resting pose into the start of whatever comes next: getting up, holding the wound, crawling
func rise() -> void:
	var up := parts[1].global_basis.z.y > 0.0; var hip := parts[0].global_position; var hd := parts[2].global_position - hip; var w := []; var clip := "up_back" if up else "up_front"
	for q in PIECE.size(): w.append(parts[q].global_transform)
	if ped is Ped: clip = ped.down_clip(up)
	else: ped.act = "up"; ped.act_t = Rig.length(clip) - 0.15
	clear_bodies(); lay(ped, clip, hip, hd); var inv := (ped.global_transform * Transform3D(Basis(), Vector3(0, Rig.SOLE, 0))).affine_inverse(); var g := {}
	for q in PIECE.size(): g[PIECE[q][0]] = (inv * (w[q] as Transform3D)).basis.get_rotation_quaternion()
	from = {r = [], p = inv * hip}; var glob := []; var par: Array = Rig.skel.parents
	for i in par.size():
		var pg: Quaternion = glob[int(par[i])] if int(par[i]) >= 0 else Quaternion(); var me: Quaternion = g.get(i, pg); glob.append(me); from.r.append(pg.inverse() * me)
	blend = 1.0; create_tween().tween_property(self, "blend", 0.0, 0.45).finished.connect(queue_free)
