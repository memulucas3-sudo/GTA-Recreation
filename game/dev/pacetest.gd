extends Node
## Lets the frame-rate control look after invented phones for six minutes: graphics ms at full sharpness and Medium; processor ms per picture with full crowds, of that ms per physics step, and what the engine hides; screen Hz.
## The first 40 s everything takes longer (streets load), after 240 s the phone gets warm in the last cases. "waits": while there is little to do both chips run slower.
func _ready() -> void:
	await get_tree().process_frame; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for ph in [["strong, 120 Hz", 5.0, 6.0, 1.6, 1.5, 120, 0.0], ["strong, 60 Hz", 5.0, 6.0, 1.6, 1.5, 60, 0.0], ["strong, busy start", 6.0, 8.5, 2.0, 2.0, 120, 14.0], ["good, 120 Hz", 12.0, 9.5, 2.4, 2.0, 120, 8.0], ["middle, slow processor, 120 Hz", 12.0, 16.0, 3.6, 3.0, 120, 8.0], ["middle, slow processor, 60 Hz", 12.0, 16.0, 3.6, 3.0, 60, 8.0], ["weak graphics", 30.0, 9.0, 2.4, 2.0, 60, 8.0], ["old phone", 45.0, 20.0, 4.0, 4.0, 60, 10.0], ["old, no timer", 45.0, 20.0, 4.0, 4.0, 60, 10.0], ["very old", 80.0, 34.0, 6.0, 6.0, 60, 10.0], ["gets warm, 120 Hz", 9.0, 9.0, 2.2, 2.0, 120, 6.0, 1.7]]:
		Store.set_.merge({quality = 2 if ph[1] < 8.0 else 1, scale = 0.85, auto = 1, fps = 1, crowd = 1.0}, true); Store.set_.erase("found"); var P := Pace.new(); add_child(P); P.set_process(false); P.reset(); P.best = 3 if ph[1] < 8.0 else 2; P.rates = [60, 40, 30] if ph[5] == 120 else [60, 30]
		var hist := {}; var last := ""; var sw := 0; var log_ := ""; var t := 0.0; var known: bool = not "no timer" in ph[0]
		while t < 360.0:
			var warm: float = ph[7] if ph.size() > 7 and t > 240.0 else 1.0; var s := P._s(); var g: float = ph[1] * (0.25 + 0.75 * s * s) * [0.62, 1.0, 1.55, 2.2][P._q()] * warm; var c0: float = (ph[2] - ph[3]) * (0.62 + 0.38 * P.crowd) * [0.85, 1.0, 1.12, 1.2][P._q()] * warm + (ph[6] * randf_range(0.4, 1.0) if t < 40.0 else 0.0); var T: float = ph[3] * warm
			var raw := maxf(g, (c0 + ph[4]) / maxf(1.0 - T / 16.67, 0.1)); raw = maxf(raw, c0 + ph[4] + T); var hz := 1000.0 / float(ph[5]); var ms: float = maxf(ceilf(raw * randf_range(0.97, 1.03) / hz - 0.02), roundf(1000.0 / P.rate() / hz)) * hz
			var idle := clampf(1.0 + 0.5 * (1.0 - maxf(raw / ms, 0.0)), 1.0, 1.5); P.gpu = g * idle if known else 0.0; P.cpu = (c0 + T * maxf(ms / 16.67, 1.0)) * idle; P.tick = T * idle; P.lid_t -= 2.5; P.full_t -= 2.5; P.low_t += 2.5; P.age = t; P._judge(ms); t += 2.5 + maxf(P.rest, 0.0); P.low_t += maxf(P.rest, 0.0); P.rest = 0.0
			var st := "%d/s q%d sharp %d%% crowd %.2f" % [P.rate(), P._q(), roundi(P._s() * 100), P.crowd]; hist[P.rate()] = hist.get(P.rate(), 0) + 1
			if st != last: last = st; sw += 1; log_ += "\n      %4.0f s  %.1f ms  %s" % [t, ms, st]
		print("PHONE %-32s changes %2d  windows at each rate %s   at the end %s%s" % [ph[0], sw, hist, last, log_ if OS.get_environment("LOG") != "" else ""]); P.free()
	get_tree().quit()
