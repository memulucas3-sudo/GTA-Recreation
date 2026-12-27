extends Node3D
## Animation contact sheet. args: out hour cols yaw clip[@upper][:t0-t1] ...   env OUT_FIT="look;look" ; every row is one clip sampled over time
const LOOKS := [{parts = ["head_jude", "hair_jude", "jude_m", "hands_jude", "jeans_jude", "boot_jude"], col = ["#bd8c6e", "#2f221b", "#33475c", "#31435c", "#5a3d28"]}, {parts = ["head_wren", "hair_wren", "wren_f", "hands_wren", "jeans_f", "boot_f"], col = ["#c99c80", "#532a16", "#2c211c", "#26303f", "#2a1d16"]}]
func _ready() -> void:
	get_tree().create_timer(70.0).timeout.connect(func(): push_error("sheet timed out"); get_tree().quit()); var a := OS.get_cmdline_user_args(); var cols := int(a[2]); var yaw := float(a[3]); var cl := a.slice(4); var w := CityWorld.new(); add_child(w); w.active = false; var sky := SkyRig.new(); sky.fixed = true; sky.hour = float(a[1]); w.add_child(sky); w.sky = sky; var o := Vector3(-900, 0, -1500); var dx := 1.5; var dy := 2.3; var fl := StandardMaterial3D.new(); fl.albedo_color = Color(0.3, 0.3, 0.31); var ov := CanvasLayer.new(); add_child(ov); var W := get_viewport().get_visible_rect().size
	for r in cl.size():
		var q := cl[r].split(":"); var nm := q[0].split("@"); var up := nm[1] if nm.size() > 1 else ""; var g := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3(cols * dx + 1, 0.04, 2.6); g.mesh = bx; g.material_override = fl; g.position = o + Vector3(0, -r * dy - 0.02, 0); add_child(g); var fem := nm[0].begins_with("+"); var cn := nm[0].trim_prefix("+")
		for c in cols:
			var rg := Rig.new(LOOKS[1 if fem else 0], true); add_child(rg); rg.position = o + Vector3((c - (cols - 1) * 0.5) * dx, -r * dy, 0); rg.rotation_degrees.y = yaw; rg.play(cn, 0.0); var L := rg.ap.current_animation_length; var t := L * c / float(maxi(cols - 1, 1)); rg.seek(t)
			if cn in ["drive", "wheel", "ride", "bike", "bars", "get_in", "get_out", "jack_a", "jack_v"]: rg.position.y += 0.45
			if up:
				var m := rg.upper()
				if up.ends_with("p"): m.pose(up, c / float(maxi(cols - 1, 1)) * 2 - 1)
				else: m.play(up); m.ap.seek(Rig.lib.get_animation(up).length * c / float(maxi(cols - 1, 1)))
				m.w = 1.0
			rg.set_process(false)
		var t2 := Label.new(); t2.text = cl[r]; t2.add_theme_font_size_override("font_size", 14); t2.position = Vector2(4, 4 + W.y * r / cl.size()); ov.add_child(t2)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = cl.size() * dy; add_child(cam); cam.position = o + Vector3(0, -(cl.size() - 1) * dy * 0.5 + 0.98 + 3.0, 30); cam.look_at(o + Vector3(0, -(cl.size() - 1) * dy * 0.5 + 0.98, 0)); cam.current = true; cam.far = 80
	for z in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
