class_name PeopleLib extends RefCounted
## Joins body parts into one skinned mesh per detail level. Results are cached by outfit.
const EXPR := ["blink", "smile", "mad", "fear"]
static var _parts := {}
static var _cache := {}
static var _mats := {}
static func mats() -> Dictionary:
	if _mats.is_empty(): _mats = {"body": load("res://art/mat/person.tres"), "hair": load("res://art/mat/hair.tres")}
	return _mats
static func part(n: String) -> PersonPart:
	if not _parts.has(n): _parts[n] = load("res://art/people/%s.res" % n)
	return _parts[n]
static func compose(names: Array, faces := false) -> Array:
	var key := "|".join(names) + ("!" if faces else "")
	if _cache.has(key): return _cache[key]
	var out := []; var mt := mats(); var fit := []
	for n in names:
		if part(n).meta.has("fit"): fit = part(n).meta.fit
	var laid := {}             # the haircuts as they lie on this very head
	for n: String in names:
		if n.begins_with("head_") and ResourceLoader.exists("res://art/people/fit/" + n + ".res"): laid = (load("res://art/people/fit/" + n + ".res") as PersonPart).meta
	var cover := 99.0          # a shirt worn outside hides whatever trousers reach above its hem
	for n in names: cover = minf(cover, part(n).meta.get("cover", 99.0))
	var cuff := 99.0           # and long trousers hide the shaft of a boot
	for n in names: cuff = minf(cuff, part(n).meta.get("hem", 99.0))
	var worn := names.any(func(n): return part(n).meta.kind == "hair" and n != "hair_thinning")          # under hair the scalp lies deeper and in the dark, so that no skin pokes through
	for l in 3:
		var m := ArrayMesh.new(); var expr: bool = faces and l == 0
		if expr:
			for e in EXPR: m.add_blend_shape(e)
			m.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_RELATIVE
		for sf in ["body", "hair"]:
			var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var X := PackedVector2Array(); var C := PackedColorArray(); var B := PackedInt32Array(); var W := PackedFloat32Array(); var I := PackedInt32Array(); var S := {}
			for e in EXPR: S[e] = PackedVector3Array()
			for n in names:
				var p := part(n); var d: Dictionary = p.lods[mini(l, p.lods.size() - 1)]
				if not d.has(sf): continue
				var a: Array = d[sf]; var o := V.size(); var pv: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				if laid.has(n) and (laid[n][l] as PackedVector3Array).size() == pv.size(): pv = laid[n][l]
				elif fit.size() and p.meta.kind in ["hair", "hat"]: pv = Transform3D(Basis.from_scale(Vector3(fit[0], fit[1], fit[2])), Vector3(fit[3], fit[4], fit[5])) * pv
				var cv: PackedColorArray = a[Mesh.ARRAY_COLOR]
				if worn and sf == "body" and p.meta.has("scalp"):
					var sc: Array = p.meta.scalp[mini(l, p.meta.scalp.size() - 1)]; var nv: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; pv = pv.duplicate(); cv = cv.duplicate()
					for i in mini(sc.size(), pv.size()):
						var k := smoothstep(3.0, 13.0, float(sc[i]))
						if k > 0.0: pv[i] -= nv[i] * 0.010 * k; var dk := lerpf(1.0, 0.40, k) * lerpf(1.0, 0.38, smoothstep(10.0, 20.0, float(sc[i]))); cv[i] = Color(cv[i].r * dk, cv[i].g * dk, cv[i].b * dk, cv[i].a)
				V.append_array(pv); N.append_array(a[Mesh.ARRAY_NORMAL]); U.append_array(a[Mesh.ARRAY_TEX_UV]); C.append_array(cv); B.append_array(a[Mesh.ARRAY_BONES]); W.append_array(a[Mesh.ARRAY_WEIGHTS]); var q := Vector2(p.layer * 8.0, 0)
				for v: Vector2 in a[Mesh.ARRAY_TEX_UV2]: X.append(v + q)
				if p.meta.kind == "bottom" and cover < 9.0:
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var yc := cover + 0.028
					for i in range(0, ix.size(), 3):
						if minf(pv[ix[i]].y, minf(pv[ix[i + 1]].y, pv[ix[i + 2]].y)) < yc: I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				elif p.meta.kind == "shoes" and cuff < 0.3:
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					for i in range(0, ix.size(), 3):
						if minf(pv[ix[i]].y, minf(pv[ix[i + 1]].y, pv[ix[i + 2]].y)) < cuff + 0.02: I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				else:
					for i: int in a[Mesh.ARRAY_INDEX]: I.append(i + o)
				if expr:
					for e in EXPR:
						if d.has("shapes") and sf == "body": S[e].append_array(d.shapes[e])
						else: S[e].resize(V.size())
			if I.is_empty(): continue
			var r := []; r.resize(Mesh.ARRAY_MAX); r[Mesh.ARRAY_VERTEX] = V; r[Mesh.ARRAY_NORMAL] = N; r[Mesh.ARRAY_TEX_UV] = U; r[Mesh.ARRAY_TEX_UV2] = X; r[Mesh.ARRAY_COLOR] = C; r[Mesh.ARRAY_BONES] = B; r[Mesh.ARRAY_WEIGHTS] = W; r[Mesh.ARRAY_INDEX] = I; var bs := []
			if expr:
				var z := PackedVector3Array(); z.resize(V.size())
				for e in EXPR: var b := []; b.resize(Mesh.ARRAY_MAX); b[Mesh.ARRAY_VERTEX] = S[e]; b[Mesh.ARRAY_NORMAL] = z; bs.append(b)
			r[Mesh.ARRAY_CUSTOM0] = V.to_byte_array().to_float32_array(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, r, bs, {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); m.surface_set_material(m.get_surface_count() - 1, mt[sf])
		out.append(m)
	_cache[key] = out; return out
