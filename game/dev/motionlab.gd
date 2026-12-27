extends Node3D
## Movement studio. args: out.png hour cols yaw row ...   row = clip@from-to (a strip of poses) or drive=script (strobe picture of free movement)
const LOOKS := [{parts = ["head_jude", "hair_jude", "jude_m", "hands_jude", "jeans_jude", "boot_jude"], col = ["#bd8c6e", "#2f221b", "#33475c", "#31435c", "#5a3d28"]}, {parts = ["head_wren", "hair_wren", "wren_f", "hands_wren", "jeans_f", "boot_f"], col = ["#c99c80", "#532a16", "#2c211c", "#26303f", "#2a1d16"]}]
const SC := {"duck": [[0.8, -1, 0], [2.4, 0, 1.0], [2.0, 90, 1.0], [1.5, -1, 0]], "drunk": [[0.6, -1, 0], [4.0, 0, 0.6], [1.5, -1, 0]], "hurt": [[0.6, -1, 0], [4.0, 0, 0.7], [1.5, -1, 0]], "gut": [[0.6, -1, 0], [4.0, 0, 0.9], [1.5, -1, 0]], "old": [[0.6, -1, 0], [4.0, 0, 0.6], [1.5, -1, 0]], "strafe": [[0.5, -1, 0], [1.8, 90, 1.4, 0], [1.8, 270, 1.4, 0], [1.8, 180, 1.2, 0], [1.8, 0, 1.5, 0], [1.2, -1, 0]], "walk": [[0.6, -1, 0], [3.0, 0, 1.35], [2.0, -1, 0]], "run": [[0.5, -1, 0], [3.2, 0, 3.6], [2.2, -1, 0]], "sprint": [[0.5, -1, 0], [4.0, 0, 5.8], [2.5, -1, 0]], "turn90": [[0.5, -1, 0], [2.0, 0, 1.4], [2.5, 90, 1.4], [1.5, -1, 0]], "turn180": [[0.5, -1, 0], [2.0, 0, 3.6], [2.5, 180, 3.6], [1.5, -1, 0]], "spin": [[0.8, -1, 0], [0.5, 180, 1.3], [1.5, -1, 0]], "zig": [[0.4, -1, 0], [1.0, 0, 3.6], [1.0, 60, 3.6], [1.0, 330, 3.6], [1.0, 45, 5.8], [1.5, -1, 0]], "tap": [[0.5, -1, 0], [0.25, 0, 1.4], [1.2, -1, 0], [0.25, 0, 1.4], [1.5, -1, 0]], "up": [[0.4, -1, 0], [2.0, 0, 1.4], [2.0, 0, 3.6], [2.0, 0, 5.8], [1.5, 0, 1.4], [1.0, -1, 0]]}
## free movement by stick, sampled between two moments: a figure for every column, turned as it is in the world
func drive_row(name_: String, t0: float, t1: float, cols: int, dx: float, y0: Vector3, fem: bool, yaw: float) -> void:
	var M := Moves.core; var k: int = M.add(fem); M.play(k, Moves.id["stand0"], 0.0, 1.0, true); M.body(k, Vector3.ZERO, 0.0, Vector3.ZERO); M.step(k, 1.0 / 60, null); M.roam(k, {"strafe": 257, "duck": 32, "drunk": 8, "hurt": 16, "gut": 8192, "old": 4}.get(name_, 1), 0.2); var p := Vector3.ZERO; var y := 0.0; var t := 0.0; var c := 0; var v := 0.0
	for s in SC[name_]:
		for i in roundi(s[0] * 60):
			var gy := y if s[1] < 0 else deg_to_rad(s[1]); var g := Vector3.ZERO if s[1] < 0 else Vector3(sin(gy), 0, cos(gy)) * float(s[2]); if s.size() > 3: gy = deg_to_rad(s[3])
			var o: Vector4 = M.drive(k, 1.0 / 60, g.x, g.z, gy, 0.0, 0.0); var vel := Vector3(o.x, 0, o.y); v = vel.length(); y = o.z; p += vel / 60.0; M.body(k, p, y, vel); t += 1.0 / 60
			var want := c < cols and t >= t0 + (t1 - t0) * c / float(cols - 1); var f: Rig = null
			if want: f = figure(fem); f.position = y0 + Vector3((c - (cols - 1) * 0.5) * dx, 0, 0)
			var q: Vector4 = M.step(k, 1.0 / 60, f.sk if f else null)
			if f: f.rotation.y = deg_to_rad(yaw) + y + q.z; c += 1
	M.drop(k)
func figure(fem := false) -> Rig: var r := Rig.new(LOOKS[1 if fem else 0], true); add_child(r); r.set_process(false); return r
func _ready() -> void:
	get_tree().create_timer(80.0).timeout.connect(func(): push_error("lab timed out"); get_tree().quit()); var a := OS.get_cmdline_user_args(); var cols := int(a[2]); var yaw := float(a[3]); var cl := a.slice(4); var w := CityWorld.new(); add_child(w); w.active = false; var sky := SkyRig.new(); sky.fixed = true; sky.hour = float(a[1]); w.add_child(sky); w.sky = sky; var o := Vector3(-900, 0, -1500); var dx := float(OS.get_environment("DX")) if OS.has_environment("DX") else 1.25; var dy := 2.25
	print("moves ", Moves.setup(), " clips ", Moves.list.size(), " rows ", Moves.core.rows() if Moves.core else -1); var M := Moves.core; var fl := StandardMaterial3D.new(); fl.albedo_color = Color(0.3, 0.3, 0.31); var ov := CanvasLayer.new(); add_child(ov); var W := get_viewport().get_visible_rect().size
	for r in cl.size():
		var g := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3(cols * dx + 1, 0.04, 2.6); g.mesh = bx; g.material_override = fl; g.position = o + Vector3(0, -r * dy - 0.02, 0); add_child(g); var q := cl[r].split("@"); var fem := q[0].begins_with("+"); var cn := q[0].trim_prefix("+"); var dr := cn.begins_with("drive:"); var i: int = 0 if dr else Moves.id[cn]; var t0 := 0.0; var t1: float = 2.0 if dr else M.length(i)
		if q.size() > 1: t0 = float(q[1].split("-")[0]); t1 = float(q[1].split("-")[1])
		if dr: drive_row(cn.trim_prefix("drive:"), t0, t1, cols, dx, o + Vector3(0, -r * dy, 0), fem, yaw)
		else: for c in cols:
			var f := figure(fem); f.position = o + Vector3((c - (cols - 1) * 0.5) * dx, -r * dy, 0); f.rotation_degrees.y = yaw; var k: int = M.add(fem); M.play(k, i, 0.0, 1.0, true); M.seek(k, lerpf(t0, t1, c / float(maxi(cols - 1, 1)))); M.step(k, 0.0, f.sk); M.drop(k)
		var t2 := Label.new(); t2.text = "%s  %.2f-%.2f" % [cn, t0, t1]; t2.add_theme_font_size_override("font_size", 14); t2.position = Vector2(4, 4 + W.y * r / cl.size()); ov.add_child(t2)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = cl.size() * dy; add_child(cam); cam.position = o + Vector3(0, -(cl.size() - 1) * dy * 0.5 + 0.98 + 3.0, 30); cam.look_at(o + Vector3(0, -(cl.size() - 1) * dy * 0.5 + 0.98, 0)); cam.current = true; cam.far = 80
	for z in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
