class_name RigMod extends SkeletonModifier3D
## Upper-body layer: blends spine, arms and head from a second player over the base pose. When `lock` is on the torso keeps
## its own facing no matter what the hips do, so aim stays steady while walking.
## With the motion core (rig.core) all of it happens there: this node only keeps the settings and passes them on.
var core: Object; var k := -1
var rig: Rig; var s2: Skeleton3D; var ap: AnimationPlayer; var root: Node3D; var clip := ""; var pace := 1.0; var want := 0.0; var fade := 0.18; var lock := true; var pitch := 0.0; var sweep := false
var w := 0.0:
	get: return float(core.up_get(k, 0)) if core else w
	set(v):
		w = v
		if core: core.up_set(k, 0, v); if v <= 0.0: core.up_stop(k, 0.01)
var kick := 0.0:
	set(v):
		kick = v
		if core: core.put(k, Moves.KICK, v)
var kick_up := 0.0:
	set(v):
		kick_up = v
		if core: core.put(k, Moves.KICKUP, v)
var gaze := Vector3.INF; var gz := Vector2.ZERO; var talk := 0.0; var jaw := 0.0; var lean := 0.0; var steer := 0.0; var slump := 0.0; var twist := 0.0; var grip := Transform3D(); var ik := 0.0; var ik_on := false
var jo := Vector3.ZERO; var jv := Vector3.ZERO; var jh := Vector3.ZERO; var jw := Vector3.ZERO
## A blow goes through head and back like through a spring. d = direction of the blow as the body sees it (x left, z front), k = strength about 1; low = into the belly
func jolt(d: Vector3, hard := 1.0, low := false) -> void:
	if rig.life and hard > 0.35: rig.life.flinch(); rig.life.mood("mad", minf(0.4 + hard * 0.6, 1.0), 0.5)
	if core: core.jolt(k, d, hard, low); return
	var r := Vector3(d.z, d.x * 0.9, -d.x * 0.7) * hard
	if low: jv += r * 5.0; jw += Vector3(-r.x * 6.0, r.y * 4.0, r.z * 4.0)
	else: jw += r * 15.0; jv += r * 5.5
## Keeps the pose of this moment where it is in the world and lets it melt into whatever plays next, even if the person is turned or moved in between
var melt_t := 0.0; var melt_n := 1.0; var melt_r: Array[Quaternion] = []; var melt_x := Transform3D()
func melt(secs := 0.4) -> void:
	var s := rig.sk; melt_r.clear(); melt_t = secs; melt_n = secs; melt_x = s.global_transform * s.get_bone_global_pose(0)
	for i in s.get_bone_count(): melt_r.append(s.get_bone_pose_rotation(i))
	rig.melting = core != null
## Hands the kept pose to the core, seen from where the figure is now, and starts what is playing out of it
func pour() -> void:
	if rig.stands: rig.position.x = 0.0; rig.position.z = 0.0; rig.rotation = Vector3.ZERO
	var s := rig.sk; var x := s.global_transform.affine_inverse() * melt_x; rig.melting = false; s.set_bone_pose_position(0, x.origin); s.set_bone_pose_rotation(0, x.basis.orthonormalized().get_rotation_quaternion())
	for i in range(1, melt_r.size()): s.set_bone_pose_rotation(i, melt_r[i])
	core.grab(k, s); core.play(k, core.clip(k), melt_n, rig.pace, true)
## Feet on the ground they really stand on. Two rays a tick look under the ankles; the hips sink to the lower foot and the knees do the rest
var legs := 0.0; var foot := [0.0, 0.0]; var hip := 0.0; var nrm: Array[Vector3] = [Vector3.UP, Vector3.UP]
func plant(dt: float, on: bool, y0: float) -> void:
	legs = move_toward(legs, 1.0 if on else 0.0, dt * (5.0 if on else 10.0))
	if legs <= 0.0:
		foot = [0.0, 0.0]; hip = 0.0
		if core: core.feet(k, 0.0, 0.0, 0.0, Vector3.UP, Vector3.UP)
		return
	if core: _ground(y0); return
	var s := rig.sk; var sp: PhysicsDirectSpaceState3D = rig.get_world_3d().direct_space_state; var k := 1.0 - exp(-22.0 * dt)
	for i in 2:
		var p := s.global_transform * s.get_bone_global_pose(27 + 4 * i).origin; var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, y0 + 0.55, p.z), Vector3(p.x, y0 - 0.55, p.z), 1); var h := sp.intersect_ray(q); var t := 0.0; var n := Vector3.UP
		if h.size() and h.normal.y > 0.6: t = clampf(h.position.y - y0, -0.42, 0.42); n = h.normal
		foot[i] = lerpf(foot[i], t, k); nrm[i] = nrm[i].lerp(n, k).normalized()
	hip = lerpf(hip, minf(minf(foot[0], foot[1]), 0.0), 1.0 - exp(-13.0 * dt))
## Two rays a tick look under the ankles; the core does the rest
func _ground(y0: float) -> void:
	var x := rig.sk.global_transform; var sp: PhysicsDirectSpaceState3D = rig.get_world_3d().direct_space_state
	for i in 2:
		var p := x * (core.ankle(k, i) as Vector3); var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, y0 + 0.55, p.z), Vector3(p.x, y0 - 0.55, p.z), 1)); foot[i] = 0.0; nrm[i] = Vector3.UP
		if h.size() and h.normal.y > 0.6: foot[i] = clampf(h.position.y - y0, -0.42, 0.42); nrm[i] = h.normal
	core.feet(k, legs, foot[0], foot[1], nrm[0], nrm[1])
func _legs(s: Skeleton3D) -> void:
	var k := legs; if absf(foot[0]) + absf(foot[1]) + absf(hip) < 0.006 and nrm[0].y + nrm[1].y > 1.998: return
	var inv := s.global_basis.inverse().orthonormalized(); var g0 := [s.get_bone_global_pose(27), s.get_bone_global_pose(31)]; s.set_bone_pose_position(0, s.get_bone_pose_position(0) + Vector3(0, hip * k, 0))
	for i in 2:
		var b := 25 + 4 * i; var P := s.get_bone_global_pose(0); var u := s.get_bone_global_pose(b); var f := s.get_bone_global_pose(b + 1); var h: Transform3D = g0[i]; var S := u.origin; var E := f.origin; var W := s.get_bone_global_pose(b + 2).origin
		var up_ := clampf(1.0 - (h.origin.y - 0.10) / 0.22, 0.0, 1.0); var T := h.origin + Vector3(0, foot[i] * k, 0); var a := S.distance_to(E); var c := E.distance_to(W); var d := T - S; var l := clampf(d.length(), 0.2, (a + c) * 0.998); d = d.normalized(); T = S + d * l
		var pole := E - (S + W) * 0.5; pole -= d * pole.dot(d); pole = pole.normalized() if pole.length() > 0.012 else Vector3(0, 0, 1); var x := (a * a - c * c + l * l) / (2.0 * l); var E2 := S + d * x + pole * sqrt(maxf(a * a - x * x, 0.0))
		var qu := Quaternion((E - S).normalized(), (E2 - S).normalized()) * u.basis.get_rotation_quaternion(); var qf := Quaternion((W - E).normalized(), (T - E2).normalized()) * f.basis.get_rotation_quaternion(); var n: Vector3 = (inv * nrm[i]).normalized(); var qh := Quaternion(Vector3.UP, Vector3.UP.lerp(n, up_ * k).normalized()) * h.basis.get_rotation_quaternion()
		s.set_bone_pose_rotation(b, P.basis.get_rotation_quaternion().inverse() * qu); s.set_bone_pose_rotation(b + 1, qu.inverse() * qf); s.set_bone_pose_rotation(b + 2, qf.inverse() * qh)
const HOLDS := ["raimp", "raim", "rshoot", "tubep", "carry"]
func build() -> void:
	root = Node3D.new(); root.name = "Upper"; rig.add_child(root); s2 = Rig.skeleton(rig.female); s2.name = "Skel"; s2.visible = false; root.add_child(s2); ap = AnimationPlayer.new(); ap.add_animation_library("", Rig.lib); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; root.add_child(ap); ap.root_node = NodePath(".."); influence = 1.0
func play(c: String, fd := 0.18, lk := true, speed := 1.0, restart := false) -> void:
	if core: clip = c; want = 1.0; lock = lk; core.up_play(k, Moves.id[c], fd, lk, speed * float(Rig.info[c][2]), restart); return
	if c != clip or restart: ap.play(c, 0.0 if w < 0.05 else fd); if restart: ap.seek(0.0)
	clip = c; pace = speed * float(Rig.info[c][2]); fade = fd; lock = lk; want = 1.0; sweep = false
## Pose from a sweep clip: x in -1..1
func pose(c: String, x: float, fd := 0.18, lk := true) -> void:
	if core: clip = c; want = 1.0; lock = lk; core.up_pose(k, Moves.id[c], x, fd, lk); return
	if c != clip: ap.play(c, 0.0 if w < 0.05 else fd)
	clip = c; pace = 0.0; fade = fd; lock = lk; want = 1.0; sweep = true; ap.seek((clampf(x, -1, 1) * 0.5 + 0.5) * ap.current_animation_length, false)
func stop(fd := 0.2) -> void:
	want = 0.0; fade = fd
	if core: core.up_stop(k, fd)
func done() -> bool:
	if core: return core.up_get(k, 4) > 0.5
	return w < 0.01 or not ap.is_playing() or ap.current_animation_position >= ap.current_animation_length - 0.02
func spring(dt: float) -> void:
	if jo.length_squared() + jv.length_squared() + jh.length_squared() + jw.length_squared() > 1e-5:
		var h := minf(dt, 0.033) * 0.5
		for i in 2: jv += (-jo * 170.0 - jv * 11.0) * h; jo = (jo + jv * h).limit_length(0.62); jw += (-(jh - jo * 0.6) * 230.0 - jw * 11.0) * h; jh = (jh + jw * h).limit_length(0.95)
	else: jo = Vector3.ZERO; jv = Vector3.ZERO; jh = Vector3.ZERO; jw = Vector3.ZERO
	if melt_t > 0.0: melt_t -= dt; if melt_t <= 0.0: melt_r.clear()
var sent := [0.0, 0.0, 0.0, 0.0, 0.0]
func step(dt: float) -> void:
	if core: _pass(); return
	spring(dt)
	w = move_toward(w, want, dt / maxf(fade, 0.01))
	if w > 0.0: ap.advance(dt * pace if not sweep else 0.0001)
	elif clip != "": clip = ""
	ik = move_toward(ik, 1.0 if ik_on and clip in HOLDS and want > 0.5 else 0.0, dt * 6.0); kick = lerpf(kick, 0.0, 1.0 - exp(-14.0 * dt)); kick_up = lerpf(kick_up, 0.0, 1.0 - exp(-9.0 * dt)); jaw = lerpf(jaw, talk, 1.0 - exp(-22.0 * dt)); var g := Vector2.ZERO
	if gaze != Vector3.INF:
		var h := rig.sk.global_transform * rig.sk.get_bone_global_pose(5).origin; var d := (rig.global_basis.inverse() * (gaze - h)); var yaw := atan2(d.x, d.z); if absf(yaw) < 1.9: g = Vector2(clampf(yaw, -1.15, 1.15), clampf(-atan2(d.y, Vector2(d.x, d.z).length()), -0.6, 0.6))
	gz = gz.lerp(g, 1.0 - exp(-7.0 * dt))
func _pass() -> void:
	if rig.melting: pour()
	if want < 0.5 and clip != "" and core.up_get(k, 0) <= 0.0: clip = ""
	var v := [talk, lean, slump, twist, 1.0 if ik_on and clip in HOLDS else 0.0]
	for i in 5: if v[i] != sent[i]: sent[i] = v[i]; core.put(k, [Moves.TALK, Moves.LEAN, Moves.SLUMP, Moves.TWIST, Moves.IK][i], v[i])
	if ik_on: core.grip(k, grip)
	var on := gaze != Vector3.INF
	if on or looked: core.gaze(k, on, (gaze if rig.stands else rig.global_transform.affine_inverse() * gaze) if on else Vector3.ZERO); looked = on
var looked := false
func _process_modification_with_delta(_d: float) -> void:
	var s := get_skeleton()
	if s == null: return
	if melt_t > 0.0 and melt_r.size():
		var u := melt_t / melt_n; var m := u * u * (3.0 - 2.0 * u); var x := s.global_transform.affine_inverse() * melt_x
		s.set_bone_pose_position(0, s.get_bone_pose_position(0).lerp(x.origin, m)); s.set_bone_pose_rotation(0, s.get_bone_pose_rotation(0).slerp(x.basis.get_rotation_quaternion(), m))
		for i in range(1, melt_r.size()): s.set_bone_pose_rotation(i, s.get_bone_pose_rotation(i).slerp(melt_r[i], m))
	if legs > 0.0: _legs(s)
	if w > 0.001 and s2:
		var e := w * w * (3.0 - 2.0 * w)
		for b: int in Rig.UPPER:
			var q := s2.get_bone_pose_rotation(b)
			if b == 1 and lock: q = s.get_bone_pose_rotation(0).inverse() * s2.get_bone_pose_rotation(0) * q
			s.set_bone_pose_rotation(b, s.get_bone_pose_rotation(b).slerp(q, e) if e < 0.999 else q)
		if kick > 0.002 or kick_up > 0.002: s.set_bone_pose_rotation(3, Quaternion(Vector3.RIGHT, -kick * 0.10) * s.get_bone_pose_rotation(3)); s.set_bone_pose_rotation(18, Quaternion(Vector3.RIGHT, -kick_up * 0.28) * s.get_bone_pose_rotation(18))
	if absf(twist) > 0.01:
		for b in 3: s.set_bone_pose_rotation(b + 1, Quaternion(Vector3.UP, twist * w / 3.0) * s.get_bone_pose_rotation(b + 1))
	if ik > 0.01: _left_hand(s, ik * w)
	if slump > 0.01: s.set_bone_pose_rotation(1, Quaternion(Vector3.RIGHT, slump * 0.75) * s.get_bone_pose_rotation(1)); s.set_bone_pose_rotation(4, Quaternion(Vector3.RIGHT, slump * 0.8) * s.get_bone_pose_rotation(4))
	if absf(lean) > 0.01: s.set_bone_pose_rotation(1, Quaternion(Vector3.FORWARD, lean) * s.get_bone_pose_rotation(1))
	if absf(gz.x) + absf(gz.y) > 0.01: s.set_bone_pose_rotation(4, Quaternion(Vector3.UP, gz.x * 0.45) * Quaternion(Vector3.RIGHT, gz.y * 0.4) * s.get_bone_pose_rotation(4)); s.set_bone_pose_rotation(5, Quaternion(Vector3.UP, gz.x * 0.5) * Quaternion(Vector3.RIGHT, gz.y * 0.6) * s.get_bone_pose_rotation(5))
	if jo.length_squared() + jh.length_squared() > 1e-5:
		var a := jo.length(); var b := jh.length()
		if a > 0.002: var q := Quaternion(jo / a, a / 3.0); for i in [1, 2, 3]: s.set_bone_pose_rotation(i, q * s.get_bone_pose_rotation(i))
		if b > 0.002: var q := Quaternion(jh / b, b * 0.5); for i in [4, 5]: s.set_bone_pose_rotation(i, q * s.get_bone_pose_rotation(i))
	if jaw > 0.01: s.set_bone_pose_rotation(6, Quaternion(Vector3.RIGHT, jaw * 0.30) * s.get_bone_pose_rotation(6))
## Puts the left hand on a long gun: `grip` is the left wrist relative to the right hand
func _left_hand(s: Skeleton3D, k: float) -> void:
	var g := s.get_bone_global_pose(19) * grip; var c := s.get_bone_global_pose(7); var u := s.get_bone_global_pose(8); var f := s.get_bone_global_pose(9); var h := s.get_bone_global_pose(10); var S := u.origin; var E := f.origin; var W := h.origin; var a := S.distance_to(E); var b := E.distance_to(W); var T := W.lerp(g.origin, k); var d := T - S; var l := clampf(d.length(), 0.05, (a + b) * 0.998); d = d.normalized(); T = S + d * l
	var pole := E - S; pole = (pole - d * pole.dot(d)).normalized(); var x := (a * a - b * b + l * l) / (2.0 * l); var E2 := S + d * x + pole * sqrt(maxf(a * a - x * x, 0.0)); var qu := Quaternion((E - S).normalized(), (E2 - S).normalized()) * u.basis.get_rotation_quaternion(); var qf := Quaternion((W - E).normalized(), (T - E2).normalized()) * f.basis.get_rotation_quaternion(); var qh := h.basis.get_rotation_quaternion().slerp(g.basis.get_rotation_quaternion(), k)
	s.set_bone_pose_rotation(8, c.basis.get_rotation_quaternion().inverse() * qu); s.set_bone_pose_rotation(9, qu.inverse() * qf); s.set_bone_pose_rotation(10, qf.inverse() * qh)
