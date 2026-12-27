extends Node3D
## Close-ups of one figure: every argument is a picture of its own, "clip=fight;t=0.5;up=raimp;gun=rifle;fist=1;at=hand_l;d=0.45;yaw=60;pitch=5;f=1"
## clip = base pose, up = upper body (aim poses at the middle), at = bone looked at, d = metres away, f = woman. OUT, COLS, RES by environment
func _ready() -> void:
	get_tree().create_timer(100.0).timeout.connect(func(): push_error("closeup timed out"); get_tree().quit())
	var a := OS.get_cmdline_user_args(); var cols := int(a[1]); var w := CityWorld.new(); add_child(w); w.active = false; var sky := SkyRig.new(); sky.fixed = true; sky.hour = 14.0; w.add_child(sky); w.sky = sky; var arms := Arms.new(); add_child(arms); Moves.setup()
	var o := Vector3(-900, 0, -1500); var cam := Camera3D.new(); cam.fov = 40; add_child(cam); cam.current = true; cam.near = 0.02; var S := a.slice(2); var W := Vector2i(get_viewport().get_visible_rect().size); var out: Image = null
	for x in S: for kv in x.split(";"): if kv.begins_with("who="): PeopleLib.own(Looks.cast(kv.substr(4)).parts)
	PeopleLib.own(Looks.cast("jude").parts); PeopleLib.own(Looks.cast("wren").parts); load("res://dev/plain.gd").run(get_viewport()); print("closeup textures ", Time.get_ticks_msec())
	var figs := {}; var LOOKS := [Looks.cast("jude"), Looks.cast("wren")]
	for i in S.size():
		var q := {}
		for kv in S[i].split(";"): var x := kv.split("="); q[x[0]] = x[1] if x.size() > 1 else "1"
		var fem: bool = q.has("f"); for n in figs: figs[n].visible = false
		var r := Rig.new(Looks.cast(q.who) if q.has("who") else LOOKS[int(fem)], true); add_child(r); r.set_process(false); figs[i] = r; r.position = o; r.play(q.get("clip", "idle"), 0.0); r.seek(float(q.get("t", "0.3"))); var u := r.upper()
		if q.has("gun"): arms.equip(r, q.gun)
		if q.has("small"): arms.give(r, q.small)
		if q.has("hold"): r.upper().pose(q.hold, float(q.get("ht", "0.27")), 0.0, false)
		if q.has("fist"): r.fist = float(q.fist)
		if q.get("up", "") in ["raimp", "aimp", "tubep"]: u.pose(q.up, float(q.get("x", "0")), 0.01)
		elif q.has("up"): u.play(q.up, 0.01, false)
		for k in 40: r.advance(0.0001 if k > 34 else 0.02 if q.has("run") else 0.0)
		if not q.has("run"): r.seek(float(q.get("t", "0.3")))
		for k in 30: r.core.step(r.k, 0.016, r.sk); if not q.has("run"): r.seek(float(q.get("t", "0.3")))
		r.set_lod(3)
		var b: Transform3D = r.sk.global_transform * r.sk.get_bone_global_pose(r.sk.find_bone(q.get("at", "hand_l"))); var c := b.origin + Vector3(float(q.get("ox", "0")), float(q.get("oy", "0")), float(q.get("oz", "0"))); var d := float(q.get("d", "0.45")); var y := deg_to_rad(float(q.get("yaw", "0"))); var p := deg_to_rad(float(q.get("pitch", "0")))
		cam.position = c + Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * d; cam.look_at(c)
		for z in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8)
		if out == null: W = im.get_size(); out = Image.create(W.x * cols, W.y * ceili(S.size() / float(cols)), false, Image.FORMAT_RGB8)
		out.blit_rect(im, Rect2i(0, 0, W.x, W.y), Vector2i((i % cols) * W.x, i / cols * W.y))
	out.save_jpg(a[0], 0.93); print("closeup ", a[0]); get_tree().quit()
