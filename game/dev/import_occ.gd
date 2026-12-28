extends SceneTree
## build/world/maps/occ_* -> res://world/occ.res: the coarse shape of all houses and hills for the engine's occlusion culling. With "part": the quick build of a single town
func _init() -> void:
	var part := "part" in OS.get_cmdline_user_args(); var src := ProjectSettings.globalize_path("res://").path_join("../build/world/maps%s/" % ("_part" if part else "")); var dst := "res://world_part/" if part else "res://world/"
	var oc := ArrayOccluder3D.new(); oc.set_arrays(FileAccess.get_file_as_bytes(src + "occ_v.f32").to_vector3_array(), FileAccess.get_file_as_bytes(src + "occ_i.i32").to_int32_array()); preload("res://world/occluder.gd").roomy(oc); ResourceSaver.save(oc, dst + "occ.res", ResourceSaver.FLAG_COMPRESS)
	print("occluder: ", oc.get_vertices().size(), " corners ", oc.get_indices().size() / 3, " faces ", FileAccess.get_file_as_bytes(dst + "occ.res").size() / 1e6, " MB"); quit()
