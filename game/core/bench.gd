class_name Bench extends Node
## The built-in performance test (Settings > Performance test). Rides through the three cities and along a country road by day and by night, measures every
## single picture, then switches parts of the picture off one after the other to see what each of them costs on this very phone. The report can be copied.
signal finished(report: String)
var slow_ := 8.0; var long_ := []; var built := 0
## name, from, to, hour, wet, metres a second, seconds
const LEGS := [
	["Port Maren, afternoon", Vector3(-470, 0, 262), Vector3(420, 0, 180), 15.5, 0.0, 17.0, 16.0],
	["Port Maren, rainy night", Vector3(300, 0, -100), Vector3(-300, 0, 262), 22.0, 1.0, 17.0, 16.0],
	["Country road, fast", Vector3(478, 0, -2560), Vector3(330, 0, -1337), 11.0, 0.0, 32.0, 14.0],
	["Aldermoor, evening", Vector3(478, 0, -2600), Vector3(560, 0, -2930), 17.8, 0.0, 12.0, 16.0],
	["Cinder Wells, night", Vector3(3292, 0, -1690), Vector3(3292, 0, -2380), 21.5, 0.0, 17.0, 16.0],
	["Fire and smoke", Vector3(-470, 0, 262), Vector3(-300, 0, 262), 18.6, 0.0, 0.0, 9.0]]
## places for the second part: name, position, direction (degrees), hour
const VIEWS := [["street by day", Vector3(-440, 0, 262), 90.0, 14.0], ["boulevard at night", Vector3(3288, 0, -1900), 180.0, 21.5]]
var rid: RID; var path := PackedVector3Array(); var cum := PackedFloat32Array(); var s := 0.0; var v := 0.0; var look := Vector3.FORWARD; var riding := false; var rec := false
var ft := PackedFloat32Array(); var gt := PackedFloat32Array(); var ct := PackedFloat32Array(); var st := PackedFloat32Array(); var pt := PackedFloat32Array(); var dr := 0.0; var tr := 0.0; var last := 0; var t_p := 0; var t_f := 0; var late := {}; var rows := []; var lines := PackedStringArray(); var lab: Label; var stop := false; var quiet := false; var ends: Array[Node] = []; var t_i := 0
class Mark extends Node:                       # stands first or last in the queue, to time everybody in between
	var b: Bench; var last_ := false
	func _process(_dt: float) -> void:
		if last_: b.st.append((Time.get_ticks_usec() - b.t_p) / 1000.0) if b.rec else null
		else: b.t_p = Time.get_ticks_usec(); b.t_i = b.t_p
	func _physics_process(_dt: float) -> void:
		if last_: b.pt.append((Time.get_ticks_usec() - b.t_f) / 1000.0) if b.rec else null
		else: b.t_f = Time.get_ticks_usec(); b.t_i = b.t_f
class Post extends Node:                       # stands behind one part of the game and notes how long that part took
	var b: Bench; var who := ""
	func _process(_dt: float) -> void: Meter.lap(who, b.t_i); b.t_i = Time.get_ticks_usec()
	func _physics_process(_dt: float) -> void: Meter.lap(who + " (physics)", b.t_i); b.t_i = Time.get_ticks_usec()
func _ready() -> void:
	process_priority = 900; process_physics_priority = -900; rid = get_tree().root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rid, true)
	for k in 2: var m := Mark.new(); m.b = self; m.last_ = k == 1; m.process_priority = -1000 if k == 0 else 1000; m.process_physics_priority = -1000 if k == 0 else 1000; add_child(m); ends.append(m)
func _posts() -> void:
	var M: Node = Game.main; for n in M.get_children(): var p := Post.new(); p.b = self; p.who = String(n.name).to_lower() if not n is CityWorld else "world"; p.name = "post_" + p.who.validate_node_name(); M.add_child(p); M.move_child(p, n.get_index() + 1); ends.append(p)
func _exit_tree() -> void: for n in ends: if is_instance_valid(n) and n.get_parent() != self: n.queue_free()
func _process(dt: float) -> void:
	var now := Time.get_ticks_usec()
	if riding:
		s = minf(s + v * minf(dt, 0.1), cum[-1] - 12.0); var c: FollowCam = Game.cam; var p := _at(s); var d := _at(s + 11.0) - p; look = look.lerp(d.normalized(), 1.0 - exp(-dt * 3.0)).normalized(); c.position = p + Vector3(0, 2.3, 0) - look * 1.0; c.rotation = Vector3(asin(clampf(look.y, -0.5, 0.5)) - 0.03, atan2(-look.x, -look.z), 0); c.fov = 64.0
	if rec and last > 0:
		var f := (now - last) / 1000.0; ft.append(f); gt.append(RenderingServer.viewport_get_measured_render_time_gpu(rid)); ct.append(RenderingServer.viewport_get_measured_render_time_cpu(rid) + RenderingServer.get_frame_setup_time_cpu())
		dr += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME); tr += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		if f > 34.0 or (ft.size() > 30 and f > 2.5 * _mid(ft)):                          # a hitch: who was busy?
			var who := "engine"; var most := 3000
			for k: String in Meter.now_: if int(Meter.now_[k]) > most: most = int(Meter.now_[k]); who = k
			var r: Array = late.get(who, [0, 0.0]); r[0] += 1; r[1] = maxf(r[1], f); late[who] = r
	if rec and quiet:                                                                   # my own runs: every long picture with everything that happened in it
		var b_ := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW)); var f_ := (now - last) / 1000.0
		if last > 0 and f_ > slow_: long_.append([f_, Meter.now_.duplicate(), b_ - built, s])
		built = b_
	Meter.now_ = {}; last = now
func _physics_process(_dt: float) -> void:
	if not riding: return
	var P: Player = Game.player; var p := _at(s); var d := (_at(s + 4.0) - p).normalized(); P.global_position = p + Vector3(0, 0.3, 0); P.velocity = d * v; P.yaw = atan2(d.x, d.z)
func _at(d: float) -> Vector3:
	var i := clampi(cum.bsearch(d), 1, cum.size() - 1); return path[i - 1].lerp(path[i], clampf((d - cum[i - 1]) / maxf(cum[i] - cum[i - 1], 0.001), 0.0, 1.0))
static func _mid(a: PackedFloat32Array) -> float: var b := a.duplicate(); b.sort(); return b[b.size() / 2] if b.size() else 0.0
static func _mean(a: PackedFloat32Array) -> float:
	var q := 0.0; for x in a: q += x
	return q / maxi(a.size(), 1)
static func _low(a: PackedFloat32Array) -> float:                     # the slowest hundredth of all pictures, as a frame rate
	var b := a.duplicate(); b.sort(); var n := maxi(b.size() / 100, 1); var q := 0.0; for i in n: q += b[b.size() - 1 - i]
	return 1000.0 * n / maxf(q, 0.001)
func _clear() -> void: ft.clear(); gt.clear(); ct.clear(); st.clear(); pt.clear(); dr = 0.0; tr = 0.0; last = 0; late = {}; Meter.clear()
func _say(t: String) -> void:
	if quiet or Game.hud == null: return
	if lab == null: lab = UI.label("", 24, UI.SALT, UI.semi); lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; lab.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); lab.offset_top = 20; var l := CanvasLayer.new(); l.layer = 60; add_child(l); l.add_child(lab)
	lab.text = t
func _wait(secs: float) -> void:
	var t0 := Time.get_ticks_msec(); while Time.get_ticks_msec() - t0 < secs * 1000.0 and not stop: await get_tree().process_frame
func _input(e: InputEvent) -> void:
	if quiet or not (e is InputEventScreenTouch and e.pressed or e.is_action_pressed("ui_cancel")): return
	if e is InputEventScreenTouch and e.index < 2: return                              # three fingers end the test early
	stop = true
## Prepares a place: far from anybody's business, at a given hour
func _stand(at: Vector3, yaw: float, hour: float, wet: float) -> void:
	var P: Player = Game.player; riding = false; P.state = Player.SCENE; P.visible = false; P.god = true; await Game.main.place(at, yaw); P.state = Player.SCENE; P.cs.disabled = true; P.visible = false; var S: SkyRig = Game.sky; S.hour = hour; S.fixed = true; S.wet = wet; S.rain = wet; S.rain_target = wet; S._sky_t = 0.0
func ride(L: Array) -> Dictionary:
	var a: Vector3 = L[1]; var b: Vector3 = L[2]; a.y = Game.world.height(a.x, a.z); b.y = Game.world.height(b.x, b.z); path = Game.nav.route(a, b, b - a)
	if path.size() < 3: return {}
	cum = Nav.cumulate(path); s = 0.0; v = L[5]; look = (_at(9.0) - _at(0.0)).normalized(); await _stand(path[0], atan2(look.x, look.z), L[3], L[4]); riding = true; var full: float = v; v = 0.0; await _wait(3.0); v = full; await _wait(0.6); _clear(); Meter.on = true; rec = true
	if L[5] < 1.0:
		for i in 5: if not stop: _burn(i); await _wait(L[6] / 5.0)
	else: await _wait(minf(L[6], (cum[-1] - 14.0) / maxf(v, 0.1)))
	rec = false; Meter.on = false; riding = false; var n := maxi(ft.size(), 1)
	var o := {name = L[0], fps = 1000.0 / maxf(_mean(ft), 0.001), low = _low(ft), long = Array(ft).max() if ft.size() else 0.0, gpu = _mean(gt), cpu = _mean(ct), idle = _mean(st), phys = _mean(pt), draws = int(dr / n), tris = int(tr / n), late = late.duplicate(true), table = Meter.table(), n = n}; rows.append(o); return o
func _burn(i: int) -> void:
	var c: FollowCam = Game.cam; var p: Vector3 = c.global_position - c.global_basis.z * (8.0 + i * 2.5) + c.global_basis.x * (i - 2) * 2.2; p.y = Game.world.height(p.x, p.z) + 0.4; Game.fx.explosion(p, 5.0, 0.0, null, null); Game.fx.fire_pool(p, 1.6, 8.0, null)
## One view, with parts of the picture taken away one after the other: [what, graphics ms, whole picture ms, draws, triangles]
func parts(V: Array) -> Array:
	var a: Vector3 = V[1]; a.y = Game.world.height(a.x, a.z); var q: Array = Game.nav.nearest_lane(a, Vector3.ZERO, 3); if q.size(): a = q[3]
	await _stand(a, deg_to_rad(V[2]), V[3], 0.0); var c: FollowCam = Game.cam; var P: Player = Game.player; c.cine = true; c.position = P.global_position + Vector3(0, 2.0, 0); c.rotation = Vector3(-0.03, P.yaw + PI, 0); c.fov = 64.0; await _wait(4.0)
	var W: CityWorld = Game.world; var vp := get_tree().root; var sun: Light3D = Game.sky.sun; var env: Environment = Game.sky.env; var sc := vp.scaling_3d_scale; var aa := vp.msaa_3d; var gl := env.glow_enabled; var sh := sun.shadow_enabled; var out := []
	var hide := func(L: Array) -> Callable: return func(on: bool) -> void: for n in L: if is_instance_valid(n): n.visible = on
	var walls := []; var ground := []; var other := []; for k in W.cells: for m in W.cells[k].node.get_children(): if m is MeshInstance3D: (ground if m.mesh == W.cells[k].data.mesh else other).append(m)
	for m in W.get_children(): if m is MeshInstance3D and m != W.water and not W.far_ground.values().has(m) and not W.groups.values().has(m): walls.append(m)
	var props := []; for k in W.props.kinds: for m in W.props.kinds[k].mm: if m and m.visible: props.append(m)
	var T := [["everything", func(_on): pass], ["no shadows", func(on): sun.shadow_enabled = sh if on else false], ["no edge smoothing", func(on): vp.msaa_3d = aa if on else Viewport.MSAA_DISABLED], ["no glow", func(on): env.glow_enabled = gl if on else false], ["half the pixels", func(on): vp.scaling_3d_scale = sc if on else sc * 0.707], ["quarter of the pixels", func(on): vp.scaling_3d_scale = sc if on else sc * 0.5],
		["no walls", hide.call(walls)], ["no built detail", hide.call(other)], ["no ground", hide.call(ground)], ["no props and trees", hide.call(props + W.tree_nodes)], ["no grass", hide.call([W.grass])], ["no cars", hide.call(Vehicle.live.duplicate() + Game.traffic.mm.values())], ["no people", hide.call(Game.crowd.peds.duplicate())], ["no water, no sky", hide.call([W.water, Game.sky.dome])], ["everything again", func(_on): pass]]
	get_tree().paused = true; process_mode = Node.PROCESS_MODE_ALWAYS
	for t in T:
		if stop: break
		var f: Callable = t[1]; f.call(false); await _wait(0.45); _clear(); rec = true; await _wait(1.1); rec = false; f.call(true); var n := maxi(ft.size(), 1); out.append([t[0], _mean(gt), _mean(ft), int(dr / n), int(tr / n)])
	get_tree().paused = false; process_mode = Node.PROCESS_MODE_INHERIT; return out
func phone() -> PackedStringArray:
	var o := PackedStringArray(); var m := OS.get_memory_info(); var z := DisplayServer.window_get_size(); o.append("SALTLINE performance report   version %s   %s" % [ProjectSettings.get_setting("application/config/version", "?"), Time.get_datetime_string_from_system(false, true)])
	o.append("%s   %s %s   %s   %s   %d cores   %.1f GB memory" % [OS.get_model_name(), OS.get_name(), OS.get_version(), RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_api_version(), OS.get_processor_count(), float(m.get("physical", 0)) / 1073741824.0])
	o.append("screen %d x %d at %d Hz   quality %s   sharpness %d %%   automatic %s" % [z.x, z.y, roundi(DisplayServer.screen_get_refresh_rate()), ["Low", "Medium", "High", "Ultra"][int(Store.set_.quality)], roundi(get_tree().root.scaling_3d_scale * 100.0), "on" if int(Store.set_.auto) == 1 else "off"])
	var G: Pace = Game.pace; o.append("in play before the test: aim %d of %s fps   last look %.0f fps   processor %.1f ms   physics step %.1f ms   graphics %.1f ms   crowd %d %%   up %d down %d   next try after %d s" % [G.rate(), str(G.rates), G.fps, G.cpu, G.tick, G.gpu, roundi(G.crowd * 100.0), G.up, G.down, roundi(G.wait_)]); return o
func run(which := [], second := true) -> String:
	var drawn0 := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW))
	var P: Player = Game.player; Game.pace.process_mode = Node.PROCESS_MODE_DISABLED; var cap := Engine.max_fps; Engine.max_fps = 0; Game.law.clear(true); Game.law.enabled = false; Game.hud.show = false; P.input.locked = true; Game.cam.cine = true; _posts(); lines = phone(); Quality.apply(int(Store.set_.quality), float(Store.set_.scale), float(Store.set_.crowd)); var N := which.size() if which.size() else LEGS.size(); var i := 0
	for k in (which if which.size() else range(LEGS.size())):
		if stop: break
		i += 1; _say("Performance test %d of %d   %s" % [i, N + (VIEWS.size() if second else 0), LEGS[k][0]]); var o := await ride(LEGS[k]); if o.is_empty(): lines.append("%-24s no road" % LEGS[k][0]); continue
		lines.append("%-24s %3d fps   slowest 1%% %3d fps   longest %d ms   graphics %.1f   drawing list %.1f   game %.1f   physics %.1f ms   %d draws   %dk triangles" % [o.name, roundi(o.fps), roundi(o.low), roundi(o.long), o.gpu, o.cpu, o.idle, o.phys, o.draws, o.tris / 1000])
		var h := ""; for w: String in o.late: h += "   %s %dx up to %d ms" % [w, o.late[w][0], roundi(o.late[w][1])]
		if h != "": lines.append("   hitches:" + h)
	var info := RenderingServer.get_rendering_info; var draw_ := int(info.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW)) - drawn0
	if second:
		for V in VIEWS:
			if stop: break
			i += 1; _say("Performance test %d of %d   what costs what: %s" % [i, N + VIEWS.size(), V[0]]); var L := await parts(V); lines.append("What costs what, %s (graphics ms / whole picture ms / draws / triangles)" % V[0]); for r in L: lines.append("   %-24s %5.1f  %5.1f   %4d  %5dk" % [r[0], r[1], r[2], r[3], r[4] / 1000])
	lines.append("memory: pictures and shapes %d MB, game %d MB, highest %d MB" % [int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0), int(OS.get_static_memory_usage() / 1048576.0), int(OS.get_static_memory_peak_usage() / 1048576.0)])
	lines.append("drawing programs built: ahead of time %d, in the middle of a picture %d while loading, %d during the rides" % [int(info.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH)) + int(info.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE)), drawn0, draw_])
	if stop: lines.append("(ended early)")
	Engine.max_fps = cap; P.input.locked = false; Game.hud.show = true; Game.law.enabled = true; P.visible = true; P.god = false; P.cs.disabled = false; P.state = Player.FOOT; Game.cam.cine = false; Game.sky.fixed = false; Game.pace.process_mode = Node.PROCESS_MODE_INHERIT; if lab: lab.text = ""
	var t := "\n".join(lines); finished.emit(t); return t
