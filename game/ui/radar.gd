class_name Radar extends Control
## Small map: a chart tile with cut corners that turns with the camera, shows the way to the target, and marks what matters nearby.
const CLIP := "shader_type canvas_item;
uniform vec4 box; uniform float cut = 18.0; varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() { vec2 p = wp - box.xy; vec2 q = abs(p) - box.zw; float d = max(max(q.x, q.y), max(p.x - p.y, p.y - p.x) * 0.7071 - (box.z + box.w - cut) * 0.7071); COLOR.a *= clamp(0.5 - d, 0.0, 1.0); }"
var hud; var under := Control.new(); var over := Control.new(); var mat := ShaderMaterial.new(); var zoom := 1.05; var M := Transform2D(); var mid := Vector2.ZERO; var here := Vector3.ZERO; var t := 0.0
func _init(h) -> void:
	hud = h; custom_minimum_size = Vector2(196, 148); size = custom_minimum_size; mouse_filter = MOUSE_FILTER_IGNORE; var s := Shader.new(); s.code = CLIP; mat.shader = s; under.material = mat
	for c: Control in [under, over]: add_child(c); c.set_anchors_and_offsets_preset(PRESET_FULL_RECT); c.mouse_filter = MOUSE_FILTER_IGNORE
	under.draw.connect(_map); over.draw.connect(_frame)
func at(p: Vector3) -> Vector2: return mid + M.basis_xform(Vector2(p.x - here.x, p.z - here.z))
func _process(dt: float) -> void:
	if not is_visible_in_tree() or Game.player == null: return
	t += dt; var P = Game.player; here = P.global_position; var v: float = P.vel().length(); zoom = lerpf(zoom, clampf(1.15 - v * 0.018, 0.52, 1.15), 1.0 - exp(-1.5 * dt)); var y: float = Game.cam.yaw; M = Transform2D(Vector2(-cos(y), -sin(y)) * zoom, Vector2(sin(y), -cos(y)) * zoom, Vector2.ZERO); mid = Vector2(size.x * 0.5, size.y * (0.56 + minf(v * 0.006, 0.16))); mat.set_shader_parameter("box", Vector4(global_position.x + size.x * 0.5, global_position.y + size.y * 0.5, size.x * 0.5 - 1.0, size.y * 0.5 - 1.0)); under.queue_redraw(); over.queue_redraw()
func _map() -> void:
	var c := under; c.draw_rect(Rect2(Vector2.ZERO, size), Color("34505e")); c.draw_set_transform_matrix(Transform2D(M.x, M.y, mid - M.basis_xform(Vector2(here.x, here.z)))); c.draw_texture_rect(hud.map, Rect2(-1536, -1536, 3072, 3072), false, Color(0.92, 0.95, 0.96)); c.draw_set_transform_matrix(Transform2D())
	var L = Game.law
	if L and L.level > 0:
		var r: float = L.radius() * zoom; var q := at(L.last_pos); var p := 0.5 + 0.5 * sin(t * 6.0); var col := UI.RUST.lerp(UI.BLUE, p) if not L.searching else UI.BRASS; c.draw_circle(q, r, Color(col, 0.20)); c.draw_arc(q, r, 0, TAU, 40, Color(col, 0.8), 2.0, true)
	if hud.way.size() > 1:
		var W := PackedVector2Array(); var i0: int = maxi(hud.way_i - 1, 0); var last := at(here)
		if hud.way_i > 0: W.append(last)
		for i in range(maxi(hud.way_i, i0), mini(hud.way.size(), hud.way_i + 90)): W.append(at(hud.way[i]))
		if W.size() > 1: c.draw_polyline(W, Color(UI.INK, 0.55), 8.5); c.draw_polyline(W, hud.way_col, 5.0)
	if L:
		for u in L.units: if u.v and is_instance_valid(u.v): _dot(at(u.v.global_position), 5.0, UI.RUST if fmod(t * 3.0 + hash(u.v.get_instance_id()) % 7 * 0.3, 1.0) < 0.5 else UI.BLUE)
		for p: Ped in L.cops: if is_instance_valid(p) and not p.dead(): _dot(at(p.global_position), 3.6, UI.BLUE)
	for p: Ped in Game.crowd.peds:
		if p.dead() or p.team == "civ" or p.team == "police": continue
		if p.team == "ally": _dot(at(p.global_position), 4.2, UI.TIDE)
		elif p.foe != null or p.tag == "hostile": UI.icon(c, "enemy", at(p.global_position), 15.0, UI.RUST)
	for b: Dictionary in hud.shown: _blip(b)
func _dot(q: Vector2, r: float, col: Color) -> void: if Rect2(Vector2.ZERO, size).grow(6).has_point(q): under.draw_circle(q, r + 1.6, Color(UI.INK, 0.75)); under.draw_circle(q, r, col)
func _blip(b: Dictionary) -> void:
	var p: Vector3 = hud.blip_pos(b); var q := at(p); var s: float = b.get("s", 20.0); var R := Rect2(Vector2.ZERO, size).grow(-s * 0.55)
	if not R.has_point(q):
		if not b.get("pin", false): return
		var d := q - mid; var k := 1.0
		if absf(d.x) > 0.01: k = minf(k, ((R.end.x if d.x > 0 else R.position.x) - mid.x) / d.x)
		if absf(d.y) > 0.01: k = minf(k, ((R.end.y if d.y > 0 else R.position.y) - mid.y) / d.y)
		q = mid + d * maxf(k, 0.0); var o := 14.0; if q.x - q.y > size.x - o - s * 0.5: q = q - Vector2(1, -1) * (q.x - q.y - size.x + o + s * 0.5) * 0.5
		if q.y - q.x > size.y - o - s * 0.5: q = q + Vector2(1, -1) * (q.y - q.x - size.y + o + s * 0.5) * 0.5
	under.draw_circle(q, s * 0.60, Color(UI.INK, 0.86)); under.draw_circle(q, s * 0.60 - 1.5, Color(b.c, 1.0) if b.get("solid", false) else Color(UI.INK, 0.9)); UI.icon(under, b.ic, q, s * 0.86, UI.INK if b.get("solid", false) else b.c)
	if b.get("pin", false):
		var dy: float = p.y - here.y
		if absf(dy) > 5.0 and here.distance_to(p) < 90.0: UI.icon(under, "arrow", q + Vector2(s * 0.62, 0), 9.0, UI.SALT, 0.0 if dy > 0 else PI)
func _frame() -> void:
	var c := over; var cut := 18.0; var r := Rect2(Vector2.ZERO, size); var P := PackedVector2Array([r.position, Vector2(size.x - cut, 0), Vector2(size.x, cut), size, Vector2(cut, size.y), Vector2(0, size.y - cut), r.position]); c.draw_polyline(P, Color(UI.INK, 0.85), 5.0, true); c.draw_polyline(P, Color(UI.SALT, 0.72), 1.6, true)
	var P2 = Game.player; var y: float = P2.car.global_rotation.y if P2.seated() and P2.car else P2.yaw; var a := Vector2(-cos(Game.cam.yaw) * sin(y) + sin(Game.cam.yaw) * cos(y), -(sin(Game.cam.yaw) * sin(y) + cos(Game.cam.yaw) * cos(y))); UI.icon(c, "arrow", mid, 27.0, Color(UI.INK, 0.9), a.angle() + PI * 0.5); UI.icon(c, "arrow", mid, 21.0, UI.SALT, a.angle() + PI * 0.5)
	var n := M.basis_xform(Vector2(0, -1)).normalized(); var R := r.grow(-11.0); var k := minf(absf((size.x * 0.5 - 11.0) / n.x) if absf(n.x) > 0.01 else 999.0, absf((size.y * 0.5 - 11.0) / n.y) if absf(n.y) > 0.01 else 999.0); var q := size * 0.5 + n * k; q = q.clamp(R.position, R.end); c.draw_circle(q, 9.5, Color(UI.INK, 0.9)); UI.text(c, q + Vector2(0, 5.5), "N", 15, UI.BRASS, 1, UI.bold, 0.0)
