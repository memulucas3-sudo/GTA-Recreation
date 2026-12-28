class_name Controls extends Node
## One place for all input: touch (filled in by the HUD), gamepad, keyboard and mouse.
var move := Vector2.ZERO; var held := false; var down := {}; var hit := {}; var t_move := Vector2.ZERO; var t_look := Vector2.ZERO; var t_down := {}; var t_gas := 0.0; var t_brake := 0.0; var t_steer := 0.0; var gas := 0.0; var brake := 0.0; var steer := 0.0; var touch := true; var sens := 1.0; var invert := false; var locked := false; var _prev := {}; var mouse := false
const KEYS := {"jump": [KEY_SPACE], "run": [KEY_SHIFT], "use": [KEY_E], "car": [KEY_F], "reload": [KEY_R], "crouch": [KEY_C], "next": [KEY_Q], "horn": [KEY_H], "lights": [KEY_L], "radio": [KEY_V], "cam": [KEY_B], "map": [KEY_M], "phone": [KEY_UP], "pause": [KEY_ESCAPE], "hand": [KEY_SPACE], "back": [KEY_X], "siren": [KEY_G]}
const PAD := {"jump": JOY_BUTTON_A, "run": JOY_BUTTON_LEFT_STICK, "use": JOY_BUTTON_X, "car": JOY_BUTTON_Y, "reload": JOY_BUTTON_B, "crouch": JOY_BUTTON_RIGHT_STICK, "next": JOY_BUTTON_RIGHT_SHOULDER, "horn": JOY_BUTTON_LEFT_STICK, "map": JOY_BUTTON_BACK, "pause": JOY_BUTTON_START, "phone": JOY_BUTTON_DPAD_UP, "radio": JOY_BUTTON_DPAD_RIGHT, "cam": JOY_BUTTON_DPAD_DOWN, "lights": JOY_BUTTON_DPAD_LEFT, "hand": JOY_BUTTON_A, "back": JOY_BUTTON_LEFT_SHOULDER}
var _mouse := Vector2.ZERO; var pilot := []          # [gas, brake, steer] while something else than a thumb drives
func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and mouse and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: _mouse += e.relative * 0.0022
	elif e is InputEventScreenTouch and e.device != -1: touch = true
	elif e is InputEventKey or e is InputEventJoypadButton: touch = touch and OS.has_feature("mobile") and not e is InputEventJoypadButton
## How far the view turns in this picture. Asked for by the camera once a picture and handed out in full, however many steps of the physics lie between two pictures:
## up to 0.6.1 it went through sample(), and at 30 pictures a second the second step of each picture wiped the thumb's movement out.
func view(dt: float) -> Vector2:
	var jr := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)); if jr.length() < 0.14: jr = Vector2.ZERO
	var v := (t_look + _mouse + jr * jr.length() * 2.9 * dt) * sens; t_look = Vector2.ZERO; _mouse = Vector2.ZERO
	if invert: v.y = -v.y
	return Vector2.ZERO if locked else v
func sample(dt: float) -> void:
	var jl := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), -Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)); if jl.length() < 0.16: jl = Vector2.ZERO
	var kb := Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_W)) - float(Input.is_physical_key_pressed(KEY_S))); move = (t_move + jl + kb).limit_length(1.0)
	var tr := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT); var tl := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT); down = t_down.duplicate()
	for k in KEYS: for c in KEYS[k]: if Input.is_physical_key_pressed(c): down[k] = true
	for k in PAD: if Input.is_joy_button_pressed(0, PAD[k]): down[k] = true
	if tr > 0.4 or (mouse and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)): down.fire = true
	if tl > 0.4 or (mouse and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)): down.aim = true
	gas = clampf(t_gas + tr + maxf(kb.y, 0.0), 0, 1); brake = clampf(t_brake + tl + maxf(-kb.y, 0.0), 0, 1); steer = clampf(-t_steer - jl.x - kb.x, -1, 1)
	if pilot.size() == 3: gas = pilot[0]; brake = pilot[1]; steer = pilot[2]
	if locked: move = Vector2.ZERO; gas = 0; brake = 0; steer = 0; down = {}
	for k in down: if down[k] and not _prev.get(k, false): hit[k] = true
	_prev = down.duplicate()
func is_down(k: String) -> bool: return down.get(k, false)
func take(k: String) -> bool: var r: bool = hit.get(k, false); hit.erase(k); return r
func press(k: String) -> void: hit[k] = true
func clear() -> void: hit.clear(); t_down.clear(); t_move = Vector2.ZERO; t_look = Vector2.ZERO; _mouse = Vector2.ZERO; held = false; t_gas = 0; t_brake = 0; t_steer = 0
