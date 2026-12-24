class_name RigMod extends SkeletonModifier3D
## Upper-body layer: blends spine, arms and head from a second player over the base pose. When `lock` is on the torso keeps
## its own facing no matter what the hips do, so aim stays steady while walking.
var rig: Rig; var s2: Skeleton3D; var ap: AnimationPlayer; var root: Node3D; var clip := ""; var pace := 1.0; var w := 0.0; var want := 0.0; var fade := 0.18; var lock := true; var pitch := 0.0; var sweep := false; var kick := 0.0; var kick_up := 0.0
var gaze := Vector3.INF; var gz := Vector2.ZERO; var talk := 0.0; var jaw := 0.0; var lean := 0.0; var steer := 0.0; var twist := 0.0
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
func step(dt: float) -> void:
	w = move_toward(w, want, dt / maxf(fade, 0.01))
	if w > 0.0: ap.advance(dt * pace if not sweep else 0.0001)
	elif clip != "": clip = ""
	kick = lerpf(kick, 0.0, 1.0 - exp(-14.0 * dt)); kick_up = lerpf(kick_up, 0.0, 1.0 - exp(-9.0 * dt)); jaw = lerpf(jaw, talk, 1.0 - exp(-22.0 * dt)); var g := Vector2.ZERO
	if gaze != Vector3.INF:
		var h := rig.sk.global_transform * rig.sk.get_bone_global_pose(5).origin; var d := (rig.global_basis.inverse() * (gaze - h)); var yaw := atan2(d.x, d.z); if absf(yaw) < 1.9: g = Vector2(clampf(yaw, -1.15, 1.15), clampf(-atan2(d.y, Vector2(d.x, d.z).length()), -0.6, 0.6))
	gz = gz.lerp(g, 1.0 - exp(-7.0 * dt))
func _process_modification_with_delta(_d: float) -> void:
	var s := get_skeleton()
	if s == null: return
	if w > 0.001 and s2:
		var e := w * w * (3.0 - 2.0 * w)
		for b: int in Rig.UPPER:
			var q := s2.get_bone_pose_rotation(b)
			if b == 1 and lock: q = s.get_bone_pose_rotation(0).inverse() * s2.get_bone_pose_rotation(0) * q
			s.set_bone_pose_rotation(b, s.get_bone_pose_rotation(b).slerp(q, e) if e < 0.999 else q)
		if kick > 0.002 or kick_up > 0.002: s.set_bone_pose_rotation(3, Quaternion(Vector3.RIGHT, -kick * 0.10) * s.get_bone_pose_rotation(3)); s.set_bone_pose_rotation(18, Quaternion(Vector3.RIGHT, -kick_up * 0.28) * s.get_bone_pose_rotation(18))
	if absf(lean) > 0.01: s.set_bone_pose_rotation(1, Quaternion(Vector3.FORWARD, lean) * s.get_bone_pose_rotation(1))
	if absf(gz.x) + absf(gz.y) > 0.01: s.set_bone_pose_rotation(4, Quaternion(Vector3.UP, gz.x * 0.45) * Quaternion(Vector3.RIGHT, gz.y * 0.4) * s.get_bone_pose_rotation(4)); s.set_bone_pose_rotation(5, Quaternion(Vector3.UP, gz.x * 0.5) * Quaternion(Vector3.RIGHT, gz.y * 0.6) * s.get_bone_pose_rotation(5))
	if jaw > 0.01: s.set_bone_pose_rotation(6, Quaternion(Vector3.RIGHT, jaw * 0.30) * s.get_bone_pose_rotation(6))
