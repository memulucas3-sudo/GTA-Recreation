extends SceneTree
## Packs pictures into one layered texture file (.ctexarray) in ASTC blocks of 4x4 (8 bits a pixel) or 8x8 (2 bits a pixel), which the ordinary importer cannot do: args = list.json: [{out, size, block, srgb, files: [...]}]
## Finished layers are kept in build/astc by the checksum of their picture, so only changed ones are packed again
var jobs := []; var store := ""
func _init() -> void:
	store = ProjectSettings.globalize_path("res://").path_join("../build/astc/"); DirAccess.make_dir_recursive_absolute(store); var t0 := Time.get_ticks_msec()
	for arg in OS.get_cmdline_user_args():
		for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(arg)):
			jobs = []
			for f: String in q.files: jobs.append({file = f, key = "%s_%d_%d_%d" % [FileAccess.get_md5(f), int(q.size), int(q.block), int(q.srgb)], size = int(q.size), block = int(q.block), srgb = bool(q.srgb), fresh = false})
			var g := WorkerThreadPool.add_group_task(_pack, jobs.size(), 4, true); WorkerThreadPool.wait_for_group_task_completion(g); var n := 0; var fmt := Image.FORMAT_ASTC_8x8 if int(q.block) == 8 else Image.FORMAT_ASTC_4x4
			var s := int(q.size); var mips := 0; var k := s
			while k > 1: k >>= 1; mips += 1
			var o := FileAccess.open(ProjectSettings.globalize_path(q.out), FileAccess.WRITE); o.store_buffer("GSTL".to_ascii_buffer())
			for v in [1, jobs.size(), 0, 0, 0, 0, 0, 0]: o.store_32(v)
			for j: Dictionary in jobs:
				n += int(j.fresh); o.store_32(0); o.store_16(s); o.store_16(s); o.store_32(mips); o.store_32(fmt); o.store_buffer(FileAccess.get_file_as_bytes(store + j.key))
			o.close(); print("packed ", q.out, ": ", jobs.size(), " layers of ", s, ", ", n, " new, ", FileAccess.open(ProjectSettings.globalize_path(q.out), FileAccess.READ).get_length() / 1048576.0, " MB, ", (Time.get_ticks_msec() - t0) / 1000.0, " s")
	quit()
func _pack(i: int) -> void:
	var j: Dictionary = jobs[i]; if FileAccess.file_exists(store + j.key): return
	var im := Image.load_from_file(j.file); im.convert(Image.FORMAT_RGBA8)
	if im.get_width() != j.size: im.resize(j.size, j.size, Image.INTERPOLATE_CUBIC if im.get_width() < j.size else Image.INTERPOLATE_LANCZOS)
	im.generate_mipmaps(); im.compress(Image.COMPRESS_ASTC, Image.COMPRESS_SOURCE_SRGB if j.srgb else Image.COMPRESS_SOURCE_GENERIC, Image.ASTC_FORMAT_8x8 if j.block == 8 else Image.ASTC_FORMAT_4x4); var f := FileAccess.open(store + j.key + ".tmp", FileAccess.WRITE); f.store_buffer(im.get_data()); f.close(); DirAccess.rename_absolute(store + j.key + ".tmp", store + j.key); j.fresh = true
