extends Node3D
## Contact sheet of props. args: out cols cell hour lod kind kind ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var cols := int(a[1]); var hour := float(a[3]); var lod := int(a[4]); var ks := a.slice(5); var W := get_viewport().get_visible_rect().size; var rows := ceili(ks.size() / float(cols)); var sky := SkyRig.new(); sky.fixed = true; sky.hour = hour; sky.cover = 0.2; add_child(sky)
	if OS.has_environment("SQ"): RenderingServer.directional_soft_shadow_filter_set_quality(int(OS.get_environment("SQ")))
	if OS.has_environment("SN"): sky.sun.shadow_normal_bias = float(OS.get_environment("SN")); sky.sun.shadow_bias = float(OS.get_environment("SB")); sky.sun.shadow_blur = float(OS.get_environment("SL"))
	var cw := W.x / cols; var ch := W.y / rows; var grid := Control.new(); var cl := CanvasLayer.new(); add_child(cl); cl.add_child(grid)
	for i in ks.size():
		var vc := SubViewportContainer.new(); vc.position = Vector2((i % cols) * cw, (i / cols) * ch); vc.size = Vector2(cw, ch); vc.stretch = true; grid.add_child(vc); var vp := SubViewport.new(); vp.size = Vector2i(cw, ch); vp.own_world_3d = false; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vc.add_child(vp)
		var p: PropKind = load("res://art/%s.res" % (ks[i] if "/" in ks[i] else "props/" + ks[i])); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = p.lods[lod]; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D()); mm.set_instance_custom_data(0, Color(0.55, 0.16, 0.1, float(i % 4))); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; var o := Vector3(i * 60.0 - 900.0, 0, -1500.0); mi.position = o; add_child(mi)
		var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(40, 40); fl.mesh = pm; var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.32, 0.32, 0.31); fl.material_override = sm; fl.position = o - Vector3(0, 0.002 - minf(p.meta.lo[1], 0.0), 0); add_child(fl)
		var lo := Vector3(p.meta.lo[0], p.meta.lo[1], p.meta.lo[2]); var hi := Vector3(p.meta.hi[0], p.meta.hi[1], p.meta.hi[2]); var c := (lo + hi) / 2; var r := (hi - lo).length() / 2; var cam := Camera3D.new(); cam.fov = 28; vp.add_child(cam); cam.position = o + c + (Vector3(-0.52, 0.32, 0.8) if not OS.has_environment("DIR") else str_to_var("Vector3(" + OS.get_environment("DIR") + ")")).normalized() * r / sin(deg_to_rad(14.0)) * 1.02; cam.look_at(o + c); cam.current = true
		var t := Label.new(); t.text = "%s %d" % [ks[i], p.lods[lod].surface_get_array_index_len(0) / 3]; t.position = vc.position + Vector2(4, 2); t.add_theme_font_size_override("font_size", 13); t.add_theme_color_override("font_outline_color", Color.BLACK); t.add_theme_constant_override("outline_size", 4); grid.add_child(t)
	for q in 8: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
