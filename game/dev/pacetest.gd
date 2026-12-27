extends Node
## Lets the frame-rate control judge invented phones: name, graphics time at full sharpness and quality 1, processor time, whether the chip reports its times
func _ready() -> void:
	await get_tree().process_frame
	for ph in [["strong flagship", 6.0, 5.0, true], ["good mid-range", 15.0, 10.0, true], ["mid-range", 22.0, 12.0, true], ["mid-range, no timer", 22.0, 12.0, false], ["old phone", 45.0, 22.0, true], ["old phone, no timer", 45.0, 22.0, false], ["slow processor", 12.0, 27.0, true], ["very old", 80.0, 38.0, true]]:
		Store.set_.merge({quality = 1, scale = 0.85, auto = 1, fps = 1, crowd = 1.0}, true); Store.set_.erase("found"); var P := Pace.new(); P.rid = get_viewport().get_viewport_rid(); add_child(P); P.set_process(false); P.reset(); var log_ := ""; var last := ""; var sw := 0
		for i in 160:
			var s := P._s(); var g: float = ph[1] * (0.25 + 0.75 * s * s / (0.85 * 0.85)) * [0.62, 1.0, 1.55, 2.2][P._q()]; var c: float = ph[2] * (0.62 + 0.38 * P.crowd) * [0.85, 1.0, 1.12, 1.2][P._q()]; var cap := 33.33 if P.calm else 16.67
			var ms := maxf(maxf(g, c) * randf_range(0.97, 1.03), cap); P.gpu = g if ph[3] else 0.0; P.cpu = c; P.lid_t -= 2.5; P._judge(ms); var st := "%s q%d sharp %d%% crowd %.2f" % ["30" if P.calm else "60", P._q(), roundi(P._s() * 100), P.crowd]
			if st != last: last = st; sw += 1; if sw < 5 or i > 140: log_ += "\n      %4.0f s  %.1f ms  %s" % [i * 2.5, ms, st]
		print("PHONE %-20s changes %d%s\n      at the end  %s" % [ph[0], sw, log_, last]); P.free()
	get_tree().quit()
