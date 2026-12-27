extends Node3D
## Looks at a quick build of a single town without the game round it: world, sky, camera.   -- "hour 12; view x y z yaw pitch fov; shot name; at x z; ..."
## yaw 0 looks north, 90 west, 180 south, 270 east; "g" in front of y = metres above the ground
var world: CityWorld; var cam := Camera3D.new(); var out := OS.get_environment("OUT"); var root := OS.get_environment("ROOT")
func _ready() -> void:
	if root == "": root = "res://world_part/"
	var t0 := Time.get_ticks_msec(); var map := OS.get_environment("MAPS")
	if map != "":
		for q: Array in [["g_lamp2", "lamp2.png"], ["g_sat2", "sat2.png"]]: var im := Image.load_from_file(map + "/" + q[1]); im.generate_mipmaps(); var t := ImageTexture.create_from_image(im); set_meta(q[0], t); RenderingServer.global_shader_parameter_set(q[0], t)
	if ResourceLoader.exists("res://dev/plain.gd"): load("res://dev/plain.gd").run(get_viewport())
	world = CityWorld.new(); world.root = root; add_child(world); world.setup(); var mv := Movers.new(); add_child(mv); mv.setup(world.graph.places.get("movers", [])); add_child(cam); cam.current = true; cam.near = 0.1; cam.far = 3200.0; cam.fov = 60.0; world.radius = 230.0
	if map != "": world.grass_mat.set_shader_parameter("dens2", ImageTexture.create_from_image(Image.load_from_file(map + "/grass2.png")))
	print("world %.1f s, cells %d" % [(Time.get_ticks_msec() - t0) * 0.001, world.far.cells.size()]); world.sky.fixed = true
	var first := true
	for st in " ".join(OS.get_cmdline_user_args()).split(";"):
		var a := st.strip_edges().split(" ", false)
		if a.is_empty(): continue
		match a[0]:
			"hour": world.sky.hour = float(a[1])
			"wet": world.sky.wet = float(a[1])
			"view":
				var y := float(a[2].trim_prefix("g")); var p := Vector3(float(a[1]), y, float(a[3]))
				if a[2].begins_with("g"): p.y = world.height(p.x, p.z) + y
				cam.position = p; cam.rotation = Vector3(deg_to_rad(float(a[5])), deg_to_rad(float(a[4])), 0); cam.fov = float(a[6]) if a.size() > 6 else 60.0
				if a[2].begins_with("g") or a.size() > 7 or true: world.prime(p, false)
			"shot":
				for q in (8 if first else 4): await get_tree().process_frame
				first = false; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + a[1] + ".png"); print("%.1fs shot %s  draws %d tris %d" % [Time.get_ticks_msec() * 0.001, a[1], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	get_tree().quit()
