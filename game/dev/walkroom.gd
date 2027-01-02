extends SceneTree
## How much room there is on both sides of every piece of pavement people walk along -> graph.res walk_w. Walkers keep to the side of their way, but never inside a wall.
##   godot --headless --path . -s dev/walkroom.gd        (after dev/import_world.gd, dev/import_graph.gd and dev/shopwalls.gd)
const BODY := 0.30; const MOST := 0.95
var bodies := {}
func _init() -> void: _go()
func _cell(p: Vector3) -> Vector2i: return Vector2i(floori((p.x + 1536.0) / 192.0), floori((p.z + 1536.0) / 192.0))
func _need(c: Vector2i) -> bool:                                                     # the solid world of this cell and its neighbours; true = something was added
	var new := false
	for o: Vector2i in bodies.keys(): if absi(o.x - c.x) > 2 or absi(o.y - c.y) > 2: if bodies[o]: bodies[o].free()
	for o: Vector2i in bodies.keys(): if absi(o.x - c.x) > 2 or absi(o.y - c.y) > 2: bodies.erase(o)
	for x in range(-1, 2):
		for y in range(-1, 2):
			var o := c + Vector2i(x, y); if bodies.has(o): continue
			var f := "res://world/cells/c_%d_%d.res" % [o.x, o.y]; bodies[o] = null; if not ResourceLoader.exists(f): continue
			var d: CellData = ResourceLoader.load(f, "", ResourceLoader.CACHE_MODE_IGNORE); var b := StaticBody3D.new(); b.position = Vector3((o.x + 0.5) * 192.0 - 1536.0, 0, (o.y + 0.5) * 192.0 - 1536.0)
			for a in d.faces: if a.size(): var s := ConcavePolygonShape3D.new(); s.set_faces(a); var cs := CollisionShape3D.new(); cs.shape = s; b.add_child(cs)
			root.add_child(b); bodies[o] = b; new = true
	return new
func _go() -> void:
	await process_frame
	var g: CityGraph = load("res://world/graph.res"); var n := g.walk_e.size() / 4; var W := PackedFloat32Array(); W.resize(n * 2); var by := {}; var t0 := Time.get_ticks_msec()
	for e in n: var a: Vector3 = g.walk[int(g.walk_e[e * 4])]; var b: Vector3 = g.walk[int(g.walk_e[e * 4 + 1])]; by.get_or_add(_cell((a + b) * 0.5), []).append(e)
	var K := by.keys(); K.sort(); var tight := 0; var none := 0; var cross := []; var sp := root.world_3d.direct_space_state; var q := PhysicsRayQueryParameters3D.new(); q.collision_mask = 1; q.hit_from_inside = false
	for c: Vector2i in K:
		if _need(c): await physics_frame; await physics_frame
		for e: int in by[c]:
			var a: Vector3 = g.walk[int(g.walk_e[e * 4])]; var b: Vector3 = g.walk[int(g.walk_e[e * 4 + 1])]; var d := b - a; var l := d.length(); var f := Vector3(d.x, 0, d.z).normalized(); var side := Vector3.UP.cross(f); var free := [MOST + BODY, MOST + BODY]; var m := maxi(int(ceil(l / 0.5)), 1)
			for i in m + 1:
				var p := a.lerp(b, float(i) / m); var gy := p.y; q.from = p + Vector3(0, 1.2, 0); q.to = p - Vector3(0, 1.5, 0); var h := sp.intersect_ray(q); if h.size(): gy = h.position.y
				for y in [0.55, 1.35]:
					var o := Vector3(p.x, gy + y, p.z)
					for s in 2:
						q.from = o; q.to = o + side * (1.0 if s == 1 else -1.0) * (MOST + BODY); h = sp.intersect_ray(q); if h.size() and absf(h.normal.y) < 0.6: free[s] = minf(free[s], o.distance_to(h.position))
			for y in [0.55, 1.35]:                                                          # and does the way itself lead through a wall?
				q.from = a + Vector3(0, y, 0); q.to = b + Vector3(0, y, 0); var h := sp.intersect_ray(q); if h.is_empty(): q.from = b + Vector3(0, y, 0); q.to = a + Vector3(0, y, 0); h = sp.intersect_ray(q)
				if h.size() and absf(h.normal.y) < 0.35: cross.append([e, a.snappedf(0.1), b.snappedf(0.1), (h.position as Vector3).snappedf(0.1), (h.normal as Vector3).snappedf(0.1)]); break
			W[e * 2] = clampf(float(free[0]) - BODY, -BODY, MOST); W[e * 2 + 1] = clampf(float(free[1]) - BODY, -BODY, MOST)          # below zero: keep away from that side
			if minf(W[e * 2], W[e * 2 + 1]) < 0.85: tight += 1
			if maxf(W[e * 2], W[e * 2 + 1]) < 0.05: none += 1
	g.walk_w = W; ResourceSaver.save(g, "res://world/graph.res", ResourceSaver.FLAG_COMPRESS); print("WAYS ", n, "  with less room than people take so far ", tight, "  with none at all ", none, "  through a wall ", cross.size(), "  secs ", (Time.get_ticks_msec() - t0) / 1000.0)
	for r in cross.slice(0, 40): print("   way %d from %s to %s  wall at %s normal %s" % r)
	quit()
