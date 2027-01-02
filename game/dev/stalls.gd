extends SceneTree
## Bulbs of the market stalls for a world that was built before import_world.gd knew them: adds them to far.res and prints them for tools/world/lampmap.py
func _init() -> void:
	var far: FarData = load("res://world/far.res"); var have := {}; var n := 0; var L := far.lamps; var o := []
	for i in L.size() / 4: have[Vector3i(Vector3(L[i * 4], L[i * 4 + 1], L[i * 4 + 2]) * 4.0)] = true
	for f in DirAccess.get_files_at("res://world/cells"):
		if not f.ends_with(".res"): continue
		var d: CellData = load("res://world/cells/" + f); var k := d.kinds.find("stall")
		if k < 0: continue
		var b: PackedFloat32Array = d.bufs[k]
		for i in b.size() / 16:
			var q := i * 16; var t := Transform3D(Basis(Vector3(b[q], b[q + 4], b[q + 8]), Vector3(b[q + 1], b[q + 5], b[q + 9]), Vector3(b[q + 2], b[q + 6], b[q + 10])), Vector3(b[q + 3], b[q + 7], b[q + 11])); var p := t * Vector3(0.0, 2.16, 0.2); o.append([snappedf(t.origin.x, 0.01), snappedf(t.origin.z, 0.01)])
			if not have.has(Vector3i(p * 4.0)): far.lamps.append_array([p.x, p.y, p.z, 2.16 * t.basis.y.length()]); n += 1
	if n: ResourceSaver.save(far, "res://world/far.res", ResourceSaver.FLAG_COMPRESS)
	print("STALLS ", JSON.stringify(o)); print("stalls ", o.size(), ", bulbs added ", n, ", lamps now ", far.lamps.size() / 4); quit()
