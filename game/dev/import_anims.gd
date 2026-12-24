extends SceneTree
## build/people/anims.bin + skeleton.json -> res://art/people/anims.res (AnimationLibrary) and rig.res (skeleton measurements)
func _init() -> void:
	var src := ProjectSettings.globalize_path("res://").path_join("../build/people/"); var f := FileAccess.open(src + "anims.bin", FileAccess.READ); f.get_32(); var hn := f.get_32(); var h: Dictionary = JSON.parse_string(f.get_buffer(hn).get_string_from_utf8()); var base := 8 + hn; var lib := AnimationLibrary.new(); var info := {}; var ways := {}
	for c in h.clips:
		var n := int(c.frames); f.seek(base + int(c.q)); var q := f.get_buffer(n * h.bones.size() * 16).to_float32_array(); f.seek(base + int(c.p)); var p := f.get_buffer(n * 12).to_float32_array(); var a := Animation.new(); a.length = (n - 1) / float(h.fps); a.step = 1.0 / h.fps; a.loop_mode = Animation.LOOP_LINEAR if c.loop else Animation.LOOP_NONE
		var t := a.add_track(Animation.TYPE_POSITION_3D); a.track_set_path(t, "Skel:pelvis")
		for i in n: a.position_track_insert_key(t, i / float(h.fps), Vector3(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]))
		for b in h.bones.size():
			t = a.add_track(Animation.TYPE_ROTATION_3D); a.track_set_path(t, "Skel:" + h.bones[b])
			for i in n: var o: int = (i * h.bones.size() + b) * 4; a.rotation_track_insert_key(t, i / float(h.fps), Quaternion(q[o], q[o + 1], q[o + 2], q[o + 3]).normalized())
		a.optimize(0.004, 0.006, 3); lib.add_animation(c.name, a); info[c.name] = [c.speed, c.dir, c.pace, a.length / float(c.pace), c.loop, float(c.hit), float(c.reach)]
		if c.has("w"): f.seek(base + int(c.w)); var w := f.get_buffer(n * 8).to_float32_array(); var way := PackedVector2Array(); for i in n: way.append(Vector2(w[i * 2], w[i * 2 + 1])); ways[c.name] = way
	var sk: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(src + "skeleton.json")); lib.set_meta("info", info); lib.set_meta("ways", ways); lib.set_meta("skel", sk); print(ResourceSaver.save(lib, "res://art/people/anims.res", ResourceSaver.FLAG_COMPRESS), " clips ", info.size(), " bytes ", FileAccess.get_file_as_bytes("res://art/people/anims.res").size()); quit()
