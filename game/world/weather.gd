class_name Weather extends Node
## What the sky does. Fronts of a few hours follow one another, fitting the region and the time of day: rain and sea mist on the coast, grey skies and
## morning fog in the north, clear heat and blown dust in the desert. The sky rig turns the wishes of the front into light, clouds, wet streets and haze.
## cover = clouds, rain = strength of the rain, fog = haze, wind = extra gusts, dust = sand in the air, bolt = seconds between two flashes (0 = none)
const KIND := {
	"clear": {cover = 0.14, rain = 0.0, fog = 0.85, wind = 0.0, dust = 0.0, bolt = 0.0},
	"fair": {cover = 0.35, rain = 0.0, fog = 1.0, wind = 0.0, dust = 0.0, bolt = 0.0},
	"cloudy": {cover = 0.55, rain = 0.0, fog = 1.15, wind = 0.15, dust = 0.0, bolt = 0.0},
	"overcast": {cover = 0.80, rain = 0.0, fog = 1.35, wind = 0.1, dust = 0.0, bolt = 0.0},
	"drizzle": {cover = 0.84, rain = 0.30, fog = 1.75, wind = 0.1, dust = 0.0, bolt = 0.0},
	"rain": {cover = 0.90, rain = 0.68, fog = 1.5, wind = 0.3, dust = 0.0, bolt = 0.0},
	"storm": {cover = 1.0, rain = 1.0, fog = 1.7, wind = 0.75, dust = 0.0, bolt = 13.0},
	"mist": {cover = 0.46, rain = 0.0, fog = 6.5, wind = -0.3, dust = 0.0, bolt = 0.0},
	"dust": {cover = 0.24, rain = 0.0, fog = 4.0, wind = 0.95, dust = 1.0, bolt = 0.0}}
const ODDS := {
	"coast": {"clear": 3.0, "fair": 5.0, "cloudy": 2.2, "overcast": 1.3, "drizzle": 0.8, "rain": 1.2, "storm": 0.5, "mist": 0.8},
	"north": {"clear": 1.2, "fair": 3.2, "cloudy": 2.6, "overcast": 2.2, "drizzle": 1.4, "rain": 1.2, "storm": 0.3, "mist": 1.6},
	"desert": {"clear": 8.0, "fair": 3.0, "cloudy": 0.6, "storm": 0.15, "dust": 1.1},
	"land": {"clear": 2.4, "fair": 5.0, "cloudy": 2.4, "overcast": 1.2, "drizzle": 0.7, "rain": 0.9, "storm": 0.4, "mist": 0.9}}
var kind := "fair"; var left := 260.0; var next := ""; var fog := 1.0; var held := false
var _bolt := 9.0; var _again := 0.0; var _look := 0.0; var _drop := 0.0; var _sand := 0.0
static func region(p: Vector3) -> String:
	if Nav.desert(p) > 0.5: return "desert"
	if p.z < -2150.0 and p.x < 1700.0: return "north"
	return "coast" if Nav.district(p) != "" or p.z > 250.0 else "land"
## Go over to another weather. at_once = no transition (loading a game, a scene that needs it)
func turn(k: String, secs := 0.0, at_once := false) -> void:
	kind = k; left = secs if secs > 0.0 else randf_range(150.0, 390.0) * (0.6 if k in ["storm", "dust", "mist"] else 1.0); next = ""; var q: Dictionary = KIND[k]; var S: SkyRig = Game.sky
	if S == null: return
	S.cover_target = q.cover; S.rain_target = q.rain; _bolt = randf_range(3.0, 9.0)
	if at_once: S.cover = q.cover; S.rain = q.rain; S.wet = 1.0 if q.rain > 0.15 else 0.0; fog = q.fog; S.fog_k = fog; S.dust = q.dust; S.blow = q.wind; S._sky_t = 0.0
## A scene or a job can keep the weather it needs
func hold(k: String) -> void: held = true; turn(k, 1e9)
func let_go() -> void: held = false; left = randf_range(60.0, 180.0)
func save() -> Array: return [kind, left]
func restore(a) -> void: turn(a[0] if a is Array and a.size() == 2 and KIND.has(a[0]) else "fair", float(a[1]) if a is Array and a.size() == 2 else 0.0, true)
func _pick(r: String) -> String:
	var h: float = Game.sky.hour; var O: Dictionary = ODDS[r]; var sum := 0.0; var w := {}
	for k: String in O:
		var f: float = O[k]
		if k == "mist": f *= 2.6 if h > 3.0 and h < 8.6 else (1.0 if h > 20.0 or h < 3.0 else 0.0)
		if k == kind: f *= 0.45
		w[k] = f; sum += f
	var x := randf() * sum
	for k: String in w: x -= w[k]; if x <= 0.0: return k
	return "fair"
func _process(dt: float) -> void:
	var S: SkyRig = Game.sky; if S == null or Game.player == null or not Game.main.ready_: return
	if not S.fixed and not held:
		left -= dt; _look -= dt
		if _look <= 0.0:                                           # whoever drives into the desert leaves the rain behind
			_look = 4.0; var r := region(Game.player.global_position); if not ODDS[r].has(kind) and left > 12.0: left = 12.0
		if left <= 0.0:
			if next != "": turn(next)
			else:
				var n := _pick(region(Game.player.global_position))
				if absf(float(KIND[n].cover) - float(KIND[kind].cover)) > 0.42 and kind != "cloudy" and n != "cloudy" and Nav.desert(Game.player.global_position) < 0.5: turn("cloudy", randf_range(30.0, 55.0)); next = n      # it clouds over first
				else: turn(n)
	var q: Dictionary = KIND[kind]; var k := 1.0 - exp(-dt * 0.07); fog = lerpf(fog, q.fog, k); S.fog_k = fog; S.dust = lerpf(S.dust, q.dust, k); S.blow = lerpf(S.blow, q.wind, k)
	if float(q.bolt) > 0.0 and S.rain > 0.5:
		_bolt -= dt; _again -= dt
		if _again > 0.0 and _again - dt <= 0.0: S.flash = 0.75
		if _bolt <= 0.0: _bolt = randf_range(0.4, 1.8) * float(q.bolt); S.flash = 1.0; _again = randf_range(0.09, 0.22) if randf() < 0.6 else 0.0
	var X: Fx = Game.fx; if X == null or Game.paused: return
	var c: Vector3 = Game.cam_pos(); var W: CityWorld = Game.world
	if S.rain > 0.12 and X.rain.visible:                              # drops that burst on the ground
		_drop += dt * 95.0 * S.rain * X.q
		while _drop >= 1.0:
			_drop -= 1.0; var f: Vector3 = -Game.cam.global_basis.z; var a := atan2(f.x, f.z) + randf_range(-0.75, 0.75); var d := 1.6 + 11.0 * randf(); var p := c + Vector3(sin(a) * d, 0, cos(a) * d); p.y = W.height(p.x, p.z)
			if c.y - p.y < 9.0: X.emit(p + Vector3(0, 0.02, 0), Vector3(0, 0.55, 0), 0.13, 0.03, 0.10 + 0.05 * randf(), 14, X.SMOKE, Color(0.80, 0.85, 0.90, 0.34), 1.0, 0.0, 6.0)
	if S.dust > 0.15:                                               # sand drifting low over the ground
		_sand += dt * 5.0 * S.dust * X.q
		while _sand >= 1.0:
			_sand -= 1.0; var a := randf() * TAU; var d := randf_range(7.0, 34.0); var p := c + Vector3(sin(a) * d, 0, cos(a) * d); p.y = W.height(p.x, p.z) + randf_range(0.2, 1.1)
			X.emit(p, Vector3(randf_range(6.0, 10.0), 0.25, randf_range(1.0, 3.0)), randf_range(1.8, 3.0), 1.6, 4.8, 3, X.SMOKE, Color(0.86, 0.70, 0.50, 0.13 * S.dust), 1.0, 0.1, -0.05)
