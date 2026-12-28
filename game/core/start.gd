extends Node
## First scene: puts the loading screen up, fetches the big files on background threads, then hands over to the game.
const DIRS := ["res://art/cars", "res://art/people", "res://art/props", "res://art/arms", "res://art/rooms"]
var keep: Array[Resource] = []
func _ready() -> void:
	preload("res://core/guard.gd").begin(); RenderingServer.set_default_clear_color(Color(0.043, 0.063, 0.078)); Boot.up(get_tree()); await get_tree().process_frame; await get_tree().process_frame
	var F := Boot.shader_files(); var got: Array[Resource] = []
	for f in F:
		got.append(Boot.build(f))
		if Boot.on: Boot.on.line = "Mixing the paint"; Boot.on.want = 0.16 * got.size() / F.size()
		await get_tree().process_frame
	Boot.shaders = got
	for f in ResourceLoader.list_directory("res://art/mat"):
		if not f.ends_with(".tres"): continue
		var m := load("res://art/mat/" + f); keep.append(m); if m is Material: (m as Material).get_rid()
		await get_tree().process_frame
	if Boot.on: Boot.on.line = "Rehearsing the cast"
	await get_tree().process_frame
	Moves.setup()
	var L: PackedStringArray = ["res://world/graph.res", "res://world/far.res", "res://main.tscn"]
	for f: String in ["res://world/county.res", "res://world/occ.res"]: if ResourceLoader.exists(f): L.append(f)
	for d in DIRS: for f in ResourceLoader.list_directory(d): if f.ends_with(".res") or f.ends_with(".tres"): L.append(d + "/" + f)
	var wait_ := {}; var i := 0; var ok := 0; var n := L.size(); var last := Time.get_ticks_usec()
	while ok < n:
		var t0 := Time.get_ticks_usec()
		while i < n and wait_.size() < 2:                  # two at a time: the renderer's own helpers need threads as well
			if ResourceLoader.load_threaded_request(L[i], "", false) == OK: wait_[L[i]] = true
			else: ok += 1
			i += 1
		while true:
			for p: String in wait_.keys():
				var s := ResourceLoader.load_threaded_get_status(p); if s == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
				if s == ResourceLoader.THREAD_LOAD_LOADED: keep.append(ResourceLoader.load_threaded_get(p))
				wait_.erase(p); ok += 1
			if wait_.size() < 2 or Time.get_ticks_usec() - t0 > 9000: break
			OS.delay_usec(300)
		if Time.get_ticks_usec() - last < 11000 and wait_.size() < 2 and i < n: continue
		last = Time.get_ticks_usec()
		if Boot.on: Boot.on.line = "Unpacking the county"; Boot.on.want = 0.18 + 0.37 * ok / n
		await get_tree().process_frame
	Store.kept = keep; get_tree().change_scene_to_file("res://main.tscn")
