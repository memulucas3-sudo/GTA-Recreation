extends Node3D
## Dev helper: runs the real world streamer around camera spots and saves screenshots. args: out x y z yaw pitch hour [rain] ; ...
func _ready() -> void:
	var t0 := Time.get_ticks_msec()
	var w := CityWorld.new(); add_child(w); w.setup(); w.active = false; w.sky.fixed = true; var sky := w.sky; var cam := Camera3D.new(); cam.fov = float(OS.get_environment("FOV")) if OS.has_environment("FOV") else 62.0; cam.far = 2600; cam.near = 0.12; add_child(cam); cam.current = true
	if OS.has_environment("SQ"): RenderingServer.directional_soft_shadow_filter_set_quality(int(OS.get_environment("SQ")))
	if OS.has_environment("GR"): w.set_grass(int(OS.get_environment("GR")), 56.0)
	var shots := " ".join(OS.get_cmdline_user_args()).split(";")
	for s in shots:
		var a := s.strip_edges().split(" ", false); var p := Vector3(float(a[1]), float(a[2]), float(a[3])); cam.position = p; cam.rotation = Vector3(deg_to_rad(float(a[5])), deg_to_rad(float(a[4])), 0); sky.hour = float(a[6]); sky.wet = float(a[7]) if a.size() > 7 else 0.0; sky.rain_target = 0.0
		for c in w.cells.keys(): if CityWorld.cdist(c, p) > w.radius + 50: w._drop(c)
		w.prime(p, false); w.water.global_position = Vector3(p.x, 0, p.z); sky._sky_t = 0.0
		for q in (14 if s == shots[0] else 9): await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); print((Time.get_ticks_msec() - t0) / 1000.0, " shot ", a[0], " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
