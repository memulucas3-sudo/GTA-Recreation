extends Node
## Headless: walks a body into every shop of the city over the real collision and reports what is in the way.
## godot --headless --fixed-fps 60 --path . dev/roomwalk.tscn -- [part of] [parts] [every n-th]
var W: CityWorld; var N: Nav; var rows: Array; var bad := {}; var n := 0; var ok := 0
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var part := int(a[0]) if a.size() > 0 else 0; var parts := int(a[1]) if a.size() > 1 else 1; var step := int(a[2]) if a.size() > 2 else 1
	W = CityWorld.new(); add_child(W); W.setup(); Game.world = W; N = Nav.new(W.graph); Game.nav = N; var R := Rooms.new(); R.enabled = false; Game.rooms = R; add_child(R); rows = R.rows
	var by := {}; var only := OS.get_environment("KIND"); for i in rows.size(): if i % step == 0 and (only == "" or Rooms.KIND[int(rows[i][6])] == only): by.get_or_add(Vector2i(int(rows[i][8]), int(rows[i][9])), []).append(i)
	var cells := by.keys(); cells.sort(); var t0 := Time.get_ticks_msec(); var body := CharacterBody3D.new(); var cs := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.28; c.height = 1.76; cs.shape = c; cs.position.y = 0.9; body.add_child(cs); body.collision_layer = 0; body.collision_mask = 1; body.floor_max_angle = deg_to_rad(50); add_child(body)
	for ci in cells.size():
		if ci % parts != part: continue
		if Time.get_ticks_msec() - t0 > 52000: print("time over at cell ", ci, " of ", cells.size()); break
		var cell: Vector2i = cells[ci]; var sbs := []; var need := {cell: true}
		for i: int in by[cell]: var r: Array = rows[i]; var o := Vector3(r[0], r[1], r[2]) + Vector3(sin(r[3]), 0, cos(r[3])) * 2.0; need[CityWorld.key_of(o)] = true; need[CityWorld.key_of(o + Vector3(cos(r[3]), 0, -sin(r[3])) * float(r[4]))] = true
		for q: Vector2i in need:
			var p := "res://world/cells/c_%d_%d.res" % [q.x, q.y]; if not ResourceLoader.exists(p): continue
			var d: CellData = load(p); var sb := StaticBody3D.new(); sb.position = CityWorld.origin(q); sb.collision_layer = 1; sbs.append(sb)
			for f in d.faces: var s := CollisionShape3D.new(); var sh := ConcavePolygonShape3D.new(); sh.set_faces(f); s.shape = sh; sb.add_child(s)
			add_child(sb)
		await get_tree().physics_frame; await get_tree().physics_frame
		for i: int in by[cell]: _walk(R, i, body)
		for sb in sbs: sb.queue_free()
		await get_tree().physics_frame
	print("rooms walked ", n, "  fine ", ok); for k in bad: print("%-34s %4d  e.g. %s" % [k, bad[k].size(), str(bad[k].slice(0, 6))])
	get_tree().quit()
func note(k: String, i: int) -> void: bad.get_or_add(k, []).append([i, roundi(rows[i][0]), roundi(rows[i][2]), rows[i][5], rows[i][6]])
func _ray(a: Vector3, b: Vector3) -> Dictionary: return W.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))
func _walk(R: Rooms, i: int, body: CharacterBody3D) -> void:
	n += 1; var s: Array = rows[i]; var r := Rooms.Room.new(); r.i = i; r.xf = Transform3D(Basis(Vector3.UP, float(s[3])), Vector3(s[0], s[1], s[2])); r.inv = r.xf.affine_inverse(); r.w = s[4]; r.k = r.w / 5.0; r.style = int(s[5]); r.kind = Rooms.KIND[int(s[6])]; r.K = R.res(r.kind + "_" + Rooms.STYLE[r.style]); r.h = r.K.meta.h; var good := true
	# the floor: nothing pokes through, nothing hangs into the room
	for x in [0.7, 1.6, 2.5, 3.4, 4.3]: for y in [0.6, 1.6, 2.8, 4.0, 5.2, 6.4, 7.5]:
		var h := _ray(r.spot(x, y, 2.9), r.spot(x, y, -0.6))
		if h.is_empty(): note("no floor", i); good = false; break
		var l := r.at(h.position); if l.z < -0.02 or l.z > 2.4: note("floor height %.1f" % l.z, i); good = false; break
	# in through the door
	var at := r.spot(r.mid(), -1.0); var h0 := _ray(at + Vector3(0, 1.4, 0), at - Vector3(0, 1.6, 0)); if h0.is_empty(): note("no pavement at the door", i); return
	body.global_position = h0.position + Vector3(0, 0.03, 0); var goals := [r.spot(r.mid(), 1.15)]; var D = r.K.meta.desk; if D != null: goals.append(r.spot(D[0], D[1]))
	for q: Array in r.K.meta.look: goals.append(r.spot(q[0], q[1]))
	goals.append(r.spot(r.mid(), -1.0)); var gi := 0
	for g: Vector3 in goals:
		var P := R.way(r, body.global_position, g); var pi := 0; var t := 0
		while pi < P.size() and t < 420:
			t += 1; var d := P[pi] - body.global_position; d.y = 0.0; if d.length() < 0.16: pi += 1; continue
			body.velocity = d.normalized() * 6.0 * minf(d.length() * 6.0, 1.0) + Vector3(0, body.velocity.y - 0.3, 0); body.move_and_slide()
			if body.is_on_floor(): body.velocity.y = 0.0
		var e := g - body.global_position; e.y = 0.0
		if e.length() > 0.5: note(["door", "desk", "place", "place", "place", "place"][mini(gi, 5)] + " not reached: " + r.kind + "_" + Rooms.STYLE[r.style], i); good = false; break
		gi += 1
	if absf(body.global_position.y - h0.position.y) > 0.6: note("out at another height", i); good = false
	if good: ok += 1
