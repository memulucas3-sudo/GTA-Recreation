extends Node3D
## Rooms studio. args: out hour cols views room ...   views: o from across the street, f through the window, d from the door inwards, b from the back to the street, l / r side corners, k behind the counter, t plan from above
func _ready() -> void:
	Boot.warm()
	get_tree().create_timer(100.0).timeout.connect(func(): push_error("sheet timed out"); get_tree().quit()); var a := OS.get_cmdline_user_args(); var cols := int(a[2]); var views := a[3]; var ks := a.slice(4); var W := get_viewport().get_visible_rect().size; var w := CityWorld.new(); add_child(w); w.active = false; var sky := SkyRig.new(); sky.fixed = true; sky.hour = float(a[1]); add_child(sky)
	var rows := ceili(ks.size() * views.length() / float(cols)); var cl := CanvasLayer.new(); add_child(cl); var i := 0; preload("res://dev/plain.gd").run(get_viewport())
	for n in ks.size():
		var K: RoomKind = load("res://art/rooms/%s.res" % ks[n]); var st: String = K.meta.style; var F: RoomKind = load("res://art/rooms/front_%s.res" % st); var o := Vector3((n % 6) * 40.0 - 900.0, 0, -1500.0 + (n / 6) * 40.0); var lo := OS.get_environment("LOW") != ""
		var root := Node3D.new(); root.position = o; add_child(root)
		var put := func(m: Mesh, k: float, at := Vector3.ZERO, yaw := 0.0) -> void:
			if m == null: return
			var mi := MeshInstance3D.new(); mi.mesh = m; mi.scale = Vector3(k, 1, 1); mi.position = at; mi.rotation.y = yaw; root.add_child(mi)
		put.call(K.low if lo else K.mesh, 1.0); put.call(K.glass, 1.0); var q: float = 5.0 / float(F.meta.w); var h: Array = F.meta.hinge
		if lo: put.call(F.low, q); put.call(F.glass_low, q)
		else: put.call(F.mesh, q); put.call(F.glass, q); put.call(F.door, q, Vector3(h[0] * q, 0, -h[1]), 1.25); put.call(F.door_glass, q, Vector3(h[0] * q, 0, -h[1]), 1.25)
		var gr := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(30, 12); gr.mesh = pm; var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.34, 0.33, 0.31); gr.material_override = sm; gr.position = Vector3(2.5, -0.01, 6.0); root.add_child(gr)
		var wl := StandardMaterial3D.new(); wl.albedo_color = Color(0.42, 0.24, 0.17)
		var dq: Array = [F.meta.door]; dq.append_array(F.meta.win); var xs := [0.0, float(F.meta.w)]; var zs := [0.0, 4.4]
		for r: Array in dq: xs.append_array([r[0], r[2]]); zs.append_array([r[1], r[3]])
		xs.sort(); zs.sort()
		for x in xs.size() - 1:
			for z in zs.size() - 1:
				var mx: float = (xs[x] + xs[x + 1]) / 2; var mz: float = (zs[z] + zs[z + 1]) / 2; var open_ := false
				for r: Array in dq: if mx > r[0] and mx < r[2] and mz > r[1] and mz < r[3]: open_ = true
				if open_ or xs[x + 1] - xs[x] < 0.001 or zs[z + 1] - zs[z] < 0.001: continue
				var b := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2((xs[x + 1] - xs[x]) * q, zs[z + 1] - zs[z]); b.mesh = qm; b.material_override = wl; b.position = Vector3(mx * q, mz, 0); root.add_child(b)
		var d_: Array = F.meta.door; var dx: float = (float(d_[0]) + float(d_[2])) / 2 * q
		for v in views:
			var vc := SubViewportContainer.new(); vc.position = Vector2((i % cols) * W.x / cols, (i / cols) * W.y / rows); vc.size = Vector2(W.x / cols, W.y / rows); vc.stretch = true; cl.add_child(vc); var vp := SubViewport.new(); vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vc.add_child(vp); var cam := Camera3D.new(); vp.add_child(cam); cam.near = 0.05; cam.far = 400
			var e: Vector3 = {o = Vector3(5.4, 1.7, 7.0), f = Vector3(2.5, 1.65, 2.2), d = Vector3(dx, 1.75, -1.2), b = Vector3(2.6, 1.9, -7.2), l = Vector3(0.75, 2.2, -1.4), r = Vector3(4.25, 2.2, -1.4), k = Vector3(3.6, 1.7, -7.3), t = Vector3(2.5, 9.0, -4.0)}[v]
			var t: Vector3 = {o = Vector3(2.3, 1.7, -1.0), f = Vector3(2.4, 1.35, -5.0), d = Vector3(2.5, 1.15, -6.5), b = Vector3(2.4, 1.1, 0.0), l = Vector3(4.2, 0.7, -6.6), r = Vector3(0.8, 0.7, -6.6), k = Vector3(1.6, 1.1, 0.0), t = Vector3(2.5, 0.0, -4.01)}[v]
			cam.position = o + e; cam.fov = 48.0 if v == "o" else 68.0; cam.look_at(o + t, Vector3.UP if v != "t" else Vector3.FORWARD)
			var tx := Label.new(); tx.text = "%s %s  %d/%d" % [ks[n], v, K.mesh.surface_get_array_index_len(0) / 3, K.low.surface_get_array_index_len(0) / 3]; tx.position = vc.position + Vector2(5, 2); tx.add_theme_font_size_override("font_size", 12); cl.add_child(tx); i += 1
	for z in 8: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
