class_name PhotoMode extends CanvasLayer
## Freezes the city, frees the camera. Left half of the screen moves, right half looks, buttons do the rest.
var cam := Camera3D.new(); var from := Vector3.ZERO; var yaw := 0.0; var pitch := 0.0; var roll := 0.0; var root := Control.new(); var mv := Vector2.ZERO; var up := 0.0; var touch := {}; var filt := 0; var fx := ColorRect.new(); var saving := false
const FILTERS := ["None", "Warm", "Cold", "Black and white", "Faded", "Night market"]
func _init() -> void: layer = 60; process_mode = Node.PROCESS_MODE_ALWAYS
func _ready() -> void:
	var c: Camera3D = Game.cam; from = c.global_position; cam.fov = c.fov; cam.near = 0.05; cam.far = c.far; add_child(cam); cam.global_transform = c.global_transform; var e := c.global_basis.get_euler(); yaw = e.y; pitch = e.x; cam.current = true; get_tree().paused = true; Game.paused = true; Game.player.input.locked = true; Game.hud.visible = false
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	fx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); fx.mouse_filter = Control.MOUSE_FILTER_IGNORE; var m := ShaderMaterial.new(); m.shader = load("res://shaders/photo.gdshader"); fx.material = m; fx.visible = false; add_child(fx)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); root.theme = UI.theme; root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root); var bar := HBoxContainer.new(); bar.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); bar.offset_top = -74; bar.offset_bottom = -16; bar.alignment = BoxContainer.ALIGNMENT_CENTER; root.add_child(bar)
	var add := func(b: UI.Btn, w := 0.0) -> UI.Btn: b.add_theme_stylebox_override("normal", UI.box(Color(UI.INK, 0.8), 10, 3, 10)); b.custom_minimum_size.x = w; bar.add_child(b); return b
	add.call(UI.btn("Back", close, "left")); var fb: Array = []; fb.append(add.call(UI.btn("Filter: None", func(): filt = (filt + 1) % FILTERS.size(); fx.visible = filt > 0; m.set_shader_parameter("mode", filt); fb[0].text = "Filter: " + FILTERS[filt], "spray"), 250.0)); add.call(UI.btn("Take picture", snap, "cam")); var z := HSlider.new(); z.min_value = 12; z.max_value = 95; z.value = cam.fov; z.custom_minimum_size = Vector2(190, 46); z.value_changed.connect(func(x): cam.fov = x); bar.add_child(z)
	for q in [["up", 1.0, -PI * 0.5], ["down", -1.0, PI * 0.5]]: var b: UI.Btn = add.call(UI.btn("", func(): pass, "right"), 56.0); b.button_down.connect(func(): up = q[1]); b.button_up.connect(func(): up = 0.0); b.icon = UI.tex("right"); b.tooltip_text = q[0]
	var t := UI.label("Left side moves, right side looks", 19, UI.DIM, UI.med); t.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); t.grow_horizontal = Control.GROW_DIRECTION_BOTH; t.offset_top = 14; root.add_child(t)
func _unhandled_input(e: InputEvent) -> void:
	var w := root.size.x
	if e is InputEventScreenTouch:
		if e.pressed: touch[e.index] = [e.position, e.position.x < w * 0.42]
		else: touch.erase(e.index); if not touch.values().any(func(x): return x[1]): mv = Vector2.ZERO
	elif e is InputEventScreenDrag and touch.has(e.index):
		if touch[e.index][1]: mv = ((e.position - touch[e.index][0]) / 90.0).limit_length(1.0)
		else: _look(e.relative)
	elif e is InputEventMouseMotion and e.button_mask & 1 and touch.is_empty(): _look(e.relative)
	elif e is InputEventKey and e.pressed and e.physical_keycode == KEY_ESCAPE: get_viewport().set_input_as_handled(); close()
func _look(r: Vector2) -> void: var k := 0.0042 * cam.fov / 70.0; yaw -= r.x * k; pitch = clampf(pitch - r.y * k, -1.5, 1.5)
func _process(dt: float) -> void:
	var k := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_up", "ui_down")); if Input.is_physical_key_pressed(KEY_W): k.y -= 1
	if Input.is_physical_key_pressed(KEY_S): k.y += 1
	if Input.is_physical_key_pressed(KEY_A): k.x -= 1
	if Input.is_physical_key_pressed(KEY_D): k.x += 1
	var u := up + float(Input.is_physical_key_pressed(KEY_E)) - float(Input.is_physical_key_pressed(KEY_Q)); cam.basis = Basis.from_euler(Vector3(pitch, yaw, 0)); var d := cam.basis * Vector3(mv.x + k.x, 0, mv.y + k.y) + Vector3(0, u, 0); var to := cam.global_position + d.limit_length(1.5) * 3.4 * dt
	if d.length() > 0.02 and to.distance_to(from) < 14.0 and to.y > Game.world.height(to.x, to.z) + 0.15 and Game.ray(cam.global_position, to + d.normalized() * 0.2, 1 | 2).is_empty(): cam.global_position = to
func snap() -> void:
	if saving: return
	saving = true; root.visible = false; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var n := "saltline_%d.png" % int(Time.get_unix_time_from_system()); var where := "user://photos"; var pic := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES)
	if pic != "" and DirAccess.make_dir_recursive_absolute(pic + "/Saltline") == OK: where = pic + "/Saltline"
	DirAccess.make_dir_recursive_absolute(where); var ok := im.save_png(where + "/" + n); if ok != OK: where = "user://photos"; DirAccess.make_dir_recursive_absolute(where); ok = im.save_png(where + "/" + n)
	root.visible = true; saving = false; if Game.audio: Game.audio.ui("shutter")
	var l := UI.label("Saved to your pictures" if not where.begins_with("user") else "Saved with the game", 24, UI.SALT, UI.bold); l.set_anchors_and_offsets_preset(Control.PRESET_CENTER); l.grow_horizontal = Control.GROW_DIRECTION_BOTH; root.add_child(l); await get_tree().create_timer(1.6, true).timeout
	if is_instance_valid(l): l.queue_free()
func _notification(w: int) -> void: if w == NOTIFICATION_WM_GO_BACK_REQUEST: close()
func close() -> void: Game.cam.current = true; Game.hud.visible = true; get_tree().paused = false; Game.paused = false; Game.player.input.locked = false; Game.player.input.clear(); queue_free()
