class_name Story extends StoryKit
## Nine missions, the calls that lead to them, and the way from the title screen into the game.
const LIST := [
	["m1", "Dry Land", 120, "The garage needs you. Start with lunch."],
	["m2", "Hook and Chain", 180, "Tully has a job for the tow truck."],
	["m3", "Low Tide", 400, "A stranger is waiting at the end of Strand Pier."],
	["m4", "Paper Boats", 900, "Magnus Pell invites you aboard his ship."],
	["m5", "Redline Sermon", 1500, "Win the Tallymen's own race."],
	["m6", "Static", 1200, "Keep Radio Undertow on the air."],
	["m7", "Cold Storage", 2500, "The ledger is at the top of the Orrery Street site."],
	["m8", "Burn the Books", 3500, "The garage is on fire."],
	["m9", "Breakwater", 10000, "The Calder Rose sails at dawn."]]
var stage := 0; var ending := ""; var call_t := 25.0; var ready_id := ""; var told := {}; var races := {}; var jobs_done := {}; var side: SideJobs; var hub_t := 0.0; var menu := false; var shots_t := 0.0; var after_death := {}; var met := {}; var intro_on := false; var last_fail := ""; var watched: Racer
func G(x: float, y: float) -> Vector3: return Vector3(-596.3 + x, 7.53, 48.8 - y)      # inside the garage: x to the right, y into the room
const YARD := Vector3(-603.4, 7.5, 57.0)
func _ready() -> void:
	super(); side = SideJobs.new(self); add_child(side); _boot.call_deferred()
func _boot() -> void:
	await get_tree().physics_frame
	if Store.boot == "" and stage == 0 and not Game.main.get_meta("test", false): title()
	else: Store.boot = ""
# ------------------------------------------------------------------ title screen and a new game
const FLY := [[Vector3(330, 118, -330), Vector3(250, 104, -270), Vector3(120, 60, 60)], [Vector3(-1010, 24, 235), Vector3(-1030, 16, 200), Vector3(-1072, 14, 120)], [Vector3(-606, 9.4, 85.7), Vector3(-585, 9.7, 85.2), Vector3(-596, 10.7, 48)]]
## What the title screen shows: a place, the way its people face (0 = south, 90 = east), hour, weather, who stands there [name, to the left, ahead, turned by, clip],
## and the camera: from, to, looking at first, looking at last (left, up, ahead of the place), opening angle. The menu covers the left third of the picture.
const SHOW := [
	{p = Vector3(-597.0, 7.5, 55.5), h = 0.0, hour = 19.7, sky = "fair", fov = 38.0, cast = [["jude", 0.0, 0.0, 4.0, "idle"], ["wren", 1.10, -0.45, -20.0, "hear_b"]], cam = [Vector3(-1.6, 1.52, 7.0), Vector3(-0.3, 1.42, 5.4), Vector3(-1.9, 1.85, 0.0), Vector3(-1.5, 1.62, 0.0)]},
	{p = Vector3(-470.0, 4.0, 262.0), h = 270.0, hour = 20.7, sky = "rain", fov = 50.0, cast = [["jude", 0.0, 0.0, 0.0, "idle"]], car = ["taxi", 0.35, 6.6, 180.0], cam = [Vector3(0.15, 1.62, -4.9), Vector3(0.05, 1.50, -3.9), Vector3(1.05, 1.62, 0.4), Vector3(0.88, 1.56, 0.4)], key = 0.18},
	{p = Vector3(3283.0, 43.0, -1990.0), h = 20.0, hour = 21.4, sky = "clear", fov = 44.0, cast = [["wren", 0.0, 0.0, 14.0, "idle"]], cam = [Vector3(2.0, 1.25, 4.4), Vector3(1.3, 1.35, 3.3), Vector3(-1.5, 2.25, 0.0), Vector3(-1.2, 1.95, 0.0)]},
	{p = Vector3(512.0, 37.0, -2872.0), h = 45.0, hour = 8.7, sky = "fair", fov = 42.0, cast = [["jude", 0.0, 0.0, 16.0, "idle"], ["wren", 1.05, 0.25, -30.0, "hear"]], cam = [Vector3(1.4, 1.45, 5.4), Vector3(0.7, 1.42, 4.2), Vector3(-1.5, 2.10, 0.0), Vector3(-1.2, 1.85, 0.0)]}]
var show_from := 0; var shown := 0
## Loads the surroundings of a place bit by bit while the curtain is down, so that the menu never stalls
func _travel(p: Vector3) -> void:
	var w: CityWorld = Game.world; var t := 0.0; P.warp(Vector3(p.x, w.height(p.x, p.z) + 0.1, p.z), 0.0); P.state = Player.SCENE
	while t < 8.0 and menu and (t < 0.6 or w.wish.size() + w.pending.size() > 0 or not w.has_ground(p)): await get_tree().process_frame; t += get_process_delta_time()
func title() -> void:
	menu = true; P.state = Player.SCENE; P.visible = false; P.input.locked = true; Game.law.enabled = false; H.fade(1.0, 0.0); H.screens.show_("title"); Game.cam.cine = true; var i := show_from
	if Game.audio and Game.audio.has_method("theme"): Game.audio.theme(true)
	while menu:
		var f: Dictionary = SHOW[i % SHOW.size()]; i += 1; var c: Array = f.cam; var a := deg_to_rad(float(f.h)); var b := Basis(Vector3(cos(a), 0, -sin(a)), Vector3.UP, Vector3(sin(a), 0, cos(a))); var back: Vector3 = c[0] - c[2]
		_strike(); Game.sky.hour = f.hour; Game.sky._sky_t = 0.0; Game.weather.held = true; Game.weather.turn(f.sky, 1e9, true); var there: Vector3 = (f.p as Vector3) + b * (c[0] + Vector3(back.x, 0, back.z).normalized() * 3.0); await _travel(there); if not menu: return
		await Game.main.place(there, 0.0); P.state = Player.SCENE; if not menu: return
		var o := ground(f.p, 3.0); var t := 0.0
		for q: Array in f.cast:                                                    # clothes and faces are sewn beside the game; the curtain stays down until they fit
			while not PeopleLib.ready_(look_of(q[0]).parts, true) and t < 6.0: await get_tree().process_frame; t += get_process_delta_time()
			if not menu: return
			var m := put(q[0], o + b * Vector3(q[1], 0.0, q[2]), a + deg_to_rad(float(q[3])), q[4]); _clear_around(m.global_position)
		if f.has("car"): var w := car(f.car[0], o + b * Vector3(f.car[1], 0.0, f.car[2]), a + deg_to_rad(float(f.car[3])), null); w.lights = true; w.engine = true; w.freeze = true; prop_car = w
		t = 0.0
		while t < 1.2 and menu: Game.cam.fov = f.fov; Game.cam.look_at_from_position(o + b * c[0], o + b * c[2]); await get_tree().process_frame; t += get_process_delta_time()
		if not menu: return
		H.fade(0.0, 1.4); shown += 1; t = 0.0; var dark := false
		Game.main._measured()
		while t < 13.0 and menu:
			var k := t / 13.0; Game.cam.fov = f.fov; Game.cam.look_at_from_position(o + b * (c[0] as Vector3).lerp(c[1], k), o + b * (c[2] as Vector3).lerp(c[3], k)); lamp(o + Vector3(0, 1.6, 0), Game.cam.global_position, f.get("key", 0.55), f.get("side", 1.0)); await get_tree().process_frame; t += get_process_delta_time()
			if t > 11.9 and not dark: dark = true; H.fade(1.0, 1.0)
## Takes the people and the car of a title scene off again
var prop_car: Vehicle
func _strike() -> void:
	for n in ["jude", "wren"]: gone(n)
	if prop_car and is_instance_valid(prop_car): cars.erase(prop_car); prop_car.freeze = false; prop_car.lights = false; prop_car.owner_tag = ""; Game.traffic.give(prop_car)
	prop_car = null
func leave_title() -> void:
	menu = false; _strike()
	Game.weather.held = false; P.visible = true; Game.law.enabled = true; H.screens.close(); if Game.audio and Game.audio.has_method("theme"): Game.audio.theme(false)
func new_game(who_: String) -> void:
	leave_title(); P.who = who_; P.dress(H.screens.shops.current_look()); Game.sky.hour = 17.4; Game.sky.day = 1; Game.weather.held = false; Game.weather.turn("fair", 460.0, true); intro_on = true; H.fade(1.0, 0.2); H.letterbox(true); P.state = Player.SCENE; P.input.locked = true; Game.cam.cine = true; in_scene = true; skip_all = false; cut = {}
	var L: Array = script_["intro"]; var V := FLY
	for i in 3:
		if skip_all: break
		await Game.main.place(V[i][0], 0.0); P.state = Player.SCENE; P.visible = false; H.fade(0.0, 0.8); var q := line("intro", i); var T := utter(q); var t := 0.0; skip = false; if i == 1: H.big("SALTLINE", "Port Maren", 4.0)
		while t < T + 0.6 and not skip and not skip_all: var dt := float(await idle.tick); t += dt; var k := clampf(t / (T + 0.6), 0, 1); Game.cam.fov = 50.0; Game.cam.look_at_from_position((V[i][0] as Vector3).lerp(V[i][1], k), V[i][2])
		H.fade(1.0, 0.35); await wait(0.4)
	H.said = {}; if Game.audio and Game.audio.has_method("hush"): Game.audio.hush()
	P.visible = true; in_scene = false; intro_on = false; H.letterbox(false); P.input.locked = false; P.state = Player.FOOT; Game.cam.cine = false; await Game.main.place(G(-1.0, 1.0), PI); begin("m1")
# ------------------------------------------------------------------ starting, winning, losing
func info(id: String) -> Array:
	for m in LIST: if m[0] == id: return m
	return []
func begin(id: String, cp := 0) -> void:
	if run and job.get("odd", false): side.stop("")
	if run: return
	side._end_event(); _offer(""); run = Run.new(); add_child(run); job = {id = id, cp = cp, from = cp, t0 = Game.time}; Game.law.clear(true); call(id)
## True when this part of the mission has to be played; remembers how far you have come
func part(n: int, p := Vector3.INF, yaw := 0.0) -> bool:
	if n < int(job.from): return false
	job.cp = n
	if n == int(job.from) and n > 0 and p != Vector3.INF: job.place = [p, yaw]
	return true
func resume() -> void:
	if not job.has("place"): return
	var a: Array = job.place; job.erase("place"); var r := run; H.fade(1.0, 0.2); await wait(0.3); if P.seated(): P.leave_car(true)
	await Game.main.place(a[0], a[1]); if not is_instance_valid(r): await never
	H.fade(0.0, 0.5)
func win(extra := 0, lines := []) -> void:
	var m := info(job.id); var id: String = job.id; var r := run; run = null; r.queue_free(); var sum: int = int(m[2]) + extra; Game.econ.earn(sum, m[1], "job"); clean(); job = {}; stage = maxi(stage, LIST.find(m) + 1); call_t = randf_range(38.0, 75.0); H.big(m[1].to_upper(), "Job done   +" + UI.money(sum), 5.0, UI.BRASS); if Game.audio: Game.audio.ui("win")
	for s in lines: H.toast(s, "check")
	if id == "m9": call_t = 1e9
	met.hub = false; _hub()
	if Game.audio: Game.audio.after(stage - 1 if id != "m9" else (8 if ending == "a" else 9))
	Store.save(0); H.toast("Autosaved", "save")
## Odd jobs run on the same clock as missions
func odd(kind: String) -> void: run = Run.new(); add_child(run); job = {id = kind, odd = true, cp = 0, from = 0}; H.unblip("next")
func odd_over() -> void:
	if run == null: return
	var r := run; run = null; r.queue_free(); clean(); job = {}
	if ready_id: _offer(ready_id)
func _failed(why: String) -> void:
	if run == null: return
	if job.get("odd", false): side.failed(why); return
	last_fail = why; var id: String = job.id; var cp: int = job.cp; var r := run; run = null; r.queue_free(); clean(); job = {}
	if Game.audio: Game.audio.ui("no")
	after_death = {title = info(id)[1], sub = "Job failed", ic = "cross", lines = [], text = why, retry = begin.bind(id, cp)}; call_t = 20.0
	if P.state != Player.DEADS and not Game.law.busy: _show_fail()
func _show_fail() -> void: if after_death.size(): var d := after_death; after_death = {}; H.screens.show_("result", d)
func player_out(t: String) -> void:
	if run: _failed("You were taken in by the police." if t == "DETAINED" else "You were knocked out.")
func can_quit() -> bool: return run != null
func quit_job() -> void:
	if run == null: return
	if job.get("odd", false): side.stop("Job abandoned"); return
	var id: String = job.id; var r := run; run = null; r.queue_free(); clean(); job = {}; call_t = 6.0; H.toast(info(id)[1] + " abandoned", "cross")
func on_job() -> bool: return run != null
# ------------------------------------------------------------------ what comes next
func start_of(id: String) -> Vector3:
	match id:
		"m1", "m9": return G(-1.1, -5.0)
		"m2": return G(4.2, -5.2)
		"m3": return Vector3(-136, 3.75, 905)
		"m4": return Vector3(-1056.5, 3.4, 184)
		"m5": return Game.nav.poi("biz", Vector3(-606, 0, -209)).pos
		"m6": return Game.nav.poi("radio", Vector3(-448, 0, 353)).pos
		"m7": return Vector3(378, Game.world.height(378, -1331), -1331)
	return Vector3.INF
func next_id() -> String: return LIST[stage][0] if stage < LIST.size() else ""
func _offer(id: String) -> void:
	ready_id = id; H.unblip("next"); if id == "": return
	var p := start_of(id); if p == Vector3.INF: return
	var g := {"m1": "abena", "m2": "tully", "m3": "nadia", "m4": "pell", "m5": "tully", "m6": "nadia", "m7": "haran", "m9": "sib"}; H.blip("next", p, "flag", UI.BRASS, true, info(id)[1], true); met.giver = g.get(id, "")
func _call_next() -> void:
	var id := next_id(); if id == "" or menu or intro_on: return
	if id == "m8":
		if P.state in [Player.FOOT, Player.CAR] and Game.law.level == 0: begin("m8")
		else: call_t = 5.0
		return
	var k: String = "call_" + id if id != "m4" else "m4_call"
	if script_.has(k) and not told.has(id):
		told[id] = true; H.toast("Incoming call", "phone")
		if Game.audio: Game.audio.ui("ring")
		await wait(1.6); talk(k)
	_offer(id)
func _process(_dt: float) -> void: if after_death.size() and not Game.law.busy and P.state == Player.FOOT and not H.screens.open_: _show_fail()
func _physics_process(dt: float) -> void:
	super(dt); if menu or P == null: return
	if run == null and side.on == "" and not in_scene:
		if ready_id == "" and stage < LIST.size():
			call_t -= dt; if call_t <= 0.0: call_t = 1e9; _call_next()
		elif ready_id != "" and P.state in [Player.FOOT, Player.CAR] and P.vel().length() < 5.0 and Game.law.level == 0:
			var q := start_of(ready_id); if P.global_position.distance_to(q) < (3.2 if P.state == Player.FOOT else 6.0): begin(ready_id)
	hub_t -= dt; if hub_t <= 0.0: hub_t = 0.7; _hub()
# ------------------------------------------------------------------ people standing around between missions
const HUB := {"sib": [Vector3(6.6, 2.2, 0), PI, "idle_f", 1], "abena": [Vector3(-0.4, 10.6, 0), PI, "fix", 1], "tully": [Vector3(3.4, -3.6, 0), 0.6, "phone", 1]}
func _hub() -> void:
	var near := P.global_position.distance_to(G(0, 4)) < 70.0 and run == null and not in_scene and stage >= 1
	if near and not met.get("hub", false):
		met.hub = true
		for n in HUB: if not _sore(n): var h: Array = HUB[n]; var o := put(n, G(h[0].x, h[0].y), h[1], h[2]); _chatty(o, n)
	elif met.get("hub", false) and (not near and P.global_position.distance_to(G(0, 4)) > 85.0 or run != null): met.hub = false; if run == null: for n in HUB: gone(n)
	var s := next_id(); var q := start_of("m6"); var rn: bool = stage >= 3 and s != "m6" and run == null and P.global_position.distance_to(q) < 60.0 and (met.get("nadia", false) or not _sore("nadia"))
	if rn and not met.get("nadia", false): met.nadia = true; var r: Dictionary = Game.nav.poi("radio", Vector3(-448, 0, 353)); _chatty(put("nadia", r.pos + Vector3(2.4, 0, -0.9), r.yaw + 0.5, "phone"), "nadia")
	elif met.get("nadia", false) and not rn: met.nadia = false; if run == null: gone("nadia")
## Friends can be hurt but not killed between jobs: they say what they think of it and walk off for the day
func _sore(n: String) -> bool: return Past.now() < float(met.get("sore_" + n, -1.0))
func _upset(o: Ped, n: String) -> void:
	if run or _sore(n) or people.get(n) != o: return
	var twice: bool = met.get("hit_" + n, 0) > 0; met["hit_" + n] = int(met.get("hit_" + n, 0)) + 1; if o.has_meta("talk"): o.remove_meta("talk")
	if n == "sib": o.tell(Lines.hero("hurt", sib())); get_tree().create_timer(6.0).timeout.connect(func(): if is_instance_valid(o) and people.get(n) == o and run == null and not o.has_meta("talk"): _chatty(o, n)); return
	met["sore_" + n] = Past.now() + 8.0; o.talkable = false; talk(n + "_hit", 1 if twice and script_[n + "_hit"].size() > 1 else 0); await get_tree().create_timer(2.4).timeout
	for i in 20:
		if not is_instance_valid(o) or run or people.get(n) != o: return
		if o.state != Ped.DOWN and (o.ragd == null): break
		await get_tree().create_timer(0.5).timeout
	var out := func() -> void: var L: PackedInt32Array = Game.nav.walks_in(o.global_position, 25.0, 70.0); if L.size(): o.go(Game.nav.g.walk[L[randi() % L.size()]], false, func(): if is_instance_valid(o): o.linger())
	if o.global_position.distance_to(G(0, 6)) < 14.0: o.go(G(-1.1, -4.5), false, out)
	else: out.call()
func _chatty(o: Ped, n: String) -> void:
	o.floor_hp = 1.0; o.set_meta("sore", _upset.bind(n))
	o.set_meta("talk", func(_p):
		if run or speaking != 0 or o.speak > 0.0: return
		look_at_(o, P.global_position); look_at_(P, o.global_position); o.rig.play("talk", 0.2); o.rig.upper().gaze = P.eye(); any(n + "_talk"); await idle.get_tree().create_timer(4.5).timeout
		if is_instance_valid(o) and run == null and people.get(n) == o: o.rig.play("idle", 0.4); o.rig.upper().gaze = Vector3.INF)
# ------------------------------------------------------------------ 1: Dry Land
func truck(T: Vehicle, p := YARD, yaw := 0.0) -> Vehicle:
	if T != null: return T
	var t := car("towline", p, yaw, Color("#2f6b62")); keep_alive(t, "The tow truck is gone. So is the business."); return t
func m1() -> void:
	var osei: Dictionary = Game.nav.named("Osei's Kitchen"); var f := Vector3(sin(osei.yaw), 0, cos(osei.yaw)); var door := Vector3(osei.x, osei.y, osei.z); var T: Vehicle = null
	if part(0):
		await scene("m1_intro", {"lead": [G(-1.0, 6.2), PI], "abena": [G(-1.2, 8.3), 0.05], "sib": [G(0.7, 7.7), -2.3]}, {hour = 17.4})
	if part(1, G(-1, -3), 0.0):
		await resume(); T = truck(T); H.hint("Move with {move}. Look around with {look}. Get in with {car}.", 9.0)
		await board(T, "Get into the tow truck"); talk("m1_drive"); goal("Drive to Osei's Kitchen")
		await reach(kerb(door + f * 7.0)[0], 9.0, {car = T, stop = true, icon = "food", label = "Osei's Kitchen"})
		goal("Go to the kitchen door"); await reach(door + f * 2.6, 2.0, {foot = true, icon = "food"})
		await scene("m1_food", {"mama": [door + f * 1.3, osei.yaw], "lead": [door + f * 3.1, osei.yaw + PI]})
		P.hp = P.max_hp; H.toast("You feel better", "heart"); H.hint("Food heals you. So does a minute of peace and quiet.", 6.0)
	if part(2, door + f * 5.0, osei.yaw + PI * 0.5):
		await resume(); var k := kerb(door + f * 7.0, 2.0); T = truck(T, k[0], k[1]); goal("Take the food back to the garage"); talk("m1_back"); gone("sib"); gone("abena")
		await reach(G(-1.1, -7.5), 8.0, {icon = "wrench", label = "Garage"})
	if part(3, G(-1.1, -5), PI):
		await resume(); T = truck(T)
		await scene("m1_fight", {"lead": [G(-1.1, 1.4), PI], "tallya": [G(-1.6, 4.6), 0.3], "tallyb": [G(0.4, 5.2), -0.2], "abena": [G(-0.8, 9.4), 0.0], "sib": [G(1.6, 9.8), 0.0]})
		var a := foe_of("tallya", "", {hp = 62.0, skill = 0.55, floor = 14.0}); var b := foe_of("tallyb", "", {hp = 56.0, skill = 0.5, floor = 14.0})
		H.hint("Punch with {fire}. Keep hitting to chain blows. Hold {aim} to block.", 9.0)
		for n in ["abena", "sib"]: who(n).rig.play("scared", 0.3)
		await beaten([a, b], "Throw the Tallymen out"); await wait(1.0)
	await scene("m1_end", {"lead": [G(-0.9, 6.0), PI], "abena": [G(-1.3, 8.1), 0.1], "sib": [G(0.7, 7.5), -2.2]})
	win(0, ["Sleep in the office to save and pass the time", "New on your phone: jobs, bank, news"])
## Turn somebody from a scene into an opponent
func foe_of(n: String, gun := "", o := {}) -> Ped:
	var q: Ped = people[n]; people.erase(n); q.team = "tally"; q.keep = true; q.talkable = false; q.hp0 = o.get("hp", 70.0); q.hp = q.hp0; q.floor_hp = o.get("floor", 0.0); q.skill = o.get("skill", 0.7); q.armor = o.get("armor", 0.0); q.tag = "hostile"; q.set_meta("foe", 1); if gun: q.arm(gun)
	foes.append(q); H.blip("f%d" % q.get_instance_id(), q, "enemy", UI.RUST); q.foe = P; q.state = Ped.CHASE; return q
# ------------------------------------------------------------------ 2: Hook and Chain
func m2() -> void:
	var T: Vehicle = null; var pip: Vehicle = null; var k := kerb(Vector3(-768, 0, -330), 2.3); var fw := Vector3(sin(k[1]), 0, cos(k[1]))
	if part(0): await scene("m2_intro", {"tully": [G(4.4, -3.4), 0.0], "lead": [G(4.2, -5.4), PI], "sib": [G(2.6, -4.0), 0.9]})
	if part(1, G(-1, -5), 0.0):
		await resume(); T = truck(T); await board(T, "Get into the tow truck"); goal("Find the red Pipkin in Foundry Reach"); mark(k[0], "car", "Red Pipkin")
		await until(func(): return _near_to(k[0], 110.0)); pip = _pipkin(k); mark(pip, "car", "Red Pipkin")
		await until(func(): return _near_to(k[0] + fw * 16.0, 45.0)); talk("m2_see"); H.hint("Back up slowly until the hook is over the bumper, then press {use}.", 9.0)
		await fetch(T, pip, "Back up to the Pipkin"); talk("m2_hooked")
	if part(2, k[0] + fw * 15.0, k[1]):
		await resume(); T = truck(T, k[0] + fw * 12.0, k[1])
		if pip == null: pip = _pipkin(k); seat(T); await hook(T, pip, 0)
		var from := T.global_position; goal("Tow the Pipkin to the garage"); mark(G(-1.1, -8), "wrench", "Garage")
		await until(func(): return P.global_position.distance_to(from) > 130.0 or auto > 0)
		var K := pack(2, ["brawler", "corvane"], 75.0); talk("m2_chase"); goal("Shake off the Tallymen, or wreck them"); await raid(K, 2)
		talk("m2_lost"); goal("Bring the Pipkin home"); await reach(G(-1.1, -8.0), 9.0, {car = T, stop = true, icon = "wrench", label = "Garage"}); unhook()
	await scene("m2_end", {"lead": [G(-2.2, -4.2), PI * 0.5], "abena": [G(-0.2, -3.4), -1.4], "sib": [G(-0.4, -5.3), -1.9]})
	win(0, ["The tow truck is yours to use. Tow jobs are on the job list."])
func _pipkin(k: Array) -> Vehicle: var v := car("pipkin", k[0], k[1], Color("#b3201c")); v.locked = true; keep_alive(v, "The Pipkin is wrecked."); return v
func pack(lv: int, kinds: Array, patience: float) -> Pack: var K := Pack.new(); K.story = self; K.level = lv; K.kinds = kinds; K.patience = patience; packs.append(K); return K
## Send n cars after the player and wait until they are gone
func raid(K: Pack, n: int) -> void:
	var t := 0.0; var out := 0; var c := clock()
	while out < n:
		t += float(await c.tick)
		if t < 1.0: continue
		t = 0.0
		if K.send(50.0, 150.0) or auto > 0: out += 1
	while K.alive() > 0:
		t += float(await c.tick)
		if auto and t > 4.0: break
	K.stop(); packs.erase(K)
func _near_to(p: Vector3, r: float) -> bool:
	if auto and run and run.t > 1.0: _auto_go(p, {})
	return P.global_position.distance_to(p) < r
# ------------------------------------------------------------------ 3: Low Tide
const SHED := Vector3(-985, 3.38, 322)                                 # front edge of the hall; y runs north
func S(x: float, y: float, z := 0.0) -> Vector3: return SHED + Vector3(x, z, -y)
func shed_props() -> void: prop("press", S(9.6, 14.0), PI * 0.5); prop("papers", S(-9.6, 36.5), 0.3); prop("papers", S(-8.0, 38.4), 1.7); prop("papers", S(5.6, 8.0), 0.1); prop("safeboxes", S(-11.4, 33.0), 1.4)
func m3() -> void:
	if part(0): await scene("m3_intro", {"nadia": [Vector3(-136, 3.76, 907.0), PI], "lead": [Vector3(-136.2, 3.76, 905.0), 0.0]}); gone("nadia"); talk("m3_drive")
	if part(1, Vector3(-136, 3.76, 890), PI): await resume(); goal("Get to Pell Shed 9, in Marl Docks"); await reach(Vector3(-948, 3.35, 338), 14.0, {icon = "cam", label = "Shed 9"})
	if part(2, Vector3(-944, 3.35, 340), -PI * 0.5):
		shed_props(); await resume(); Game.law.enabled = false; talk("m3_in"); H.hint("Crouch with {crouch}. The guards notice you more slowly, and sound carries.", 9.0); var L: Array[Ped] = []
		for d in [[[S(0, -5), S(-9, -4)], ""], [[S(-3, 6), S(-3, 22), S(3, 22)], "pistol"], [[S(5, 30), S(-6, 30)], ""], [[S(0, 50), S(10, 50)], ""], [[S(11, 36.5, 3.68), S(11, 43, 3.68)], "pistol"]]: var g := foe(d[0][0], d[1], {calm = true, skill = 0.6, hp = 55.0}); L.append(g); guard(g, d[0])
		goal("Photograph the evidence without being seen"); var shots := {}; var spots := [["m3_p1", S(7.6, 14.0)], ["m3_p2", S(-7.8, 36.2)], ["m3_p3", S(13.2, 38.6, 3.65)]]
		for i in 3: _photo_spot(i, spots[i], shots)
		var was := false
		while shots.size() < 3:
			await step_(); H.gauge("pics", "PHOTOS", "%d / 3" % shots.size(), shots.size() / 3.0, UI.TIDE)
			if alarm and not was: was = true; talk("m3_alarm"); goal("Photograph the evidence. They know you're here.")
			if auto and shots.size() < 3:
				var i := 0
				while shots.has(i): i += 1
				_auto_go(spots[i][1], {foot = true})
				if P.global_position.distance_to(spots[i][1]) < 2.0: Game.act.spots["pic%d" % i].call.call()
		H.ungauge("pics"); await wait(1.5); if not was: talk("m3_alarm")
		alarm = true; rouse(L); await wait(1.0); talk("m3_out"); goal("Get away from the docks"); var K := pack(2, ["highmoor", "corvane"], 60.0); K.send(50.0, 160.0); mark(kerb(Vector3(-760, 0, 180))[0], "flag"); await until(func(): return P.global_position.distance_to(SHED) > 230.0 or _auto_far(Vector3(-760, 6, 180))); K.stop(); packs.erase(K); unmark(); Game.law.enabled = true
	if part(3, Vector3(-770, 6, 180), 1.5): await resume(); var r: Dictionary = Game.nav.poi("radio", Vector3(-448, 0, 353)); goal("Bring the pictures to Nadia at Radio Undertow"); await reach(r.pos, 6.0, {icon = "cam", label = "Radio Undertow", stop = true})
	var q: Dictionary = Game.nav.poi("radio", Vector3(-448, 0, 353)); await scene("m3_end", {"nadia": [q.pos + Vector3(0, 0, -0.9), q.yaw], "lead": [q.pos + Vector3(0.1, 0, 1.0), q.yaw + PI]}); win()
func _auto_far(p: Vector3) -> bool:
	if auto: _auto_go(p, {})
	return false
func _photo_spot(i: int, d: Array, shots: Dictionary) -> void:
	H.blip("pic%d" % i, d[1], "cam", UI.TIDE, true); Game.act.spot("pic%d" % i, d[1], 2.4, "Take a picture", "cam", func(): _snap(i, d, shots), {prio = 2.0})
func _snap(i: int, d: Array, shots: Dictionary) -> void:
	if shots.has(i): return
	shots[i] = true; Game.act.drop("pic%d" % i); H.unblip("pic%d" % i); P.rig.upper().play("text", 0.2); H.curtain.color = Color(1, 1, 1, 0.9); H.fade(0.0, 0.5); if Game.audio: Game.audio.ui("shutter")
	talk(d[0]); await wait(1.2); P.rig.upper().stop(0.3); H.curtain.color = Color(0.02, 0.03, 0.04, 0)
# ------------------------------------------------------------------ 4: Paper Boats
func m4() -> void:
	var foot := Vector3(-1056.8, 3.4, 184.0); var B := Vector3(-1072.6, 18.4, 177.0)
	if part(0):
		var n := await _bridge("m4_intro"); if n == 0: await scene("m4_a", {}, {open = true})
		else: await scene("m4_b", {}, {open = true}); met.proud = true
		await scene("m4_out", {"crow": [B + Vector3(1.6, 0, 0.9), -2.2]}); gone("pell"); gone("crow"); await Game.main.place(foot, PI * 0.5)
	var W: Vehicle = null; var s0 := kerb(Vector3(-900, 0, 178)); var D := Racer.new().line(Game.nav.route(s0[0], Vector3(-835, 8, -485), Vector3(sin(s0[1]), 0, cos(s0[1]))), 4.5, 12.5); var end := D.stop_at(1340.0)
	if part(1, foot, PI * 0.5):
		await resume(); var mine := car("corvane", Vector3(-1040, 3.4, 190), PI * 0.5, Color("#6b7780")); H.blip("ride", mine, "car", UI.TIDE, true); W = car("hauler", s0[0], s0[1], Color("#7a2a22"), false); W.engine = true; W.lights = true; W.locked = true; keep_alive(W, "The truck and everything in it is gone."); talk("m4_tail"); goal("Follow the truck. Not too close."); mark(W, "crate", "Pell's truck", UI.RUST, false); D.v = W; _chauffeur(W, D); var heat_ := 0.0; var lose := 0.0; var said_ := 0.0; D.hold = true; await until(func(): return P.seated() or P.global_position.distance_to(W.global_position) < 90.0 or auto > 0); D.hold = false
		while not D.done:
			var dt := float(await step_()); var l := P.global_position.distance_to(W.global_position); said_ -= dt
			if auto:
				if P.car != mine: seat(mine)
				mine.global_position = D.spot(maxf(D.s - 40.0, 0.0)) + Vector3(0, 0.5, 0) - Vector3(sin(s0[1]), 0, cos(s0[1])) * maxf(40.0 - D.s, 0.0); mine.linear_velocity = Vector3.ZERO; D.k = 1.6; D.top = 20.0          # never inside the truck itself
			heat_ = clampf(heat_ + (dt * (0.30 if l < 11.0 else 0.17) if l < 19.0 else -dt * 0.10), 0, 1); lose = clampf(lose + (dt * 0.085 if l > 150.0 else -dt * 0.2), 0, 1); H.gauge("tail", "TOO CLOSE" if heat_ > 0.02 else ("TOO FAR" if lose > 0.02 else "DISTANCE"), "%d m" % int(l), maxf(heat_, lose), UI.RUST if maxf(heat_, lose) > 0.45 else UI.TIDE)
			if said_ <= 0.0 and heat_ > 0.35: said_ = 9.0; talk("m4_near")
			elif said_ <= 0.0 and lose > 0.35: said_ = 9.0; talk("m4_far")
			if auto: heat_ = 0.0; lose = 0.0
			if heat_ >= 1.0: _failed("They saw you."); return
			if lose >= 1.0: _failed("You lost the truck."); return
		H.ungauge("tail"); H.unblip("ride")
	if part(2, end[0] - Vector3(sin(end[1]), 0, cos(end[1])) * 45.0 + Vector3(0, 0.1, 0), end[1]):
		await resume()
		if W == null: W = _haul(end)
		else: _chauffeur(W, null)
		W.hb = true; W.engine = false
		if not P.guns.has("pistol"): P.give_gun("pistol", 60); H.toast("There was a Marten 9 in the glovebox", "gun")
		var x := W.global_basis.x; var z := W.global_basis.z; var L := [foe(W.global_position + x * 2.6 + z * 2.0, "pistol", {calm = true}), foe(W.global_position + x * 3.4 - z * 3.0, "pistol", {calm = true}), foe(W.global_position - x * 2.4 - z * 1.0, "bat", {calm = true})]; talk("m4_stop"); H.hint("Hold {aim} and shoot with {fire}. Walls and cars are cover.", 8.0); goal("Take out the guards"); await until(func(): return P.global_position.distance_to(W.global_position) < 26.0 or P.noise > 0.0 or L.any(func(q): return is_out(q) or q.foe != null) or auto > 0); rouse(L); await beaten(L)
	if part(3, end[0] - Vector3(sin(end[1]), 0, cos(end[1])) * 8.0 + Vector3(0, 0.1, 0), end[1]):
		await resume()
		if W == null: W = _haul(end)
		W.locked = false; await board(W, "Take the truck"); talk("m4_take"); goal("Bring the boxes to the garage"); await reach(G(1.0, -8.0), 9.0, {car = W, stop = true, icon = "wrench", label = "Garage"})
	prop("safeboxes", G(-2.2, 7.4), 0.4); prop("safeboxes", G(-0.6, 9.4), 0.0); await scene("m4_end", {"lead": [G(-0.9, 5.6), PI], "abena": [G(-1.0, 7.6), 0.0], "sib": [G(0.9, 7.0), -2.2]}); win()
func _haul(e: Array) -> Vehicle: var v := car("hauler", e[0], e[1], Color("#7a2a22")); keep_alive(v, "The truck and everything in it is gone."); return v
## Put an automatic driver into a car (or take it out again)
func _chauffeur(v: Vehicle, D: Racer) -> void:
	if D == null:
		if v.brain is RoadCar: var b: RoadCar = v.brain; b.chase = null; b.keep = false; Game.traffic.abandon(b); Game.traffic.parked.erase(-v.get_instance_id()); v.owner_tag = "story"
		return
	var e: Array = Game.nav.nearest_lane(v.global_position, v.global_basis.z, 60.0); var xf := v.global_transform; var c := RoadCar.new(Game.traffic, v, e[0], e[1]); c.free_road(); v.global_transform = xf; v.reset_physics_interpolation(); c.wake(); c.chase = D; watched = D; c.keep = true; c.look = Looks.tallyman(91); Game.traffic.cars.append(c); D.rc = c
## The talk on the bridge. Returns the answer.
func _bridge(key: String) -> int:
	var B := Vector3(-1072.6, 18.4, 177.0); goal("Go aboard the Calder Rose"); await use("aboard", Vector3(-1059.7, 3.4, 181.0), 5.0, "Go aboard", "anchor"); await scene(key, {"pell": [B + Vector3(0, 0, -1.0), 0.0], "lead": [B + Vector3(0.1, 0, 1.1), PI]}, {open = true}); return await ask("lead", ["I'll think about it.", "Get off my father's street."])
# ------------------------------------------------------------------ 5: Redline Sermon
const LOOP := [Vector3(-606, 0, -196), Vector3(-560, 0, -470), Vector3(-245, 0, -350), Vector3(85, 0, -470), Vector3(239, 0, -350), Vector3(209, 0, -30), Vector3(88, 0, 100), Vector3(-300, 0, 100), Vector3(-520, 0, 75), Vector3(-640, 0, -60), Vector3(-606, 0, -196)]
func m5() -> void:
	var r: Dictionary = Game.nav.poi("biz", Vector3(-606, 0, -209)); var f := Vector3(sin(r.yaw), 0, cos(r.yaw)); var x := Vector3.UP.cross(f); var C: Vehicle
	if part(0): await scene("m5_intro", {"tully": [r.pos - f * 0.9 + x * 0.2, r.yaw], "lead": [r.pos + f * 1.1, r.yaw + PI]})
	if part(1, r.pos, r.yaw):
		await resume(); var k := kerb(r.pos + f * 6.0, 2.0); C = car("vantro", k[0], k[1], Color("#e0701c")); C.tuned.engine = 2; C.tuned.tyres = 1; keep_alive(C, "Tully's car is scrap."); await board(C, "Get into Tully's car"); talk("m5_start"); var pl := await race(LOOP, 4, {skill = 0.45, mid = "m5_mid", last = "m5_last", gang = true, kinds = ["brawler", "vantro", "brawler", "corvane"]})
		if pl != 1: _failed("You left the race." if pl == 99 else "You came in %s. Only the winner gets the keys." % ["", "first", "second", "third", "fourth", "last"][clampi(pl, 1, 5)]); return
		await wait(1.2); P.input.locked = true; await wait(1.0); P.input.locked = false
	await scene("m5_win", {"tallya": [r.pos + x * 0.9 - f * 0.6, r.yaw - 0.4], "lead": [r.pos + f * 1.2, r.yaw + PI], "tully": [r.pos - x * 1.2 + f * 0.2, r.yaw + 1.1]}); var E = Game.econ; if E.garage.size() < 6: E.garage.append({id = "brawler", col = Color("#1a1c20").to_html(false), col2 = "", tuned = {engine = 1, tyres = 1, armour = 0}, hp = 1.0})
	win(0, ["The Brawler is yours. Abena keeps it at the garage."])
# ------------------------------------------------------------------ 6: Static
func m6() -> void:
	var r: Dictionary = Game.nav.poi("radio", Vector3(-448, 0, 353)); var f := Vector3(sin(r.yaw), 0, cos(r.yaw)); var x := Vector3.UP.cross(f); var door: Vector3 = r.pos - f * 1.4; var o := {}; if Game.sky.night < 0.5: o.hour = 21.6
	if part(0): await scene("m6_intro", {"nadia": [door + f * 0.4, r.yaw], "lead": [door + f * 2.4, r.yaw + PI]}, o); gone("nadia")
	if part(1, r.pos, r.yaw):
		await resume(); Game.law.enabled = false; job["door"] = 100.0; if not P.guns.has("pistol"): P.give_gun("pistol", 60)
		var box := func(n: int): for i in n: Game.arms.pickup(["pistol", "medkit", "vest", "smg"][i % 4], r.pos + x * (2.0 + i * 1.2) - f * 0.8, [40, null, null, 64][i % 4], 200.0, Callable(), true)
		run.fails.append(func(): return "They got to the transmitter." if job.door <= 0.0 else ""); H.hint("Keep them away from the station door.", 6.0); box.call(3)
		for w in 3:
			talk(["m6_w1", "m6_w2", "m6_w3"][w]); goal("Hold the station   (%d of 3)" % (w + 1)); await wait(3.0); var L: Array[Ped] = []; var n: int = [4, 5, 6][w]
			for i in n:
				var at := _hidden(r.pos, 30.0, 62.0); var g := foe(at, ["", "pistol", "bat", "pistol", "smg", "pistol"][(i + w) % 6], {skill = 0.62 + 0.06 * w}); L.append(g); if i % 2 == 0: g.foe = null; g.state = Ped.STAND; g.set_meta("breaker", true); g.go(door + x * randf_range(-1.0, 1.0) + f * 0.5, true)
				await wait(0.5)
			if w == 2: await wait(5.0); talk("m6_crow"); var c := foe(_hidden(r.pos, 34.0, 60.0), "shotgun", {look = Looks.cast("crow"), hp = 230.0, armor = 80.0, skill = 1.0, floor = 25.0}); L.append(c); H.big("CROW", "First of the Tallymen", 3.0, UI.RUST); job["crow"] = c
			await _hold(L, door)
			if w < 2: goal("Get ready"); box.call(2 + w); await wait(6.0)
		H.ungauge("door"); goal(""); await wait(2.0)
	Game.law.enabled = true; await scene("m6_end", {"nadia": [door + f * 0.4, r.yaw], "lead": [door + f * 2.4, r.yaw + PI]}); win()
func _hidden(c: Vector3, a: float, b: float) -> Vector3:
	var best := c + Vector3(0, 0, a); var bs := -1e9
	for i in Game.nav.walks_in(c, a, b): var q: Vector3 = Game.nav.g.walk[i]; var s := randf() * 20.0 - (60.0 if Game.crowd._seen(q) else 0.0); if s > bs: bs = s; best = q
	return best
func _hold(L: Array, door: Vector3) -> void:
	var t := 0.0
	while true:
		var dt := float(await step_()); t += dt; var n := 0; var hits := 0
		for q in L:
			if is_out(q): continue
			n += 1
			if not q.has_meta("breaker") or q.foe != null or q.state not in [Ped.STAND, Ped.GOTO]: continue
			if q.global_position.distance_to(P.global_position) < 4.0: q.foe = P; q.state = Ped.CHASE
			elif q.global_position.distance_to(door) < 3.0:
				hits += 1; look_at_(q, door); q.state = Ped.STAND
				if q.cd <= 0.0:
					q.cd = 1.1; q.rig.upper().play("kick" if randf() < 0.5 else "shove", 0.08, false, 1.0, true)
					if Game.audio: Game.audio.at("thud", door)
			elif q.state == Ped.STAND and q.think < 0.02: q.go(door + (q.global_position - door).normalized(), true)
		job.door = job.door - hits * dt * 2.6; H.gauge("door", "STATION DOOR", "%d%%" % int(job.door), job.door / 100.0, UI.RUST if job.door < 40 else UI.TIDE); H.gauge("foes", "LEFT", str(n), -1.0, UI.RUST)
		if n == 0: break
		if auto and t > 0.8: t = 0.5; for q in L: if not is_out(q): q.damage(80.0, q.chest(), Vector3.UP, P, "bullet"); break
	H.ungauge("foes")
# ------------------------------------------------------------------ 7: Cold Storage
func m7() -> void:
	var C := Vector3(487.15, 10.7, -33.34); var top := Vector3(481.17, 28.75, -32.92); var look := Vector3(378, Game.world.height(378, -1331), -1331)
	if part(0): await scene("m7_intro", {"haran": [look + Vector3(0, 0, -1.4), 0.0], "lead": [look + Vector3(0.1, 0, 0.7), PI]}); gone("haran"); talk("m7_go")
	if part(1, look + Vector3(0, 0, 3), 0.0): await resume(); goal("Drive to the Orrery Street site"); await reach(C + Vector3(0, 0, 22), 13.0, {icon = "crate", label = "Orrery Street", tall = 8.0})
	if part(2, C + Vector3(2, 0, 24), PI):
		await resume(); talk("m7_in"); Game.law.enabled = false; var L: Array[Ped] = []
		for i in 11: var fl: int = [0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4][i]; var a := i * 2.4; var q := foe(C + Vector3(cos(a) * 7.5, fl * 3.6 + 0.2, sin(a) * 5.0), ["pistol", "", "smg", "pistol", "bat", "pistol", "shotgun", "pistol", "smg", "rifle", "pistol"][i], {calm = true, skill = 0.66 + fl * 0.05}); q.post = q.global_position; L.append(q); guard(q, [q.global_position])
		goal("Fight your way to the top floor"); mark(top, "case", "Ledger", UI.BRASS, false); job["got"] = false; Game.arms.pickup("ledger", top, null, 2000.0, func(_d): job.got = true; return true, true); var up := false; var t := 0.0
		while not job.got:
			t += float(await step_()); if alarm and not up: up = true
			if auto and t > 1.0:
				t = 0.5; var left := L.filter(func(q): return not is_out(q))
				if left.size(): left[0].damage(80.0, left[0].chest(), Vector3.UP, P, "bullet")
				else: P.warp(top + Vector3(0, 0.1, 0), 0.0)
		for d in Game.arms.picks.duplicate(): if d.kind == "ledger": Game.arms.remove_pick(d)
		unmark(); await talk("m7_top"); var M := [foe(C + Vector3(-9, 14.6, 4), "smg"), foe(C + Vector3(9, 14.6, -4), "pistol")]; await wait(1.0); talk("m7_police"); goal("Get out and lose the police"); Game.law.enabled = true; Game.law.set_level(3); M.clear(); var t2 := 0.0
		while Game.law.level > 0: t2 += float(await step_()); if auto and t2 > 3.0: Game.law.clear(true)
	var LT := Vector3(1398, 34.4, 936)
	if part(3, C + Vector3(0, 0, 40), 0.0): await resume(); Game.law.enabled = true; goal("Meet Haran at Calder Point Light"); await reach(Vector3(LT.x - 3.0, Game.world.height(LT.x - 3.0, LT.z), LT.z), 9.0, {icon = "badge", label = "Calder Point Light", tall = 9.0, stop = true})
	var g := P.global_position; await scene("m7_end", {"lead": [g, 0.6], "haran": [g + Vector3(1.1, 0, 1.6), 0.6 + PI]}); gone("haran"); win(0, ["Haran can make one police report a day go missing"])
# ------------------------------------------------------------------ 8: Burn the Books
const TANKS := [Vector3(-1030, 3.35, 250), Vector3(-1018, 3.35, 160), Vector3(-950, 3.35, 215), Vector3(-1035, 3.35, 90), Vector3(-955, 3.35, 120)]
func m8() -> void:
	var fires: Array = []; var T0 := 170.0
	if part(0):
		await talk("m8_call"); goal("Get to the garage!"); talk("m8_race"); var l := Nav.cumulate(Game.nav.route(P.global_position, G(0, -8)))[-1]; T0 = clampf(35.0 + l / 13.0, 60.0, 240.0); timer("FIRE", T0, "You were too late."); _blaze(fires); await reach(G(-1.1, -7), 9.0, {icon = "heat", label = "Garage", col = UI.RUST}); no_timer()
	if part(1, G(-1.1, -7), PI):
		if fires.is_empty(): _blaze(fires)
		await resume(); var ab := put("abena", G(8.0, 2.6), -PI * 0.5, "scared"); protect(ab, "Abena didn't make it."); put("tully", G(2.0, -8.0), PI, "scared"); put("sib", G(-3.0, -8.6), PI, "scared"); timer("ROOF", 75.0, "The roof came down."); talk("m8_in"); goal("Get Abena out of the office"); mark(ab, "heart"); await use("abena", G(7.0, 2.9), 2.4, "Help her up", "hand", {mark = false}); talk("m8_out"); ab.state = Ped.FOLLOW; ab.team = "ally"; ab.walk_clip = "walk_hurt"; goal("Lead her out"); mark(G(0, -9), "flag"); await until(func(): return _both_out(ab)); no_timer(); unmark(); Game.fx.explosion(G(-5, 9) + Vector3(0, 2, 0), 5.0, 0.0, null); await wait(1.2); _damp(fires, 0.35)
	if int(job.from) <= 1: await scene("m8_after", {"abena": [G(-0.4, -9.6), 0.2], "lead": [G(-0.2, -11.4), PI], "sib": [G(1.4, -10.4), -1.8], "tully": [G(-2.2, -10.4), 1.7]}); _damp(fires, 0.0); for n in ["abena", "sib", "tully"]: gone(n)
	if part(2, G(0, -9), 0.0): await resume(); talk("m8_docks"); goal("Find the crate behind Shed 9"); await reach(S(0, 54), 12.0, {icon = "crate", label = "Crate"})
	if part(3, S(4, 58), PI):
		await resume(); prop("guncrate", S(1.5, 53.0), 0.2); Game.law.enabled = false; await use("crate", S(1.5, 54.0), 2.4, "Open the crate", "crate"); P.give_gun("launcher", 9); P.select("launcher"); H.toast("Breaker rocket launcher", "gun"); var tk: Array = []; for p in TANKS: tk.append(Tank.new().put(self, p, randf_range(-0.2, 0.2)))
		var L: Array[Ped] = []; for i in 8: L.append(foe(TANKS[i % 5] + Vector3(cos(i * 1.9) * 6.0, 0, sin(i * 1.9) * 6.0), ["pistol", "smg", "pistol", "shotgun"][i % 4], {calm = true}))
		for q in L: q.post = q.global_position
		goal("Destroy the fuel tanks"); H.hint("Aim with {aim}. Keep your distance.", 6.0); var was := 0; var t := 0.0
		while true:
			t += float(await step_()); var n := tk.filter(func(x): return x.gone).size(); H.gauge("tanks", "TANKS", "%d / 5" % n, n / 5.0, UI.RUST)
			if n > was:
				rouse(L)
				if was == 0: talk("m8_one")
				elif n == 3: talk("m8_half")
			was = n
			if n == 5: break
			if P.guns.launcher.ammo + P.guns.launcher.mag <= 0 and Game.arms.rockets.is_empty() and not job.get("more", false): job["more"] = true; P.give_gun("launcher", 5, true); H.toast("There are more rockets in the crate", "gun")
			if auto and t > 1.2: t = 0.0; for x in tk: if not x.gone: x.hurt(9999.0, x.global_position, P); break
		H.ungauge("tanks"); talk("m8_all"); goal("Get out of the docks"); Game.law.enabled = true; Game.law.add(2.2); mark(kerb(Vector3(-760, 0, 180))[0], "flag"); await until(func(): return P.global_position.distance_to(Vector3(-1000, 3, 170)) > 250.0 or _auto_far(Vector3(-740, 6, 80))); unmark(); goal("Lose the police"); await until(_calm)
	goal(""); await talk("m8_end"); win()
func _calm() -> bool:
	if auto: Game.law.clear(true)
	return Game.law.level == 0
func _blaze(fires: Array) -> void:
	for q in [G(-7, 9.5), G(-2.4, 11.2), G(5.4, 10.6), G(8.6, 6.4), G(-8.6, 3.2), G(1.9, 6.6)]: var f := Blaze.new(); Game.world.add_child(f); f.global_position = q; f.hot = 1.5; things.append(f); fires.append(f)
	prop("beam", G(2.2, 4.0), 0.5); prop("beam", G(-4.0, 7.4), -0.7)
func _damp(fires: Array, k: float) -> void: for f in fires: if is_instance_valid(f): f.k = k
func _both_out(ab: Ped) -> bool:
	if auto and run.t > 4.0: P.warp(G(0, -9), 0.0); ab.global_position = G(0.8, -8.0); ab.ground = ab.global_position.y
	return P.global_position.z > 53.5 and ab.global_position.z > 51.5
# ------------------------------------------------------------------ 9: Breakwater
func m9() -> void:
	var foot := Vector3(-1056.8, 3.4, 184.0); var B := Vector3(-1072.6, 18.4, 177.0); var aft := Vector3(-1067.6, 7.6, 168.0)
	if part(0): await scene("m9_intro", {"lead": [G(-0.8, 5.2), PI], "haran": [G(-2.6, 7.4), 0.5], "nadia": [G(-1.4, 8.2), 0.2], "tully": [G(1.5, 7.6), -0.7], "sib": [G(0.2, 8.4), -0.1], "abena": [G(2.4, 6.2), -1.4]}, {hour = 4.6}); for n in ["haran", "nadia", "tully", "sib", "abena"]: gone(n)
	if part(1, G(0, -6), 0.0): await resume(); goal("Get to the Calder Rose"); await reach(Vector3(-990, 3.35, 215), 20.0, {icon = "anchor", label = "Calder Rose", tall = 6.0})
	if part(2, Vector3(-985, 3.35, 222), -PI * 0.5):
		await resume(); Game.law.enabled = false; talk("m9_gate"); var L: Array[Ped] = []
		for i in 9: L.append(foe(Vector3(-1016 - (i % 3) * 13, 3.4, 172 + (i * 17) % 44), ["pistol", "smg", "pistol", "rifle", "shotgun", "pistol", "smg", "pistol", "bat"][i], {skill = 0.72}))
		Game.arms.pickup("medkit", Vector3(-1006, 3.4, 206), null, 300.0, Callable(), true); Game.arms.pickup("vest", Vector3(-1004, 3.4, 209), null, 300.0, Callable(), true); await beaten(L, "Clear the quay")
	if part(3, foot, -PI * 0.5):
		await resume(); Game.law.enabled = false; Game.arms.pickup("medkit", foot + Vector3(3, 0, 5), null, 300.0, Callable(), true); await use("deck", Vector3(-1059.7, 3.4, 181.0), 5.0, "Board the ship", "anchor"); H.fade(1.0, 0.3); await wait(0.4); P.warp(aft + Vector3(0, 0.1, 0), PI); H.fade(0.0, 0.5); talk("m9_deck"); var L: Array[Ped] = []
		for i in 6: var q := foe(Vector3(-1072.6 + [-6, 6, -5, 6, 0, 5][i], 8.7, [150, 140, 128, 118, 108, 98][i]), ["pistol", "smg", "pistol", "rifle", "shotgun", "smg"][i], {skill = 0.75}); q.post = q.global_position; L.append(q)
		await beaten(L, "Clear the deck")
	if part(4, aft, PI):
		await resume(); Game.law.enabled = false; talk("m9_crow"); var c := foe(aft + Vector3(-4, 0.2, -12), "rifle", {look = Looks.cast("crow"), hp = 340.0, armor = 120.0, skill = 1.15, floor = 20.0}); c.set_meta("kneel", true); H.big("CROW", "First of the Tallymen", 3.0, UI.RUST); await beaten([c], "Beat Crow"); talk("m9_crowx"); await wait(3.0)
	goal("Go up to the bridge"); await use("bridge", aft, 9.0, "Up to the bridge", "anchor"); await scene("m9_pell", {"pell": [B + Vector3(0, 0, -1.0), 0.0], "lead": [B + Vector3(0.1, 0, 1.1), PI]}, {open = true}); var e := await ask("lead", ["Magnus Pell, you're done.", "Take the case. Sink the ship."])
	if e == 0: await scene("m9_a", {"haran": [B + Vector3(-1.7, 0, 0.5), 2.0]}); ending = "a"
	else: await scene("m9_b"); ending = "b"
	gone("pell"); gone("haran")
	if e == 1:
		await Game.main.place(aft + Vector3(0, 0.1, 0), PI * 0.5); timer("ENGINE ROOM", 40.0, "You went down with her."); goal("Get off the ship!"); await use("off", aft, 7.0, "Down the gangway", "anchor"); H.fade(1.0, 0.25); await wait(0.3); P.warp(foot, PI * 0.5); H.fade(0.0, 0.3); goal("Run!"); await until(func(): return P.global_position.x > -1012.0 or _auto_far(Vector3(-1000, 3.4, 190))); no_timer()
		for i in 7: Game.fx.explosion(Vector3(-1072.6 + randf_range(-6, 6), 9.0, 30 + i * 21), 9.0, 0.0, null); Game.cam.add_shake(0.6); await wait(0.45)
		await _go_down()
	Game.law.enabled = true; var X := {"lead": [G(-0.2, -6.4), PI], "sib": [G(0.9, -4.6), -0.5], "abena": [G(-1.3, -4.7), 0.5], "tully": [G(2.6, -5.6), -1.2]}; if e == 0: X["nadia"] = [G(-2.7, -5.8), 1.2]
	await scene("m9_enda" if e == 0 else "m9_endb", X, {hour = 6.6, open = true}); await scene("m9_last", {}); win(0 if e == 0 else 200000, ["The city is yours. Jobs, races and businesses stay open."]); await wait(5.5); H.screens.show_("credits")
## The Calder Rose settles at her berth, seen from the quay
func _go_down() -> void:
	var c := clock(); await _open({}, {}); var t := 0.0; var n := 0.0; var said := false; var T := 15.0; Game.audio.at("groan", Vector3(-1068, 6, 150))
	while t < T + 2.5:
		var dt: float = await c.tick; t += dt; n -= dt; Game.world.set_sunk(clampf((t - 0.8) / T, 0.0, 1.0)); var u := t / T
		if t < 6.5: shot(Vector3(-1030.0 - t * 0.8, 7.2, 206.0 - t * 1.1), Vector3(-1070, 10.0, 160), 56.0)
		else: shot(Vector3(-1049.0, 5.4 + (t - 6.5) * 0.25, 60.0 + (t - 6.5) * 1.2), Vector3(-1071, 7.0, 128), 60.0)
		if t > 3.2 and not said: said = true; talk("m9_boom")
		if n <= 0.0 and t < T:
			n = 0.16; Game.cam.shake_k = 0.0; var z := randf_range(40.0, 188.0); var side := -1086.0 if randf() < 0.6 else -1060.8; Game.fx.splash(Vector3(side + randf_range(-1, 1), 0.0, z), randf_range(0.8, 1.9)); Game.fx.emit(Vector3(-1072.6 + randf_range(-7, 7), 9.0 - 5.0 * u, z), Vector3(randfn(0, 0.8), randf_range(1.5, 3.5), randfn(0, 0.8)), 3.5, 2.0, 6.5, randi() % 3, Fx.SMOKE, Color(0.10, 0.10, 0.10, 0.7), 1.0, 0.6, -0.4, randfn(0, 0.4))
			if randf() < 0.05 and u < 0.7: Game.fx.explosion(Vector3(-1072.6 + randf_range(-6, 6), 8.0 - 4.0 * u, z), 6.0, 0.0, null)
		if skip_all and t > 1.5: break
	Game.world.set_sunk(1.0); await _shut()
# ------------------------------------------------------------------ parts shared by the missions
## Wait until the "use" button is pressed at a place
func use(id: String, p: Vector3, r: float, label: String, ic: String, o := {}) -> void:
	var c := clock(); job["use"] = false; auto_t = 0.0; Game.act.spot(id, p, r, label, ic, func(): job["use"] = true, {prio = 3.0}); if o.get("mark", true): mark(p, ic, label)
	while not job.get("use", false):
		if auto: _auto_go(p, {foot = true}); if auto_t > 1.0: job["use"] = true
		await c.tick
	job.erase("use"); Game.act.drop(id); if o.get("mark", true): unmark()
func prop(kind: String, p: Vector3, yaw := 0.0) -> Node3D: var n := Solid.new(); n.make(kind); Game.world.add_child(n); n.global_transform = Transform3D(Basis(Vector3.UP, yaw), ground(p)); n.reset_physics_interpolation(); things.append(n); return n
# ------------------------------------------------------------------ phone
func contacts() -> Array:
	var L := []; var s := next_id(); var hint := "Nothing right now. Look around."
	if ready_id: hint = info(ready_id)[3]
	elif s and stage > 0: hint = "Something will turn up."
	L.append({n = sib().capitalize(), t = "What's next?   " + hint, f = sib(), call = _call_sib, off = on_job()})
	if stage >= 1:
		var E = Game.econ; L.append({n = "Abena", t = "Bring me a car   " + UI.money(60) if E.garage.size() else "No cars of yours in the garage", f = "abena", call = func(): H.screens.show_("bring"), off = E.garage.is_empty() or on_job()}); L.append({n = "Tully", t = "Got any work?", f = "tully", call = func(): H.screens.show_("jobs"), off = on_job()})
	if stage >= 3: L.append({n = "Nadia", t = "Heard anything useful?", f = "nadia", call = func(): any("nadia_talk"); H.toast(Game.econ.tip(), "chart")})
	if stage >= 7: L.append({n = "Inspector Haran", t = "Lose a report   " + UI.money(500), f = "haran", call = _haran, off = Game.law.level == 0 or int(met.get("haran", 0)) == Game.sky.day or on_job()})
	return L
func _call_sib() -> void:
	if ready_id: H.waypoint(start_of(ready_id)); H.toast(info(ready_id)[1] + " marked", "flag")
	else: any("sib_talk")
func _haran() -> void: if Game.econ.pay(500.0, "A lost report", "other"): met.haran = Game.sky.day; talk("haran_help"); await wait(1.5); Game.law.clear()
func deliver(i: int) -> void:
	var E = Game.econ; if i >= E.garage.size() or not E.pay(60.0, "Delivery", "cars"): return
	var k := kerb(P.global_position + Vector3(sin(P.yaw), 0, cos(P.yaw)) * 7.0, 2.2); H.screens.shops.fetch(i, k[0]); any("deliver")
func board_list() -> Array:
	var L := []
	if ready_id: var id := ready_id; L.append({n = info(id)[1], t = info(id)[3], r = UI.money(info(id)[2]), ic = "flag", call = func(): H.waypoint(start_of(id)); H.toast("Marked on your map", "pin"), off = on_job()})
	elif stage < LIST.size(): L.append({n = "The Calloways", t = "Wait for the next call.", r = "", ic = "phone", call = func(): pass, off = true})
	for i in stage: L.append({n = LIST[i][1], t = "Play it again", r = "", ic = "check", call = begin.bind(LIST[i][0]), off = on_job(), done = true})
	return L + side.board() if stage > 0 else L
func tally() -> Dictionary: return {"Story": "%d of 9" % stage, "Ending": {"": "not yet", "a": "Arrest", "b": "Scuttled"}[ending], "Odd jobs": str(side.count()), "Races won": "%d of 4" % races.size()}
func photo_mode() -> void: if P.state in [Player.FOOT, Player.CAR, Player.SWIM]: Game.main.add_child(PhotoMode.new())
func fuel() -> void: H.screens.shops.shop(Game.nav.poi("fuel", P.global_position))
func earned(_n: float, _cat: String) -> void: pass
func _met() -> Dictionary:
	var q := {haran = met.get("haran", 0), proud = met.get("proud", false)}; for k: String in met: if k.begins_with("sore_") or k.begins_with("hit_"): q[k] = met[k]
	return q
func save() -> Dictionary: return {stage = stage, ending = ending, told = told, races = races, met = _met(), side = side.save()}
func restore(d: Dictionary) -> void:
	stage = int(d.get("stage", 0)); ending = d.get("ending", ""); Game.world.set_sunk(1.0 if ending == "b" else 0.0); told = d.get("told", {}); races = d.get("races", {}); met = d.get("met", {}); side.restore(d.get("side", {})); call_t = 6.0
