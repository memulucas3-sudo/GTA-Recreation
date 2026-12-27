extends SceneTree
## art/hero/*.png (packed by the importer) -> materials of the leading characters; build/hero/strands.mip -> art/hero/strands.res, the hair sheet with its own small pictures (hair must not get thinner far away)
func _init() -> void:
	var f := FileAccess.open(ProjectSettings.globalize_path("res://").path_join("../build/hero/strands.mip"), FileAccess.READ); var w := f.get_32(); var h := f.get_32(); var im := Image.create_from_data(w, h, true, Image.FORMAT_RGBA8, f.get_buffer(f.get_length() - 8)); var raw := im.duplicate() as Image; var e := im.compress(Image.COMPRESS_ASTC, Image.COMPRESS_SOURCE_GENERIC, Image.ASTC_FORMAT_4x4); print("strands ", w, "x", h, " ", error_string(e), " ", im.get_data_size() / 1024, " KB, mips ", im.has_mipmaps())
	var t := ImageTexture.create_from_image(im); ResourceSaver.save(t, "res://art/hero/strands.res", ResourceSaver.FLAG_COMPRESS); ResourceSaver.save(ImageTexture.create_from_image(raw), "user://strands_plain.res"); t = load("res://art/hero/strands.res"); var fab := load("res://art/hero/fabric.png"); var m := ShaderMaterial.new(); m.shader = load("res://shaders/strands.gdshader"); m.set_shader_parameter("ts", t); ResourceSaver.save(m, "res://art/mat/strand.tres"); var n := 0
	for fn in DirAccess.get_files_at("res://art/hero"):
		if not fn.ends_with("_a.png"): continue
		var b := fn.trim_suffix("_a.png"); var who := b.get_slice("_", 0); var sort := b.get_slice("_", 1); m = ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sort); m.set_shader_parameter("ta", load("res://art/hero/" + fn)); m.set_shader_parameter("tb", load("res://art/hero/%s_b.png" % b)); m.set_shader_parameter("tf", fab); ResourceSaver.save(m, "res://art/mat/%s_%s.tres" % [sort, who]); n += 1
	print("hero materials: ", n); quit()
