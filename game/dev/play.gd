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
var beside := Vector3.INF; var beside_yaw := 0.0
func _process(_d: float) -> void:
	if beside == Vector3.INF or main == null or main.pl == null: return
	var g: Vector3 = main.pl.get_global_transform_interpolated().origin; main.cam.position = g + Basis(Vector3.UP, beside_yaw) * beside; main.cam.look_at(g + Vector3(0, 0.95, 0))
func _run() -> void:
	RenderingServer.render_loop_enabled = false
	for q in 4: await get_tree().physics_frame
	preload("res://dev/plain.gd").run(get_viewport())
	var pl: Player = main.pl
	for s in steps:
		var a := s.strip_edges().split(" ", false); if a.is_empty(): continue
		match a[0]:
			"at":
				if pl.car and pl.seated(): var was: Vehicle = pl.car; was.linear_velocity = Vector3.ZERO; pl._leave_done(was); Game.traffic.give(was)
				await main.place(Vector3(float(a[1]), 0, float(a[2])), deg_to_rad(float(a[3]) if a.size() > 3 else 0.0))
			"wait":
				var t: float = Game.time + float(a[1])
				while Game.time < t: await get_tree().process_frame
			"hold": held[a[1]] = Array(a.slice(2)).map(func(x): return float(x))
			"free":
				if a.size() > 1: held.erase(a[1])
				else: held.clear()
			"press": main.input.press(a[1])
			"frames":                                               # wait for a number of drawn pictures (the title screen starts the clock anew with every scene)
				for fr_ in int(a[1]): await get_tree().process_frame
			"real":                                                 # wait in real time: the helper threads (clothes, streets) get the time they have on a phone
				var t1_ := Time.get_ticks_msec() + int(float(a[1]) * 1000.0)
				while Time.get_ticks_msec() < t1_: await get_tree().process_frame; OS.delay_msec(12)
			"seek":                                                 # camera right in front of the nearest passer-by who holds or does that: seek brolly|phone|smoke|drink|text [side degrees] [distance] [height]
				var best_: Ped = null; var bd_ := 1e9
				for p_ in Game.crowd.peds:
					if is_instance_valid(p_) and p_.visible and (p_.thing.contains(a[1]) or p_.act.contains(a[1]) or p_.rig.clip.contains(a[1])) and p_.room < 0 and p_.global_position.distance_to(pl.global_position) < bd_: best_ = p_; bd_ = p_.global_position.distance_to(pl.global_position)
				if best_ == null: print("seek: nobody with ", a[1])
				else:
					var an_: float = best_.yaw + deg_to_rad(float(a[2]) if a.size() > 2 else 25.0); var ds_ := float(a[3]) if a.size() > 3 else 2.4; var hh_ := float(a[4]) if a.size() > 4 else 1.45; print("seek ", a[1], " ", best_.thing, " ", best_.act, " ", best_.rig.clip, " state ", best_.state, " at ", best_.global_position.snappedf(0.1), " d ", snappedf(bd_, 0.1))
					var vc_: FollowCam = main.cam; vc_.cine = true; vc_.fov = 42.0; vc_.global_position = best_.global_position + Vector3(sin(an_) * ds_, hh_, cos(an_) * ds_); vc_.look_at(best_.global_position + Vector3(0, hh_ - 0.12, 0))
			"crowdview":                                            # how alive the street looks: people within 15, 30, 45, 80 m, and those really seen from the camera within 60 m
				var c_ := [0, 0, 0, 0]; var seen_ := 0; var eye_: Vector3 = Game.cam_pos()
				for p: Ped in Game.crowd.peds:
					var d_ := p.global_position.distance_to(pl.global_position)
					for i_ in 4: if d_ < [15.0, 30.0, 45.0, 80.0][i_]: c_[i_] += 1
					if d_ < 60.0 and Game.crowd._seen(p.global_position) and not Game.crowd._hidden(p.global_position, eye_): seen_ += 1
				print("CROWD t %.0f  15 m %d  30 m %d  45 m %d  80 m %d  all %d   seen %d   cars %d" % [Game.time, c_[0], c_[1], c_[2], c_[3], Game.crowd.peds.size(), seen_, Game.traffic.cars.size()])
			"who":                                                  # the nearest people: how far, what they do, how fast
				var L: Array = Game.crowd.peds.duplicate(); L.sort_custom(func(x, y): return x.global_position.distance_to(pl.global_position) < y.global_position.distance_to(pl.global_position)); var o := ""
				for p: Ped in L.slice(0, int(a[1]) if a.size() > 1 else 6): var q := p.global_position - pl.global_position; o += "\n   (%.1f %.1f %.1f) state %d act '%s' v %.2f gait %.2f clip %s up %s vis %s" % [q.x, q.y, q.z, p.state, p.act, p.vel.length(), p.gait, p.rig.clip, p.rig.mod.clip if p.rig.mod else "-", p.visible]
				print("who", o)
			"pals":                                                 # calls people over and lets them walk past: pals number spacing
				for w in 400:
					if Game.crowd.peds.size() >= int(a[1]): break
					await get_tree().physics_frame
				for i in mini(int(a[1]), Game.crowd.peds.size()): var p: Ped = Game.crowd.peds[i]; p.global_position = pl.global_position + Vector3(4.0 + i * 1.7, 0, -1.6 - (i % 3) * 1.1); p.ground = p.global_position.y; p.solid(); p.go(p.global_position + Vector3(-26, 0, 0), false, func() -> void: pass); p.reset_physics_interpolation()
			"hour": Game.sky.hour = float(a[1]); Game.sky.fixed = true; Game.sky._sky_t = 0.0
			"wet": Game.sky.wet = float(a[1]); Game.sky.rain = float(a[1])
			"cam": main.cam.yaw = deg_to_rad(float(a[1])); main.cam.pitch = deg_to_rad(float(a[2]) if a.size() > 2 else -8.0)
			"car": var v: Vehicle = Game.traffic.take(a[1], Transform3D(Basis(Vector3.UP, pl.yaw + deg_to_rad(float(a[4]) if a.size() > 4 else 0.0)), _ground(pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0.0, float(a[3])))), Vehicle.PHYS, a[5] if a.size() > 5 else null); v.owner_tag = "test"
			"gun": pl.give_gun(a[1], 200)
			"shop":                                 # shop kind [style|-] [n-th nearest] [name...] : stand on the pavement before it
				var L := []; var W: Rooms = Game.rooms; var o := pl.global_position; var nm := " ".join(a.slice(4))
				for i in W.rows.size(): var r: Array = W.rows[i]; if (a[1] == "-" or Rooms.KIND[int(r[6])] == a[1] or a[1] == "#%d" % i) and (a.size() < 3 or a[2] == "-" or Rooms.STYLE[int(r[5])] == a[2]) and (nm == "" or r[12] == nm): L.append([Vector2(r[0] - o.x, r[2] - o.z).length(), i])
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
					if K: var to_ := K.chest() - pl.eye(); st += " | %s aiming %s act '%s' reload %.1f floor %s dot %.2f l %.1f fright %.1f" % [pl.gun, pl.aiming, pl.act, pl.reload_t, pl.feet.on, snappedf(to_.normalized().dot(-main.cam.global_basis.z), 0.05), to_.length(), snappedf(R.fright, 0.5)]; st += " los %s cd %.1f duck %.1f move %.0f burst %d aim %.1f ammo %d" % [K.los, snappedf(K.cd, 0.5), snappedf(K.duck, 0.5), K.move_t, K.burst, snappedf(K.aim_acc, 0.5), K.ammo]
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
				var last := {}; var trail_ := {}; var sq_ := {}; var walls := 0; var seats_ := 0; var press := 0; var steps_ := 0; var way := 0.0; var secs := float(a[1]) if a.size() > 1 else 10.0; var rad := float(a[2]) if a.size() > 2 else 60.0; var t0: float = Game.time; var who := {}; var ran := {}; var next := 0.0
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
						var tr: Array = trail_.get_or_add(q, []); tr.append("%.2f %.2f h%.2f st%d stuck%.1f pi%d/%d vel%.1f dist%.0f mo<%s> dodge%.2f" % [p.x, p.z, p.y - 0.9 - q.ground, q.state, q.stuck, q.pi, q.path.size(), q.vel.length(), q.dist, q.mo, q.dodge_t]); if tr.size() > 9: tr.pop_front()
						way += l; steps_ += 1; var h: Dictionary = Game.ray(last[q], p, 1); if h.is_empty(): h = Game.ray(p, last[q], 1)
						if h.size() and q.room >= 0 and Game.rooms.live.has(q.room) and Game.rooms.live[q.room].has(p, 0.15) and Game.rooms.live[q.room].has(last[q], 0.15): seats_ += 1; last[q] = p; continue
						if h.size():
							walls += 1; who[q] = int(who.get(q, 0)) + 1
							var R_: Rooms.Room = Game.rooms.at(p, 0.9); if walls <= 8: print("  through a wall: %s state %d act %s from %s to %s normal %s  room %d snug %s stands in %s lv %d" % [q.name, q.state, q.act, (last[q] as Vector3).snappedf(0.01), p.snappedf(0.01), (h.normal as Vector3).snappedf(0.01), q.room, q.snug, "%d %s" % [R_.i, R_.at(p).snappedf(0.01)] if R_ else "-", R_.lv if R_ else -1]); print("      ", " | ".join(trail_[q])); print("      way ", Array(q.path).slice(maxi(q.pi - 1, 0), q.pi + 2).map(func(v): return v.snappedf(0.1)))
						for k in 8: if Game.ray(p, p + Vector3(cos(k * PI / 4), 0, sin(k * PI / 4)) * 0.16, 1).size(): press += 1; sq_["%s st%d" % [q.name, q.state]] = [int(sq_.get("%s st%d" % [q.name, q.state], [0])[0]) + 1, p.snappedf(0.1)]; break
						last[q] = p
				print("PANIC people %d ran %d steps %d metres %.0f through walls %d by %d people, squeezed against a wall %d, out of a seat %d" % [Game.crowd.peds.size(), ran.size(), steps_, way, walls, who.size(), press, seats_]); print("   squeezed: ", sq_)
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
				if a.size() > 4: p.team = a[4] if a[4] != "free" else "civ"; p.keep = a[4] != "free"
				pl.set_meta("q", p)
				if a.size() > 5: p.arm(a[5] if a[5] != "fist" else ""); p.foe = pl; p.state = Ped.CHASE; p.hp0 = 90.0; p.hp = 90.0; p.tag = "hostile"
			"heads":                                # heads f3,m3,... [step] [dist]: people with these heads side by side in front of the player, facing him
				var hs_ := String(a[1]).split(","); var st_ := float(a[2]) if a.size() > 2 else 0.75; var ds_ := float(a[3]) if a.size() > 3 else 2.2
				for i_ in hs_.size():
					var l_: Dictionary; var s_ := 0
					while s_ < 4000:
						l_ = Looks.random(s_ * 31 + 7, "midtown"); s_ += 1
						if "head_" + hs_[i_] in l_.parts: break
					var w_ := _ground(pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3((i_ - (hs_.size() - 1) * 0.5) * st_, 0.0, ds_)); var h_: Ped = Game.crowd.spawn(l_, w_, Ped.STAND); h_.yaw = pl.yaw + PI; h_.want = h_.yaw; h_.keep = true
			"near":                                 # near kind [distance] : walk-up position in front of the nearest prop of that kind
				var L: Array[Transform3D] = Game.world.props.find(a[1], pl.global_position, 260.0); var bt := Vector3.INF; var dd := float(a[2]) if a.size() > 2 else 3.0
				for q in L:
					if q.origin.distance_to(pl.global_position) > bt.distance_to(pl.global_position): continue
					for k in 8:
						var u := Vector3(sin(k * TAU / 8.0), 0, cos(k * TAU / 8.0)); var o := q.origin + Vector3(0, 0.5, 0)
						if Game.ray(o + u * 0.8, o + u * (dd + 0.4), 1 | 2 | 8).is_empty(): bt = q.origin; pl.set_meta("nu", u); break
				print("  near ", a[1], " ", L.size(), " at ", bt)
				if bt != Vector3.INF: var u: Vector3 = pl.get_meta("nu"); pl.warp(_ground(bt + u * dd), atan2(-u.x, -u.z)); main.cam.yaw = atan2(-u.x, -u.z)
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
			"linecheck":                            # linecheck race : does the racing line keep clear of everything solid?
				var R_: Array = Game.story.side.RACES[int(a[1])]; var way: PackedVector3Array = Game.story.circuit(R_[4]); var R := Racer.new().line(way, 8.5, 70.0, true); var bx := BoxShape3D.new(); bx.size = Vector3(2.1, 0.9, 4.4); var bad := 0; var sumv := 0.0; var from := Vector3(1e9, 0, 0); print("  ", R_[1], " length ", int(R.cum[-1]))
				for e in range(1, way.size() - 1): var u := way[e] - way[e - 1]; var w := way[e + 1] - way[e]; if u.length() > 0.05 and w.length() > 0.05 and u.angle_to(w) > 1.0: print("    kink %.0f deg at %s  (%.1f m, then %.1f m)" % [rad_to_deg(u.angle_to(w)), way[e].snappedf(0.1), u.length(), w.length()])
				for e in range(1, R.path.size() - 1):
					sumv += (R.cum[e] - R.cum[e - 1]) / maxf(R.vmax[e], 1.0); var d := (R.path[e + 1] - R.path[e - 1]).normalized(); var x := Vector3.UP.cross(d).normalized()
					if R.path[e].distance_to(from) > 60.0: from = R.path[e]; Game.world.prime(from); pl.warp(from + Vector3(0, 60, 0), 0.0); Game.world.focus = from; for q in 3: await get_tree().physics_frame
					var qp := PhysicsShapeQueryParameters3D.new(); qp.shape = bx; qp.transform = Transform3D(Basis(x, d.cross(x), d), R.path[e] + x * (float(a[2]) if a.size() > 2 else 0.0) + Vector3(0, 1.0, 0)); qp.collision_mask = 1 | 8
					for h in Game.world.get_world_3d().direct_space_state.intersect_shape(qp, 2): 
						var K = Game.world.props.kind_of(h.rid)
						if K and K.meta.phys in ["loose", "soft"]: continue
						bad += 1; if bad < 14: print("    at %s s %.0f v %.1f room %.1f/%.1f : %s" % [R.path[e].snappedf(0.1), R.cum[e], R.vmax[e], R.rl[e], R.rr[e], K.name if K else h.collider.get_class()]); for lift: float in ([-3.0, 0.0, 3.0] if not K and bad < 8 else []): var o: Vector3 = R.path[e] + x * lift; print("        %+.0f m across: road line %.2f, ground %.2f, from above %s" % [lift, o.y, Game.world.height(o.x, o.z), str(Game.ray(o + Vector3(0, 9, 0), o - Vector3(0, 4, 0), 1).get("position", Vector3.ZERO).y).left(6)])
				print("  blocked spots ", bad, " of ", R.path.size(), ", ideal time %.0f s, mean %.1f m/s" % [sumv, R.cum[-1] / sumv])
			"rivals":                               # rivals race secs : how well the computer drives, with the player's car on autopilot too
				var D: SideJobs = Game.story.side; var Y: Story = Game.story; Y.auto = 1; Y.stage = maxi(Y.stage, 1); D.board(); D.start("race", D.RACES[int(a[1])]); var S := {}; var t0: float = Game.time; var n := 0
				while Y.run != null and Game.time - t0 < float(a[2]):
					await get_tree().physics_frame; n += 1
					if Y.auto == 1 and Y.cars.size() > 1: Y.auto = 2; t0 = Game.time
					if OS.has_environment("DBG") and n % 240 == 0 and pl.car: var pv: Vehicle = pl.car; var pi_: Racer = Y.pilot; print("    n %d t %.1f auto %d locked %s cars %d me %s sp %.1f thr %.2f brk %.2f st %.2f gas %.2f/%.2f eng %s state %d hold %s | pilot s %.0f lost %.1f back %.1f stuck %.1f vmax %.1f" % [n, Game.time, Y.auto, pl.input.locked, Y.cars.size(), pv.global_position.snappedf(0.1), pv.speed, pv.thr, pv.brk, pv.st, pl.input.t_gas, pl.input.t_brake, pv.engine, pl.state, Y.cars[0].brain.chase.hold if Y.cars.size() and Y.cars[0].brain and Y.cars[0].brain.chase else "-", pi_.s if pi_ else -1.0, pi_.lost if pi_ else -1.0, pi_.back if pi_ else -1.0, pi_.stuck if pi_ else -1.0, pi_.limit(pi_.s + 5.0) if pi_ else -1.0])
					var all_: Array = Y.cars.duplicate(); if pl.car: all_.append(pl.car)
					for v: Vehicle in all_:
						if not is_instance_valid(v): continue
						if not S.has(v): S[v] = {hits = 0, hard = 0.0, dist = 0.0, last = v.global_position, slow = 0.0, off = 0.0, vm = 0.0, spin = 0.0, puts = 0, name = v.id, into = {}, log = []}; v.crashed.connect(func(_v, dv, _at, _o): S[_v].hits += 1; S[_v].hard = maxf(S[_v].hard, dv); var w: String = "wall" if not _o is Vehicle else ("racer" if _o == pl.car or _o.owner_tag == "race" else "traffic"); S[_v].into[w] = S[_v].into.get(w, 0) + 1; if dv > 5.0 and S[_v].log.size() < 4: S[_v].log.append("%s %.0f at %d,%d off %.1f lane %.1f" % [w, dv, _v.global_position.x, _v.global_position.z, _v.brain.chase.lost if _v.brain and _v.brain.chase else -1.0, _v.brain.chase.lane if _v.brain and _v.brain.chase else 0.0]))
						var q: Dictionary = S[v]; var stp: float = v.global_position.distance_to(q.last); if stp > 6.0: q.puts += 1
						else: q.dist += stp
						q.last = v.global_position; q.vm = maxf(q.vm, v.speed); if absf(v.speed) < 1.5: q.slow += 1.0 / 60.0
						if absf(v.speed) < 1.5 and int(q.slow * 60.0) % 180 == 179 and v.brain and v.brain.chase is Racer: var c_: Racer = v.brain.chase; print("      %s slow %.0f s at %s yaw %.0f: s %.0f lost %.1f lane %.1f->%.1f room %.1f/%.1f jam %.1f stuck %.1f back %.1f gap %.1f limit %.1f hold %s done %s thr %.2f brk %.2f st %.2f wheels %d mode %d held %s" % [q.name, q.slow, v.global_position.snappedf(0.1), rad_to_deg(v.global_rotation.y), c_.s, c_.lost, c_.lane, c_.lane_to, c_.rl[c_.i], c_.rr[c_.i], c_.jam, c_.stuck, c_.back, c_.gap_v, c_.limit(c_.s), c_.hold, c_.done, v.thr, v.brk, v.st, v.on_ground, v.mode, v.held])
						if v.soft[0] > 0.0: q.off += 1.0 / 60.0
						if v.speed > 6.0 and absf(atan2(v.linear_velocity.dot(v.global_basis.x), v.speed)) > 0.4: q.spin += 1.0 / 60.0
				for v in S: var q: Dictionary = S[v]; print("  %-9s%s dist %5.0f m mean %.1f m/s top %.1f  crashes %d (worst %.1f) slow %.1f s  grass %.1f s  sideways %.1f s  put back %d  hp %.0f %s %s" % [q.name, "*" if is_instance_valid(v) and v == pl.car else " ", q.dist, q.dist / maxf(Game.time - t0, 1.0), q.vm, q.hits, q.hard, q.slow, q.off, q.spin, q.puts, v.hp if is_instance_valid(v) else -1.0, q.into, q.log])
				print("  after %.0f s run %s cp %s" % [Game.time - t0, "on" if Y.run else "over", str(Y.job.get("cp", ""))])
			"chase":                                # chase level secs : the player's car on autopilot along the streets, police behind it
				var S := {}; var t0: float = Game.time; var P0: Vector3 = pl.global_position; var tour := PackedVector3Array(); var gone := 0.0; var best := 1e9; var arrests := 0
				for q in [Vector3(360, 0, 200), Vector3(330, 0, -300), Vector3(-300, 0, -330), Vector3(-450, 0, 200), Vector3(100, 0, 400), Vector3(500, 0, 300)]: tour.append_array(Game.nav.route(tour[-1] if tour.size() else P0, q, pl.car.global_basis.z if tour.is_empty() else tour[-1] - tour[-2]))
				var R := Racer.new().line(tour, 8.0, 30.0); pl.god = true; Game.law.set_level(int(a[1]))
				while Game.time - t0 < float(a[2]) and pl.car:
					await get_tree().physics_frame; Game.law.heat = maxf(Game.law.heat, Game.law.STEP[int(a[1]) - 1] + 0.1); var u := R.wheel(pl.car, 1.0 / 60.0); pl.input.pilot = [maxf(u[0], 0.0), maxf(u[1], -u[0]), u[2]]; if R.jam > 6.0: R.put(pl.car)
					if pl.car.hp < 400.0: print("    t %.0f own car down to %.0f, tyres %s" % [Game.time - t0, pl.car.hp, pl.car.tyre]); pl.car.fix()
					var near := 1e9
					for u_ in Game.law.units:
						var v: Vehicle = u_.v; if not is_instance_valid(v): continue
						if not S.has(v): S[v] = {hits = 0, hard = 0.0, slow = 0.0, dist = 0.0, last = v.global_position, spin = 0.0, t = 0.0, into = {}}; v.crashed.connect(func(_v, dv, _at, _o): S[_v].hits += 1; S[_v].hard = maxf(S[_v].hard, dv); var w: String = "wall" if not _o is Vehicle else ("player" if _o == pl.car else ("police" if _o.owner_tag == "law" else "traffic")); S[_v].into[w] = S[_v].into.get(w, 0) + 1)
						var q: Dictionary = S[v]; q.t += 1.0 / 60.0; q.dist += minf(v.global_position.distance_to(q.last), 3.0); q.last = v.global_position; if absf(v.speed) < 1.5: q.slow += 1.0 / 60.0
						if v.speed > 6.0 and absf(atan2(v.linear_velocity.dot(v.global_basis.x), v.speed)) > 0.4: q.spin += 1.0 / 60.0
						near = minf(near, v.global_position.distance_to(pl.global_position))
					best = minf(best, near); if near > 60.0: gone += 1.0 / 60.0
					if OS.has_environment("DBG") and Engine.get_physics_frames() % 60 == 0:
						for u_ in Game.law.units: if is_instance_valid(u_.v): var v: Vehicle = u_.v; print("    t %.0f %s%d at %s sp %.1f %s goal %.0f m  s %.0f/%.0f lost %.1f v %.1f gap %.1f lane %.1f/%.1f  thr %.2f brk %.2f st %.2f stuck %.1f jam %.1f back %.1f/%.1f crew %d search %s mode %d ground %d" % [Game.time - t0, v.id, u_.seed_ % 100, v.global_position.snappedf(1.0), v.speed, "direct" if u_.direct else "route", v.global_position.distance_to(pl.global_position), u_.R.s, u_.R.cum[-1] if u_.R.cum.size() else 0.0, u_.R.lost, u_.R.limit(u_.R.s) if u_.R.path.size() else -1.0, u_.R.gap_v, u_.R.lane, u_.R.lane_to, v.thr, v.brk, v.st, u_.R.stuck, u_.R.jam, u_.R.back, u_.back, u_.crew, Game.law.searching, v.mode, v.on_ground])
				for v in S: var q: Dictionary = S[v]; print("  unit %4.0f s  %5.0f m  mean %.1f m/s  crashes %d (worst %.1f)  slow %.1f s  sideways %.1f s  hp %.0f %s" % [q.t, q.dist, q.dist / maxf(q.t, 0.1), q.hits, q.hard, q.slow, q.spin, v.hp if is_instance_valid(v) else -1.0, q.into])
				print("  player went %.0f m, own car hp %.0f, nearest %.1f m, nobody within 60 m for %.0f of %.0f s" % [R.s, pl.car.hp if pl.car else -1.0, best, gone, Game.time - t0])
			"knock":                                # knock secs [push] : shove every traffic car nearby sideways and see how it gets back on its way
				var L: Array = Game.traffic.cars.duplicate(); L.sort_custom(func(a_, b_): return a_.v.global_position.distance_squared_to(pl.global_position) < b_.v.global_position.distance_squared_to(pl.global_position)); L = L.slice(0, 8); var S := {}; var t0: float = Game.time; var push := float(a[2]) if a.size() > 2 else 5.0
				for c: RoadCar in L: print("    %s %.0f m away, ground solid %s" % [c.v.id, c.v.global_position.distance_to(pl.global_position), Game.world.has_ground(c.v.global_position)]); S[c] = {v = c.v, back = -1.0, still = 0.0, hits = 0, from = c.v.global_position, spd = c.spd}; c.wake(); c.v.linear_velocity += c.v.global_basis.x * push * (1.0 if randf() < 0.5 else -1.0); c.v.angular_velocity.y += randf_range(-2.5, 2.5); c.v.crashed.connect(func(_v, _dv, _at, _o): if S.has(c): S[c].hits += 1)
				while Game.time - t0 < float(a[1]):
					await get_tree().physics_frame
					for c: RoadCar in L:
						if not is_instance_valid(c.v) or c.v.brain != c: S[c].gone = Game.time - t0 if not S[c].has("gone") else S[c].gone; continue
						if c.v.mode == Vehicle.ROAD and S[c].back < 0.0: S[c].back = Game.time - t0
						if absf(c.v.speed) < 0.4: S[c].still += 1.0 / 60.0
				for c in L: var q: Dictionary = S[c]; var o: Vehicle = c.v; print("  %-9s was %.0f m/s, back on its lane after %5.1f s, stood %4.1f s, crashes %d, went %.0f m%s  now %s spd %.1f calm %.1f stuck %.1f panic %.1f shock %.1f" % [o.id, q.spd, q.back, q.still, q.hits, o.global_position.distance_to(q.from), (" LEFT after %.0f s" % q.gone) if q.has("gone") else "", ["off", "road", "phys"][o.mode], o.speed, c.calm, c.stuck, c.panic, c.shock])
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
			"slide":                                # slide [secs] [radius]: how fast the feet of the people about move while they carry weight (cm/s), by kind of movement
				var t1_: float = Game.time + (float(a[1]) if a.size() > 1 else 6.0); var rd_ := float(a[2]) if a.size() > 2 else 40.0; var pv_ := {}; var sm := {}; var worst := []
				while Game.time < t1_:
					await get_tree().process_frame
					var dt_ := get_process_delta_time()
					for p_: Ped in Game.crowd.peds + ([pl] if a.size() > 3 else []):
						if p_.global_position.distance_to(pl.global_position) > rd_ or not p_.rig.visible or p_.state in [Ped.DOWN, Ped.DEAD, Ped.RIDE, Ped.SIT]: continue
						var T_ := p_.rig.sk.get_global_transform_interpolated(); var q_ := []; var k_ := "%d %s" % [p_.state, p_.rig.clip]
						for b_: int in [28, 32, 27, 31]: q_.append(T_ * p_.rig.sk.get_bone_global_pose(b_).origin)
						if pv_.has(p_):
							for i_ in 2:
								if q_[i_].y - p_.ground < 0.045 and pv_[p_][i_].y - p_.ground < 0.045 and q_[i_ + 2].y - p_.ground < 0.13 and p_.age > 0.2:
									var w_ := Vector2(q_[i_].x - pv_[p_][i_].x, q_[i_].z - pv_[p_][i_].z).length() / dt_ * 100.0; var e_: Array = sm.get(k_, [0, 0.0, 0]); e_[0] += 1; e_[1] += w_; e_[2] += 1 if w_ > 30.0 else 0; sm[k_] = e_
									if w_ > 1000.0 and not has_meta("jp"): set_meta("jp", p_); set_meta("jn", 14)
									if w_ > 60.0: worst.append([snappedf(w_, 1.0), k_, snappedf(p_.vel.length(), 0.01), snappedf(p_.global_position.distance_to(pl.global_position), 1.0), String(Moves.list[int(Moves.core.info(p_.rig.k, 0))].name) if p_.rig.core else ""])
						pv_[p_] = q_
						if has_meta("jp") and is_same(get_meta("jp"), p_) and int(get_meta("jn")) > 0:
							set_meta("jn", int(get_meta("jn")) - 1); var P0 := p_.get_global_transform_interpolated().origin
							print("J t %.3f feet %s %s rigpos %s rot %.2f skpos %s hip %s clip %s t %.1f hops %d mir %d mode %s vis %s near %s age %.2f" % [Game.time, (q_[0] - P0).snappedf(0.01), (q_[1] - P0).snappedf(0.01), p_.rig.position.snappedf(0.01), p_.rig.rotation.y, p_.rig.sk.position.snappedf(0.01), p_.rig.sk.get_bone_pose_position(0).snappedf(0.01), Moves.list[int(Moves.core.info(p_.rig.k, 0))].name, Moves.core.info(p_.rig.k, 1), Moves.core.info(p_.rig.k, 3), Moves.core.info(p_.rig.k, 10), p_.rig.clip, p_.visible, p_.rig.tick, p_.age])
				for k_ in sm: print("SLIDE  %-24s %6d feet  mean %5.1f cm/s  above 30: %4.1f %%" % [k_, sm[k_][0], sm[k_][1] / sm[k_][0], 100.0 * sm[k_][2] / sm[k_][0]])
				worst.sort_custom(func(x, y): return x[0] > y[0]); print("SLIDE worst ", worst.slice(0, 10))
			"cross":                                # cross name n secs dist height fov [from]: a fixed camera beside the way of a walker; n pictures while they go past
				var c1: Ped = null; var n0 := int(a[7]) if a.size() > 7 else 0; var L1: Array = Game.crowd.peds.filter(func(x): return x.state in [Ped.WALK, Ped.GOTO] and x.vel.length() > 0.7 and x.rig.visible and x.room < 0); L1.sort_custom(func(x, y): return x.global_position.distance_to(pl.global_position) < y.global_position.distance_to(pl.global_position))
				if L1.size() <= n0: print("cross: nobody walks here")
				else:
					c1 = L1[n0]; var f1 := Vector3(sin(c1.yaw), 0, cos(c1.yaw)); var r1 := Vector3(-f1.z, 0, f1.x); var sc_ := float(a[3]); var ds1 := float(a[4]); var at1 := c1.global_position + f1 * c1.vel.length() * sc_ * 0.5; var best1 := r1
					for sg: float in [1.0, -1.0]:
						var hit := Game.ray(at1 + Vector3(0, 1.2, 0), at1 + Vector3(0, 1.2, 0) + r1 * sg * ds1, 3)
						if hit.is_empty(): best1 = r1 * sg; break
					var cm: FollowCam = main.cam; cm.cine = true; cm.fov = float(a[6]); cm.global_position = at1 + best1 * ds1 + Vector3(0, float(a[5]), 0); cm.look_at(at1 + Vector3(0, 0.92, 0)); print("cross ", c1.look.get("sex", 1), " v ", snappedf(c1.vel.length(), 0.01), " clip ", c1.rig.clip, " at ", c1.global_position.snappedf(0.1))
					for i_ in int(a[2]):
						await _snap("%s%02d" % [a[1], i_])
						var t2_: float = Game.time + sc_ / float(a[2])
						while Game.time < t2_: await get_tree().process_frame
					print("cross end v ", snappedf(c1.vel.length(), 0.01), " moved ", (c1.global_position - at1 + f1 * c1.vel.length() * sc_ * 0.5).snappedf(0.01))
			"film":                                 # film name n secs dx h dz fov: the player from beside, the camera goes along; n pictures while whatever is held goes on
				for i_ in int(a[2]):
					var P9 := pl.get_global_transform_interpolated().origin; var cf: FollowCam = main.cam; cf.cine = true; cf.fov = float(a[7]); cf.global_position = P9 + Vector3(float(a[4]), float(a[5]), float(a[6])); cf.look_at(P9 + Vector3(0, 0.90, 0))
					await _snap("%s%02d" % [a[1], i_])
					var t3_: float = Game.time + float(a[3]) / float(a[2])
					while Game.time < t3_ - 0.001: await get_tree().process_frame
			"reel":                                 # reel name n secs: n pictures from where `view` put the camera while the game goes on
				for i_ in int(a[2]):
					await _snap("%s%02d" % [a[1], i_])
					var t4_: float = Game.time + float(a[3]) / float(a[2])
					while Game.time < t4_ - 0.001: await get_tree().process_frame
			"falls":                                # falls n [kind]: n people fall one after the other (kind 0 beaten, 1 shot, 2 car, 3 kicked again while they lie there); prints how far knees, elbows and hips ended up bent and whether feet or hands lie inside the trunk
				var bad_ := 0; var kf := []; var hf := []; var flat := 0; var tot_ := 0; var kd := int(a[2]) if a.size() > 2 else -1; var lie := {}
				for n_ in int(a[1]):
					var at_ := _ground(pl.global_position + (Vector3(sin(n_ * 1.7), 0, cos(n_ * 1.7)) * 4.0 if a.size() < 4 else Vector3((n_ % 4) * 2.7 - 4.0, 0, (n_ / 4) * 2.7 + 2.5))); var q9: Ped = Game.crowd.spawn(Looks.random(n_ * 77 + 5, "midtown"), at_, Ped.STAND); q9.yaw = randf() * TAU; q9.want = q9.yaw; q9.keep = true
					for i_ in 40: await get_tree().physics_frame
					var kk := kd if kd >= 0 else n_ % 6; var dr := Vector3(sin(n_ * 2.3), 0, cos(n_ * 2.3)); var ps: Vector3 = dr * float([2.6, 1.2, 8.0, 2.6, 2.0, 2.4][kk]) + Vector3(0, float([0.7, 0.2, 3.0, 0.7, 0.3, 0.7][kk]), 0); 
					if kk == 4:                      # knocked down, crawling off, then killed on the ground
						q9.hp = 27.0; q9.knock(ps); var w4 := 0
						while q9.act != "crawl" and w4 < 800: w4 += 1; await get_tree().physics_frame
						for i_ in 70: await get_tree().physics_frame
						print("     ", q9.act, " after ", w4 / 60.0)
					if kk == 5:                      # knocked down, and killed while still falling
						q9.hp = 40.0; q9.knock(ps); for i_ in 30: await get_tree().physics_frame
					var hd_ := func() -> Vector3: return q9.ragd.parts[2].global_position if q9.ragd is Ragdoll and q9.ragd.parts.size() > 2 else q9.rig.bone("head").origin
					var h0_: Vector3 = hd_.call(); var jump_ := 0.0
					q9.hp = 1.0; q9.damage(500.0, q9.chest(), ps, null, ["blunt", "bullet", "car", "blunt", "blunt", "bullet"][kk])
					var worst := 0.0; var secs_ := 0.0; var R9: Rig = q9.rig
					while q9.ragd != null and secs_ < 9.0:
						await get_tree().physics_frame; secs_ += 1.0 / 60.0
						var h1_: Vector3 = hd_.call(); jump_ = maxf(jump_, h1_.distance_to(h0_)); h0_ = h1_
						if kk == 3 and int(secs_ * 60.0) % 45 == 0 and q9.ragd is Ragdoll: q9.ragd.kick(R9.bone("pelvis").origin, dr * 2.6 + Vector3(0, 1.0, 0))
						if q9.ragd is Ragdoll and q9.ragd.parts.size() > 10:
							for i_: int in [7, 9]:
								var A9: RigidBody3D = q9.ragd.parts[i_]; var B9: RigidBody3D = q9.ragd.parts[i_ + 1]; worst = maxf(worst, A9.global_basis.y.angle_to(B9.global_basis.y))
					for i_ in 3: await get_tree().process_frame
					var P_ := R9.bone("pelvis").origin; var S_ := R9.bone("spine3").origin; var line_ := "   fall %d kind %d %.1f s " % [n_, kk, secs_]; tot_ += 1; var inn := ""
					for sd: String in ["l", "r"]:
						var T9 := R9.bone("thigh_" + sd).origin; var C9 := R9.bone("calf_" + sd).origin; var F9 := R9.bone("foot_" + sd).origin; var k9 := rad_to_deg((C9 - T9).angle_to(F9 - C9)); var h9 := rad_to_deg((C9 - T9).angle_to(P_ - S_)); kf.append(k9); hf.append(h9); line_ += " knee %3.0f hip %3.0f" % [k9, h9]
						for w_: String in ["foot_" + sd, "toe_" + sd, "hand_" + sd]:
							var X9 := R9.bone(w_).origin; var c9 := Geometry3D.get_closest_point_to_segment(X9, P_, S_)
							if X9.distance_to(c9) < 0.13: inn += " " + w_
					var wide := R9.bone("foot_l").origin.distance_to(R9.bone("foot_r").origin); line_ += " most %3.0f feet apart %.2f head jumped %.2f m" % [rad_to_deg(worst), wide, jump_]
					if maxf(kf[-1], kf[-2]) < 22.0 and wide < 0.32: flat += 1; line_ += " PLANK"
					if inn != "": bad_ += 1; line_ += " INSIDE" + inn
					print(line_)
					if a.size() < 4: Game.crowd.corpses.erase(q9); Game.crowd.remove(q9)
				kf.sort(); print("FALLS %d  limbs inside the trunk %d  like a plank %d  knees median %.0f most %.0f  hips most %.0f" % [tot_, bad_, flat, kf[kf.size() / 2], kf[-1], hf.max()])
			"duel":                                 # duel name n secs every side h dist fov: the player and the person put there with `ped`, from beside both; the fire button every so many seconds (0 = never)
				var q8: Ped = pl.get_meta("q"); var nx8 := 0.0; var d8 := q8.global_position - pl.global_position; d8.y = 0.0; d8 = d8.normalized(); var s8 := Vector3(-d8.z, 0.0, d8.x) * float(a[5]); var cd: FollowCam = main.cam; var m_ := ""; var t9: float = Game.time
				for i_ in int(a[2]):
					var t8: float = Game.time + float(a[3]) / float(a[2])
					while Game.time < t8 - 0.001:
						await get_tree().process_frame
						if float(a[4]) > 0.0 and Game.time > nx8: nx8 = Game.time + float(a[4]); pl.input.press("fire")
						var k8 := "%s / %s" % [pl.mo, q8.mo if is_instance_valid(q8) else "-"]
						if k8 != m_: m_ = k8; print("   %.2f picture %d  %s  l %.2f" % [Game.time - t9, i_, k8, q8.global_position.distance_to(pl.global_position)])
					var P8 := pl.get_global_transform_interpolated().origin; var m8 := (P8 + q8.get_global_transform_interpolated().origin) * 0.5; cd.cine = true
					if a.size() > 9: m8 = q8.get_global_transform_interpolated().origin          # a tenth word: the other person alone
					cd.fov = float(a[8]); cd.global_position = m8 + s8 * float(a[7]) + Vector3(0, float(a[6]), 0); cd.look_at(m8 + Vector3(0, 0.92 if a.size() < 10 else 0.70, 0))
					await _snap("%s%02d" % [a[1], i_])
			"stance":                               # stance [secs]: which recordings the hero stands in, how often they change, how far feet and hips travel meanwhile
				var n_ := {}; var R_: Rig = pl.rig; var was_ := ""; var t1: float = Game.time + (float(a[1]) if a.size() > 1 else 10.0); var tr := [0.0, 0.0, 0.0]; var pv := []; var line := ""; var t_ := Game.time; var up_ := [0.0, 0.0]
				while Game.time < t1:
					await get_tree().process_frame
					var nm := String(Moves.list[int(Moves.core.info(R_.k, 0))].name) if R_.core else R_.clip; var P3 := [R_.bone("foot_l").origin, R_.bone("foot_r").origin, R_.bone("pelvis").origin]
					if nm != was_: line += "  %.1f %s" % [Game.time - t_, nm]; was_ = nm
					n_[nm] = float(n_.get(nm, 0.0)) + get_process_delta_time()
					if pv.size(): for i_ in 3: tr[i_] += Vector2(P3[i_].x - pv[i_].x, P3[i_].z - pv[i_].z).length()
					for i_ in 2: up_[i_] = maxf(up_[i_], P3[i_].y - pl.global_position.y)
					pv = P3
				print("STANCE", line, "  | seconds ", n_, "  | travelled left %.2f right %.2f hips %.2f m, ankles up to %.2f %.2f" % [tr[0], tr[1], tr[2], up_[0], up_[1]])
			"till":                                 # till <expression>: draws pictures until it is true (800 at most)
				var te_ := Expression.new(); te_.parse(" ".join(a.slice(1)), ["pl", "Game", "main"])
				for tq_ in 800:
					if te_.execute([pl, Game, main], self): break
					await get_tree().process_frame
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
				if a[1].is_valid_float(): a.insert(1, "=")
				var c: FollowCam = main.cam; c.cine = a[1] != "off"
				if c.cine:
					var o := Vector3(float(a[2]), float(a[3]), float(a[4])); c.position = pl.global_position + Basis(Vector3.UP, pl.yaw) * o if a[1] == "~" else o; c.rotation = Vector3(deg_to_rad(float(a[6])), deg_to_rad(float(a[5])) + (pl.yaw if a[1] == "~" else 0.0), 0); c.fov = float(a[7]) if a.size() > 7 else 60.0
			"side":                                 # side x y z fov : a camera that travels along beside the player and looks at the hips; "side off"
				var sc: FollowCam = main.cam; sc.cine = a[1] != "off"; beside = Vector3(float(a[1]), float(a[2]), float(a[3])) if sc.cine else Vector3.INF; beside_yaw = pl.yaw
				if sc.cine: sc.fov = float(a[4]) if a.size() > 4 else 45.0
			"clerk":                                # clerk [fov] [side] : what a customer sees of whoever stands behind the counter
				var R: Rooms.Room = Game.rooms.live.get(shop_i); if R == null or not is_instance_valid(R.keeper): print("  nobody there"); continue
				var kc: FollowCam = main.cam; kc.cine = true; var kp: Vector3 = R.keeper.global_position; var dp := R.spot(R.K.meta.desk[0], R.K.meta.desk[1]); kc.position = dp + (dp - kp).normalized() * 0.25 + (dp - kp).normalized().cross(Vector3.UP) * (float(a[2]) if a.size() > 2 else 0.0) + Vector3(0, 1.62, 0); kc.look_at(kp + Vector3(0, 1.20, 0)); kc.fov = float(a[1]) if a.size() > 1 else 55.0; print("  clerk ", R.keeper.look.parts, " ", R.keeper.look.col)
			"viewto":                               # free camera aimed at a thing: viewto dx dy dz fov expression
				var ev := Expression.new(); ev.parse(" ".join(a.slice(5)), ["pl", "Game", "main"]); var tp: Vector3 = ev.execute([pl, Game, main], self); var vc: FollowCam = main.cam; vc.cine = true; vc.position = tp + Vector3(float(a[1]), float(a[2]), float(a[3])); vc.look_at(tp); vc.fov = float(a[4]); print("viewto ", tp.snappedf(0.1))
			"pano":                                 # pano name x h z [exposure] : the town all round from one point, without people, cars and sky (magenta): the raw material of the reflections
				Game.crowd.enabled = false; Game.traffic.enabled = false; Game.hud.visible = false; var sk_: SkyRig = Game.sky; sk_.process_mode = Node.PROCESS_MODE_DISABLED; sk_.apply(true); sk_.dome.visible = false; Game.world.lamps.visible = false; var ev_ := sk_.env; ev_.background_color = Color(1, 0, 1); ev_.fog_enabled = false; ev_.glow_enabled = false; ev_.adjustment_enabled = false; ev_.tonemap_mode = Environment.TONE_MAPPER_LINEAR; ev_.tonemap_exposure = float(a[5]) if a.size() > 5 else 1.0
				for v in Vehicle.live: v.visible = false
				for p in Game.crowd.peds: p.visible = false
				for c in Game.traffic.get_children(): if c is VisualInstance3D: c.visible = false
				pl.visible = false; var pc: FollowCam = main.cam; pc.cine = true; pc.fov = 90.0; pc.position = Vector3(float(a[2]), Game.world.height(float(a[2]), float(a[4])) + float(a[3]), float(a[4]))
				for k in 5:
					pc.rotation = Vector3(0, -k * PI / 2.0, 0) if k < 4 else Vector3(PI / 2.0, 0, 0)          # 0 north (-z), 1 east, 2 south, 3 west, 4 up (its upper edge to the south)
					for w in 3: await get_tree().process_frame
					await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(out + "%s_%d.png" % [a[1], k])
				print("pano done")
			"prof":
				var N: Dictionary = {"traffic": Game.traffic, "crowd": Game.crowd, "peds": null, "vehicles": null, "player": pl, "cam": main.cam, "world": main.world, "props": main.world.props, "sky": main.world.sky, "hud": Game.hud, "fx": Game.fx}; var base := await _ms(); print("frame %.2f ms" % base)
				for k in N:
					var L: Array = Game.crowd.peds.duplicate() if k == "peds" else (Vehicle.live.duplicate() if k == "vehicles" else [N[k]]); if L[0] == null: continue
					var st := L.map(func(n): return [n, n.process_mode]); for n in L: n.process_mode = Node.PROCESS_MODE_DISABLED
					var m := await _ms(); print("  without %s: %.2f ms (saves %.2f)" % [k, m, base - m])
					for x in st: x[0].process_mode = x[1]
			"cost": await _cost()
			"bench":                                # bench 0,1,2|all [parts] : the built-in performance test
				var B := Bench.new(); B.quiet = true; add_child(B); var wl := []; if a.size() > 1 and a[1] != "all": for x in a[1].split(","): wl.append(int(x))
				print(await B.run(wl, a.size() > 2)); for o in B.rows: print("  ", o.name, " n ", o.n); for r in o.table: print("      %-14s total %.1f ms  longest %.2f  %d times" % r)
				B.long_.sort_custom(func(x, y): return x[0] > y[0]); print("LONG PICTURES over %.0f ms: %d" % [B.slow_, B.long_.size()])
				for q in B.long_.slice(0, 40):
					var L_ := []; for k_ in q[1]: L_.append([int(q[1][k_]), k_])
					L_.sort(); L_.reverse(); var o_ := ""; for e_ in L_.slice(0, 5): if e_[0] > 400: o_ += "  %s %.1f" % [e_[1], e_[0] / 1000.0]
					print("  %.1f ms at %.0f m   programs built %d  %s" % [q[0], q[3], q[2], o_])
			"phone": get_viewport().mesh_lod_threshold *= float(get_viewport().size.x) / 2400.0; print("phone: detail levels as on a screen 2400 pixels wide")
			"quality": Store.set_.quality = int(a[1]); Store.apply(false); print("quality ", a[1])
			"buttons": await _buttons(a[1] if a.size() > 1 else "")
			"own":                                  # sit in a car that belongs to the player: own kind x z
				var ov: Vehicle = Game.traffic.take(a[1], Transform3D(Basis(Vector3.UP, pl.yaw), _ground(pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0, float(a[3])))), Vehicle.PHYS, Color("#1d3a5f")); ov.owner_tag = "player"; pl._board(ov); pl._sit(ov); await get_tree().physics_frame; print("own ", ov.label(), " state ", pl.state, " held ", Game.econ.hold_car() == ov)
			"trace":                                # trace secs [every n ticks] : how the player moves
				var ev := int(a[2]) if a.size() > 2 else 6; var n := int(float(a[1]) * 60.0); var lp0: Vector3 = pl.global_position
				for i in n:
					await get_tree().physics_frame
					if i % ev: continue
					var d: Vector3 = pl.global_position - lp0; lp0 = pl.global_position; var way := rad_to_deg(atan2(d.x, d.z)) if Vector2(d.x, d.z).length() > 0.01 else 999.0; var m: RigMod = pl.rig.mod
					print("  %.2f pos %s%s go %.2f m/s way %4.0f yaw %4.0f %s x%.2f lean %.2f %.2f feet %.2f %.2f hip %.2f st %d act '%s'" % [i / 60.0, pl.global_position.snappedf(0.01), (" q %.2f st %d %s" % [pl.get_meta("q").global_position.distance_to(pl.global_position), pl.get_meta("q").state, pl.get_meta("q").rig.clip]) if pl.has_meta("q") else "", d.length() * 60.0 / ev, way, rad_to_deg(pl.yaw), pl.rig.clip, pl.rig.pace, pl.lean_.x, pl.lean_.y, m.foot[0], m.foot[1], m.hip, pl.state, pl.act])
					for c in pl.feet.touched:
						if c[3].y > 0.8: continue
						var K = Game.world.props.kind_of(c[1]); print("      against v ", pl.velocity.snappedf(0.01), " ", c[0], " ", K.name if K else "", " n ", c[3].snappedf(0.01), " at ", (c[2] - pl.global_position).snappedf(0.01))
			"walkto":                               # walkto x y z [secs] : straight there with the thumb; how far it got, and how high
				var g := Vector3(float(a[1]), float(a[2]), float(a[3])); var t0: float = Game.time; var most := float(a[4]) if a.size() > 4 else 12.0; var hi := -99.0; var lo := 99.0; var jolts := 0; var ly := pl.global_position.y + pl.lift
				while Game.time - t0 < most:
					var d := g - pl.global_position; d.y = 0.0; if d.length() < 0.25: break
					main.cam.yaw = atan2(d.x, d.z); held.move = [0.0, 0.7 if d.length() > 0.8 else 0.4]; await get_tree().physics_frame
					var vy := pl.global_position.y + pl.lift; if absf(vy - ly) > 0.075: jolts += 1
					ly = vy; hi = maxf(hi, pl.global_position.y); lo = minf(lo, pl.global_position.y)
				held.erase("move"); print("  walkto ", g, " -> ", pl.global_position.snappedf(0.01), " in ", snappedf(Game.time - t0, 0.1), " s, height ", snappedf(lo, 0.01), "..", snappedf(hi, 0.01), ", jolts ", jolts, ", state ", pl.state, " ground ", pl.feet.on)
			"thing":                                 # thing kind dx dz [yaw] : sets a prop down in front of the player, fixed to the ground
				var F: PropField = Game.world.props; var K = F.kinds.get(a[1])
				if K == null: print("no prop ", a[1])
				else: var o := pl.global_position + Basis(Vector3.UP, pl.yaw) * Vector3(float(a[2]), 0, float(a[3])); o.y = Game.world.height(o.x, o.z); var lp_ := F.spawn_loose(K, Transform3D(Basis(Vector3.UP, pl.yaw + deg_to_rad(float(a[4]) if a.size() > 4 else 0.0)), o), Color.WHITE, Vector3.ZERO); lp_.freeze = true; lp_.collision_layer = 8; lp_.global_position = o; lp_.angular_velocity = Vector3.ZERO; print("thing ", a[1], " ", K.meta.get("box", K.meta.get("cyl", "")))
			"put":                                  # put x y z yaw : exactly there, without looking for the ground
				await main.place(Vector3(float(a[1]), float(a[2]), float(a[3])), deg_to_rad(float(a[4]) if a.size() > 4 else 0.0)); pl.warp(Vector3(float(a[1]), float(a[2]), float(a[3])), deg_to_rad(float(a[4]) if a.size() > 4 else 0.0))
			"wedge": await _wedge(a[1], (a[2] if a.size() > 2 else "corvane").split(","), int(a[3]) if a.size() > 3 else 2)
			"camwatch": await _camwatch(float(a[1]), int(a[2]) if a.size() > 2 else 0)          # camwatch secs part
			"bumble": await _bumble(float(a[1]), int(a[2]) if a.size() > 2 else 0, int(a[3]) if a.size() > 3 else 1, a[4] if a.size() > 4 else "")          # bumble secs part parts [kind]
			"tumble": await _tumble(float(a[1]), int(a[2]) if a.size() > 2 else 0, a[3] if a.size() > 3 else "")          # tumble secs part [shop|street]
			"kick": await _kick(int(a[1]) if a.size() > 1 else 0, int(a[2]) if a.size() > 2 else 1)          # kick part parts
			"stroll": await _stroll(float(a[1]), int(a[2]) if a.size() > 2 else 0, int(a[3]) if a.size() > 3 else 1, int(a[4]) if a.size() > 4 else 1)          # stroll secs part parts [seed]
			"swipe":                                                # a finger on the glass: swipe x y dx dy seconds (in the units of the interface, 720 high), through the whole chain of the touch controls
				main.input.touch = true; var p0 := Vector2(float(a[1]), float(a[2])); if p0.y < 0.0: p0.y += Game.hud.pad.size.y
				if p0.x < 0.0: p0.x += Game.hud.pad.size.x
				var by := Vector2(float(a[3]), float(a[4])); var T: float = maxf(float(a[5]), 0.01); var xf := get_viewport().get_final_transform(); var y0: float = main.cam.yaw; var q0: float = main.cam.pitch; var pad_: TouchPad = Game.hud.pad; pad_.visible = true; var e0 := InputEventScreenTouch.new(); e0.index = 3; e0.pressed = true; e0.position = xf * p0; Input.parse_input_event(e0); var g0 := 0.0; var was := p0; var nf := 0
				while g0 < T: await get_tree().process_frame; g0 += get_process_delta_time(); nf += 1; var at_ := p0 + by * minf(g0 / T, 1.0); var ed := InputEventScreenDrag.new(); ed.index = 3; ed.position = xf * at_; ed.relative = xf.basis_xform(at_ - was); Input.parse_input_event(ed); was = at_
				if a.size() > 6: for w_ in int(float(a[6]) * 60.0): await get_tree().physics_frame          # the finger stays where it is for a while
				for w_ in 3: await get_tree().process_frame
				print("swipe (%.0f, %.0f) by (%.0f, %.0f) in %.2f s, %d pictures: turned %.1f, tilted %.1f degrees" % [p0.x, p0.y, by.x, by.y, T, nf, rad_to_deg(wrapf(main.cam.yaw - y0, -PI, PI)), rad_to_deg(main.cam.pitch - q0)]); var e1 := InputEventScreenTouch.new(); e1.index = 3; e1.position = xf * was; Input.parse_input_event(e1); await get_tree().process_frame
			"feel":                                 # feel x y z dx dz : does the body that feels ahead for everybody stop at that wall?
				var c_: Crowd = Game.crowd; var o_ := Vector3(float(a[1]), float(a[2]), float(a[3])); var d_ := Vector3(float(a[4]), 0, float(a[5])); var h_ := Game.ray(o_ + Vector3(0, 0.9, 0), o_ + Vector3(0, 0.9, 0) + d_, 1)
				for y_ in [0.2, 0.5, 0.9, 1.3, 1.6]: var hh: Dictionary = Game.ray(o_ + Vector3(0, y_, 0), o_ + Vector3(0, y_, 0) + d_, 1); print("  ray at ", y_, "  ", (hh.position as Vector3).snappedf(0.01) if hh.size() else "nothing", " normal ", (hh.normal as Vector3).snappedf(0.01) if hh.size() else "-")
				for step_ in [1.0, 0.25, 0.05]:
					var at_ := o_; var l_ := 0.0; var hit_ := false
					while l_ < d_.length():
						c_.mp.from = Transform3D(Basis(), at_); c_.mp.motion = d_.normalized() * step_
						if PhysicsServer3D.body_test_motion(c_.feel.get_rid(), c_.mp, c_.mr): hit_ = true; print("  step ", step_, " stopped after ", snappedf(l_ + c_.mr.get_travel().length(), 0.01), " normal ", c_.mr.get_collision_normal().snappedf(0.01), " depth ", snappedf(c_.mr.get_collision_depth(), 0.001), " collider ", c_.mr.get_collider()); break
						at_ += d_.normalized() * step_; l_ += step_
					if not hit_: print("  step ", step_, " not stopped")
			"snaps":                                # snaps on|log [radius] ... snaps off: jumps in what is really drawn, of everybody near the camera (dev/snaps.gd)
				var S_ := get_node_or_null("Snaps"); if S_ == null: S_ = load("res://dev/snaps.gd").new(); S_.name = "Snaps"; add_child(S_)
				if a[1] == "off": S_.end()
				else: S_.begin(float(a[2]) if a.size() > 2 else 25.0); S_.log_ = a[1] == "log"
			"scripts": EngineDebugger.profiler_enable("scripts", a[1] == "on")          # needs godot -d: time per script function, printed at "off"
			"draw": RenderingServer.render_loop_enabled = a[1] == "on"          # normally only the pictures are drawn; "draw on" draws everything, as on the phone
			"pipes": var I := RenderingServer.get_rendering_info; print("pipes: mesh %d surface %d DRAW %d background %d canvas %d" % [I.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH), I.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE), I.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW), I.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION), I.call(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS)])
			"stat": print("phys %.2f ms  idle %.2f ms  nodes %d" % [Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000, Performance.get_monitor(Performance.TIME_PROCESS) * 1000, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
	get_tree().quit()
## one picture of this very moment, for films
func _snap(n: String) -> void:
	RenderingServer.render_loop_enabled = true
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
	RenderingServer.render_loop_enabled = false
func _ground(p: Vector3) -> Vector3: var h := Game.ray(p + Vector3(0, 6, 0), p - Vector3(0, 12, 0), 1); return (h.position if h.size() else p) + Vector3(0, 0.05, 0)
func _ms() -> float:
	for i in 3: await get_tree().process_frame
	var t := Time.get_ticks_usec()
	for i in 90: await get_tree().process_frame
	return (Time.get_ticks_usec() - t) / 90000.0
## What each group of things adds to the picture: draws and triangles, seen + in the shadow map
func _ri() -> PackedInt64Array:
	RenderingServer.render_loop_enabled = true
	for i in 2: await RenderingServer.frame_post_draw
	var v := get_viewport().get_viewport_rid(); var o := PackedInt64Array(); for t in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]: for k in [RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME]: o.append(RenderingServer.viewport_get_render_info(v, t, k))
	return o
func _cost() -> void:
	var W: CityWorld = main.world; var G := {"city": [], "rooms": [], "far city": [], "far trees": W.tree_nodes.duplicate(), "grass": [W.grass], "water": [W.water], "cars": Vehicle.live.duplicate(), "people": Game.crowd.peds.duplicate() + [main.pl], "fx": [Game.fx], "props trees": [], "props plants": [], "props other": [], "parked": Game.traffic.mm.values()}
	for c in W.cells:
		for m in W.cells[c].node.get_children(): if m is MeshInstance3D: G["rooms" if m.mesh == W.cells[c].data.room else "city"].append(m)
	for m in W.get_children(): if m is MeshInstance3D and m != W.water: G["far city"].append(m)
	for n in W.props.kinds:
		var K = W.props.kinds[n]; for m in K.mm + [K.sh]: if m: G["props trees" if K.tree else ("props plants" if K.soft else "props other")].append(m)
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
## Drives real cars with careless thumbs: over kerbs, through parks, into walls, backwards. Reports what a car should never do.
func _bumble(secs: float, part: int, _parts: int, only: String) -> void:
	var pl: Player = main.pl; var r := RandomNumberGenerator.new(); r.seed = 991 * part + 17; var g: CityGraph = Game.nav.g; var F := {}; var L := []; var t0 := Time.get_ticks_msec(); var way := 0.0; var ticks := 0; var runs := 0; var hits := 0
	Game.law.enabled = false; Game.crowd.enabled = false; Game.traffic.enabled = false; for q in Game.crowd.peds.duplicate(): Game.crowd.remove(q)
	for c in Game.traffic.cars.duplicate(): Game.traffic.give(c.v)
	var KINDS := ["corvane", "pipkin", "brawler", "serrano", "highmoor", "haulette", "bus", "kestrel", "towline", "courier", "vantro", "drover", "ambulance", "hauler"]
	var note := func(k: String, what: String) -> void: F[k] = int(F.get(k, 0)) + 1; if int(F[k]) <= 7: L.append(k + ": " + what)
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		var o: Vector3 = g.lane_pts[r.randi() % g.lane_pts.size()]; var e: Array = Game.nav.nearest_lane(o, Vector3.ZERO, 30.0); if e.is_empty(): continue
		var d: Vector3 = e[4]; held.clear(); await main.place(e[3] + Vector3(0, 0.4, 0), atan2(d.x, d.z)); var kind: String = only if only else KINDS[r.randi() % KINDS.size()]; runs += 1
		var v: Vehicle = Game.traffic.take(kind, Transform3D(Basis(Vector3.UP, pl.yaw), pl.global_position + Vector3(0, 0.05, 0)), Vehicle.PHYS); v.owner_tag = "test"; pl.seat_i = 0; pl._board(v); pl.cs.disabled = true; pl._sit(v)
		for k in 30: await get_tree().physics_frame
		var leg := 0; var gas := 0.0; var st := 0.0; var hb := false; var lv := v.linear_velocity; var roof := 0; var still := 0; var last := v.global_position; var hist := []; var t := 0; var ly := v.global_position.y
		while t < 60 * 10 and is_instance_valid(v) and pl.car == v and not v.dead:
			if leg <= 0: leg = r.randi_range(50, 170); gas = [1.0, 1.0, 1.0, 0.6, 0.35, -1.0][r.randi() % 6]; st = [0.0, 0.0, 0.25, -0.25, 1.0, -1.0, 0.6, -0.6][r.randi() % 8]; hb = r.randf() < 0.10; still = 0
			leg -= 1; t += 1; ticks += 1; held["gas"] = [maxf(gas, 0.0)]; held["brake"] = [maxf(-gas, 0.0)]; held["steer"] = [st]
			if hb: held["hand"] = [1.0]
			else: held.erase("hand")
			await get_tree().physics_frame
			if not is_instance_valid(v) or pl.car != v: break
			var q := v.global_position; var w := v.linear_velocity; var dv := w - lv; way += Vector2(q.x - last.x, q.z - last.z).length(); hist.append(q); if hist.size() > 110: hist.pop_front()
			if v.held: last = q; lv = w; continue
			var on: String = "%s %s at %s speed %.1f" % [kind, "back" if gas < 0.0 else "", q.snappedf(0.01), v.speed]
			if dv.length() > 3.0: hits += 1
			if dv.y > 2.6: note.call("thrown up", "%s dv.y %.1f, moves %s" % [on, dv.y, w.snappedf(0.1)])
			if v.angular_velocity.length() > 7.5: note.call("whirls", "%s %.1f rad/s" % [on, v.angular_velocity.length()]); break
			if q.distance_to(last) > maxf(w.length(), lv.length()) / 60.0 * 1.6 + 0.12: note.call("jumps", "%s by %.2f m to %s" % [on, q.distance_to(last), (q - last).snappedf(0.01)])
			if q.y < Game.world.height(q.x, q.z) - 1.5 and q.y > -0.5 and Game.ray(q + Vector3(0, 0.6, 0), q - Vector3(0, 3, 0), 1).is_empty(): note.call("under the ground", "%s ground %.1f" % [on, Game.world.height(q.x, q.z)]); break
			roof = roof + 1 if v.global_basis.y.y < 0.25 else 0
			if roof == 150: note.call("lies on its side or roof", "%s up %.2f" % [on, v.global_basis.y.y]); break
			if q.y < -0.7: F["into the water"] = int(F.get("into the water", 0)) + 1; break
			still += 1
			if still > 110 and absf(gas) > 0.3 and not hb and hist.size() >= 110 and (q - (hist[0] as Vector3)).length() < 0.5:
				var f := v.global_basis.z * signf(gas); var wall := false; var h_ := v.half(); var ext := h_.y + absf(v.mid_z()); var who := ""
				for x in [-0.8, 0.0, 0.8]:
					for y_ in [0.45, 0.9]:
						var a_: Vector3 = q + v.global_basis.x * h_.x * x + Vector3(0, y_ + 0.05, 0); var h := Game.ray(a_, a_ + f * (ext + 0.7), 1 | 2 | 8, [v.get_rid()]); if h.size(): wall = true
				var s_ := PhysicsServer3D.body_get_direct_state(v.get_rid()); for i in s_.get_contact_count(): var c = s_.get_contact_collider_object(i); var K = Game.world.props.kind_of(s_.get_contact_collider(i)) if c == Game.world.props else null; who += " " + (K.name if K else ("car" if c is Vehicle else (str(c.name) if c else "?"))) + str((s_.get_contact_collider_position(i) - q).snappedf(0.1)) + str(s_.get_contact_local_normal(i).snappedf(0.1))
				if not wall: note.call("stands still with the pedal down", "%s yaw %.1f gas %.2f thr %.2f brk %.2f steer %.2f hb %s engine %s hp %.0f dazed %.1f tyres %s wheels %d comp %s vel %s up %.2f touching%s" % [on, rad_to_deg(v.global_rotation.y), gas, v.thr, v.brk, v.st, v.hb, v.engine, v.hp, v.dazed, v.tyre, v.on_ground, v.comp, w.snappedf(0.01), v.global_basis.y.y, who])
				leg = 0; hist.clear()
			last = q; lv = w
		held.clear(); pl.warp(pl.global_position + Vector3(0, 0.5, 0)); if pl.car: pl.leave_car(true)
		pl.car = null; pl.state = Player.FOOT; pl.cs.disabled = false; pl.hp = 100.0
		if is_instance_valid(v): v.driver = null; Game.traffic.give(v)
		await get_tree().physics_frame
	print("  bumble: %d runs, %.1f km in %d s of driving, %d hard knocks; faults %s" % [runs, way / 1000.0, ticks / 60, hits, F])
	for l in L: print("    ", l)
## Rams things that stand fast, backwards and forwards and with one corner, and then tries to drive away again
func _wedge(prop: String, kinds: PackedStringArray, n: int) -> void:
	var pl: Player = main.pl; Game.law.enabled = false; Game.crowd.enabled = false; Game.traffic.enabled = false; for q in Game.crowd.peds.duplicate(): Game.crowd.remove(q)
	for c in Game.traffic.cars.duplicate(): Game.traffic.give(c.v)
	var L: Array = Game.world.props.find(prop, pl.global_position, 120.0); var bad := 0; var tries := 0
	for i in mini(n, L.size()):
		var at: Vector3 = L[i].origin; var e: Array = Game.nav.nearest_lane(at, Vector3.ZERO, 30.0); if e.is_empty(): continue
		var to_: Vector3 = (e[3] as Vector3) - at; to_.y = 0.0; to_ = to_.normalized()
		for kind in kinds:
			for way: float in [1.0, -1.0]:
				for off: float in [0.0, 0.75, -0.75]:
					var H: Vehicle = Game.traffic.take(kind, Transform3D(Basis(), Vector3(0, -300, 0)), Vehicle.OFF); var h_ := H.half(); Game.traffic.give(H)
					var side := Vector3.UP.cross(to_); var p := at + to_ * (h_.y + 2.4) + side * off * h_.x; p.y = Game.world.height(p.x, p.z) + 0.3; var yaw_ := atan2(-to_.x * way, -to_.z * way)
					var v: Vehicle = Game.traffic.take(kind, Transform3D(Basis(Vector3.UP, yaw_), p), Vehicle.PHYS); v.owner_tag = "test"; held.clear(); pl.seat_i = 0; pl._board(v); pl.cs.disabled = true; pl._sit(v); tries += 1
					for k in 30: await get_tree().physics_frame
					held["gas"] = [1.0 if way > 0.0 else 0.0]; held["brake"] = [1.0 if way < 0.0 else 0.0]
					for k in 110: await get_tree().physics_frame
					var q := v.global_position; held["gas"] = [1.0 if way < 0.0 else 0.0]; held["brake"] = [1.0 if way > 0.0 else 0.0]
					for k in 150: await get_tree().physics_frame
					var m := v.global_position.distance_to(q); var s_ := PhysicsServer3D.body_get_direct_state(v.get_rid()); var who := ""
					for j in s_.get_contact_count(): who += " %s %s" % [s_.get_contact_local_normal(j).snappedf(0.1), (s_.get_contact_local_position(j) * v.global_transform if false else v.global_transform.affine_inverse() * s_.get_contact_local_position(j)).snappedf(0.1)]
					if m < 2.0: bad += 1; print("    %s into %s %s, corner %.2f: got only %.2f m away again, wheels %d comp %s hp %.0f contacts%s" % [kind, prop, "forwards" if way > 0.0 else "backwards", off, m, v.on_ground, v.comp, v.hp, who])
					held.clear(); pl.warp(pl.global_position + Vector3(0, 0.5, 0)); if pl.car: pl.leave_car(true)
					pl.car = null; pl.state = Player.FOOT; pl.cs.disabled = false; pl.hp = 100.0; v.driver = null; Game.traffic.give(v); await get_tree().physics_frame
	print("  wedge %s: %d tries, %d stuck" % [prop, tries, bad])
## Knocks people over all around the city and in shops and looks how they end up: nobody may stay upright, hang in the air, lie under the floor or come apart.
func _tumble(secs: float, part: int, only: String) -> void:
	var pl: Player = main.pl; var r := RandomNumberGenerator.new(); r.seed = 733 * part + 5; var F := {}; var L := []; var t0 := Time.get_ticks_msec(); var n := 0; var rest := 0.0; var g: CityGraph = Game.nav.g; var most := 0.0
	Game.law.enabled = false; Game.crowd.enabled = false; Game.traffic.enabled = false; pl.god = true
	var note := func(k: String, what: String) -> void: F[k] = int(F.get(k, 0)) + 1; if int(F[k]) <= 9: L.append(k + ": " + what)
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		for q in Game.crowd.peds.duplicate(): Game.crowd.remove(q, true)
		var shop: bool = only == "shop" or only == "" and r.randf() < 0.4; var who: Array[Ped] = []; var where := ""
		if shop:
			var row: Array = Game.rooms.rows[r.randi() % Game.rooms.rows.size()]; await main.place(Vector3(row[0], row[1] + 0.1, row[2]) + Vector3(sin(row[3]), 0, cos(row[3])) * 1.6 + Vector3(cos(row[3]), 0, -sin(row[3])) * float(row[4]) * 0.5, float(row[3]) + PI)
			for k in 50: await get_tree().physics_frame
			for i in Game.rooms.live: var R: Rooms.Room = Game.rooms.live[i]; for q in R.folk: if is_instance_valid(q) and q.state != Ped.DEAD and who.size() < 3: who.append(q); where = "shop %d %s" % [i, R.kind]
		else:
			var o: Vector3 = g.walk[r.randi() % g.walk.size()]; await main.place(o + Vector3(0, 0.1, 0), r.randf() * TAU); where = "street"
			for k in 20: await get_tree().physics_frame
			for k in 3:
				var at := pl.global_position + Vector3(r.randf_range(-3.5, 3.5), 0, r.randf_range(-3.5, 3.5)); var h := Game.ray(at + Vector3(0, 1.2, 0), at - Vector3(0, 1.5, 0), 1)
				if h.size() and Game.ray(pl.global_position + Vector3(0, 1.0, 0), at + Vector3(0, 1.0, 0), 1 | 2 | 8).is_empty(): who.append(Game.crowd.spawn(Looks.random(r.randi(), "midtown", -1, ""), h.position, Ped.STAND))
		for k in 6: await get_tree().physics_frame
		var T := {}
		for q in who:
			var a := r.randf() * TAU; var pow_: float = [0.0, 0.0, 1.5, 3.0, 5.0, 8.0][r.randi() % 6]; var push := Vector3(sin(a) * pow_, pow_ * 0.35, cos(a) * pow_); var dead := r.randf() < 0.65
			T[q] = {from = q.global_position, push = push, dead = dead, t = 0.0, apart = 0.0, v = 0.0, foot = q.ground}
			if dead: q.die(push)
			else: q.knock(push)
		var t := 0
		while t < 60 * 8:
			await get_tree().physics_frame; t += 1; var busy := false
			for q: Ped in T:
				var D: Ragdoll = q.ragd; var M: Dictionary = T[q]
				if D == null or not is_instance_valid(D) or D.parts.is_empty(): continue
				busy = true; M.t = t / 60.0; M.parts = []; M.gap = 0.0
				for b in D.parts: M.parts.append(b.global_position); if t > 45: M.v = maxf(M.v, b.linear_velocity.length())
				for j in Ragdoll.LINK: var b_: RigidBody3D = D.parts[j[0]]; var a_: RigidBody3D = D.parts[j[1]]; var rest_: Vector3 = D.sk.get_bone_global_rest(Ragdoll.PIECE[j[1]][0]).affine_inverse() * D.sk.get_bone_global_rest(Ragdoll.PIECE[j[0]][0]).origin; var gap: float = (a_.global_transform * rest_).distance_to(b_.global_position); M.apart = maxf(M.apart, gap); M.gap = maxf(M.gap, gap)
			if not busy: break
		for q: Ped in T:
			var M: Dictionary = T[q]
			if not M.has("parts"): note.call("no body physics", "%s %s" % [where, q.global_position.snappedf(0.01)]); continue
			n += 1; rest += M.t; var P: Array = M.parts; var hip: Vector3 = P[0]; var head: Vector3 = P[2]; var low: float = 1e9; for p: Vector3 in P: low = minf(low, p.y)
			var gr := Game.ray(hip + Vector3(0, 0.5, 0), hip - Vector3(0, 4, 0), 1); var gy: float = gr.position.y if gr.size() else -99.0
			var line: String = "%s from %s push %s %s hip %s head %.2f lowest %.2f over the floor, %.1f s" % [where, M.from.snappedf(0.01), M.push.snappedf(0.1), "dead" if M.dead else "alive", hip.snappedf(0.01), head.y - gy, low - gy, M.t]
			if gr.is_empty(): note.call("no floor below", line)
			elif head.y - gy > 0.85 and (P[1] - P[0]).normalized().y > 0.45 and hip.y - gy > 0.4: note.call("still upright", line)
			elif hip.y - gy > 0.62: note.call("lies over something", line)
			elif low < gy - 0.25 and low < M.from.y - 0.3: note.call("sunk in", line)
			if M.gap > 0.06: note.call("ends up apart", "%.2f m " % M.gap + line)
			if M.apart > 0.2: note.call("comes apart", "%.2f m " % M.apart + line)
			if M.v > 14.0: note.call("shoots off", "%.1f m/s " % M.v + line)
			if shop:
				if Game.rooms.at(M.from, 0.3) != Game.rooms.at(hip, 0.1): note.call("out of the room", line)
			else:
				var w_ := Game.ray(M.from + Vector3(0, 1.0, 0), hip + Vector3(0, 0.15, 0), 1); if w_.size() and w_.position.distance_to(hip) > 0.35: note.call("behind a wall", line)
			most = maxf(most, M.t)
		for k in (520 if part >= 3 else 100): await get_tree().physics_frame
		for q: Ped in T:
			var M: Dictionary = T[q]
			if not is_instance_valid(q) or not M.has("parts"): continue
			var hd := q.rig.bone("head").origin
			if q.state == Ped.DEAD and hd.distance_to(M.parts[2]) > 0.35: note.call("moves after death", "%s head was at %s, now %s clip %s" % [where, (M.parts[2] as Vector3).snappedf(0.01), hd.snappedf(0.01), q.rig.clip])
			if part >= 3 and not M.dead and q.state != Ped.DEAD and (q.state == Ped.DOWN or hd.y - q.global_position.y < 0.8): note.call("does not get up", "%s state %d act %s clip %s head %.2f, %s" % [where, q.state, q.act, q.rig.clip, hd.y - q.global_position.y, q.global_position.snappedf(0.01)])
	print("  tumble: %d falls, at rest after %.1f s on average, %.1f at most; faults %s" % [n, rest / maxf(n, 1), most, F])
	for l in L: print("    ", l)
## Walks and runs into every kind of prop there is, standing where the city put it, and tells what became of both
## Walks about with a restless thumb on the view and watches the camera: sudden leaps, walls between it and the player, walls cut open by its front pane
func _camwatch(secs: float, part: int) -> void:
	var pl: Player = main.pl; var cam: FollowCam = main.cam; var r := RandomNumberGenerator.new(); r.seed = 77 + part; Game.law.enabled = false; Game.crowd.enabled = false; pl.god = true; var t0 := Time.get_ticks_msec(); var n := 0; var leaps := 0; var blind := 0; var cut := 0; var L := []; var close := 0; var hidden_ := 0; var worst := 0.0
	var ids := range(Game.rooms.rows.size()); var spots := 0
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		spots += 1; held.clear()
		if r.randf() < 0.55:
			var R: Array = Game.rooms.rows[r.randi() % Game.rooms.rows.size()]; var y_: float = R[3]; var x_ := Vector3(cos(y_), 0, -sin(y_)); var f_ := Vector3(sin(y_), 0, cos(y_)); await main.place(Vector3(R[0], R[1], R[2]) + x_ * float(R[4]) * 0.5 - f_ * 3.2, y_ + PI)
		else:
			var o: Vector3 = Game.nav.g.walk[r.randi() % Game.nav.g.walk.size()]; await main.place(o, r.randf() * TAU)
		for k in 40: await get_tree().physics_frame
		var last := cam.global_position; var lp := pl.global_position; var turn_ := 0.0; var ly := cam.yaw; var lpi := cam.pitch; var ld := cam._d
		for k in 60 * 12:
			if k % 50 == 0: held["move"] = [r.randf_range(-1, 1), r.randf_range(-0.4, 1.0)]; turn_ = [0.0, 0.0, 1.2, -1.2, 2.6, -2.6][r.randi() % 6]
			cam.yaw += turn_ / 60.0; cam.pitch = clampf(cam.pitch + r.randf_range(-0.004, 0.004), -0.6, 0.4); cam.idle = 0.0
			await get_tree().process_frame
			n += 1; var c := cam.global_position; var own := (c - last).length(); var due := (pl.global_position - lp).length() * 1.5 + absf(wrapf(cam.yaw - ly, -PI, PI)) * cam._d * 1.2 + absf(cam.pitch - lpi) * cam._d + 0.02
			var leap := own - due; worst = maxf(worst, leap)
			if leap > 0.28: leaps += 1; if L.size() < 14 or leap > 1.0: L.append("leap %.2f m at %s, distance %.2f -> %.2f, player from %s state %d, view %s" % [leap, pl.global_position.snappedf(0.1), ld, cam._d, lp.snappedf(0.1), pl.state, cam.cine])
			var eye_: Vector3 = pl.global_position + Vector3(0, 1.5, 0); var h := Game.ray(eye_, c, 1); if h.size() and h.position.distance_to(c) > 0.12: blind += 1; if L.size() < 14 and blind % 12 == 1: L.append("wall between at %s, camera %s, distance %.2f" % [pl.global_position.snappedf(0.1), (c - eye_).snappedf(0.01), cam._d])
			var B := cam.global_basis; var bad := false
			for o: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]: var e := c - B.z * 0.08 + B.x * o.x * 0.11 + B.y * o.y * 0.05; if Game.ray(eye_, e, 1).size() and h.is_empty(): bad = true
			if bad: cut += 1
			if cam._d < 0.8: close += 1
			if pl.faded: hidden_ += 1
			last = c; lp = pl.global_position; ly = cam.yaw; lpi = cam.pitch; ld = cam._d
			if Time.get_ticks_msec() - t0 > secs * 1000.0: break
	held.clear(); print("  camwatch: %d places, %d pictures; leaps %d (worst %.2f m), wall between %d, pane in a wall %d, closer than 0.8 m %d, body hidden %d" % [spots, n, leaps, worst, blind, cut, close, hidden_])
	for l in L: print("     ", l)
func _touches(pl: Player) -> String:
	var o := ""
	for q in pl.feet.touched:
		var K = Game.world.props.kind_of(q[1]) if q[0] == Game.world.props else null; o += "%s%s " % [K.name if K else str(q[0]).get_slice(":", 0), (q[3] as Vector3).snappedf(0.1)]
	return o
func _kick(part: int, parts: int) -> void:
	var pl: Player = main.pl; var F: PropField = Game.world.props; Game.law.enabled = false; Game.crowd.enabled = false; Game.traffic.enabled = false; for q in Game.crowd.peds.duplicate(): Game.crowd.remove(q, true)
	for c in Game.traffic.cars.duplicate(): Game.traffic.give(c.v)
	var SPOTS := [Vector2(-470, 236), Vector2(-930, 100), Vector2(-136, 720), Vector2(300, 640), Vector2(209, -65), Vector2(640, -320), Vector2(-770, -280), Vector2(-516, -940), Vector2(1257, -1026), Vector2(487, -33), Vector2(88, 80), Vector2(560, 412), Vector2(-598, 60), Vector2(-240, -425), Vector2(-985, 330), Vector2(860, 300)]
	var seen := {}; pl.god = true
	for si in SPOTS.size():
		if si % parts != part: continue
		await main.place(Vector3(SPOTS[si].x, 0, SPOTS[si].y), 0.0)
		for k in 40: await get_tree().physics_frame
		var todo := []
		for key in Game.world.cells:
			var ce: CityWorld.Cell = Game.world.cells[key]
			if ce.data == null: continue
			for bi in ce.data.kinds.size():
				var K = F.kinds.get(ce.data.kinds[bi]); if K == null or K.meta.phys in ["tree", "hedge", "soft"] or seen.has(K.name): continue
				var buf: PackedFloat32Array = ce.data.bufs[bi]; var best := 1e9; var at := Transform3D()
				for i in range(0, buf.size() / 16):
					var t := F.xf_of(buf, i); var d := t.origin.distance_to(pl.global_position)
					if d < best and t.basis.get_scale().x > 0.1: best = d; at = t
				if best < 95.0: seen[K.name] = true; todo.append([K, at])
		for q in todo:
			var K = q[0]; var at: Transform3D = q[1]; var rad := 0.5
			if K.meta.get("cyl") is Array and K.meta.cyl.size() > 1: rad = float(K.meta.cyl[0])
			elif K.meta.get("box") is Array: rad = 0.1; for bx: Array in K.meta.box: rad = maxf(rad, maxf(absf(float(bx[0])) + float(bx[3]), absf(float(bx[2])) + float(bx[5])))
			rad = clampf(rad, 0.1, 3.0); var line := ""
			for go in [0.55, 1.0]:
				var from := Vector3.INF; var dir := Vector3.ZERO
				for k in 12:
					var a := k * TAU / 12.0 + 0.2; var o := at.origin + Vector3(sin(a), 0, cos(a)) * (rad + 1.5); var h := Game.ray(o + Vector3(0, 1.4, 0), o - Vector3(0, 1.4, 0), 1 | 8)
					if h.is_empty() or absf(h.position.y - at.origin.y) > 0.5: continue
					var hit := Game.ray(h.position + Vector3(0, 0.75, 0), at.origin + Vector3(0, 0.75, 0), 1); if hit.size(): continue
					from = h.position; dir = -Vector3(sin(a), 0, cos(a)); break
				if from == Vector3.INF: line += "  [no way in]"; continue
				await main.place(from + Vector3(0, 0.05, 0), atan2(dir.x, dir.z)); for k in 8: await get_tree().physics_frame
				var y0 := pl.global_position.y; var top := 0.0; var fast := 0.0; var n0 := F.loose.size(); var t := 0; main.cam.yaw = pl.yaw; var start := pl.global_position; var hurt_ := pl.hp; var jolt := 0.0; var lv := pl.velocity; var goal := (rad + 1.5) * 2.0
				held.clear(); held["move"] = [0.0, go]; if go == 1.0: held["run"] = [1.0]
				while t < 170 and (pl.global_position - start).dot(dir) < goal:
					await get_tree().physics_frame; t += 1; top = maxf(top, pl.global_position.y - y0); jolt = maxf(jolt, (pl.velocity - lv).length()); lv = pl.velocity
					for l in F.loose: if is_instance_valid(l): fast = maxf(fast, l.linear_velocity.length())
				held.clear(); var far_ := (pl.global_position - start).dot(dir); var ok := far_ >= goal - 0.05
				line += "  [%s %s %.1f m in %.1f s, up %.2f%s%s%s]" % ["walk" if go < 1.0 else "run", "past" if ok else "STOPPED at %s before %s," % [pl.global_position.snappedf(0.01), _touches(pl)], far_, t / 60.0, top, ", knocked loose, fastest %.1f" % fast if F.loose.size() > n0 else "", ", state %d" % pl.state if pl.state != Player.FOOT else "", ", hurt %.0f" % (hurt_ - pl.hp) if pl.hp < hurt_ - 0.5 else ""]
				for k in 6: await get_tree().physics_frame
				if pl.state != Player.FOOT: pl.warp(from + Vector3(0, 0.05, 0), pl.yaw); pl.state = Player.FOOT
			print("  kick %-14s %-5s %5.0f kg r %.2f%s" % [K.name, K.meta.phys, float(K.meta.mass), rad, line])
	print("  kick: %d kinds" % seen.size())
## Walks the real player with real thumb input all over the city. A stop is a fault when a body that is solid only from the knee up
## could have gone on and the ground there lies within one step.
func _stroll(secs: float, part: int, parts: int, seed_: int) -> void:
	var pl: Player = main.pl; var r := RandomNumberGenerator.new(); r.seed = seed_ * 977 + 5; var g: CityGraph = Game.nav.g; var L := []
	Game.law.enabled = false; Game.crowd.enabled = false; Game.traffic.enabled = false; for q in Game.crowd.peds.duplicate(): Game.crowd.remove(q)
	for i in 170: L.append(g.walk[r.randi() % g.walk.size()])
	for i in 130: var row: Array = g.places.shops[r.randi() % g.places.shops.size()]; var yw := float(row[3]); L.append(Vector3(row[0], row[1], row[2]) + Vector3(sin(yw), 0, cos(yw)) * 1.6 + Vector3(cos(yw), 0, -sin(yw)) * -2.5)
	for q in Game.nav.all_(): L.append(q.pos)
	for i in 60: var k: Array = g.places.park[r.randi() % g.places.park.size()]; L.append(Vector3(k[0], k[1], k[2]) + Vector3(2.4, 0, 0))
	for i in 30: var k: Array = g.places.floats[i]; L.append(Vector3(k[0], k[1], k[2]))
	var M := []; for i in L.size(): if i % parts == part: M.append(L[i])
	M.sort_custom(func(a: Vector3, b: Vector3): return Vector2i(int(a.x + 1536) / 192, int(a.z + 1536) / 192) < Vector2i(int(b.x + 1536) / 192, int(b.z + 1536) / 192))
	var jb := CharacterBody3D.new(); jb.collision_layer = 0; jb.collision_mask = 1 | 2 | 8; var jc := CollisionShape3D.new(); var jk := CapsuleShape3D.new(); jk.radius = 0.26; jk.height = 1.22; jc.shape = jk; jc.position.y = 1.11; jb.add_child(jc); add_child(jb); jb.position = Vector3(0, -800, 0)
	var mp := PhysicsTestMotionParameters3D.new(); var mr := PhysicsTestMotionResult3D.new(); var faults := []; var way := 0.0; var ticks := 0; var pops := 0; var hops := 0; var walls := 0; var done := 0; var t0 := Time.get_ticks_msec(); var lost := 0; var by := {}; var start_ := r.randi() % maxi(M.size(), 1)
	for n in M.size():
		if Time.get_ticks_msec() - t0 > secs * 1000.0: break
		var o: Vector3 = M[(n * 7 + start_) % M.size()] if OS.has_environment("SPREAD") else M[n]; done += 1; held.clear(); await main.place(o + Vector3(0, 0.3, 0), r.randf() * TAU); var last := []; var ang := r.randf() * TAU; var t := 0; var leg := 0; var mag := 0.6; var fast := false; var since := 0
		for k in 20: await get_tree().physics_frame
		while t < 60 * 14:
			if leg <= 0: since = 0; leg = r.randi_range(90, 170); ang = r.randf() * TAU; mag = [0.3, 0.45, 0.7, 1.0][r.randi() % 4]; fast = r.randf() < 0.25; last.clear()
			leg -= 1; t += 1; ticks += 1; main.cam.yaw = ang; held.move = [0.0, mag]
			if fast: held.run = [1.0]
			else: held.erase("run")
			var p := pl.global_position; await get_tree().physics_frame
			if pl.state != Player.FOOT: lost += 1; break
			var q := pl.global_position; var d := q - p; way += Vector2(d.x, d.z).length(); last.append(q); if last.size() > 26: last.pop_front()
			if pl.feet.on and absf(d.y) > 0.05 and Vector2(d.x, d.z).length() * 1.4 < absf(d.y):
				pops += 1; if absf(d.y) > 0.24 and OS.has_environment("DBG"): print("    step of %.2f at %s on %s" % [d.y, q.snappedf(0.01), pl.feet.what])
			if pl.air > 0.12 and pl.air < 0.14 and pl.velocity.y < 0.0:
				hops += 1; if OS.has_environment("DBG"): print("    lost the ground at %s, before %s" % [q.snappedf(0.01), last[0].snappedf(0.01)])
			since += 1; if last.size() < 26 or since < 70: continue
			var f := Vector3(sin(ang), 0, cos(ang)); var a0: Vector3 = last[0]; var went := (q - a0).dot(f); var should := (6.0 if fast and mag > 0.5 else lerpf(1.1, 3.5, clampf((mag - 0.25) / 0.6, 0, 1))) * 26.0 / 60.0
			if went > should * 0.3: continue
			mp.from = Transform3D(Basis(), q); mp.motion = f * 0.5; mp.margin = 0.001; mp.recovery_as_collision = false; PhysicsServer3D.body_test_motion(jb.get_rid(), mp, mr); var free_ := mr.get_travel().dot(f) > 0.44; var hmax := -9.0; var who := "?"; var ok := free_
			for u in [0.2, 0.28, 0.36, 0.44]:
				var h := Game.ray(q + f * u + Vector3(0, 0.95, 0), q + f * u - Vector3(0, 0.6, 0), 11); if h.is_empty() or h.normal.y < 0.65 or h.position.y - q.y > 0.47: ok = false; continue
				if h.position.y - q.y > hmax: hmax = h.position.y - q.y; var K = Game.world.props.kind_of(h.rid) if h.collider == Game.world.props else null; who = K.name if K else ("car" if h.collider is Vehicle else "world")
			leg = 0
			if not ok: walls += 1; continue
			by[who] = int(by.get(who, 0)) + 1; faults.append("%s %.2f m high at %s dir %.2f %.2f thumb %.2f%s" % [who, hmax, q.snappedf(0.01), f.x, f.z, mag, " run" if fast else ""])
	held.clear(); print("  stroll: ", done, " places, ", int(way), " m in ", int(ticks / 60.0), " s of walking; stopped by something low ", faults.size(), " x ", by, "; by walls ", walls, "; jumps in height ", pops, "; lost the ground ", hops, "; into water etc. ", lost)
	for i in mini(faults.size(), 40): print("    ", faults[i])
