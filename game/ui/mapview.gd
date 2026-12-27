class_name MapView extends Control
## The city map: drag, pinch or scroll to move and zoom, tap to set a waypoint. Shows every shop, job and property.
var hud; var c := Vector2.ZERO; var z := 0.34; var z_to := 0.34; var fing := {}; var moved := 0.0; var pinch := 0.0; var sel := {}; var items: Array = []; var t := 0.0; var on_pick := Callable()
## Names on the map: 0 = towns, seen from afar; 1 = their quarters; 2 = places in the country
const TOWNS := [["PORT MAREN", 40, 20, 0], ["ALDERMOOR", 470, -2960, 0], ["CINDER WELLS", 3290, -2060, 0], ["MERRIN COVE", 2890, 430, 0], ["NINE MILE", 2300, -400, 0], ["HARROW CROSS", 2330, -2700, 0],
	["MARL DOCKS", -985, 90, 1], ["FOUNDRY REACH", -640, -330, 1], ["OLD QUAY", -480, 180, 1], ["CROWNPOINT", 60, -60, 1], ["MIDTOWN", -40, 260, 1], ["NORTHSIDE", 120, -400, 1], ["THE STRAND", 60, 700, 1], ["FAIRLIE HEIGHTS", 860, 60, 1],
	["MINSTER CLOSE", 480, -3015, 1], ["EMBER BOULEVARD", 3300, -1960, 1], ["DRY CREEK HEIGHTS", 3590, -2010, 1], ["OLD WELLS", 2960, -1880, 1],
	["HARROW FARM", -516, -1010, 2], ["RIDGE QUARRY", 1200, -1100, 2], ["CALDER POINT", 1330, 870, 2], ["BEACON HILLS", 100, -1750, 2], ["THE VALE", 1400, -2950, 2], ["KESTREL FIELD", 840, -2300, 2], ["FELL MOUNTAINS", 3300, -3500, 2], ["CINDER BASIN", 3650, -1300, 2], ["HIGH MOOR", 2050, -1250, 2], ["TOLLAND SHORE", 1900, 420, 2], ["THE HEADLAND", 3700, 150, 2], ["NORTH STRAND", 1500, -4260, 2]]
func _init(h) -> void:
	hud = h; clip_contents = true; set_anchors_and_offsets_preset(PRESET_FULL_RECT); focus_mode = FOCUS_ALL; var p: Vector3 = Game.player.global_position; c = Vector2(p.x, p.z); process_mode = Node.PROCESS_MODE_ALWAYS
	for b in hud.blips.values(): var q: Vector3 = hud.blip_pos(b); if q != Vector3.INF: items.append({p = Vector2(q.x, q.z), ic = b.ic, c = b.c, l = b.l, big = true, solid = b.get("solid", false)})
	if Game.econ: for b in Game.econ.marks(Vector3.ZERO, 99999.0): items.append({p = Vector2(b.w.x, b.w.z), ic = b.ic, c = b.c, l = b.l, big = false, solid = false})
func w2s(p: Vector2) -> Vector2: return size * 0.5 + (p - c) * z
func s2w(p: Vector2) -> Vector2: return c + (p - size * 0.5) / z
func _process(dt: float) -> void:
	t += dt; var i: Controls = Game.player.input; var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)); if j.length() < 0.2: j = Vector2.ZERO
	var k := Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))) + j; c += k * dt * 620.0 / z; var jz := Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y); if absf(jz) > 0.2: z_to = clampf(z_to * (1.0 - jz * dt * 2.0), 0.105, 3.0)
	z = lerpf(z, z_to, 1.0 - exp(-14.0 * dt)); c = c.clamp(Vector2(-1500, -4560), Vector2(4560, 1500)); if i: i.look = Vector2.ZERO
	queue_redraw()
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: _zoom(1.16, e.position)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: _zoom(1 / 1.16, e.position)
		elif e.button_index == MOUSE_BUTTON_LEFT and not Game.player.input.touch:
			if e.pressed: fing[99] = e.position; moved = 0.0
			else: fing.erase(99); if moved < 9.0: _tap(e.position)
	elif e is InputEventMouseMotion and fing.has(99): c -= e.relative / z; moved += e.relative.length()
func _input(e: InputEvent) -> void:
	if not is_visible_in_tree(): return
	if e is InputEventScreenTouch:
		var lp: Vector2 = e.position - global_position
		if e.pressed:
			if Rect2(Vector2.ZERO, size).has_point(lp): fing[e.index] = lp; pinch = 0.0; if fing.size() == 1: moved = 0.0
		elif fing.has(e.index): fing.erase(e.index); pinch = 0.0; if fing.is_empty() and moved < 14.0: _tap(lp)
	elif e is InputEventScreenDrag and fing.has(e.index):
		fing[e.index] = e.position - global_position; moved += e.relative.length()
		if fing.size() == 1: c -= e.relative / z
		elif fing.size() == 2:
			var v: Array = fing.values(); var d: float = v[0].distance_to(v[1])
			if pinch > 0.0: _zoom(d / pinch, (v[0] + v[1]) * 0.5); z = z_to
			pinch = d; c -= e.relative * 0.5 / z
func _zoom(k: float, at: Vector2) -> void: var w := s2w(at); z_to = clampf(z_to * k, 0.105, 3.0); z = z_to; c = w - (at - size * 0.5) / z
func _tap(p: Vector2) -> void:
	var b := {}; var bd := 26.0
	for q in items: var d := w2s(q.p).distance_to(p) if q.big or z >= 0.24 else 99.0; if d < bd: bd = d; b = q
	sel = b; var w: Vector2 = b.p if b.size() else s2w(p); if on_pick.is_valid(): on_pick.call(w, b)
## District names step up or down a little so that no symbol sits on them
func _clear(p: Vector2, w: float, fs: int, at: Array[Vector2]) -> Vector2:
	var best := p; var bs := 1e9
	for d: Vector2 in [Vector2.ZERO, Vector2(0, -16), Vector2(0, 16), Vector2(0, -30), Vector2(0, 30), Vector2(0, -44), Vector2(0, 44), Vector2(-34, 0), Vector2(34, 0), Vector2(-34, -24), Vector2(34, 24), Vector2(34, -24), Vector2(-34, 24)]:
		var r := Rect2(p.x + d.x - w * 0.5, p.y + d.y - fs * 0.78, w, fs * 0.82).grow(9.0); var s := d.length() * 0.012; for q in at: if r.has_point(q): s += 1.0
		if s < bs: bs = s; best = p + d
	return best
func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("34505e")); draw_set_transform(size * 0.5 - c * z, 0, Vector2(z, z)); draw_texture_rect(hud.map2, Rect2(-1536, -4608, 6144, 6144), false); draw_texture_rect(hud.map, Rect2(-1536, -1536, 3072, 3072), false)
	draw_set_transform(Vector2.ZERO); var g := 192.0
	while g * z < 70.0: g *= 2.0
	var a := s2w(Vector2.ZERO); var b := s2w(size)
	for i in range(int(a.x / g), int(b.x / g) + 1): draw_line(w2s(Vector2(i * g, a.y)), w2s(Vector2(i * g, b.y)), Color(UI.SALT, 0.05), 1.0)
	for i in range(int(a.y / g), int(b.y / g) + 1): draw_line(w2s(Vector2(a.x, i * g)), w2s(Vector2(b.x, i * g)), Color(UI.SALT, 0.05), 1.0)
	if hud.way.size() > 1:
		var W := PackedVector2Array(); for i in range(hud.way_i, hud.way.size()): W.append(w2s(Vector2(hud.way[i].x, hud.way[i].z)))
		if W.size() > 1: draw_polyline(W, Color(UI.INK, 0.6), 8.0); draw_polyline(W, hud.way_col, 4.5)
	if z < 1.1:
		var at: Array[Vector2] = []; for q in items: if q.big or z >= 0.24: at.append(w2s(q.p))
		var named: Array[Rect2] = []
		for T in TOWNS:
			var lv: int = T[3]; if lv == 0 and z > 0.27 or lv == 1 and z <= 0.27 or lv == 2 and z < 0.13: continue
			var fs := int(clampf(24 * sqrt(z / 0.34), 17, 34)) if lv == 1 else (int(clampf(27 * sqrt(z / 0.2), 21, 30)) if lv == 0 else int(clampf(19 * sqrt(z / 0.34), 13, 26))); var wide := UI.stencil.get_string_size(T[0], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x; var at_ := _clear(w2s(Vector2(T[1], T[2])), wide, fs, at); var box := Rect2(at_.x - wide * 0.5, at_.y - fs * 0.8, wide, fs * 0.9).grow(3.0)
			var free := true
			for r_ in named: if r_.intersects(box): free = false
			if not free: continue                                                  # two names never lie on top of each other
			named.append(box); UI.text(self, at_, T[0], fs, Color(UI.SALT, 0.9 if lv == 0 else (0.62 if z < 0.8 else 0.3)), 1, UI.stencil, 0.35)
	var small := z < 0.45
	for q in items:
		if q.big or z < 0.24: continue
		var p := w2s(q.p); if not Rect2(Vector2.ZERO, size).grow(20).has_point(p): continue
		var s := 17.0 if small else 22.0; draw_circle(p, s * 0.62, Color(UI.INK, 0.86)); UI.icon(self, q.ic, p, s * 0.86, q.c); if z > 0.95: UI.text(self, p + Vector2(0, 27), q.l, 16, UI.SALT, 1)
	for q in items:
		if not q.big: continue
		var p := w2s(q.p); var e := 2.0 * sin(t * 4.0); draw_circle(p, 17 + e, Color(UI.INK, 0.9)); draw_circle(p, 15 + e, q.c if q.solid else Color(UI.INK, 0.9)); UI.icon(self, q.ic, p, 24, UI.INK if q.solid else q.c); if q.l: UI.text(self, p + Vector2(0, 36), q.l, 18, UI.SALT, 1, UI.bold)
	var P = Game.player; var y: float = P.car.global_rotation.y if P.seated() and P.car else P.yaw; var o := w2s(Vector2(P.global_position.x, P.global_position.z)); draw_arc(o, 17 + 3 * sin(t * 3.0), 0, TAU, 32, Color(UI.SALT, 0.5), 2.0, true); UI.icon(self, "arrow", o, 30, Color(UI.INK, 0.9), PI - y); UI.icon(self, "arrow", o, 23, UI.SALT, PI - y)
	if sel.size(): var p := w2s(sel.p); draw_arc(p, 21, 0, TAU, 32, UI.BRASS, 2.5, true); UI.text(self, p + Vector2(0, -28), sel.l, 21, UI.SALT, 1, UI.bold)
