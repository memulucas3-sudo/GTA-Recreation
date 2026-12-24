extends Node3D
## Contact sheet: every weapon in the hands of a dressed character in its aiming pose, seen from the side and the front.
func _ready() -> void:
	var out := OS.get_environment("OUT"); var L := OS.get_environment("GUNS").split(",", false); Rig.setup(); Game.sky = null
	var A: Arms = load("res://combat/arms.gd").new(); add_child(A); A.set_process(false); Game.arms = A
	var env := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.42, 0.45, 0.48); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.75, 0.8, 0.9); e.ambient_light_energy = 0.7; e.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.environment = e; add_child(env); var s := DirectionalLight3D.new(); s.rotation_degrees = Vector3(-42, 48, 0); s.light_energy = 1.5; s.shadow_enabled = true; add_child(s)
	var cam := Camera3D.new(); add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = float(OS.get_environment("SIZE")) if OS.has_environment("SIZE") else 1.5; cam.far = 60; var yaws := OS.get_environment("YAWS").split(",", false) if OS.has_environment("YAWS") else PackedStringArray(["-90", "-20"]); var pitch := float(OS.get_environment("PITCH")) if OS.has_environment("PITCH") else 0.0; var clip := OS.get_environment("CLIP"); var y0 := float(OS.get_environment("Y")) if OS.has_environment("Y") else 1.35
	var im: Image = null; var n := L.size(); var W := 420; get_window().size = Vector2i(W, W)
	for i in n:
		var a := L[i].split("@"); var who: String = a[1] if a.size() > 1 else ("jude" if i % 2 == 0 else "wren"); var r := Rig.new(Looks.cast(who)); add_child(r); r.play("idle", 0.0); var I: Dictionary = Arms.INFO.get(a[0], {}); var u := r.upper(); r.set_lod(0)
		if clip == "" and I.get("kind", "") in ["gun", "rocket"]: u.pose(Arms.pose_of(a[0]), pitch, 0.0)
		elif clip: u.play(clip, 0.0, false)
		A.equip(r, a[0])
		for q in 8: r.advance(0.05); await get_tree().process_frame
		for k in yaws.size():
			var y := deg_to_rad(float(yaws[k])); var c := Vector3(0, y0, 0.28 if absf(sin(y)) > 0.5 else 0.0); cam.position = c + Vector3(sin(y), 0.12, cos(y)) * 8.0; cam.look_at(c); await get_tree().process_frame; await get_tree().process_frame; await RenderingServer.frame_post_draw; var g := get_viewport().get_texture().get_image(); g.convert(Image.FORMAT_RGB8)
			if im == null: im = Image.create(W * yaws.size() * (2 if n > 3 else 1), W * int(ceil(n / (2.0 if n > 3 else 1.0))), false, Image.FORMAT_RGB8)
			var col := (i % 2 if n > 3 else 0) * yaws.size() + k; var row := i / 2 if n > 3 else i; im.blit_rect(g, Rect2i(0, 0, W, W), Vector2i(col * W, row * W))
		r.queue_free()
	im.save_png(out); get_tree().quit()
