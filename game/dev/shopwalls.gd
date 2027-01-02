extends SceneTree
## Walls of the town that stand inside a shop somebody can walk into (two houses that overlap a little). The picture hides them, but one would run into them.
##   godot --headless --path . -s dev/shopwalls.gd              lists them
##   godot --headless --path . -s dev/shopwalls.gd -- cut       takes those parts out of the solid world and saves the cells (after dev/import_world.gd)
const KIND := ["cafe", "diner", "bar", "grocer", "clothes", "pharmacy", "clinic", "books", "records", "guns", "pawn", "bank", "office", "laundry", "arcade", "gym", "hardware", "florist", "flat", "lobby"]
const LO := [0.16, 0.36, 0.02]; const HI := [4.84, 7.76, 2.9]                      # the inside of a room: across (of 5), into it, up
var kinds := {}
func _init() -> void:
	var cut := "cut" in OS.get_cmdline_user_args(); var P: Dictionary = (load("res://world/graph.res") as CityGraph).places; var S: Array = P.shops; var by := {}
	for i in S.size(): var c := Vector2i(int(S[i][8]), int(S[i][9])); by.get_or_add(c, []).append(i)
	var bad := 0; var pieces := 0; var t0 := Time.get_ticks_msec(); var worst := []; var saved := 0
	var cells := {}                                                                    # a room can reach into the next cell: look into the neighbours too
	for c: Vector2i in by:
		for dx in range(-1, 2): for dz in range(-1, 2): var o := c + Vector2i(dx, dz); if not cells.has(o): cells[o] = []
		for i: int in by[c]:
			var s: Array = S[i]; var xf := Transform3D(Basis(Vector3.UP, float(s[3])), Vector3(s[0], s[1], s[2])); var m := xf * Vector3(float(s[4]) * 0.5, 0, -4.0)
			for o: Vector2i in cells: if absi(o.x - c.x) < 2 and absi(o.y - c.y) < 2:
				var u := Vector2(o) * 192.0 - Vector2(1536, 1536); if m.x > u.x - 6.0 and m.x < u.x + 198.0 and m.z > u.y - 6.0 and m.z < u.y + 198.0: cells[o].append(i)
	var foreign := {}                                                                  # shop -> {"cell piece triangle": true}
	for round_ in 2 if cut else 1:
		var many := {}                                                                 # how many shops there are of each kind and style
		for s: Array in S: var kk := "%s_%d" % [KIND[int(s[6])], int(s[5])]; many[kk] = int(many.get(kk, 0)) + 1
		if round_ == 1: _judge(worst, many, foreign)
		for c: Vector2i in cells:
			var f := "res://world/cells/c_%d_%d.res" % [c.x, c.y]
			if cells[c].is_empty() or not ResourceLoader.exists(f): continue
			var d: CellData = load(f); var org := Vector3((c.x + 0.5) * 192.0 - 1536.0, 0, (c.y + 0.5) * 192.0 - 1536.0); var touched := false
			for p in d.faces.size():
				var a := d.faces[p]; if a.is_empty(): continue
				var box := AABB(a[0], Vector3.ZERO); for v in a: box = box.expand(v)
				box.position += org; var out := PackedVector3Array(); var drop := {}
				for i: int in cells[c]:
					var s: Array = S[i]; var w: float = s[4]; var xf := Transform3D(Basis(Vector3.UP, float(s[3])), Vector3(s[0], s[1], s[2])); var rb := xf * AABB(Vector3(0, 0, -7.9), Vector3(w, 3.0, 7.9)); if not box.intersects(rb): continue
					var inv := (xf.affine_inverse() * Transform3D(Basis(), org)); var k := w / 5.0; var M := _meta(s); var lb := AABB(rb.position - org, rb.size)
					for t in range(0, a.size(), 3):
						var A := a[t]; var B := a[t + 1]; var C := a[t + 2]
						if maxf(A.x, maxf(B.x, C.x)) < lb.position.x or minf(A.x, minf(B.x, C.x)) > lb.end.x or maxf(A.z, maxf(B.z, C.z)) < lb.position.z or minf(A.z, minf(B.z, C.z)) > lb.end.z or maxf(A.y, maxf(B.y, C.y)) < lb.position.y + 0.02 or minf(A.y, minf(B.y, C.y)) > lb.end.y: continue
						var n := (B - A).cross(C - A); var ar := n.length(); if ar < 1e-6 or absf(n.y) > ar * 0.5: continue
						var L := [inv * A, inv * B, inv * C]; var poly := []; for v: Vector3 in L: poly.append(Vector3(v.x / k, -v.z, v.y))
						poly = _clip(poly); if poly.size() < 3: continue
						var e := Vector3.ZERO; for g in range(1, poly.size() - 1): e += (poly[g] - poly[0]).cross(poly[g + 1] - poly[0])
						var area := e.length() * 0.5; if area < 0.02: continue
						var mid := Vector3.ZERO; for v: Vector3 in poly: mid += v
						mid /= poly.size(); if _own(M, mid, poly): continue
						if round_ == 1:
							if foreign.has("%d %s %d %d" % [i, c, p, t]): drop[t] = i
							continue
						pieces += 1; worst.append([area, i, mid.snappedf(0.01), "%s_%d" % [KIND[int(s[6])], int(s[5])], (org + (A + B + C) / 3.0).snappedf(0.1), "%d %s %d %d" % [i, c, p, t]])
				if drop.size():
					touched = true
					for t in range(0, a.size(), 3):
						if not drop.has(t): out.append(a[t]); out.append(a[t + 1]); out.append(a[t + 2]); continue
						for q: Array in _outside([a[t], a[t + 1], a[t + 2]], cells[c], S, org): for g in range(1, q.size() - 1): out.append(q[0]); out.append(q[g]); out.append(q[g + 1])
					d.faces[p] = out
			if touched: ResourceSaver.save(d, f, ResourceSaver.FLAG_COMPRESS); saved += 1
	var shops := {}; for q: Array in worst: shops[q[1]] = float(shops.get(q[1], 0.0)) + float(q[0])
	bad = shops.size(); worst.sort(); worst.reverse()
	print("SHOPS ", S.size(), "  with a strange wall inside ", bad, "  pieces ", pieces, "  cells saved ", saved, "  secs ", (Time.get_ticks_msec() - t0) / 1000.0)
	var odd := {}; var kinds_ := {}; for s: Array in S: var kk := "%s_%d" % [KIND[int(s[6])], int(s[5])]; kinds_[kk] = int(kinds_.get(kk, 0)) + 1
	foreign.clear(); var F_ := _judge(worst, kinds_, foreign); for q: Array in F_: odd[q[1]] = float(odd.get(q[1], 0.0)) + float(q[0])
	var hist := [0, 0, 0, 0, 0]; for i in odd: hist[0 if odd[i] < 0.1 else (1 if odd[i] < 0.5 else (2 if odd[i] < 2.0 else (3 if odd[i] < 6.0 else 4)))] += 1
	print("   not furniture: ", odd.size(), " shops   area under 0.1 / 0.5 / 2 / 6 / more: ", hist); var few := []; for k: String in kinds_: if kinds_[k] < 5: few.append([k, kinds_[k]])
	print("   rare kinds ", few); worst = F_
	for q in worst.slice(0, 25): print("   area %.2f shop %d %s at %s   world %s" % [q[0], q[1], q[3], q[2], q[4]])
	quit()
## The same piece in the same kind of shop again and again is furniture the list does not know. What stands in one place only came with the house next door
func _judge(L: Array, many: Dictionary, foreign: Dictionary) -> Array:
	var same := {}; var out := []
	for q: Array in L: same.get_or_add("%s %s" % [q[3], (q[2] as Vector3).snappedf(0.1)], {})[q[1]] = true
	for q: Array in L:
		var n: int = same["%s %s" % [q[3], (q[2] as Vector3).snappedf(0.1)]].size(); var m: int = many[q[3]]
		if n >= 4 or n >= m * 0.5 and (m > 1 or float(q[0]) < 0.6): continue
		out.append(q); foreign[q[5]] = true
	return out
const STYLE := ["glass", "wood", "steel", "lobby"]
func _meta(s: Array) -> Dictionary:
	var n: String = KIND[int(s[6])] + "_" + STYLE[int(s[5])]; if not kinds.has(n): kinds[n] = (load("res://art/rooms/%s.res" % n) as RoomKind).meta
	return kinds[n]
## Is this piece a side of the room's own furniture or its own wall?
func _own(M: Dictionary, p: Vector3, poly: Array) -> bool:
	for b: Array in M.solid:
		if p.x < b[0] - 0.05 or p.x > b[3] + 0.05 or p.y < b[1] - 0.05 or p.y > b[4] + 0.05 or p.z < b[2] - 0.05 or p.z > b[5] + 0.05: continue
		return true
	return false
func _clip(poly: Array) -> Array:
	for ax in 3:
		poly = _half(poly, ax, LO[ax], 1.0); if poly.size() < 3: return []
		poly = _half(poly, ax, HI[ax], -1.0); if poly.size() < 3: return []
	return poly
func _half(poly: Array, ax: int, at: float, sg: float) -> Array:
	var out := []
	for i in poly.size():
		var a: Vector3 = poly[i]; var b: Vector3 = poly[(i + 1) % poly.size()]; var da := (a[ax] - at) * sg; var db := (b[ax] - at) * sg
		if da >= 0.0: out.append(a)
		if (da > 0.0 and db < 0.0) or (da < 0.0 and db > 0.0): out.append(a.lerp(b, da / (da - db)))
	return out
## What is left of a triangle when every room it crosses is taken out of it
func _outside(tri: Array, L: Array, S: Array, org: Vector3) -> Array:
	var parts := [tri]
	for i: int in L:
		var s: Array = S[i]; var k: float = float(s[4]) / 5.0; var xf := Transform3D(Basis(Vector3.UP, float(s[3])), Vector3(s[0], s[1], s[2])); var rb := xf * AABB(Vector3(0, 0, -7.9), Vector3(s[4], 3.0, 7.9)); var inv := xf.affine_inverse() * Transform3D(Basis(), org); var back := inv.affine_inverse(); var next := []
		for q: Array in parts:
			var bb := AABB(q[0], Vector3.ZERO); for v: Vector3 in q: bb = bb.expand(v)
			bb.position += org; if not bb.intersects(rb): next.append(q); continue
			var r := []; for v: Vector3 in q: var l := inv * v; r.append(Vector3(l.x / k, -l.z, l.y))
			if _clip(r).size() < 3: next.append(q); continue
			for ax in 3:                                                                   # one half space after the other: what lies outside of it stays
				for e in [[LO[ax], 1.0], [HI[ax], -1.0]]:
					var o := _half(r, ax, e[0], -e[1]); if o.size() >= 3: var g := []; for v: Vector3 in o: g.append(back * Vector3(v.x * k, v.z, -v.y)); next.append(g)
					r = _half(r, ax, e[0], e[1]); if r.size() < 3: break
				if r.size() < 3: break
		parts = next
	return parts
