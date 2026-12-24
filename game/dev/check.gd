extends Node
## Loads every script so that mistakes show up at once: godot --headless --path . dev/check.tscn
func _ready() -> void:
	var bad := 0; var n := 0; var q := ["res://"]
	while q.size():
		var d: String = q.pop_back()
		for s in DirAccess.get_directories_at(d): if not s.begins_with("."): q.append(d.path_join(s))
		for f in DirAccess.get_files_at(d):
			if f.ends_with(".gd"):
				n += 1; var s = load(d.path_join(f))
				if s == null or not s.can_instantiate(): bad += 1; print("BAD ", d.path_join(f))
	print("scripts ", n, " bad ", bad); get_tree().quit(1 if bad else 0)
