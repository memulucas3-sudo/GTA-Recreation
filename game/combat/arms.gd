class_name Arms extends Node3D
## Weapons, bullets, thrown things, blasts, and everything that can be picked up off the ground.
const INFO := {
	"fist": {kind = "melee", label = "Fists", mag = 0, dmg = 8.0, price = 0},
	"bat": {kind = "melee", label = "Ash Bat", mag = 0, dmg = 27.0, price = 60},
	"crowbar": {kind = "melee", label = "Crowbar", mag = 0, dmg = 30.0, price = 45},
	"wrench": {kind = "melee", label = "Pipe Wrench", mag = 0, dmg = 25.0, price = 35},
	"pistol": {kind = "gun", label = "Marten 9", mag = 15, rate = 0.16, spread = 0.011, recoil = 0.6, dmg = 24.0, max = 180, flash = 0.9, price = 420, ammo = 2.0, snd = "pistol"},
	"revolver": {kind = "gun", label = "Harrow .44", mag = 6, rate = 0.46, spread = 0.007, recoil = 1.7, dmg = 66.0, max = 72, flash = 1.3, price = 980, ammo = 5.0, rl = 1.35, snd = "magnum"},
	"smg": {kind = "gun", label = "Wasp", mag = 32, rate = 0.072, spread = 0.026, recoil = 0.34, dmg = 15.0, max = 320, two = true, auto = true, flash = 0.7, price = 1650, ammo = 1.5, snd = "smg"},
	"shotgun": {kind = "gun", label = "Hollis 12", mag = 7, rate = 0.82, spread = 0.052, recoil = 2.3, dmg = 13.0, pellets = 8, max = 63, two = true, flash = 1.5, price = 1400, ammo = 4.0, rl = 1.25, range = 60.0, snd = "shotgun"},
	"rifle": {kind = "gun", label = "Corvid", mag = 30, rate = 0.098, spread = 0.013, recoil = 0.55, dmg = 31.0, max = 300, two = true, auto = true, flash = 1.0, price = 3900, ammo = 3.0, snd = "rifle"},
	"marksman": {kind = "gun", label = "Longshore", mag = 5, rate = 1.25, spread = 0.0012, recoil = 2.6, dmg = 125.0, max = 40, two = true, flash = 1.2, price = 5600, ammo = 12.0, rl = 1.2, zoom = 3.2, range = 420.0, snd = "sniper"},
	"launcher": {kind = "rocket", label = "Breaker", mag = 1, rate = 1.6, spread = 0.004, recoil = 2.6, dmg = 520.0, max = 12, two = true, flash = 1.8, price = 14500, ammo = 380.0, rl = 1.3, snd = "rocket"},
	"grenade": {kind = "throw", label = "Grenade", mag = 1, dmg = 400.0, max = 15, price = 260, ammo = 260.0},
	"molotov": {kind = "throw", label = "Fire Bottle", mag = 1, dmg = 60.0, max = 15, price = 120, ammo = 120.0}}
const ORDER := ["fist", "bat", "crowbar", "wrench", "pistol", "revolver", "smg", "shotgun", "rifle", "marksman", "launcher", "grenade", "molotov"]
const ALL := 1 | 2 | 4 | 8 | 16 | 32
var grip_short := Basis(); var grip_long := Basis(); var grip_fist := Basis(); var grip_tube := Basis(); var palm := Vector3.ZERO; var palm_l := Vector3.ZERO; var fist_l := Basis(); var kinds := {}; var throws := []; var rockets := []; var picks: Array[Dictionary] = []; var _t := 0.0; var ring: ShaderMaterial; var hurt := {}
func _ready() -> void:
	Rig.setup(); var s := Rig.skeleton(false); s.name = "Skel"; var root := Node3D.new(); root.add_child(s); add_child(root); var ap := AnimationPlayer.new(); ap.add_animation_library("", Rig.lib); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; root.add_child(ap); ap.root_node = NodePath("..")
	ap.play("aimp"); ap.seek(ap.current_animation_length * 0.5, true); grip_short = s.get_bone_global_pose(19).basis.orthonormalized().inverse(); ap.play("raimp"); ap.seek(ap.current_animation_length * 0.5, true); grip_long = s.get_bone_global_pose(19).basis.orthonormalized().inverse(); ap.play("tubep"); ap.seek(ap.current_animation_length * 0.5, true); grip_tube = s.get_bone_global_pose(19).basis.orthonormalized().inverse(); _small(s, ap); root.queue_free()
	var P: Array = Rig.skel.m; var v := func(i: int) -> Vector3: return Vector3(P[i][0], P[i][1], P[i][2])
	for side in 2:
		var h: Vector3 = v.call(19 if side == 0 else 10); var i1: Vector3 = v.call(21 if side == 0 else 12); var g1: Vector3 = v.call(23 if side == 0 else 14); var f := ((i1 + g1) * 0.5 - h).normalized(); var up := (i1 - g1); up = (up - f * up.dot(f)).normalized(); var n := up.cross(f) if side == 0 else f.cross(up)       # n = out of the palm
		var b := Basis(up.cross(f), up, f)
		if side == 0: grip_fist = b; palm = f * 0.080 + n * 0.026
		else: fist_l = b; palm_l = f * 0.080 + n * 0.026
	ring = ShaderMaterial.new(); ring.shader = load("res://shaders/ring.gdshader")
# ------------------------------------------------------------------ small things in people's hands
## What somebody does -> [the thing, which hand, how it lies in that hand]. Measured once in the pose itself: a telephone lies along the cheek, a cup stands upright, an umbrella rises over the head
var small := {}
func _small(s: Skeleton3D, ap: AnimationPlayer) -> void:
	var P: Array = Rig.skel.m; var h := Vector3(P[19][0], P[19][1], P[19][2]); var i1 := Vector3(P[21][0], P[21][1], P[21][2]); var g1 := Vector3(P[23][0], P[23][1], P[23][2]); var f := ((i1 + g1) * 0.5 - h).normalized(); var u := i1 - g1; u = (u - f * u.dot(f)).normalized(); var n := u.cross(f); var hollow := f * 0.080 + n * 0.030
	for q in [["phone", "phone", "l", "phone", 1.4, Vector3(0.05, 0.85, -0.50), Vector3(1, 0, 0.12), Vector3(0.098, -0.030, 0.040)], ["m_idle-talkingphone", "phone", "r", "m_idle-talkingphone", 0.5, Vector3(-0.05, 0.85, -0.50), Vector3(-1, 0, 0.12), Vector3(-0.098, -0.030, 0.040)], ["text", "phone", "r", "text", 1.5, Vector3(0, 0.46, 0.885), Vector3(0.04, -0.885, 0.46), Vector3(0.015, -0.274, 0.224)], ["smoke", "cigarette", "r", "smoke", 2.8, Vector3(0.1, 0.98, 0.12), Vector3(0.10, -0.12, 0.98), Vector3(0.007, -0.043, 0.214)], ["drink", "cup", "r", "drink", 0.27, Vector3.UP, Vector3.BACK, Vector3.INF], ["brolly", "brolly", "r", "drink", 0.27, Vector3(0.10, 0.80, -0.28), Vector3.BACK, Vector3.INF]]:
		if ap.has_animation(q[3]): ap.play(q[3]); ap.seek(q[4], true)
		elif Moves.core and Moves.id.has(q[3]):
			var k_: int = Moves.core.add(false); Moves.core.play(k_, Moves.id[q[3]], 0.0, 1.0, true); Moves.core.seek(k_, q[4])
			for i in 3: Moves.core.step(k_, 0.001, s)
			Moves.core.drop(k_)
		else: small[q[0]] = small.phone; continue
		var b := s.get_bone_global_pose(19 if q[2] == "r" else 10); var Y: Vector3 = q[5].normalized(); var X := Y.cross(q[6]).normalized(); var at: Vector3 = b * hollow if q[7] == Vector3.INF else s.get_bone_global_pose(5).origin + q[7]; small[q[0]] = [q[1], q[2], b.affine_inverse() * Transform3D(Basis(X, Y, X.cross(Y)), at), {"phone": "cup", "m_idle-talkingphone": "cup", "drink": "cup", "brolly": "wheel"}.get(q[0], "")]
	small["sit_phone"] = small.phone
## Puts a small thing into somebody's hand; free the returned node to take it away again
func give(r: Rig, what: String) -> BoneAttachment3D:
	var S: Array = small[what.get_slice("_", 0) if what.begins_with("brolly") else what]; var o := Node3D.new(); o.transform = S[2]; var n: String = what if what.begins_with("brolly") else S[0]
	for l in 2 if n.begins_with("brolly") else 1:                       # an umbrella seen from further away is a simpler one
		var m := raw(n, l); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.add_child(m)
		if n.begins_with("brolly") and l == 0: m.visibility_range_end = 9.0
		if n.begins_with("brolly") and l == 1: m.visibility_range_begin = 9.0
	r.grasp = [S[3] if S[1] == "l" else "", S[3] if S[1] == "r" else ""]; return r.hold(o, S[1])
# ------------------------------------------------------------------ models
func mesh_of(n: String) -> PropKind:
	if not kinds.has(n): kinds[n] = load("res://art/arms/%s.res" % n)
	return kinds[n]
func raw(n: String, l := 0) -> MeshInstance3D: var m := MeshInstance3D.new(); m.mesh = mesh_of(n).lods[mini(l, mesh_of(n).lods.size() - 1)]; return m
## Where a gun sits in the fist, measured from the middle of the palm along its own axes (right, up, forward): the web of the thumb
## against the back of the grip, the middle finger right under the trigger guard (tools/art/handpose.py closes the fingers round it)
const SEAT := {"pistol": Vector3(0.003, 0.0275, 0.052), "revolver": Vector3(0.003, 0.0295, 0.058), "smg": Vector3(0.003, 0.0335, 0.053), "shotgun": Vector3(0.003, 0.0345, 0.054), "rifle": Vector3(0.003, 0.0355, 0.054), "marksman": Vector3(0.003, 0.0375, 0.068), "launcher": Vector3(0.003, 0.0335, 0.052), "bat": Vector3(0, 0, 0.014), "crowbar": Vector3(0, 0, 0.012), "wrench": Vector3(0, 0, 0.014), "grenade": Vector3(0, 0, 0.012), "molotov": Vector3(0, 0, 0.010)}
func seat(n: String, b: Basis) -> Transform3D: return Transform3D(b, palm + b * SEAT.get(n, Vector3.ZERO))
## A weapon or object placed so that it sits in the right (or left) hand
func model(n: String, side := "r") -> Node3D:
	var o := Node3D.new(); var m := raw(n); o.add_child(m); var I: Dictionary = INFO.get(n, {}); var b := grip_fist if side == "r" else fist_l
	if I.get("kind", "") in ["gun", "rocket"]: b = grip_tube if n == "launcher" else (grip_long if I.get("two", false) else grip_short)
	o.transform = seat(n, b) if side == "r" else Transform3D(b, palm_l); o.set_meta("gun", n); m.layers = 1 | 4; return o
const LEFT := {"smg": [0.17, 0.0, true], "shotgun": [0.33, 0.043, false], "rifle": [0.29, 0.074, false], "marksman": [0.30, 0.054, false], "launcher": [0.25, 0.0, true]}
## Where the left wrist goes, relative to the right hand
func left_grip(n: String) -> Transform3D:
	var L: Array = LEFT[n]; var f := Vector3(-0.6, 0, 0.8).normalized() if L[2] else Vector3(-0.80, 0.30, 0.45).normalized(); var t := Vector3.UP if L[2] else Vector3(0.35, 0, 0.85); t = (t - f * f.dot(t)).normalized(); var q := Basis(t.cross(f), t, f) * fist_l.inverse(); return seat(n, grip_long if n != "launcher" else grip_tube) * Transform3D(q, Vector3(0, L[1] - (0.0 if L[2] else 0.022), L[0]) - q * palm_l)
## Puts a weapon into somebody's right hand; returns the node to free later
func equip(r: Rig, n: String) -> Node3D:
	var g := model(n); var b := r.hold(g); r.grips += 1; r.gripping = n; b.tree_exiting.connect(func(): if is_instance_valid(r): r.let_go()); var u := r.upper(); u.ik_on = LEFT.has(n)
	if u.ik_on: u.grip = left_grip(n)
	return g
static func pose_of(n: String) -> String: return "tubep" if n == "launcher" else ("raimp" if INFO[n].get("two", false) else "aimp")
func muzzle(g: Node3D) -> Vector3:
	if g == null or not is_instance_valid(g): return Game.player.eye()
	var m: Array = mesh_of(g.get_meta("gun")).meta.get("muzzle", [0, 0.05, 0.3]); return g.global_transform * Vector3(m[0], m[1], m[2])
# ------------------------------------------------------------------ shooting
static func cone(d: Vector3, k: float) -> Vector3: var r := d.cross(Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT).normalized(); var u := r.cross(d); var a := randf() * TAU; var q := sqrt(randf()) * k; return (d + r * cos(a) * q + u * sin(a) * q).normalized()
func _skip(who: Object) -> Array[RID]:
	var s: Array[RID] = []
	if who is Player:
		s.append(who.get_rid())
		if who.car: s.append(who.car.get_rid())
	elif who is Ped:
		s.append(who.body.get_rid())
		if who.seat_v: s.append(who.seat_v.get_rid())
	return s
## o: where the shot really starts, when the muzzle may be stuck in a counter or already past the target
func fire(who: Object, gun: String, from: Vector3, dir: Vector3, spread := 0.01, o := Vector3.INF) -> void:
	var I: Dictionary = INFO[gun]; var k: float = I.get("flash", 1.0)
	if Game.fx:
		Game.fx.muzzle(from, dir, k); var r := dir.cross(Vector3.UP).normalized()
		if I.kind == "gun" and gun != "revolver": Game.fx.casing(from - dir * 0.35, r, gun == "shotgun")
		if who == Game.player and I.kind == "gun" and gun != "revolver" and Game.audio: Game.audio._late("shell", from - dir * 0.35 + r - Vector3(0, 1.3, 0), 0.0, 0.7 if gun == "shotgun" else 1.0, randf_range(0.42, 0.62))
	if Game.audio: Game.audio.shot(I.get("snd", "pistol"), from)
	if Game.amb: Game.amb.noise(from, 60.0)
	if I.kind == "rocket": _launch(who, from, cone(dir, spread)); return
	var skip := _skip(who)
	for i in int(I.get("pellets", 1)): _bullet(who, from, cone(dir, spread), I.dmg, float(I.get("range", 220.0)), skip, i < 3, o)
func _bullet(who: Object, from: Vector3, d: Vector3, dmg: float, rng: float, skip: Array[RID], trace: bool, o := Vector3.INF) -> void:
	var b := from + d * rng; var h := {}
	if o != Vector3.INF: h = Game.ray(o, o + d * rng, ALL, skip)
	elif who is Player or who is Ped: var e: Vector3 = who.eye() if who is Player else who.chest() + Vector3(0, 0.3, 0); h = Game.ray(e, from, ALL, skip)      # somebody closer than the muzzle is hit as well
	if h.is_empty(): h = Game.ray(from, b, ALL, skip)
	for k in 3:                              # shop windows: the glass goes, the bullet goes on
		if h.is_empty() or Game.rooms == null or not h.collider is StaticBody3D or h.collider == Game.world.props or not Game.rooms.pane(h.position, d * 5.0, true, who): break
		h = Game.ray(h.position + d * 0.42, b, ALL, skip)
	var e: Vector3 = h.position if h.size() else b
	if d.y < -0.004:                       # water in the way?
		var t := -from.y / d.y; var w := from + d * t
		if t > 0.0 and t < from.distance_to(e) and Game.world.height(w.x, w.z) < -0.15:
			if Game.fx: Game.fx.bullet(w, Vector3.UP, d, "water")
			return
	if trace and Game.fx: Game.fx.tracer(from, e)
	if who != Game.player and Game.player and Game.audio:
		var c: Vector3 = Vehicle.cam_pos; var q := Geometry3D.get_closest_point_to_segment(c, from, e)
		if q.distance_to(c) < 3.5 and from.distance_to(c) > 6.0: Game.audio.at("whiz", q)
	if h.size(): strike(h, d, dmg * (1.0 if from.distance_to(e) < 45.0 else 0.75), who, true)
## Something hit something: works for bullets (shot) and for swung objects
func strike(h: Dictionary, d: Vector3, dmg: float, by: Object = null, shot := false) -> void:
	var c: Object = h.collider; var p: Vector3 = h.position; var n: Vector3 = h.normal
	if not shot and c is StaticBody3D and c != Game.world.props and Game.rooms and Game.rooms.pane(p, d * 3.0, true, by): return
	if c is Vehicle:
		var gone_: bool = c.dead; c.damage(dmg * (1.0 if shot else 1.4), p, d, by)
		if by == Game.player and Game.hud and not gone_: Game.hud.hitmark(c.dead)
		if shot: _through(c, p, d, dmg, by)
		if Game.fx:
			if shot: Game.fx.bullet(p, n, d, "car")
			else: Game.fx.sparks(p, n * 2.0, 4); Game.fx.impact(p)
		if Game.audio: Game.audio.hit("metal", shot, p)
	elif c == null: return
	elif c.has_meta("player"): c.damage(dmg * (1.0 if shot else 0.6), p, d * 2.5, by, "bullet" if shot else "blunt")
	elif c.has_meta("ped"):
		var q = c.get_meta("ped")
		if c is RigidBody3D:                # a limp body
			c.apply_impulse(d * (26.0 if shot else 50.0), p - c.global_position)
			if shot and Game.fx: Game.fx.blood(p, d)
		elif is_instance_valid(q): q.damage(dmg, p, d * (3.4 if dmg > 40.0 else 2.2), by, "bullet" if shot else "blunt")
	elif c.has_meta("hit"):
		c.get_meta("hit").call(dmg * (1.0 if shot else 0.6), p, by)
		if Game.fx and shot: Game.fx.bullet(p, n, d, "metal")
		elif Game.fx: Game.fx.impact(p)
		if Game.audio: Game.audio.hit("metal", shot, p)
		if by == Game.player and Game.hud: Game.hud.hitmark(false)
	elif c == Game.world.props: _prop(h, d, dmg, shot)
	elif c is RigidBody3D:
		c.apply_impulse(d * (5.0 if shot else 9.0) * minf(c.mass, 14.0) * 0.25, p - c.global_position)
		if Game.fx: Game.fx.bullet(p, n, d, "metal")
	elif Game.fx:
		if not shot: Game.fx.impact(p)
		else:
			var soil: bool = n.y > 0.5 and Nav.district(p) == "" and absf(p.y - Game.world.height(p.x, p.z)) < 0.2; Game.fx.bullet(p, n, d, "dirt" if soil else "stone")
			if Game.audio: Game.audio.hit("dirt" if soil else "stone", true, p)
## Shots through a window reach whoever sits behind it
func _through(v: Vehicle, p: Vector3, d: Vector3, dmg: float, by: Object) -> void:
	var l := v.global_transform.affine_inverse() * p
	if l.y < float(v.M.H) * 0.55 and randf() > 0.25: return
	if Game.player and Game.player.car == v and Game.player.seated() and by != Game.player: Game.player.damage(dmg * 0.4, p, d, by, "bullet")
	elif v.brain is RoadCar and by == Game.player and randf() < 0.55 and Game.traffic: Game.traffic.shot_driver(v.brain, dmg, by)
func _prop(h: Dictionary, d: Vector3, dmg: float, shot: bool) -> void:
	var F: PropField = Game.world.props; var K = F.kind_of(h.rid); var p: Vector3 = h.position
	if K == null: return
	var m: Dictionary = K.meta; var snd: String = m.get("snd", "metal")
	if Game.fx:
		if shot: Game.fx.bullet(p, h.normal, d, {"metal": "metal", "wood": "wood", "leaf": "wood"}.get(snd, "stone"))
		else: Game.fx.impact(p)
	if Game.audio: Game.audio.hit({"metal": "metal", "glass": "glass", "leaf": "dirt", "wood": "wood", "plastic": "wood", "paper": "wood"}.get(snd, "stone"), shot, p)
	if m.phys in ["fix", "tree", "hedge"]: return
	var id: int = F.rid_id[h.rid]; hurt[id] = float(hurt.get(id, 0.0)) + dmg * (1.0 if shot else 1.6); var need := 45.0 if m.phys == "boom" else (28.0 if m.has("brk") else (26.0 + float(m.mass) * (1.5 if m.phys == "loose" else 6.0)))
	if hurt[id] >= need: hurt.erase(id); F.smash(h.rid, d * clampf(90.0 / maxf(float(m.mass), 8.0), 0.8, 5.0) + Vector3.UP * 1.2, p)
## Aim assist: where to send the shot when somebody is close enough to the line of sight
func assist(o: Vector3, d: Vector3, who: Object) -> Vector3:
	var t := target(o, d, who, 0.075 if Game.player.input.touch else 0.034)
	if t == null: return Vector3.INF
	var l := o.distance_to(t.chest()); var y: float = clampf((o + d * l).y, t.global_position.y + 0.5, t.global_position.y + 1.68) if t.state != Ped.COWER else t.chest().y; return Vector3(t.chest().x, y, t.chest().z) + t.vel * (l / 700.0)
func target(o: Vector3, d: Vector3, who: Object, k: float) -> Ped:
	var h := Game.ray(o + d * 1.0, o + d * 200.0, 1 | 2 | 4 | 8, _skip(who))
	if h.size() and h.collider and h.collider.has_meta("ped"): return h.collider.get_meta("ped")
	var best: Ped = null; var bs := 1e9
	for p: Ped in Game.crowd.peds:
		if p.state in [Ped.DEAD, Ped.RIDE, Ped.DOWN] or (p.keep and p.team == "civ"): continue
		var v := p.chest() - o; var l := v.length()
		if l < 1.2 or l > 90.0 or v.dot(d) < 0.0: continue
		var off := v.cross(d).length() / l; var bad := p.team != "civ" or p.foe == who; var lim := k * (1.35 if bad else 0.7) + 0.25 / l
		if off > lim: continue
		var s := off * (1.0 if bad else 2.2) + l * 0.0006
		if s < bs and Game.ray(o + d * 0.6, p.chest(), 1 | 2, _skip(who)).is_empty(): bs = s; best = p
	return best
# ------------------------------------------------------------------ thrown and launched
func lob(who: Object, gun: String, from: Vector3, dir: Vector3) -> void:
	var b := RigidBody3D.new(); b.collision_layer = 16; b.collision_mask = 1 | 2 | 8 | 4; b.mass = 0.6; b.contact_monitor = true; b.max_contacts_reported = 2; b.continuous_cd = true; var pm := PhysicsMaterial.new(); pm.bounce = 0.32; pm.friction = 0.7; b.physics_material_override = pm; var cs := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = 0.055; cs.shape = s; b.add_child(cs); b.add_child(raw(gun)); Game.world.add_child(b); b.global_position = from; b.reset_physics_interpolation(); b.linear_velocity = dir * 17.0 + (who.vel() if who is Player else Vector3.ZERO) * 0.7; b.angular_velocity = Fx.rv(9.0); b.angular_damp = 1.5
	for r in _skip(who): PhysicsServer3D.body_add_collision_exception(b.get_rid(), r)
	throws.append([b, gun, 2.7, who])
	if gun == "molotov": b.body_entered.connect(_burst.bind(b))
	if Game.audio: Game.audio.at("whoosh", from)
	if who == Game.player and Game.law: Game.law.crime("shots", from)
func _burst(_o: Node, b: RigidBody3D) -> void:
	for q in throws:
		if q[0] == b: q[2] = minf(q[2], 0.0)
func _launch(who: Object, from: Vector3, d: Vector3) -> void: var m := raw("rocket"); Game.world.add_child(m); m.global_transform = Transform3D(Basis.looking_at(-d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT), from); m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; rockets.append([m, d, 0.0, who, _skip(who)])
func _process(dt: float) -> void:
	for i in range(rockets.size() - 1, -1, -1):
		var r: Array = rockets[i]; var m: MeshInstance3D = r[0]; var a := m.global_position; r[2] += dt; var v: Vector3 = (r[1] as Vector3) * minf(24.0 + r[2] * 130.0, 78.0); var b := a + v * dt; var h := Game.ray(a, b, ALL & ~16, r[4])
		for k in 2: Game.fx.emit(a.lerp(b, k * 0.5) - r[1] * 0.3, Fx.rv(0.4), randf_range(0.9, 1.6), 0.22, 1.5, randi() % 3, Fx.SMOKE, Color(0.75, 0.75, 0.75, 0.5), 1.0, 1.0)
		if Game.fx: Game.fx.emit(a - r[1] * 0.3, Vector3.ZERO, 0.07, 0.35, 0.5, 9, Fx.GLOW, Color(1, 0.7, 0.35), 3.0)
		if h.size() or r[2] > 6.0 or b.y < -0.2:
			m.queue_free(); rockets.remove_at(i)
			if Game.fx: Game.fx.explosion(h.position - r[1] * 0.2 if h.size() else b, 7.5, 520.0, r[3])
		else: m.global_position = b
	for i in range(throws.size() - 1, -1, -1):
		var q: Array = throws[i]; var b: RigidBody3D = q[0]; q[2] -= dt
		if q[1] == "molotov" and Game.fx and randf() < dt * 40.0: Game.fx.emit(b.global_position + b.global_basis.y * 0.16, Vector3(0, 0.6, 0), 0.3, 0.14, 0.2, 6, Fx.FIRE, Color(0.05, 0.05, 0.05, 0.9), 2.4)
		if q[2] <= 0.0 or b.global_position.y < -3.0:
			var p := b.global_position; b.queue_free(); throws.remove_at(i)
			if p.y < -0.3: Game.fx.splash(Vector3(p.x, 0, p.z), 1.6)
			elif q[1] == "molotov": _flames(p, q[3])
			elif Game.fx: Game.fx.explosion(p, 7.0, 400.0, q[3])
	_t -= dt
	if _t <= 0.0: _t = 0.1; _pick()
	for k in picks: if k.spin and k.node.visible: k.node.get_child(0).rotation.y += dt * 1.3
func _flames(p: Vector3, by: Object) -> void:
	if Game.fx: var y: float = Game.fx.floor_y(p); Game.fx.fire_pool(Vector3(p.x, y, p.z), 2.3, 8.0, by); Game.fx.glass(p, Vector3.ZERO); Game.fx.light(p + Vector3.UP, Color(1, 0.5, 0.2), 5.0, 12.0, 0.4)
	if Game.audio: Game.audio.at("fire", p)
	scorch(p, 2.4, 22.0, by)
func scorch(p: Vector3, r: float, dmg: float, by: Object) -> void:
	for q in Game.crowd.peds.duplicate():
		if q.state == Ped.DEAD or q.global_position.distance_to(p) > r: continue
		q.damage(dmg, q.chest(), Vector3.ZERO, by, "fire")
		if q.state != Ped.DEAD: q.scare(p, 1.5)
	if Game.player.on_foot() and Game.player.global_position.distance_to(p) < r: Game.player.damage(dmg * 0.5, p, Vector3.ZERO, by, "fire")
	for v in Vehicle.live: if v.global_position.distance_to(p) < r + 1.4: v.damage(dmg * 1.8, Vector3.INF, Vector3.ZERO, by)
	if Game.crowd: Game.crowd.alarm(p, 14.0)
func blast(p: Vector3, rad: float, dmg: float, by: Object, source: Object = null) -> void:
	var R := rad * 1.25; var o := p + Vector3(0, 0.35, 0); if Game.rooms: Game.rooms.shake(p, rad * 1.1, Vector3.ZERO, by)
	for q: Ped in Game.crowd.peds.duplicate():
		var d := q.chest() - p; var l := d.length()
		if q.state == Ped.DEAD or q.state == Ped.RIDE or l > R or (l > 2.2 and Game.ray(o, q.chest(), 1).size()): continue
		var k := 1.0 - l / R; q.damage(dmg * k * 0.9, q.chest(), (d.normalized() + Vector3.UP * 0.75) * (3.5 + 9.5 * k), by, "blast")
	var P: Player = Game.player
	if P and P.on_foot():
		var d := P.eye() - p; var l := d.length()
		if l < R and (l < 2.2 or Game.ray(o, P.eye(), 1).is_empty()): var k := 1.0 - l / R; P.damage(dmg * k * 0.42, p, (d.normalized() + Vector3.UP * 0.6) * (3.0 + 8.0 * k), by, "blast")
	for v in Vehicle.live.duplicate():
		if v == source or v.mode == Vehicle.OFF: continue
		var c: Vector3 = v.global_transform * Vector3(0, 0.6, v.mid_z()); var l: float = maxf(c.distance_to(p) - v.half().y * 0.6, 0.0)
		if l > R: continue
		var k := 1.0 - l / R; var d := (c - p).normalized()
		if v.mode != Vehicle.PHYS: v.set_mode_(Vehicle.PHYS, v.linear_velocity)
		v.sleeping = false; v.damage(dmg * k * 1.9, p, d, by, true); v.linear_velocity += (d + Vector3.UP * 0.55) * 7.5 * k * clampf(1500.0 / v.mass, 0.25, 1.6); v.angular_velocity += Fx.rv(2.2) * k
		if v.brain is RoadCar: v.brain.bumped(9.0 * k, by == P)
	for q in get_tree().get_nodes_in_group("blast"):
		if q != source: var l: float = (q.global_position + Vector3(0, 1, 0)).distance_to(p) - 1.2; if l < R: q.hurt(dmg * (1.0 - maxf(l, 0.0) / R), p, by)
	for d in Game.crowd.dolls:
		for b: RigidBody3D in d.parts:
			var v := b.global_position - p
			if v.length() < R: b.linear_velocity += (v.normalized() + Vector3.UP * 0.5) * 9.0 * (1.0 - v.length() / R)
	for b in (Game.fx.parts if Game.fx else []):
		if is_instance_valid(b):
			var v: Vector3 = b.global_position - p
			if v.length() < R: b.linear_velocity += (v.normalized() + Vector3.UP) * 6.0 * (1.0 - v.length() / R)
	Game.world.props.blast(p, rad * 0.85, 9.5); Game.crowd.alarm(p, 70.0, 1.7)
	if Game.traffic: Game.traffic.panic(p, 60.0)
	if by == P and Game.law: Game.law.crime("blast", p)
# ------------------------------------------------------------------ things on the ground
## data depends on kind: weapon -> ammo; cash -> amount; medkit, vest -> nothing. `take` replaces the default effect.
func pickup(kind: String, p: Vector3, data = null, life := 90.0, take := Callable(), spin := false, glow := Color(0.95, 0.78, 0.35)) -> Dictionary:
	var n := Node3D.new(); var m := raw(kind); n.add_child(m); add_child(n); n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; var K := mesh_of(kind).meta; var gun := INFO.has(kind); var h := Game.ray(p + Vector3(0, 0.5, 0), p - Vector3(0, 6, 0), 1); var y: float = h.position.y if h.size() else p.y; n.position = Vector3(p.x, y, p.z)
	if gun and not spin: m.rotation = Vector3(0, randf() * TAU, PI * 0.5); m.position.y = 0.03
	elif gun: m.position.y = 0.62; m.rotation.z = 0.0
	else: m.position.y = (0.55 - float(K.lo[1])) if spin else -float(K.lo[1]) + 0.01
	var g := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2.ONE * 1.1; g.mesh = q; g.material_override = ring; g.set_instance_shader_parameter("tint", glow); g.position.y = 0.03; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(g); var d := {node = n, kind = kind, data = data, life = life, take = take, spin = spin, t = 0.0, gone = 0.0}; picks.append(d); return d
func remove_pick(d: Dictionary) -> void: if picks.has(d): d.node.queue_free(); picks.erase(d)
func drop(gun: String, p: Vector3, ammo: int) -> void:
	if gun != "fist" and INFO.has(gun): pickup(gun, p + Vector3(randf_range(-0.5, 0.5), 0, randf_range(-0.5, 0.5)), maxi(ammo, 1))
	_trim()
func drop_cash(p: Vector3, n: int) -> void: pickup("cash", p + Vector3(randf_range(-0.6, 0.6), 0, randf_range(-0.6, 0.6)), n, 90.0, Callable(), false, Color(0.45, 0.95, 0.55)); _trim()
func _trim() -> void:
	var l := picks.filter(func(x): return x.life < 1000.0)
	if l.size() > 24: remove_pick(l[0])
func _pick() -> void:
	var P: Player = Game.player
	if P == null: return
	var p := P.global_position
	for i in range(picks.size() - 1, -1, -1):
		var d: Dictionary = picks[i]; d.t += 0.1; var q: Vector3 = d.node.position; var far := q.distance_squared_to(p); d.node.visible = far < 4900.0 and d.gone <= 0.0
		if d.gone > 0.0: d.gone -= 0.1; continue
		if d.life < 1000.0:
			d.life -= 0.1
			if d.life <= 0.0: remove_pick(d); continue
		if far > 2.0 or not P.on_foot() or d.t < 0.6 or absf(q.y - p.y) > 1.3: continue
		var ok := true
		if (d.take as Callable).is_valid(): ok = d.take.call(d)
		else: ok = _gain(d)
		if ok:
			if Game.audio: Game.audio.ui("pickup")
			if d.life < 1000.0: remove_pick(d)
			else: d.gone = d.life; d.node.visible = false
func _gain(d: Dictionary) -> bool:
	var P: Player = Game.player; var k: String = d.kind; var say := ""
	if INFO.has(k):
		var had := P.guns.has(k); var I: Dictionary = INFO[k]
		if I.kind == "melee" and had: return false
		if had and P.guns[k].ammo >= int(I.get("max", 300)): return false
		P.give_gun(k, int(d.data) if d.data != null else -1, had); say = I.label if not had else "%s  +%d" % [I.label, int(d.data) if d.data != null else 0]
	else:
		match k:
			"cash":
				if Game.econ: Game.econ.earn(int(d.data), "Found")
				return true
			"medkit":
				if P.hp >= P.max_hp: return false
				P.hp = minf(P.hp + 60.0, P.max_hp); say = "First aid"
			"vest":
				if P.armor >= 100.0: return false
				P.armor = 100.0; say = "Body armour"
	if Game.hud and say: Game.hud.toast(say)
	return true
