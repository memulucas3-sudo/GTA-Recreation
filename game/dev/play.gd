extends Node
## Scripted play-testing: loads the real game, then runs steps like "at x z yaw", "wait 2", "hold move 0 1", "press car", "shot name", "say".
var main: Node; var steps: PackedStringArray; var held := {}; var cam_y := 0.0; var out := ""; var first := true
func _ready() -> void:
	process_priority = -10; process_physics_priority = -10; out = OS.get_environment("OUT"); main = load("res://main.tscn").instantiate(); add_child(main); steps = " ".join(OS.get_cmdline_user_args()).split(";"); get_tree().create_timer(float(OS.get_environment("LIMIT")) if OS.has_environment("LIMIT") else 400.0, true, false, true).timeout.connect(func(): print("LIMIT"); get_tree().quit()); _run()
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
			"car": var v: Vehicle = Game.traffic.take(a[1], Transform3D(Basis(Vector3.UP, pl.yaw + deg_to_rad(float(a[4]) if a.size() > 4 else 0.0)), pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0.05, float(a[3]))), Vehicle.PHYS, a[5] if a.size() > 5 else null); v.owner_tag = "test"
			"gun": pl.give_gun(a[1], 200)
			"road":                                 # road x z [kind]: stand (or sit in a car) on the nearest lane, facing along it
				var q := Vector3(float(a[1]), 0, float(a[2])); q.y = Game.world.height(q.x, q.z); var e: Array = Game.nav.nearest_lane(q, Vector3.ZERO, 80.0); var d: Vector3 = e[4]; await main.place(e[3], atan2(d.x, d.z))
				if a.size() > 3:
					for c in Game.traffic.cars.duplicate(): if c.v.global_position.distance_to(pl.global_position) < 14.0: Game.traffic.give(c.v)
					var v: Vehicle = Game.traffic.take(a[3], Transform3D(Basis(Vector3.UP, pl.yaw), pl.global_position + Vector3(0, 0.05, 0)), Vehicle.PHYS); v.owner_tag = "test"; pl.seat_i = 0; pl._board(v); pl.cs.disabled = true; pl._sit(v)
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
			"stat": print("phys %.2f ms  idle %.2f ms  nodes %d" % [Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000, Performance.get_monitor(Performance.TIME_PROCESS) * 1000, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
	get_tree().quit()
func _ms() -> float:
	for i in 3: await get_tree().process_frame
	var t := Time.get_ticks_usec()
	for i in 90: await get_tree().process_frame
	return (Time.get_ticks_usec() - t) / 90000.0
