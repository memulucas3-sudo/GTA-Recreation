class_name Boot extends CanvasLayer
## The loading screen. Lives on the tree's root, so it stays up while scenes change underneath it.
## Boot.up() shows it, `await Boot.step("...", 0.4)` moves the bar on, Boot.done() fades it out. Without a screen, step() returns at once.
static var on: Boot = null
const Guard := preload("res://core/guard.gd")
const GENTLE := "The game was closed by an error twice while it was starting, so it now runs with gentle settings. You can raise them again under Settings, Graphics."
const TIPS := ["Hold the weapon button to open the ring and pick from everything you carry.", "A health card from the clinic pays most of the hospital bill. Without one, waking up in St. Aldwyn is expensive.", "Prices differ from market to market. Fill the boot at the farm, sell where people are short.", "The radio tells you which goods are about to get dear. It is usually right.", "Break the line of sight and change cars: a cold car makes a search a lot shorter.", "Quick Coat will respray a car while you wait. The police remember the old colour.", "Cars pull to the side they are damaged on. A bent wheel is worth a visit to a workshop.",
	"You can buy a business. The takings pile up until you come by and collect them.", "Thirty glass floats washed up around Port Maren. Someone pays well for them.", "Abena drives your stored cars to you. Call her from the phone.", "Red tanks and barrels do not like bullets. Neither will you, if you stand next to them.", "Most people in the street will talk to you. Some of them know things.", "Sleep in a flat you own to pass the time and heal up.", "Shoot the tyres, not the driver, if you want the car to stop and the cargo in one piece.", "In settings you can move from buttons to a stick or to tilting the phone for steering."]
var bar := 0.0; var want := 0.0; var line := ""; var tip := ""; var root: Control; var going := false; var t := 0.0; var pic: Texture2D; var stencil: Font; var bold: Font; var med: Font
static func up(tree: SceneTree) -> Boot:
	if on == null or not is_instance_valid(on) or on.going: on = Boot.new(); tree.root.add_child.call_deferred(on)
	return on
static func step(text: String, k: float) -> void:
	if on == null or not is_instance_valid(on): return
	on.line = text; on.want = maxf(on.want, k)
	if on.is_inside_tree(): await on.get_tree().process_frame; await on.get_tree().process_frame
## Every shader of the game is built first, on the main thread, before anything is drawn or loaded with it. The renderer keeps a lock while its
## helper threads translate a shader; if those helpers are at that moment all busy preparing materials they wait for the very same lock, and the
## game would stand still for good. Asking for the RID is what makes the engine really build it (loading the file alone does not).
static var shaders: Array[Resource] = []
static func shader_files() -> PackedStringArray:
	var L := PackedStringArray()
	for f in ResourceLoader.list_directory("res://shaders"): if f.ends_with(".gdshader") and not f.begins_with("bake_"): L.append("res://shaders/" + f)
	return L
static func warm() -> void:
	if shaders.is_empty(): for f in shader_files(): shaders.append(build(f))
	order()
## The mobile renderer sorts solid surfaces by this number and then by material, not by distance, and it has no depth pass beforehand. What usually stands in
## front is therefore painted first and hides the rest before it costs anything: people, cars, shop fronts, houses, then the ground, trees, sea and sky.
const FIRST := {"person": -60, "held": -56, "car": -52, "trim": -42, "room": -20, "bark": -28, "ground": -18, "terrain": -16, "atlas": -12, "chain": -11, "leaf": -10, "far": 0}
static var mats: Array[Material] = []
static func order() -> void:
	if mats.size(): return
	for k: String in FIRST: var m: Material = load("res://art/mat/%s.tres" % k); m.render_priority = FIRST[k]; mats.append(m)
	for f in ResourceLoader.list_directory("res://art/mat"):          # the leading characters have materials of their own
		if not f.ends_with(".tres"): continue
		var p := -61 if f.begins_with("skin_") else (-62 if f.begins_with("garb_") else (-48 if f.begins_with("strand") else 0))
		if p < 0: var m: Material = load("res://art/mat/" + f); m.render_priority = p; mats.append(m)
static func build(f: String) -> Shader: var s: Shader = load(f); s.get_rid(); return s
static func done() -> void:
	if on == null or not is_instance_valid(on): return
	var b := on; on = null; b.want = 1.0; b.line = ""
	if not b.is_inside_tree(): b.queue_free(); return
	for i in 14: await b.get_tree().process_frame             # the first pictures build their shaders behind the curtain
	b.going = true
func _init() -> void:
	layer = 120; process_mode = Node.PROCESS_MODE_ALWAYS; tip = GENTLE if Guard.careful else TIPS[randi() % TIPS.size()]; name = "Boot"
func _notification(what: int) -> void: if what == NOTIFICATION_APPLICATION_PAUSED: Guard.away()
func _ready() -> void:
	if ResourceLoader.exists("res://art/ui/boot.jpg"): pic = load("res://art/ui/boot.jpg")
	stencil = load("res://art/ui/SairaStencilOne-Regular.ttf"); bold = load("res://art/ui/BarlowCondensed-SemiBold.ttf"); med = load("res://art/ui/BarlowCondensed-Medium.ttf")
	root = Control.new(); root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_STOP; root.draw.connect(_paint); add_child(root)
func _process(dt: float) -> void:
	t += dt; bar = lerpf(bar, want, 1.0 - exp(-7.0 * minf(dt, 0.1))); root.queue_redraw()
	if t > 9.0 and not Guard.careful: t = 0.0; tip = TIPS[randi() % TIPS.size()]
	if going:
		root.modulate.a -= dt * 1.6; root.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if root.modulate.a <= 0.0: queue_free()
func _paint() -> void:
	var s := root.size; root.draw_rect(Rect2(Vector2.ZERO, s), Color(0.043, 0.063, 0.078))
	if pic: var k := maxf(s.x / pic.get_width(), s.y / pic.get_height()); var z := Vector2(pic.get_width(), pic.get_height()) * k; root.draw_texture_rect(pic, Rect2((s - z) * 0.5, z), false)
	var lo := Color(0.03, 0.045, 0.058, 0.0); var hi := Color(0.03, 0.045, 0.058, 0.93); var md := Color(0.03, 0.045, 0.058, 0.50); var a := s.y * 0.44; var c := s.y * 0.72
	root.draw_polygon(PackedVector2Array([Vector2(0, a), Vector2(s.x, a), Vector2(s.x, c), Vector2(0, c)]), PackedColorArray([lo, lo, md, md])); root.draw_polygon(PackedVector2Array([Vector2(0, c), Vector2(s.x, c), Vector2(s.x, s.y), Vector2(0, s.y)]), PackedColorArray([md, md, hi, hi]))
	var x := 64.0; var y := s.y - 92.0; root.draw_string(stencil, Vector2(x + 4, y - 74 + 4), "SALTLINE", HORIZONTAL_ALIGNMENT_LEFT, -1, 92, Color("#a8452c")); root.draw_string(stencil, Vector2(x, y - 74), "SALTLINE", HORIZONTAL_ALIGNMENT_LEFT, -1, 92, Color("#e9e2d0"))
	root.draw_string(bold, Vector2(x, y - 24), tip, HORIZONTAL_ALIGNMENT_LEFT, s.x - x * 2.0, 20, Color(0.91, 0.89, 0.82, 0.92)); root.draw_rect(Rect2(x, y, s.x - x * 2.0, 5), Color(1, 1, 1, 0.14)); root.draw_rect(Rect2(x, y, (s.x - x * 2.0) * bar, 5), Color("#d9a441"))
	root.draw_string(med, Vector2(x, y + 32), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Color(0.91, 0.89, 0.82, 0.6))
