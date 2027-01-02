class_name Nav extends RefCounted
## Finds the way: lanes and turns for cars, pavements for people, GPS routes.
var g: CityGraph; var lanes := 0; var len_ := PackedFloat32Array(); var grid := {}; var wgrid := {}; var wadj := {}; var road := AStar3D.new(); var foot := AStar3D.new(); var in_of := {}; const G := 32.0
var into := {}                      # node -> lanes that end there
func _init(graph: CityGraph) -> void:
	g = graph; lanes = g.lane_info.size() / 8; len_.resize(lanes); road.reserve_space(lanes); foot.reserve_space(g.walk.size())
	for i in lanes:
		var a := g.lane_off[i]; var b := g.lane_off[i + 1]; var l := 0.0; var seen := {}
		for k in range(a, b):
			if k > a: l += g.lane_pts[k].distance_to(g.lane_pts[k - 1])
			seen[_k(g.lane_pts[k])] = true
			if k > a and g.lane_pts[k].distance_to(g.lane_pts[k - 1]) > G * 0.6:
				for q in 4: seen[_k(g.lane_pts[k - 1].lerp(g.lane_pts[k], (q + 1) / 5.0))] = true
		len_[i] = l
		for c in seen: grid.get_or_add(c, PackedInt32Array()).append(i)
		road.add_point(i, g.lane_pts[(a + b) / 2], maxf(0.3, 16.0 / maxf(speed(i), 5.0))); into.get_or_add(end_node(i), PackedInt32Array()).append(i)
	for i in lanes:
		for k in range(g.next_off[i], g.next_off[i + 1]): road.connect_points(i, g.nexts[k * 3], false)
	for i in lanes:            # changing lanes on the same road
		if g.lane_info[i * 8 + 2] > 1 and i + 1 < lanes and g.lane_info[i * 8] == g.lane_info[i * 8 + 8] and g.lane_info[i * 8 + 3] == g.lane_info[i * 8 + 11]: road.connect_points(i, i + 1)
	for i in g.walk.size(): foot.add_point(i, g.walk[i]); wgrid.get_or_add(_k(g.walk[i]), PackedInt32Array()).append(i)
	var wide := g.walk_w.size() == g.walk_e.size() / 2
	for e in g.walk_e.size() / 4:
		var a := int(g.walk_e[e * 4]); var b := int(g.walk_e[e * 4 + 1]); var w := Vector2(g.walk_w[e * 2], g.walk_w[e * 2 + 1]) if wide else Vector2(0.9, 0.9); foot.connect_points(a, b)
		wadj.get_or_add(a, []).append([b, g.walk_e[e * 4 + 2] > 0.5, int(g.walk_e[e * 4 + 3]), w]); wadj.get_or_add(b, []).append([a, g.walk_e[e * 4 + 2] > 0.5, int(g.walk_e[e * 4 + 3]), Vector2(w.y, w.x)])
static func _k(p: Vector3) -> Vector2i: return Vector2i(floori(p.x / G), floori(p.z / G))
func speed(l: int) -> float: return g.lane_info[l * 8 + 7] * 0.1
func end_node(l: int) -> int: return g.lane_info[l * 8 + 3]
func street(l: int) -> String: var i := g.lane_info[l * 8 + 6]; return g.names[i] if i >= 0 and i < g.names.size() else ""
func lane_path(l: int) -> PackedVector3Array: return g.lane_pts.slice(g.lane_off[l], g.lane_off[l + 1])
func turn_path(t: int) -> PackedVector3Array: return g.turn_pts.slice(g.turn_off[t], g.turn_off[t + 1])
func exits(l: int) -> Array:
	var r := []
	for k in range(g.next_off[l], g.next_off[l + 1]): r.append([g.nexts[k * 3], g.nexts[k * 3 + 1], g.nexts[k * 3 + 2]])
	return r
static func cumulate(p: PackedVector3Array) -> PackedFloat32Array:
	var c := PackedFloat32Array(); c.resize(p.size()); var s := 0.0
	for i in range(1, p.size()): s += p[i].distance_to(p[i - 1]); c[i] = s
	return c
## Nearest lane: [lane, distance along, offset, point, direction]; heading (optional) prefers lanes going that way
func nearest_lane(p: Vector3, heading := Vector3.ZERO, rad := 1) -> Array:
	var best := []; var bd := 1e9; var c := _k(p); var seen := {}
	for x in range(c.x - rad, c.x + rad + 1):
		for z in range(c.y - rad, c.y + rad + 1):
			for l: int in grid.get(Vector2i(x, z), PackedInt32Array()):
				if seen.has(l): continue
				seen[l] = true; var s := 0.0
				for k in range(g.lane_off[l], g.lane_off[l + 1] - 1):
					var a := g.lane_pts[k]; var b := g.lane_pts[k + 1]; var d := b - a; var n := d.length(); var t := clampf((p - a).dot(d) / maxf(n * n, 0.01), 0, 1); var q := a + d * t; var e := q.distance_squared_to(p)
					if heading != Vector3.ZERO: e += (1.0 - d.normalized().dot(heading)) * 30.0
					if e < bd: bd = e; best = [l, s + n * t, q.distance_to(p), q, d / maxf(n, 0.01)]
					s += n
	return best
func near_walk(p: Vector3, rad := 1) -> int:
	var b := -1; var bd := 1e9; var c := _k(p)
	for x in range(c.x - rad, c.x + rad + 1):
		for z in range(c.y - rad, c.y + rad + 1):
			for i: int in wgrid.get(Vector2i(x, z), PackedInt32Array()): var d := g.walk[i].distance_squared_to(p); if d < bd: bd = d; b = i
	return b
func walks_in(p: Vector3, r0: float, r1: float) -> PackedInt32Array:
	var o := PackedInt32Array(); var k := ceili(r1 / G); var c := _k(p)
	for x in range(c.x - k, c.x + k + 1):
		for z in range(c.y - k, c.y + k + 1):
			for i: int in wgrid.get(Vector2i(x, z), PackedInt32Array()): var d := g.walk[i].distance_to(p); if d >= r0 and d <= r1: o.append(i)
	return o
func lanes_in(p: Vector3, r: float) -> PackedInt32Array:
	var o := {}; var k := ceili(r / G); var c := _k(p)
	for x in range(c.x - k, c.x + k + 1):
		for z in range(c.y - k, c.y + k + 1):
			for i: int in grid.get(Vector2i(x, z), PackedInt32Array()): o[i] = true
	return PackedInt32Array(o.keys())
## Driving route as points; empty when there is none
func route(a: Vector3, b: Vector3, heading := Vector3.ZERO) -> PackedVector3Array:
	var r := PackedVector3Array(); var s := nearest_lane(a, heading, 2); var e := nearest_lane(b, Vector3.ZERO, 3)
	if s.is_empty() or e.is_empty(): return r
	var ids := road.get_id_path(s[0], e[0])
	if ids.is_empty(): return r
	var join := 0.0
	for i in ids.size():
		var l := ids[i]; var p := lane_path(l); var c := cumulate(p); var from: float = s[1] if i == 0 else join; var to: float = e[1] if i == ids.size() - 1 else 1e9; join = 0.0; var ex := []
		if ids.size() == 1 and to < from: to = 1e9
		if i + 1 < ids.size():
			for x in exits(l): if x[0] == ids[i + 1]: ex = x; break
			if ex.is_empty(): to = from + 5.0; join = minf(from + 20.0, c[c.size() - 1] * 0.95)          # over to the lane beside it, a little further on (not back to where that lane begins)
		for k in p.size(): if c[k] >= from and c[k] <= to: r.append(p[k])
		if ex.size(): r.append_array(turn_path(ex[2]))
	r.append(e[3]); return r
func walk_route(a: Vector3, b: Vector3) -> PackedVector3Array: var i := near_walk(a, 2); var j := near_walk(b, 2); return foot.get_point_path(i, j) if i >= 0 and j >= 0 else PackedVector3Array()
## Named places. extra(key) = position of a special spot such as "spawn" or "door"
var pois := []
func _pois() -> void:
	for q in g.places.poi: var d: Dictionary = q.duplicate(); d.pos = Vector3(float(q.x), float(q.get("y", 0.0)), float(q.z)); d.yaw = float(q.get("yaw", 0.0)); d.district = district(d.pos); pois.append(d)
func all_() -> Array:
	if pois.is_empty(): _pois()
	return pois
func all(kind: String) -> Array:
	if pois.is_empty(): _pois()
	return pois.filter(func(q): return q.kind == kind)
func named(n: String) -> Dictionary:
	if pois.is_empty(): _pois()
	for q in pois: if q.name == n: return q
	return {}
static func spot(q: Dictionary, key: String) -> Vector3: var v = q.get(key); return Vector3(float(v[0]), float(v[1]), float(v[2])) if v is Array and v.size() > 2 else q.pos
func poi(kind: String, near: Vector3) -> Dictionary:
	var best := {}; var bd := 1e9
	for q in all(kind): var d: float = q.pos.distance_to(near); if d < bd: bd = d; best = q
	if best.is_empty(): return {pos = near, yaw = 0.0, name = ""}
	var r := best.duplicate(); r.pos = spot(best, "spawn") if best.has("spawn") else best.pos + Vector3(sin(best.yaw), 0, cos(best.yaw)) * 2.6; return r
## 0 green, 1 amber, 2 red for a signal node and road axis (0 = north-south); same formula as the lamps' shader
static func light(clock: float, offset: float, axis: int) -> int: var t := fmod(clock + offset + axis * 20.0, 40.0); return 0 if t < 16.0 else (1 if t < 19.0 else 2)
static func light_t(clock: float, offset: float, axis: int) -> float: return fmod(clock + offset + axis * 20.0, 40.0)
## Same borders as the city plan in tools/world/layout.py; "" is open country
static func district(p: Vector3) -> String:
	if p.x > 1150.0 or p.z < -640.0 or p.x < -1120.0: return _beyond(p)
	if p.x < -640.0 and p.z > -120.0: return "port"
	if p.x < -540.0 and p.z <= -120.0: return "industrial"
	if p.z > 560.0: return "beach"
	if p.x > 600.0: return "suburb"
	if p.x > -345.0 and p.x < 345.0 and p.z > -335.0 and p.z < 215.0: return "downtown"
	if p.x < -250.0 and p.z > 40.0: return "oldquay"
	return "northside" if p.z < -335.0 else "midtown"
## The towns out in the county
static func _beyond(p: Vector3) -> String:
	if p.z < -2609.0 and p.x > 98.0 and p.x < 823.0:                      # Aldermoor: rings round the minster
		var d := Vector2(p.x - 480.0, p.z + 2960.0); if Vector2(d.x / 98.0, d.y / 74.0).length_squared() < 1.0: return "close"
		var r := d.length(); return "oldcity" if r < 318.0 else ("villas" if r < 380.0 else "")
	if p.x > 2805.0 and p.x < 3770.0 and p.z > -2436.0 and p.z < -1684.0: return "casino" if absf(p.x - 3290.0 - (p.z + 2048.0) * 0.0766) < 120.0 else ("wells" if p.x < 3150.0 and p.z > -2290.0 else "ranch")
	if p.x > 2719.0 and p.x < 3071.0 and p.z > 292.0 and p.z < 572.0: return "mainst" if p.z > 498.0 else "village"
	return "strip" if p.x > 2056.0 and p.x < 2544.0 and p.z > -480.0 and p.z < -322.0 else ""
const AREA := {"port": "Marl Docks", "industrial": "Foundry Reach", "beach": "The Strand", "suburb": "Fairlie Heights", "downtown": "Crownpoint", "oldquay": "Old Quay", "northside": "Northside", "midtown": "Midtown", "": "Maren County",
	"close": "Minster Close", "oldcity": "Aldermoor", "villas": "Aldermoor Gates", "casino": "Ember Boulevard", "wells": "Cinder Wells", "ranch": "Dry Creek Heights", "mainst": "Merrin Quay", "village": "Merrin Cove", "strip": "Nine Mile"}
## 1 in the middle of the dry basin, 0 where the land is green; the shaders use the same edge
static func desert(p: Vector3) -> float: return (1.0 - smoothstep(1050.0, 1560.0, Vector2(p.x - 3310.0, p.z + 2060.0).length())) * smoothstep(2180.0, 2680.0, p.x)
## Names of the open country: middle, reach east-west and north-south; the first that holds a place gives it its name
const LAND := [["Harrow Cross", 2330, -2740, 330, 250], ["Kestrel Field", 840, -2360, 380, 130], ["Fell Mountains", 3300, -3520, 900, 640], ["Cinder Basin", 3330, -2050, 900, 760], ["North Strand", 1500, -4300, 1700, 330], ["The Headland", 3700, 60, 480, 760], ["Tolland Shore", 2100, 480, 1000, 460], ["High Moor", 2150, -1250, 760, 760], ["Beacon Hills", 300, -1650, 1500, 760], ["Calder Point", 1390, 930, 260, 260], ["The Vale", 900, -3200, 2100, 860]]
static func area(p: Vector3) -> String:
	var d := district(p); if d != "": return AREA[d]
	for q: Array in LAND: if Vector2((p.x - q[1]) / q[3], (p.z - q[2]) / q[4]).length_squared() < 1.0: return q[0]
	return AREA[""]
