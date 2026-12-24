extends Node
## First scene: puts the loading screen up, fetches the big files on background threads, then hands over to the game.
const DIRS := ["res://art/mat", "res://art/cars", "res://art/people", "res://art/props", "res://art/arms"]
var keep: Array[Resource] = []
func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.043, 0.063, 0.078)); Boot.up(get_tree()); await get_tree().process_frame; await get_tree().process_frame
	var L: PackedStringArray = ["res://world/graph.res", "res://world/far.res", "res://main.tscn"]
	for d in DIRS: for f in ResourceLoader.list_directory(d): if f.ends_with(".res") or f.ends_with(".tres"): L.append(d + "/" + f)
	var wait_ := {}; var i := 0; var ok := 0; var n := L.size()
	while ok < n:
		while i < n and wait_.size() < 10:                 # a handful at a time keeps memory and the screen calm
			if ResourceLoader.load_threaded_request(L[i], "", false) == OK: wait_[L[i]] = true
			else: ok += 1
			i += 1
		for p: String in wait_.keys():
			var s := ResourceLoader.load_threaded_get_status(p); if s == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
			if s == ResourceLoader.THREAD_LOAD_LOADED: keep.append(ResourceLoader.load_threaded_get(p))
			wait_.erase(p); ok += 1
		if Boot.on: Boot.on.line = "Unpacking Port Maren"; Boot.on.want = 0.55 * ok / n
		await get_tree().process_frame
	Store.kept = keep; get_tree().change_scene_to_file("res://main.tscn")
