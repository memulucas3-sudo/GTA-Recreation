extends Node3D
## Photographs every tree from six sides into strips under build/imp for tools/art/impostor.py.
const T := ["tree_plane", "tree_maple", "tree_birch", "tree_oak", "tree_pine", "tree_spruce", "tree_cypress", "tree_apple", "palm", "palm_b"]
func _ready() -> void:
	var out := ProjectSettings.globalize_path("res://").path_join("../build/imp/"); DirAccess.make_dir_recursive_absolute(out); var vp := SubViewport.new(); vp.size = Vector2i(512, 512); vp.transparent_bg = true; vp.own_world_3d = true; vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp); var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; vp.add_child(cam); var mi := MeshInstance3D.new(); vp.add_child(mi); var info := {}
	var sh: Shader = load("res://shaders/bake_plant.gdshader"); var ms := []
	for lf in [true, false]: var m := ShaderMaterial.new(); m.shader = sh; m.set_shader_parameter("leaf", lf); m.set_shader_parameter("la", load("res://art/tex/leaf_a.png")); m.set_shader_parameter("lb", load("res://art/tex/leaf_b.png")); m.set_shader_parameter("ba", load("res://art/tex/bark_a.png")); ms.append(m)
	for k in T:
		var p: PropKind = load("res://art/props/%s.res" % k); mi.mesh = p.lods[0]; var lo: Array = p.meta.lo; var hi: Array = p.meta.hi; var r := 0.0
		for v in [Vector2(lo[0], lo[2]), Vector2(hi[0], hi[2]), Vector2(lo[0], hi[2]), Vector2(hi[0], lo[2])]: r = maxf(r, v.length() * 0.86)
		var S := maxf(float(hi[1]), r * 2.0) * 1.02; info[k] = S; cam.size = S
		for i in mi.mesh.get_surface_count(): mi.set_surface_override_material(i, ms[0] if mi.mesh.surface_get_name(i) == "leaf" else ms[1])
		for md in 2:
			for m in ms: m.set_shader_parameter("mode", md)
			for v in 6:
				var a := v * TAU / 6.0; cam.position = Vector3(sin(a) * 60.0, S * 0.5, cos(a) * 60.0); cam.rotation = Vector3(0, a, 0); cam.far = 200.0
				for q in 2: await get_tree().process_frame
				await RenderingServer.frame_post_draw; vp.get_texture().get_image().save_png(out + "%s_%d_%d.png" % [k, md, v])
	var f := FileAccess.open(out + "info.json", FileAccess.WRITE); f.store_string(JSON.stringify(info)); print("impostors ", info); get_tree().quit()
