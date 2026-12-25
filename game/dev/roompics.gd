extends Node3D
## Photographs every kind of walk-in room as seen through its front, half as bright as it is, for the windows of far-away shops: build/rooms/pics/NN.png. args: numbers (none = all)
const KINDS := ["cafe", "diner", "bar", "grocer", "clothes", "pharmacy", "clinic", "books", "records", "guns", "pawn", "bank", "office", "laundry", "arcade", "gym", "hardware", "florist", "flat", "lobby"]
func _ready() -> void:
	Boot.warm(); get_tree().create_timer(110.0).timeout.connect(func(): push_error("timed out"); get_tree().quit()); var out := ProjectSettings.globalize_path("res://").path_join("../build/rooms/pics"); DirAccess.make_dir_recursive_absolute(out); preload("res://dev/plain.gd").run(get_viewport())
	for g in ["g_sky", "g_zen"]: RenderingServer.global_shader_parameter_set(g, Vector4.ZERO)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color.BLACK; env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 0.5; var V := []; var only := OS.get_cmdline_user_args()
	for i in KINDS.size():
		if only.size() and not only.has(str(i)): continue
		var K: RoomKind = load("res://art/rooms/%s_%s.res" % [KINDS[i], "lobby" if i == 19 else "glass"]); var h: float = K.meta.h; var o := Vector3(i * 30.0, 0, 0)
		for m in [K.mesh, K.glass]: if m: var mi := MeshInstance3D.new(); mi.mesh = m; mi.position = o; add_child(mi)
		var vp := SubViewport.new(); vp.size = Vector2i(roundi(720.0 * 5.0 / h), 720); vp.msaa_3d = Viewport.MSAA_4X; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp); var cam := Camera3D.new(); vp.add_child(cam); cam.environment = env; cam.position = o + Vector3(2.5, h * 0.5, 6.389); cam.fov = rad_to_deg(2.0 * atan(h * 0.5 / 6.389)); cam.near = 6.3; cam.far = 60.0; V.append([i, vp])
	for z in 10: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	for q in V: var im: Image = q[1].get_texture().get_image(); im.resize(512, 512, Image.INTERPOLATE_LANCZOS); im.save_png("%s/%02d.png" % [out, q[0]])
	print("pictures ", V.size()); get_tree().quit()
