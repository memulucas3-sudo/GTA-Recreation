class_name Pace extends Node
## Keeps the game smooth. Every 2.5 s it looks at how late the pictures came, how long the graphics chip took and how much real work the processor had. It trades
## sharpness, then crowds, then extra detail for an even picture rate and gives everything back when there is room; on a strong phone it goes beyond the first setting.
## A phone that cannot hold 60 pictures a second gets an even 40 where the screen can show that (120 Hz), otherwise an even 30, but never for good: after a while
## the higher rate gets another try, at growing intervals. What it found is kept for the next start.
## (Up to 0.6.1 the processor's time came from the engine's counter, which includes waiting for the screen. At an even 30 it always read "33 ms of work", and a phone
## that had been busy loading for a quarter of a minute stayed at 30 for ever.)
var rid: RID; var best := 2; var rates := [60, 30]; var gear := 0; var k := 1.0; var crowd := 1.0; var down := 0; var up := 0          # gear: which of the rates is being held
var fps := 0.0; var gpu := 0.0; var cpu := 0.0; var tick := 0.0                                                          # what the last window measured: pictures a second, graphics ms, processor ms for a whole picture, ms for one step of the physics
var late := PackedFloat32Array(); var sum := 0.0; var gs := 0.0; var cs := 0.0; var ts := 0.0; var tn := 0; var slow := 0; var fast := 0; var heavy := 0; var useless := 0; var before := 0.0; var rest := 4.0; var age := 0.0
var tried := {}; var lid := 1.0; var lid_t := 0.0; var full := 1.0; var full_t := 0.0; var wait_ := 20.0; var low_t := 0.0; var trial := 0; var left := {}; var back := [1.0, 1.0]
var _was := 0; var _p0 := 0; var _f0 := 0; var _fu := 0; var _pu := 0; var _tk := 0; var _tn := 0
func _ready() -> void:
	rid = get_tree().root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rid, true); best = 3 if preload("res://core/chip.gd").power(RenderingServer.get_video_adapter_name()) >= 3 else 2          # Ultra only on strong chips
	get_tree().physics_frame.connect(_step0); get_tree().process_frame.connect(_pic0); RenderingServer.frame_pre_draw.connect(_pic1); rates = _rates()
## The work of a picture: the steps of the physics before it, the scripts of the picture itself, and preparing the drawing. Waiting for the screen or for the graphics chip is not in it.
func _step0() -> void:
	_tk += 1
	if _f0 == 0: _f0 = Time.get_ticks_usec()
func _pic0() -> void: _p0 = Time.get_ticks_usec(); _fu = _p0 - _f0 if _f0 > 0 else 0; _f0 = 0; _tn = _tk; _tk = 0
func _pic1() -> void: _pu = Time.get_ticks_usec() - _p0
func _work() -> float: return (_fu + _pu) * 0.001 + RenderingServer.get_frame_setup_time_cpu() + RenderingServer.viewport_get_measured_render_time_cpu(rid)
## The frame-rate line at the top of the screen (Settings > Show frame rate)
var lab: Label; var ft := 0.0; var fc := 0; var fg := 0.0; var fw := 0.0; var worst := 0.0
func _line(d: float) -> void:
	if int(Store.set_.get("showfps", 0)) == 0 or Game.hud == null:
		if lab: lab.queue_free(); lab = null
	else:
		if lab == null: lab = UI.label("", 16, UI.SALT, UI.semi); lab.mouse_filter = Control.MOUSE_FILTER_IGNORE; lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; Game.hud.add_child(lab); lab.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); lab.offset_top = 2.0
		ft += d; fc += 1; fg += RenderingServer.viewport_get_measured_render_time_gpu(rid); fw += _work(); worst = maxf(worst, d)
		if ft >= 0.5: lab.text = "%d of %d fps   longest %d ms   processor %.1f ms   graphics %.1f ms   sharpness %d %%   %s" % [roundi(fc / ft), rate(), roundi(worst * 1000.0), fw / fc, fg / fc, roundi(get_tree().root.scaling_3d_scale * 100.0), ["Low", "Medium", "High", "Ultra"][_q()]]; ft = 0.0; fc = 0; fg = 0.0; fw = 0.0; worst = 0.0
func _process(_dt: float) -> void:
	var u := Time.get_ticks_usec(); var d := (u - _was) * 1e-6; _was = u; _line(d)
	if int(Store.set_.get("auto", 0)) == 0 or get_tree().paused or Game.player == null: _empty(); return
	rest -= d; lid_t -= d; full_t -= d; age += minf(d, 0.3); low_t += d
	if rest > 0.0 or d > 0.3: return                                    # settling down, or a one-off hitch
	late.append(d * 1000.0); sum += d; gs += RenderingServer.viewport_get_measured_render_time_gpu(rid); cs += _work(); ts += _fu * 0.001; tn += _tn
	if sum >= 2.5:
		var n := late.size(); gpu = gs / n; cpu = cs / n; tick = ts / maxf(tn, 1.0); late.sort(); var ms := late[int((n - 1) * 0.7)]; _empty(); _judge(ms)          # as slow as the slowest third: a few hitches while streets load do not count
func _empty() -> void: late.clear(); sum = 0.0; gs = 0.0; cs = 0.0; ts = 0.0; tn = 0
## The rates this screen can show evenly
func _rates() -> Array:
	if int(Store.set_.get("fps", 1)) == 0: return [30]
	var hz := DisplayServer.screen_get_refresh_rate(); return [60, 40, 30] if hz > 117.0 and hz < 123.0 else ([60, 45, 30] if hz > 88.0 and hz < 92.0 else [60, 30])
func rate() -> int: return int(rates[gear])
func reset() -> void:
	k = 1.0; crowd = 1.0; down = 0; up = 0; slow = 0; fast = 0; useless = 0; rest = 4.0; _empty(); tried = {}; heavy = 0; before = 0.0; lid = 1.0; lid_t = 0.0; full = 1.0; full_t = 0.0; age = 0.0; wait_ = 20.0; low_t = 0.0; trial = 0; left = {}; rates = _rates(); gear = 0
	var f: Dictionary = Store.set_.get("found", {})
	if int(Store.set_.get("auto", 0)) == 1 and f.get("for", "") == _id():
		k = float(f.k); up = int(f.up); gear = clampi(int(f.get("gear", 0)), 0, rates.size() - 1)
		if up > 0: Quality.apply(_q(), _s(), float(Store.set_.crowd))
		_scale()
	_cap()
func _id() -> String: return "b %d %.2f %d" % [int(Store.set_.quality), float(Store.set_.scale), int(Store.set_.fps)]          # "b": what 0.6.1 and before kept is worth nothing
func _q() -> int: return clampi(int(Store.set_.quality) - down + up, 0, 3)
func _s() -> float: return clampf(float(Store.set_.scale) * k, 0.5, 1.0)
func _cap() -> void: Engine.max_fps = 0 if int(Store.set_.fps) == 2 and gear == 0 else rate()
func _judge(ms: float) -> void:
	fps = 1000.0 / ms; var aim := 1000.0 / (rate() * 0.95); var top := float(Store.set_.scale); var known := gpu > 0.4; var picture := gpu > ms * 0.6 if known else useless < 2          # is it the picture that holds things up?
	if ms > aim * 1.12:
		slow += 1; fast = 0; var spent := true
		if known and ms < 22.5 and gpu < ms * 0.45 and cpu < ms * 0.40: return             # nobody is busy: the screen's own rhythm sets the rate, there is nothing to win
		if trial > 0:                                                      # the try at the higher rate: two bad looks in a row end it
			if slow >= 2: _shift(1); wait_ = minf(wait_ * 2.0, 320.0); k = back[0]; crowd = back[1]; _scale(); _density()
			return
		if before > 0.0 and ms > before * 0.97: useless += 1             # the last cut changed nothing: the processor is the bottleneck, not the picture
		else: useless = 0
		if up > 0: up -= 1; tried[_q() + 1] = true; Quality.apply(_q(), _s(), float(Store.set_.crowd) * crowd); rest = 3.0; _keep(); spent = false
		elif top * k > 0.58 and picture: before = ms; lid = k - 0.02; lid_t = 90.0; k = maxf(k - clampf((ms / aim - 1.0) * 0.35, 0.05, 0.18), 0.56 / top); _scale(); _keep(); spent = false
		elif crowd > 0.71 and not picture: before = ms; full = crowd - 0.02; full_t = 90.0; crowd = maxf(crowd - 0.10, 0.70); _density(); spent = false
		if not spent: return
		heavy += 1
		if gear < rates.size() - 1:
			if heavy >= 3 and age > 45.0: _shift(1)                                # never while the first streets are still loading
			return
		if top * k > 0.52 and picture: before = ms; k = 0.5 / top; _scale(); _keep()
		elif _q() > 0 and slow > 3:
			down += 1; slow = 0; before = 0.0; useless = 0; Quality.apply(_q(), _s(), float(Store.set_.crowd) * crowd); rest = 3.0
			if Game.hud: Game.hud.toast("Detail turned down a step to keep things smooth", "gear")
	else:
		slow = 0; before = 0.0; useless = 0; heavy = 0; fast += 1; var room := gpu < aim * 0.74 if known else fast > 7; var roof := 1.0 / top if known else 1.0
		if lid_t > 0.0: roof = minf(roof, maxf(lid, k))
		if trial > 0:
			trial += 1
			if trial > 8: trial = 0; wait_ = 20.0; _keep()                         # it holds
			return
		if ms < aim * 1.04 and (room or crowd < 1.0):
			if fast > 1 and crowd < (full if full_t > 0.0 else 1.0) - 0.005 and cpu < aim * 0.9 and gpu < aim * 0.95: crowd = minf(crowd + 0.07, full if full_t > 0.0 else 1.0); _density()
			elif room and k < roof - 0.005: k = minf(k + 0.05, roof); fast = fast if known else 0; _scale(); _keep()
			elif room and known and gear == 0 and fast > 6 and gpu < aim * 0.50 and cpu < aim * 0.55 and _q() < best and not tried.has(_q() + 1): fast = 0; up += 1; Quality.apply(_q(), _s(), float(Store.set_.crowd) * crowd); rest = 4.0; _keep()          # a good while with half of the time to spare
		if gear > 0 and low_t > wait_:
			var a := 1000.0 / float(rates[gear - 1]); var c := cpu + tick * (60.0 / float(rates[gear - 1]) - 60.0 / rate())          # chips run at a lower clock while there is little to do: the work looks up to half as long again as it would be at the higher rate
			if c < a * 1.5 and (gpu < a * 1.5 or not known): _shift(-1)
## To the next lower (1) or the next higher rate (-1)
func _shift(by: int) -> void:
	if by > 0: left[gear] = [k, crowd]
	gear = clampi(gear + by, 0, rates.size() - 1); trial = 0; slow = 0; fast = 0; heavy = 0; useless = 0; before = 0.0; low_t = 0.0; rest = 1.5; _empty()
	if by < 0:
		trial = 1; back = [k, crowd]
		if left.has(gear): k = minf(k, left[gear][0]); crowd = minf(crowd, left[gear][1]); _scale(); _density(); rest = 1.5
	else: _keep()
	_cap()
func _keep() -> void: Store.set_["found"] = {"for": _id(), "k": snappedf(k, 0.01), "up": up, "gear": gear}; Store.jot.call_deferred()
func _scale() -> void: get_tree().root.scaling_3d_scale = _s(); rest = maxf(rest, 0.6)
func _density() -> void:
	var c := float(Store.set_.crowd) * crowd
	if Game.traffic: Game.traffic.density = c * float(Quality.CARS[_q()])
	if Game.crowd: Game.crowd.density = c * float(Quality.PEOPLE[_q()])
