extends Node
## Writes every weapon as seen from the hands that hold it (rest frame of the hand bones) for tools/art/handpose.py -> ../build/people/grips.json
func _ready() -> void:
	var A := Arms.new(); add_child(A); var o := {}
	for n in Arms.ORDER:
		if n == "fist": continue
		var g := A.model(n); var P := PackedVector3Array(); var I := PackedInt32Array(); var m: Mesh = A.mesh_of(n).lods[0]
		for s in m.get_surface_count(): var a := m.surface_get_arrays(s); var q: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var k := P.size(); P.append_array(q); for i in a[Mesh.ARRAY_INDEX]: I.append(i + k)
		var f := func(T: Transform3D) -> Array:
			var r := []
			for p in P: var v := T * p; r.append_array([snappedf(v.x, 0.00001), snappedf(v.y, 0.00001), snappedf(v.z, 0.00001)])
			return r
		o[n] = {r = f.call(g.transform), i = Array(I)}
		if Arms.LEFT.has(n): o[n].l = f.call(A.left_grip(n).affine_inverse() * g.transform)
		g.free()
	var ax := {}; ax.palm = [-A.palm.x, A.palm.y, A.palm.z]          # axes of the weapons in the mirrored hand, for pictures
	for n in ["pistol", "revolver", "smg", "shotgun", "rifle", "marksman", "launcher"]: var b: Basis = A.grip_tube if n == "launcher" else A.grip_long if Arms.INFO[n].get("two", false) else A.grip_short; var r := []; for c in 3: r.append_array([-b[c].x, b[c].y, b[c].z]); ax[n] = r
	var h2 := FileAccess.open(ProjectSettings.globalize_path("res://").path_join("../build/people/gripax.json"), FileAccess.WRITE); h2.store_string(JSON.stringify(ax)); h2.close()
	var h := FileAccess.open(ProjectSettings.globalize_path("res://").path_join("../build/people/grips.json"), FileAccess.WRITE); h.store_string(JSON.stringify(o)); h.close(); print("grips ", o.keys()); get_tree().quit()
