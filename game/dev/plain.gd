extends RefCounted
## Software rendering decodes packed textures texel by texel, which takes minutes a picture. For test pictures only: unpack them once, keep them on disk, hand them to the materials.
static var keep := []
static func run(vp: Viewport) -> void:
	if DisplayServer.get_name() == "headless": return
	var t0 := Time.get_ticks_msec(); var done := {}; DirAccess.make_dir_recursive_absolute("user://plain"); vp.anisotropic_filtering_level = Viewport.ANISOTROPY_DISABLED
	for fn in DirAccess.get_files_at("res://art/mat"):
		var m := load("res://art/mat/" + fn) as ShaderMaterial
		if m == null or m.shader == null: continue
		keep.append(m)
		for u in m.shader.get_shader_uniform_list():
			var v: Variant = m.get_shader_parameter(u.name)
			if v is CompressedTexture2DArray or v is CompressedTexture2D: m.set_shader_parameter(u.name, plain(v, done))
	for g in ["g_lamp", "g_sat", "g_lamp2", "g_sat2", "g_noise", "g_grime", "g_env", "g_envn"]:
		var d: Variant = ProjectSettings.get_setting("shader_globals/" + g, null)
		if d is Dictionary and d.get("value") is String and ResourceLoader.exists(d.value): RenderingServer.global_shader_parameter_set(g, plain(load(d.value), done))
	print("plain textures: ", done.size(), " in ", (Time.get_ticks_msec() - t0) * 0.001, " s")
static func plain(v: Texture, done: Dictionary) -> Texture:
	var src: String = v.load_path; if done.has(src): return done[src]
	var f := "user://plain/%s_%d.bin" % [src.get_file().get_basename().get_basename(), FileAccess.get_modified_time(src)]; var L: Array[Image] = []; var w := 0; var h := 0
	if FileAccess.file_exists(f):
		var r := FileAccess.open(f, FileAccess.READ); var n := r.get_32(); w = r.get_32(); h = r.get_32(); var b := r.get_32()
		for i in n: L.append(Image.create_from_data(w, h, true, Image.FORMAT_RGBA8, r.get_buffer(b)))
	else:
		for old in DirAccess.get_files_at("user://plain"):
			if old.begins_with(src.get_file().get_basename().get_basename() + "_"): DirAccess.remove_absolute("user://plain/" + old)
		var n: int = v.get_layers() if v is CompressedTexture2DArray else 1
		for i in n:
			var im: Image = v.get_layer_data(i) if v is CompressedTexture2DArray else v.get_image()
			if im.is_compressed(): im.decompress()
			if im.get_format() != Image.FORMAT_RGBA8: im.convert(Image.FORMAT_RGBA8)
			if n > 40 and im.get_width() > 512 and not OS.has_environment("FULL"): im.clear_mipmaps(); im.shrink_x2()
			if not im.has_mipmaps(): im.generate_mipmaps()
			L.append(im)
		w = L[0].get_width(); h = L[0].get_height(); var o := FileAccess.open(f, FileAccess.WRITE); o.store_32(n); o.store_32(w); o.store_32(h); o.store_32(L[0].get_data().size())
		for im in L: o.store_buffer(im.get_data())
	var t: Texture
	if v is CompressedTexture2DArray: t = Texture2DArray.new(); t.create_from_images(L)
	else: t = ImageTexture.create_from_image(L[0])
	keep.append(t); done[src] = t; return t
