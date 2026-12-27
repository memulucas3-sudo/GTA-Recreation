class_name Past extends RefCounted
## What has happened in a shop stays happened: a keeper who was killed, money taken, windows broken. Goes into the saved game.
## The body lies there for some hours. Then the police have been: tape across the door, lamps off, nobody in. Two days later somebody
## else stands behind the counter. A keeper who was robbed or beaten knows the culprit again, or rather the culprit's clothes.
const FRESH := 4.0             # hours until the body has been taken away and the door is taped
const GRUDGE := 36.0           # hours a keeper stays angry
const BARE := 2.0              # hours a broken window stays open before somebody nails boards over it
var of := {}                   # shop number -> {t, till, dead, n, told, torn, hurt, wear, spots [[x, y, z, width]], glass}
static func now() -> float: return Game.sky.day * 24.0 + Game.sky.hour
static func morning(h: float, days: int) -> float: return (floorf(h / 24.0) + days) * 24.0 + 9.0
func has(i: int, k: String) -> bool: return of.has(i) and of[i].has(k)
func rec(i: int) -> Dictionary: return of.get_or_add(i, {})
## Nobody serves there: somebody was killed in that shop and it has not opened again
func shut(i: int) -> bool: return has(i, "till") and now() < float(of[i].till)
## ... and the police have finished: tape, darkness, stains
func bare(i: int) -> bool: return shut(i) and now() > float(of[i].t) + FRESH
## 0 whole, 1 gaping, 2 boards nailed over it
func glass(i: int) -> int:
	if not has(i, "glass"): return 0
	var h := now() - float(of[i].glass); return 1 if h < BARE else 2
func _mended(i: int) -> bool: var g: float = of[i].glass; var m := morning(g, 1); return now() > (m if m - g > 9.0 else m + 24.0)
## Called when a shop comes into sight: opens again what has been closed long enough
func settle(i: int) -> void:
	if not of.has(i): return
	var q: Dictionary = of[i]
	if q.has("glass") and _mended(i) and not shut(i): q.erase("glass")
	if q.has("till") and not shut(i):
		if q.get("dead", false): q.n = int(q.get("n", 0)) + 1; q.told = false; q.erase("hurt")
		for k in ["till", "t", "dead", "torn", "spots", "seen"]: q.erase(k)
	if q.has("hurt") and now() - float(q.hurt) > GRUDGE: q.erase("hurt"); q.erase("wear")
	if q.is_empty(): of.erase(i)
## Somebody died in there
func died(R: Rooms.Room, p: Ped) -> void:
	if R.kind == "flat": return
	var q := rec(R.i); var h := now(); var boss := p == R.keeper; q.t = h; q.torn = false; q.erase("seen")
	if boss: q.dead = true
	var m := h + FRESH if R.sig in [45, 57] else morning(h, 2 if boss else 1); q.till = maxf(float(q.get("till", 0.0)), m if m - h > FRESH + 3.0 or R.sig in [45, 57] else m + 24.0); R.wants = 0
	if R.poi.size() and Game.econ and Game.econ.own.has(R.poi.name): Game.hud.toast(R.poi.name + " stays closed for now", "cross")
## The one you play has robbed or beaten the keeper
func wronged(R: Rooms.Room) -> void:
	if R.sig in [45, 57] or R.kind == "flat": return
	var q := rec(R.i); q.hurt = now(); q.wear = clothes()
static func clothes() -> int: var l: Dictionary = Game.player.rig.look; return hash([l.parts, l.col])
func knows(R: Rooms.Room) -> bool: return has(R.i, "hurt") and now() - float(of[R.i].hurt) < GRUDGE and int(of[R.i].get("wear", 0)) == clothes()
## Is the business of that name closed right now?
func closed(place: String) -> bool:
	for i: int in of: if shut(i) and Game.rooms.rows[i][12] == place: return true
	return false
func opens(i: int) -> String: var h: float = of[i].till; return "day %d, %02d:00" % [int(floorf(h / 24.0)), int(fmod(h, 24.0))]
func save() -> Dictionary: return of.duplicate(true)
func restore(d: Dictionary) -> void: of = d.duplicate(true)
# ------------------------------------------------------------------ what one sees of it
class Build:
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var V := PackedVector2Array(); var C := PackedColorArray(); var I := PackedInt32Array()
	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, col: Color, uv2: Vector2, uv := [Vector2.ZERO, Vector2(0.1, 0), Vector2(0.1, 0.1), Vector2(0, 0.1)]) -> void:
		var k := P.size(); var L := [a, b, c, d]
		for i in 4: P.append(L[i]); N.append(n); U.append(uv[i]); V.append(uv2); C.append(col)
		I.append_array([k, k + 1, k + 2, k, k + 2, k + 3] if (b - a).cross(c - a).dot(n) < 0.0 else [k, k + 2, k + 1, k, k + 3, k + 2])
	func mesh(m: Material) -> ArrayMesh:
		var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = P; A[Mesh.ARRAY_NORMAL] = N; A[Mesh.ARRAY_TEX_UV] = U; A[Mesh.ARRAY_TEX_UV2] = V; A[Mesh.ARRAY_COLOR] = C; A[Mesh.ARRAY_INDEX] = I
		var o := ArrayMesh.new(); o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); o.surface_set_material(0, m); return o
static func _paint(r: float, g: float, b: float, ao := 1.0) -> Color: return Color(sqrt(r), sqrt(g), sqrt(b), ao)
## Barrier tape across a doorway from x0 to x1: two strips crossed, one straight across and stuck to the wall on both sides
static func tape(x0: float, x1: float, torn := false) -> ArrayMesh:
	var B := Build.new(); var ye := _paint(0.80, 0.52, 0.02); var bl := _paint(0.016, 0.016, 0.018); var w := 0.078
	if torn: _ends(B, x0, x1, ye, bl); return B.mesh(load("res://art/mat/trim.tres"))
	for s: Array in [[Vector3(x0 - 0.07, 0.66, 0.030), Vector3(x1 + 0.08, 1.60, 0.030), 0.0], [Vector3(x0 - 0.08, 1.57, 0.036), Vector3(x1 + 0.06, 0.74, 0.036), 0.0], [Vector3(x0 - 0.42, 1.18, 0.042), Vector3(x1 + 0.40, 1.13, 0.042), 0.035]]:
		var a: Vector3 = s[0]; var e: Vector3 = s[1]; var d := (e - a).normalized(); var u := Vector3(-d.y, d.x, 0) * w; var L := a.distance_to(e); var n := int(L / 0.085)
		for i in n:
			var f := func(t: float, h: float) -> Vector3: var q := clampf((t + h * 0.7) / n, 0.0, 1.0); return a.lerp(e, q) + u * h - Vector3(0, float(s[2]) * 4.0 * q * (1.0 - q), 0)
			var c := ye if i % 2 == 0 else bl; var V: Array[Vector3] = [f.call(i, 0.0), f.call(i + 1, 0.0), f.call(i + 1, 1.0), f.call(i, 1.0)]
			B.quad(V[0], V[1], V[2], V[3], Vector3.BACK, c, Vector2(7, 0.42)); B.quad(V[0], V[1], V[2], V[3], Vector3.FORWARD, c, Vector2(7, 0.42))
	return B.mesh(load("res://art/mat/trim.tres"))
## What is left of it after somebody walked through: ends that hang from the frame
static func _ends(B: Build, x0: float, x1: float, ye: Color, bl: Color) -> void:
	for s: Array in [[x0 - 0.05, 1.60, 0.92, 0.10, 0.030], [x0 - 0.10, 1.17, 0.55, -0.16, 0.040], [x1 + 0.06, 1.61, 0.70, -0.12, 0.030], [x1 + 0.09, 1.14, 1.02, 0.07, 0.040], [x0 - 0.04, 0.68, 0.40, 0.22, 0.034]]:
		var n := int(float(s[2]) / 0.085); var p := Vector3(s[0], s[1], s[4])
		for i in n:
			var t := float(i) / n; var d := Vector3(float(s[3]) * (1.0 - t) + 0.10 * sin(t * 7.0 + float(s[0]) * 3.0), -1.0, 0.0).normalized() * 0.085; var tw := 0.039 * cos(t * 2.6); var o := Vector3(tw, 0, 0.022 * sin(t * 2.6) + 0.004); var e := p + d; e.y = maxf(e.y, 0.012); var c := ye if i % 2 == 0 else bl; var tw2 := 0.039 * cos((t + 1.0 / n) * 2.6); var o2 := Vector3(tw2, 0, 0.022 * sin((t + 1.0 / n) * 2.6) + 0.004)
			B.quad(p - o, p + o, e + o2, e - o2, Vector3.BACK, c, Vector2(7, 0.42)); B.quad(p - o, p + o, e + o2, e - o2, Vector3.FORWARD, c, Vector2(7, 0.42)); p = e
## Boards nailed over the broken windows
static func boards(win: Array, s: float, seed_: int) -> ArrayMesh:
	var B := Build.new(); var r := RandomNumberGenerator.new(); r.seed = seed_
	for q: Array in win:
		var x0 := float(q[0]) * s - 0.07; var x1 := float(q[2]) * s + 0.07; var y := float(q[1]) - 0.05; var top := float(q[3]) + 0.04
		while y < top - 0.10:
			var h := minf(r.randf_range(0.24, 0.33), top - y); var a := x0 - r.randf_range(0.0, 0.05); var e := x1 + r.randf_range(0.0, 0.05); var t := r.randf_range(-0.016, 0.016); var z := 0.034 + r.randf_range(0.0, 0.006); var k := r.randf_range(0.62, 1.0); var c := _paint(0.44 * k, 0.262 * k, 0.118 * k * r.randf_range(0.85, 1.1)); var u := r.randf() * 3.0; var v := r.randf() * 3.0
			var p := [Vector3(a, y - t, z), Vector3(e, y + t, z), Vector3(e, y + h - 0.014 + t, z), Vector3(a, y + h - 0.014 - t, z)]; var bk := Vector3(0, 0, -0.026); var m := Vector2(4, 0.86)
			B.quad(p[0], p[1], p[2], p[3], Vector3.BACK, c, m, [Vector2(u, v + h / 1.2), Vector2(u + (e - a) / 1.2, v + h / 1.2), Vector2(u + (e - a) / 1.2, v), Vector2(u, v)]); var dk := c * 0.72; dk.a = 0.7
			B.quad(p[3], p[2], p[2] + bk, p[3] + bk, Vector3.UP, dk, m); B.quad(p[0], p[1], p[1] + bk, p[0] + bk, Vector3.DOWN, dk, m); B.quad(p[1], p[2], p[2] + bk, p[1] + bk, Vector3.RIGHT, dk, m); B.quad(p[0], p[3], p[3] + bk, p[0] + bk, Vector3.LEFT, dk, m)
			for x in [a + 0.05, e - 0.05]: B.quad(Vector3(x - 0.006, y + h * 0.5 - 0.006, z + 0.002), Vector3(x + 0.006, y + h * 0.5 - 0.006, z + 0.002), Vector3(x + 0.006, y + h * 0.5 + 0.006, z + 0.002), Vector3(x - 0.006, y + h * 0.5 + 0.006, z + 0.002), Vector3.BACK, _paint(0.05, 0.05, 0.055), Vector2(0, 0.4))
			y += h
	return B.mesh(load("res://art/mat/trim.tres"))
## Little numbered markers the police leave on the floor. at = [place in the room's own axes, turn]
const BARS := {1: [[0.5, 0.0, 0.5, 1.0]], 2: [[0, 1, 1, 1], [1, 0.5, 1, 1], [0, 0.5, 1, 0.5], [0, 0, 0, 0.5], [0, 0, 1, 0]], 3: [[0, 1, 1, 1], [1, 0, 1, 1], [0, 0.5, 1, 0.5], [0, 0, 1, 0]], 4: [[0, 0.5, 0, 1], [0, 0.5, 1, 0.5], [1, 0, 1, 1]]}
static func markers(at: Array) -> ArrayMesh:
	var B := Build.new(); var lit := Color(0.36, 0.35, 0.34, 0.30); var pk := func(r: float, g: float, b: float) -> Vector2: return Vector2(0.0, roundf(sqrt(r) * 31.0) + 32.0 * roundf(sqrt(g) * 63.0) + 2048.0 * roundf(sqrt(b) * 31.0) + 0.5)
	var ye: Vector2 = pk.call(0.85, 0.56, 0.02); var bl: Vector2 = pk.call(0.01, 0.01, 0.01)
	for i in at.size():
		var o: Vector3 = at[i][0]; var b := Basis(Vector3.UP, float(at[i][1])); var w := 0.055; var h := 0.125
		for sgn: float in [1.0, -1.0]:
			var f := func(x: float, y: float, off := 0.0) -> Vector3: return o + b * Vector3(x * sgn, y * h, sgn * (0.045 * (1.0 - y) + off))
			var n := b * Vector3(0, 0.34, 0.94 * sgn); B.quad(f.call(-w, 0.0), f.call(w, 0.0), f.call(w, 1.0), f.call(-w, 1.0), n, lit, ye)
			for q: Array in BARS[1 + i % 4]:
				var x0 := (float(q[0]) - 0.5) * 0.042; var x1 := (float(q[2]) - 0.5) * 0.042; var y0 := 0.24 + float(q[1]) * 0.52; var y1 := 0.24 + float(q[3]) * 0.52
				if absf(x1 - x0) < 0.001: x0 -= 0.006; x1 += 0.006
				else: y0 -= 0.045; y1 += 0.045
				B.quad(f.call(x0, y0, 0.0015), f.call(x1, y0, 0.0015), f.call(x1, y1, 0.0015), f.call(x0, y1, 0.0015), n, lit, bl)
	return B.mesh(load("res://art/mat/room.tres"))
static var _dark: ShaderMaterial
## A room with its lamps off: only what comes through the window
static func dark() -> ShaderMaterial:
	if _dark == null: _dark = load("res://art/mat/room.tres").duplicate(); _dark.set_shader_parameter("power", 0.34); _dark.set_shader_parameter("lamps", 0.0)
	return _dark
