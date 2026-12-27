extends Node3D
## People studio. args: out hour cols lod views "part+part+...;skin;hair;top;bot;ext" ...  views: h head 3/4, f face front, s face side, k head back, b body 3/4, r body rear, l body side, c close body front
func _ready() -> void:
	get_tree().create_timer(70.0).timeout.connect(func(): push_error("sheet timed out"); get_tree().quit()); var a := OS.get_cmdline_user_args(); var cols := int(a[2]); var lod := int(a[3]); var views := a[4]; var ks := a.slice(5); var W := get_viewport().get_visible_rect().size; var w := CityWorld.new(); add_child(w); w.active = false; var rows := ceili(ks.size() * views.length() / float(cols)); var sky := SkyRig.new(); sky.fixed = true; sky.hour = float(a[1]); w.add_child(sky); w.sky = sky
	var cl := CanvasLayer.new(); add_child(cl); var src := ProjectSettings.globalize_path("res://").path_join("../build/people/"); var ia := []; var ib := []; var layer := {}; var blank_a := Image.create(1024, 1024, false, Image.FORMAT_RGBA8); blank_a.fill(Color(0.5, 0.5, 0.5, 1)); var blank_b := Image.create(1024, 1024, false, Image.FORMAT_RGBA8); blank_b.fill(Color(0.5, 0.5, 1.0, 0.8))
	for k in ks:
		for n in k.split(";")[0].split("+"):
			if layer.has(n): continue
			var tn := n if FileAccess.file_exists(src + n + "_a.png") else str(PeopleLib.part(n).meta.get("tex", "")); layer[n] = ia.size(); var x := Image.load_from_file(src + tn + "_a.png") if tn else blank_a.duplicate(); x.convert(Image.FORMAT_RGBA8); if x.get_width() != 1024: x.resize(1024, 1024, Image.INTERPOLATE_CUBIC)
			x.generate_mipmaps(); ia.append(x); var y := Image.load_from_file(src + tn + "_b.png") if tn else blank_b.duplicate(); y.convert(Image.FORMAT_RGBA8); if y.get_width() != 1024: y.resize(1024, 1024, Image.INTERPOLATE_CUBIC)
			y.generate_mipmaps(); ib.append(y); PeopleLib.part(n).layer = layer[n]
	var A := Texture2DArray.new(); A.create_from_images(ia); var B := Texture2DArray.new(); B.create_from_images(ib)
	for m: ShaderMaterial in PeopleLib.mats().values(): m.set_shader_parameter("ta", A); m.set_shader_parameter("tb", B)
	PeopleLib.mats()["body"].set_shader_parameter("tf", load("res://dev/plain.gd").plain(load("res://art/hero/fabric.png"), {}))
	var pl: GDScript = load("res://dev/plain.gd"); var dn := {}; DirAccess.make_dir_recursive_absolute("user://plain")
	for k in ks: PeopleLib.own(Array(k.split(";")[0].split("+")))
	for sf: String in PeopleLib.mats():
		var hm: ShaderMaterial = PeopleLib.mats()[sf]
		if ":" in sf:
			for u in ["ta", "tb", "tf"]: hm.set_shader_parameter(u, pl.plain(hm.get_shader_parameter(u), dn))
		elif sf == "strand": hm.set_shader_parameter("ts", load("user://strands_plain.res"))
	for g in ["g_noise", "g_env", "g_envn"]: RenderingServer.global_shader_parameter_set(g, pl.plain(load(ProjectSettings.get_setting("shader_globals/" + g).value), dn))
	var i := 0
	for k in ks:
		var q := k.split(";"); var all := PeopleLib.compose(Array(q[0].split("+")), true); var M: ArrayMesh = all[mini(lod, all.size() - 1)]; var cs := ["i_skin", "i_hair", "i_top", "i_bot", "i_ext"]
		for v in views:
			var o := Vector3((i % 6) * 40.0 - 900.0, 0, -1500.0 + (i / 6) * 40.0); var mi := MeshInstance3D.new(); mi.mesh = M; mi.position = o; add_child(mi)
			for c in 5:
				if q.size() > c + 1 and q[c + 1] != "": mi.set_instance_shader_parameter(cs[c], Color(q[c + 1]))
			if OS.has_environment("EXPR"):                 # one face a picture: EXPR="blink=1;smile=0.8,gx=0.3;mad=1"
				for z in OS.get_environment("EXPR").split(";")[i % OS.get_environment("EXPR").split(";").size()].split(",", false):
					var ez := z.split("="); var n := mi.find_blend_shape_by_name(ez[0])
					if ez[0] == "gx": mi.set_instance_shader_parameter("i_gaze", Vector4(float(ez[1]), 0.0, 0, 0))
					elif ez[0] == "gy": mi.set_instance_shader_parameter("i_gaze", Vector4(0.0, float(ez[1]), 0, 0))
					elif ez[0] == "jaw":                 # 0 ... 1 as in RigMod: the mouth of a talking person
						Rig.setup(); var fem := M.get_aabb().end.y < 1.76 and ("_f" in q[0] or "head_f" in q[0] or "abena" in q[0] or "wren" in q[0] or "haran" in q[0] or "nadia" in q[0] or "mama" in q[0]); var sk := Rig.skeleton(fem); mi.add_child(sk); mi.skin = Rig.skin(fem); mi.skeleton = mi.get_path_to(sk); sk.set_bone_pose_rotation(6, Quaternion(Vector3.RIGHT, float(ez[1]) * 0.30) * sk.get_bone_rest(6).basis.get_rotation_quaternion())
					elif n >= 0: mi.set_blend_shape_value(n, float(ez[1]))
			var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(30, 30); fl.mesh = pm; var smt := StandardMaterial3D.new(); smt.albedo_color = Color(0.27, 0.27, 0.27); fl.material_override = smt; fl.position = o; add_child(fl)
			var vc := SubViewportContainer.new(); vc.position = Vector2((i % cols) * W.x / cols, (i / cols) * W.y / rows); vc.size = Vector2(W.x / cols, W.y / rows); vc.stretch = true; cl.add_child(vc); var vp := SubViewport.new(); vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vc.add_child(vp); var cam := Camera3D.new(); vp.add_child(cam); var top := M.get_aabb().end.y
			var hd := v in "hfsk"; var c := o + (Vector3(0, top - 0.13, 0.05) if hd else Vector3(0, top * (0.5 if not v in "cgu" else (0.74 if v != "g" else 0.36)), 0.0)); var dir: Vector3 = {h = Vector3(0.55, 0.06, 0.85), f = Vector3(0, 0.0, 1), s = Vector3(1, 0, 0.05), k = Vector3(0.5, 0.25, -0.9), b = Vector3(0.5, 0.12, 0.95), r = Vector3(-0.45, 0.15, -0.95), l = Vector3(1, 0.05, 0), c = Vector3(0.25, 0.05, 1), g = Vector3(0.35, 0.05, 1), u = Vector3(-0.35, 0.3, -1), e = Vector3(0.12, 0.0, 1), a = Vector3(0.95, 0.15, 0.5), o = Vector3(0.7, 0.35, 0.8), n = Vector3(0.8, 0.1, 0.75), t = Vector3(0.2, 0.1, 1)}.get(v, Vector3(0, 0, 1)); cam.fov = 22; var far := 1.05 if hd else (5.4 if not v in "cgu" else 2.6)
			if v == "e": c = o + Vector3(0, top - 0.118, 0.10); far = 0.42
			elif v == "a": c = o + Vector3(0.55, 1.07, 0.29); far = 0.72
			elif v == "o": c = o + Vector3(0.23, 0.10, 0.08); far = 1.1
			elif v == "n": c = o + Vector3(0, top - 0.13, 0.05); far = 1.05
			elif v == "t": c = o + Vector3(0, top - 0.36, 0.05); far = 1.7
			if v in "0123456789":                       # free places from the environment: CAMS="x,y,z,distance,yaw,pitch,fov;..." (yaw 0 = from the front, 90 = from his left)
				var fz := OS.get_environment("CAMS").split(";")[int(v)].split_floats(","); c = o + Vector3(fz[0], fz[1], fz[2]); far = fz[3]; var yw := deg_to_rad(fz[4]); var pc := deg_to_rad(fz[5]); dir = Vector3(sin(yw) * cos(pc), sin(pc), cos(yw) * cos(pc)); cam.fov = fz[6] if fz.size() > 6 else 22.0
			cam.position = c + dir.normalized() * far; cam.look_at(c); cam.near = 0.05; cam.current = true
			var t := Label.new(); var nt := 0
			for s in M.get_surface_count(): nt += M.surface_get_array_index_len(s) / 3
			t.text = "%s %d" % [q[0].left(34), nt]; t.position = vc.position + Vector2(5, 2); t.add_theme_font_size_override("font_size", 12); cl.add_child(t); t.visible = not OS.has_environment("CLEAN"); i += 1
	if OS.has_environment("NOSH"): sky.sun.shadow_enabled = false          # a look without cast shadows
	for z in 8: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
