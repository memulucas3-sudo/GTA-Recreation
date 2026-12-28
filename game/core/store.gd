class_name Store
## Settings and saved games, kept in user://
static var set_ := {quality = 2, scale = 0.85, bright = 1.0, auto = 0, crowd = 1.0, fps = 1, showfps = 0, sfx = 0.9, music = 0.7, voice = 1.0, subs = 1, sens = 1.0, invert = 0, steer = 0, btn = 1.0, btna = 0.8, lefty = 0, assist = 1, haptic = 1, shake = 1, hard = 1, blood = 1}; static var boot := ""; static var report := ""; static var pending := {}; static var kept: Array[Resource] = []
static func read() -> void:
	if FileAccess.file_exists("user://settings.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://settings.json")); if d is Dictionary: set_.merge(d, true)
	if OS.has_feature("mobile") and not set_.has("chip"):                    # the first start on this phone, or settings from before 0.6.2 that nobody has touched
		if not FileAccess.file_exists("user://settings.json") or (int(set_.quality) == 1 and int(set_.auto) == 1 and absf(float(set_.scale) - 0.85) < 0.01): fit()
		set_.chip = RenderingServer.get_video_adapter_name()
## Quality and sharpness that suit this phone's graphics chip; from there the game adjusts itself
static func fit() -> void: var a := preload("res://core/chip.gd").first(RenderingServer.get_video_adapter_name(), DisplayServer.screen_get_size()); set_.quality = a[0]; set_.scale = a[1]; set_.auto = 1; set_.erase("found")
static func jot() -> void: var f := FileAccess.open("user://settings.json", FileAccess.WRITE); if f: f.store_string(JSON.stringify(set_))
static func apply(write := true) -> void:
	var s := set_; if write: jot()
	var P: Player = Game.player; if P == null: return
	P.input.sens = float(s.sens); P.input.invert = int(s.invert) == 1; P.auto_aim = int(s.assist) == 1; Engine.max_fps = [30, 60, 0][int(s.fps)]
	if Game.hud: var p: TouchPad = Game.hud.pad; p.scale_ = float(s.btn); p.alpha = float(s.btna); p.lefty = int(s.lefty) == 1; p.steer_mode = int(s.steer); p.btns.clear(); Game.hud.haptic = int(s.haptic) == 1; Game.hud.subs_on = int(s.subs) > 0; Game.hud.text_k = 1.3 if int(s.subs) == 2 else 1.0
	if Game.cam: Game.cam.shake_k = float(s.shake)
	Rig.gore = int(s.get("blood", 1)) > 0
	if Game.fx: Game.fx.gore_k = [0.0, 1.0, 1.7][int(s.get("blood", 1))]
	if Game.law: Game.law.hard = [0.25, 0.42, 0.7][int(s.hard)]
	if Game.audio and Game.audio.has_method("volumes"): Game.audio.volumes(float(s.sfx), float(s.music), float(s.voice))
	Quality.apply(int(s.quality), float(s.scale), float(s.crowd))
	if Game.world and Game.world.sky: Game.world.sky.bright = float(s.bright)
	if Game.pace: Game.pace.reset()
static func path(i: int) -> String: return "user://save_%d.json" % i
static func peek(i: int) -> Dictionary:
	if not FileAccess.file_exists(path(i)): return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(path(i))); return d.get("head", {}) if d is Dictionary else {}
static func newest() -> int:
	var b := -1; var bt := 0
	for i in 4: if FileAccess.file_exists(path(i)): var t := FileAccess.get_modified_time(path(i)); if t > bt: bt = t; b = i
	return b
static func save(i: int) -> bool:
	var P: Player = Game.player; if P == null or P.state == Player.DEADS: return false
	var p := P.global_position; var S: SkyRig = Game.sky; var g := {}; for k in P.guns: g[k] = P.guns[k]
	var d := {v = 1, head = {who = P.who, line = "Day %d, %02d:%02d   %s" % [S.day, int(S.hour), int(fmod(S.hour, 1.0) * 60), Nav.area(p)], cash = UI.money(Game.econ.cash + Game.econ.bank)}, who = P.who, pos = [p.x, p.y, p.z], yaw = P.yaw, hp = P.hp, armor = P.armor, guns = g, gun = P.gun, stats = P.stats, hour = S.hour, day = S.day, rain = S.rain_target, sky = Game.weather.save(), econ = Game.econ.save(), story = Game.story.save() if Game.story and Game.story.has_method("save") else {},
		town = Marshalls.raw_to_base64(var_to_bytes([Game.rooms.save() if Game.rooms else {}, Game.crowd.save()]))}
	var f := FileAccess.open(path(i), FileAccess.WRITE); if f == null: return false
	f.store_string(JSON.stringify(d)); return true
static func load_(i: int) -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string(path(i))) if FileAccess.file_exists(path(i)) else null; if not d is Dictionary: return
	pending = d; boot = "load"; again()
## Build the world anew behind the loading screen
static func again() -> void:
	if Game.story: Game.story.menu = false          # the film behind the title ends before its people go
	var t: SceneTree = Game.get_tree(); t.paused = false; Engine.time_scale = 1.0; if DisplayServer.get_name() != "headless" and boot != "test": Boot.up(t); await t.process_frame; await t.process_frame
	t.reload_current_scene()
## Put a loaded game back together (called by main once the world stands)
static func restore() -> void:
	var d := pending; pending = {}; if d.is_empty(): return
	var P: Player = Game.player; P.who = d.who; Game.sky.hour = d.hour; Game.sky.day = int(d.day); Game.weather.restore(d.get("sky")); Game.econ.restore(d.econ); P.dress(Game.hud.screens.shops.current_look()); P.guns = {}
	for k in d.guns: P.guns[k] = {ammo = int(d.guns[k].ammo), mag = int(d.guns[k].mag)}
	if not P.guns.has("fist"): P.guns["fist"] = {ammo = 0, mag = 0}
	P.gun = "fist"; Game.hud.screens.shops.fitness(); P.hp = maxf(d.hp, 20.0); P.armor = d.armor; P.stats.merge(d.stats, true); if Game.story and Game.story.has_method("restore"): Game.story.restore(d.get("story", {}))
	var tw = bytes_to_var(Marshalls.base64_to_raw(d.town)) if d.has("town") else null
	if tw is Array and tw.size() == 2 and Game.rooms: Game.rooms.restore(tw[0]); Game.crowd.restore(tw[1])
