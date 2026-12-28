class_name TouchPad extends Control
## Touch controls: a floating stick on the left, looking around on the right, buttons that change with what you are doing.
var c: Controls; var hud; var fingers := {}; var btns := {}; var scale_ := 1.0; var alpha := 0.8; var lefty := false; var steer_mode := 0; var look_k := 1.0; var aim_on := false; var run_on := false; var _late := []; var _mode := ""; var _t := 0.0; var near := false; var stick := Vector2.ZERO; var hold_gun := 0.0
const R0 := 78.0
class B:
	var n: String; var p: Vector2; var r := 40.0; var ic := ""; var on := true; var down := false; var press := 0.0; var label := ""; var tall := 0.0; var a := 1.0
func _init(h, ctl: Controls) -> void: hud = h; c = ctl; set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
func b(n: String, x: float, y: float, r: float, ic: String, tall := 0.0) -> void:
	var o: B = btns[n] if btns.has(n) else B.new(); o.n = n; var m: Vector4 = hud.margin; var W := size.x; var k := scale_; var px := (W - m.z + x * k) if x < 0 else m.x + x * k
	o.p = Vector2(W - px if lefty else px, size.y - m.w + y * k if y < 0 else m.y + y * k); o.r = r * k; o.ic = ic; o.tall = tall * k; btns[n] = o
func layout() -> void:
	btns.clear(); var P: Player = Game.player
	if P.state in [Player.CAR, Player.RIDE]:
		_mode = "car"; b("gas", -92, -118, 62, "gas", 22); b("brake", -232, -92, 54, "brake"); b("hand", -226, -212, 38, "hand"); b("car", -60, -262, 36, "exit"); b("horn", 58, -330, 32, "horn"); b("cam", -60, -350, 30, "cam"); b("lights", -138, -290, 28, "lights"); b("fire", -330, -168, 44, "fire")
		if P.car and P.car.kind in ["police", "ambulance"]: b("siren", 132, -350, 30, "siren")
		if steer_mode == 1: b("left", 88, -104, 62, "left"); b("right", 236, -104, 62, "right")
	else:
		_mode = "foot"; b("fire", -176, -158, 62, "fire"); b("jump", -70, -84, 44, "jump"); b("aim", -66, -200, 42, "aim"); b("run", -196, -52, 34, "run"); b("crouch", -292, -76, 33, "crouch"); b("reload", -166, -270, 31, "reload"); b("car", -62, -312, 42, "car")
	c.t_down.clear()
func _process(dt: float) -> void:
	var on: bool = c.touch and hud.playing(); visible = on
	if not on:
		if fingers.size(): fingers.clear(); _zero()
		return
	_t += dt; var P: Player = Game.player; var m := "car" if P.state in [Player.CAR, Player.RIDE] else "foot"
	if m != _mode or btns.is_empty(): layout(); run_on = false; aim_on = false
	if _t > 0.2: _t = 0.0; near = P.state == Player.FOOT and P.nearest_car() != null
	if m == "foot":
		var gun: bool = P.gun_out(); btns.car.on = near; var lob: bool = P.gun in ["grenade", "molotov"]; btns.aim.on = gun or lob or P.in_fight() or P.guard; btns.aim.ic = "aim" if gun or lob else "shield"; if btns.aim.ic == "shield": aim_on = false
		btns.reload.on = gun and P.guns[P.gun].ammo > 0 and P.guns[P.gun].mag < int(Arms.INFO[P.gun].mag); btns.fire.ic = "fire" if gun else ("fist" if P.gun == "fist" else ("wrench" if Arms.INFO[P.gun].kind == "melee" else "heat"))
		if not btns.aim.on: aim_on = false
	else: btns.fire.on = P.can_driveby() if P.has_method("can_driveby") else false; btns.horn.on = P.state == Player.CAR; btns.gas.on = P.state == Player.CAR; btns.brake.on = P.state == Player.CAR; btns.hand.on = P.state == Player.CAR
	stick = Vector2.ZERO; var push := false; var d := {}; c.held = false
	for f in fingers.values():
		if f.role == "look" or f.get("view", false): c.held = true
		match f.role:
			"move": var v: Vector2 = (f.at - f.from) / (R0 * scale_); push = v.length() > 1.45 and v.y < 0.0; stick = v.limit_length(1.0)
			"btn": d[f.name] = true
	for i in range(_late.size() - 1, -1, -1): d[_late[i][0]] = true; _late[i][1] -= dt; if _late[i][1] <= 0.0: _late.remove_at(i)
	if m == "foot":
		var s := stick; if s.length() < 0.14: s = Vector2.ZERO; run_on = false
		c.t_move = Vector2(s.x, -s.y); if push: run_on = true
		if run_on: d["run"] = true
		if aim_on: d["aim"] = true
		c.t_gas = 0.0; c.t_brake = 0.0; c.t_steer = 0.0
	else:
		c.t_move = Vector2.ZERO; c.t_gas = 1.0 if d.has("gas") else 0.0; c.t_brake = 1.0 if d.has("brake") else 0.0; var st := 0.0
		match steer_mode:
			0: st = signf(stick.x) * pow(absf(stick.x), 1.35)
			1: st = (1.0 if d.has("right") else 0.0) - (1.0 if d.has("left") else 0.0)
			2:
				var g := Input.get_gravity()
				if g == Vector3.ZERO: g = Input.get_accelerometer()
				st = clampf((g.x / 9.8) * 2.1, -1, 1); st = 0.0 if absf(st) < 0.05 else st
		c.t_steer = move_toward(c.t_steer, st, dt * (5.5 if steer_mode == 1 else 14.0))
	c.t_down = d
	for o: B in btns.values(): o.down = d.has(o.n); o.press = lerpf(o.press, 1.0 if o.down else 0.0, 1.0 - exp(-22.0 * dt)); o.a = move_toward(o.a, 1.0 if o.on else 0.0, dt * 6.0)
	queue_redraw()
func _zero() -> void: c.held = false; c.t_move = Vector2.ZERO; c.t_down = {}; c.t_gas = 0.0; c.t_brake = 0.0; c.t_steer = 0.0; run_on = false
func _input(e: InputEvent) -> void:
	if not visible: return
	if e is InputEventScreenTouch:
		if e.pressed: _press(e.index, e.position)
		else: _release(e.index)
	elif e is InputEventScreenDrag and fingers.has(e.index):
		var f: Dictionary = fingers[e.index]; f.at = e.position
		if f.role == "move":
			var v: Vector2 = f.at - f.from; var lim := R0 * scale_ * 1.7; if v.length() > lim: f.from = f.at - v.normalized() * lim
		else:
			if f.role == "btn" and not f.get("view", false): f.view = f.name in ["fire", "aim"] or f.name not in ["gas", "brake", "left", "right"] and f.at.distance_to(f.from) > 16.0          # a thumb that starts on a button and then slides turns the view as well
			if f.role == "look" or f.get("view", false): c.t_look += e.relative * 0.0050 * look_k * (1.0 + clampf(e.relative.length() / maxf(get_process_delta_time() * 60.0, 1.0) * 0.012, 0, 0.6))
func _press(i: int, p: Vector2) -> void:
	for h: Array in hud.hot: if h[0].grow(8).has_point(p): h[1].call(); return
	var best: B = null; var bd := 1e9
	for o: B in btns.values():
		if not o.on: continue
		var q: Vector2 = p - o.p; var d := 0.0
		if o.tall > 0.0: q.y = signf(q.y) * maxf(absf(q.y) - o.tall, 0.0)
		d = q.length(); if d < o.r * 1.22 and d / o.r < bd: bd = d / o.r; best = o
	if best:
		fingers[i] = {role = "btn", name = best.n, from = p, at = p, t = Time.get_ticks_msec()}; if best.n == "aim" and best.ic == "aim": aim_on = not aim_on; fingers[i].name = "aim_"
		if best.n == "run": run_on = not run_on; fingers[i].name = "run_"
		if hud.haptic: Input.vibrate_handheld(12)
		return
	var W := size.x; var left := p.x < W * 0.44 if not lefty else p.x > W * 0.56
	var free := true
	for f in fingers.values(): if f.role == "move": free = false
	fingers[i] = {role = "move" if left and p.y > size.y * 0.30 and free else "look", name = "", from = p, at = p, t = 0}          # with one thumb on the stick every other finger turns the view, wherever it lands
func _release(i: int) -> void:
	if not fingers.has(i): return
	var f: Dictionary = fingers[i]; fingers.erase(i)
	if f.role == "btn" and Time.get_ticks_msec() - int(f.t) < 60: _late.append([f.name, 0.06])
func _draw() -> void:
	var A := alpha; var k := scale_; var base := Vector2(hud.margin.x + 150 * k, size.y - hud.margin.w - 138 * k); if lefty: base.x = size.x - base.x
	var act := false; var pos := base
	for f in fingers.values(): if f.role == "move": act = true; pos = f.from
	if _mode == "foot" or steer_mode == 0:
		UI.disc(self, pos, R0 * k, Color(UI.INK, 0.16 * A)); UI.ring(self, pos, R0 * k, Color(UI.SALT, (0.42 if act else 0.20) * A))
		if _mode == "car": UI.icon(self, "left", pos - Vector2(R0 * k * 0.72, 0), 20 * k, Color(UI.SALT, 0.5 * A)); UI.icon(self, "right", pos + Vector2(R0 * k * 0.72, 0), 20 * k, Color(UI.SALT, 0.5 * A))
		elif run_on: draw_arc(pos, R0 * k * 1.12, -PI * 0.75, -PI * 0.25, 20, Color(UI.BRASS, 0.9 * A), 4.0, true)
		UI.disc(self, pos + stick * R0 * k * 0.8, 31 * k, Color(UI.SALT, (0.62 if act else 0.26) * A))
	for o: B in btns.values():
		if o.a < 0.02: continue
		var hot: float = o.press; var col := UI.SALT; var a: float = o.a * A; if o.n == "aim" and aim_on or o.n == "run" and run_on: hot = 1.0
		var r: float = o.r * (1.0 - o.press * 0.06); var bg := Color(UI.INK, 0.42 * a).lerp(Color(UI.SALT, 0.85 * a), hot)
		if o.tall > 0.0: UI.stadium(self, o.p, r * 0.80, o.tall, 0, bg); UI.stadium(self, o.p, r * 0.80, o.tall, 1, Color(col, 0.55 * a))
		else: UI.disc(self, o.p, r, bg); UI.ring(self, o.p, r, Color(col, 0.55 * a))
		UI.icon(self, o.ic, o.p, r * (1.05 if o.tall <= 0 else 1.3), Color(col, a).lerp(Color(UI.INK, a), hot))
