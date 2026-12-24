extends Node
## Scripted play-testing: loads the real game, then runs steps like "at x z yaw", "wait 2", "hold move 0 1", "press car", "shot name", "say".
var main: Node; var rec := {}; var steps: PackedStringArray; var held := {}; var cam_y := 0.0; var out := ""; var first := true
func _ready() -> void:
	process_priority = -10; process_physics_priority = -10; out = OS.get_environment("OUT"); Store.boot = "test"; main = load("res://main.tscn").instantiate(); add_child(main); steps = " ".join(OS.get_cmdline_user_args()).split(";"); get_tree().create_timer(float(OS.get_environment("LIMIT")) if OS.has_environment("LIMIT") else 400.0, true, false, true).timeout.connect(func(): print("LIMIT"); get_tree().quit()); _run()
func _physics_process(_dt: float) -> void:
	if main.input == null: return
	var i: Controls = main.input
	i.t_move = Vector2(held.move[0], held.move[1]) if held.has("move") else Vector2.ZERO; i.t_gas = held.gas[0] if held.has("gas") else 0.0; i.t_brake = held.brake[0] if held.has("brake") else 0.0; i.t_steer = held.steer[0] if held.has("steer") else 0.0
	for k in ["run", "fire", "aim", "hand", "crouch"]: i.t_down[k] = held.has(k)
func _run() -> void:
	RenderingServer.render_loop_enabled = false
	for q in 4: await get_tree().physics_frame
	var pl: Player = main.pl
	for s in steps:
		var a := s.strip_edges().split(" ", false); if a.is_empty(): continue
		match a[0]:
			"at": await main.place(Vector3(float(a[1]), 0, float(a[2])), deg_to_rad(float(a[3]) if a.size() > 3 else 0.0))
			"wait":
				var t: float = Game.time + float(a[1])
				while Game.time < t: await get_tree().process_frame
			"hold": held[a[1]] = Array(a.slice(2)).map(func(x): return float(x))
			"free":
				if a.size() > 1: held.erase(a[1])
				else: held.clear()
			"press": main.input.press(a[1])
			"hour": Game.sky.hour = float(a[1]); Game.sky.fixed = true; Game.sky._sky_t = 0.0
			"wet": Game.sky.wet = float(a[1]); Game.sky.rain = float(a[1])
			"cam": main.cam.yaw = deg_to_rad(float(a[1])); main.cam.pitch = deg_to_rad(float(a[2]) if a.size() > 2 else -8.0)
			"car": var v: Vehicle = Game.traffic.take(a[1], Transform3D(Basis(Vector3.UP, pl.yaw + deg_to_rad(float(a[4]) if a.size() > 4 else 0.0)), _ground(pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0.0, float(a[3])))), Vehicle.PHYS, a[5] if a.size() > 5 else null); v.owner_tag = "test"
			"gun": pl.give_gun(a[1], 200)
			"boom":                                 # blow up the nearest test car
				for v in Vehicle.live.duplicate(): if v.owner_tag == "test": v.explode(pl); break
			"propsat":                              # props overlapping parked cars around the player
				var bx := BoxShape3D.new(); bx.size = Vector3(1.75, 1.1, 4.3); var tot := {}
				for i in Game.traffic.P.size():
					var xf: Transform3D = Game.traffic.spot_xf(i)
					if xf.origin.distance_to(pl.global_position) > 110.0 or Game.traffic.spot_kind(i) == "": continue
					var qp := PhysicsShapeQueryParameters3D.new(); qp.shape = bx; qp.transform = xf.translated_local(Vector3(0, 0.85, 0)); qp.collision_mask = 8
					for h in Game.world.get_world_3d().direct_space_state.intersect_shape(qp, 4): var K = Game.world.props.kind_of(h.rid); var kn: String = K.name if K else "?"; tot[kn] = tot.get(kn, 0) + 1
				print("  overlaps ", tot)
			"parkcheck":
				for i in Game.traffic.P.size():
					var q: Array = Game.traffic.P[i]; var at := Vector3(q[0], q[1], q[2])
					if at.distance_to(pl.global_position) > 100.0: continue
					var h := Game.ray(at + Vector3(0, 4, 0), at - Vector3(0, 6, 0), 1); if h.size() and absf(h.position.y - at.y) > 0.12: print("  spot %d %s y %.2f ground %.2f kind %s" % [i, at.snappedf(0.1), at.y, h.position.y, str(q[4])])
			"cars":
				for v in Vehicle.live: if v.global_position.distance_to(pl.global_position) < 26.0: var gy := _ground(v.global_position).y - 0.05; print("  %s vis %s tag %s mode %d pos %s ground %.2f up %.2f hits %d hitp0 %s comp %s sleeping %s" % [v.id, v.vis.position.snappedf(0.01), v.owner_tag, v.mode, v.global_position.snappedf(0.01), gy, v.global_basis.y.y, v.on_ground, v.hitp[0], v.comp, v.sleeping])
			"ped":                                  # ped look x z [team] [gun] : somebody in front of the player
				var at := _ground(pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0.0, float(a[3]))); var lk: Dictionary = Looks.police(3) if a[1] == "cop" else (Looks.tallyman(randi()) if a[1] == "tally" else (Looks.cast(a[1]) if a[1] != "any" else Looks.random(randi(), "midtown"))); var p: Ped = Game.crowd.spawn(lk, at, Ped.STAND); p.yaw = pl.yaw + PI; p.want = p.yaw; p.keep = true
				if a.size() > 4: p.team = a[4]
				if a.size() > 5: p.arm(a[5]); p.foe = pl; p.state = Ped.CHASE; p.hp0 = 90.0; p.hp = 90.0; p.tag = "hostile"
			"road":                                 # road x z [kind]: stand (or sit in a car) on the nearest lane, facing along it
				var q := Vector3(float(a[1]), 0, float(a[2])); q.y = Game.world.height(q.x, q.z); var e: Array = Game.nav.nearest_lane(q, Vector3.ZERO, 80.0); var d: Vector3 = e[4]; await main.place(e[3], atan2(d.x, d.z))
				if a.size() > 3:
					for c in Game.traffic.cars.duplicate(): if c.v.global_position.distance_to(pl.global_position) < 14.0: Game.traffic.give(c.v)
					var v: Vehicle = Game.traffic.take(a[3], Transform3D(Basis(Vector3.UP, pl.yaw), pl.global_position + Vector3(0, 0.05, 0)), Vehicle.PHYS); v.owner_tag = "test"; pl.seat_i = 0; pl._board(v); pl.cs.disabled = true; pl._sit(v)
			"mission":                              # mission id [checkpoint] [limit] [auto]: let it play itself and report what happens
				var Y: Story = Game.story; Y.auto = int(a[4]) if a.size() > 4 else 1; var was := ""; var lim: float = Game.time + (float(a[3]) if a.size() > 3 else 240.0); Y.stage = maxi(Y.stage, Y.LIST.find(Y.info(a[1]))); Y.begin(a[1], int(a[2]) if a.size() > 2 else 0); var c0: float = Game.econ.cash
				while Y.run != null and Game.time < lim:
					var g: String = Game.hud.objective + " | " + str(Y.job.get("cp", "")); if g != was: was = g; print("   %6.1f  cp %s  %s" % [Game.time, str(Y.job.get("cp", "")), Game.hud.objective])
					if OS.has_environment("DBG") and Y.watched and Y.watched.v and fmod(Game.time, 4.0) < 0.017: var R := Y.watched; print("      t %.0f s %.0f of %.0f lost %.1f speed %.1f lane %.1f back %.1f stuck %.1f at %s thr %.2f brk %.2f st %.2f" % [Game.time, R.s, R.cum[-1], R.lost, R.v.speed, R.lane, R.back, R.stuck, R.v.global_position.snappedf(0.1), R.v.thr, R.v.brk, R.v.st])
					await get_tree().process_frame
				print("  ", a[1], " ended" if Y.run == null else " STUCK", "  stage ", Y.stage, " cash ", Game.econ.cash - c0, " fail '", Y.last_fail, "'  state ", pl.state, " pos ", pl.global_position.snappedf(0.1), " foes ", Y.foes.size(), " cars ", Y.cars.size(), " things ", Y.things.size(), " people ", Y.people.keys()); Y.after_death = {}
				if Game.hud.screens.open_: print("   screen ", Game.hud.screens.name_); Game.hud.screens.close()
			"job":                                  # job tow|parcel|race|taxi [index]
				var D: SideJobs = Game.story.side; var Y: Story = Game.story; Y.auto = 1; Y.stage = maxi(Y.stage, 1); D.board(); var x = D.tows[0] if a[1] == "tow" else (D.RACES[int(a[2]) if a.size() > 2 else 0] if a[1] == "race" else null); D.start(a[1], x); var lim: float = Game.time + 200.0; var was := ""
				while Y.run != null and Game.time < lim:
					if Game.hud.objective != was: was = Game.hud.objective; print("   %6.1f  %s" % [Game.time, was])
					await get_tree().process_frame
				print("  job ", a[1], " ended" if Y.run == null else " STUCK", " cash ", Game.econ.cash, " done ", D.done, " state ", pl.state)
				if Game.hud.screens.open_: print("   screen ", Game.hud.screens.name_, " ", Game.hud.screens.data); Game.hud.screens.close()
			"event": Game.story.side._end_event(); Game.story.side.begin_event(a[1], _ground(pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0, float(a[3]))))
			"start": var Y: Story = Game.story; Y.auto = 0; Y.stage = maxi(Y.stage, Y.LIST.find(Y.info(a[1]))); Y.begin(a[1], int(a[2]) if a.size() > 2 else 0)
			"next": Game.story.skip = true          # next line of a scene
			"skip": Game.story.skip_all = true      # leave the scene
			"title": Store.boot = ""; Game.story.title()
			"rec":                                  # rec on ... rec off name : records the buses (real time only)
				for b in ["Master", "World", "Amb", "Voice", "Radio", "Score"]:
					var i := AudioServer.get_bus_index(b)
					if a[1] == "on": var e := AudioEffectRecord.new(); AudioServer.add_bus_effect(i, e); await get_tree().process_frame; e.set_recording_active(true); rec[b] = e
					elif rec.has(b): var w: AudioStreamWAV = rec[b].get_recording(); if w: w.save_to_wav(out + "%s_%s.wav" % [a[2], b])
			"screen": Game.hud.screens.show_(a[1])
			"until":                                # until a goal text appears: until <text> [limit]
				var lim: float = Game.time + 60.0; var tx := " ".join(a.slice(1))
				while Game.time < lim and not Game.hud.objective.contains(tx): await get_tree().process_frame
				print("  goal: ", Game.hud.objective)
			"use":                                  # press whatever the use button offers
				await get_tree().create_timer(0.3).timeout; print("  use: ", Game.act.best.get("label", "nothing")); if Game.act.best.size(): var f: Callable = Game.act.best.call; f.call()
			"keep": Store.save(int(a[1])); print("  saved ", Store.peek(int(a[1])))
			"back":                                 # load a save into the running test (what a scene reload would do)
				Store.pending = JSON.parse_string(FileAccess.get_file_as_string(Store.path(int(a[1])))); Store.restore(); print("  loaded: stage ", Game.story.stage, " cash ", Game.econ.cash, " guns ", pl.guns.keys(), " floats ", Game.story.side.floats.size(), " garage ", Game.econ.garage.size())
			"eval": var e := Expression.new(); e.parse(" ".join(a.slice(1)), ["pl", "Game", "main"]); print("eval ", e.execute([pl, Game, main], self))
			"info": print("%.1fs " % (Time.get_ticks_msec() * 0.001), "t=%.1f state %d act '%s' pos %s speed %.1f car %s hp %.0f cars %d (road %d) peds %d parked %d clip %s fps-cost" % [Game.time, pl.state, pl.act, pl.global_position.snappedf(0.1), pl.speed, pl.car.id if pl.car else "-", pl.hp, Game.traffic.cars.size(), Game.traffic.cars.filter(func(c): return c.v.mode == 1).size(), Game.crowd.peds.size(), Game.traffic.parked.size(), pl.rig.clip])
			"shot":
				RenderingServer.render_loop_enabled = true
				for q in (6 if first else 3): await get_tree().process_frame
				first = false; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + a[1] + ".png"); print("%.1fs shot " % (Time.get_ticks_msec() * 0.001), a[1], " t=%.1f draws %d tris %d" % [Game.time, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]); RenderingServer.render_loop_enabled = false
			"view":                                 # free camera: x y z yaw pitch (relative to the player with "~")
				var c: FollowCam = main.cam; c.cine = a[1] != "off"
				if c.cine:
					var o := Vector3(float(a[2]), float(a[3]), float(a[4])); c.position = pl.global_position + Basis(Vector3.UP, pl.yaw) * o if a[1] == "~" else o; c.rotation = Vector3(deg_to_rad(float(a[6])), deg_to_rad(float(a[5])) + (pl.yaw if a[1] == "~" else 0.0), 0); c.fov = float(a[7]) if a.size() > 7 else 60.0
			"prof":
				var N: Dictionary = {"traffic": Game.traffic, "crowd": Game.crowd, "peds": null, "vehicles": null, "player": pl, "cam": main.cam, "world": main.world, "props": main.world.props, "sky": main.world.sky, "hud": Game.hud, "fx": Game.fx}; var base := await _ms(); print("frame %.2f ms" % base)
				for k in N:
					var L: Array = Game.crowd.peds.duplicate() if k == "peds" else (Vehicle.live.duplicate() if k == "vehicles" else [N[k]]); if L[0] == null: continue
					var st := L.map(func(n): return [n, n.process_mode]); for n in L: n.process_mode = Node.PROCESS_MODE_DISABLED
					var m := await _ms(); print("  without %s: %.2f ms (saves %.2f)" % [k, m, base - m])
					for x in st: x[0].process_mode = x[1]
			"cost": await _cost()
			"quality": Store.set_.quality = int(a[1]); Store.apply(false); print("quality ", a[1])
			"stat": print("phys %.2f ms  idle %.2f ms  nodes %d" % [Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000, Performance.get_monitor(Performance.TIME_PROCESS) * 1000, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
	get_tree().quit()
func _ground(p: Vector3) -> Vector3: var h := Game.ray(p + Vector3(0, 6, 0), p - Vector3(0, 12, 0), 1); return (h.position if h.size() else p) + Vector3(0, 0.05, 0)
func _ms() -> float:
	for i in 3: await get_tree().process_frame
	var t := Time.get_ticks_usec()
	for i in 90: await get_tree().process_frame
	return (Time.get_ticks_usec() - t) / 90000.0
## What each group of things adds to the picture: draws and triangles, seen + in the shadow map
func _ri() -> PackedInt64Array:
	for i in 3: await get_tree().process_frame
	var v := get_viewport().get_viewport_rid(); var o := PackedInt64Array(); for t in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]: for k in [RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME]: o.append(RenderingServer.viewport_get_render_info(v, t, k))
	return o
func _cost() -> void:
	var W: CityWorld = main.world; var G := {"city": [], "rooms": [], "far city": [], "far trees": W.tree_nodes.duplicate(), "grass": [W.grass], "water": [W.water], "cars": Vehicle.live.duplicate(), "people": Game.crowd.peds.duplicate() + [main.pl], "fx": [Game.fx], "props trees": [], "props plants": [], "props other": [], "parked": Game.traffic.mm.values()}
	for c in W.cells:
		for m in W.cells[c].node.get_children(): if m is MeshInstance3D: G["rooms" if m.mesh == W.cells[c].data.room else "city"].append(m)
	for m in W.get_children(): if m is MeshInstance3D and m != W.water: G["far city"].append(m)
	for n in W.props.kinds:
		var K = W.props.kinds[n]; for m in K.mm: if m: G["props trees" if K.tree else ("props plants" if K.soft else "props other")].append(m)
	get_tree().paused = true; var b := await _ri(); print("COST all            seen %4d draws %7d tris   shadow %4d draws %7d tris" % [b[0], b[1], b[2], b[3]])
	for g in G:
		var L: Array = G[g].filter(func(n): return n.visible); for n in L: n.visible = false
		var q := await _ri(); for n in L: n.visible = true
		print("COST %-14s seen %4d draws %7d tris   shadow %4d draws %7d tris" % [g, b[0] - q[0], b[1] - q[1], b[2] - q[2], b[3] - q[3]])
	get_tree().paused = false
