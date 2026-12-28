extends RefCounted
## How strong a graphics chip is, by its name: 0 entry level, 1 middle, 2 upper middle, 3 strong. Only the starting point: Pace measures and corrects.
static func power(chip: String) -> int:
	var r := RegEx.create_from_string("(\\d{2,4})"); var c := chip.to_lower(); var m := r.search(c); var n := int(m.get_string()) if m else 0
	if c.contains("adreno"):
		if n >= 800: return 3 if n >= 825 else 2
		if n >= 700: return 3 if n >= 725 else 2 if n >= 715 else 1
		return 2 if n >= 650 else 1 if n >= 616 or n == 540 else 0
	if c.contains("mali") or c.contains("immortalis"):
		var q := RegEx.create_from_string("m[cp]\\s?(\\d+)").search(c); var k := int(q.get_string(1)) if q else 0
		if c.contains("immortalis") or n in [715, 720, 725, 925] or n >= 925: return 3 if k == 0 or k >= 7 else 2
		if n == 710 or n == 78: return 3 if k >= 14 else 2
		if n in [610, 615, 625, 77]: return 2 if k == 0 or k >= 5 else 1
		return 1 if n in [76, 72, 68, 57] else 0
	if c.contains("xclipse"): return 3 if n >= 920 else 2 if n >= 540 else 1
	if c.contains("powervr"): return 2 if c.contains("dxt") else 0
	return 2 if c.contains("apple") or c.contains("nvidia") else 1
## Quality and sharpness to begin with on this device: as many pixels as such a chip can fill, whatever the screen has
static func first(chip: String, screen: Vector2i) -> Array:
	var p := power(chip); var px := maxf(float(screen.x) * screen.y, 1.0); return [[0, 1, 2, 2][p], clampf(snappedf(sqrt([0.75, 1.25, 1.75, 2.5][p] * 1e6 / px), 0.05), 0.5, 1.0)]
