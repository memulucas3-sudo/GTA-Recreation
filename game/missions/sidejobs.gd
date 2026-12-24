class_name SideJobs extends Node
## What there is to do between missions: taxi fares, breakdowns, parcels, races, glass floats, big jumps, trouble in the street.
var st; var on := ""; var done := {taxi = 0, tow = 0, parcel = 0, event = 0, jump = 0}; var floats := {}; var best_jump := 0.0; var shown := {}; var ev := {}; var ev_t := 150.0; var tows: Array = []; var tow_day := -1
var _t := 0.0; var _ft := 0.0; var up_t := 0.0; var up_p := Vector3.ZERO; var up_y := 0.0; var _far := {}
const RACES := [
	["oldquay", "Old Quay Dash", 800, "Two kilometres of cobbles and corners", [Vector3(-448, 0, 372), Vector3(-300, 0, 330), Vector3(-275, 0, 120), Vector3(-522, 0, 75), Vector3(-640, 0, 200), Vector3(-448, 0, 372)], 0.0, ["corvane", "pipkin", "brawler", "corvane"]],
	["strand", "Strand Mile", 1200, "The beach road, out and back", [Vector3(-560, 0, 640), Vector3(-100, 0, 690), Vector3(360, 0, 640), Vector3(540, 0, 560), Vector3(330, 0, 520), Vector3(-160, 0, 560), Vector3(-560, 0, 640)], 0.25, ["vantro", "brawler", "vantro", "corvane"]],
	["crown", "Crownpoint Run", 1800, "Through the towers and back", [Vector3(88, 0, 100), Vector3(330, 0, 100), Vector3(400, 0, -200), Vector3(200, 0, -360), Vector3(-60, 0, -160), Vector3(-160, 0, 90), Vector3(88, 0, 100)], 0.5, ["vantro", "serrano", "brawler", "vantro"]],
	["ridge", "Ridge Road", 3000, "Up to the lookout, fast", [Vector3(240, 0, -520), Vector3(-80, 0, -640), Vector3(-500, 0, -900), Vector3(-100, 0, -1100), Vector3(378, 0, -1320)], 0.75, ["serrano", "vantro", "serrano", "vantro"]]]
const TROUBLE := ["Engine trouble", "Flat battery", "Boiled over", "Broken axle", "Out of road", "Gearbox gave up"]
func _init(s) -> void: st = s
func rng(a: Array) -> Variant: return a[randi() % a.size()]
func places() -> Array:
	if Game.nav.pois.is_empty(): Game.nav._pois()
	return Game.nav.pois
func door(q: Dictionary) -> Vector3: return Game.econ.door(q).pos
func town(p: Vector3) -> bool: return Nav.district(p) != ""
func count() -> int:
	var n := 0
	for k in done: n += int(done[k])
	return n
func save() -> Dictionary: return {done = done, floats = floats.keys(), jump = best_jump}
func restore(d: Dictionary) -> void:
	for k in d.get("done", {}): done[k] = int(d.done[k])
	floats.clear(); best_jump = float(d.get("jump", 0.0))
	for i in d.get("floats", []): floats[int(i)] = true
# ------------------------------------------------------------------ the job list
func board() -> Array:
	var L := []; var busy: bool = st.on_job(); var P: Player = st.P
	if tow_day != Game.sky.day or tows.is_empty(): _new_tows()
	for q in tows: L.append({n = "Breakdown: " + Vehicle.LABEL[q.kind], t = "%s, %s. %d m" % [q.what, Nav.AREA[Nav.district(q.at[0])], int(P.global_position.distance_to(q.at[0]))], r = UI.money(q.pay), ic = "hook", call = start.bind("tow", q), off = busy})
	L.append({n = "Parcel run", t = "Four drops against the clock", r = "about " + UI.money(380), ic = "parcel", call = start.bind("parcel"), off = busy})
	L.append({n = "Taxi work", t = "Get into any taxi and stop", r = "by the fare", ic = "taxi", call = func(): Game.hud.toast("Sit in a taxi and press the use button", "taxi"), off = busy})
	for R in RACES:
		var b: float = st.races.get(R[0], 0.0); var p: Vector3 = R[4][0]; L.append({n = R[1], t = R[3] + ("   Best %s" % clock_(b) if b > 0.0 else ""), r = UI.money(R[2]), ic = "wheel", call = start.bind("race", R), off = busy, done = b > 0.0})
	return L
func clock_(s: float) -> String: return "%d:%04.1f" % [int(s) / 60, fmod(s, 60.0)]
func _new_tows() -> void:
	tow_day = Game.sky.day; tows.clear(); var Q: Array = Game.traffic.P
	for i in 40:
		if tows.size() >= 3: break
		var q: Array = rng(Q); var p := Vector3(q[0], q[1], q[2]); if not town(p): continue
		var d := p.distance_to(st.G(0, -6)); if d < 250.0 or d > 1100.0: continue
		var k: Array = st.kerb(p, 2.2); if (k[0] as Vector3).distance_to(p) > 30.0: continue
		tows.append({kind = rng(["corvane", "pipkin", "highmoor", "drover", "haulette", "vantro"]), at = k, pay = int(140 + d * 0.13) / 5 * 5, what = rng(TROUBLE), col = rng(Vehicle.PAINTS)})
func start(kind: String, d = null) -> void:
	if st.on_job(): return
	_end_event(); on = kind; st.odd(kind)
	match kind:
		"tow": _tow(d)
		"parcel": _parcel()
		"race": _race(d)
		"taxi": _taxi()
## Called when a job ends early. An empty reason ends it quietly.
func stop(why: String) -> void:
	if on == "": return
	on = ""; st.odd_over()
	if why != "": Game.hud.toast(why, "cross")
func failed(why: String) -> void: on = ""; st.odd_over(); Game.hud.big("JOB LOST", why, 4.0, UI.RUST); st.any("job_fail")
func _won(kind: String, name_: String, pay: float, note := "") -> void:
	on = ""; done[kind] = int(done.get(kind, 0)) + 1; st.odd_over(); Game.econ.earn(pay, name_, "job"); Game.hud.big(name_.to_upper(), "+" + UI.money(pay) + ("   " + note if note else ""), 4.0, UI.BRASS); st.any("job_done")
	if Game.audio: Game.audio.ui("win")
# ------------------------------------------------------------------ breakdowns
func _tow(q: Dictionary) -> void:
	var P: Player = st.P; var T: Vehicle = P.car if P.car and P.state == Player.CAR and P.car.kind == "tow" else null; st.any("job_tow"); tows.erase(q)
	if T == null:
		for v in Vehicle.live: if v.kind == "tow" and not v.dead and v.driver == null and v.brain == null and v.global_position.distance_to(P.global_position) < 80.0: T = v; break
	if T == null:
		var near := P.global_position.distance_to(st.YARD) < 260.0; var at: Array = [st.YARD, 0.0] if near else st.kerb(P.global_position + Vector3(sin(P.yaw), 0, cos(P.yaw)) * 14.0, 2.2); T = st.car("towline", at[0], at[1], Color("#2f6b62"))
	st.keep_alive(T, "The tow truck is a write-off."); await st.board(T, "Get into the tow truck")
	var k: Array = q.at; var f := Vector3(sin(k[1]), 0, cos(k[1])); st.goal("Drive to the breakdown"); st.mark(k[0], "hook", Vehicle.LABEL[q.kind]); await st.until(func(): return st._near_to(k[0], 110.0))
	var v: Vehicle = st.car(q.kind, k[0], k[1], Color(q.col)); v.locked = true; v.hp = v.hp0 * 0.42; st.keep_alive(v, "The customer's car is wrecked."); var o: Ped = Game.crowd.spawn(Looks.random(randi(), Nav.district(k[0])), st.ground(k[0] + f.cross(Vector3.UP) * 2.4 - f * 1.0), Ped.SCENE); o.keep = true; o.talkable = false; o.rig.play("phone"); st.folk.append(o)
	await st.until(func(): return st._near_to(k[0] + f * 14.0, 26.0)); st.look_at_(o, P.global_position); o.rig.play("wave", 0.3); o.tell(Lines.pick("thanks", o.look)); await st.fetch(T, v, "Back up to the " + Vehicle.LABEL[q.kind])
	o.keep = false; o.talkable = true; o.state = Ped.STAND; o.act_t = 3.0; st.goal("Tow it to the garage"); var dv := {n = 0.0}; var cr := func(_v, x, _a, _o): dv.n += maxf(x - 2.0, 0.0)
	v.crashed.connect(cr); await st.reach(st.G(-1.1, -8.0), 9.0, {car = T, stop = true, icon = "wrench", label = "Garage"}); v.crashed.disconnect(cr); st.unhook(); var cut := clampf(dv.n * 0.03, 0.0, 0.5); _won("tow", "Breakdown", float(int(q.pay * (1.0 - cut))), "minus the dents" if cut > 0.08 else "not a scratch")
# ------------------------------------------------------------------ parcels
func _parcel() -> void:
	var P: Player = st.P; var L := []; var at := P.global_position; var pool: Array = places().filter(func(q): return q.kind in ["food", "biz", "home", "clothes", "clinic", "pawn", "weapons", "bank"] and town(Vector3(q.x, 0, q.z)) and Vector2(q.x - at.x, q.z - at.z).length() < 900.0); pool.shuffle()
	for q in pool:
		var p := door(q); if L.any(func(x): return x[0].distance_to(p) < 160.0) or p.distance_to(at) < 120.0: continue
		L.append([p, q.name]); if L.size() == 4: break
	if L.size() < 3: on = ""; st.odd_over(); return
	st.any("job_parcel"); var sum := 0.0; var n := L.size(); var i := 0
	while L.size():
		L.sort_custom(func(a, b): return a[0].distance_to(P.global_position) < b[0].distance_to(P.global_position)); var q: Array = L.pop_front(); i += 1; var len_: float = Nav.cumulate(Game.nav.route(P.global_position, q[0]))[-1]; st.timer("PARCEL %d OF %d" % [i, n], len_ / 9.5 + 26.0, "Too late. They sent it back."); st.goal("Deliver to " + q[1]); await st.reach(q[0], 5.5, {icon = "parcel", label = q[1], stop = true}); st.no_timer()
		Game.arms.pickup("parcel", q[0] + Vector3(0.5, 0, 0.3), null, 25.0, func(_d): return false); sum += 95.0; Game.hud.toast("Delivered   +" + UI.money(95), "parcel")
		if Game.audio: Game.audio.ui("pickup")
	_won("parcel", "Parcel run", sum)
# ------------------------------------------------------------------ races
func _race(R: Array) -> void:
	var P: Player = st.P; var k: Array = st.kerb(R[4][0]); st.goal("Bring a car to the start"); await st.reach(k[0], 12.0, {any = true, stop = true, icon = "wheel", label = R[1]}); var v := P.car
	if v.half().y > 3.6: Game.hud.toast("Not in that. Bring something smaller.", "cross"); stop(""); return
	st.any("race_ready"); st.keep_alive(v, "That car isn't going anywhere."); var pl: int = await st.race(R[4], 4, {skill = R[5], kinds = R[6]}); var t: float = st.job.get("race_t", 0.0)
	if pl == 99: failed("You left the race."); return
	var pay: float = R[2] * [0, 1.0, 0.4, 0.2, 0.0, 0.0][clampi(pl, 1, 5)]; var old: float = st.races.get(R[0], 0.0); var rec := pl == 1 and (old == 0.0 or t < old)
	if pl == 1 and (old == 0.0 or t < old): st.races[R[0]] = t
	on = ""; st.odd_over(); if pay > 0.0: Game.econ.earn(pay, R[1], "job")
	Game.hud.screens.show_("result", {title = R[1], sub = ["", "Winner", "Second", "Third", "Fourth", "Last"][clampi(pl, 1, 5)], ic = "wheel", lines = [["Time", clock_(t), UI.SALT], ["Best", clock_(st.races.get(R[0], t)) + ("  new" if rec else ""), UI.TIDE], ["Prize", UI.money(pay), UI.BRASS]], retry = start.bind("race", R)})
# ------------------------------------------------------------------ taxi
func _taxi() -> void:
	var P: Player = st.P; var v := P.car; var sum := 0.0; var n := 0; st.any("job_taxi"); st.keep_alive(v, "The cab is wrecked."); v.lights = true; var away := {t = 0.0}
	st.run.fails.append(func() -> String:
		away.t = away.t + 0.1 if P.car != v else 0.0; return "You walked away from the cab." if away.t > 14.0 else "")
	Game.act.spot("taxi_off", Vector3.ZERO, 1e6, "Stop taking fares", "taxi", func(): _taxi_end(v, sum, n), {car = true, foot = false, when = func(): return P.car == v})
	while true:
		st.goal("Find a fare"); var w := Vector3.INF
		while w == Vector3.INF: w = _kerb_side(P.global_position, 90.0, 330.0); await st.wait(0.4)
		var k: Array = st.kerb(w, 1.4); st.mark(k[0], "taxi", "Fare"); var lk := Looks.random(randi(), Nav.district(w)); await st.until(func(): return st._near_to(k[0], 120.0)); var o: Ped = Game.crowd.spawn(lk, w, Ped.SCENE); o.keep = true; o.talkable = false; o.rig.play("wave"); st.folk.append(o); st.look_at_(o, k[0])
		await st.reach(k[0], 9.0, {car = v, stop = true, icon = "taxi", label = "Fare"}); if o.dead(): continue
		o.state = Ped.STAND; var seat := 3 if v.door_spot(3).distance_to(o.global_position) < v.door_spot(2).distance_to(o.global_position) else 2; o.go(v.door_spot(seat), true); var t := 0.0; st.goal("Wait for your fare")
		while t < 6.0 and o.global_position.distance_to(v.door_spot(seat)) > 1.0: t += float(await st.step_())
		if o.dead() or o.state in [Ped.FLEE, Ped.COWER, Ped.DOWN]: continue
		Game.crowd.ride(o, v, seat); await st.wait(0.9); var q := _dest(P.global_position); var to: Array = st.kerb(door(q)); var len_: float = maxf(Nav.cumulate(Game.nav.route(P.global_position, to[0]))[-1], 150.0); o.tell(Lines.pick("taxi_in", o.look)); st.goal("Take them to " + q.name); var fare := 14.0 + len_ * 0.052; var T := len_ / 11.0 + 14.0; var m := {mood = 1.0, t0 = st.run.t, said = 0.0}
		var cr := func(_a, x, _b, _c):
			if x < 2.0: return
			m.mood = maxf(m.mood - x * 0.03, 0.0); if st.run.t - m.said > 5.0: m.said = st.run.t; o.tell(Lines.pick("taxi_hit", o.look))
		v.crashed.connect(cr); st.run.fails.append(_ride_gauge.bind(m, T, o, v)); await st.reach(to[0], 9.0, {car = v, stop = true, icon = "flag", label = q.name}); v.crashed.disconnect(cr); st.run.fails.pop_back(); Game.hud.ungauge("mood"); var tip: float = fare * 0.6 * m.mood; Game.econ.earn(fare + tip, "Taxi fare", "job"); sum += fare + tip; n += 1; done.taxi += 1
		Game.hud.toast("Fare %s   Tip %s" % [UI.money(fare), UI.money(tip)], "taxi"); o.tell(Lines.pick("taxi_ok" if m.mood > 0.4 else "taxi_bad", o.look)); Game.crowd.unride(o, Ped.STAND); o.keep = false; o.talkable = true; st.folk.erase(o); var i: int = Game.nav.near_walk(o.global_position); if i >= 0: o.start_walk(i)
		await st.wait(1.5)
func _ride_gauge(m: Dictionary, T: float, o: Ped, v: Vehicle) -> String:
	var over: float = st.run.t - m.t0 - T; if over > 0.0: m.mood = maxf(m.mood - 0.0025, 0.0)
	if v.speed > 27.0 and st.run.t - m.said > 9.0: m.said = st.run.t; o.tell(Lines.pick("taxi_fast", o.look))
	Game.hud.gauge("mood", "TIP", "%d%%" % int(m.mood * 100), m.mood, UI.TIDE if m.mood > 0.5 else UI.RUST); return "Your fare is hurt." if o.dead() else ""
func _taxi_end(v: Vehicle, sum: float, n: int) -> void:
	for i in v.riders.keys(): var o: Ped = v.riders[i]; Game.crowd.unride(o, Ped.STAND); o.keep = false
	Game.hud.ungauge("mood"); on = ""; st.odd_over(); st.any("taxi_quit"); Game.hud.big("OFF DUTY", "%d fares   %s" % [n, UI.money(sum)], 3.5, UI.TIDE)
func _kerb_side(p: Vector3, a: float, b: float) -> Vector3:
	var L: Array = Game.nav.walks_in(p, a, b); if L.is_empty(): return Vector3.INF
	for i in 12:
		var q: Vector3 = Game.nav.g.walk[rng(L)]; var k: Array = st.kerb(q); if town(q) and Vector2(k[0].x - q.x, k[0].z - q.z).length() < 13.0: return q
	return Vector3.INF
func _dest(p: Vector3) -> Dictionary:
	var L: Array = places().filter(func(q): var d := Vector2(q.x - p.x, q.z - p.z).length(); return d > 350.0 and d < 1300.0 and town(Vector3(q.x, 0, q.z)) and q.kind in ["food", "biz", "home", "clothes", "clinic", "bank", "hospital", "plaza", "police", "radio", "pawn"])
	return rng(L) if L.size() else places()[0]
# ------------------------------------------------------------------ all the time: offers, floats, jumps, street trouble
func _physics_process(dt: float) -> void:
	var P: Player = Game.player; if P == null or st.menu or Game.hud == null: return
	_jump(P, dt); _t -= dt; _ft -= dt; if _ft <= 0.0: _ft = 0.6; _floats(P)
	if _t > 0.0: return
	_t = 0.25; var taxi: bool = P.state == Player.CAR and P.car.kind == "taxi" and on == "" and not st.on_job() and Game.law.level == 0
	if taxi: Game.act.spot("taxi_on", P.global_position, 60.0, "Take fares", "taxi", start.bind("taxi"), {car = true, foot = false})
	elif Game.act.spots.has("taxi_on"): Game.act.drop("taxi_on")
	if on != "taxi" and Game.act.spots.has("taxi_off"): Game.act.drop("taxi_off")
	_events(P)
func _floats(P: Player) -> void:
	var F: Array = Game.nav.g.places.get("floats", [])
	for i in F.size():
		if floats.has(i): continue
		var p := Vector3(F[i][0], F[i][1], F[i][2]); var d := P.global_position.distance_to(p)
		if d < 110.0 and not shown.has(i) and Game.world.has_ground(p): shown[i] = Game.arms.pickup("glassfloat", p + Vector3(0, 0.2, 0), null, 2000.0, _got_float.bind(i), true, Color(0.4, 0.95, 0.85))
		elif d > 150.0 and shown.has(i): Game.arms.remove_pick(shown[i]); shown.erase(i)
func _got_float(_d, i: int) -> bool:
	if floats.has(i): return false
	floats[i] = true; Game.arms.remove_pick.call_deferred(shown.get(i, {})); shown.erase(i); var n := floats.size(); Game.econ.floats = n; Game.econ.earn(75.0, "Glass float", "other"); Game.hud.big("GLASS FLOAT", "%d of 30" % n, 3.0, UI.TIDE)
	if Game.audio: Game.audio.ui("pickup")
	if n == 1: st.any("float_1")
	elif n == 30: st.talk("float_all"); Game.econ.earn(10000.0, "All thirty floats", "other")
	elif n % 5 == 0: st.any("float_n")
	return true
func _jump(P: Player, dt: float) -> void:
	var v := P.car; if v == null or P.state != Player.CAR or v.mode != Vehicle.PHYS or v.dead: up_t = 0.0; return
	if v.on_ground == 0 and v.linear_velocity.length() > 9.0:
		if up_t == 0.0: up_p = v.global_position; up_y = v.global_position.y
		up_t += dt; up_y = maxf(up_y, v.global_position.y); return
	if up_t > 1.0:
		var l := Vector2(v.global_position.x - up_p.x, v.global_position.z - up_p.z).length()
		if l > 20.0:
			var pay := roundf(l * 2.5); done.jump += 1; Game.econ.earn(pay, "Big jump", "other"); Game.hud.big("%d METRES" % int(l), ("New record   +" if l > best_jump else "+") + UI.money(pay), 2.6, UI.TIDE); best_jump = maxf(best_jump, l)
	up_t = 0.0
func _events(P: Player) -> void:
	if ev.size(): _event_step(P); return
	if st.on_job() or st.in_scene or on != "" or Game.law.level > 0 or P.state not in [Player.FOOT, Player.CAR] or not town(P.global_position) or not Game.law.enabled: return
	ev_t -= 0.25; if ev_t > 0.0: return
	ev_t = 12.0; var p := _kerb_side(P.global_position, 45.0, 85.0); if p == Vector3.INF or Game.crowd._seen(p): return
	ev_t = randf_range(200.0, 330.0); var k: String = rng(["shake", "thief", "broken", "shake", "broken"]); begin_event(k, p)
func begin_event(k: String, p: Vector3) -> void:
	var D := Nav.district(p); ev = {k = k, p = p, t = 0.0, folk = [], st = 0}
	var add := func(l: Dictionary, q: Vector3, clip: String) -> Ped: var o: Ped = Game.crowd.spawn(l, st.ground(q), Ped.SCENE); o.keep = true; o.talkable = false; o.rig.play(clip); ev.folk.append(o); return o
	match k:
		"shake":
			var o: Ped = add.call(Looks.random(randi(), D), p, "scared"); var a: Ped = add.call(Looks.tallyman(randi() % 9999), p + Vector3(1.1, 0, 0.5), "point"); var b: Ped = add.call(Looks.tallyman(randi() % 9999), p + Vector3(0.4, 0, -1.1), "talk_b")
			for x in [a, b]: x.team = "tally"; st.look_at_(x, p); x.hp0 = 62.0; x.hp = 62.0; x.skill = 0.6
			st.look_at_(o, a.global_position); if Game.audio: a.tell([st.fill(st.script_.shake[0][1]), "shake_0"], 3.0)
		"thief":
			var o: Ped = add.call(Looks.random(randi(), D), p, "point"); var a: Ped = add.call(Looks.random(randi(), "northside", 1), p + Vector3(2.0, 0, 0.6), "run"); a.hp0 = 40.0; a.hp = 40.0; a.floor_hp = 8.0; o.tell(Lines.pick("help", o.look)); _thief_run(a)
		"broken":
			var e: Array = st.kerb(p, 2.3); var v: Vehicle = Game.traffic.take(rng(["corvane", "pipkin", "highmoor"]), Transform3D(Basis(Vector3.UP, e[1]), st.ground(e[0], 3.0) + Vector3(0, 0.08, 0)), Vehicle.PHYS, Color(rng(Vehicle.PAINTS))); v.owner_tag = "story"; v.park(); v.hp = v.hp0 * 0.45; v.locked = true; v.blink = 3; v.set_door(5, 1.0); ev.car = v; var n := v.global_transform * Vector3(0, 0, v.mid_z() + v.half().y + 0.6); var o: Ped = add.call(Looks.random(randi(), D), n, "fix"); st.look_at_(o, v.global_position); ev.n = n
	Game.hud.blip("event", p, {"shake": "enemy", "thief": "enemy", "broken": "wrench"}[k], UI.TIDE, false, "", false)
func _thief_run(a: Ped) -> void:
	var i := -1; var bs := -1e9; var me: Vector3 = Game.player.global_position
	for n in Game.nav.walks_in(a.global_position, 22.0, 60.0): var q: Vector3 = Game.nav.g.walk[n]; var s := q.distance_to(me) + randf() * 25.0; if s > bs: bs = s; i = n
	if i >= 0: a.go(Game.nav.g.walk[i], true, func(): if is_instance_valid(a) and ev.size() and not a.busy(): _thief_run(a))
func _event_step(P: Player) -> void:
	ev.t += 0.25; var o: Ped = ev.folk[0]; var near: float = P.global_position.distance_to(o.global_position)
	match ev.k:
		"shake":
			var L: Array = [ev.folk[1], ev.folk[2]]
			if ev.st == 0 and (near < 5.0 or L.any(func(x): return x.hp < x.hp0 or x.foe != null)):
				ev.st = 1
				for x in L: if not x.dead(): x.state = Ped.CHASE; x.foe = P; x.set_meta("foe", 1); x.say("angry", true)
				o.state = Ped.STAND; o.act_t = 60.0
			if ev.st == 1 and L.all(func(x): return st.is_out(x)): _event_paid(o, 140.0, "Helped a neighbour"); return
		"thief":
			var a: Ped = ev.folk[1]
			if a.dead() or a.state == Ped.DOWN or a.hp < a.hp0 * 0.5: a.floor_hp = 0.0; a.keep = false; _event_paid(o, 110.0, "Caught a thief"); return
			if a.state == Ped.STAND: _thief_run(a)
			Game.hud.blip("event", a, "enemy", UI.RUST, true)
		"broken":
			if ev.st == 0: Game.act.spot("event", ev.n, 2.6, "Fix the engine", "wrench", _fix, {prio = 1.0})
	if o.dead() or near > 170.0 or ev.t > 130.0 or st.on_job() or on != "": _end_event()
func _fix() -> void:
	if ev.is_empty(): return
	var P: Player = Game.player; var e := ev; ev.st = 1; Game.act.drop("event"); var o: Ped = ev.folk[0]; P.state = Player.SCENE; P.velocity = Vector3.ZERO; st.look_at_(P, ev.car.global_position); P.rig.play("fix", 0.2); if Game.audio: Game.audio.at("clang", ev.n)
	await get_tree().create_timer(3.4).timeout
	if P.state == Player.SCENE and not st.in_scene: P.state = Player.FOOT; P.rig.play("idle", 0.2)
	if ev != e: return
	var v: Vehicle = ev.car; v.fix(); v.blink = 0; v.locked = false; v.set_door(5, 0.0); _event_paid(o, 80.0, "Roadside repair")
func _event_paid(o: Ped, n: float, why: String) -> void:
	done.event += 1; Game.econ.earn(n, why, "other"); o.state = Ped.STAND; o.tell(Lines.pick("thanks", o.look)); o.rig.play("give", 0.2); Game.hud.toast(why + "   +" + UI.money(n), "heart"); _end_event()
func _end_event() -> void:
	if ev.is_empty(): return
	Game.hud.unblip("event"); Game.act.drop("event")
	for x: Ped in ev.folk:
		if not is_instance_valid(x) or not Game.crowd.peds.has(x): continue
		x.keep = false; x.talkable = true
		if x.state == Ped.SCENE: x.state = Ped.STAND
	if ev.has("car") and is_instance_valid(ev.car): ev.car.owner_tag = ""; Game.traffic.parked[-ev.car.get_instance_id()] = ev.car
	ev = {}
