class_name Hud extends CanvasLayer
## Everything on screen while playing: health card, small map, weapon, heat, objective, subtitles, titles, speech bubbles, hints.
var P: Player; var face := Control.new(); var top := Control.new(); var curtain := ColorRect.new(); var radar: Radar; var pad: TouchPad; var screens; var map: Texture2D; var map2: Texture2D; var margin := Vector4(14, 12, 14, 12); var hot := []; var W := 1280.0; var H := 720.0; var haptic := true; var show := true; var subs_on := true; var text_k := 1.0
var toasts: Array[Dictionary] = []; var title := {}; var said := {}; var objective := ""; var obj_t := 99.0; var hint_ := {}; var bubbles: Array[Dictionary] = []; var hurts: Array[Dictionary] = []; var blips := {}; var shown: Array[Dictionary] = []; var way := PackedVector3Array(); var way_i := 0; var way_to := Vector3.INF; var way_col := UI.BRASS; var way_mark := false; var mark_t := 9.0; var mark_kill := false; var gauges := {}; var area := ""; var street := ""; var area_t := 99.0; var car_t := 99.0; var car_name := ""; var gun_t := 99.0
## Panels that rarely change (health card, weapon, street, objective, speed) are painted into a picture of their own, only when something on them changes; every frame just lays that picture over the game
var still := SubViewport.new(); var board := Control.new(); var glass := Control.new(); var hot_s := []; var regs: Array[Rect2] = []; var _seen := []; var px := 1.0
var t := 0.0; var hp_lag := 100.0; var cash_v := 0.0; var cash_d := 0.0; var cash_t := 99.0; var _slow := 0.0; var _rt := 0.0; var act := {}; var bars := 0.0; var bars_to := 0.0; var red := 0.0; var _pq := 0; var fade_v := 0.0
func _ready() -> void:
	layer = 5; UI.setup(); process_mode = Node.PROCESS_MODE_ALWAYS; P = Game.player; map = load("res://art/tex/map.png"); map2 = load("res://art/tex/map2.png"); for c: Control in [face, curtain, top]: add_child(c); c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.theme = UI.theme
	curtain.color = Color(0.02, 0.03, 0.04, 0); 
	still.transparent_bg = true; still.disable_3d = true; still.gui_disable_input = true; still.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(still); still.add_child(board); board.theme = UI.theme; board.draw.connect(_board)
	var over_ := CanvasItemMaterial.new(); over_.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA; glass.material = over_; face.add_child(glass); glass.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); glass.mouse_filter = Control.MOUSE_FILTER_IGNORE; glass.draw.connect(_glass)
	radar = Radar.new(self); face.add_child(radar); pad = TouchPad.new(self, P.input); face.add_child(pad); face.draw.connect(_face); top.draw.connect(_top); P.hurt.connect(_hurt); P.entered.connect(vehicle_name)
	if ResourceLoader.exists("res://ui/screens.gd"): screens = load("res://ui/screens.gd").new(self); add_child(screens)
	get_viewport().size_changed.connect(_size); _size(); if Game.law: Game.law.changed.connect(_heat)
func _size() -> void:
	var s := get_viewport().get_visible_rect().size; W = s.x; H = s.y; margin = Vector4(16, 14, 16, 14)
	if OS.has_feature("mobile"):
		var w := DisplayServer.window_get_size(); var a := DisplayServer.get_display_safe_area(); var k := W / maxf(w.x, 1.0); margin = Vector4(maxf(a.position.x * k, 14), maxf(a.position.y * k, 12), maxf((w.x - a.end.x) * k, 14), maxf((w.y - a.end.y) * k, 10))
	radar.position = Vector2(margin.x, margin.y); if pad.btns.size(): pad.btns.clear()
	px = maxf(get_viewport().get_screen_transform().get_scale().x, 0.25); still.size = Vector2i((s * px).ceil()); still.canvas_transform = Transform2D(0.0, Vector2(px, px), 0.0, Vector2.ZERO); still.oversampling_override = px; board.size = s; _seen = []
func playing() -> bool: return show and not Game.paused and (P.state not in [Player.DEADS, Player.SCENE] or Game.act != null and Game.act.sitting) and not P.input.locked and (screens == null or not screens.open_)
# ------------------------------------------------------------------ what other parts of the game call
func toast(s: String, ic := "") -> void:
	for q in toasts: if q.s == s and q.t < 4.0: q.t = minf(q.t, 0.4); return
	toasts.append({s = s, ic = ic, t = 0.0}); if toasts.size() > 5: toasts.pop_front()
func big(a: String, b := "", secs := 3.0, col := UI.SALT) -> void: title = {a = a, b = b, t = 0.0, T = secs, c = col}
func fade(a: float, time := 0.5, wait := 0.0) -> void:
	var tw := create_tween()
	if wait > 0.0: tw.tween_interval(wait)
	tw.tween_property(curtain, "color:a", a, time)
func say(who: String, s: String, secs := 3.0, col := UI.BRASS) -> void: said = {who = who, s = s, t = 0.0, T = secs, c = col}
func goal(s: String) -> void: objective = s; obj_t = 0.0
func hint(s: String, secs := 6.0) -> void: hint_ = {s = _keys(s), t = 0.0, T = secs}
func weapon_changed() -> void: gun_t = 0.0
func vehicle_name(v: Vehicle) -> void: car_name = v.label(); car_t = 0.0
func hitmark(kill := false) -> void: mark_t = 0.0; mark_kill = kill
func gauge(n: String, label: String, val: String, frac := -1.0, col := UI.SALT) -> void: gauges[n] = {l = label, v = val, f = frac, c = col}
func ungauge(n: String) -> void: gauges.erase(n)
func letterbox(on: bool) -> void: bars_to = 1.0 if on else 0.0
func speak(p: Node3D, s: String, secs := 2.6) -> void:
	if s == "": return
	for q in bubbles: if q.p == p: q.s = s; q.t = 0.0; q.T = secs; return
	bubbles.append({p = p, s = s, t = 0.0, T = secs}); if bubbles.size() > 4: bubbles.pop_front()
func blip(id: String, what, ic: String, col := UI.SALT, pin := false, label := "", solid := false) -> void: blips[id] = {w = what, ic = ic, c = col, pin = pin, l = label, s = 25.0 if solid else (22.0 if pin else 19.0), solid = solid}
func unblip(id: String) -> void: blips.erase(id)
func blip_pos(b: Dictionary) -> Vector3: var w = b.w; return w if w is Vector3 else (w.global_position if is_instance_valid(w) else Vector3.INF)
func guide(p: Vector3, col := UI.BRASS, own := false) -> void: way_to = p; way_col = col; way_mark = own; _rt = 0.0; way = PackedVector3Array(); way_i = 0
func unguide() -> void: way_to = Vector3.INF; way = PackedVector3Array(); way_mark = false
func waypoint(p: Vector3) -> void: blip("mark", p, "pin", UI.TIDE, true, "Waypoint", true); guide(p, UI.TIDE, true)
func offer(a: Dictionary) -> void: act = a
func _heat(l: int) -> void: if l > 0: gun_t = 0.0
func _hurt(n: float) -> void: red = minf(red + n * 0.022, 1.0); hurts.append({d = P.get("hurt_from"), t = 0.0, k = clampf(n / 26.0, 0.35, 1.0)}); if hurts.size() > 5: hurts.pop_front()
func _keys(s: String) -> String:
	var T := {"use": ["the hand button", "E", "X"], "car": ["the car button", "F", "Y"], "fire": ["the fire button", "left mouse", "RT"], "aim": ["the sight button", "right mouse", "LT"], "jump": ["the jump button", "Space", "A"], "run": ["push the stick right up", "Shift", "L3"], "next": ["tap the weapon", "Q", "RB"], "phone": ["tap your card", "Up arrow", "D-pad up"], "map": ["tap the small map", "M", "Back"], "move": ["the left stick", "W A S D", "left stick"], "look": ["drag on the right", "the mouse", "right stick"], "hand": ["the handbrake button", "Space", "A"], "horn": ["the horn", "H", "L3"], "crouch": ["the crouch button", "C", "R3"], "reload": ["the reload button", "R", "B"], "lights": ["the lamp button", "L", "D-pad left"]}
	var i := 0 if P.input.touch else (2 if Input.get_connected_joypads().size() else 1); for k in T: s = s.replace("{" + k + "}", T[k][i])
	return s
# ------------------------------------------------------------------ every frame
func _process(dt: float) -> void:
	t += dt; var live := not Game.paused; bars = move_toward(bars, bars_to, dt * 2.6)
	if live:
		for q in [toasts, bubbles, hurts]: for e: Dictionary in q: e.t += dt
		toasts = toasts.filter(func(e): return e.t < 4.6); bubbles = bubbles.filter(func(e): return e.t < e.T and is_instance_valid(e.p) and e.p.visible); hurts = hurts.filter(func(e): return e.t < 1.3)
		for e: Dictionary in [title, said, hint_]: if e.size(): e.t += dt; if e.t > e.T: e.clear()
		obj_t += dt; mark_t += dt; area_t += dt; car_t += dt; gun_t += dt; cash_t += dt; red = maxf(red - dt * 0.8, 0.0); hp_lag = maxf(P.hp, hp_lag - dt * 26.0) if P.hp < hp_lag else P.hp
		_slow -= dt
		if _slow <= 0.0: _slow = 0.4; _where()
		_rt -= dt
		if _rt <= 0.0 and way_to != Vector3.INF: _rt = 0.7; _route()
		if Game.econ:
			var c: float = Game.econ.cash
			if absf(c - cash_d) > 0.5: cash_t = 0.0; cash_v = c - cash_d; cash_d = c
		if playing():
			if P.input.take("use") and act.size(): var f: Callable = act.call; f.call()
			if screens: screens.keys(P.input)
	face.visible = show and (P.state != Player.SCENE or Game.act.sitting) and bars < 0.5 and (screens == null or not screens.hides); face.queue_redraw(); top.queue_redraw(); curtain.visible = curtain.color.a > 0.002
	if face.visible:
		var k := _state()
		if k != _seen: _seen = k; still.render_target_update_mode = SubViewport.UPDATE_ONCE; board.queue_redraw(); glass.queue_redraw()
## Everything the still panels show, in steps as fine as the eye can tell
func _state() -> Array:
	var low := P.hp < P.max_hp * 0.25; var L := 0 if Game.law == null else int(Game.law.level); var k := [W, H, P.input.touch, P.who, roundi(P.hp), roundi(hp_lag), roundi(P.armor), roundi(P.stamina * 0.7), roundi(Game.econ.cash) if Game.econ else 0, int(Game.sky.hour * 60.0) if Game.sky else 0, roundi(red * 12.0), int(cash_t * 30.0) if cash_t < 3.0 else -1, P.gun, gun_t < 3.0, L, int(t * 14.0) if L > 0 or low else 0, area, street, int(area_t * 30.0) if area_t < 5.0 else -1, objective, int(obj_t * 12.0) if obj_t < 5.1 else -1, radar.size, margin]
	if P.gun != "fist" and P.guns.has(P.gun): var g: Dictionary = P.guns[P.gun]; k.append(g.mag); k.append(g.ammo); k.append(roundi(P.reload_t * 24.0))
	if hint_.size(): k.append(hint_.s); k.append(roundi(clampf(minf(hint_.t * 4.0, (hint_.T - hint_.t) * 2.0), 0, 1) * 12.0))
	for q in toasts: k.append(q.s); k.append(roundi(clampf(minf(q.t * 6.0, (4.25 - q.t) * 2.5), 0, 1) * 12.0)); k.append(roundi(minf(q.t * 6.0, 1.0) * 12.0)); k.append(roundi(clampf((4.6 - q.t) / 0.35, 0.0, 1.0) * 12.0))
	for n in gauges: var g: Dictionary = gauges[n]; k.append(g.l); k.append(g.v); k.append(roundi(g.f * 108.0)); k.append(g.c)
	if P.state == Player.CAR and P.car: k.append(int(t * 12.0) if P.car.linear_velocity.length_squared() > 0.05 or P.car.rpm > 1200.0 or car_t < 4.6 else -1)
	return k
func _board() -> void:
	var c := board; var m := margin; hot_s.clear(); regs.clear(); hot_s.append([Rect2(radar.position, radar.size), func(): if screens: screens.show_("map")])
	_card(c, Vector2(m.x + radar.size.x + 12, m.y)); var x := W - m.z
	if P.input.touch: var r := Rect2(x - 54, m.y, 54, 50); UI.slab(c, r, 10, Color(UI.INK, 0.62)); UI.icon(c, "pause", r.get_center(), 32); regs.append(r.grow(2)); hot_s.append([r, func(): if screens: screens.show_("pause")]); x -= 64
	_weapon(c, x); _stats(c); _goal(c)
	if P.state == Player.CAR and P.car: _speed(c)
	glass.queue_redraw()
func _glass() -> void:
	var T := still.get_texture()
	for r in regs: var q := Rect2(r.position.floor(), r.size.ceil() + Vector2.ONE); glass.draw_texture_rect_region(T, q, Rect2(q.position * px, q.size * px))
func _where() -> void:
	var p := P.global_position; var a: String = Nav.area(p); if a != area: area = a; area_t = 0.0
	var e: Array = Game.nav.nearest_lane(p, Vector3.ZERO, 1); street = Game.nav.street(e[0]) if e.size() else ""
	shown.clear()
	for b in blips.values(): if b.w is Vector3 or is_instance_valid(b.w): shown.append(b)
	if Game.econ and Game.econ.has_method("marks"): shown.append_array(Game.econ.marks(p, 230.0))
	shown.sort_custom(func(x, y): return int(x.pin) + int(x.get("solid", false)) < int(y.pin) + int(y.get("solid", false)))
func _route() -> void:
	var p := P.global_position
	if way_mark and Vector2(p.x - way_to.x, p.z - way_to.z).length() < 14.0: unblip("mark"); unguide(); return
	if way.size() > way_i + 1:
		var bd := 1e9; var bi := way_i
		for i in range(way_i, mini(way_i + 40, way.size() - 1)): var q := Geometry3D.get_closest_point_to_segment(p, way[i], way[i + 1]); var d := q.distance_to(p); if d < bd: bd = d; bi = i + 1
		if bd < 26.0: way_i = bi; return
	if p.distance_to(way_to) < 45.0: way = PackedVector3Array([p, way_to]); way_i = 1; return
	way = Game.nav.route(p, way_to, P.car.global_basis.z if P.seated() and P.car else Vector3.ZERO); way.append(way_to); way_i = 0
# ------------------------------------------------------------------ drawing
func _face() -> void:
	hot.assign(hot_s); var c := face
	if P.aiming and not P.down: _sight(c)
	if red > 0.02 or P.hp < 30.0: _edges(c)
	_bubbles(c); _use(c); _signs(c)
func _card(c: Control, o: Vector2) -> void:
	var r := Rect2(o, Vector2(274, 92)); UI.slab(c, r, 14, Color(UI.INK, 0.74), Color(UI.SALT, 0.25)); regs.append(Rect2(r.position - Vector2(2, 2), r.size + Vector2(130 if cash_t < 3.0 else 4, 4))); hot_s.append([r, func(): if screens: screens.show_("phone")]); var pr := Rect2(o + Vector2(7, 7), Vector2(78, 78)); c.draw_rect(pr, Color("35525f")); c.draw_texture_rect_region(UI.faces, pr, Rect2((UI.FACE.find(P.who) % 4) * 256 + 38, 40, 180, 180)); if red > 0.05: c.draw_rect(pr, Color(UI.RUST, red * 0.6))
	var x := o.x + 95; UI.text(c, Vector2(x, o.y + 22), P.who.to_upper() + " CALLOWAY", 17, UI.SALT, 0, UI.bold, 0.0); UI.icon(c, "medic", Vector2(r.end.x - 24, o.y + 17), 15, UI.TIDE); var k := P.hp / P.max_hp; var col := UI.TIDE if k > 0.5 else (UI.BRASS if k > 0.25 else UI.RUST); if k <= 0.25: col = col.lerp(UI.SALT, 0.35 + 0.35 * sin(t * 9.0))
	var n := 10; var bw := 15.4; var h := 12.0; var y := o.y + 30
	for i in n:
		var q := Rect2(x + i * (bw + 1.7), y, bw, h); var f := clampf(k * n - i, 0, 1); var l := clampf(hp_lag / P.max_hp * n - i, 0, 1); UI.skew(c, q, 4, Color(UI.SALT, 0.13)); if l > f: UI.skew(c, Rect2(q.position, Vector2(bw * l, h)), 4, Color(UI.SALT, 0.75))
		if f > 0.02: UI.skew(c, Rect2(q.position, Vector2(bw * f, h)), 4, col)
	if P.armor > 0.5: UI.skew(c, Rect2(x, y + 15, 171 * P.armor / 100.0, 5), 2, UI.STEEL)
	else: UI.skew(c, Rect2(x, y + 15, 171, 5), 2, Color(UI.SALT, 0.08))
	if P.stamina < 99.0: c.draw_rect(Rect2(x, y + 23, 171 * P.stamina / 100.0, 2), Color(UI.SALT, 0.8))
	var cash: float = Game.econ.cash if Game.econ else 0.0; UI.text(c, Vector2(x, o.y + 81), UI.money(cash), 25, UI.BRASS, 0, UI.bold, 0.0)
	if Game.sky: var hh: float = Game.sky.hour; UI.text(c, Vector2(r.end.x - 16, o.y + 80), "%02d:%02d" % [int(hh) % 24, int(fmod(hh, 1.0) * 60)], 19, UI.DIM, 2, UI.semi, 0.0)
	if cash_t < 3.0 and absf(cash_v) > 0.5: UI.text(c, Vector2(r.end.x + 12, o.y + 80), ("+" if cash_v > 0 else "") + UI.money(cash_v), 24, Color(UI.GREEN if cash_v > 0 else UI.RUST, clampf(3.0 - cash_t, 0, 1)), 0, UI.bold)
func _weapon(c: Control, x: float) -> void:
	var armed := P.gun != "fist"; var I: Dictionary = Arms.INFO[P.gun]; var y := margin.y; var a := 0.74; var L := 0 if Game.law == null else int(Game.law.level)
	if armed or P.input.touch or gun_t < 3.0:
		var r := Rect2(x - 178, y, 178, 76); UI.slab(c, r, 14, Color(UI.INK, a), Color(UI.SALT, 0.22)); regs.append(r.grow(2)); hot_s.append([r, func(): if screens: screens.show_("wheel")])
		if armed: c.draw_texture_rect_region(UI.arms, Rect2(r.position + Vector2(8, 3), Vector2(108, 54)), UI.arm_cell(P.gun))
		else: UI.icon(c, "fist", r.position + Vector2(56, 34), 46, Color(UI.SALT, 0.9))
		UI.text(c, r.position + Vector2(12, 69), I.label.to_upper(), 15, UI.DIM, 0, UI.bold, 0.0)
		if int(I.mag) > 0:
			var g: Dictionary = P.guns[P.gun]; var low: bool = I.kind == "gun" and g.mag <= int(I.mag) * 0.2; UI.text(c, r.end - Vector2(14, 32), str(g.mag if I.kind != "throw" else g.ammo), 34, UI.RUST if low else UI.SALT, 2, UI.bold, 0.0); if I.kind != "throw": UI.text(c, r.end - Vector2(14, 11), "/ %d" % g.ammo, 17, UI.DIM, 2, UI.semi, 0.0)
			if P.reload_t > 0.0: c.draw_rect(Rect2(r.position.x + 4, r.end.y - 4, 160 * (1.0 - clampf(P.reload_t / 1.8, 0, 1)), 3), UI.BRASS)
	if L > 0:
		var s: bool = Game.law.searching; var by := y + 86; regs.append(Rect2(x - 214, by - 4, 224, 44))
		for i in 5:
			var on := i < L; var q := Rect2(x - 174 + i * 35, by, 28, 13); var f := fmod(t * 2.4 + i * 0.13, 1.0) < 0.5; UI.skew(c, q.grow(2.5), 7, Color(UI.INK, 0.7)); UI.skew(c, q, 6, (Color(UI.BRASS, 0.55 + 0.35 * sin(t * 5.0)) if s else (UI.RUST if f else UI.BLUE)) if on else Color(UI.SALT, 0.13))
		if s: var e: float = Game.law.evade_left(); UI.text(c, Vector2(x - 6, by + 34), "KEEP OUT OF SIGHT  %d" % ceili(e), 18, UI.BRASS, 2, UI.bold)
		else: UI.text(c, Vector2(x - 6, by + 34), "POLICE", 18, UI.SALT, 2, UI.bold)
func _stats(c: Control) -> void:
	var y := margin.y + radar.size.y + 20.0; var x := margin.x + 2; if area_t < 5.0 and area_t > 0.0: var a := clampf(minf(area_t * 2.0, 5.0 - area_t), 0, 1); UI.text(c, Vector2(x, y + 8), area.to_upper(), 27, Color(UI.SALT, a), 0, UI.stencil); y += 24
	elif street: UI.text(c, Vector2(x, y), street, 18, UI.SALT, 0, UI.semi); y += 6
	else: UI.text(c, Vector2(x, y), area, 18, UI.SALT, 0, UI.semi); y += 6
	regs.append(Rect2(x - 4, margin.y + radar.size.y + 1, 420, 34 if area_t < 5.0 else 28)); y += 18.0; var y0 := y
	if hint_.size():
		var a := clampf(minf(hint_.t * 4.0, (hint_.T - hint_.t) * 2.0), 0, 1); var s := UI.med.get_multiline_string_size(hint_.s, HORIZONTAL_ALIGNMENT_LEFT, 330, 21); var r := Rect2(x - 2, y, 358, s.y + 22); UI.slab(c, r, 12, Color(UI.INK, 0.82 * a)); c.draw_rect(Rect2(r.position, Vector2(4, r.size.y)), Color(UI.TIDE, a)); c.draw_multiline_string(UI.med, r.position + Vector2(17, 29), hint_.s, HORIZONTAL_ALIGNMENT_LEFT, 330, 21, -1, Color(UI.SALT, a)); y += r.size.y + 10
	for q in toasts:
		var a := clampf(minf(q.t * 6.0, (4.25 - q.t) * 2.5), 0, 1); var w := UI.semi.get_string_size(q.s, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + (52 if q.ic else 28); var r := Rect2(x - 2 - (1.0 - minf(q.t * 6.0, 1.0)) * 40.0, y, w, 34); UI.slab(c, r, 9, Color(UI.INK, 0.78 * a)); if q.ic: UI.icon(c, q.ic, r.position + Vector2(21, 17), 23, Color(UI.BRASS, a))
		UI.text(c, r.position + Vector2(40 if q.ic else 14, 24), q.s, 21, Color(UI.SALT, a), 0, UI.semi, 0.0); y += 40 * clampf((4.6 - q.t) / 0.35, 0.0, 1.0)          # fade first, then let the next one move up
	if y > y0: regs.append(Rect2(margin.x - 2, y0 - 3, maxf(364.0, W * 0.34), y - y0 + 6))
func _goal(c: Control) -> void:
	var x := margin.x + radar.size.x + 14.0; var y := margin.y + 122.0
	if objective:
		var big_ := obj_t < 5.0; var sz := 23 if big_ else 20; var w := minf(W * 0.36, 440.0); UI.icon(c, "pin", Vector2(x + 9, y - 6), 22, UI.BRASS); c.draw_multiline_string_outline(UI.semi, Vector2(x + 26, y), objective, HORIZONTAL_ALIGNMENT_LEFT, w, sz, -1, 5, Color(UI.INK, 0.75)); c.draw_multiline_string(UI.semi, Vector2(x + 26, y), objective, HORIZONTAL_ALIGNMENT_LEFT, w, sz, -1, UI.SALT if not big_ else UI.BRASS.lerp(UI.SALT, clampf(obj_t - 2.0, 0, 1))); regs.append(Rect2(x - 4, y - 28, w + 40, UI.semi.get_multiline_string_size(objective, HORIZONTAL_ALIGNMENT_LEFT, w, sz).y + 16))
	if gauges.size():
		var gx := W * 0.5 - gauges.size() * 66.0 + (60.0 if W > 1400 else 90.0); var gy := margin.y
		for g in gauges.values():
			var r := Rect2(gx, gy, 124, 56); UI.slab(c, r, 11, Color(UI.INK, 0.74), Color(UI.SALT, 0.2)); UI.text(c, r.position + Vector2(62, 19), g.l, 15, UI.DIM, 1, UI.bold, 0.0); UI.text(c, r.position + Vector2(62, 46), g.v, 27, g.c, 1, UI.bold, 0.0); if g.f >= 0.0: c.draw_rect(Rect2(r.position + Vector2(8, 51), Vector2(108 * clampf(g.f, 0, 1), 3)), g.c)
			gx += 132; regs.append(r.grow(2))
func _speed(c: Control) -> void:
	var v := P.car; var kmh := int(v.linear_velocity.length() * 3.6); var o := Vector2(W * 0.5 - 8.0, H - margin.w - 14); var s := "%d" % kmh; UI.text(c, o, s, 50, UI.SALT, 2, UI.stencil); UI.text(c, o + Vector2(10, -20), "km/h", 18, UI.DIM); var g := "R" if v.speed < -0.6 else str(maxi(v.gear, 1)); UI.text(c, o + Vector2(10, 0), "gear " + g, 17, UI.DIM)
	var r := clampf(v.rpm / 7000.0, 0, 1); regs.append(Rect2(o.x - 124, o.y - 48, 232, 64)); if car_t < 4.5: regs.append(Rect2(W * 0.5 - 240, H - margin.w - 108, 480, 44))
	for i in 18: var on := i < r * 18; UI.skew(c, Rect2(o.x - 100 + i * 10.4, o.y + 7, 7.4, 6), 2, (UI.RUST if i > 14 else UI.SALT) if on else Color(UI.SALT, 0.18))
	var k := clampf(v.hp / maxf(v.hp0, 1.0), 0, 1); if k < 0.55: UI.icon(c, "wrench", o + Vector2(78, -12), 24, UI.BRASS if k > 0.25 else UI.RUST.lerp(UI.SALT, 0.4 + 0.4 * sin(t * 8.0)))
	if car_t < 4.5: UI.text(c, Vector2(W * 0.5, H - margin.w - 74), car_name, 29, Color(UI.SALT, clampf(minf(car_t * 3.0, 4.5 - car_t), 0, 1)), 1, UI.stencil)
func _use(c: Control) -> void:
	if act.is_empty() or P.input.locked: return
	var s: String = act.label; var touch: bool = P.input.touch; var w := UI.semi.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x + 74; var o := Vector2(W - margin.z - w - 250, H - margin.w - 330) if touch else Vector2(W * 0.5 - w * 0.5, H - 176); if touch and pad.lefty: o.x = margin.x + 250
	var r := Rect2(o, Vector2(w, 52)); var g := 0.5 + 0.5 * sin(t * 4.0); UI.slab(c, r, 13, Color(UI.INK, 0.82), Color(UI.BRASS, 0.55 + 0.4 * g)); if touch: UI.icon(c, act.get("icon", "use"), r.position + Vector2(31, 26), 34, UI.BRASS)
	else: var q := Rect2(r.position + Vector2(13, 11), Vector2(32, 30)); c.draw_rect(q, UI.SALT); UI.text(c, q.position + Vector2(16, 23), "X" if Input.get_connected_joypads().size() else "E", 22, UI.INK, 1, UI.bold, 0.0)
	UI.text(c, r.position + Vector2(57, 34), s, 25, UI.SALT, 0, UI.semi, 0.0); if touch: hot.append([r, func(): P.input.press("use")])
func _project(p: Vector3) -> Vector2: var cam := get_viewport().get_camera_3d(); return Vector2.INF if cam == null or cam.is_position_behind(p) else cam.unproject_position(p)
func _bubbles(c: Control) -> void:
	var taken: Array[Rect2] = []                       # bubbles make room for each other: later ones move up
	for b in bubbles:
		var p: Vector3 = b.p.global_position + Vector3(0, 2.02, 0); var d: float = p.distance_to(Game.cam_pos()); var q := _project(p); if q == Vector2.INF or d > 22.0: continue
		var a := clampf(minf(b.t * 8.0, (b.T - b.t) * 3.0), 0, 1) * clampf((22.0 - d) / 5.0, 0, 1); var f := 20; var w := minf(UI.semi.get_string_size(b.s, HORIZONTAL_ALIGNMENT_LEFT, -1, f).x, 260.0); var s := UI.semi.get_multiline_string_size(b.s, HORIZONTAL_ALIGNMENT_CENTER, w + 2, f); var r := Rect2(q - Vector2(s.x * 0.5 + 12, s.y + 22), s + Vector2(24, 12)); r.position.x = clampf(r.position.x, 8.0, maxf(W - r.size.x - 8.0, 8.0)); var up := 0.0
		for k in 4:
			var free := true
			for o in taken:
				if o.grow(3.0).intersects(Rect2(r.position - Vector2(0, up), r.size)): up = r.end.y - o.position.y + 5.0; free = false
			if free: break
		b.up = lerpf(float(b.get("up", up)), up, 0.3); r.position.y -= float(b.up); taken.append(r); q.x = clampf(q.x, r.position.x + 14.0, r.end.x - 14.0); UI.slab(c, r, 9, Color(UI.SALT, 0.93 * a)); c.draw_colored_polygon(PackedVector2Array([Vector2(q.x - 7, r.end.y - 0.5), Vector2(q.x + 9, r.end.y - 0.5), Vector2(q.x, r.end.y + 10)]), Color(UI.SALT, 0.93 * a)); c.draw_multiline_string(UI.semi, r.position + Vector2(12, 6 + UI.semi.get_ascent(f)), b.s, HORIZONTAL_ALIGNMENT_CENTER, w + 2, f, -1, Color(UI.INK, a))
func _signs(c: Control) -> void:                # markers in the world for pinned targets
	for b in shown:
		if not b.get("solid", false): continue
		var p := blip_pos(b) + Vector3(0, 2.4, 0); var d := p.distance_to(P.global_position); if d < 9.0: continue
		var q := _project(p); if q == Vector2.INF: continue
		q.y = clampf(q.y, 190, H - 200); if q.x < 20 or q.x > W - 20: continue
		var a := 0.9 if d < 260 else 0.55; UI.disc(c, q, 15, Color(UI.INK, 0.6 * a)); UI.icon(c, b.ic, q, 22, Color(b.c, a)); UI.text(c, q + Vector2(0, 33), "%d m" % int(d) if d < 1000 else "%.1f km" % (d * 0.001), 16, Color(UI.SALT, a), 1)
func _sight(c: Control) -> void:
	var o := Vector2(W, H) * 0.5; var I: Dictionary = Arms.INFO[P.gun]; var z: float = Game.cam.zoom
	if z > 1.5:
		var r := H * 0.43; c.draw_arc(o, r + W * 0.5, 0, TAU, 96, Color(0.01, 0.015, 0.02), W, true); c.draw_arc(o, r, 0, TAU, 96, Color(0, 0, 0), 5, true); for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]: c.draw_line(o + d * r, o + d * r * 0.16, Color(0, 0, 0, 0.95), 3.0); c.draw_line(o + d * r * 0.16, o + d * 5, Color(0, 0, 0, 0.8), 1.2)
		for i in range(1, 5): c.draw_line(o + Vector2(-6, i * r * 0.09), o + Vector2(6, i * r * 0.09), Color(0, 0, 0, 0.8), 1.2)
		c.draw_circle(o, 1.8, UI.RUST)
	else:
		var col := UI.RUST if is_instance_valid(P.lock) and P.lock != null else UI.SALT; var g := 7.0 + float(I.get("spread", 0.01)) * 360.0 + P.recoil * 60.0 + minf(P.speed, 4.0) * 1.6
		for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]: UI.line(c, o + d * g, o + d * (g + 9), 4.5, Color(UI.INK, 0.7)); UI.line(c, o + d * (g + 0.8), o + d * (g + 8.2), 2.2, col)
		UI.disc(c, o, 2.6, Color(UI.INK, 0.6)); UI.disc(c, o, 1.6, col)
	if mark_t < 0.32: var a := 1.0 - mark_t / 0.32; var k := 11.0 + mark_t * 26.0; for d in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: UI.line(c, o + d * k * 0.7, o + d * (k * 0.7 + 8), 3.2, Color(UI.RUST if mark_kill else UI.SALT, a))
func _edges(c: Control) -> void:
	var a := clampf(red * 0.55 + (0.16 + 0.10 * sin(t * 5.0) if P.hp < 30.0 and P.hp > 0.0 else 0.0), 0, 0.8); var n := 150.0; var C0 := Color(0.55, 0.05, 0.02, a); var C1 := Color(0.55, 0.05, 0.02, 0)
	for q in [[Vector2.ZERO, Vector2(W, 0), Vector2(W, n), Vector2(0, n)], [Vector2(0, H), Vector2(W, H), Vector2(W, H - n), Vector2(0, H - n)], [Vector2.ZERO, Vector2(0, H), Vector2(n, H), Vector2(n, 0)], [Vector2(W, 0), Vector2(W, H), Vector2(W - n, H), Vector2(W - n, 0)]]: c.draw_polygon(PackedVector2Array(q), PackedColorArray([C0, C0, C1, C1]))
	for h in hurts:
		if h.d == null or not h.d is Vector3 or h.d == Vector3.ZERO: continue
		var y: float = Game.cam.yaw; var d: Vector3 = h.d; var v := Vector2(-d.x * cos(y) + d.z * sin(y), -(d.x * sin(y) + d.z * cos(y))); var g := v.angle(); c.draw_arc(Vector2(W, H) * 0.5, 130, g - 0.30, g + 0.30, 16, Color(UI.RUST, (1.0 - h.t / 1.3) * h.k), 9.0, true)
func _top() -> void:
	var c := top
	if bars > 0.0: var h := H * 0.105 * smoothstep(0, 1, bars); c.draw_rect(Rect2(0, 0, W, h), Color(0.02, 0.025, 0.03)); c.draw_rect(Rect2(0, H - h, W, h), Color(0.02, 0.025, 0.03))
	if said.size() and subs_on:
		var a := clampf(minf(said.t * 8.0, (said.T - said.t) * 5.0), 0, 1); var f := int(27 * text_k); var w := minf(W * 0.56, 760.0); var s: String = said.s; var z := UI.semi.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_CENTER, w, f); var y := H - (H * 0.105 + 14 if bars > 0.5 else (124.0 if P.state != Player.CAR else 150.0)) - z.y; if bars <= 0.5 and P.input.touch: y -= 10
		var x := W * 0.5 - w * 0.5; if said.who: UI.text(c, Vector2(W * 0.5, y - 5), said.who.to_upper(), int(18 * text_k), Color(said.c, a), 1, UI.bold)
		c.draw_multiline_string_outline(UI.semi, Vector2(x, y + UI.semi.get_ascent(f)), s, HORIZONTAL_ALIGNMENT_CENTER, w, f, -1, 7, Color(UI.INK, 0.85 * a)); c.draw_multiline_string(UI.semi, Vector2(x, y + UI.semi.get_ascent(f)), s, HORIZONTAL_ALIGNMENT_CENTER, w, f, -1, Color(UI.SALT, a))
	if title.size():
		var a := clampf(minf(title.t * 2.6, (title.T - title.t) * 1.8), 0, 1); var o := Vector2(W * 0.5, H * 0.44); var sz := 84; var w := UI.stencil.get_string_size(title.a, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x; if w > W * 0.8: sz = int(sz * W * 0.8 / w); w = W * 0.8
		var g := ease(clampf(title.t * 1.6, 0, 1), 0.3); c.draw_rect(Rect2(0, o.y - 86, W, 150), Color(UI.INK, 0.34 * a)); UI.text(c, o, title.a, sz, Color(title.c, a), 1, UI.stencil, 0.5); c.draw_line(o + Vector2(-w * 0.5 * g, 17), o + Vector2(w * 0.5 * g, 17), Color(title.c, a * 0.8), 2.5); if title.b: UI.text(c, o + Vector2(0, 49), title.b, 26, Color(UI.SALT, a * clampf(title.t * 2.0 - 0.6, 0, 1)), 1, UI.semi)
