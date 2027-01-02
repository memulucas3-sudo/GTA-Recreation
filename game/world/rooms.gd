class_name Rooms extends Node3D
## The shops, bars, flats and halls somebody can walk into. Near the camera the painted front folds away and a real one stands there with the furnished room
## behind it: doors that swing, somebody at the counter, customers who come and go, windows that break, tills that can be robbed.
const KIND := ["cafe", "diner", "bar", "grocer", "clothes", "pharmacy", "clinic", "books", "records", "guns", "pawn", "bank", "office", "laundry", "arcade", "gym", "hardware", "florist", "flat", "lobby"]
const STYLE := RoomKind.STYLE
const WAY := RoomKind.WAY      # the way in, measured in a room 5 m wide: from, to, height, depth of the reveal
const GUESTS := {"cafe": 3, "diner": 4, "bar": 5, "grocer": 2, "clothes": 2, "pharmacy": 1, "clinic": 2, "books": 2, "records": 2, "guns": 1, "pawn": 1, "bank": 2, "office": 1, "laundry": 2, "arcade": 3, "gym": 3, "hardware": 1, "florist": 1, "flat": 0, "lobby": 1}
const ACTS := {"bar": ["drink", "idle_b", "drink"], "cafe": ["drink", "phone", "text"], "books": ["text", "idle_b"], "records": ["text", "idle_f"], "gym": ["stretch", "stretch"], "arcade": ["text"], "clothes": ["idle_f", "text", "phone"]}
const TILL := {"cafe": [70, 190], "diner": [90, 230], "bar": [110, 320], "grocer": [90, 260], "clothes": [80, 300], "pharmacy": [110, 280], "clinic": [30, 90], "books": [40, 120], "records": [40, 140], "guns": [250, 700], "pawn": [160, 520], "bank": [700, 1900], "office": [20, 80], "laundry": [40, 110], "arcade": [60, 180], "gym": [50, 160], "hardware": [80, 240], "florist": [40, 130], "lobby": [0, 0], "flat": [0, 0]}
const DESK := {"cafe": ["Order something", "food"], "diner": ["Order something", "food"], "bar": ["Order a drink", "food"], "grocer": ["Buy something", "food"], "clothes": ["Browse clothes", "shirt"], "pharmacy": ["Ask at the counter", "pill"], "clinic": ["Ask at the desk", "medic"], "books": ["Browse the books", "chart"], "records": ["Go through the records", "radio"], "guns": ["Look at the weapons", "gun"], "pawn": ["Buy and sell", "tag"], "bank": ["Speak to the teller", "bank"], "office": ["Speak to reception", "case"], "laundry": ["Wash your clothes", "shirt"], "arcade": ["Play a round", "disc"], "gym": ["Train", "fist"], "hardware": ["Look at the tools", "wrench"], "florist": ["Buy flowers", "gift"], "flat": ["Look around", "house"], "lobby": ["Ask the porter", "talk"]}
class Room:
	var i := -1; var xf := Transform3D(); var inv := Transform3D(); var k := 1.0; var w := 5.0; var style := 0; var kind := ""; var sig := -1; var cell := Vector2i.ZERO; var first := 0; var quads := 0; var hole := 0; var poi := {}
	var K: RoomKind; var F: RoomKind; var node: Node3D; var lv := 0; var d := 0.0; var parts: Array[Node3D] = []; var leaf: Node3D; var panes: Array[MeshInstance3D] = []; var broken := false; var open := 0.0; var turn := 1.0; var box := []; var h := 3.36
	var next := {}; var keeper: Ped; var folk: Array[Ped] = []; var used := {}; var stay := {}; var wants := 0; var staffed := false; var mood := 0; var fright := 0.0; var calm := 0.0
	var shut := false; var bare := false; var glass := 0; var tape: Node3D            # closed after a killing; taped and dark; 0 whole windows 1 gaping 2 boards
	func at(p: Vector3) -> Vector3: var l := inv * p; return Vector3(l.x / k, -l.z, l.y)            # room coordinates: to the right (out of 5), into the room, up
	func spot(x: float, y: float, z := 0.0) -> Vector3: return xf * Vector3(x * k, z, -y)
	func yaw(deg: float) -> float: return wrapf(xf.basis.get_euler().y + deg_to_rad(deg), -PI, PI)
	func mid() -> float: var q: Array = Rooms.WAY[style]; return (float(q[0]) + float(q[1])) * 0.5
	func door() -> Vector3: return spot(mid(), 0.15)
	func step() -> Vector3: return spot(mid(), -1.15)
	func has(p: Vector3, grow := 0.0) -> bool: var l := at(p); return l.y > 0.30 - grow and l.y < 7.8 + grow and l.x > 0.12 - grow and l.x < 4.88 + grow and l.z > -0.7 and l.z < h
	func zone(p: Vector3) -> bool: var l := at(p); return l.y > -1.38 and l.y < 7.9 and l.x > 0.0 and l.x < 5.0 and l.z > -0.9 and l.z < h            # with the strip in front of the door
	func title() -> String: return poi.get("name", Rooms.NAMES[sig] if sig >= 0 and sig < Rooms.NAMES.size() else "")
const NAMES := ["The Gull & Anchor", "Ropewalk Records", "Maren Deli", "Copperline Coffee", "Tidewell Pharmacy", "Brandt Motors", "Osei's Kitchen", "Night Heron", "Fathom Gym", "Lantern Laundry", "Sable & Finch", "Hook Line Bait", "Pilot Pawn", "Ledger Bank", "Cormorant Cinema", "Orrery Books", "Quill Print Co.", "Saffron House", "Blue Door Hostel", "Strand Arcade", "Kettle & Crumb", "Volt Electronics", "Juniper Florist", "Harbour Hardware", "Mariner's Rest", "Halyard Insurance", "Northlight Clinic", "Redline Tyres", "Kiln Street Boxing", "Moth & Flame", "Perch Burger", "Slab Pizza", "Noodle Pier", "Cinder BBQ", "Drift Surf Shop", "Salt Scoop", "Paper Lantern", "Key & Lock", "Gannet News", "Dockside Loans", "Beacon Stop 24h", "Bulwark Supply", "Quick Coat", "Thread Theory", "Calloway Tow & Salvage", "Port Maren Police", "St. Aldwyn Hospital", "Pell Maritime", "The Drover's Rest", "Harrow Stores", "Nine Mile Diner", "Roadhouse 9", "Nine Mile Motel", "The Lobster Pot", "Merrin Fish Bar", "Cove Chandlery", "Vale Farm Supply", "County Police", "Long Haul Truck Stop", "Kestrel Field"]
signal entered(R: Room)
var rows: Array = []; var grid := {}; var hole_at := PackedInt32Array(); var live := {}; var here: Room; var reach := 32.0; var close := 12.5; var most := 14; var people := 8; var enabled := true
var res_ := {}; var nets := {}; var squares := {}; var asked := {}; var past := Past.new(); var robbed := {}; var todo: Array = []; var _t := 0.0; var _ft := 1.0; var _vt := 9.0; var _due := 0.0
func _ready() -> void:
	rows = Game.nav.g.places.get("shops", []); var off := {}
	for i in rows.size():
		var s: Array = rows[i]; var c := Vector2i(int(s[8]), int(s[9])); hole_at.append(int(off.get(c, 0))); off[c] = int(off.get(c, 0)) + int(s[11]) * 32
		grid.get_or_add(Vector2i(floori(float(s[0]) / 24.0), floori(float(s[2]) / 24.0)), []).append(i)
## Is there a room behind the door of this place? Then its counter is inside
func serves(q: Dictionary) -> bool:
	for s: Array in rows: if s[12] == q.name and Vector2(float(s[0]) - float(q.x), float(s[2]) - float(q.z)).length() < 40.0: return true
	return false
func res(n: String) -> RoomKind:
	if not res_.has(n): res_[n] = ResourceLoader.load_threaded_get(_file(n)) if asked.has(n) else load(_file(n))
	return res_[n]
static func _file(n: String) -> String: return "res://art/rooms/%s.res" % n
## A shop is coming nearer: its furniture is read by a helper thread before somebody needs it
func ask(n: String) -> void:
	if not res_.has(n) and not asked.has(n) and ResourceLoader.load_threaded_request(_file(n)) == OK: asked[n] = true
func level(q: int) -> void: reach = [21.0, 26.0, 32.0, 40.0][q]; close = [8.5, 11.0, 13.0, 16.0][q]; most = [7, 10, 15, 20][q]; people = [4, 6, 9, 12][q]
## The room this point lies in (only those that are standing right now), or null
func at(p: Vector3, grow := 0.0) -> Room:
	for R: Room in live.values(): if R.has(p, grow): return R
	return null
# ------------------------------------------------------------------ which rooms stand
func _process(dt: float) -> void:
	if not enabled or rows.is_empty() or Game.player == null: return
	_t -= dt; _ft -= dt; _vt -= dt
	if _t <= 0.0: _t = 0.15; _scan()
	_step(); var P: Player = Game.player; var h := at(P.global_position) if P.on_foot() else null
	if h != here:
		here = h
		if h: _enter(h)
	_doors(dt); _light(); _tone(dt)
	if _ft <= 0.0 and Meter.turn(_ft): _ft = 0.3; var t0 := Time.get_ticks_usec(); _folk(); Meter.lap("people in shops", t0)
	if _vt <= 0.0: _vt = randf_range(5.0, 11.0); _visit()
	if here: _stickup(dt, here)
func _scan() -> void:
	var cam := get_viewport().get_camera_3d(); if cam == null: return
	var c := cam.global_position; var L := []; var R1 := reach / clampf(Game.zoom(), 0.4, 1.0); var g := Vector2i(floori(c.x / 24.0), floori(c.z / 24.0)); var n := int(ceil((R1 + 8.0) / 24.0))
	for x in range(-n, n + 1):
		for z in range(-n, n + 1):
			for i: int in grid.get(g + Vector2i(x, z), []):
				var s: Array = rows[i]; var y: float = s[3]; var f := Vector3(sin(y), 0, cos(y)); var r := Vector3(cos(y), 0, -sin(y)); var v := c - (Vector3(s[0], s[1] + 1.6, s[2]) + r * float(s[4]) * 0.5); var l := v.length(); var q := v.dot(f)
				if l < R1 + 24.0: ask(KIND[int(s[6])] + "_" + STYLE[int(s[5])]); ask("front_" + STYLE[int(s[5])])
				if l > R1 + (5.0 if live.has(i) else 0.0) or not Game.world.cells.has(Vector2i(int(s[8]), int(s[9]))): continue
				if q < 0.0:                                # behind the front: only somebody in this very room sees it
					if q < -8.3 or absf(v.dot(r)) > float(s[4]) * 0.5 + 0.3 or absf(v.y) > 4.0: continue
					l = 0.0
				if here and here.i == i: l = 0.0
				L.append([l, i])
	L.sort(); if L.size() > most: L.resize(most)
	var keep := {}; todo.clear()
	for q: Array in L: keep[q[1]] = q[0]
	for R: Room in live.values():
		if not keep.has(R.i): _drop(R)
		elif here != R and past.of.has(R.i) and (R.shut != past.shut(R.i) or R.bare != past.bare(R.i) or R.glass != past.glass(R.i)) and (R.d > 20.0 or not Game.crowd._seen(R.door())): _drop(R)          # time has passed: next look it stands there changed
	for q: Array in L:
		if live.has(q[1]): live[q[1]].d = q[0]
		var lv: int = live[q[1]].lv if live.has(q[1]) else 0; var want := 2 if q[0] < close + (2.5 if lv == 2 else 0.0) else 1
		if lv != want: todo.append([q[1], want, q[0]])
## One change a frame, nearest first
func _step() -> void:
	if todo.is_empty(): _due = 0.0; return
	_due -= get_process_delta_time(); if not Meter.turn(_due): return
	_due = 0.0
	var q: Array = todo.pop_front(); var R: Room = live.get(q[0]); var t0 := Time.get_ticks_usec()
	if R == null: R = _make(q[0]); Meter.lap("shop opened", t0); t0 = Time.get_ticks_usec()
	R.d = q[2]; _dress(R, q[1]); Meter.lap("shop furnished", t0)
func _make(i: int) -> Room:
	var s: Array = rows[i]; var R := Room.new(); R.i = i; R.xf = Transform3D(Basis(Vector3.UP, float(s[3])), Vector3(s[0], s[1], s[2])); R.inv = R.xf.affine_inverse(); R.w = s[4]; R.k = R.w / 5.0; R.style = int(s[5]); R.kind = KIND[int(s[6])]; R.sig = int(s[7]); R.cell = Vector2i(int(s[8]), int(s[9])); R.first = int(s[10]); R.quads = int(s[11]); R.hole = hole_at[i]
	R.K = res(R.kind + "_" + STYLE[R.style]); R.F = res("front_" + STYLE[R.style]); R.h = R.K.meta.h; live[i] = R
	if s[12] != "":
		for q: Dictionary in Game.nav.all_(): if q.name == s[12] and Vector2(float(s[0]) - float(q.x), float(s[2]) - float(q.z)).length() < 40.0: R.poi = q
	past.settle(i); R.shut = past.shut(i); R.bare = past.bare(i); R.glass = past.glass(i); R.broken = R.glass > 0; R.node = Node3D.new(); R.node.transform = R.xf; R.node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(R.node); _paint(R, false)
	var m := R.spot(2.5, 4.05); var f := R.xf.basis.z; var l: Array = R.K.meta.light; R.box = [Vector2(m.x, m.z), Vector2(f.x, f.z), 3.95, 2.4 * R.k, m.y - 0.3, m.y + R.h, Vector3(l[0], l[1], l[2]), 0.0, i]
	var hr: float = Game.sky.hour; var tod := 1.0 if hr > 7.5 and hr < 22.0 else (1.0 if R.kind in ["bar", "arcade", "diner"] and (hr > 20.0 or hr < 3.0) else 0.25); var n: int = GUESTS[R.kind]; R.wants = int(round(randf_range(0.45, 1.0) * n * tod * (0.6 if R.kind == "bar" and hr < 17.0 and hr > 5.0 else 1.0)))
	if R.shut: R.wants = 0
	if R.bare: R.box[6] = (R.box[6] as Vector3) * 0.16
	return R
## Level 1 = from across the street, 2 = near enough to walk in
func _dress(R: Room, lv: int) -> void:
	for n in R.parts: n.queue_free()
	R.parts.clear(); R.panes.clear(); R.leaf = null; R.tape = null; var q: float = R.w / float(R.F.meta.w); var full := lv == 2
	var rm := _mesh(R, R.K.mesh if full else R.K.low, R.k); if full: _mesh(R, R.K.glass, R.k)
	if R.bare: rm.material_override = Past.dark()
	if R.shut or R.glass == 2: _traces(R, full)
	_mesh(R, R.F.mesh if full else R.F.low, q, full); var g := _mesh(R, R.F.glass if full else R.F.glass_low, q); if g: R.panes.append(g); g.visible = not R.broken
	if full:
		var hi: Array = R.F.meta.hinge; R.leaf = Node3D.new(); R.leaf.position = Vector3(float(hi[0]) * q, 0, -float(hi[1])); R.node.add_child(R.leaf); R.parts.append(R.leaf)
		for m: ArrayMesh in [R.F.door, R.F.door_glass]: if m: var mi := MeshInstance3D.new(); mi.mesh = m; mi.scale = Vector3(q, 1, 1); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; R.leaf.add_child(mi)
		if R.kind == "guns" and Game.arms: _wall(R)
		if R.lv != 2: _counter(R)
	elif R.lv == 2: _uncounter(R)
	R.lv = lv
## What a crime leaves behind: tape across the door, boards over the windows, markers and stains on the floor
func _traces(R: Room, full: bool) -> void:
	if R.glass == 2: _mesh(R, Past.boards(R.F.meta.win if R.F.meta.win.size() else [R.F.meta.door], R.w / float(R.F.meta.w), R.i), 1.0, true)
	if not R.bare: return
	var q: Dictionary = past.of[R.i]; var W: Array = WAY[R.style]
	R.tape = _mesh(R, Past.tape(float(W[0]) * R.k, float(W[1]) * R.k, q.get("torn", false)), 1.0, true)
	if not full: return
	var L := []; var n := 0
	for a: Array in q.get("spots", []):
		var p := Vector3(a[0], a[1], a[2]); var l := R.inv * p; if not R.has(p, 0.2): continue
		if Game.fx and Game.fx.gore_k > 0.0 and not _stained(a): Game.fx.decal(p, Vector3.UP, float(a[3]) * 1.02, Fx.blot(p), Color(1.9, 12.0, 12.0, 0.92), Fx.spin(p), 0.0, 0.85); a[4] = Game.fx.laid
		for k in 2: if L.size() < 4: var t := R.i * 1.7 + n * 2.1 + k * 2.6; var g := l + Vector3(sin(t), 0, cos(t)) * (0.62 + 0.2 * k); g.x = clampf(g.x, 0.35 * R.k, 4.65 * R.k); g.z = clampf(g.z, -7.4, -0.6); g.y = 0.004; L.append([g, atan2(R.w * 0.5 - g.x, -0.4 - g.z)])
		n += 1
	if L.size(): var m := _mesh(R, Past.markers(L), 1.0); m.material_override = null
## Somebody walks through the tape: it snaps and hangs from the frame on both sides
func _rip(R: Room) -> void:
	past.of[R.i].torn = true; R.tape.queue_free(); R.parts.erase(R.tape); var W: Array = WAY[R.style]; R.tape = _mesh(R, Past.tape(float(W[0]) * R.k, float(W[1]) * R.k, true), 1.0, true)
	if Game.audio: Game.audio.at("flutter", R.spot(R.mid(), 0.0, 1.1), 6.0, 1.7); Game.audio.at("clothes" if Game.audio.lib.has("clothes") else "whoosh", R.spot(R.mid(), 0.0, 1.1), -6.0, 1.5)
	Game.law.crime("vandal", R.door())
func _stained(a: Array) -> bool: return a.size() > 4 and int(a[4]) > 0 and Game.fx.laid - int(a[4]) < Game.fx.ND - 20 and Game.fx.laid >= int(a[4])
## What the gun shop sells hangs on the wall behind the counter: name, middle across the room, height
const WALL := [["launcher", 2.15, 2.20], ["marksman", 3.60, 2.20], ["rifle", 1.98, 1.86], ["shotgun", 3.05, 1.86], ["smg", 3.98, 1.86], ["revolver", 1.70, 1.52], ["smg", 2.30, 1.52], ["pistol", 2.92, 1.52], ["pistol", 3.28, 1.52], ["rifle", 4.0, 1.52]]
func _wall(R: Room) -> void:
	for q: Array in WALL:
		var K: PropKind = Game.arms.mesh_of(q[0]); var m: MeshInstance3D = Game.arms.raw(q[0], 1); var bb := K.lods[0].get_aabb(); var c := bb.get_center()
		m.transform = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(float(q[1]) * R.k - c.z, float(q[2]) - c.y, -7.76 + bb.size.x * 0.5 + c.x)); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; R.node.add_child(m); R.parts.append(m)
func _mesh(R: Room, m: ArrayMesh, sx: float, shade := false) -> MeshInstance3D:
	if m == null: return null
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.scale = Vector3(sx, 1, 1); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; R.node.add_child(mi); R.parts.append(mi); return mi
func _drop(R: Room) -> void:
	for p in R.folk.duplicate():
		if not is_instance_valid(p) or p.room != R.i or not Game.crowd.peds.has(p): continue
		if p.state == Ped.DEAD or p == R.keeper or R.has(p.global_position, 0.4): Game.crowd.remove(p); continue
		p.room = -1; p.snug = false
		if p.state == Ped.GOTO: var i: int = Game.nav.near_walk(p.global_position); if i >= 0: p.on_done = Callable(); p.act = ""; p.start_walk(i)
	if R.lv == 2: _uncounter(R)
	_paint(R, true); R.node.queue_free(); live.erase(R.i)
	if here == R: here = null
func clear() -> void: for R: Room in live.values(): _drop(R)
## Folds the painted front away or brings it back
func _paint(R: Room, on: bool) -> void:
	var W: CityWorld = Game.world; var c: int = W.index.get(R.cell, -1); if c < 0: return
	var b := W.far.holes[c].slice(R.hole, R.hole + R.quads * 32)
	if not on: for q in R.quads: var a := b.slice(q * 32, q * 32 + 8); for j in range(1, 4): for z in 8: b[q * 32 + j * 8 + z] = a[z]
	W.far.base[c].surface_update_vertex_region(0, R.first * 8, b)
func _light() -> void:
	var b := here
	if b == null: var bd := 13.0; for R: Room in live.values(): if R.d < bd: bd = R.d; b = R
	if Game.fx: if b: b.box[7] = b.d; Game.fx.shop_room = b.box
	if Game.fx and b == null: Game.fx.shop_room = []
# ------------------------------------------------------------------ doors
func _doors(dt: float) -> void:
	var who := []; var P: Player = Game.player; if P.on_foot(): who.append(P.global_position)
	for p: Ped in Game.crowd.peds: if p.dist < 24.0 and p.state not in [Ped.DEAD, Ped.RIDE, Ped.SIT]: who.append(p.global_position)
	for R: Room in live.values():
		if R.leaf == null: continue
		var side := 0.0; var m := R.mid(); var d := R.door()
		for p: Vector3 in who:
			if absf(p.x - d.x) + absf(p.z - d.z) > 3.0: continue
			var l := R.at(p); if absf(l.x - m) * R.k < 0.85 and l.y > -1.30 and l.y < float(WAY[R.style][3]) + 1.15 and absf(l.z) < 1.3: side = 1.0 if l.y < float(WAY[R.style][3]) * 0.6 else -1.0; break
		if side != 0.0 and R.open <= 0.01: R.turn = side; if Game.audio: Game.audio.at("shopdoor", d); if R.kind not in ["flat", "lobby", "office", "gym", "bank", "arcade"]: Game.audio.at("shopbell", d)
		if R.tape and P.on_foot() and not past.of.get(R.i, {}).get("torn", true): var u := R.at(P.global_position); if absf(u.x - m) * R.k < 0.75 and u.y > -0.42 and u.y < 1.2 and absf(u.z) < 1.0: _rip(R)
		var was := R.open; R.open = move_toward(R.open, 1.0 if side != 0.0 else 0.0, dt * (3.4 if side != 0.0 else 1.5))
		if R.open != was: R.leaf.rotation.y = R.turn * 1.5 * smoothstep(0.0, 1.0, R.open)
		var c := R.at(Game.cam_pos()); R.leaf.visible = not (here == R and c.y > -0.3 and c.y < 1.15 and absf(c.x - m) * R.k < 1.05)          # the lens stands where the door swings: it looks past it into the room
# ------------------------------------------------------------------ finding a way between the furniture
func net(n: String) -> AStarGrid2D:
	if nets.has(n): return nets[n]
	if squares.is_empty() and FileAccess.file_exists("res://art/rooms/nets.bin"): squares = bytes_to_var(FileAccess.get_file_as_bytes("res://art/rooms/nets.bin"))
	var g := AStarGrid2D.new(); g.region = Rect2i(0, -7, 25, 46); g.cell_size = Vector2(0.2, 0.2); g.offset = Vector2(0.1, 0.1); g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; g.update()
	var q: PackedByteArray = squares[n] if squares.has(n) else RoomKind.squares(res(n).meta)
	for y in 46:
		var x := q.find(1, y * 25); var e := y * 25 + 25                                    # whole runs at a time
		while x >= 0 and x < e:
			var to := q.find(0, x); if to < 0 or to > e: to = e
			g.fill_solid_region(Rect2i(x - y * 25, y - 7, to - x, 1)); x = q.find(1, to) if to < e else -1
	nets[n] = g; return g
static func _free(g: AStarGrid2D, p: Vector2) -> Vector2i:
	var c := Vector2i(clampi(floori(p.x / 0.2), 0, 24), clampi(floori(p.y / 0.2), -7, 38)); var b := c; var bd := 1e9
	if not g.is_point_solid(c): return c
	for x in range(maxi(c.x - 5, 0), mini(c.x + 6, 25)):
		for y in range(maxi(c.y - 5, -7), mini(c.y + 6, 39)): var q := Vector2i(x, y); if not g.is_point_solid(q): var d := (g.get_point_position(q) - p).length(); if d < bd: bd = d; b = q
	return b
static func _open(g: AStarGrid2D, a: Vector2, b: Vector2) -> bool:
	var n := int(ceil(a.distance_to(b) / 0.09))
	for i in n + 1: var p := a.lerp(b, float(i) / maxi(n, 1)); if g.is_point_solid(Vector2i(clampi(floori(p.x / 0.2), 0, 24), clampi(floori(p.y / 0.2), -7, 38))): return false
	return true
## From a to b inside one room, round tables and shelves
func way(R: Room, a: Vector3, b: Vector3) -> PackedVector3Array:
	var g := net(R.K.meta.name); var u := R.at(a); var v := R.at(b); var P := g.get_point_path(_free(g, Vector2(u.x, u.y)), _free(g, Vector2(v.x, v.y)), true); var out := PackedVector3Array(); if P.is_empty(): out.append(b); return out
	var i := 0
	while i < P.size() - 1:
		var j := P.size() - 1
		while j > i + 1 and not _open(g, P[i], P[j]): j -= 1
		out.append(R.spot(P[j].x, P[j].y)); i = j
	if out.is_empty() or Vector2(v.x, v.y).distance_to(P[-1]) < 0.45: out.append(b)
	return out
## A door of the neighbourhood that somebody can step out of, best one ahead of the camera: [behind the door, the pavement in front, which way he looks]
func exit_near(c: Vector3, r0: float, r1: float, look: Vector3) -> Array:
	var best := []; var bs := 1e9
	for t in 9:
		var a := randf() * TAU; var d := lerpf(r0, r1, randf()); var L: Array = grid.get(Vector2i(floori((c.x + sin(a) * d) / 24.0), floori((c.z + cos(a) * d) / 24.0)), []); if L.is_empty(): continue
		var i: int = L[randi() % L.size()]; if past.of.has(i) and (past.shut(i) or past.bare(i)): continue
		var s: Array = rows[i]; var b := Basis(Vector3.UP, float(s[3])); var w: Array = WAY[int(s[5])]; var x := (float(w[0]) + float(w[1])) * 0.1 * float(s[4]); var o := Vector3(s[0], s[1], s[2]); var q := o + b * Vector3(x, 0, 1.3); var l := q.distance_to(c)
		if l < r0 or l > r1 or KIND[int(s[6])] == "flat": continue
		var sc := l * (1.0 if look.dot((q - c) / l) > 0.25 else 1.9) + randf() * 14.0
		if sc < bs: bs = sc; best = [o + b * Vector3(x, 0.02, -0.95), q, float(s[3])]
	return best
## From anywhere to anywhere, through as many shop doors as it takes
func route(a: Vector3, b: Vector3) -> PackedVector3Array:
	var A: Room = null; var B: Room = null
	for R: Room in live.values():
		if A == null and R.zone(a): A = R
		if B == null and R.zone(b): B = R
	if A and A == B: return way(A, a, b)
	var out := PackedVector3Array(); var s := a; var e := b
	if A: out.append_array(way(A, a, A.step())); s = A.step()
	if B: e = B.step()
	if s.distance_to(e) > 1.5: if Game.ray(s + Vector3(0, 0.8, 0), e + Vector3(0, 0.8, 0), 1 | 2).size(): out.append_array(Game.nav.walk_route(s, e))
	out.append(e); if B: out.append_array(way(B, e, b))
	return out
# ------------------------------------------------------------------ who is in there
func _place(p: Ped, at_: Vector3, yaw: float) -> void: p.global_position = at_; p.ground = at_.y; p.yaw = yaw; p.want = yaw; p.rotation.y = yaw; p.solid(); p.reset_physics_interpolation()
func _folk() -> void:
	var n := 0; var now: float = Game.time
	for R: Room in live.values():
		for p in R.folk.duplicate():
			if not is_instance_valid(p) or p.room != R.i or not Game.crowd.peds.has(p): R.folk.erase(p); _forget(R, p); continue
			if p.state == Ped.DEAD: continue
			n += 1
			if p != R.keeper and not R.has(p.global_position, 0.3) and p.state not in [Ped.GOTO, Ped.DOWN]: p.room = -1; continue        # ran off
			if p != R.keeper and p.state == Ped.STAND and R.stay.has(p) and now > float(R.stay[p]): _leave(R, p)
			if p == R.keeper and R.mood == 4 and here != R and p.state in [Ped.CHASE, Ped.SHOOT, Ped.FIGHT] and Game.player.global_position.distance_to(R.door()) > 5.0: alarm(R); recovered(p)          # seen off
			if p == R.keeper and p.state == Ped.STAND and R.mood == 0 and p.speak <= 0.0 and Vector2(p.global_position.x - R.spot(R.K.meta.keeper[0], R.K.meta.keeper[1]).x, p.global_position.z - R.spot(R.K.meta.keeper[0], R.K.meta.keeper[1]).z).length() > 0.7: _go(p, way(R, p.global_position, R.spot(R.K.meta.keeper[0], R.K.meta.keeper[1])), _at_post.bind(R, p))
	var S := live.values().filter(func(R: Room) -> bool: return R.d < 25.0); S.sort_custom(func(a: Room, b: Room) -> bool: return a.d < b.d)
	for R: Room in S:
		if not Game.world.has_ground(R.door()): continue
		if not R.staffed:
			if R.K.meta.keeper == null or R.kind == "flat" or R.shut: R.staffed = true; continue
			_keeper(R); return
		if n >= people or R.wants <= 0: continue
		if R.next.is_empty():
			for t in 5: R.next = Looks.random(randi(), Nav.district(R.door()), -1, "jog" if R.kind == "gym" else ""); if not R.folk.any(func(p: Ped) -> bool: return p.look.parts[0] == R.next.parts[0]): break          # no face twice in one room
		if not PeopleLib.ready_(R.next.parts): return
		R.wants -= 1; _guest(R, Game.crowd.unlike(R.next, R.door())); R.next = {}; return
func _forget(R: Room, p: Ped) -> void:
	R.stay.erase(p); for k in R.used.keys(): if R.used[k] == p: R.used.erase(k)
	if R.keeper == p: R.keeper = null
func _keeper(R: Room) -> void:
	var q: Array = R.K.meta.keeper; var cop := R.sig == 45 or R.sig == 57; var n := int(past.of[R.i].get("n", 0)) if past.of.has(R.i) else 0; var sd := R.i * 7 + 3 + n * 10007; var lk := Looks.police(sd) if cop else Looks.random(sd, Nav.district(R.door()), -1, "keeper:" + R.kind)
	if R.poi.get("name", "") == "Osei's Kitchen" and Game.story: lk = Game.story.look_of("mama")
	lk.face = true; if not PeopleLib.ready_(lk.parts, true): return                         # still being dressed; asked again in a moment
	R.staffed = true; var p: Ped = Game.crowd.spawn(lk, R.spot(q[0], q[1]), Ped.STAND); p.room = R.i; p.keep = true; p.talkable = false; p.tag = "keeper"; _place(p, R.spot(q[0], q[1]), R.yaw(q[2])); R.keeper = p; R.folk.append(p); _at_post(R, p)
	p.brave = (0.9 if (R.i + n) % 3 != 1 else 0.1) if R.kind in ["guns", "bar", "pawn"] else (0.75 if (R.i + n * 2) % 7 in ([2] if n == 0 else [2, 3, 5]) else 0.1); if cop: p.team = "police"; p.tag = ""
	if R.poi.get("name", "") == "Osei's Kitchen": p.floor_hp = 1.0                    # Abena's mother gets up again
func _at_post(R: Room, p: Ped) -> void:
	if not is_instance_valid(p) or p.busy(): return
	p.state = Ped.STAND; p.want = R.yaw(R.K.meta.keeper[2]); p.act = "wipe" if R.kind in ["bar", "cafe", "diner"] and randf() < 0.45 else (["idle", "idle_b", "idle_c"][randi() % 3] if p.look.sex == 1 else ["idle", "idle_f"][randi() % 2])
func _free_place(R: Room, seats: bool) -> int:
	var N: int = R.K.meta.sit.size(); var L := []
	for j in N + int(R.K.meta.look.size()): if not R.used.has(j) and (seats or j >= N): L.append(j)
	return L[randi() % L.size()] if L.size() else -1
## Place number j: x, y, which way to face, how much higher than a chair one sits there
func _spot(R: Room, j: int) -> Array:
	var N: int = R.K.meta.sit.size(); if j >= N: return R.K.meta.look[j - N]
	var q: Array = R.K.meta.sit[j]; return [q[0], q[1], q[2], 0.29 if R.kind == "bar" and (absf(q[0] - 2.8) < 0.05 or absf(q[0] - 2.2) < 0.05) or R.kind == "diner" and (absf(q[0] - 1.98) < 0.05 or absf(q[0] - 3.02) < 0.05) else 0.0]
func _guest(R: Room, lk: Dictionary) -> void:
	var j := _free_place(R, true); if j < 0: return
	var q := _spot(R, j); var p: Ped = Game.crowd.spawn(lk, R.spot(q[0], q[1]), Ped.STAND); p.room = R.i; R.folk.append(p); R.used[j] = p
	if j < R.K.meta.sit.size(): var y := R.yaw(q[2]); var s := R.spot(q[0], q[1], q[3]) + Vector3(sin(y), 0, cos(y)) * 0.05; p.sit(Transform3D(Basis(Vector3.UP, y), s)); _place(p, s, y); p.stool = float(q[3]) > 0.1
	else: _place(p, R.spot(q[0], q[1]), R.yaw(q[2])); _browse(R, p, q); R.stay[p] = Game.time + randf_range(8.0, 45.0)
func _browse(R: Room, p: Ped, q: Array) -> void:
	if not is_instance_valid(p) or p.busy(): return
	p.state = Ped.STAND; p.want = R.yaw(q[2]); var A: Array = ACTS.get(R.kind, ["idle_b", "text", "idle_f", "phone", "idle_c"]); p.act = A[randi() % A.size()]; R.stay[p] = Game.time + randf_range(12.0, 40.0)
func _go(p: Ped, w: PackedVector3Array, done: Callable) -> void: p.path = w; p.pi = 0; p.snug = true; p.act = ""; p.gait = randf_range(1.05, 1.25); p.state = Ped.GOTO; p.on_done = done; p.stuck = 0.0
## Somebody from the pavement walks in, has a look round, pays and goes
func _visit() -> void:
	var S := live.values().filter(func(R: Room) -> bool: return R.lv == 2 and R.mood == 0 and R.kind != "flat" and not R.broken and not R.bare); if S.is_empty(): return
	var R: Room = S[randi() % S.size()]
	if R.shut: _found(R); return
	var j := _free_place(R, false); if j < 0 or R.folk.size() > int(GUESTS[R.kind]) + 1: return
	for p: Ped in Game.crowd.peds:
		if p.state != Ped.WALK or p.team != "civ" or p.keep or p.room >= 0 or p.act != "" or p.global_position.distance_to(R.step()) > 14.0 or not p.clear_to(R.step()): continue
		var q := _spot(R, j); p.room = R.i; R.folk.append(p); R.used[j] = p; var w := PackedVector3Array([R.step()]); w.append_array(way(R, R.step(), R.spot(q[0], q[1]))); _go(p, w, _browse.bind(R, p, q)); return
## Somebody looks in and sees what lies there
func _found(R: Room) -> void:
	var q: Dictionary = past.of[R.i]; if q.get("seen", false) or here == R: return
	for p: Ped in Game.crowd.peds:
		if p.state != Ped.WALK or p.team != "civ" or p.keep or p.room >= 0 or p.act != "" or p.global_position.distance_to(R.step()) > 16.0 or not p.clear_to(R.step()): continue
		q.seen = true; _go(p, PackedVector3Array([R.step(), R.spot(R.mid(), 0.75 + float(WAY[R.style][3]))]), func():
			if not is_instance_valid(p) or p.busy(): return
			p.snug = false; p.rig.upper().play("scared", 0.1, false); p.tell(Lines.pick("body", p.look)); p.fear = 1.0; p.scare(R.spot(2.5, 5.0), 1.6); Game.crowd.alarm(R.door(), 15.0, 0.7)); return
func _leave(R: Room, p: Ped) -> void:
	R.stay.erase(p); var D = R.K.meta.desk
	if D != null and R.keeper and randf() < 0.6 and R.mood == 0: _go(p, way(R, p.global_position, R.spot(D[0], D[1])), _pay.bind(R, p)); return
	_out(R, p)
func _pay(R: Room, p: Ped) -> void:
	if not is_instance_valid(p) or p.busy(): return
	p.state = Ped.STAND; p.want = R.yaw(R.K.meta.desk[2]); p.act = "use"; p.say("thanks"); await get_tree().create_timer(3.0).timeout
	if is_instance_valid(p) and p.room == R.i and p.state == Ped.STAND and live.get(R.i) == R: _out(R, p)
func _out(R: Room, p: Ped) -> void: _go(p, way(R, p.global_position, R.step()), _gone.bind(R, p))
func _gone(R: Room, p: Ped) -> void:
	if not is_instance_valid(p) or p.busy(): return
	p.room = -1; p.snug = false; R.folk.erase(p); _forget(R, p); p.state = Ped.STAND; var i: int = Game.nav.near_walk(p.global_position); if i >= 0: p.act = ""; p.start_walk(i)
## Trouble: those who can get past it run for the door, the others get down. false = is outside already, the street is theirs
func escape(p: Ped, from: Vector3) -> bool:
	var R: Room = live.get(p.room)
	if R == null or not R.has(p.global_position, 0.25): _loose(p); return false
	var d := R.door(); p.snug = true; p.stuck = 0.0
	if p.global_position.distance_to(d) > from.distance_to(d) + 0.5 and R.has(from, 0.8): p.state = Ped.COWER; p.vel = Vector3.ZERO; return true
	p.state = Ped.FLEE; p.path = way(R, p.global_position, R.spot(R.mid(), -1.15)); p.pi = 0; return true
func _loose(p: Ped) -> void:
	var R: Room = live.get(p.room); p.room = -1; p.snug = false; if R and p != R.keeper: R.folk.erase(p); _forget(R, p)
## Fright is over, or back on their feet: the keeper to the counter, the others home
func recovered(p: Ped) -> void:
	var R: Room = live.get(p.room); p.act = ""; p.fear = 0.0; p.foe = null
	if R == null: p.room = -1; p.snug = false; p.state = Ped.STAND; return
	if p == R.keeper:
		_calm(p); R.mood = 0; p.state = Ped.STAND
		if not R.has(p.global_position, 0.3): _go(p, route(p.global_position, R.spot(R.K.meta.keeper[0], R.K.meta.keeper[1])), _at_post.bind(R, p))
	elif R.has(p.global_position, 0.3): _out(R, p)
	else: _gone(R, p)
# ------------------------------------------------------------------ robbery
## Somebody behind a counter has been frightened: hands up, or something from under the counter
func spook(p: Ped, _from: Vector3, line := "") -> void:
	var R: Room = live.get(p.room); if R == null or R.mood > 0: return
	R.mood = 1; R.fright = 0.0; R.calm = 9.0
	if p.brave > 0.6 and Game.player and here == R:                  # a second to see it coming: a threat, a hand under the counter, then whatever was lying there
		R.mood = 4; past.wronged(R); p.tell(Lines.pick(line if line else "angry", p.look)); p.rig.upper().play("pickup", 0.12, false, 0.9); p.vel = Vector3.ZERO; p.state = Ped.SCENE; p.act = ""; p.act_t = 1.15; p.on_done = _arms_up.bind(R, p); return
	p.state = Ped.SURRENDER; p.act = ""
	if line: p.tell(Lines.pick(line + "_f", p.look))
	else: p.say("beg", true)
func _arms_up(R: Room, p: Ped) -> void:
	if not is_instance_valid(p) or p.room != R.i or p.state in [Ped.DEAD, Ped.DOWN]: return
	var gun := R.kind in ["guns", "bar"]; p.arm("shotgun" if gun else "bat"); p.foe = Game.player; p.skill = 0.5; p.cd = 0.55; p.aim_acc = 0.0; p.state = Ped.CHASE
	if gun: p.post = R.spot(R.K.meta.keeper[0], R.K.meta.keeper[1])
## The thing goes back under the counter
func _calm(p: Ped) -> void:
	p.foe = null; p.post = Vector3.INF; p.spot = Vector3.INF
	if p.gun != "": p.arm("")
	if p.rig.mod: p.rig.mod.stop(0.3)
func _stickup(dt: float, R: Room) -> void:
	var K := R.keeper; if K == null or not is_instance_valid(K) or K.state == Ped.DEAD: return
	var P: Player = Game.player; var to := K.chest() - P.eye(); var c: Vector3 = K.chest() - Game.cam.global_position; var f: Vector3 = -Game.cam.global_basis.z; var aimed: bool = P.gun != "fist" and P.aiming and P.gun_out() and to.length() < 8.0 and c.dot(f) > 0.0 and (c - f * c.dot(f)).length() < 0.6 + 0.03 * to.length()
	if R.mood == 0 and aimed: spook(K, P.global_position)
	if R.mood in [1, 2]:
		if aimed: R.fright += dt; R.calm = 7.0
		else: R.calm -= dt
		if R.mood == 1 and R.fright > 1.7:
			R.mood = 2; var day: int = Game.sky.day; var T: Array = TILL[R.kind]
			if int(robbed.get(R.i, -99)) == day or T[1] == 0: K.tell(["There's nothing left in it!", ""]); return
			robbed[R.i] = day; past.wronged(R); var n: int = randi_range(T[0], T[1]); K.rig.upper().play("give", 0.15, false); K.tell(Lines.pick("rob", K.look)); Game.law.crime("robbery", K.global_position, K); alarm(R); Game.arms.drop_cash(R.spot(R.K.meta.desk[0], R.K.meta.desk[1]), n)
		if R.calm <= 0.0: R.mood = 3; R.calm = 14.0; K.state = Ped.COWER
	elif R.mood == 3:
		R.calm -= dt; if R.calm <= 0.0: R.mood = 0; if K.state == Ped.COWER: _at_post(R, K)
var bells := {}
func alarm(R: Room) -> void:
	if not Game.audio or bells.has(R.i): return
	bells[R.i] = true; get_tree().create_timer(7.0).timeout.connect(func(): if Game.law.level < 2: Game.law.add(0.55); Game.law.last_pos = R.door(); Game.hud.toast("The alarm has gone through to the police", "heat"))
	for k in 9: get_tree().create_timer(k * 1.9).timeout.connect(func(): if live.get(R.i) == R: Game.audio.at("shopalarm", R.spot(2.5, 0.2, 2.9)))
	get_tree().create_timer(18.0).timeout.connect(func(): bells.erase(R.i))
# ------------------------------------------------------------------ glass
## Did something flying along v meet the glass of a shop front at p? The way is free then (and the glass gone, if it hits hard enough)
func pane(p: Vector3, v: Vector3, hard := true, by: Object = null) -> bool:
	for R: Room in live.values():
		var l := R.at(p); if absf(l.y) > 0.14 and absf(l.y - 0.30) > 0.08 or l.z < 0.0 or l.z > R.h or l.x < 0.0 or l.x > 5.0: continue
		var s: float = 5.0 / float(R.F.meta.w)
		for q: Array in R.F.meta.win + [R.F.meta.door]:
			if l.x < float(q[0]) * s or l.x > float(q[2]) * s or l.z < float(q[1]) or l.z > float(q[3]): continue
			if R.glass == 2: return false                 # boards
			if hard and not R.broken: smash(R, v, by)
			return true
	return false
## Is the line from a to b free, counting shop windows as free?
func sees(a: Vector3, b: Vector3) -> bool:
	var h := Game.ray(a, b, 1); if h.is_empty(): return true
	if not pane(h.position, b - a, false): return false
	var d := (b - a).normalized(); var p: Vector3 = h.position + d * 0.42; if p.distance_to(a) > a.distance_to(b): return true
	h = Game.ray(p, b, 1); return h.is_empty() or pane(h.position, d, false) and Game.ray(h.position + d * 0.42, b, 1).is_empty()
func smash(R: Room, v: Vector3, by: Object = null) -> void:
	if R.broken: return
	R.broken = true; R.glass = 1; past.rec(R.i).glass = Past.now(); for g in R.panes: g.visible = false
	var s: float = 5.0 / float(R.F.meta.w); var W: Array = R.F.meta.win if R.F.meta.win.size() else [R.F.meta.door]
	for q: Array in W: for k in 7: if Game.fx: Game.fx.glass(R.spot(randf_range(q[0], q[2]) * s, 0.1, randf_range(q[1], q[3])), v.limit_length(1.0) * randf_range(0.5, 3.0))
	if Game.audio: Game.audio.at("shatter", R.spot(2.5, 0.1, 1.5))
	if by == Game.player: Game.law.crime("vandal", R.door()); alarm(R)
	for p: Ped in Game.crowd.peds: if p.global_position.distance_to(R.door()) < 13.0 and not p.busy(): p.scare(R.door(), 0.8)
## A crash or a blast near by
func shake(p: Vector3, r: float, v: Vector3, by: Object = null) -> void:
	for R: Room in live.values(): var q := R.spot(2.5, 0.0, 1.5); if not R.broken and q.distance_to(p) < r + 1.6: smash(R, v if v.length() > 0.5 else (q - p).normalized() * 4.0, by)
## Somebody has died: in a shop that is remembered (called by the crowd)
func died(p: Ped) -> void: var R: Room = live.get(p.room); if R and (p == R.keeper or R.has(p.global_position, 0.3)): R.shut = true; past.died(R, p)
## Where blood has been shed in a shop
func hurt(p: Ped) -> void: var R: Room = live.get(p.room); if R and p == R.keeper: past.wronged(R)
func stain(i: int, p: Vector3, w: float) -> void: if past.has(i, "t"): var S: Array = past.of[i].get_or_add("spots", []); if S.size() < 4: S.append([p.x, p.y, p.z, w, 0])
func save() -> Dictionary: return {past = past.save(), robbed = robbed, stalls = Game.crowd.bereft}
func restore(d: Dictionary) -> void: past.restore(d.get("past", {})); robbed = d.get("robbed", {}).duplicate(); Game.crowd.bereft = d.get("stalls", {}).duplicate(true)
# ------------------------------------------------------------------ counters, beds, lifts
func _counter(R: Room) -> void:
	var D = R.K.meta.desk; var q: Array = DESK[R.kind]; var A: Interact = Game.act; var ok := func() -> bool: return here == R and R.mood == 0 and not past.knows(R) and (R.kind == "flat" or R.keeper != null and is_instance_valid(R.keeper) and R.keeper.state in [Ped.STAND, Ped.GOTO])
	if D != null: A.spot("desk%d" % R.i, R.spot(D[0], D[1]), 1.45, Game.econ.label_of(R.poi, q[0]) if R.poi.size() else q[0], q[1], _serve.bind(R), {prio = 0.6, when = ok})
	if D != null and R.kind not in ["flat", "lobby"]: A.spot("till%d" % R.i, R.spot(D[0], D[1]), 1.45, "Empty the till", "cash", _till.bind(R), {prio = 0.4, when = func() -> bool: return here == R and R.staffed and not R.bare and int(robbed.get(R.i, -99)) != int(Game.sky.day) and (R.keeper == null or not is_instance_valid(R.keeper) or R.keeper.state in [Ped.DEAD, Ped.DOWN])})
	if R.kind == "lobby": A.spot("lift%d" % R.i, R.spot(4.25, 5.65), 1.35, "Lift to the roof", "arrow", _lift.bind(R), {prio = 0.6, when = func() -> bool: return here == R})
	if R.kind == "flat" and R.poi.size():
		var mine := func() -> bool: return here == R and Game.econ.own.has(R.poi.name)
		A.spot("bed%d" % R.i, R.spot(R.K.meta.extra.bed[0], R.K.meta.extra.bed[1]), 1.3, "Sleep and save", "moon", Game.hud.screens.show_.bind("sleep"), {prio = 0.8, when = mine}); A.spot("robe%d" % R.i, R.spot(R.K.meta.extra.wardrobe[0], R.K.meta.extra.wardrobe[1]), 1.2, "Change clothes", "shirt", Game.hud.screens.shops.closet.bind(R.poi), {prio = 0.8, when = mine})
func _uncounter(R: Room) -> void: for k in ["desk", "till", "lift", "bed", "robe"]: Game.act.drop(k + str(R.i))
func _serve(R: Room) -> void:
	var P: Player = Game.player; var D: Array = R.K.meta.desk; P.want = R.yaw(D[2]); P.yaw = P.want
	if R.keeper and R.kind != "flat": var v := P.global_position - R.keeper.global_position; R.keeper.want = atan2(v.x, v.z); R.keeper.act = "talk"; get_tree().create_timer(3.0).timeout.connect(func(): if is_instance_valid(R.keeper) and R.keeper.state == Ped.STAND: _at_post(R, R.keeper))
	Game.hud.screens.shops.counter(R)
func _till(R: Room) -> void:
	past.wronged(R); robbed[R.i] = Game.sky.day; var T: Array = TILL[R.kind]; var n := randi_range(int(T[0] * 0.6), int(T[1] * 0.8)); Game.player.rig.upper().play("use", 0.1, false); Game.econ.earn(n, "The till at " + R.title(), "crime"); Game.law.crime("robbery", R.door()); alarm(R)
func _lift(R: Room) -> void:
	var P: Player = Game.player; var o := R.spot(2.5, 4.0); var H_ := []
	for x in range(-3, 4): for z in range(-3, 4):
		var p := o + Vector3(x * 1.7, 0, z * 1.7); var h := Game.ray(p + Vector3(0, 260, 0), p + Vector3(0, 6, 0), 1); if h.is_empty() or h.normal.y < 0.97: continue
		var c := 0; for a in 8: var f := Vector3(sin(a * TAU / 8), 0, cos(a * TAU / 8)); if Game.ray(h.position + Vector3(0, 0.7, 0), h.position + Vector3(0, 0.7, 0) + f * 1.1, 1).is_empty() and Game.ray(h.position + f * 0.9 + Vector3(0, 0.7, 0), h.position + f * 0.9 - Vector3(0, 0.4, 0), 1).size(): c += 1
		H_.append([c, -absf(x) - absf(z), h.position])
	if H_.is_empty(): Game.hud.toast("Out of order", "cross"); return
	H_.sort(); var top: Vector3 = H_[-1][2]; var back := R.spot(3.7, 5.65); var yaw := R.yaw(0.0); await _ride(top, yaw); Game.fx.decal(top, Vector3.UP, 1.5, 9, Color(0.9, 0.75, 0.4, 0.8)); Game.act.spot("lift_down", top, 2.2, "Lift down", "arrow", func(): Game.act.drop("lift_down"); await _ride(back, yaw + PI * 0.5), {prio = 0.6}); Game.hud.toast("The roof", "arrow")
	if P.stats is Dictionary: P.stats["roofs"] = int(P.stats.get("roofs", 0)) + 1
func _ride(p: Vector3, yaw: float) -> void:
	var P: Player = Game.player; P.input.locked = true; Game.hud.fade(1.0, 0.35); if Game.audio: Game.audio.ui("shutter")
	await get_tree().create_timer(0.7).timeout; P.warp(p + Vector3(0, 0.05, 0), yaw); Game.cam.yaw = yaw; await get_tree().create_timer(0.5).timeout; Game.hud.fade(0.0, 0.5); P.input.locked = false
# ------------------------------------------------------------------ what it sounds like
const TUNE := {"cafe": "lantern", "bar": "slipway", "diner": "kelp", "clothes": "undertow", "records": "undertow", "arcade": "crane", "gym": "crane", "florist": "lantern", "books": "lantern", "grocer": "kelp"}
var jb: AudioStreamPlayer3D; var jb_at := -1; var hum: AudioStreamPlayer3D
func _tone(dt: float) -> void:
	if Game.audio == null: return
	if jb == null:
		jb = AudioStreamPlayer3D.new(); hum = AudioStreamPlayer3D.new()
		for q in [jb, hum]: q.bus = "Amb"; q.max_distance = 26.0; q.unit_size = 3.0; q.attenuation_filter_db = -18.0; q.volume_db = -60.0; add_child(q)
	var R := here; if R == null: var bd := 15.0; for q: Room in live.values(): if q.lv == 2 and q.d < bd and not q.bare and (TUNE.has(q.kind)): bd = q.d; R = q
	if R and R.bare: R = null
	if R and R.i != jb_at:
		var s: AudioStream = Game.audio.disc("%s_%d" % [TUNE[R.kind], 1 + R.i % 3]) if jb.volume_db < -45.0 and TUNE.has(R.kind) else null
		if jb.volume_db < -45.0 and (s or not TUNE.has(R.kind)):
			jb_at = R.i; jb.stop(); hum.stop(); jb.global_position = R.spot(2.5, 5.5, 2.6); hum.global_position = R.spot(4.2, 6.5, 1.2)
			if s: jb.stream = s; jb.play(fmod(Game.time * 1.0 + R.i * 7.0, maxf(s.get_length() - 5.0, 1.0)))
			var l: AudioStream = Game.audio.lib.get({"laundry": "washer_l", "arcade": "arcade_l"}.get(R.kind, "fridge_l")); if l: hum.stream = l; hum.play()
	var on := R != null and R.i == jb_at; jb.volume_db = lerpf(jb.volume_db, (-13.0 if here else -20.0) if on else -60.0, 1.0 - exp(-dt * (2.5 if on else 5.0))); hum.volume_db = lerpf(hum.volume_db, -17.0 if on and here else -60.0, 1.0 - exp(-dt * 3.0)); jb.attenuation_filter_cutoff_hz = 20500.0 if here else 900.0
## The record shop: a chosen record on the turntable
func put_on(n: String) -> void:
	if jb == null: return
	var s: AudioStream = Game.audio.song(n); if s: jb.stream = s; jb.play(); jb.volume_db = -12.0
func _enter(R: Room) -> void:
	entered.emit(R); var n := R.title(); if n != "" and R.kind != "lobby" and Game.time - float(greeted.get(R.i, -999.0)) > 60.0: Game.hud.toast(n, DESK[R.kind][1])
	greeted[R.i] = Game.time
	var q: Dictionary = past.of.get(R.i, {}); var K := R.keeper if is_instance_valid(R.keeper) else null
	if R.bare:
		Game.hud.toast("Closed by the police. Opens again " + past.opens(R.i), "badge")
		return
	if K == null or K.state not in [Ped.STAND, Ped.GOTO] or R.mood != 0: return
	if past.knows(R): spook(K, Game.player.global_position, "again"); alarm(R); Game.hud.hint("They know you again. In other clothes nobody would.", 5.0); return
	if Game.law.level > 0: return
	if int(q.get("n", 0)) > 0 and not q.get("told", true): q.told = true; K.tell(Lines.pick("heir", K.look))
	else: K.tell(Lines.pick("hello", K.look))
var greeted := {}
