class_name Sound extends Node
## Everything you hear: effects, engines, places, voices, the radio, the score.
const DIR := "res://audio/sfx/"
const VARY := {"punch": 4, "kick": 3, "crunch": 3, "gore": 2, "drop": 2, "bat": 3, "step": 4, "grass": 4, "wood": 4}
const ALIAS := {"fire": "ignite", "eat": "ui_eat"}
## name: [loudness dB, how near it is at full loudness, how far it carries, pitch jitter]
const DEF := {"pistol": [-6, 11, 330, 0.03], "magnum": [-4, 13, 380, 0.03], "smg": [-8, 10, 300, 0.05], "shotgun": [-4, 13, 380, 0.03], "rifle": [-7, 13, 420, 0.04], "sniper": [-2, 18, 600, 0.02], "rocket": [-3, 12, 300, 0.03],
	"blast": [3, 24, 600, 0.05], "blast_small": [0, 18, 420, 0.06], "blast_far": [2, 90, 1500, 0.05], "ignite": [-3, 6, 90, 0.1], "crash_0": [-9, 5, 90, 0.1], "crash_1": [-4, 8, 150, 0.08], "crash_2": [0, 11, 220, 0.06], "glass": [-1, 5, 80, 0.12],
	"thud": [-8, 4, 50, 0.12], "clang": [-7, 5, 70, 0.14], "crack": [-3, 4, 60, 0.12], "knock": [-7, 4, 45, 0.14], "ricochet": [-6, 4, 60, 0.18], "whiz": [-3, 3, 30, 0.15], "splash": [-3, 5, 60, 0.1], "punch": [-5, 3.5, 30, 0.08], "kick": [-4, 4, 34, 0.08], "crunch": [-5, 3.5, 28, 0.08], "gore": [-6, 3, 24, 0.1], "drop": [-4, 4, 36, 0.08], "bat": [-2, 4, 40, 0.08], "whoosh": [-12, 2.5, 18, 0.12],
	"click": [-6, 2.5, 15, 0.05], "reload": [-4, 3, 20, 0.04], "door_open": [-6, 3, 25, 0.06], "door_close": [-9, 4, 40, 0.06], "ignition": [-11, 4, 35, 0.04], "winch": [-10, 5, 50, 0.03], "can": [-5, 3, 20, 0.03], "ui_eat": [-5, 2, 12, 0.05], "pop": [0, 7, 90, 0.06], "gull": [-10, 14, 160, 0.16], "thunder": [0, 200, 4000, 0.12], "step": [-16, 2.6, 22, 0.08], "grass": [-18, 2.4, 18, 0.1], "wood": [-14, 2.8, 24, 0.08], "static": [-14, 3, 10, 0.1], "shopbell": [-13, 3, 24, 0.02], "shopdoor": [-13, 3, 22, 0.06], "shopalarm": [-4, 9, 160, 0.0], "shatter": [1, 7, 130, 0.07], "flutter": [-9, 4, 45, 0.12], "groan": [4, 40, 400, 0.02]}
const UIDB := {"click": -9, "move": -14, "open": -9, "close": -10, "cash": -8, "no": -9, "win": -2, "pickup": -7, "heat": -4, "spotted": -6, "mark": -7, "tick": -4, "go": -3, "ring": -8, "shutter": -4, "eat": -8}
const RPM := {"car": [850.0, 2300.0, 4600.0], "sport": [950.0, 3200.0, 6400.0], "muscle": [750.0, 2200.0, 4600.0], "truck": [620.0, 1400.0, 2300.0], "bike": [1100.0, 3600.0, 8000.0]}
const CLASS := {"sport": "sport", "super": "sport", "muscle": "muscle", "police": "muscle", "suv": "car", "truck": "car", "tow": "truck", "van": "car", "ambulance": "truck", "bus": "truck", "bigtruck": "truck", "bike": "bike"}
const TUNE := {"suv": 0.88, "truck": 0.86, "van": 0.92, "taxi": 0.96, "super": 1.1, "police": 1.06}
const AMB := {"city": -13.0, "park": -16.0, "night": -17.0, "sea": -12.0, "port": -18.0, "rain": -6.0, "crowd": -13.0, "wind": -12.0}
const STN := [
	{id = "undertow", n = "Undertow", f = "101.9", songs = [["undertow_1", "Low Tide Line", "The Night Pilots"], ["undertow_2", "Harbour Lights, Wrong Boat", "Vesper Low"], ["undertow_3", "Rent's Due", "Dial Tone Eddy"]]},
	{id = "crane", n = "Crane FM", f = "88.4", songs = [["crane_1", "Twist Lock", "Gantry Girl"], ["crane_2", "Gantry", "Forty Footer"], ["crane_3", "Stack 'Em High", "Ola Reefer"]]},
	{id = "slip", n = "The Slipway", f = "96.6", songs = [["slipway_1", "Bar Tab at the End of the World", "Rust Ferry"], ["slipway_2", "Knuckle Grease", "Mudlark Sal"], ["slipway_3", "The Ferry's Late Again", "Rust Ferry"]]},
	{id = "kelp", n = "Kelp Sound", f = "92.1", songs = [["kelp_1", "Rope and Water", "Anchor Dub Crew"], ["kelp_2", "Market Day", "Auntie Bea's Big Nine"], ["kelp_3", "Slow Ferry Home", "Anchor Dub Crew"]]},
	{id = "lantern", n = "Lantern", f = "104.5", songs = [["lantern_1", "Closing Time, Officially", "Ilva Strand Trio"], ["lantern_2", "Fog on the Line", "Vesper Low"], ["lantern_3", "Last Tram, Take Your Time", "Ilva Strand Trio"]]}]
var lib := {}; var gone := {}; var pool: Array[AudioStreamPlayer3D] = []; var flat: Array[AudioStreamPlayer] = []; var hold: Node; var on := true
var beds := {}; var env_t := 0.0; var env := {}; var inside := 0.0; var gull_t := 6.0; var last_flash := 0.0; var stun := 0.0; var lowp: AudioEffectLowPassFilter
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; _buses(); hold = Node.new(); hold.process_mode = Node.PROCESS_MODE_PAUSABLE; add_child(hold)
	for f in DirAccess.get_files_at(DIR):
		var n := f.get_slice(".", 0)
		if f.get_extension() == "import" and not lib.has(n): _load(n)
	for i in 26: pool.append(_p3("World"))
	for i in 5: var p := AudioStreamPlayer.new(); p.bus = "Ui"; add_child(p); flat.append(p)
	for n in AMB: var p := AudioStreamPlayer.new(); p.bus = "Amb"; p.volume_db = -80.0; p.stream = lib.get("a_%s_l" % n, lib.get(n + "_l")); hold.add_child(p); beds[n] = p
	own = Eng.new(self, 3)
	for i in 4: others.append(Eng.new(self, 1))
	for i in 2: fires.append(_loop("fire_l", 5.0, 70.0)); sirens.append(_loop("siren_l", 14.0, 420.0)); skids.append(_loop("skid_l", 6.0, 90.0))
	for i in 3: horns.append(_loop("horn_0_l", 8.0, 140.0))
	beeper = _loop("beep_l", 5.0, 45.0); scraper = _loop("scrape_l", 5.0, 70.0)
	_radio_init(); _voice_init()
func _load(n: String) -> void:
	var s: AudioStreamWAV = load(DIR + n + ".wav")
	if s == null: return
	if n.ends_with("_l") or n.begins_with("e_"): s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = maxi(roundi(s.get_length() * s.mix_rate) - 2, 1)      # the mixer reads the end sample too: it has to lie inside the sound, or Android stops the game
	lib[n] = s
func _p3(bus: String) -> AudioStreamPlayer3D: var p := AudioStreamPlayer3D.new(); p.bus = bus; p.attenuation_filter_cutoff_hz = 3200.0; p.attenuation_filter_db = -20.0; p.panning_strength = 0.9; hold.add_child(p); return p
## Two and a half seconds of the paint gun
func spray(p: Vector3) -> void:
	var q := at("spray_l", p); if q == null: return
	var s := q.stream; get_tree().create_timer(2.5).timeout.connect(func(): if is_instance_valid(q) and q.stream == s: q.stop())
func _loop(n: String, near: float, far: float) -> AudioStreamPlayer3D: var p := _p3("World"); p.stream = lib.get(n); p.unit_size = near; p.max_distance = far; p.volume_db = -80.0; return p
func _buses() -> void:
	if AudioServer.get_bus_index("Sfx") >= 0: lowp = AudioServer.get_bus_effect(0, 0); return
	for q in [["Sfx", "Master"], ["World", "Sfx"], ["Amb", "Sfx"], ["Ui", "Sfx"], ["Music", "Master"], ["Radio", "Music"], ["Score", "Music"], ["Voice", "Master"], ["Phone", "Voice"]]:
		AudioServer.add_bus(); var i := AudioServer.bus_count - 1; AudioServer.set_bus_name(i, q[0]); AudioServer.set_bus_send(i, q[1])
	lowp = AudioEffectLowPassFilter.new(); lowp.cutoff_hz = 20000.0; AudioServer.add_bus_effect(0, lowp); AudioServer.set_bus_effect_enabled(0, 0, false); var lim := AudioEffectHardLimiter.new(); lim.ceiling_db = -0.6; lim.pre_gain_db = 0.0; AudioServer.add_bus_effect(0, lim)
	var bp := AudioEffectBandPassFilter.new(); bp.cutoff_hz = 1500.0; bp.resonance = 0.35; AudioServer.add_bus_effect(AudioServer.get_bus_index("Phone"), bp); var am := AudioEffectAmplify.new(); am.volume_db = 5.0; AudioServer.add_bus_effect(AudioServer.get_bus_index("Phone"), am)
	var lp := AudioEffectLowPassFilter.new(); lp.cutoff_hz = 1100.0; var ri := AudioServer.get_bus_index("Radio"); AudioServer.add_bus_effect(ri, lp); AudioServer.set_bus_effect_enabled(ri, 0, false); AudioServer.add_bus_effect(ri, AudioEffectPanner.new())
	var rv := AudioEffectReverb.new(); rv.room_size = 0.5; rv.damping = 0.6; rv.wet = 0.16; rv.dry = 1.0; rv.hipass = 0.2; var wi := AudioServer.get_bus_index("World"); AudioServer.add_bus_effect(wi, rv); AudioServer.set_bus_effect_enabled(wi, 0, false)
func volumes(sfx: float, music: float, voice: float) -> void:
	for q in [["Sfx", sfx], ["Music", music * 0.8], ["Voice", voice]]:
		var i := AudioServer.get_bus_index(q[0]); AudioServer.set_bus_volume_db(i, linear_to_db(maxf(q[1], 0.0001))); AudioServer.set_bus_mute(i, float(q[1]) < 0.01)
# ------------------------------------------------------------------ single sounds
func _ear() -> Vector3: return Game.cam_pos()
func at(n: String, p: Vector3, db := 0.0, pitch := 1.0) -> AudioStreamPlayer3D:
	n = ALIAS.get(n, n); var d: Array = DEF.get(n, [0, 4, 50, 0.08]); var far: float = d[2]
	if p.distance_to(_ear()) > far: return null
	var s: AudioStream = lib.get("%s_%d" % [n, randi() % int(VARY[n])] if VARY.has(n) else n)
	if s == null: return null
	var b: AudioStreamPlayer3D = null; var worst := 1e9
	for q in pool:
		if not q.playing: b = q; break
		var w := q.volume_db - 0.08 * q.global_position.distance_to(_ear()) - 5.0 * q.get_playback_position()
		if w < worst: worst = w; b = q
	b.stop(); b.stream = s; b.unit_size = d[1]; b.max_distance = far; b.volume_db = float(d[0]) + db; b.pitch_scale = pitch * (1.0 + randf_range(-1, 1) * float(d[3])); b.global_position = p; b.play(); return b
func song(n: String) -> AudioStream: var p := "res://audio/music/%s.ogg" % n; return load(p) if ResourceLoader.exists(p) else null
func ui(n: String) -> void:
	var s: AudioStream = lib.get("ui_" + n)
	if s == null: return
	var b := flat[0]
	for q in flat:
		if not q.playing: b = q; break
	b.stream = s; b.volume_db = UIDB.get(n, -8); b.play()
func shot(n: String, p: Vector3) -> void:
	var d := p.distance_to(_ear()); at(n, p, 0.0 if d < 60.0 else 3.0, 1.0 if d < 90.0 else 0.88)
func crash(p: Vector3, dv: float) -> void: at("crash_0" if dv < 4.0 else ("crash_1" if dv < 11.0 else "crash_2"), p, clampf(dv * 0.5 - 5.0, -8.0, 3.0))
func blast(p: Vector3, k: float) -> void:
	var d := p.distance_to(_ear())
	if d > 170.0: at("blast_far", p)
	else: at("blast" if k > 0.6 else "blast_small", p)
	if d < 13.0: stun = maxf(stun, 1.0 - d / 16.0)
func step(p: Vector3, k: float) -> void: at(surface(p), p, linear_to_db(clampf(k, 0.05, 2.5)))
var grunt_t := 0.0
func grunt(who, n: float) -> void:
	if grunt_t > 0.0 or n < 3.0: return
	var v: String = who.who if "who" in who and who.who in ["jude", "wren"] else "jude"; grunt_t = 0.45; voice("%s_grunt_%d" % [v, randi() % 5], who)
var grass: Image; const PIER := Rect2(-152, 700, 32, 225)
## What is underfoot: pavement, grass or earth, wood
func surface(p: Vector3) -> String:
	if PIER.has_point(Vector2(p.x, p.z)) and p.y > 2.0: return "wood"
	if grass == null: var t: Texture2D = load("res://art/tex/grass.png"); grass = t.get_image(); grass.decompress() if grass.is_compressed() else OK
	if Game.world and p.y > Game.world.height(p.x, p.z) + 0.8: return "step"
	var c := grass.get_pixel(clampi(int((p.x + 1536.0) / 3072.0 * grass.get_width()), 0, grass.get_width() - 1), clampi(int((p.z + 1536.0) / 3072.0 * grass.get_height()), 0, grass.get_height() - 1)); return "grass" if maxf(c.r, maxf(c.g, c.b)) > 0.25 or p.y < 1.6 else "step"
# ------------------------------------------------------------------ engines
class Eng:
	var a: Sound; var v: Vehicle; var p: Array[AudioStreamPlayer3D] = []; var road: AudioStreamPlayer3D; var cls := ""; var k := 0.0; var tune := 1.0; var cur := -1; var dist := 0.0; var out := false
	func _init(s: Sound, n: int) -> void:
		a = s
		for i in n: p.append(s._loop("", 6.0, 120.0))
		road = s._loop("road_l", 5.0, 80.0)
	func take(c: Vehicle) -> void:
		v = c; out = false; k = 0.0; cur = -1; dist = 0.0; var kd := String(c.kind); cls = Sound.CLASS.get(kd, "car"); tune = float(Sound.TUNE.get(kd, 1.0)) * (0.96 + 0.08 * fposmod(float(c.get_instance_id() % 997) * 0.37, 1.0))
		if p.size() == 3:
			for i in 3: p[i].stream = a.lib["e_%s_%d" % [cls, i]]; p[i].volume_db = -80.0; p[i].play(randf() * 0.8)
		road.play(randf() * 2.0)
	func drop() -> void:
		v = null; road.stop()
		for q in p: q.stop()
	func step(dt: float, mine: bool) -> void:
		if v == null: return
		if not is_instance_valid(v) or not v.is_inside_tree(): drop(); return
		var run := v.engine or (v.mode == Vehicle.ROAD and v.brain != null); run = run and not v.dead; k = move_toward(k, 1.0 if run and not out else 0.0, dt * (5.0 if mine else 2.5))
		if out and k <= 0.01: drop(); return
		var o := v.global_position + Vector3(0, 0.6, 0); var sp: float = absf(v.speed); var r: float = v.rpm; var ld: float = v.load_
		if v.mode == Vehicle.ROAD: r = Sound.cruise(sp); ld = 0.35
		var B: Array = Sound.RPM[cls]; var R: float = lerpf(B[0] * 0.95, B[2] * 1.22, clampf((r - 0.18) / 0.82, 0.0, 1.08)); var ear := a._ear(); var to := o - ear; dist = to.length(); var app: float = -v.linear_velocity.dot(to / maxf(dist, 0.1)) if not mine else 0.0; var dop := clampf(1.0 + app / 330.0, 0.88, 1.14)
		var x: float = clampf(log(R / B[0]) / log(B[1] / B[0]), 0.0, 1.0) if R < B[1] else 1.0 + clampf(log(R / B[1]) / log(B[2] / B[1]), 0.0, 1.0); var vol := -24.0 + 8.0 * ld + 5.0 * clampf(r, 0.0, 1.0)
		if p.size() == 3:
			for i in 3: var w := cos(clampf(absf(x - i), 0.0, 1.0) * PI * 0.5); p[i].volume_db = vol + linear_to_db(maxf(w * k, 0.0001)); p[i].pitch_scale = clampf(R / B[i], 0.4, 2.4) * tune; p[i].global_position = o
		else:
			var i := roundi(x); if cur < 0 or absf(x - cur) > 0.68: cur = i; p[0].stream = a.lib["e_%s_%d" % [cls, i]]; p[0].play(randf() * 0.8)
			p[0].volume_db = vol - 2.0 + linear_to_db(maxf(k, 0.0001)); p[0].pitch_scale = clampf(R / B[cur], 0.4, 2.4) * tune * dop; p[0].global_position = o
		road.volume_db = linear_to_db(maxf(clampf(sp / 26.0, 0.0, 1.3) * (1.0 if v.mode == Vehicle.ROAD or v.on_ground > 0 else 0.0), 0.0001)) - (15.0 if mine else 11.0); road.pitch_scale = (0.75 + sp * 0.014) * dop; road.global_position = o
static func cruise(s: float) -> float:
	const G := [0.0, 5.0, 10.5, 17.0, 26.0, 60.0]; var g := 1
	while g < 5 and s > G[g]: g += 1
	return 0.2 if s < 0.4 else 0.3 + 0.36 * (s - G[g - 1]) / (G[g] - G[g - 1])
var beeper: AudioStreamPlayer3D; var scraper: AudioStreamPlayer3D; var own: Eng; var others: Array[Eng] = []; var fires: Array[AudioStreamPlayer3D] = []; var sirens: Array[AudioStreamPlayer3D] = []; var horns: Array[AudioStreamPlayer3D] = []; var skids: Array[AudioStreamPlayer3D] = []; var near: Array[Vehicle] = []; var near_t := 0.0; var dirt := 0.0
func _lvl(p: AudioStreamPlayer3D, to: float, dt: float, rate := 90.0) -> void:
	p.volume_db = move_toward(p.volume_db, to, dt * rate * (1.0 if to > p.volume_db else 0.8)) if p.playing else maxf(to - 24.0, -60.0)
	if to > -59.0 and not p.playing: p.play(randf() * 0.5)
	elif to <= -59.0 and p.playing and p.volume_db < -52.0: p.stop()
func _cars(dt: float) -> void:
	var P: Player = Game.player; var ear := _ear(); var mine: Vehicle = P.car if P and P.seated() else null
	if own.v != mine and mine != null: own.take(mine)
	elif mine == null and own.v != null: own.out = true
	own.step(dt, true); near_t -= dt
	if near_t <= 0.0:
		near_t = 0.25; near.clear()
		for v in Vehicle.live:
			if is_instance_valid(v) and v.is_inside_tree() and v.visible and v != own.v and v.global_position.distance_squared_to(ear) < 160000.0: near.append(v)
		near.sort_custom(func(a: Vehicle, b: Vehicle) -> bool: return a.global_position.distance_squared_to(ear) < b.global_position.distance_squared_to(ear))
		var want: Array[Vehicle] = []
		for v in near:
			if want.size() < others.size() and not v.dead and (v.engine or v.mode == Vehicle.ROAD and v.brain != null) and v.global_position.distance_to(ear) < 62.0: want.append(v)
		for e in others: e.out = e.v != null and e.v not in want
		for v in want:
			if others.any(func(e: Eng) -> bool: return e.v == v): continue
			for e in others:
				if e.v == null: e.take(v); break
	for e in others: e.step(dt, false)
	var S: Array[Vehicle] = []; var F: Array[Vector3] = []; var K: Array[Vehicle] = []; var H: Array[Vehicle] = []; var all := near.duplicate()
	if own.v: all.push_front(own.v)
	for v in all:
		if not is_instance_valid(v): continue
		if v.siren and not v.dead and S.size() < 2: S.append(v)
		if v.horn > 0.0 and H.size() < 3: H.append(v)
		if v.fire > 0.0 and F.size() < 2: F.append(v.global_position)
		if v.mode == Vehicle.PHYS and v.slip > 0.3 and absf(v.linear_velocity.length()) > 2.5 and v.on_ground > 0 and K.size() < 2: K.append(v)
	var bk: Vehicle = null; var sc: Vehicle = null
	for v in all:
		if not is_instance_valid(v) or v.dead: continue
		if bk == null and v.kind in ["bus", "bigtruck", "tow", "van"] and v.engine and v.speed < -0.6 and v.global_position.distance_to(ear) < 45.0: bk = v
		if sc == null and v.mode == Vehicle.PHYS and v.scrape > 0.0 and v.linear_velocity.length() > 3.0: sc = v
	if bk: beeper.global_position = bk.global_position
	_lvl(beeper, -11.0 if bk else -60.0, dt, 300.0)
	if sc: scraper.global_position = sc.global_position; scraper.pitch_scale = 0.8 + clampf(sc.linear_velocity.length() / 50.0, 0.0, 0.5)
	_lvl(scraper, -9.0 + clampf(sc.linear_velocity.length() * 0.25, 0.0, 6.0) if sc else -60.0, dt, 260.0)
	if Game.fx: for f in Game.fx.fires: if F.size() < 2: F.append(f[0])
	for b in get_tree().get_nodes_in_group("blaze"): if F.size() < 2 and b.k > 0.05 and b.global_position.distance_to(ear) < 70.0: F.append(b.global_position)
	for i in 2:
		if i < S.size(): sirens[i].global_position = S[i].global_position; var hot: bool = Game.law and Game.law.level >= 3 and i == 1; var st: AudioStream = lib["yelp_l" if hot else "siren_l"]; if sirens[i].stream != st: sirens[i].stream = st; sirens[i].stop()
		_lvl(sirens[i], -7.0 if i < S.size() else -60.0, dt)
		if i < F.size(): fires[i].global_position = F[i]
		_lvl(fires[i], -1.0 if i < F.size() else -60.0, dt, 40.0)
		var soft := false
		if i < K.size(): skids[i].global_position = K[i].global_position; soft = surface(K[i].global_position) == "grass"; var st2: AudioStream = lib["dirt_l" if soft else "skid_l"]; if skids[i].stream != st2: skids[i].stream = st2; skids[i].stop()
		_lvl(skids[i], linear_to_db(clampf((K[i].slip - 0.2) * 1.2, 0.05, 1.0)) - (7.0 if not soft else 4.0) if i < K.size() else -60.0, dt, 160.0)
		if i < K.size(): skids[i].pitch_scale = 0.86 + clampf(K[i].linear_velocity.length() / 60.0, 0.0, 0.4)
	for i in 3:
		if i < H.size():
			var v := H[i]; var big: bool = v.kind in ["bus", "bigtruck", "tow"]; var st: AudioStream = lib["horn_2_l" if big else "horn_%d_l" % (absi(hash(v.name)) % 2)]; horns[i].global_position = v.global_position
			if horns[i].stream != st: horns[i].stream = st; horns[i].stop()
			horns[i].pitch_scale = 0.94 + 0.12 * fposmod(hash(v.name) * 0.013, 1.0)
		_lvl(horns[i], -11.0 if i < H.size() else -60.0, dt, 600.0)
# ------------------------------------------------------------------ places
func _shore(p: Vector3) -> float:
	var w: CityWorld = Game.world; var best := 260.0
	if w.height(p.x, p.z) < 0.3: return 0.0
	for r in [18.0, 45.0, 90.0, 150.0]:
		for i in 8:
			if w.height(p.x + cos(i * PI / 4) * r, p.z + sin(i * PI / 4) * r) < -0.2: return r
	return best
func _places(dt: float) -> void:
	env_t -= dt; var P: Player = Game.player; var p := P.global_position if P and not Game.cam.cine else _ear(); var sky: SkyRig = Game.sky
	if env_t <= 0.0 and Game.nav:
		env_t = 0.6; var d := Nav.district(p); var day := 1.0 - sky.night; var hour := sky.hour; var town: float = {"downtown": 1.0, "midtown": 1.0, "northside": 0.9, "oldquay": 0.8, "beach": 0.75, "industrial": 0.6, "suburb": 0.42, "port": 0.4, "": 0.08}.get(d, 0.5); var sh := _shore(p); var busy := day * (0.5 + 0.5 * smoothstep(7.0, 9.5, hour) * (1.0 - smoothstep(19.0, 22.5, hour))); var gr := 1.0 if surface(p) == "grass" else 0.0
		var ppl := 0; for q in Game.crowd.peds: if q.global_position.distance_squared_to(p) < 900.0: ppl += 1
		env = {"city": town * (0.45 + 0.55 * day), "park": day * maxf(1.0 if d == "" else (0.75 if d == "suburb" else 0.12), gr * 0.8) * (1.0 - clampf(sky.rain * 1.4, 0, 1)), "night": sky.night * (1.0 if d in ["", "suburb"] else 0.15 + gr * 0.5) * (1.0 - clampf(sky.rain * 2.0, 0, 1)), "sea": 1.0 - smoothstep(8.0, 190.0, sh), "port": 1.0 if d == "port" else (0.75 if d == "industrial" else 0.0), "rain": clampf(sky.rain * 1.3, 0.0, 1.0), "crowd": busy * clampf((ppl - 4) / 9.0, 0.0, 1.0)}
		var up := Game.ray(p + Vector3(0, 1.2, 0), p + Vector3(0, 11.0, 0), 1); inside = 1.0 if up.size() else 0.0; var wi := AudioServer.get_bus_index("World"); if AudioServer.is_bus_effect_enabled(wi, 0) != (inside > 0.5): AudioServer.set_bus_effect_enabled(wi, 0, inside > 0.5)
	var sp := P.vel().length() if P else 0.0; env["wind"] = clampf(maxf((p.y - 45.0) / 110.0, (sp - 13.0) / 34.0 if P and P.seated() else (sp - 12.0) / 20.0), 0.0, 1.0)
	for n in beds:
		var b: AudioStreamPlayer = beds[n]; var k: float = float(env.get(n, 0.0)) * (1.0 - inside * (0.62 if n != "rain" else 0.5)); var to: float = float(AMB[n]) + linear_to_db(maxf(k, 0.0001)); b.volume_db = lerpf(b.volume_db, maxf(to, -60.0), 1.0 - exp(-dt * 1.6))
		if b.volume_db > -52.0 and not b.playing: b.play(randf() * maxf(b.stream.get_length() - 0.5, 0.0))
		elif b.volume_db < -55.0 and b.playing: b.stop()
	gull_t -= dt
	if gull_t <= 0.0: gull_t = randf_range(5.0, 17.0); if float(env.get("sea", 0.0)) > 0.25 and sky.night < 0.4 and sky.rain < 0.3: var a := randf() * TAU; at("gull", p + Vector3(cos(a) * randf_range(16, 60), 14, sin(a) * randf_range(16, 60)))
	if sky.flash > 0.6 and last_flash <= 0.6: get_tree().create_timer(randf_range(0.6, 3.6)).timeout.connect(func() -> void: at("thunder", _ear() + Vector3(0, 120, 90), randf_range(-8, 0)))
	last_flash = sky.flash
# ------------------------------------------------------------------ feet
var feet := {}
func _feet() -> void:
	var P: Player = Game.player
	if P and P.state == Player.FOOT and P.on_foot() and P.rig.visible: _foot(P, P.rig, P.global_position, 1.0 if not P.crouch else 0.35)
	var ear := _ear(); var n := 0
	for q in Game.crowd.peds:
		if n < 4 and q.rig and q.rig.lod <= 1 and q.global_position.distance_squared_to(ear) < 144.0: n += 1; _foot(q, q.rig, q.global_position, 0.42)
	if feet.size() > 40: feet.clear()
func _foot(who: Object, r: Rig, p: Vector3, k: float) -> void:
	var c := r.clip; var i := who.get_instance_id()
	if c == "" or not Rig.info.has(c) or float(Rig.info[c][0]) < 0.3 or not Rig.info[c][4] or c in ["swim", "tread", "crawl"]: feet.erase(i); return
	var L: float = maxf(r.ap.current_animation_length, 0.1); var s := floori(r.ap.current_animation_position / L * 2.0 + 0.04)
	if feet.get(i, -9) != s: var first := not feet.has(i); feet[i] = s; if not first: var v: float = float(Rig.info[c][0]) * r.pace; step(p, k * clampf(0.35 + v * 0.22, 0.3, 1.35)); if Game.fx: Game.fx.sole(who, p, who.yaw, s % 2 == 0)
# ------------------------------------------------------------------ voices
class Vox:
	var p3: AudioStreamPlayer3D; var p2: AudioStreamPlayer; var who: Object; var e := ""; var t := 0.0; var n := 0.0; var story := false
	func live() -> bool: return n > 0.0 and t < n
	func stop() -> void:
		p3.stop(); p2.stop(); t = 0.0; n = 0.0
		if is_instance_valid(who) and who.rig and who.rig.mod: who.rig.mod.talk = 0.0
		who = null
var idx := {}; var packs := {}; var vox: Array[Vox] = []; var duck := 0.0
func _voice_init() -> void:
	var f := FileAccess.open("res://audio/voice/index.json", FileAccess.READ)
	if f: idx = JSON.parse_string(f.get_as_text())
	for i in 5: var q := Vox.new(); q.p3 = _p3("Voice"); q.p3.unit_size = 4.5; q.p3.max_distance = 48.0; q.p3.attenuation_filter_cutoff_hz = 4500.0; q.p2 = AudioStreamPlayer.new(); q.p2.bus = "Voice"; hold.add_child(q.p2); vox.append(q)
func has_clip(c: String) -> bool: return idx.has(c)
func _clip(c: String) -> AudioStreamOggVorbis:
	var q: Array = idx[c]; var pk: String = q[0]
	if not packs.has(pk): packs[pk] = FileAccess.open("res://audio/voice/%s.bin" % pk, FileAccess.READ)
	var f: FileAccess = packs[pk]
	if f == null: return null
	f.seek(int(q[1])); return AudioStreamOggVorbis.load_from_buffer(f.get_buffer(int(q[2])))
## Says a recorded line; who = the person speaking (moves their mouth), via = over the radio or phone. Returns its length in seconds
func voice(c: String, who = null, via := false) -> float:
	if not idx.has(c): return 0.0
	var n: float = idx[c][3]; var is3: bool = who is Node3D and not via
	if is3 and (who as Node3D).global_position.distance_to(_ear()) > 60.0: return n
	var s := _clip(c); if s == null: return 0.0
	var b: Vox = null
	for q in vox: if who != null and q.who == who: q.stop(); b = q; break
	if b == null:
		for q in vox: if not q.live(): b = q; break
	if b == null:
		for q in vox: if not q.story and (b == null or q.t > b.t): b = q
		if b == null: return n
		b.stop()
	b.who = who if is3 or who is Node3D else null; b.e = idx[c][4]; b.t = 0.0; b.n = n; b.story = via or who == null or not (who is Ped) or who.keep
	if is3: b.p3.stream = s; b.p3.volume_db = 1.0; b.p3.global_position = (who as Node3D).global_position + Vector3(0, 1.6, 0); b.p3.play()
	else: b.p2.stream = s; b.p2.bus = "Phone" if via else "Voice"; b.p2.volume_db = 0.0; b.p2.play()
	return n
func hush() -> void:
	for q in vox: if q.story: q.stop()
func _voices(dt: float) -> void:
	var d := 0.0
	for q in vox:
		if q.n <= 0.0: continue
		if not get_tree().paused: q.t += dt
		if q.t >= q.n or q.who != null and not is_instance_valid(q.who): q.stop(); continue
		if q.story: d = 1.0
		if q.who:
			var w: Node3D = q.who; q.p3.global_position = w.global_position + Vector3(0, 1.6, 0)
			if w.rig: w.rig.upper().talk = clampf((q.e.unicode_at(mini(int(q.t * 20.0), q.e.length() - 1)) - 48) / 7.0, 0.0, 1.0) if q.e else 0.0
	duck = move_toward(duck, d, dt * (4.0 if d > duck else 1.4))
# ------------------------------------------------------------------ the radio
class Station:
	var d: Dictionary; var q: Array = []; var cur := {}; var t0 := 0.0; var n := 0; var cnt := {}
var st: Array[Station] = []; var tuned := 0; var rs: AudioStreamPlayer; var rt: AudioStreamPlayer; var air := false; var from: Vehicle; var lens := {}; var text := {}; var show_t := -1.0; var shift := 0.0
func _now() -> float: return Time.get_ticks_msec() * 0.001 + shift
func _radio_init() -> void:
	var f := FileAccess.open("res://audio/radio.json", FileAccess.READ); text = JSON.parse_string(f.get_as_text()) if f else {}
	rs = AudioStreamPlayer.new(); rs.bus = "Radio"; add_child(rs); rt = AudioStreamPlayer.new(); rt.bus = "Radio"; add_child(rt); score = AudioStreamPlayer.new(); score.bus = "Score"; score.volume_db = -60.0; add_child(score); spot_ = _p3("Music"); spot_.attenuation_filter_cutoff_hz = 900.0; spot_.unit_size = 3.0; spot_.max_distance = 34.0; spot_.volume_db = -60.0
	for d in STN: var s := Station.new(); s.d = d; s.n = randi() % 7; s.cnt = {"id": randi() % 3, "chat": randi() % 4, "ad": randi() % 9}; s.cur = _next(s); s.t0 = _now() - randf() * minf(float(s.cur.len), 70.0); st.append(s)
func _song_len(n: String) -> float:
	if not lens.has(n): var p := "res://audio/music/%s.ogg" % n; lens[n] = (load(p) as AudioStream).get_length() if ResourceLoader.exists(p) else 30.0
	return lens[n]
func _pickc(s: Station, key: String, slot: String) -> String:
	var L = text.get(key); var n: int = L.size() if L is Array else 0
	if n == 0: return ""
	var i: int = int(s.cnt.get(slot, 0)) % n; s.cnt[slot] = int(s.cnt.get(slot, 0)) + 1; var c := "%s_%d" % [key, i]; return c if idx.has(c) or idx.is_empty() else ""
func _talk(c: String) -> Dictionary: return {kind = "talk", clip = c, len = float(idx[c][3]) + 0.35} if idx.has(c) else {}
## What comes next on this station: songs with a voice over the intro, chat, adverts, weather and news
func _next(s: Station) -> Dictionary:
	while s.q.size(): var a: Dictionary = s.q.pop_front(); if a.size(): return a
	var id: String = s.d.id; var k := s.n % 6; s.n += 1; var e := {}
	if k in [1, 4]: e = _talk(_pickc(s, id + "_chat", "chat"))
	elif k == 3:
		var pell: bool = Game.story != null and Game.story.stage < 9 and randf() < 0.3; e = _talk(_pickc(s, "ad_pell", "pell") if pell and text.get("ad_pell") is Array else _pickc(s, "ad", "ad"))
	if id == "undertow" and k == 1 and Game.sky and randf() < 0.6: e = _talk(_pickc(s, "wx_rain" if Game.sky.rain > 0.2 else ("wx_fog" if Game.sky.fog_k > 1.6 else "wx_clear"), "wx"))
	if e.size(): s.q.append(_song(s, "")); return e
	return _song(s, _pickc(s, id + "_id", "id") if k % 2 == 0 else "")
func _song(s: Station, over: String) -> Dictionary:
	var i: int = int(s.cnt.get("song", randi() % 3)) + 1; s.cnt["song"] = i; var q: Array = s.d.songs[i % 3]; return {kind = "song", file = q[0], title = q[1], by = q[2], over = over, len = _song_len(q[0]) - 0.6}
func headline(i: int) -> void:
	if st.is_empty() or i < 0: return
	st[0].q.push_front(_talk("news_%d" % i)); st[0].q.push_front(_talk(_pickc(st[0], "news_in", "news_in")))
## Undertow talks about what you just did
func after(i: int) -> void: if st.size(): st[0].q.push_front(_talk("after_%d" % i))
func now_playing() -> Array: return ["Radio off", ""] if tuned < 0 else [st[tuned].d.n + " " + st[tuned].d.f, (st[tuned].cur.get("title", "") + "  " + st[tuned].cur.get("by", "")) if st[tuned].cur.kind == "song" else "On air"]
func _sync(s: Station) -> void:
	var g := 0
	while _now() - s.t0 > float(s.cur.len) and g < 80: s.t0 += float(s.cur.len); s.cur = _next(s); g += 1
	if g >= 80: s.t0 = _now()
func _play(s: Station) -> void:
	rs.stop(); rt.stop(); var o := maxf(_now() - s.t0, 0.0); var c := s.cur
	if c.kind == "song":
		rs.stream = load("res://audio/music/%s.ogg" % c.file); rs.play(minf(o, float(c.len)))
		if c.over and idx.has(c.over) and o < float(idx[c.over][3]) + 0.6: rt.stream = _clip(c.over); rt.play(maxf(o - 0.6, 0.0))
	elif idx.has(c.clip): rt.stream = _clip(c.clip); rt.play(o)
func tune(i: int, quiet := false) -> void:
	tuned = i; rs.stop(); rt.stop()
	if not quiet: ui_static()
	if i >= 0: _sync(st[i]); _play(st[i])
	if Game.hud: var q := now_playing(); Game.hud.toast(q[0] + ("  ·  " + q[1] if q[1] else ""), "radio")
func ui_static() -> void: var b := flat[4]; b.stream = lib.get("static"); b.volume_db = -15.0; b.play()
func _radio(dt: float) -> void:
	var P: Player = Game.player; var sit: bool = P != null and P.seated() and P.car != null and not P.car.dead and P.car.kind != "bike"; var k := 0.0
	if sit:
		if not air or from != P.car: from = P.car; air = true; show_t = 1.1; if tuned >= 0: _sync(st[tuned]); _play(st[tuned])
		if P.input.take("radio"): tune(tuned + 1 if tuned + 1 < st.size() else -1)
		k = 1.0
	elif air and (not is_instance_valid(from) or from.dead or not from.engine or from.global_position.distance_to(_ear()) > 32.0): air = false; rs.stop(); rt.stop()
	elif air: k = 1.0 / (1.0 + from.global_position.distance_to(_ear()) * 0.22)
	if show_t > 0.0: show_t -= dt; if show_t <= 0.0 and Game.hud and air and tuned >= 0: var q := now_playing(); Game.hud.toast(q[0] + "  ·  " + q[1], "radio")
	var ri := AudioServer.get_bus_index("Radio"); var far := air and not sit
	if AudioServer.is_bus_effect_enabled(ri, 0) != far: AudioServer.set_bus_effect_enabled(ri, 0, far)
	var pan: AudioEffectPanner = AudioServer.get_bus_effect(ri, 1); pan.pan = clampf((from.global_position - _ear()).normalized().dot(Game.cam.global_basis.x), -0.8, 0.8) if far else 0.0
	if not air or tuned < 0: return
	var s := st[tuned]
	if _now() - s.t0 > float(s.cur.len): _sync(s); _play(s)
	var over: bool = rt.playing and s.cur.kind == "song"; var base := linear_to_db(maxf(k, 0.001)) - 6.0 - duck * 9.0 - (6.0 if Game.paused else 0.0); rs.volume_db = lerpf(rs.volume_db, base - (9.0 if over else 0.0), 1.0 - exp(-dt * 6.0)); rt.volume_db = base + 3.0
# ------------------------------------------------------------------ score, and music that belongs to a place
var score: AudioStreamPlayer; var title_on := false; var mood := ""; var spot_: AudioStreamPlayer3D; var spots := []; var spot_i := -1; var spot_t := 0.0
func theme(on_: bool) -> void: title_on = on_
func _score(dt: float) -> void:
	var L: Law = Game.law; var hot: bool = L != null and L.level >= 3 and not L.searching and not (air and tuned >= 0) and Game.player.state != Player.DEADS; var want := "theme" if title_on else ("chase" if hot else "")
	if want == "" and Game.story and not (air and tuned >= 0) and Game.story.packs.any(func(K: Pack) -> bool: return K.alive() > 0): want = "chase"
	if want != mood and want != "" and score.volume_db < -45.0: mood = want; var s: AudioStreamOggVorbis = load("res://audio/music/%s.ogg" % want); s.loop = true; score.stream = s; score.play()
	var to := -60.0 if want == "" or want != mood else (-4.0 if want == "theme" else -9.0) - duck * 8.0; score.volume_db = move_toward(score.volume_db, to, dt * (30.0 if to > score.volume_db else 18.0))
	if score.volume_db <= -59.0 and score.playing and want == "": score.stop(); mood = ""
	spot_t -= dt
	if spot_t > 0.0 or Game.nav == null: spot_.volume_db = move_toward(spot_.volume_db, -4.0 if spot_i >= 0 and not (air and tuned >= 0) and not title_on else -60.0, dt * 24.0); return
	spot_t = 0.8
	if spots.is_empty():
		if Game.nav.pois.is_empty(): Game.nav._pois()
		for q in [["Calloway Tow & Salvage", 0, 0], ["Night Heron Club", 1, 1], ["Strand Arcade", 1, 0], ["The Gull & Anchor", 2, 1], ["Noodle Pier", 3, 0], ["Osei's Kitchen", 3, 1], ["Copperline Coffee", 4, 0], ["Radio Undertow", 0, 1], ["Fathom Gym", 1, 2]]:
			for p in Game.nav.pois: if p.name == q[0] and not (Game.rooms and Game.rooms.serves(p)): spots.append([p.pos + Vector3(0, 1.8, 0), STN[q[1]].songs[q[2]][0]]); break
	var e := _ear(); var j := -1
	for i in spots.size(): if (spots[i][0] as Vector3).distance_to(e) < 34.0: j = i; break
	if j != spot_i and j >= 0: var s: AudioStreamOggVorbis = load("res://audio/music/%s.ogg" % spots[j][1]); spot_.stream = s; spot_.global_position = spots[j][0]; spot_.play(randf() * s.get_length())
	elif j >= 0 and not spot_.playing: spot_.play()
	spot_i = j
# ------------------------------------------------------------------ every frame
func _process(dt: float) -> void:
	if Game.player == null or Game.world == null or not Game.main.ready_: return
	dt = minf(dt, 0.1); grunt_t -= dt; _voices(dt); _radio(dt); _score(dt)
	if not get_tree().paused: _cars(dt); _places(dt); _feet()
	var hurt: float = clampf(1.0 - Game.player.hp / maxf(Game.player.max_hp, 1.0) * 4.0, 0.0, 0.75) if Game.player.state not in [Player.DEADS] else 0.9
	stun = move_toward(stun, 0.0, dt * 0.45); var m := maxf(stun, maxf(hurt, 0.55 if Game.paused else 0.0)); var tgt := 20000.0 * pow(0.035, m); lowp.cutoff_hz = lerpf(lowp.cutoff_hz, tgt, 1.0 - exp(-dt * 9.0)); var act := lowp.cutoff_hz < 17000.0
	if AudioServer.is_bus_effect_enabled(0, 0) != act: AudioServer.set_bus_effect_enabled(0, 0, act)
