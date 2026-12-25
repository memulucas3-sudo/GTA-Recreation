extends Node
## Scripted play-testing: loads the real game, then runs steps like "at x z yaw", "wait 2", "hold move 0 1", "press car", "shot name", "say".
var main: Node; var rec := {}; var steps: PackedStringArray; var held := {}; var cam_y := 0.0; var out := ""; var first := true; var shop_i := -1
func _ready() -> void:
	process_priority = -10; process_physics_priority = -10; out = OS.get_environment("OUT"); Store.boot = "test"; main = load("res://main.tscn").instantiate(); add_child(main); steps = " ".join(OS.get_cmdline_user_args()).split(";"); _limit(); _run()
func _limit() -> void:                       # by the clock on the wall: with fixed steps the game's own time races ahead while loading
	var t0 := Time.get_ticks_msec(); var most := float(OS.get_environment("LIMIT")) if OS.has_environment("LIMIT") else 400.0
	while Time.get_ticks_msec() - t0 < most * 1000.0: await get_tree().process_frame
	print("LIMIT"); get_tree().quit()
func _physics_process(_dt: float) -> void:
	if main.input == null: return
	var i: Controls = main.input
	i.t_move = Vector2(held.move[0], held.move[1]) if held.has("move") else Vector2.ZERO; i.t_gas = held.gas[0] if held.has("gas") else 0.0; i.t_brake = held.brake[0] if held.has("brake") else 0.0; i.t_steer = held.steer[0] if held.has("steer") else 0.0
	for k in ["run", "fire", "aim", "hand", "crouch"]: i.t_down[k] = held.has(k)
func _run() -> void:
	RenderingServer.render_loop_enabled = false
	for q in 4: await get_tree().physics_frame
	preload("res://dev/plain.gd").run(get_viewport())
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
			"shop":                                 # shop kind [style|-] [n-th nearest] [name...] : stand on the pavement before it
				var L := []; var W: Rooms = Game.rooms; var o := pl.global_position; var nm := " ".join(a.slice(4))
				for i in W.rows.size(): var r: Array = W.rows[i]; if (a[1] == "-" or Rooms.KIND[int(r[6])] == a[1]) and (a.size() < 3 or a[2] == "-" or Rooms.STYLE[int(r[5])] == a[2]) and (nm == "" or r[12] == nm): L.append([Vector2(r[0] - o.x, r[2] - o.z).length(), i])
				L.sort(); var i_: int = L[int(a[3]) if a.size() > 3 else 0][1]; var r_: Array = W.rows[i_]; var R := Rooms.Room.new(); R.xf = Transform3D(Basis(Vector3.UP, float(r_[3])), Vector3(r_[0], r_[1], r_[2])); R.k = float(r_[4]) / 5.0; R.style = int(r_[5]); var q := R.spot(R.mid(), -1.7); shop_i = i_
				await main.place(q + Vector3(0, 0.2, 0), R.yaw(180.0)); main.cam.yaw = R.yaw(180.0); main.cam.pitch = -0.06; print("  shop ", i_, " ", Rooms.KIND[int(r_[6])], " ", Rooms.STYLE[int(r_[5])], " sign ", r_[7], " '", r_[12], "' at ", Vector3(r_[0], r_[1], r_[2]).snappedf(0.1), " width ", r_[4], " player ", pl.global_position.snappedf(0.1))
			"go":                                   # go desk|keeper|out|x y : walk there through the shop
				var R: Rooms.Room = Game.rooms.live.get(shop_i)
				if R == null: print("  no such room standing"); continue
				var g := R.step(); if a[1] == "desk": g = R.spot(R.K.meta.desk[0], R.K.meta.desk[1])
				elif a[1] == "keeper": g = R.spot(R.K.meta.keeper[0], R.K.meta.keeper[1])
				elif a[1] != "out": g = R.spot(float(a[1]), float(a[2]))
				var P: PackedVector3Array = Game.rooms.way(R, pl.global_position, g); var pi := 0; var t0: float = Game.time
				while pi < P.size() and Game.time - t0 < 14.0:
					var d := P[pi] - pl.global_position; d.y = 0.0; if d.length() < 0.22: pi += 1; continue
					main.cam.yaw = lerp_angle(main.cam.yaw, atan2(d.x, d.z), 0.25); var u := Basis(Vector3.UP, -main.cam.yaw) * d.normalized(); held.move = [-u.x * 0.55, u.z * 0.55]; await get_tree().physics_frame
				held.erase("move"); print("  walked to ", a[1], " in ", snappedf(Game.time - t0, 0.1), " s, now ", R.at(pl.global_position).snappedf(0.01), " in the room: ", Game.rooms.here == R, " offer ", Game.act.best.get("label", "-"))
			"tour":                                 # tour part parts : into every place with a name, up to the counter, opens it, buys the first thing, out again
				var W: Rooms = Game.rooms; var L := []; for i in W.rows.size(): if W.rows[i][12] != "": L.append(i)
				Game.econ.cash = 90000.0; Game.law.enabled = false; var good := 0; var all_ := 0
				for n in L.size():
					if n % int(a[2]) != int(a[1]): continue
					var rr: Array = W.rows[L[n]]; var R0 := Rooms.Room.new(); R0.xf = Transform3D(Basis(Vector3.UP, float(rr[3])), Vector3(rr[0], rr[1], rr[2])); R0.k = float(rr[4]) / 5.0; R0.style = int(rr[5]); shop_i = L[n]; all_ += 1
					await main.place(R0.spot(R0.mid(), -1.7) + Vector3(0, 0.2, 0), R0.yaw(180.0)); main.cam.yaw = R0.yaw(180.0); var t0: float = Game.time; var why := ""
					while Game.time - t0 < 5.0 and not (W.live.has(shop_i) and W.live[shop_i].lv == 2 and W.live[shop_i].staffed): await get_tree().physics_frame
					var R: Rooms.Room = W.live.get(shop_i); if R == null or R.lv != 2: print("  %-26s room does not open" % rr[12]); continue
					for part in 2:
						var g: Vector3 = R.spot(R.K.meta.desk[0], R.K.meta.desk[1]) if part == 0 else R.step(); var P := W.way(R, pl.global_position, g); var pi := 0; t0 = Game.time
						while pi < P.size() and Game.time - t0 < 9.0:
							var d := P[pi] - pl.global_position; d.y = 0.0; if d.length() < 0.25: pi += 1; continue
							main.cam.yaw = atan2(d.x, d.z); held.move = [0.0, 0.6]; await get_tree().physics_frame
						held.erase("move"); var e := g - pl.global_position; e.y = 0.0
						if e.length() > 0.7: why += " %s not reached (%.1f m off)" % [["counter", "street"][part], e.length()]
						if part == 1: continue
						for q in 14: await get_tree().physics_frame
						var B: Dictionary = Game.act.best; var cash: float = Game.econ.cash; var lab: String = B.get("label", "")
						if lab == "" or not B.has("call"): why += " nothing offered"; continue
						(B.call as Callable).call(); for q in 12: await get_tree().process_frame
						if not Game.hud.screens.open_: why += " no menu opens"; continue
						var bt := []; var st := [Game.hud.screens.body]
						while st.size():
							var c: Node = st.pop_back()
							if c == null: continue
							if c is Button and not c.disabled: bt.append(c)
							st.append_array(c.get_children())
						var nm: String = Game.hud.screens.name_; why += "  [%s, %d buttons]" % [lab, bt.size()]; if bt.is_empty(): why += " EMPTY MENU"
						Game.hud.screens.close(); for q in 4: await get_tree().process_frame
						if nm == "": why += " ?"
					if not why.contains("not reached") and not why.contains("nothing") and not why.contains("no menu") and not why.contains("EMPTY"): good += 1
					print("  %-26s %-14s%s" % [rr[12], R.K.meta.name, why])
				print("  named places fine: ", good, " of ", all_)
			"mug":                                  # mug secs: keeps the gun on whoever stands behind the counter and logs what they do
				var R: Rooms.Room = Game.rooms.live.get(shop_i); var t0: float = Game.time; held["aim"] = []; var was := ""
				while R and Game.time - t0 < float(a[1]):
					var K: Ped = R.keeper if is_instance_valid(R.keeper) else null
					if K:
						var d: Vector3 = K.chest() - main.cam.global_position; main.cam.yaw = lerp_angle(main.cam.yaw, atan2(d.x, d.z), 0.3); main.cam.pitch = lerpf(main.cam.pitch, atan2(d.y, Vector2(d.x, d.z).length()), 0.3)
					var st := "mood %d keeper %s hp %s cash %d heat %.2f level %d" % [R.mood, (str(K.state) + "/" + K.act + "/" + K.gun if K else "none"), (str(roundi(K.hp)) if K else "-"), int(Game.econ.cash), Game.law.heat, Game.law.level]
					if K: var to_ := K.chest() - pl.eye(); st += " | %s aiming %s act '%s' reload %.1f floor %s dot %.2f l %.1f fright %.1f" % [pl.gun, pl.aiming, pl.act, pl.reload_t, pl.is_on_floor(), snappedf(to_.normalized().dot(-main.cam.global_basis.z), 0.05), to_.length(), snappedf(R.fright, 0.5)]; st += " los %s cd %.1f duck %.1f move %.0f burst %d aim %.1f ammo %d" % [K.los, snappedf(K.cd, 0.5), snappedf(K.duck, 0.5), K.move_t, K.burst, snappedf(K.aim_acc, 0.5), K.ammo]
					if st != was: was = st; print("  %.1f " % (Game.time - t0), st, " me ", roundi(pl.hp))
					await get_tree().physics_frame
				held.erase("aim")
			"rview":                                # free camera in the coordinates of the shop: x y z, facing (180 = into the room), pitch, fov
				var rr: Array = Game.rooms.rows[shop_i]; var R: Rooms.Room = Game.rooms.live.get(shop_i); if R == null: R = Rooms.Room.new(); R.xf = Transform3D(Basis(Vector3.UP, float(rr[3])), Vector3(rr[0], rr[1], rr[2])); R.k = float(rr[4]) / 5.0
				var c: FollowCam = main.cam; c.cine = true; c.position = R.spot(float(a[1]), float(a[2]), float(a[3])); c.rotation = Vector3(deg_to_rad(float(a[5])), R.yaw(float(a[4])) + PI, 0); c.fov = float(a[6]) if a.size() > 6 else 70.0
			"face": pl.yaw = Game.rooms.live[shop_i].yaw(float(a[1])); pl.want = pl.yaw; main.cam.yaw = pl.yaw      # turn on the spot: 180 = into the room
			"rooms":
				for R: Rooms.Room in Game.rooms.live.values(): print("  room ", R.i, " ", R.K.meta.name, " lv ", R.lv, " d ", snappedf(R.d, 0.1), " open ", snappedf(R.open, 0.01), " mood ", R.mood, " folk ", R.folk.map(func(p): return ("K:" if p == R.keeper else "") + str(p.state) + "/" + p.act + "@" + str(R.at(p.global_position).snappedf(0.1))))
			"jack":                                 # jack [kind] [ahead]: a car with a driver stops on the nearest lane, the player goes for its door
				var e: Array = Game.nav.nearest_lane(pl.global_position, Vector3.ZERO, 80.0); var rc: RoadCar = Game.traffic.spawn(a[1] if a.size() > 1 else "corvane", e[0], e[1], null); rc.hold = true; rc.keep = true
				var cv: Vehicle = rc.v
				for o: Vehicle in Vehicle.live.duplicate(): if o != cv and o != pl.car and o.global_position.distance_to(cv.global_position) < 16.0: o.global_position.y -= 400.0; Game.traffic.give(o)
				for q in 400:
					await get_tree().physics_frame
					if q > 5 and cv.speed < 0.5: break
				pl.warp(cv.door_spot(0) + cv.global_basis.x * 0.5, cv.global_rotation.y - PI * 0.5); print("  jack ", cv.id, " rider ", rc.rider, " tried ", pl.try_enter(cv))
			"panic":                                # panic [secs] [radius] : everybody near takes fright; counts how often somebody passes through a wall, a car or a prop
				var last := {}; var walls := 0; var press := 0; var steps_ := 0; var way := 0.0; var secs := float(a[1]) if a.size() > 1 else 10.0; var rad := float(a[2]) if a.size() > 2 else 60.0; var t0: float = Game.time; var who := {}; var ran := {}; var next := 0.0
				while Game.time - t0 < secs:
					if Game.time - t0 >= next: Game.crowd.alarm(pl.global_position, rad, 1.0); next += 3.0
					await get_tree().physics_frame
					for q: Ped in Game.crowd.peds:
						var p := q.global_position + Vector3(0, 0.9, 0)
						if q.state in [Ped.RIDE, Ped.DOWN, Ped.DEAD] or q.ragd != null: last.erase(q); continue
						if q.state == Ped.FLEE: ran[q] = true
						if not last.has(q) or (last[q] as Vector3).distance_to(p) > 1.2: last[q] = p; continue
						var l: float = (last[q] as Vector3).distance_to(p)
						if l < 0.12: continue
						way += l; steps_ += 1; var h: Dictionary = Game.ray(last[q], p, 1); if h.is_empty(): h = Game.ray(p, last[q], 1)
						if h.size():
							walls += 1; who[q] = int(who.get(q, 0)) + 1
							if walls <= 8: print("  through a wall: %s state %d act %s at %s normal %s" % [q.name, q.state, q.act, p.snappedf(0.01), (h.normal as Vector3).snappedf(0.01)])
						for k in 8: if Game.ray(p, p + Vector3(cos(k * PI / 4), 0, sin(k * PI / 4)) * 0.16, 1).size(): press += 1; break
						last[q] = p
				print("PANIC people %d ran %d steps %d metres %.0f through walls %d by %d people, squeezed against a wall %d" % [Game.crowd.peds.size(), ran.size(), steps_, way, walls, who.size(), press])
			"victim":                               # what became of the driver
				if pl.victim: set_meta("vic", pl.victim)
				var q: Ped = get_meta("vic") if has_meta("vic") else null
				if is_instance_valid(q): print("  t %.2f act %s victim state %d act %s visible %s in crowd %s pos %s ground %.2f car %s ragd %s lod %d dist %.1f" % [Game.time, pl.act, q.state, q.act, q.is_visible_in_tree(), Game.crowd.peds.has(q), q.global_position.snappedf(0.01), q.ground, (pl.target_car.global_position.snappedf(0.01) if pl.target_car else "-"), q.ragd != null, q.rig.lod, q.dist])
				else: print("  t %.2f act %s no victim" % [Game.time, pl.act])
			"fight":                                # fight secs every : presses the fire button at the nearest person and logs whatever changes
				var q: Ped = null; var bd := 12.0
				for p: Ped in Game.crowd.peds: if p.keep and p.global_position.distance_to(pl.global_position) < bd: bd = p.global_position.distance_to(pl.global_position); q = p
				var last := ""; var t0: float = Game.time; var nx := 0.0; var ev := float(a[2]) if a.size() > 2 else 0.3
				while Game.time - t0 < float(a[1]):
					await get_tree().physics_frame
					if ev > 0.0 and Game.time > nx: nx = Game.time + ev; pl.input.press("fire")
					var k := "P st %d act %-6s mo %-8s hp %3.0f" % [pl.state, pl.act, pl.mo, pl.hp] + (" | Q st %2d act %-5s mo %-8s hp %3.0f lame %d gut %d wounds %d" % [q.state, q.act, q.mo, q.hp, int(q.lame), int(q.gutshot), q.rig.wounds.size()] if q else "")
					if k != last: last = k; print("  %5.2f %s l %.2f y %.2f clip %s / %s" % [Game.time - t0, k, q.global_position.distance_to(pl.global_position) if q else 0.0, q.global_position.y - q.ground if q else 0.0, pl.rig.clip, q.rig.clip if q else "-"])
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
				pl.set_meta("q", p)
				if a.size() > 5: p.arm(a[5] if a[5] != "fist" else ""); p.foe = pl; p.state = Ped.CHASE; p.hp0 = 90.0; p.hp = 90.0; p.tag = "hostile"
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
			"viewto":                               # free camera aimed at a thing: viewto dx dy dz fov expression
				var ev := Expression.new(); ev.parse(" ".join(a.slice(5)), ["pl", "Game", "main"]); var tp: Vector3 = ev.execute([pl, Game, main], self); var vc: FollowCam = main.cam; vc.cine = true; vc.position = tp + Vector3(float(a[1]), float(a[2]), float(a[3])); vc.look_at(tp); vc.fov = float(a[4]); print("viewto ", tp.snappedf(0.1))
			"prof":
				var N: Dictionary = {"traffic": Game.traffic, "crowd": Game.crowd, "peds": null, "vehicles": null, "player": pl, "cam": main.cam, "world": main.world, "props": main.world.props, "sky": main.world.sky, "hud": Game.hud, "fx": Game.fx}; var base := await _ms(); print("frame %.2f ms" % base)
				for k in N:
					var L: Array = Game.crowd.peds.duplicate() if k == "peds" else (Vehicle.live.duplicate() if k == "vehicles" else [N[k]]); if L[0] == null: continue
					var st := L.map(func(n): return [n, n.process_mode]); for n in L: n.process_mode = Node.PROCESS_MODE_DISABLED
					var m := await _ms(); print("  without %s: %.2f ms (saves %.2f)" % [k, m, base - m])
					for x in st: x[0].process_mode = x[1]
			"cost": await _cost()
			"quality": Store.set_.quality = int(a[1]); Store.apply(false); print("quality ", a[1])
			"buttons": await _buttons(a[1] if a.size() > 1 else "")
			"own":                                  # sit in a car that belongs to the player: own kind x z
				var ov: Vehicle = Game.traffic.take(a[1], Transform3D(Basis(Vector3.UP, pl.yaw), _ground(pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0, float(a[3])))), Vehicle.PHYS, Color("#1d3a5f")); ov.owner_tag = "player"; pl._board(ov); pl._sit(ov); await get_tree().physics_frame; print("own ", ov.label(), " state ", pl.state, " held ", Game.econ.hold_car() == ov)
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
## Opens every counter and presses each of its buttons in turn; script errors show up in the log. only = one kind of place, or "screens"
func _buttons(only: String) -> void:
	var U = Game.hud.screens; var pl: Player = main.pl; var seen := {}; var J := []; Game.nav.all("food")
	for q in Game.nav.pois:
		var k: String = {"station": "police", "hospital": "clinic"}.get(q.kind, q.kind)
		if not U.shops.has_method("s_" + k) or seen.has(q.kind) or not (only == "" or only == q.kind): continue
		seen[q.kind] = true; J.append([q.kind, func(): U.shops.shop(q)])
	for n in ["phone", "jobs", "record", "ledger", "news", "property", "bank", "card", "taxi", "settings", "pause", "map", "wheel", "sleep"]:
		if only in ["", "screens", n]: J.append([n, func(): U.show_(n)])
	for n in Econ.POSTS:
		if only in ["", "screens", "markets"]: J.append([n, func(): U.shops.market(n)])
	for j in J:
		var i := 0; var L := PackedStringArray()
		while i < 60:
			Game.econ.cash = maxf(Game.econ.cash, 70000.0)
			if U.open_: U.close()
			for q in 2: await get_tree().process_frame
			j[1].call(); for q in 2: await get_tree().process_frame
			var B: Array = U.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and not b.disabled)
			if i >= B.size(): break
			var b: Button = B[i]; var c0: float = Game.econ.cash; var t := _text(b); i += 1
			if t in ["Quit", "Leave the game", "Main menu", "Quit to title", "Load game", "Leave", "Photo", "Photo mode", "Save and quit", "Quit game"]: L.append(t + " (skipped)"); continue
			b.grab_focus(); await get_tree().process_frame; b.pressed.emit()
			for q in 4: await get_tree().process_frame
			var w := 0.0
			while pl.input.locked and not U.open_ and w < 6.0: await get_tree().physics_frame; w += 1.0 / 60.0
			L.append("%s %+d%s" % [t, int(Game.econ.cash - c0), "" if U.open_ else " (closes)"])
		if U.open_: U.close()
		await get_tree().process_frame
		print("BUTTONS ", j[0], " ", L.size(), ": ", " | ".join(L))
func _text(b: Button) -> String:
	if b.text: return b.text
	for l in b.find_children("*", "Label", true, false): if l.text: return l.text
	return "?"
