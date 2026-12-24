class_name GunWheel extends Control
## Weapon ring: drag towards one, or tap it. Time slows while it is open.
var P: Player; var L: Array = []; var at := -1; var done := Callable(); var t := 0.0; var held := false
func _init(cb: Callable) -> void:
	P = Game.player; done = cb; set_anchors_and_offsets_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; process_mode = Node.PROCESS_MODE_ALWAYS; L = Arms.ORDER.filter(func(x): return P.guns.has(x)); at = L.find(P.gun)
	if Game.econ and Game.econ.meds > 0: L.append("medkit")
func _spot(i: int) -> Vector2: var a := -PI * 0.5 + TAU * i / maxi(L.size(), 1); return size * 0.5 + Vector2(cos(a) * 1.32, sin(a)) * minf(size.y * 0.33, 236.0)
func _near(p: Vector2) -> int:
	var b := -1; var bd := 1e9; var v := p - size * 0.5; if v.length() < 44.0: return at
	for i in L.size(): var d := absf(angle_difference(v.angle(), (_spot(i) - size * 0.5).angle())); if d < bd: bd = d; b = i
	return b
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion: at = _near(e.position)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed: at = _near(e.position); _go()
	elif e.is_action_pressed("ui_right") or e.is_action_pressed("ui_down"): at = posmod(at + 1, L.size()); accept_event()
	elif e.is_action_pressed("ui_left") or e.is_action_pressed("ui_up"): at = posmod(at - 1, L.size()); accept_event()
	elif e.is_action_pressed("ui_accept"): accept_event(); _go()
func _process(dt: float) -> void:
	t += dt; var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)); if j.length() > 0.5: at = _near(size * 0.5 + j * 200.0); held = true
	elif held and j.length() < 0.2: held = false; _go()
	queue_redraw()
func _go() -> void: if at >= 0 and at < L.size(): done.call(L[at])
func _draw() -> void:
	var o := size * 0.5; var k := ease(clampf(t * 7.0, 0, 1), 0.4); draw_rect(Rect2(Vector2.ZERO, size), Color(UI.INK, 0.55 * k))
	for i in L.size():
		var n: String = L[i]; var on := i == at; var c := o + (_spot(i) - o) * k; var r := Rect2(c - Vector2(80, 44), Vector2(160, 88)); UI.slab(self, r, 14, Color(UI.SALT, 0.93) if on else Color(UI.INK, 0.80), UI.BRASS if n == P.gun else Color(UI.SALT, 0.2))
		if n == "fist": UI.icon(self, "fist", c - Vector2(0, 8), 50, UI.INK if on else UI.SALT)
		else: draw_texture_rect_region(UI.arms, Rect2(c - Vector2(62, 40), Vector2(124, 62)), UI.arm_cell(n))
		var I: Dictionary = Arms.INFO.get(n, {}); if int(I.get("mag", 0)) > 0: var g: Dictionary = P.guns[n]; UI.text(self, r.end - Vector2(9, 9), str(g.mag + g.ammo if I.kind != "throw" else g.ammo), 18, UI.INK if on else UI.BRASS, 2, UI.bold, 0.0)
		elif n == "medkit": UI.text(self, r.end - Vector2(9, 9), str(Game.econ.meds), 18, UI.INK if on else UI.BRASS, 2, UI.bold, 0.0)
	if at >= 0 and at < L.size():
		var n: String = L[at]; var I: Dictionary = Arms.INFO.get(n, {}); UI.text(self, o + Vector2(0, 2), I.get("label", "Medkit").to_upper(), 34, UI.SALT, 1, UI.stencil); if I.get("kind", "") in ["gun", "rocket"]: UI.text(self, o + Vector2(0, 32), "%d loaded, %d spare" % [P.guns[n].mag, P.guns[n].ammo], 20, UI.DIM, 1)
		elif n == "medkit": UI.text(self, o + Vector2(0, 32), "Patch yourself up", 20, UI.DIM, 1)
