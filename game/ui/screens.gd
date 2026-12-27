class_name Screens extends Control
## Everything that opens over the game: pause, map, phone, settings, ledger, news, bills, dialogue choices, weapon ring, title menu.
var hud; var P: Player; var open_ := false; var hides := false; var name_ := ""; var stack: Array = []; var body: Control; var dim := ColorRect.new(); var shops: Shops; var _chosen := -2; var data = null; var slow := false; var hold_q := 0.0; var cool := 0.0
signal picked(i: int); signal closed
func _init(h) -> void:
	hud = h; theme = UI.theme; process_mode = Node.PROCESS_MODE_ALWAYS; mouse_filter = MOUSE_FILTER_IGNORE; dim.color = Color(UI.INK, 0.0); dim.mouse_filter = MOUSE_FILTER_IGNORE; add_child(dim); shops = Shops.new(self); P = Game.player
func _ready() -> void: set_anchors_and_offsets_preset(PRESET_FULL_RECT); dim.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
func keys(i: Controls) -> void:
	if i.take("pause"): show_("pause")
	elif i.take("map"): show_("map")
	elif i.take("phone"): show_("phone")
	if P.state != Player.CAR and i.is_down("next"):
		hold_q += get_process_delta_time(); if hold_q > 0.28: hold_q = 0.0; show_("wheel")
	else: hold_q = 0.0
func _process(dt: float) -> void:
	cool -= dt; shops.tick(dt); var t := 0.0 if not open_ or name_ in ["wheel", "choice", "title"] else (0.0 if shops.focus != Vector3.INF else 0.66); if absf(dim.color.a - t) > 0.005: dim.color.a = lerpf(dim.color.a, t, 1.0 - exp(-14.0 * dt))
func _unhandled_input(e: InputEvent) -> void:
	if not open_ or cool > 0.0: return
	var esc: bool = e.is_action_pressed("ui_cancel") or (e is InputEventKey and e.pressed and not e.echo and ((e.physical_keycode == KEY_M and name_ == "map") or (e.physical_keycode == KEY_UP and name_ == "phone" and false)))
	if esc and name_ not in ["title", "bill", "choice", "lead"]: get_viewport().set_input_as_handled(); back()
func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST:
		if open_ and name_ not in ["title", "bill", "choice", "lead"]: back()
		elif not open_ and hud.playing(): show_("pause")
	elif w == NOTIFICATION_APPLICATION_PAUSED and hud and hud.playing(): show_("pause")
# ------------------------------------------------------------------ opening and closing
func show_(n: String, d = null) -> void:
	if open_ and name_ != "": stack.append([name_, data])
	_build(n, d)
func _build(n: String, d) -> void:
	_wipe(); name_ = n; data = d; open_ = true; cool = 0.12; hides = n not in ["wheel", "choice"]; var stop := n not in ["wheel", "choice", "title", "lead"]; P.input.locked = true; P.input.clear(); Game.paused = stop; get_tree().paused = stop; if n == "wheel": Engine.time_scale = 0.18
	mouse_filter = MOUSE_FILTER_STOP if n != "choice" else MOUSE_FILTER_IGNORE
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var f := "_" + n; if shops.has_method(f): shops.call(f, d)
	else: call(f, d)
	_focus.call_deferred(); if Game.audio and n not in ["wheel", "choice"]: Game.audio.ui("open")
func _focus() -> void:
	if body == null or P.input.touch: return
	var q := body.find_children("*", "BaseButton", true, false); for b in q: if b.visible and not b.disabled and b.focus_mode == FOCUS_ALL and not b.has_meta("skip"): b.grab_focus(); return
func _wipe() -> void:
	if body: body.queue_free(); body = null
	Engine.time_scale = 1.0; shops.end()
func back() -> void:
	if stack.size(): var s: Array = stack.pop_back(); _build(s[0], s[1])
	else: close()
func close() -> void:
	stack.clear(); _wipe(); open_ = false; hides = false; name_ = ""; Game.paused = false; get_tree().paused = false; P.input.locked = false; P.input.clear(); mouse_filter = MOUSE_FILTER_IGNORE
	if P.input.mouse: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit(); if Game.audio: Game.audio.ui("close")
func again(d = null) -> void: _build(name_, d if d != null else data)
# ------------------------------------------------------------------ building blocks
## A panel; side -1 left, 0 centre, 1 right. Returns the column to fill.
func panel(w: float, title: String, sub := "", side := 0, ic := "", cash := false, x := true) -> VBoxContainer:
	var root := MarginContainer.new(); root.set_anchors_and_offsets_preset(PRESET_FULL_RECT); root.mouse_filter = MOUSE_FILTER_IGNORE; var m: Vector4 = hud.margin; root.add_theme_constant_override("margin_left", int(m.x + 10)); root.add_theme_constant_override("margin_right", int(m.z + 10)); root.add_theme_constant_override("margin_top", int(m.y + 6)); root.add_theme_constant_override("margin_bottom", int(m.w + 6)); add_child(root); body = root
	var pc := PanelContainer.new(); pc.custom_minimum_size.x = minf(w, hud.W - 60); pc.size_flags_horizontal = [SIZE_SHRINK_BEGIN, SIZE_SHRINK_CENTER, SIZE_SHRINK_END][side + 1]; pc.size_flags_vertical = SIZE_SHRINK_CENTER if side == 0 else SIZE_FILL; root.add_child(pc); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 8); pc.add_child(v)
	var h := HBoxContainer.new(); v.add_child(h); if ic: h.add_child(_ic(ic, 40, UI.BRASS))
	var tv := VBoxContainer.new(); tv.add_theme_constant_override("separation", -4); tv.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(tv); tv.add_child(UI.label(title.to_upper(), 36, UI.SALT, UI.stencil)); if sub: tv.add_child(UI.label(sub, 19, UI.DIM, UI.med))
	if cash and Game.econ: var c := UI.label(UI.money(Game.econ.cash), 30, UI.BRASS, UI.bold); c.name = "cash"; h.add_child(c)
	if x: var b := UI.btn("", back, "cross", 46); b.custom_minimum_size.x = 54; b.set_meta("skip", 1); h.add_child(b)
	v.add_child(HSeparator.new()); pc.modulate.a = 0.0; pc.position.x += 30 * side; create_tween().tween_property(pc, "modulate:a", 1.0, 0.14); return v
func scroll(v: Control, h := 0.0) -> VBoxContainer: var s := ScrollContainer.new(); s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.size_flags_vertical = SIZE_EXPAND_FILL; s.size_flags_horizontal = SIZE_EXPAND_FILL; s.custom_minimum_size.y = h; s.follow_focus = true; v.add_child(s); var c := VBoxContainer.new(); c.size_flags_horizontal = SIZE_EXPAND_FILL; c.add_theme_constant_override("separation", 7); s.add_child(c); return c
func _ic(n: String, s: float, col: Color) -> TextureRect: var t := UI.pic(UI.tex(n), s, s); t.modulate = col; return t
func row(v: Control, a: String, b: String, col := UI.SALT, size := 21) -> void: var h := HBoxContainer.new(); var l := UI.label(a, size, UI.DIM, UI.med); l.size_flags_horizontal = SIZE_EXPAND_FILL; l.clip_text = true; h.add_child(l); h.add_child(UI.label(b, size, col, UI.bold)); v.add_child(h)
func item(v: Control, name__: String, sub: String, right: String, call: Callable, ic: Texture2D = null, off := false, col := UI.BRASS) -> UI.Btn:
	var b := UI.btn("", call, "", 62.0 if sub else 50.0); b.disabled = off; var h := HBoxContainer.new(); h.set_anchors_and_offsets_preset(PRESET_FULL_RECT); h.offset_left = 14; h.offset_right = -14; h.mouse_filter = MOUSE_FILTER_IGNORE; b.add_child(h)
	if ic: h.add_child(UI.pic(ic, 74.0 if ic.get_size().x > ic.get_size().y * 1.4 else 38.0, 44))
	var t := VBoxContainer.new(); t.mouse_filter = MOUSE_FILTER_IGNORE; t.alignment = BoxContainer.ALIGNMENT_CENTER; t.size_flags_horizontal = SIZE_EXPAND_FILL; t.add_theme_constant_override("separation", -3); h.add_child(t); var n := UI.label(name__, 23, UI.SALT if not off else Color(UI.SALT, 0.4)); n.clip_text = true; t.add_child(n); if sub: var s := UI.label(sub, 17, UI.DIM, UI.med); s.clip_text = true; t.add_child(s)
	h.add_child(UI.label(right, 23, col if not off else Color(col, 0.4), UI.bold)); v.add_child(b); return b
func para(v: Control, s: String, size := 20, col := UI.DIM) -> Label: var l := UI.para(s, size, col); v.add_child(l); return l
func cash_now() -> void: var c := body.find_child("cash", true, false) if body else null; if c: c.text = UI.money(Game.econ.cash)
# ------------------------------------------------------------------ dialogue choices: game goes on, the player stands still
func choose(who: String, opts: Array, _ped: Node3D = null) -> int:
	if open_: return -1
	_build("choice", [who, opts]); var i: int = await picked; close(); return i
func _choice(d: Array) -> void:
	var root := MarginContainer.new(); root.set_anchors_and_offsets_preset(PRESET_FULL_RECT); root.mouse_filter = MOUSE_FILTER_IGNORE; var m: Vector4 = hud.margin; root.add_theme_constant_override("margin_right", int(m.z + 26)); root.add_theme_constant_override("margin_bottom", int(m.w + 70)); add_child(root); body = root; var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_SHRINK_END; v.size_flags_vertical = SIZE_SHRINK_END; v.custom_minimum_size.x = 380; v.add_theme_constant_override("separation", 7); root.add_child(v)
	if d[0]: v.add_child(UI.label(String(d[0]).to_upper(), 19, UI.BRASS, UI.bold))
	for i in d[1].size():
		var b := UI.btn(str(d[1][i]), func(): picked.emit(i)); var s := UI.box(Color(UI.INK, 0.86), 11, 3, 10); b.add_theme_stylebox_override("normal", s); var s2 := UI.box(Color(UI.DEEP, 0.96), 11, 3, 10); b.add_theme_stylebox_override("hover", s2); v.add_child(b)
# ------------------------------------------------------------------ weapon ring
func _wheel(_d) -> void: var w := GunWheel.new(func(n: String): close(); shops.use_medkit() if n == "medkit" else P.select(n)); add_child(w); body = w; w.grab_focus()
# ------------------------------------------------------------------ map
func _map(_d) -> void:
	var root := Control.new(); root.set_anchors_and_offsets_preset(PRESET_FULL_RECT); add_child(root); body = root; var mv := MapView.new(hud); root.add_child(mv); mv.grab_focus(); var m: Vector4 = hud.margin
	var bar := HBoxContainer.new(); bar.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT); bar.grow_horizontal = GROW_DIRECTION_BEGIN; bar.offset_left = -430 - m.z; bar.offset_right = -m.z - 8; bar.offset_top = m.y + 4; bar.alignment = BoxContainer.ALIGNMENT_END; root.add_child(bar)
	var solid := func(b: UI.Btn): b.add_theme_stylebox_override("normal", UI.box(Color(UI.INK, 0.88), 10, 3, 10)); b.set_meta("skip", 1); bar.add_child(b)
	var clr := UI.btn("Clear", func(): hud.unblip("mark"); hud.unguide(); again(), "pin"); solid.call(clr); clr.visible = hud.blips.has("mark"); solid.call(UI.btn("Me", func(): var p := P.global_position; mv.c = Vector2(p.x, p.z), "arrow")); var cb := UI.btn("", back, "cross"); cb.custom_minimum_size.x = 60; solid.call(cb)
	var info := PanelContainer.new(); info.set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT); info.offset_left = m.x + 4; info.offset_top = -150 - m.w; info.offset_bottom = -m.w - 4; info.offset_right = 420; info.visible = false; root.add_child(info); var lb := VBoxContainer.new(); info.add_child(lb)
	mv.on_pick = func(w: Vector2, b: Dictionary):
		for c in lb.get_children(): c.queue_free()
		info.visible = true; var p := Vector3(w.x, Game.world.height(w.x, w.y), w.y); var d := P.global_position.distance_to(p); lb.add_child(UI.label(b.l if b.size() and b.l else Nav.area(p), 25, UI.SALT, UI.bold)); lb.add_child(UI.label("%d m away" % int(d), 19, UI.DIM, UI.med)); lb.add_child(UI.btn("Set waypoint", func(): hud.waypoint(p); info.visible = false; clr.visible = true, "pin"))
# ------------------------------------------------------------------ pause
func _pause(_d) -> void:
	var v := panel(400, "Saltline", "%s, day %d, %02d:%02d" % [Nav.area(P.global_position), Game.sky.day, int(Game.sky.hour), int(fmod(Game.sky.hour, 1.0) * 60)], -1)
	v.add_child(UI.btn("Resume", close, "right")); v.add_child(UI.btn("Map", func(): show_("map"), "map")); v.add_child(UI.btn("Phone", func(): show_("phone"), "phone")); v.add_child(UI.btn("Record", func(): show_("record"), "chart")); v.add_child(UI.btn("Save", func(): show_("save"), "save")); v.add_child(UI.btn("Load", func(): show_("load"), "reload")); v.add_child(UI.btn("Settings", func(): show_("settings"), "gear"))
	if Game.story and Game.story.has_method("can_quit") and Game.story.can_quit(): v.add_child(UI.btn("Abandon job", func(): close(); Game.story.quit_job(), "cross"))
	v.add_child(UI.btn("Main menu", func(): show_("sure", ["Leave the game?", "Anything since your last save is lost.", "Main menu", func(): Store.boot = ""; Store.again()]), "house"))
func _sure(d: Array) -> void: var v := panel(470, d[0], "", 0); para(v, d[1]); v.add_child(UI.btn(d[2], d[3], "check")); v.add_child(UI.btn("Cancel", back, "cross"))
# ------------------------------------------------------------------ phone
func _phone(_d) -> void:
	var v := panel(430, P.who.capitalize() + "'s phone", "%02d:%02d   %s" % [int(Game.sky.hour), int(fmod(Game.sky.hour, 1.0) * 60), "Rain" if Game.sky.rain > 0.2 else ("Night" if Game.sky.night > 0.6 else "Clear")], 1, "", true); var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); v.add_child(g)
	for a in [["Jobs", "case", "jobs"], ["Bank", "bank", "bank"], ["Property", "house", "property"], ["News", "chart", "news"], ["Ledger", "cash", "ledger"], ["Cover", "card", "card"], ["Taxi", "taxi", "taxi"], ["Photo", "cam", "photo"]]:
		var b := UI.btn("", func(): show_(a[2]), "", 86); b.custom_minimum_size.x = 91; var q := VBoxContainer.new(); q.set_anchors_and_offsets_preset(PRESET_FULL_RECT); q.mouse_filter = MOUSE_FILTER_IGNORE; q.alignment = BoxContainer.ALIGNMENT_CENTER; b.add_child(q); q.add_child(_ic(a[1], 38, UI.BRASS)); var l := UI.label(a[0], 18); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; q.add_child(l); g.add_child(b)
	v.add_child(UI.label("CONTACTS", 17, UI.DIM, UI.bold)); var c := scroll(v)
	var L: Array = Game.story.contacts() if Game.story and Game.story.has_method("contacts") else []
	for q in L: item(c, q.n, q.t, "", func(): close(); q.call.call(), UI.face_tex(q.f), q.get("off", false))
	if L.is_empty(): para(c, "Nobody to call yet.")
func _photo(_d) -> void: close(); if Game.story and Game.story.has_method("photo_mode"): Game.story.photo_mode()
func _jobs(_d) -> void:
	var v := panel(560, "Jobs", "Story, odd jobs and races", 1, "case"); var c := scroll(v)
	for q in (Game.story.board_list() if Game.story else []): item(c, q.n, q.t, q.r, func(): close(); q.call.call(), UI.tex(q.ic), q.get("off", false), UI.GREEN if q.get("done", false) else UI.BRASS)
# ------------------------------------------------------------------ record, ledger, news, bill
func _record(_d) -> void:
	var v := panel(520, "Record", "What you've been up to", -1, "chart"); var c := scroll(v); var S: Dictionary = P.stats; var E = Game.econ; var T: Dictionary = Game.story.tally() if Game.story and Game.story.has_method("tally") else {}
	for k in T: row(c, k, str(T[k]), UI.BRASS)
	row(c, "Worth", UI.money(E.worth()), UI.BRASS); row(c, "Earned", UI.money(E.totals.earned)); row(c, "Spent", UI.money(E.totals.spent)); row(c, "On foot", "%.1f km" % (S.foot * 0.001)); row(c, "Driven", "%.1f km" % (S.drive * 0.001)); row(c, "Shots fired", str(S.shots)); row(c, "Knocked down", str(S.downs)); row(c, "Glass floats", "%d of 30" % E.floats); row(c, "Businesses", "%d of 7" % E.own.keys().filter(func(x): return E.BIZ.has(x)).size()); row(c, "Day", str(Game.sky.day))
func _ledger(_d) -> void:
	var v := panel(620, "Ledger", "Money in, money out", 1, "cash", true); var E = Game.econ; var ch := Bars.new(); ch.custom_minimum_size.y = 128; v.add_child(ch); var c := scroll(v)
	for e in E.ledger.slice(0, 60): row(c, "Day %d  %02d:%02d   %s" % [e.d, int(e.h), int(fmod(e.h, 1.0) * 60), e.r], ("+" if e.n > 0 else "") + UI.money(e.n), UI.GREEN if e.n > 0 else UI.RUST, 20)
	if E.ledger.is_empty(): para(c, "Nothing yet. Go and earn something.")
class Bars extends Control:
	func _draw() -> void:
		var D: Dictionary = Game.econ.days; var K := D.keys(); K.sort(); K = K.slice(-10); var m := 1.0; for k in K: m = maxf(m, maxf(D[k][0], D[k][1]))
		var w := size.x / 10.0; var h := size.y - 26.0; draw_line(Vector2(0, h), Vector2(size.x, h), Color(UI.SALT, 0.25), 1.0)
		for i in K.size(): var q: Array = D[K[i]]; var x := i * w; draw_rect(Rect2(x + 6, h - h * q[0] / m, w * 0.36, h * q[0] / m), UI.TIDE); draw_rect(Rect2(x + 8 + w * 0.36, h - h * q[1] / m, w * 0.36, h * q[1] / m), UI.RUST); UI.text(self, Vector2(x + w * 0.45, size.y - 6), "Day %d" % K[i], 15, UI.DIM, 1, UI.med, 0.0)
		UI.text(self, Vector2(size.x - 4, 15), "in", 16, UI.TIDE, 2, UI.bold, 0.0); UI.text(self, Vector2(size.x - 24, 15), "out", 16, UI.RUST, 2, UI.bold, 0.0)
func _news(_d) -> void:
	var v := panel(760, "The Maren Ledger", "Day %d, two dollars" % Game.sky.day, 0, "chart"); var E = Game.econ
	if E.news.is_empty(): para(v, "A quiet day in Port Maren. Prices are close to normal.", 23, UI.SALT)
	for e in E.news: para(v, e.t, 24, UI.SALT); para(v, "Expected to last %d more %s." % [e.left, "day" if e.left == 1 else "days"], 17)
	v.add_child(HSeparator.new()); v.add_child(UI.label("CARGO PRICES", 18, UI.BRASS, UI.bold)); var g := GridContainer.new(); g.columns = 6; g.add_theme_constant_override("h_separation", 18); g.add_theme_constant_override("v_separation", 3); v.add_child(g); g.add_child(UI.label("", 18))
	for n in E.POSTS: g.add_child(UI.label(n, 16, UI.DIM, UI.med))
	for k in E.GOODS:
		g.add_child(UI.label(E.GOODS[k][0], 20)); var lo := 1e9; var hi := 0.0; for n in E.POSTS: var p: float = E.good_price(n, k); lo = minf(lo, p); hi = maxf(hi, p)
		for n in E.POSTS: var p: float = E.good_price(n, k); g.add_child(UI.label(UI.money(p), 20, UI.GREEN if p == lo else (UI.RUST if p == hi else UI.SALT), UI.bold))
	para(v, "Green is the cheapest place to buy, red pays the most.", 17)
func _bill(d: Dictionary) -> void:
	var v := panel(500, "St. Aldwyn Hospital" if d.kind == "hospital" else "Port Maren Police", "Patient: " + P.who.capitalize() + " Calloway" if d.kind == "hospital" else "Released on payment", 0, "medic" if d.kind == "hospital" else "badge", false, false)
	for l in d.lines: row(v, l[0], UI.money(l[1]) if l[1] > 0 else "")
	v.add_child(HSeparator.new()); if d.kind == "hospital": row(v, "Health card: " + d.cover, ("-" + UI.money(d.sum - d.due)) if d.due < d.sum else "none", UI.TIDE)
	row(v, "To pay", UI.money(d.due), UI.BRASS, 26); if d.rest > 0.5: para(v, "You were %s short. Ledger Bank added it to your loan." % UI.money(d.rest))
	if d.half: para(v, "Half your ammunition went missing on the way in.")
	if d.kind == "police" and Game.econ.evidence.size(): para(v, "Your weapons are at the front desk. They will sell them back to you.")
	v.add_child(UI.btn("Sign and leave", close, "check"))
# ------------------------------------------------------------------ settings, saves, credits
func _settings(_d) -> void:
	var v := panel(700, "Settings", "", 0, "gear"); var c := scroll(v, minf(hud.H - 190, 520)); var S := Store.set_
	var head := func(s: String): c.add_child(UI.gap(2)); c.add_child(UI.label(s.to_upper(), 18, UI.BRASS, UI.bold))
	var pick_ := func(label: String, key: String, names: Array):
		var h := HBoxContainer.new(); var l := UI.label(label, 22); l.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(l); var me_ := []; var b := UI.btn(names[int(S[key])], func(): S[key] = (int(S[key]) + 1) % names.size(); me_[0].text = names[int(S[key])]; Store.apply(), "", 42); me_.append(b); b.custom_minimum_size.x = 260; h.add_child(b); c.add_child(h)
	var slide := func(label: String, key: String, lo: float, hi: float):
		var h := HBoxContainer.new(); var l := UI.label(label, 22); l.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(l); var s := HSlider.new(); s.min_value = lo; s.max_value = hi; s.step = (hi - lo) / 20.0; s.value = float(S[key]); s.custom_minimum_size = Vector2(260, 40); s.value_changed.connect(func(x): S[key] = x; Store.apply()); h.add_child(s); c.add_child(h)
	head.call("Graphics"); pick_.call("Quality", "quality", ["Low", "Medium", "High", "Ultra"]); slide.call("Brightness", "bright", 0.7, 1.7); slide.call("Sharpness (resolution)", "scale", 0.5, 1.0); pick_.call("Adjust sharpness by itself", "auto", ["Off", "On"]); slide.call("Traffic and crowds", "crowd", 0.4, 1.5); pick_.call("Frame rate limit", "fps", ["30", "60", "Unlimited"]); pick_.call("Show frame rate", "showfps", ["Off", "On"]); c.add_child(UI.btn("Performance test", func(): show_("bench"), "chart"))
	head.call("Sound"); slide.call("Effects", "sfx", 0, 1); slide.call("Radio", "music", 0, 1); slide.call("Voices", "voice", 0, 1); pick_.call("Subtitles", "subs", ["Off", "On", "Large"])
	head.call("Controls"); slide.call("Camera speed", "sens", 0.3, 2.5); pick_.call("Invert up and down", "invert", ["Off", "On"]); pick_.call("Steering", "steer", ["Stick", "Buttons", "Tilt"]); slide.call("Button size", "btn", 0.75, 1.4); slide.call("Button visibility", "btna", 0.2, 1.0); pick_.call("Left-handed layout", "lefty", ["Off", "On"]); pick_.call("Aim assist", "assist", ["Off", "On"]); pick_.call("Vibration", "haptic", ["Off", "On"]); pick_.call("Camera shake", "shake", ["Off", "On"])
	head.call("Game"); pick_.call("Difficulty", "hard", ["Easy", "Normal", "Hard"]); pick_.call("Blood", "blood", ["Off", "Normal", "Heavy"]); c.add_child(UI.btn("Credits", func(): show_("credits"), "heart"))
## The built-in performance test: rides through the towns, then a report to copy and send
func _bench(_d) -> void:
	var v := panel(860, "Performance test", "", 0, "chart"); var old := FileAccess.get_file_as_string("user://performance.txt") if FileAccess.file_exists("user://performance.txt") else ""; var job: bool = Game.story != null and Game.story.has_method("on_job") and Game.story.on_job()
	para(v, "Rides through the towns and the country by day and by night and measures every picture. It takes about four minutes. Three fingers on the screen end it early. Afterwards your game goes on where you left it.")
	if job: para(v, "Finish your job first.")
	else: v.add_child(UI.btn("Start the test", func(): close(); Game.main.measure(), "right"))
	if old == "": return
	v.add_child(UI.btn("Copy the last report", func(): DisplayServer.clipboard_set(old); hud.toast("Report copied", "check"), "save")); para(scroll(v, minf(hud.H - 350, 330)), old, 15, UI.SALT)
func _save(_d) -> void: _slots(true)
func _load(_d) -> void: _slots(false)
func _slots(w: bool) -> void:
	var v := panel(560, "Save" if w else "Load", "", 0, "save" if w else "reload"); if w and Game.story and Game.story.has_method("on_job") and Game.story.on_job(): para(v, "You can't save in the middle of a job."); return
	for i in ([1, 2, 3] if w else [0, 1, 2, 3]):
		var s := Store.peek(i); var nm: String = "Autosave" if i == 0 else "Slot %d" % i
		item(v, nm, s.get("line", "Empty"), s.get("cash", ""), (func(): Store.save(i); hud.toast("Game saved", "save"); again()) if w else (func(): Store.load_(i)), UI.face_tex(s.who) if s.has("who") else null, not w and s.is_empty())
func _credits(_d) -> void:
	var v := panel(760, "Credits", "Saltline, an original game set in the invented city of Port Maren", 0, "heart"); var c := scroll(v, minf(hud.H - 190, 480)); var f := FileAccess.get_file_as_string("res://CREDITS.txt") if FileAccess.file_exists("res://CREDITS.txt") else ""; para(c, f, 19, UI.SALT)
# ------------------------------------------------------------------ after a job
func _result(d: Dictionary) -> void:
	var v := panel(520, d.title, d.get("sub", ""), 0, d.get("ic", "check"), false, false); for l in d.lines: row(v, l[0], l[1], l[2] if l.size() > 2 else UI.SALT)
	if d.has("text"): para(v, d.text)
	if d.has("retry"): v.add_child(UI.btn("Try again", func(): close(); d.retry.call(), "reload"))
	v.add_child(UI.btn("Carry on", close, "right"))
# ------------------------------------------------------------------ title screen and choosing who you play
func _title(_d) -> void:
	var root := Control.new(); root.set_anchors_and_offsets_preset(PRESET_FULL_RECT); root.mouse_filter = MOUSE_FILTER_IGNORE; add_child(root); body = root; var m: Vector4 = hud.margin
	var g := GradientTexture2D.new(); var gr := Gradient.new(); gr.colors = PackedColorArray([Color(UI.INK, 0.86), Color(UI.INK, 0.5), Color(UI.INK, 0.0)]); gr.offsets = PackedFloat32Array([0.0, 0.45, 1.0]); g.gradient = gr; g.width = 128; g.height = 4
	var sh := TextureRect.new(); sh.texture = g; sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; sh.stretch_mode = TextureRect.STRETCH_SCALE; sh.set_anchors_and_offsets_preset(PRESET_LEFT_WIDE); sh.offset_right = 620; sh.mouse_filter = MOUSE_FILTER_IGNORE; root.add_child(sh)
	var v := VBoxContainer.new(); v.set_anchors_and_offsets_preset(PRESET_LEFT_WIDE); v.offset_left = m.x + 46; v.offset_right = m.x + 400; v.offset_top = m.y + 26; v.offset_bottom = -m.w - 26; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 7); root.add_child(v)
	var t := UI.label("SALTLINE", 104, UI.SALT, UI.stencil); t.add_theme_color_override("font_shadow_color", Color(UI.RUST, 0.95)); t.add_theme_constant_override("shadow_offset_x", 5); t.add_theme_constant_override("shadow_offset_y", 5); v.add_child(t); var u := UI.label("PORT MAREN IS WHERE IT WASHES UP", 21, UI.BRASS, UI.bold); v.add_child(u); v.add_child(UI.gap(20))
	var n := Store.newest(); var h := 48.0 if hud.H > 640 else 43.0
	if n >= 0: var q := Store.peek(n); v.add_child(UI.btn("Continue", func(): _loading(); Store.load_.call_deferred(n), "right", h)); v.add_child(UI.label("      " + String(q.get("line", "")) + "   " + String(q.get("cash", "")), 17, UI.DIM, UI.med))
	v.add_child(UI.btn("New game", func(): show_("lead"), "run", h)); var l := UI.btn("Load", func(): show_("load"), "reload", h); l.disabled = n < 0; v.add_child(l); v.add_child(UI.btn("Settings", func(): show_("settings"), "gear", h)); v.add_child(UI.btn("Credits", func(): show_("credits"), "heart", h))
	if not OS.has_feature("mobile"): v.add_child(UI.btn("Quit", func(): get_tree().quit(), "exit", h))
	for b in v.get_children(): if b is UI.Btn: b.add_theme_stylebox_override("normal", UI.box(Color(UI.INK, 0.42), 9, 2))
	root.modulate.a = 0.0; create_tween().tween_property(root, "modulate:a", 1.0, 0.8)
func _loading() -> void:
	hud.fade(1.0, 0.0); var l := UI.label("Loading Port Maren…", 26, UI.DIM, UI.med); l.set_anchors_and_offsets_preset(PRESET_CENTER); add_child(l)
func _lead(_d) -> void:
	var v := panel(860, "Who comes home?", "The other one stays on the radio. You can't change your mind later.", 0, "", false, false); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 18); v.add_child(h)
	for q in [["jude", "Jude Calloway", "Left to drive long-haul. Fixes things by hitting them, mostly with success."], ["wren", "Wren Calloway", "Left to race other people's cars. Came back with better reflexes and no car."]]:
		var b := UI.btn("", func(): Game.story.new_game(q[0]), "", 372); b.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(b); var c := VBoxContainer.new(); c.set_anchors_and_offsets_preset(PRESET_FULL_RECT); c.offset_left = 16; c.offset_right = -16; c.offset_top = 12; c.offset_bottom = -12; c.mouse_filter = MOUSE_FILTER_IGNORE; b.add_child(c)
		var f := UI.pic(UI.face_tex(q[0]), 230, 230); f.size_flags_horizontal = SIZE_SHRINK_CENTER; c.add_child(f); c.add_child(UI.label(q[1], 30, UI.SALT, UI.bold)); c.add_child(UI.para(q[2], 19))
	v.add_child(UI.btn("Back", back, "left"))
func _bring(_d) -> void:
	var v := panel(520, "Bring me a car", "Abena drives it over for " + UI.money(60), 1, "car", true); var c := scroll(v); var E = Game.econ
	for i in E.garage.size(): var q: Dictionary = E.garage[i]; item(c, Vehicle.LABEL[q.id], "In good shape" if float(q.get("hp", 1.0)) > 0.8 else "Has seen better days", UI.money(60), func(): close(); Game.story.deliver(i), null, E.cash < 60)
