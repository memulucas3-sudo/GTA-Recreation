extends Node
func _ready() -> void:
	Rig.setup(); var s := Rig.skeleton(false); s.name = "Skel"; var root := Node3D.new(); root.add_child(s); add_child(root); var ap := AnimationPlayer.new(); ap.add_animation_library("", Rig.lib); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; root.add_child(ap); ap.root_node = NodePath("..")
	for c in ["phone", "walk_phone", "text", "smoke", "drink", "sit_phone"]:
		if not ap.has_animation(c): print(c, " missing"); continue
		ap.play(c); var L := ap.current_animation_length
		for i in 6:
			var t := L * (i + 0.5) / 6.0; ap.seek(t, true); var h := s.get_bone_global_pose(5).origin; var r := s.get_bone_global_pose(19); var l := s.get_bone_global_pose(10); var i1 := s.get_bone_global_pose(21).origin; var g1 := s.get_bone_global_pose(23).origin; var il := s.get_bone_global_pose(12).origin; var gl := s.get_bone_global_pose(14).origin
			print("%-10s %5.2f/%5.2f  head %s   R hand %s fingers %s knuckles %s   L hand %s fingers %s" % [c, t, L, h.snappedf(0.01), (r.origin - h).snappedf(0.01), ((i1 + g1) * 0.5 - r.origin).normalized().snappedf(0.01), (i1 - g1).normalized().snappedf(0.01), (l.origin - h).snappedf(0.01), ((il + gl) * 0.5 - l.origin).normalized().snappedf(0.01)])
	get_tree().quit()
