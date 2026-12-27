class_name Pace extends Node
## Watches how long the graphics chip and the processor need for a picture. Trades sharpness, then crowds and detail, for a smooth game, gives it all
## back when there is room, and on a strong phone goes beyond the first setting: full resolution, then more detail. The aim is 60 pictures a second. A phone that
## cannot hold them even so gets a steady 30 and spends the time gained on sharpness: an even 30 looks better than anything between. What it found is kept for the next start.
var sum := 0.0; var n := 0; var gs := 0.0; var k := 1.0; var crowd := 1.0; var down := 0; var up := 0; var slow := 0; var fast := 0; var before := 0.0; var useless := 0; var rest := 4.0; var fps := 0.0; var gpu := 0.0; var tried := {}; var rid: RID
var calm := false; var heavy := 0; var tries := 0; var easy := 0; var lid := 1.0; var lid_t := 0.0
func _ready() -> void: rid = get_tree().root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(rid, true)
## The frame-rate line at the top of the screen (Settings > Show frame rate)
var lab: Label; var ft := 0.0; var fc := 0; var fg := 0.0; var worst := 0.0
func _line(dt: float) -> void:
	if int(Store.set_.get("showfps", 0)) == 0 or Game.hud == null:
		if lab: lab.queue_free(); lab = null
	else:
		if lab == null: lab = UI.label("", 16, UI.SALT, UI.semi); lab.mouse_filter = Control.MOUSE_FILTER_IGNORE; lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; Game.hud.add_child(lab); lab.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); lab.offset_top = 2.0
		var d := dt / maxf(Engine.time_scale, 0.05); ft += d; fc += 1; fg += RenderingServer.viewport_get_measured_render_time_gpu(rid); worst = maxf(worst, d)
		if ft >= 0.5: lab.text = "%d fps   longest %d ms   graphics %.1f ms   sharpness %d %%   %s" % [roundi(fc / ft), roundi(worst * 1000.0), fg / fc, roundi(get_tree().root.scaling_3d_scale * 100.0), ["Low", "Medium", "High", "Ultra"][_q()]]; ft = 0.0; fc = 0; fg = 0.0; worst = 0.0
func _process(dt: float) -> void:
	_line(dt)
	if int(Store.set_.get("auto", 0)) == 0 or get_tree().paused or Game.player == null: sum = 0.0; n = 0; gs = 0.0; return
	var d := dt / maxf(Engine.time_scale, 0.05); rest -= d; lid_t -= d
	if rest > 0.0 or dt > 0.3: return                                    # settling down, or a one-off hitch
	sum += d; n += 1; gs += RenderingServer.viewport_get_measured_render_time_gpu(rid)
	if sum >= 2.5:
		var ms := sum / n * 1000.0; gpu = gs / n; cpu = (Performance.get_monitor(Performance.TIME_PROCESS) + Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * clampf(ms / 16.67, 1.0, 4.0)) * 1000.0; sum = 0.0; n = 0; gs = 0.0; _judge(ms)
func reset() -> void:
	k = 1.0; crowd = 1.0; down = 0; up = 0; slow = 0; fast = 0; useless = 0; rest = 4.0; sum = 0.0; n = 0; gs = 0.0; tried = {}; calm = false; heavy = 0; tries = 0; easy = 0; lid = 1.0; lid_t = 0.0
	var f: Dictionary = Store.set_.get("found", {})
	if int(Store.set_.get("auto", 0)) == 1 and f.get("for", "") == _id():
		k = float(f.k); up = int(f.up); calm = bool(f.get("calm", false)); tries = 1 if calm else 0
		if up > 0: Quality.apply(_q(), _s(), float(Store.set_.crowd))
		_scale()
	_cap()
func _id() -> String: return "%d %.2f %d" % [int(Store.set_.quality), float(Store.set_.scale), int(Store.set_.fps)]
func _q() -> int: return clampi(int(Store.set_.quality) - down + up, 0, 3)
func _s() -> float: return clampf(float(Store.set_.scale) * k, 0.5, 1.0)
func _cap() -> void: Engine.max_fps = 30 if calm else [30, 60, 0][int(Store.set_.fps)]
var cpu := 0.0
func _judge(ms: float) -> void:
	fps = 1000.0 / ms; var half := calm or int(Store.set_.fps) == 0; var aim := 1000.0 / (30.0 if half else 57.0); var top := float(Store.set_.scale); var known := gpu > 0.4; var picture := gpu > ms * 0.6 if known else useless < 2          # is it the picture that holds things up?
	if ms > aim * 1.12:
		slow += 1; fast = 0; easy = 0; var spent := true
		if before > 0.0 and ms > before * 0.97: useless += 1             # the last cut changed nothing: the processor is the bottleneck, not the picture
		else: useless = 0
		if up > 0: up -= 1; tried[_q() + 1] = true; Quality.apply(_q(), _s(), float(Store.set_.crowd) * crowd); rest = 3.0; _keep(); spent = false
		elif top * k > 0.58 and picture: before = ms; lid = k - 0.02; lid_t = 90.0; k = maxf(k - clampf((ms / aim - 1.0) * 0.35, 0.05, 0.18), 0.56 / top); _scale(); _keep(); spent = false
		elif crowd > 0.70 and not picture: before = ms; crowd -= 0.10; _density(); spent = false
		if not spent: return
		heavy += 1
		if not half and heavy >= 2: calm = true; tries += 1; heavy = 0; useless = 0; before = 0.0; crowd = 1.0; _density(); _cap(); rest = 2.0; _keep(); return
		if top * k > 0.52 and picture: before = ms; k = 0.5 / top; _scale(); _keep()
		elif _q() > 0 and slow > 3:
			down += 1; slow = 0; before = 0.0; useless = 0; Quality.apply(_q(), _s(), float(Store.set_.crowd) * crowd); rest = 3.0
			if Game.hud: Game.hud.toast("Detail turned down a step to keep things smooth", "gear")
	else:
		slow = 0; before = 0.0; useless = 0; heavy = 0; fast += 1; var room := gpu < aim * (0.80 if half else 0.74) if known else fast > 7; var roof := 1.0 / top if known else 1.0
		if lid_t > 0.0: roof = minf(roof, maxf(lid, k))
		if ms < aim * 1.04 and room:
			if crowd < 1.0 and cpu < aim * 0.8: crowd = minf(crowd + 0.07, 1.0); _density()
			elif k < roof - 0.005: k = minf(k + 0.05, roof); fast = fast if known else 0; _scale(); _keep()
			elif known and fast > 6 and gpu < aim * 0.50 and cpu < aim * 0.7 and _q() < 2 and not tried.has(_q() + 1): fast = 0; up += 1; Quality.apply(_q(), _s(), float(Store.set_.crowd) * crowd); rest = 4.0; _keep()          # a good while with more than half of the time to spare
		# a phone that runs an even 30 with ease may try 60 again, but not over and over
		easy = easy + 1 if calm and int(Store.set_.fps) > 0 and tries < 3 and cpu < 12.0 and (gpu < 13.0 if known else false) else 0
		if easy >= 10 * tries: easy = 0; calm = false; _cap(); rest = 2.0; _keep()
func _keep() -> void: Store.set_["found"] = {"for": _id(), "k": snappedf(k, 0.01), "up": up, "calm": calm}; Store.jot.call_deferred()
func _scale() -> void: get_tree().root.scaling_3d_scale = _s(); rest = 0.6
func _density() -> void:
	var c := float(Store.set_.crowd) * crowd
	if Game.traffic: Game.traffic.density = c * float(Quality.CARS[_q()])
	if Game.crowd: Game.crowd.density = c * float(Quality.PEOPLE[_q()])
