extends Node3D
## Writes the skinned triangles of a figure for checks outside: args = out.bin who level clip t [fist]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Moves.setup(); var lk := Looks.cast(a[1]) if Looks.CAST.has(a[1]) else {}
	PeopleLib.own(lk.parts); var r := Rig.new(lk, true); add_child(r); r.set_process(false); r.play(a[3], 0.0); r.seek(float(a[4]))
	if a.size() > 5: r.fist = 1.0
	for k in 40: r.advance(0.0001)
	r.seek(float(a[4])); r.core.step(r.k, 0.0, r.sk)
	var m: Mesh = r.meshes[int(a[2])]; var sk := r.sk; var bind := Rig.skin(r.female); var M := []; for b in sk.get_bone_count(): M.append(sk.get_bone_global_pose(b) * bind.get_bind_pose(b))
	var f := FileAccess.open(a[0], FileAccess.WRITE); f.store_32(m.get_surface_count())
	for s in m.get_surface_count():
		var A := m.surface_get_arrays(s); var P: PackedVector3Array = A[Mesh.ARRAY_VERTEX]; var N: PackedVector3Array = A[Mesh.ARRAY_NORMAL]; var B: PackedInt32Array = A[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = A[Mesh.ARRAY_WEIGHTS]; var I: PackedInt32Array = A[Mesh.ARRAY_INDEX]; var C: PackedColorArray = A[Mesh.ARRAY_COLOR]; var U: PackedVector2Array = A[Mesh.ARRAY_TEX_UV]
		var Q := PackedVector3Array(); Q.resize(P.size()); var R := PackedVector3Array(); R.resize(P.size()); var K := PackedFloat32Array(); K.resize(P.size())
		for i in P.size():
			var p := Vector3.ZERO; var n := Vector3.ZERO
			for q in 4: var w := W[i * 4 + q]; if w > 0.0: p += (M[B[i * 4 + q]] * P[i]) * w; n += (M[B[i * 4 + q]].basis * N[i]) * w
			Q[i] = p; R[i] = n.normalized(); K[i] = C[i].r if C.size() else 1.0
		var nm: PackedByteArray = str(m.surface_get_name(s)).to_utf8_buffer(); f.store_32(nm.size()); f.store_buffer(nm); f.store_32(P.size()); f.store_32(I.size()); f.store_buffer(Q.to_byte_array()); f.store_buffer(R.to_byte_array()); f.store_buffer(K.to_byte_array()); f.store_buffer(U.to_byte_array()); f.store_buffer(P.to_byte_array()); f.store_buffer(B.to_byte_array()); f.store_buffer(W.to_byte_array()); f.store_buffer(I.to_byte_array())
	f.close(); print("dumped"); get_tree().quit()
