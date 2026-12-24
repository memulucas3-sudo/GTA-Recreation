class_name RigMod extends SkeletonModifier3D
## Upper-body layer: blends spine, arms and head from a second player over the base pose. When `lock` is on the torso keeps
## its own facing no matter what the hips do, so aim stays steady while walking.
var rig: Rig; var s2: Skeleton3D; var ap: AnimationPlayer; var root: Node3D; var clip := ""; var pace := 1.0; var w := 0.0; var want := 0.0; var fade := 0.18; var lock := true; var pitch := 0.0; var sweep := false; var kick := 0.0; var kick_up := 0.0
var gaze := Vector3.INF; var gz := Vector2.ZERO; var talk := 0.0; var jaw := 0.0; var lean := 0.0; var steer := 0.0; var slump := 0.0; var twist := 0.0; var grip := Transform3D(); var ik := 0.0; var ik_on := false
var jo := Vector3.ZERO; var jv := Vector3.ZERO; var jh := Vector3.ZERO; var jw := Vector3.ZERO
## A blow goes through head and back like through a spring. d = direction of the blow as the body sees it (x left, z front), k = strength about 1; low = into the belly
func jolt(d: Vector3, k := 1.0, low := false) -> void:
	var r := Vector3(d.z, d.x * 0.9, -d.x * 0.7) * k
	if low: jv += r * 5.0; jw += Vector3(-r.x * 6.0, r.y * 4.0, r.z * 4.0)
	else: jw += r * 15.0; jv += r * 5.5
## Keeps the pose of this moment where it is in the world and lets it melt into whatever plays next, even if the person is turned or moved in between
var melt_t := 0.0; var melt_n := 1.0; var melt_r: Array[Quaternion] = []; var melt_x := Transform3D()
func melt(secs := 0.4) -> void:
	var s := rig.sk; melt_r.clear(); melt_t = secs; melt_n = secs; melt_x = s.global_transform * s.get_bone_global_pose(0)
	for i in s.get_bone_count(): melt_r.append(s.get_bone_pose_rotation(i))
const HOLDS := ["raimp", "raim", "rshoot", "tubep", "carry"]
func build() -> void:
	root = Node3D.new(); root.name = "Upper"; rig.add_child(root); s2 = Rig.skeleton(rig.female); s2.name = "Skel"; s2.visible = false; root.add_child(s2); ap = AnimationPlayer.new(); ap.add_animation_library("", Rig.lib); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; root.add_child(ap); ap.root_node = NodePath(".."); influence = 1.0
func play(c: String, fd := 0.18, lk := true, speed := 1.0, restart := false) -> void:
	if c != clip or restart: ap.play(c, 0.0 if w < 0.05 else fd); if restart: ap.seek(0.0)
	clip = c; pace = speed * float(Rig.info[c][2]); fade = fd; lock = lk; want = 1.0; sweep = false
## Pose from a sweep clip: x in -1..1
func pose(c: String, x: float, fd := 0.18, lk := true) -> void:
	if c != clip: ap.play(c, 0.0 if w < 0.05 else fd)
	clip = c; pace = 0.0; fade = fd; lock = lk; want = 1.0; sweep = true; ap.seek((clampf(x, -1, 1) * 0.5 + 0.5) * ap.current_animation_length, false)
func stop(fd := 0.2) -> void: want = 0.0; fade = fd
func done() -> bool: return w < 0.01 or not ap.is_playing() or ap.current_animation_position >= ap.current_animation_length - 0.02
func spring(dt: float) -> void:
	if jo.length_squared() + jv.length_squared() + jh.length_squared() + jw.length_squared() > 1e-5:
		var h := minf(dt, 0.033) * 0.5
		for i in 2: jv += (-jo * 170.0 - jv * 11.0) * h; jo = (jo + jv * h).limit_length(0.62); jw += (-(jh - jo * 0.6) * 230.0 - jw * 11.0) * h; jh = (jh + jw * h).limit_length(0.95)
	else: jo = Vector3.ZERO; jv = Vector3.ZERO; jh = Vector3.ZERO; jw = Vector3.ZERO
	if melt_t > 0.0: melt_t -= dt; if melt_t <= 0.0: melt_r.clear()
func step(dt: float) -> void:
	spring(dt)
	w = move_toward(w, want, dt / maxf(fade, 0.01))
	if w > 0.0: ap.advance(dt * pace if not sweep else 0.0001)
	elif clip != "": clip = ""
	ik = move_toward(ik, 1.0 if ik_on and clip in HOLDS and want > 0.5 else 0.0, dt * 6.0); kick = lerpf(kick, 0.0, 1.0 - exp(-14.0 * dt)); kick_up = lerpf(kick_up, 0.0, 1.0 - exp(-9.0 * dt)); jaw = lerpf(jaw, talk, 1.0 - exp(-22.0 * dt)); var g := Vector2.ZERO
	if gaze != Vector3.INF:
		var h := rig.sk.global_transform * rig.sk.get_bone_global_pose(5).origin; var d := (rig.global_basis.inverse() * (gaze - h)); var yaw := atan2(d.x, d.z); if absf(yaw) < 1.9: g = Vector2(clampf(yaw, -1.15, 1.15), clampf(-atan2(d.y, Vector2(d.x, d.z).length()), -0.6, 0.6))
	gz = gz.lerp(g, 1.0 - exp(-7.0 * dt))
func _process_modification_with_delta(_d: float) -> void:
	var s := get_skeleton()
	if s == null: return
	if melt_t > 0.0 and melt_r.size():
		var u := melt_t / melt_n; var m := u * u * (3.0 - 2.0 * u); var x := s.global_transform.affine_inverse() * melt_x
		s.set_bone_pose_position(0, s.get_bone_pose_position(0).lerp(x.origin, m)); s.set_bone_pose_rotation(0, s.get_bone_pose_rotation(0).slerp(x.basis.get_rotation_quaternion(), m))
		for i in range(1, melt_r.size()): s.set_bone_pose_rotation(i, s.get_bone_pose_rotation(i).slerp(melt_r[i], m))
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
