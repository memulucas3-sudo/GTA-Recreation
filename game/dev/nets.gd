extends SceneTree
## Where one can walk inside every kind of room -> art/rooms/nets.bin.  godot --headless --path . -s dev/nets.gd   (after dev/import_rooms.gd)
func _init() -> void:
	var out := {}; var free := 0
	for f in DirAccess.get_files_at("res://art/rooms"):
		if not f.ends_with(".res") or f.begins_with("front_"): continue
		var K: RoomKind = load("res://art/rooms/" + f); var q := RoomKind.squares(K.meta); out[f.get_basename()] = q; free += q.count(0)
	var w := FileAccess.open("res://art/rooms/nets.bin", FileAccess.WRITE); w.store_buffer(var_to_bytes(out)); w.close(); print("rooms ", out.size(), "  free squares ", free, "  bytes ", FileAccess.get_file_as_bytes("res://art/rooms/nets.bin").size()); quit()
