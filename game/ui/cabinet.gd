class_name Cabinet extends Control
## Tide Runner, the machine in every arcade of Port Maren: one boat, five lanes, a sea full of things to hit. Tap left or right (or the arrow keys).
const LANES := 5; const ROWS := 11.0
var S: Control; var done: Callable; var rows: Array = []; var lane := 2; var x := 2.0; var y := 0.0; var score := 0; var over := false; var t := 0.0; var v := 4.2; var flash := 0.0; var free_ := 2; var wake: Array = []; var bits: Array = []; var start := 1.2; var run := 0.0
func _init(s: Control, d: Callable) -> void: S = s; done = d; mouse_filter = MOUSE_FILTER_STOP; focus_mode = FOCUS_ALL
func _ready() -> void: set_anchors_and_offsets_preset(PRESET_FULL_RECT); grab_focus.call_deferred(); _new()
func _new() -> void: rows.clear(); lane = 2; x = 2.0; y = 0.0; score = 0; over = false; v = 4.2; free_ = 2; start = 1.2; bits.clear()
func _process(dt: float) -> void:
	t += dt; flash = maxf(flash - dt * 2.0, 0.0); x = lerpf(x, float(lane), 1.0 - exp(-16.0 * dt)); start -= dt
	for b in bits: b[0] += b[1] * dt; b[1].y += 9.0 * dt; b[2] -= dt
	bits = bits.filter(func(b): return b[2] > 0.0)
	if not over and start < 0.0:
		y += v * dt; run += v * dt
		while y >= 1.0:
			y -= 1.0; for r in rows: r.y += 1
			_row()
			for r in rows: if r.y == int(ROWS) - 1 and not r.done: r.done = true; score += 1; v = 4.2 + minf(score * 0.045, 7.5)
			rows = rows.filter(func(r): return r.y < int(ROWS) + 1)
		var at := ROWS - 2.0
		for r in rows:
			var ry: float = r.y + y; if absf(ry - at) > 0.62: continue
			for i in LANES:
				if r.k[i] == 0 or absf(x - i) > 0.62: continue
				if r.k[i] == 4:
					r.k[i] = 0; score += 3; flash = 0.5
					if Game.audio: Game.audio.ui("pickup")
				else: _crash(); break
	queue_redraw()
## A new line at the horizon, always with a way through that can be reached from the last one
func _row() -> void:
	free_ = clampi(free_ + randi_range(-1, 1), 0, LANES - 1); var k := [0, 0, 0, 0, 0]; var n := rows.size()
	if n % 2 == 0:
		for i in LANES: if i != free_ and randf() < minf(0.34 + score * 0.0022, 0.62): k[i] = 1 + randi() % 3
	if randf() < 0.16 and k[free_] == 0: k[free_] = 4
	rows.push_front({y = 0, k = k, done = false})
func _crash() -> void:
	over = true; flash = 1.0; for i in 26: bits.append([Vector2(x, ROWS - 2.0), Vector2(randf_range(-4, 4), randf_range(-7, -1)), randf_range(0.5, 1.3), randi() % 3])
	if Game.audio: Game.audio.ui("no")
	done.call(score)
func _step(d: int) -> void: if not over: lane = clampi(lane + d, 0, LANES - 1); if Game.audio: Game.audio.ui("move")
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT or e is InputEventScreenTouch and e.pressed: _tap(e.position); accept_event()
func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.is_echo(): return
	if e.is_action_pressed("ui_left"): _step(-1)
	elif e.is_action_pressed("ui_right"): _step(1)
	elif over and e.is_action_pressed("ui_accept"): _again()
func _tap(p: Vector2) -> void:
	if Rect2(size.x - 90, 10, 80, 70).has_point(p): S.back(); return
	if over and t > 0.4:
		if p.y > size.y * 0.52 and p.x < size.x * 0.5: _again()
		elif p.y > size.y * 0.52: S.back()
		return
	_step(-1 if p.x < size.x * 0.5 else 1)
func _again() -> void: if Game.econ.pay(1, "Arcade", "other"): _new()
func _draw() -> void:
	var H := size.y; var w := H * 0.62; var o := Vector2((size.x - w) * 0.5, 0); var c := w / (LANES + 0.6); var rh := (H - 96.0) / ROWS; draw_rect(Rect2(Vector2.ZERO, size), Color("#07090d")); draw_rect(Rect2(o - Vector2(26, 0), Vector2(w + 52, H)), Color("#1a1420")); draw_rect(Rect2(o, Vector2(w, H)), Color("#082436"))
	for i in 34: var q := fposmod(i * 0.619 + t * 0.02, 1.0); var yy := 84.0 + fposmod(i * 57.0 + run * rh, H - 84.0); draw_rect(Rect2(o + Vector2(q * (w - 34), yy - 0.0), Vector2(16 + (i % 3) * 9, 3)), Color("#1d5a74", 0.75))
	for r in rows:
		for i in LANES:
			if r.k[i] == 0: continue
			var p := o + Vector2((i + 0.8) * c, 84.0 + (r.y + y + 0.5) * rh); var u := minf(c, rh) * 0.40
			match int(r.k[i]):
				1: draw_colored_polygon(PackedVector2Array([p + Vector2(-u, u * 0.7), p + Vector2(-u * 0.7, -u * 0.3), p + Vector2(-u * 0.1, -u * 0.9), p + Vector2(u * 0.6, -u * 0.4), p + Vector2(u, u * 0.7)]), Color("#6d6a74")); draw_rect(Rect2(p + Vector2(-u * 1.1, u * 0.7), Vector2(u * 2.2, 4)), Color("#cfe6ea", 0.8))
				2: draw_rect(Rect2(p + Vector2(-u * 0.4, -u * 0.8), Vector2(u * 0.8, u * 1.4)), Color("#d1492e")); draw_rect(Rect2(p + Vector2(-u * 0.4, -u * 0.35), Vector2(u * 0.8, u * 0.35)), Color("#e8e2d0")); draw_circle(p + Vector2(0, -u), u * 0.22, Color("#ffd35a") if fposmod(t + i, 0.8) < 0.4 else Color("#7a5a20"))
				3: draw_rect(Rect2(p + Vector2(-u, -u * 0.1), Vector2(u * 2.0, u * 0.7)), Color("#2f3f8a")); draw_rect(Rect2(p + Vector2(-u * 0.6, -u * 0.75), Vector2(u * 0.9, u * 0.65)), Color("#e8e2d0")); draw_rect(Rect2(p + Vector2(u * 0.4, -u * 0.9), Vector2(u * 0.3, u * 0.8)), Color("#d1492e"))
				4: draw_circle(p, u * 0.55, Color("#48d6a0")); draw_circle(p + Vector2(-u * 0.18, -u * 0.18), u * 0.16, Color.WHITE)
	var b := o + Vector2((x + 0.8) * c, 84.0 + (ROWS - 1.5) * rh); var k := minf(c, rh) * 0.46; var lean := (float(lane) - x) * k * 0.5
	if not over: draw_colored_polygon(PackedVector2Array([b + Vector2(lean, -k * 1.25), b + Vector2(k * 0.55, -k * 0.2), b + Vector2(k * 0.45, k * 0.9), b + Vector2(-k * 0.45, k * 0.9), b + Vector2(-k * 0.55, -k * 0.2)]), Color("#f0c14a")); draw_rect(Rect2(b + Vector2(-k * 0.25, -k * 0.1), Vector2(k * 0.5, k * 0.6)), Color("#e8e2d0")); draw_rect(Rect2(b + Vector2(-k * 0.7, k * 0.95), Vector2(k * 1.4, 4 + 3 * sin(t * 30.0))), Color("#cfe6ea", 0.8))
	for q in bits: draw_rect(Rect2(o + Vector2((q[0].x + 0.8) * c, 84.0 + (q[0].y + 0.5) * rh), Vector2(8, 8)), [Color("#f0c14a"), Color("#e8e2d0"), Color("#d1492e")][q[3]])
	draw_rect(Rect2(o, Vector2(w, 80)), Color("#2b0f2f")); _t("TIDE RUNNER", o + Vector2(0, 50), 40, Color("#ffcf4a"), w, UI.stencil); _t("%04d" % score, o + Vector2(16, 116), 30, UI.SALT, w - 32, UI.bold, HORIZONTAL_ALIGNMENT_RIGHT); _t("BEST %d" % maxi(int(Game.econ.perk("best")), score), o + Vector2(16, 116), 22, Color(UI.SALT, 0.6), w - 32, UI.bold, HORIZONTAL_ALIGNMENT_LEFT)
	if start > 0.0 and not over: _t("GET READY", o + Vector2(0, H * 0.45), 44, UI.SALT, w, UI.stencil)
	if over: draw_rect(Rect2(o + Vector2(0, H * 0.28), Vector2(w, H * 0.44)), Color(0, 0, 0, 0.72)); _t("SUNK", o + Vector2(0, H * 0.40), 64, Color("#d1492e"), w, UI.stencil); _t("%d points" % score, o + Vector2(0, H * 0.48), 30, UI.SALT, w, UI.bold); _t("AGAIN $1", o + Vector2(0, H * 0.62), 30, Color("#48d6a0"), w * 0.5, UI.bold); _t("LEAVE", o + Vector2(w * 0.5, H * 0.62), 30, UI.BRASS, w * 0.5, UI.bold)
	for i in range(0, int(H), 4): draw_rect(Rect2(o + Vector2(0, i), Vector2(w, 1)), Color(0, 0, 0, 0.18))
	if flash > 0.0: draw_rect(Rect2(o, Vector2(w, H)), Color(Color("#48d6a0") if not over else Color.WHITE, flash * 0.25))
	_t("×", Vector2(size.x - 80, 62), 54, Color(UI.SALT, 0.7), 60, UI.bold)
func _t(s: String, p: Vector2, n: int, col: Color, w: float, f: Font, al := HORIZONTAL_ALIGNMENT_CENTER) -> void: draw_string(f, p, s, al, w, n, col)
