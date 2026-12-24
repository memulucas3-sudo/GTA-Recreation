class_name Pace extends Node
## Watches the frame rate and trades sharpness, then crowds and detail, for a smooth picture. Gives it all back when there is room.
var sum := 0.0; var n := 0; var k := 1.0; var crowd := 1.0; var down := 0; var slow := 0; var before := 0.0; var useless := 0; var rest := 4.0; var fps := 0.0
func _process(dt: float) -> void:
	if int(Store.set_.get("auto", 0)) == 0 or get_tree().paused or Game.player == null: sum = 0.0; n = 0; return
	rest -= dt / maxf(Engine.time_scale, 0.05)
	if rest > 0.0 or dt > 0.3: return                                    # settling down, or a one-off hitch
	sum += dt / maxf(Engine.time_scale, 0.05); n += 1
	if sum >= 2.5: var ms := sum / n * 1000.0; sum = 0.0; n = 0; _judge(ms)
func reset() -> void: k = 1.0; crowd = 1.0; down = 0; slow = 0; useless = 0; rest = 4.0; sum = 0.0; n = 0
func _judge(ms: float) -> void:
	fps = 1000.0 / ms; var aim := 1000.0 / (30.0 if int(Store.set_.fps) == 0 else 46.0); var top := float(Store.set_.scale); var q := maxi(int(Store.set_.quality) - down, 0)
	if ms > aim * 1.12:
		slow += 1
		if before > 0.0 and ms > before * 0.97: useless += 1             # the last cut changed nothing: the processor is the bottleneck, not the picture
		else: useless = 0
		if top * k > 0.52 and useless < 2: before = ms; k = maxf(k - clampf((ms / aim - 1.0) * 0.35, 0.06, 0.18), 0.5 / top); _scale()
		elif crowd > 0.62 and ms > 30.0: before = ms; crowd -= 0.14; _density()
		elif q > 0 and slow > 4 and ms > 36.0:
			down += 1; slow = 0; before = 0.0; useless = 0; Quality.apply(q - 1, top * k, float(Store.set_.crowd) * crowd); rest = 3.0
			if Game.hud: Game.hud.toast("Detail turned down a step to keep things smooth", "gear")
	else:
		slow = 0; before = 0.0; useless = 0
		if ms < aim * 0.86:
			if crowd < 1.0: crowd = minf(crowd + 0.07, 1.0); _density()
			elif k < 1.0: k = minf(k + 0.05, 1.0); _scale()
func _scale() -> void: get_tree().root.scaling_3d_scale = clampf(float(Store.set_.scale) * k, 0.5, 1.0); rest = 0.6
func _density() -> void:
	var q := maxi(int(Store.set_.quality) - down, 0); var c := float(Store.set_.crowd) * crowd
	if Game.traffic: Game.traffic.density = c * float(Quality.CARS[q])
	if Game.crowd: Game.crowd.density = c * float(Quality.PEOPLE[q])
