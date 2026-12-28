extends RefCounted
## Watches over the start of the game. If it was closed by an error twice in a row before it had really begun, it goes easy from then on: lowest picture settings,
## everything is drawn even behind houses, plain animation. That holds until the next version of the app, or until a start was given up on purpose.
const FILE := "user://start.txt"
static var careful := false
static var n := 0
static var open_ := false
static func begin() -> void:
	var f := FileAccess.open(FILE, FileAccess.READ); var w := f.get_line().split(" ") if f else PackedStringArray(); f = null
	n = int(w[0]) if w.size() == 2 and w[1] == _version() else 0; careful = n >= 2; open_ = true; _put(n + 1)
## The game has run for a while: this start was a good one
static func good() -> void:
	if open_: open_ = false; _put(2 if careful else 0)
## The player went to another app while it was still loading: that says nothing about this start
static func away() -> void:
	if open_: _put(n)
static func ease() -> void:
	if not careful: return
	Store.set_.quality = 0; Store.set_.scale = minf(float(Store.set_.scale), 0.7); Game.main.get_viewport().use_occlusion_culling = false
static func _version() -> String: return str(ProjectSettings.get_setting("application/config/version", "0")).replace(" ", "")
static func _put(k: int) -> void:
	var f := FileAccess.open(FILE, FileAccess.WRITE)
	if f: f.store_line("%d %s" % [k, _version()]); f.close()
