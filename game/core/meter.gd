class_name Meter
## Stopwatches for the performance test: which part of the game held a picture up? They cost next to nothing while they are off.
static var on := false; static var all := {}; static var now_ := {}
static func lap(k: String, t0: int) -> void:
	if not on: return
	var u := Time.get_ticks_usec() - t0; var r: PackedInt64Array = all.get(k, PackedInt64Array([0, 0, 0])); r[0] += u; r[1] = maxi(r[1], u); r[2] += 1; all[k] = r; now_[k] = int(now_.get(k, 0)) + u
## Heavy jobs take turns: true for the first one that asks during a picture, the others ask again in the next. late = how long it has been due (0 or less, in seconds): nobody waits
## longer than a fifth of a second, and when the pictures come slowly anyway (under 25 a second) nobody waits at all
static var turn_ := -1; static var root_: Window
static func turn(late := 0.0) -> bool:
	var f := Engine.get_process_frames()
	if turn_ == f and late > -0.2:
		if root_ == null: root_ = (Engine.get_main_loop() as SceneTree).root
		if root_.get_process_delta_time() < 0.04: return false
	turn_ = f; return true
static func clear() -> void: all = {}; now_ = {}
## Everything measured since clear(), dearest first: [name, total ms, longest ms, times]
static func table() -> Array:
	var L := []; for k: String in all: var r: PackedInt64Array = all[k]; L.append([k, r[0] / 1000.0, r[1] / 1000.0, r[2]])
	L.sort_custom(func(a, b): return a[1] > b[1]); return L
