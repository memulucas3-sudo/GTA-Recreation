extends Node3D
func ang(r: Rig, t: String) -> void:
	var o := t
	for n in ["index1_l", "index2_l", "index3_l", "mid1_l", "mid2_l", "mid3_l", "thumb0_l", "thumb_l", "thumb3_l", "mid1_r", "mid2_r"]: o += " %s %.0f" % [n, rad_to_deg(r.sk.get_bone_pose_rotation(r.sk.find_bone(n)).get_angle())]
	print(o, " palms ", r.palms)
func _ready() -> void:
	Moves.setup(); PeopleLib.own(Looks.cast("jude").parts); PeopleLib.own(Looks.cast("wren").parts)
	for c in ["fight", "idle", "jab"]:
		for w in ["jude", "wren"]:
			var r := Rig.new(Looks.cast(w), true); add_child(r); r.set_process(false); r.play(c, 0.0); r.seek(0.3); var u := r.upper(); r.fist = 1.0; ang(r, c + " start")
			for k in 40: r.advance(0.0001 if k > 34 else 0.0)
			ang(r, c + " adv"); r.seek(0.3)
			for k in 30: r.core.step(r.k, 0.016, r.sk); r.seek(0.3)
			ang(r, c + " end"); r.queue_free()
	get_tree().quit()
