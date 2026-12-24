extends Node3D
func _ready() -> void:
	var a := Time.get_ticks_usec(); var g: CityGraph = load("res://world/graph.res"); print("load ", (Time.get_ticks_usec() - a) / 1000.0); a = Time.get_ticks_usec(); var n := Nav.new(g); print("nav ", (Time.get_ticks_usec() - a) / 1000.0, " ms; turns ", g.turn_off.size(), " next ", g.nexts.size() / 3); a = Time.get_ticks_usec()
	var r := n.route(Vector3(-597, 7, 43), Vector3(381, 0, 177)); print("route pts ", r.size(), " ms ", (Time.get_ticks_usec() - a) / 1000.0); var L := 0.0
	for i in range(1, r.size()): L += r[i].distance_to(r[i - 1])
	print("route length ", L, " straight ", Vector3(-597, 7, 43).distance_to(Vector3(381, 0, 177))); a = Time.get_ticks_usec(); var w := n.walk_route(Vector3(-597, 7, 43), Vector3(-457, 7, 224)); print("walk pts ", w.size(), " ms ", (Time.get_ticks_usec() - a) / 1000.0); a = Time.get_ticks_usec()
	for i in 100: n.nearest_lane(Vector3(randf_range(-900, 900), 0, randf_range(-900, 900)))
	print("nearest us ", (Time.get_ticks_usec() - a) / 100.0); print(n.exits(5), n.len_[5], " spacing ", n.lane_path(5).size(), " codes ", g.walk_e.slice(0, 12)); var q := {}
	for i in g.node.size(): q[g.node[i].z >= 0] = q.get(g.node[i].z >= 0, 0) + 1
	print("signals ", q, " walk y ", g.walk[100], " lane y ", g.lane_pts[100], " h ", g.height.size()); var sc := {}
	for e in g.walk_e.size() / 4: if g.walk_e[e * 4 + 2] > 0.5: var k := "sig" if g.walk_e[e * 4 + 3] >= 0 else "nosig"; sc[k] = sc.get(k, 0) + 1
	print("crossings ", sc); get_tree().quit()
