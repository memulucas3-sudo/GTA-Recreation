class_name PeopleLib extends RefCounted
## Joins body parts into one skinned mesh per detail level. Outfits are sewn on a helper thread before anybody wears them; the last MOST stay in store.
const MOST := 44
const EXPR := ["blink", "smile", "mad", "fear"]
const RIM := {"cap": [0.046, 0.016], "copcap": [0.046, 0.016], "beanie": [0.052, 0.0], "hardhat": [0.050, 0.026]}          # lower edge of every hat above the eyes: at the front, at the back
static var _parts := {}
static var _cache := {}
static var _mats := {}
static var _used := {}; static var _turn := 0; static var _wish: Array = []; static var _task := -1; static var _job: Array = []
static func mats() -> Dictionary:
	if _mats.is_empty(): _mats = {"body": load("res://art/mat/person.tres"), "strand": load("res://art/mat/strand.tres")}
	return _mats
## Leading characters bring sheets of their own: surface "skin:jude" -> skin_jude.tres. Loaded when somebody wears them, before the helper thread needs them
static func own(names: Array) -> void:
	mats()
	for n in names:
		for sf: String in part(n).lods[0]:
			if ":" in sf and not sf.begins_with("shapes") and not _mats.has(sf): _mats[sf] = load("res://art/mat/%s.tres" % sf.replace(":", "_"))
static func part(n: String) -> PersonPart:
	if not _parts.has(n): _parts[n] = load("res://art/people/%s.res" % n)
	return _parts[n]
## Everything the helper thread reads must be there before it starts: from then on nobody writes to these lists any more
static func warm() -> void:
	mats()
	for f in ResourceLoader.list_directory("res://art/people"): if f.ends_with(".res") and f != "anims.res": part(f.get_basename())
static func _key(names: Array, faces: bool) -> String: return "|".join(names) + ("!" if faces else "")
## Is this outfit ready to wear? If not, it is put on the list of the helper thread
static func ready_(names: Array, faces := false) -> bool:
	var k := _key(names, faces); if _cache.has(k): _turn += 1; _used[k] = _turn; return true
	own(names)
	if not (_job.size() and _job[0] == k):
		for w in _wish: if w[0] == k: poll(); return false
		_wish.append([k, names.duplicate(), faces, null]); if _wish.size() > 24: _wish.pop_front()
	poll(); return _cache.has(k)
static func has(names: Array, faces := false) -> bool: return _cache.has(_key(names, faces))
## Takes finished work from the helper thread and hands it the next outfit (called every frame)
static func poll() -> void:
	if _task >= 0:
		if not WorkerThreadPool.is_task_completed(_task): return
		_take()
	if _wish.size(): _job = _wish.pop_front(); var j := _job; _task = WorkerThreadPool.add_task(func() -> void: j[3] = _sew(j[1], j[2]))
## The game is closing: nothing may still be sewn when the graphics go away
static func finish() -> void:
	_wish.clear(); if _task >= 0: WorkerThreadPool.wait_for_task_completion(_task); _task = -1
	_job = []; _cache.clear(); _used.clear()
static func _take() -> void:
	WorkerThreadPool.wait_for_task_completion(_task); _task = -1; if _job.size() and _job[3] != null: _store(_job[0], _job[3])
	_job = []
static func _store(k: String, m: Array) -> void:
	_turn += 1; _cache[k] = m; _used[k] = _turn
	while _cache.size() > MOST:
		var old := ""; var t := _turn + 1
		for q: String in _used: if int(_used[q]) < t: t = _used[q]; old = q
		_cache.erase(old); _used.erase(old)
static func compose(names: Array, faces := false) -> Array:
	var k := _key(names, faces); if not _cache.has(k) and _job.size() and _job[0] == k: _take()
	if _cache.has(k): _turn += 1; _used[k] = _turn; return _cache[k]
	own(names); var t0 := Time.get_ticks_usec(); var m := _sew(names, faces); Meter.lap("outfit sewn at once", t0); _store(k, m); return m
static func _sew(names: Array, faces: bool) -> Array:
	var out := []; var mt := mats(); var fit := []
	for n in names:
		if part(n).meta.has("fit"): fit = part(n).meta.fit
	var cover := 99.0          # a shirt worn outside hides whatever trousers reach above its hem
	var waist: Array = []      # and how wide it is there, for 24 directions (tools/art/under.py)
	for n in names:
		if float(part(n).meta.get("cover", 99.0)) < cover: cover = part(n).meta.cover; waist = part(n).meta.get("waist", [])
	var hang := 99.0           # a long coat: the trousers stay, a little slimmer, down to its hem, because it opens when its wearer walks
	for n in names:
		if part(n).meta.has("skirt") and part(n).meta.kind == "top": hang = part(n).meta.skirt[1]
	var gown := 99.0           # hem of a skirt or dress: bare legs end a hand's breadth above it, so that no thigh comes through the cloth
	for n in names:
		if part(n).meta.has("skirt"): gown = minf(gown, part(n).meta.skirt[1])
	var mouth: Array = []      # and where the shoe ends (tools/art/shoes.py): centre of the ankle and 24 heights around it
	for n in names:
		if part(n).meta.has("mouth"): mouth = part(n).meta.mouth
	var belt: Array = []       # upper edge of trousers or skirt, 24 heights and 24 widths: a shirt that is tucked in goes inside
	for n in names:
		if part(n).meta.has("rim"): belt = part(n).meta.rim
	var cuff := 99.0           # and long trousers hide the shaft of a boot
	for n in names: cuff = minf(cuff, part(n).meta.get("hem", 99.0))
	var under: Array = []; var nk := Vector2(1.5761, 0.0134)          # where a top hides the skin of neck and chest: 24 directions with 24 heights each (tools/art/under.py)
	for n in names:
		if part(n).meta.has("under"): under = part(n).meta.under; nk = nk if float(part(n).meta.get("sex", 1.0)) > 0.5 else Vector2(1.4884, -0.0006)
	var hid := func(v: Vector3) -> bool: return v.y < nk.x + 0.10 and (int(under[clampi(int((atan2(v.x, v.z - nk.y) + PI) / TAU * 24.0), 0, 23)]) >> clampi(int((v.y - nk.x + 0.18) / 0.015), 0, 23)) & 1 == 1
	var rim: Array = []; var ey: Array = [0.0, 1.7, 0.13]          # a hat presses the hair flat and swallows the locks above its edge
	for n in names:
		if part(n).meta.kind == "hat": rim = RIM.get(n.get_slice("_", 0), RIM.cap)
		if part(n).meta.has("eye") and part(n).meta.eye is Array: ey = part(n).meta.eye
	var edge := func(v: Vector3) -> float: return float(ey[1]) + lerpf(rim[1], rim[0], clampf((v.z - float(ey[2]) + 0.17) / 0.19, 0.0, 1.0))
	var kinds := ["body"]; var levels := 3          # a fourth level is the one for close-ups
	for n in names:
		if faces and part(n).lods.size() > 3: levels = 4
		for sf: String in part(n).lods[0]:
			if not sf in kinds and not sf.begins_with("shapes"): kinds.append(sf)
	var crew := names.any(func(q): return part(q).meta.has("crew"))
	var apron := names.any(func(q): return q.begins_with("apron"))          # an apron has the fifth colour to itself; the shoes below it go with the trousers
	var skin := PackedVector3Array()          # the surface of the dressed body: where a bullet or a fist leaves its mark (Rig._surface)
	for l in levels:
		var m := ArrayMesh.new(); var expr: bool = faces and (l == 0 or l == 3)
		if expr:
			for e in EXPR: m.add_blend_shape(e)
			m.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED          # the engine keeps the normals of a shape as unit vectors: whole normals, never changes
		for sf: String in kinds:
			var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var X := PackedVector2Array(); var C := PackedColorArray(); var B := PackedInt32Array(); var W := PackedFloat32Array(); var I := PackedInt32Array(); var T := PackedFloat32Array(); var S := {}
			for e in EXPR: S[e] = PackedVector3Array(); S["n_" + e] = PackedVector3Array()
			for n in names:
				var p := part(n); var d: Dictionary = p.lods[l if l < p.lods.size() else (0 if l == 3 else p.lods.size() - 1)]
				if not d.has(sf): continue
				var a: Array = d[sf]; var o := V.size(); var pv: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				if fit.size() and p.meta.kind == "hat": pv = Transform3D(Basis.from_scale(Vector3(fit[0], fit[1], fit[2])), Vector3(fit[3], fit[4], fit[5])) * pv
				var cv: PackedColorArray = a[Mesh.ARRAY_COLOR]
				if rim.size() and (sf == "body" or sf.begins_with("skin:")) and p.meta.has("lift"):
					var lf: Array = p.meta.lift[mini(l, p.meta.lift.size() - 1)]; var nv: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; pv = pv.duplicate()
					for i in mini(lf.size(), pv.size()):
						if float(lf[i]) > 0.0: var e: float = edge.call(pv[i]); pv[i] -= nv[i] * float(lf[i]) * 0.0001 * smoothstep(e - 0.012, e + 0.004, pv[i].y)
				if rim.size() and sf == "strand" and p.meta.has("strands"):          # and hair that hangs out from under a hat is held to the head by its band
					pv = pv.duplicate(); var az := float(ey[2]) - 0.085
					for i in pv.size(): var k := 1.0 - 0.17 * (1.0 - smoothstep(0.0, 0.11, float(edge.call(pv[i])) - pv[i].y)); pv[i].x *= k; pv[i].z = az + (pv[i].z - az) * k
				if p.meta.kind == "bottom" and cover < 9.0:          # what reaches up under a shirt lies close to the body
					pv = pv.duplicate()
					for i in pv.size():
						if pv[i].y < cover - 0.035: continue
						var k := smoothstep(cover - 0.035, cover + 0.002, pv[i].y); var flat := Vector2(pv[i].x * (1.0 - 0.06 * k), (pv[i].z - 0.012) * (1.0 - 0.08 * k))
						if waist.size() == 24:
							var t := (atan2(flat.x, flat.y) + PI) / TAU * 24.0 - 0.5; var b := posmod(floori(t), 24); var c := (b + 1) % 24; var u := t - floorf(t); var lim := minf(lerpf(waist[b], waist[c], u), maxf(waist[b], waist[c])); var r := flat.length()
							if float(waist[b]) > 0.02 and float(waist[c]) > 0.02 and r > lim: flat *= lerpf(1.0, lim / r, k)
						pv[i].x = flat.x; pv[i].z = flat.y + 0.012
				if p.meta.kind == "bottom" and hang < 9.0:
					var nv: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; pv = pv.duplicate()
					for i in pv.size():
						if pv[i].y > hang - 0.01: pv[i] -= nv[i] * 0.013 * smoothstep(hang - 0.01, hang + 0.05, pv[i].y)
				var bare: bool = n.begins_with("legs"); var shod := PackedFloat32Array()
				if bare and mouth.size() >= 26:
					var nv: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; pv = pv.duplicate(); shod.resize(pv.size())
					for i in pv.size():
						if pv[i].y > 0.30: continue
						var t := (atan2(absf(pv[i].x) - float(mouth[0]), pv[i].z - float(mouth[1])) + PI) / TAU * 24.0 - 0.5; var b := posmod(floori(t), 24); var e := lerpf(mouth[2 + b], mouth[2 + (b + 1) % 24], t - floorf(t)) - pv[i].y
						if mouth.size() > 26 and b > 7 and b < 15: e = maxf(e, Vector2(absf(pv[i].x) - float(mouth[0]), pv[i].z - float(mouth[1])).length() - lerpf(mouth[26 + b], mouth[27 + b], t - floorf(t)))
						if e > 0.0: shod[i] = e; pv[i] -= nv[i] * 0.007 * smoothstep(-0.001, 0.010, e)
				if bare and gown < 9.0:
					var nv: PackedVector3Array = a[Mesh.ARRAY_NORMAL]; pv = pv.duplicate()
					for i in pv.size():
						if pv[i].y > gown - 0.03: pv[i] -= nv[i] * 0.012 * smoothstep(gown - 0.03, gown + 0.03, pv[i].y)
				var tucked := PackedByteArray()
				if p.meta.has("tuck") and belt.size() == 48 and sf == "body":          # and a tucked shirt into the waistband: drawn in from 7 cm above it, and what is out of sight in there is left out
					pv = pv.duplicate(); tucked.resize(pv.size())
					for i in pv.size():
						if pv[i].y > 1.25: continue
						var flat := Vector2(pv[i].x, pv[i].z - 0.012); var t := (atan2(flat.x, flat.y) + PI) / TAU * 24.0 - 0.5; var b := posmod(floori(t), 24); var c := (b + 1) % 24; var u := t - floorf(t); var top := lerpf(belt[b], belt[c], u); var k := smoothstep(top + 0.110, top + 0.040, pv[i].y)
						if k <= 0.0: continue
						var lim := minf(lerpf(belt[24 + b], belt[24 + c], u), maxf(belt[24 + b], belt[24 + c])) - 0.004 * smoothstep(top + 0.02, top - 0.01, pv[i].y); var r := flat.length()
						if lim < 0.03 or r > lim + 0.10: continue          # (a sleeve beside the hips)
						if pv[i].y < top - 0.012: tucked[i] = 1
						if r > lim: flat *= lerpf(1.0, lim / r, k); pv[i].x = flat.x; pv[i].z = flat.y + 0.012
				if p.meta.kind == "shoes" and cuff < 0.3:          # socks and shafts go into the trouser legs
					pv = pv.duplicate(); var mid := [Vector3.ZERO, Vector3.ZERO]; var cnt := [0, 0]
					for v in pv:
						if v.y > cuff - 0.012: var h := int(v.x > 0.0); mid[h] += v; cnt[h] += 1
					for i in pv.size():
						if pv[i].y > cuff - 0.012: var h := int(pv[i].x > 0.0); var c: Vector3 = mid[h] / float(cnt[h]); var k := 1.0 - 0.30 * smoothstep(cuff - 0.012, cuff + 0.016, pv[i].y); pv[i].x = c.x + (pv[i].x - c.x) * k; pv[i].z = c.z + (pv[i].z - c.z) * k
				V.append_array(pv); N.append_array(a[Mesh.ARRAY_NORMAL]); U.append_array(a[Mesh.ARRAY_TEX_UV]); C.append_array(cv); B.append_array(a[Mesh.ARRAY_BONES]); W.append_array(a[Mesh.ARRAY_WEIGHTS]); var q := Vector2(p.layer * 8.0 if sf == "body" else 0.0, 0)
				if a[Mesh.ARRAY_TANGENT] != null: T.append_array(a[Mesh.ARRAY_TANGENT])
				if apron and p.meta.kind == "shoes":
					for v: Vector2 in a[Mesh.ARRAY_TEX_UV2]: X.append(v + q - Vector2(1.0 if int(v.x) % 8 == 5 else 0.0, 0.0))
				else:
					for v: Vector2 in a[Mesh.ARRAY_TEX_UV2]: X.append(v + q)
				if p.meta.kind == "bottom" and cover < 9.0:
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var yc := cover + 0.028
					for i in range(0, ix.size(), 3):
						if minf(pv[ix[i]].y, minf(pv[ix[i + 1]].y, pv[ix[i + 2]].y)) < yc: I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				elif p.meta.kind == "shoes" and cuff < 0.3:
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					for i in range(0, ix.size(), 3):
						if minf(pv[ix[i]].y, minf(pv[ix[i + 1]].y, pv[ix[i + 2]].y)) < cuff + 0.02: I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				elif bare:
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					for i in range(0, ix.size(), 3):
						if minf(pv[ix[i]].y, minf(pv[ix[i + 1]].y, pv[ix[i + 2]].y)) > gown + 0.045: continue
						if shod.size() and minf(shod[ix[i]], minf(shod[ix[i + 1]], shod[ix[i + 2]])) > 0.016: continue
						I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				elif tucked.size():
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					for i in range(0, ix.size(), 3):
						if tucked[ix[i]] + tucked[ix[i + 1]] + tucked[ix[i + 2]] < 3: I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				elif crew and p.meta.kind == "head" and p.meta.has("hero"):          # collar bones under a closed shirt
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					for i in range(0, ix.size(), 3):
						if cv[ix[i]].r8 == 255 or cv[ix[i + 1]].r8 == 255 or cv[ix[i + 2]].r8 == 255: I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				elif under.size() and p.meta.kind == "head" and sf != "strand":
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					for i in range(0, ix.size(), 3):
						if not (hid.call(pv[ix[i]]) and hid.call(pv[ix[i + 1]]) and hid.call(pv[ix[i + 2]])): I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				elif rim.size() and p.meta.has("strands"):
					var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
					for i in range(0, ix.size(), 3):
						var g := (pv[ix[i]] + pv[ix[i + 1]] + pv[ix[i + 2]]) / 3.0
						if g.y < float(edge.call(g)) + 0.004: I.append(ix[i] + o); I.append(ix[i + 1] + o); I.append(ix[i + 2] + o)
				else:
					for i: int in a[Mesh.ARRAY_INDEX]: I.append(i + o)
				if expr:
					for e in EXPR:
						var sk: String = "shapes" if sf == "body" else "shapes:" + sf
						S[e].append_array(pv); S["n_" + e].append_array(a[Mesh.ARRAY_NORMAL])
						if not d.has(sk): continue
						var dx: PackedVector3Array = d[sk][e]; var to: PackedVector3Array = S[e]
						for i in dx.size(): to[o + i] += dx[i]
						S[e] = to
						if d[sk].has("n_" + e): var tn: PackedVector3Array = S["n_" + e]; tn.resize(o); tn.append_array(d[sk]["n_" + e]); S["n_" + e] = tn
			if I.is_empty(): continue
			if l == 1 and sf != "strand":
				for i in I: skin.append(V[i])
			var r := []; r.resize(Mesh.ARRAY_MAX); r[Mesh.ARRAY_VERTEX] = V; r[Mesh.ARRAY_NORMAL] = N; r[Mesh.ARRAY_TEX_UV] = U; r[Mesh.ARRAY_TEX_UV2] = X; r[Mesh.ARRAY_COLOR] = C; r[Mesh.ARRAY_BONES] = B; r[Mesh.ARRAY_WEIGHTS] = W; r[Mesh.ARRAY_INDEX] = I; var bs := []
			if T.size() == V.size() * 4: r[Mesh.ARRAY_TANGENT] = T
			if expr:
				for e in EXPR:
					var b := []; b.resize(Mesh.ARRAY_MAX); b[Mesh.ARRAY_VERTEX] = S[e]; b[Mesh.ARRAY_NORMAL] = S["n_" + e]; bs.append(b)
					if T.size() == V.size() * 4: b[Mesh.ARRAY_TANGENT] = T
			r[Mesh.ARRAY_CUSTOM0] = V.to_byte_array().to_float32_array(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, r, bs, {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); m.surface_set_material(m.get_surface_count() - 1, mt[sf]); m.surface_set_name(m.get_surface_count() - 1, sf)
		out.append(m)
	var shell := TriangleMesh.new()
	if skin.size() and shell.create_from_faces(skin): out[0].set_meta("shell", shell)
	if names.any(func(q): return part(q).meta.has("skirt")): out[0].set_meta("skirt", true)          # cloth that hangs: Rig.drape moves it
	return out
