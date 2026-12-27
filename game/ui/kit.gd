class_name UI
## Shared look of the interface: colours, fonts, icons, panels, buttons.
const INK := Color("0d181e"); const DEEP := Color("14272f"); const SALT := Color("f3efe4"); const RUST := Color("e4572e"); const BRASS := Color("e9b44c"); const TIDE := Color("35b5a6"); const STEEL := Color("8fb0c0"); const DIM := Color("a7b6b8"); const BLUE := Color("4a93ea"); const GREEN := Color("7fc26a")
const FACE := ["jude", "wren", "pell", "haran", "tully", "abena", "nadia", "crow"]
static var stencil: Font; static var bold: Font; static var semi: Font; static var med: Font; static var sheet: Texture2D; static var faces: Texture2D; static var arms: Texture2D; static var theme: Theme; static var k := 1.0
static func setup() -> void:
	if theme: return
	stencil = load("res://art/ui/SairaStencilOne-Regular.ttf"); bold = load("res://art/ui/BarlowCondensed-Bold.ttf"); semi = load("res://art/ui/BarlowCondensed-SemiBold.ttf"); med = load("res://art/ui/BarlowCondensed-Medium.ttf"); sheet = load("res://art/ui/icons.png"); faces = load("res://art/ui/faces.png"); arms = load("res://art/ui/arms.png")
	var t := Theme.new(); theme = t; t.default_font = semi; t.default_font_size = 23
	t.set_stylebox("normal", "Button", box(Color(SALT, 0.07), 9, 2)); t.set_stylebox("hover", "Button", box(Color(SALT, 0.18), 9, 2)); t.set_stylebox("pressed", "Button", box(RUST, 9, 2)); t.set_stylebox("disabled", "Button", box(Color(SALT, 0.03), 9, 2)); var fo := box(SALT, 9, 2); t.set_stylebox("focus", "Button", StyleBoxEmpty.new()); t.set_stylebox("hover_pressed", "Button", fo)
	t.set_color("font_color", "Button", SALT); t.set_color("font_hover_color", "Button", SALT); t.set_color("font_pressed_color", "Button", SALT); t.set_color("font_focus_color", "Button", SALT); t.set_color("font_disabled_color", "Button", Color(SALT, 0.32)); t.set_color("font_hover_pressed_color", "Button", INK); t.set_constant("h_separation", "Button", 10); t.set_color("icon_normal_color", "Button", SALT); t.set_color("icon_disabled_color", "Button", Color(SALT, 0.3))
	t.set_color("font_color", "Label", SALT); t.set_color("default_color", "RichTextLabel", SALT); t.set_font("normal_font", "RichTextLabel", med); t.set_font("bold_font", "RichTextLabel", bold); t.set_font_size("normal_font_size", "RichTextLabel", 22); t.set_font_size("bold_font_size", "RichTextLabel", 22)
	t.set_stylebox("panel", "PanelContainer", box(Color(INK, 0.88), 16, 3, 18)); t.set_stylebox("panel", "Panel", box(Color(INK, 0.88), 16, 3)); t.set_constant("separation", "VBoxContainer", 8); t.set_constant("separation", "HBoxContainer", 10)
	var sl := StyleBoxFlat.new(); sl.bg_color = Color(SALT, 0.16); sl.content_margin_top = 5; sl.content_margin_bottom = 5; var sa := sl.duplicate(); sa.bg_color = TIDE; t.set_stylebox("slider", "HSlider", sl); t.set_stylebox("grabber_area", "HSlider", sa); t.set_stylebox("grabber_area_highlight", "HSlider", sa); var gi := _knob(SALT, 26); t.set_icon("grabber", "HSlider", gi); t.set_icon("grabber_highlight", "HSlider", _knob(BRASS, 26)); t.set_icon("grabber_disabled", "HSlider", gi)
	var sc := StyleBoxFlat.new(); sc.bg_color = Color(SALT, 0.06); sc.content_margin_left = 4; sc.content_margin_right = 4; var sg := sc.duplicate(); sg.bg_color = Color(SALT, 0.42); t.set_stylebox("scroll", "VScrollBar", sc); t.set_stylebox("grabber", "VScrollBar", sg); t.set_stylebox("grabber_highlight", "VScrollBar", sg); t.set_stylebox("grabber_pressed", "VScrollBar", sg)
	t.set_stylebox("separator", "HSeparator", _line(Color(SALT, 0.18)))
static func _line(c: Color) -> StyleBoxLine: var l := StyleBoxLine.new(); l.color = c; l.thickness = 1; return l
static func _knob(c: Color, n: int) -> ImageTexture:
	var im := Image.create(n, n, false, Image.FORMAT_RGBA8); var h := (n - 1) * 0.5
	for y in n: for x in n: im.set_pixel(x, y, Color(c, clampf(h - Vector2(x - h, y - h).length() + 0.3, 0, 1)))
	return ImageTexture.create_from_image(im)
## Flat panel with cut corners. which: 1 = one corner (top right), 2 = bottom right, 3 = top right + bottom left
static func box(c: Color, cut := 12, which := 3, pad := 10) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = c; s.corner_detail = 1; s.anti_aliasing = true; s.content_margin_left = pad + 4; s.content_margin_right = pad + 4; s.content_margin_top = pad - 2; s.content_margin_bottom = pad - 2
	if which & 1: s.corner_radius_top_right = cut
	if which == 2: s.corner_radius_bottom_right = cut
	if which == 3: s.corner_radius_bottom_left = cut
	return s
static func cell(n: String) -> Rect2: var i: int = Icons.I.get(n, 0); return Rect2((i % 8) * 96, (i / 8) * 96, 96, 96)
static func tex(n: String) -> AtlasTexture: var a := AtlasTexture.new(); a.atlas = sheet; a.region = cell(n); return a
static func face_tex(who: String) -> AtlasTexture: var i := maxi(FACE.find(who), 0); var a := AtlasTexture.new(); a.atlas = faces; a.region = Rect2((i % 4) * 256, (i / 4) * 256, 256, 256); return a
static func arm_cell(n: String) -> Rect2: var i := int(ArmIcons.I.get(n, 0)); return Rect2((i % 4) * 256, (i / 4) * 128, 256, 128)
static func arm_tex(n: String) -> AtlasTexture: var a := AtlasTexture.new(); a.atlas = arms; a.region = arm_cell(n); return a
static func icon(ci: CanvasItem, n: String, c: Vector2, s: float, col := SALT, ang := 0.0) -> void:
	if ang == 0.0: ci.draw_texture_rect_region(sheet, Rect2(c - Vector2.ONE * s * 0.5, Vector2.ONE * s), cell(n), col); return
	ci.draw_set_transform(c, ang); ci.draw_texture_rect_region(sheet, Rect2(-Vector2.ONE * s * 0.5, Vector2.ONE * s), cell(n), col); ci.draw_set_transform(Vector2.ZERO)
## Plain forms out of the icon sheet. Rectangles of one and the same picture reach the graphics chip as one stroke, polygons and lines one by one
static func disc(ci: CanvasItem, c: Vector2, r: float, col: Color) -> void: ci.draw_texture_rect_region(sheet, Rect2(c - Vector2(r, r) * 1.02, Vector2(r, r) * 2.04), Rect2(0, Icons.FORMS, 192, 192), col)
static func ring(ci: CanvasItem, c: Vector2, r: float, col: Color) -> void: ci.draw_texture_rect_region(sheet, Rect2(c - Vector2(r, r) * 1.02, Vector2(r, r) * 2.04), Rect2(192, Icons.FORMS, 192, 192), col)
static func fill(ci: CanvasItem, r: Rect2, col: Color) -> void: ci.draw_texture_rect_region(sheet, r, Rect2(400, Icons.FORMS + 16, 64, 64), col)
static func north(ci: CanvasItem, c: Vector2, s: float, col: Color) -> void: ci.draw_texture_rect_region(sheet, Rect2(c - Vector2.ONE * s * 0.5, Vector2.ONE * s), Rect2(576, Icons.FORMS, 96, 96), col)
static func line(ci: CanvasItem, a: Vector2, b: Vector2, w: float, col: Color) -> void:
	var d := b - a; ci.draw_set_transform(a, d.angle()); ci.draw_texture_rect_region(sheet, Rect2(0, -w * 0.6, d.length(), w * 1.2), Rect2(496, Icons.FORMS + 0.5, 64, 7), col); ci.draw_set_transform(Vector2.ZERO)
## A disc (n = 0) or ring (n = 1) drawn out in height by `tall` above and below its middle
static func stadium(ci: CanvasItem, c: Vector2, r: float, tall: float, n: int, col: Color) -> void:
	var R := r * 1.02; var x := 192.0 * n; var y := float(Icons.FORMS); ci.draw_texture_rect_region(sheet, Rect2(c.x - R, c.y - tall - R, R * 2, R), Rect2(x, y, 192, 96), col); ci.draw_texture_rect_region(sheet, Rect2(c.x - R, c.y - tall, R * 2, tall * 2), Rect2(x, y + 95.5, 192, 1), col); ci.draw_texture_rect_region(sheet, Rect2(c.x - R, c.y + tall, R * 2, R), Rect2(x, y + 96, 192, 96), col)
## align: 0 left, 1 centre, 2 right of `at` (which lies on the baseline)
static func text(ci: CanvasItem, at: Vector2, s: String, size := 20, col := SALT, align := 0, f: Font = null, shade := 0.7) -> float:
	var fo := f if f else semi; var w := fo.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x; var p := at - Vector2(w * 0.5 * align, 0)
	if shade > 0.0: ci.draw_string_outline(fo, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, maxi(3, size / 6), Color(INK, shade * col.a))
	ci.draw_string(fo, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col); return w
static func slab(ci: CanvasItem, r: Rect2, cut: float, col: Color, line := Color(0, 0, 0, 0)) -> void:
	var P := PackedVector2Array([r.position, r.position + Vector2(r.size.x - cut, 0), r.position + Vector2(r.size.x, cut), r.end, r.position + Vector2(cut, r.size.y), r.position + Vector2(0, r.size.y - cut)]); ci.draw_colored_polygon(P, col)
	if line.a > 0.0: P.append(P[0]); ci.draw_polyline(P, line, 1.5, true)
static func skew(ci: CanvasItem, r: Rect2, k_: float, col: Color) -> void: ci.draw_colored_polygon(PackedVector2Array([r.position + Vector2(k_, 0), r.position + Vector2(r.size.x + k_, 0), r.end, r.position + Vector2(0, r.size.y)]), col)
static func money(n: float) -> String:
	var s := str(absi(int(round(n)))); var o := ""; var c := 0
	for i in range(s.length() - 1, -1, -1):
		o = s[i] + o; c += 1
		if c % 3 == 0 and i > 0: o = "," + o
	return ("-$" if n < -0.5 else "$") + o
static func label(s: String, size := 22, col := SALT, f: Font = null) -> Label: var l := Label.new(); l.text = s; l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.add_theme_font_override("font", f if f else semi); return l
static func para(s: String, size := 20, col := DIM, w := 0.0) -> Label: var l := label(s, size, col, med); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = w; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; return l
static func btn(s: String, call: Callable, ic := "", h := 50.0) -> Btn:
	var b := Btn.new(); b.text = s; b.custom_minimum_size = Vector2(0, h); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.pressed.connect(func(): _click(call))
	if ic: b.icon = tex(ic); b.expand_icon = true; b.add_theme_constant_override("icon_max_width", 26)
	return b
static func _click(call: Callable) -> void:
	if Game.audio: Game.audio.ui("click")
	call.call()
static func pic(t: Texture2D, w: float, h: float) -> TextureRect: var r := TextureRect.new(); r.texture = t; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; r.custom_minimum_size = Vector2(w, h); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; return r
static func gap(h: float) -> Control: var c := Control.new(); c.custom_minimum_size = Vector2(h, h); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; return c
## Button with a salt-coloured edge that fills when it has the focus
class Btn extends Button:
	var tint := UI.BRASS; var _f := 0.0
	func _init() -> void: focus_mode = Control.FOCUS_ALL; mouse_entered.connect(_over); focus_entered.connect(_moved)
	func _over() -> void:
		if not disabled and is_visible_in_tree(): grab_focus()
	func _moved() -> void:
		if Game.audio: Game.audio.ui("move")
	func _process(dt: float) -> void:
		var w := 1.0 if has_focus() and not disabled else 0.0
		if absf(_f - w) > 0.01: _f = lerpf(_f, w, 1.0 - exp(-18.0 * dt)); queue_redraw()
	func _draw() -> void:
		draw_rect(Rect2(0, 0, 3.0 + _f * 3.0, size.y), Color(tint, 0.35 + _f * 0.65))
		if _f > 0.02: draw_rect(Rect2(6, 0, size.x - 15, size.y), Color(tint, 0.15 * _f)); draw_line(Vector2(6, size.y - 1), Vector2(6 + (size.x - 15) * _f, size.y - 1), Color(tint, _f), 2.0)
