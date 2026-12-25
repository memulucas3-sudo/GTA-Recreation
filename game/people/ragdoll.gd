class_name Ragdoll extends SkeletonModifier3D
## A limp body: eleven rigid pieces joined at the real joints. When it comes to rest a corpse is frozen in place and
## a living person blends into the matching get-up animation.
const PIECE := [[0, 3, 0.13, 14.0], [3, 4, 0.15, 21.0], [5, -1, 0.11, 5.0], [8, 9, 0.052, 2.4], [9, 10, 0.045, 1.8], [17, 18, 0.052, 2.4], [18, 19, 0.045, 1.8], [25, 26, 0.082, 8.0], [26, 27, 0.06, 4.6], [29, 30, 0.082, 8.0], [30, 31, 0.06, 4.6]]
const LINK := [[1, 0, 0], [2, 1, 1], [3, 1, 2], [4, 3, 3], [5, 1, 2], [6, 5, 4], [7, 0, 5], [8, 7, 6], [9, 0, 5], [10, 9, 6]]      # child, parent, joint style
var ped: Node3D; var rig: Rig; var sk: Skeleton3D; var parts: Array[RigidBody3D] = []; var joints: Array[Node] = []; var t := 0.0; var rest_t := 0.0; var live := true; var from := {}; var blend := 0.0; var on_rest := Callable()
func start(p, r: Rig, vel: Vector3, push: Vector3) -> void:
	ped = p; rig = r; sk = r.sk; sk.add_child(self); var world := Game.world; var spin := Vector3(push.z, randf_range(-1, 1) * push.length() * 0.3, -push.x) * 0.55
	for q in PIECE:
		var b := RigidBody3D.new(); b.collision_layer = 32; b.collision_mask = 1 | 2 | 8; b.mass = q[3]; b.angular_damp = 2.2; b.linear_damp = 0.12; b.continuous_cd = false; var pm := PhysicsMaterial.new(); pm.friction = 0.85; pm.bounce = 0.02; b.physics_material_override = pm; var c := CollisionShape3D.new(); var o := sk.get_bone_global_rest(q[0]).origin; var e := sk.get_bone_global_rest(q[1]).origin if q[1] >= 0 else o + Vector3(0, 0.16, 0.02); var d := e - o
		if q[0] == 5: var s := SphereShape3D.new(); s.radius = 0.115; c.shape = s; c.position = Vector3(0, 0.085, 0.02)
		else:
			var s := CapsuleShape3D.new(); s.radius = q[2]; s.height = maxf(d.length() * 0.96 + (0.06 if q[0] in [26, 30] else 0.0), q[2] * 2.05); c.shape = s; c.position = d * 0.5; var y := d.normalized(); var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized(); c.basis = Basis(x, y, x.cross(y))
			if q[0] in [0, 3]: c.basis = Basis(Vector3.UP, Vector3.RIGHT, Vector3.FORWARD); s.height = 0.36 if q[0] == 0 else 0.40; c.position = Vector3(0, 0.02 if q[0] == 0 else 0.10, 0.0)
		b.add_child(c); world.add_child(b); b.global_transform = (sk.global_transform * sk.get_bone_global_pose(q[0])).orthonormalized(); b.reset_physics_interpolation(); var h: float = b.global_position.y - ped.global_position.y; b.linear_velocity = vel + push * (0.55 + 0.5 * clampf(h / 1.4, 0, 1)); b.angular_velocity = spin.limit_length(7.0); b.set_meta("ped", p); parts.append(b)
	for l in LINK:
		var b := parts[l[0]]; var a := parts[l[1]]; var j: Joint3D; var bn: int = PIECE[l[0]][0]; var ab: int = PIECE[l[1]][0]; var qr := (a.global_basis.inverse() * b.global_basis).get_rotation_quaternion()
		if l[2] in [3, 4, 6]:
			var ax := Vector3.RIGHT if l[2] == 6 else (Vector3(0, -0.86, 0.5) if l[2] == 3 else Vector3(0, 0.86, -0.5)); var th := wrapf(2.0 * atan2(Vector3(qr.x, qr.y, qr.z).dot(ax), qr.w), -PI, PI); var h := HingeJoint3D.new(); h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true); h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, -th - 0.02); h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, maxf(2.35 - th, 0.05)); j = h; world.add_child(j); var z := (a.global_basis * ax).normalized(); var x := z.cross(Vector3.UP if absf(z.y) < 0.9 else Vector3.RIGHT).normalized(); j.global_transform = Transform3D(Basis(x, z.cross(x), z), b.global_position)
		else:
			var c := ConeTwistJoint3D.new(); var sw: float = [0.5, 0.6, 1.25, 0, 0, 1.0][l[2]]; c.set_param(ConeTwistJoint3D.PARAM_SWING_SPAN, sw); c.set_param(ConeTwistJoint3D.PARAM_TWIST_SPAN, [0.3, 0.6, 0.8, 0, 0, 0.5][l[2]]); j = c; world.add_child(j); var e := sk.get_bone_global_rest(PIECE[l[0]][1]).origin - sk.get_bone_global_rest(bn).origin if PIECE[l[0]][1] >= 0 else Vector3.UP; var x := (b.global_basis * e).normalized(); var y := x.cross(Vector3.FORWARD if absf(x.z) < 0.9 else Vector3.RIGHT).normalized(); j.global_transform = Transform3D(Basis(x, y, x.cross(y)), b.global_position)
		j.exclude_nodes_from_collision = true; j.node_a = j.get_path_to(a); j.node_b = j.get_path_to(b); joints.append(j)
	_unsink(1.1, true)
## The streets only stop what comes from above: a limb that starts or slips below the surface would pull the whole body through it.
## Every piece found under the ground goes back on top.
func _unsink(reach: float, all := false) -> void:
	var sp := ped.get_world_3d().direct_space_state; var up := 0.0
	for i in parts.size():
		var b := parts[i]; var r: float = PIECE[i][2]; var e := sk.get_bone_global_rest(PIECE[i][1]).origin - sk.get_bone_global_rest(PIECE[i][0]).origin if PIECE[i][1] >= 0 else Vector3(0, 0.08, 0)
		for p: Vector3 in [b.global_position, b.global_transform * e]:
			var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, reach, 0), p - Vector3(0, r * 0.6, 0), 1))
			if h.is_empty(): continue
			var d: float = h.position.y + r * 0.95 - p.y
			if d <= 0.0: continue
			if all: up = maxf(up, d)
			elif d > r * 0.8 and sp.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3(0, 0.7, 0), 2)).is_empty(): b.global_position.y += d; b.linear_velocity.y = maxf(b.linear_velocity.y, 0.0); b.reset_physics_interpolation()
	if up > 0.0: for b in parts: b.global_position.y += up + 0.01; b.reset_physics_interpolation()
func hips() -> Vector3: return parts[0].global_position if parts.size() else rig.global_position
func _physics_process(dt: float) -> void:
	if not live: return
	t += dt; var m := 0.0; _unsink(0.55)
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
		sk.set_bone_global_pose(0, g[0]); var rel: Quaternion = ((g[0] as Transform3D).basis.inverse() * (g[1] as Transform3D).basis).get_rotation_quaternion(); sk.set_bone_pose_rotation(1, Quaternion().slerp(rel, 0.33)); sk.set_bone_pose_rotation(2, Quaternion().slerp(rel, 0.34)); sk.set_bone_global_pose(3, g[1]); var nk: Quaternion = ((g[1] as Transform3D).basis.inverse() * (g[2] as Transform3D).basis).get_rotation_quaternion(); sk.set_bone_pose_rotation(4, Quaternion().slerp(nk, 0.5))
		for i in range(2, PIECE.size()): sk.set_bone_global_pose(PIECE[i][0], g[i])
		for i in [10, 19, 27, 31, 7, 16]: sk.set_bone_pose_rotation(i, Quaternion())
	elif blend > 0.0:
		var e := blend * blend * (3.0 - 2.0 * blend)
		for i in from.r.size(): sk.set_bone_pose_rotation(i, sk.get_bone_pose_rotation(i).slerp(from.r[i], e))
		sk.set_bone_pose_position(0, sk.get_bone_pose_position(0).lerp(from.p, e))
func clear_bodies() -> void:
	for j in joints: j.queue_free()
	for b in parts: b.queue_free()
	joints.clear(); parts.clear()
## Keeps the final pose in the skeleton itself, so that nothing has to run for a body on the ground
func bake() -> void:
	var inv := sk.global_transform.affine_inverse(); var G := []
	for b in parts: G.append(inv * b.global_transform)
	sk.set_bone_global_pose(0, G[0]); sk.set_bone_pose_rotation(1, Quaternion()); sk.set_bone_pose_rotation(2, Quaternion()); sk.set_bone_global_pose(3, G[1])
	for i in range(2, PIECE.size()): sk.set_bone_global_pose(PIECE[i][0], G[i])
	clear_bodies(); queue_free()
## Starts a clip that begins on the ground so that the body stays where it lies: hips at hip, head towards hd
static func lay(who: Node3D, clip: String, hip: Vector3, hd: Vector3) -> void:
	var r: Rig = who.rig; var k := r.sk; r.transform = Transform3D(); r.play(clip, 0.0, 1.0, true); r.ap.advance(0.0); var p0 := k.get_bone_global_pose(0).origin; var h0 := k.get_bone_global_pose(5).origin - p0; var y := atan2(hd.x, hd.z) - atan2(h0.x, h0.z); who.yaw = y; who.want = y; who.rotation.y = y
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
	for i in sk.get_bone_count():
		var pg: Quaternion = glob[int(par[i])] if int(par[i]) >= 0 else Quaternion(); var me: Quaternion = g.get(i, pg); glob.append(me); from.r.append(pg.inverse() * me)
	blend = 1.0; create_tween().tween_property(self, "blend", 0.0, 0.45).finished.connect(queue_free)
