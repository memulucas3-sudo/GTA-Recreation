extends SceneTree
## Where the heads of all traffic lights hang: world/cells -> world/signals.bin, 5 floats each: middle lens x, y, z, the way it looks, its place in the rhythm (kit.gdshader).
## Run after dev/import_world.gd: godot --headless --path game -s dev/signals.gd
const HEADS := {"signal": [Vector3(-3.2, 5.108, 0.163), Vector3(0, 3.0, 0.303)], "signal_long": [Vector3(-3.6, 5.428, 0.163), Vector3(-6.6, 5.518, 0.163), Vector3(0, 3.0, 0.303)]}          # tools/art/props_street.py signalbox()
func _init() -> void:
	var o := PackedFloat32Array(); var n := 0
	for f in DirAccess.get_files_at("res://world/cells"):
		if not f.ends_with(".res"): continue
		var d: CellData = load("res://world/cells/" + f)
		for k in d.kinds.size():
			if not HEADS.has(d.kinds[k]): continue
			var b: PackedFloat32Array = d.bufs[k]
			for i in b.size() / 16:
				var q := i * 16; var t := Transform3D(Basis(Vector3(b[q], b[q + 4], b[q + 8]), Vector3(b[q + 1], b[q + 5], b[q + 9]), Vector3(b[q + 2], b[q + 6], b[q + 10])), Vector3(b[q + 3], b[q + 7], b[q + 11])); n += 1
				for h: Vector3 in HEADS[d.kinds[k]]: var p := t * h; o.append_array([p.x, p.y, p.z, atan2(t.basis.z.x, t.basis.z.z), b[q + 15]])
	var w := FileAccess.open("res://world/signals.bin", FileAccess.WRITE); w.store_buffer(o.to_byte_array()); w.close(); print("traffic lights ", n, ", heads ", o.size() / 5); quit()
