class_name Rig extends Node3D
## An animated person. Movement comes from the motion core (Moves.core, native/motion.cpp): whole recorded walks, starts, stops and
## turns are searched for the moment that fits best, feet stay where they were put down, every change carries its momentum along.
## Whole-body clips play on the same core; an upper layer takes over spine, arms and head (aiming, phoning) while the legs go on.
## Without the core (library missing) a plain animation player does the same job with fewer means.
const SOLE := 0.025
const UPPER := [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
static var lib: AnimationLibrary
static var info: Dictionary
static var skel: Dictionary
static var ways: Dictionary
var core: Object; var k := -1; var held := false; var strike := 0; var off := Vector3.ZERO; var stands := false; var stood := false; var melting := false; var firm := true; var firm_ := true
## clips without ground under the feet: nothing is planted there
const LOOSE := ["sit", "sit_b", "sit_phone", "drive", "wheel", "ride", "bike", "bars", "get_in", "get_in_r", "get_out", "get_out_r", "jack_v", "jack_a", "swim", "tread", "ladder", "climb", "jump", "leap", "fall", "roll", "lie_back", "lie_hurt", "crawl", "up_back", "up_front", "hop", "hop_b", "hop_run", "hop_run_b", "hop_far", "hop_turn", "vault", "ledge", "m_freefall", "m_roll", "m_climb-ladder", "m_swim-fwd", "m_swim-idle"]
var sk: Skeleton3D; var ap: AnimationPlayer; var mi: MeshInstance3D; var sh: MeshInstance3D; var mod: RigMod; var meshes := []; var lod := -1; var female := false; var look := {}; var clip := ""; var pace := 1.0; var fine := false; var fist := 0.0; var grips := 0; var gripping := ""; var palms := [0, 0, 0]; var tick := 0; var acc := 0.0; var parts := []; var life: Face; var faces_ := false
static func setup() -> void:
	if lib: return
	lib = load("res://art/people/anims.res"); info = lib.get_meta("info"); skel = lib.get_meta("skel"); ways = lib.get_meta("ways", {}); info["move"] = [0.0, 0.0, 1.0, 1.0, true, 0.0, 0.0]
	if Moves.setup():
		for i in Moves.list.size():
			var c: Dictionary = Moves.list[i]
			if not info.has(c.name): info[c.name] = [float(c.get("speed", 0.0)), float(c.get("dir", 0.0)), 1.0, Moves.core.length(i), int(c.get("loop", 0)) == 1, float(c.get("hit", 0.0)), float(c.get("reach", 0.0))]
## Long coats, skirts and dresses hang on four bones of their own (dev/import_people.gd, _drape): the front of the cloth is pushed by the leg
## that swings forward, the back by the one that swings back, and both fall back a little later than the leg
const HEMS := ["hem_fl", "hem_fr", "hem_bl", "hem_br"]; const HEM := 61
var drapes := false; var hem_ := [0.0, 0.0, 0.0, 0.0]; var hang_ := []
func drape(dt: float) -> void:
	if hang_.is_empty():
		for h in 2: var r := (sk.get_bone_rest(26 + 4 * h).origin).normalized(); hang_.append([r, atan2(r.z, -r.y), asin(clampf(r.x, -1.0, 1.0))])
	for h in 2:
		var d: Vector3 = sk.get_bone_pose_rotation(25 + 4 * h) * (hang_[h][0] as Vector3); var p := wrapf(atan2(d.z, -d.y) - float(hang_[h][1]), -PI, PI); var s := asin(clampf(d.x, -1.0, 1.0)) - float(hang_[h][2])
		var f := p if p > 0.0 else p * 0.30; var b := p if p < 0.0 else p * lerpf(0.30, 1.0, smoothstep(0.65, 1.25, p)); var g := 1.0 - exp(-dt * 7.0)
		hem_[h] = maxf(f, lerpf(hem_[h], f, g)); hem_[2 + h] = minf(b, lerpf(hem_[2 + h], b, g)) if p < 0.9 else b; var o := Quaternion(Vector3.BACK, s)
		sk.set_bone_pose_rotation(HEM + h, Quaternion(Vector3.RIGHT, -float(hem_[h])) * o); sk.set_bone_pose_rotation(HEM + 2 + h, Quaternion(Vector3.RIGHT, -float(hem_[2 + h])) * o)
static func skeleton(fem: bool) -> Skeleton3D:
	var s := Skeleton3D.new(); var P: Array = skel.f if fem else skel.m; var n: Array = skel.names
	var X: Array = Moves.bones.extra; var c := 5 if fem else 2; var at := []; var N := n.size()
	for i in N: s.add_bone(n[i]); at.append(Vector3(P[i][0], P[i][1], P[i][2]))
	for x in X: s.add_bone(x[0]); at.append(Vector3(x[c], x[c + 1], x[c + 2]))
	for i in N:
		var pa := int(skel.parents[i]); var o: Vector3 = at[i]
		if i == 11 or i == 20: pa = 35 if i == 11 else 49          # the thumb hangs on its ball
		if pa >= 0: s.set_bone_parent(i, pa); o -= at[pa]
		s.set_bone_rest(i, Transform3D(Basis.from_scale(Vector3.ONE * ((1.05 if fem else 1.07) if i == 5 else 1.0)), o))          # heads a touch larger than life: from behind the shoulder they looked small
	for i in X.size(): var pa := int(X[i][1]); s.set_bone_parent(N + i, pa); s.set_bone_rest(N + i, Transform3D(Basis(), at[N + i] - at[pa]))
	for i in 4: s.add_bone(HEMS[i]); s.set_bone_parent(N + X.size() + i, 0); s.set_bone_rest(N + X.size() + i, Transform3D(Basis(), at[25 + 4 * (i % 2)] - at[0]))
	s.reset_bone_poses()
	for i in 30:          # hands at rest, also on people who never come near
		var q := 15 * 4 + (i % 15) * 4; var b: int = [35, 11, 36, 12, 13, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46][i % 15]; var r := Quaternion(Moves.bones.q[q], Moves.bones.q[q + 1], Moves.bones.q[q + 2], Moves.bones.q[q + 3]).normalized(); s.set_bone_pose_rotation(b if i < 15 else (b + 9 if b < 33 else b + 14), r if i < 15 else Quaternion(r.x, -r.y, -r.z, r.w))
	s.motion_scale = P[0][1] / skel.m[0][1]; return s
static var _skins := {}
static func skin(fem: bool) -> Skin:
	if not _skins.has(fem):
		var k := Skin.new(); var P: Array = skel.f if fem else skel.m
		for i in P.size(): k.add_bind(i, Transform3D(Basis(), -Vector3(P[i][0], P[i][1], P[i][2])))
		var c := 5 if fem else 2; var X: Array = Moves.bones.extra
		for i in X.size(): k.add_bind(P.size() + i, Transform3D(Basis(), -Vector3(X[i][c], X[i][c + 1], X[i][c + 2])))
		for i in 4: var h: Array = P[25 + 4 * (i % 2)]; k.add_bind(P.size() + X.size() + i, Transform3D(Basis(), -Vector3(h[0], h[1], h[2])))
		_skins[fem] = k
	return _skins[fem]
## look = {parts: [...], col: [skin, hair, top, bot, ext]}; faces = blend shapes for close-ups
func _init(lk := {}, faces := false) -> void:
	setup(); faces_ = faces; fine = faces; core = Moves.core
	if core: k = core.add(false); if k < 0: core = null
	if core: physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF          # moved picture by picture, not tick by tick
	if lk.size(): dress(lk)
func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and core and k >= 0: core.drop(k); k = -1
func dress(lk: Dictionary) -> void:
	look = lk; parts = lk.parts; var fem := false; fine = faces_ or lk.get("face", false)
	if wounds.size() and mi: heal()
	for p in parts: if float(PeopleLib.part(p).meta.get("sex", 1.0)) < 0.5: fem = true
	if SHADE == null: SHADE = ShaderMaterial.new(); SHADE.shader = load("res://shaders/shade.gdshader")
	if sk == null or fem != female:
		if sk: sk.queue_free(); remove_child(sk)
		female = fem; sk = skeleton(fem); sk.name = "Skel"; sk.position.y = SOLE; sk.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL if false else Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE; add_child(sk); mi = MeshInstance3D.new(); mi.name = "Body"; mi.skin = skin(fem); sk.add_child(mi); mi.skeleton = NodePath(".."); mi.custom_aabb = AABB(Vector3(-1.1, -0.9, -1.1), Vector3(2.2, 3.0, 2.2)); mi.layers = 1 | 4; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sh = MeshInstance3D.new(); sh.name = "Shade"; sh.skin = mi.skin; sk.add_child(sh); sh.skeleton = NodePath(".."); sh.custom_aabb = mi.custom_aabb; sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; sh.material_override = SHADE
		if core: core.sex(k, fem)
		else:
			if ap == null: ap = AnimationPlayer.new(); ap.add_animation_library("", lib); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.playback_default_blend_time = 0.22; add_child(ap)
			ap.root_node = NodePath("..")
		if mod and mod.core == null: mod = null
		if clip and clip != "move": var c := clip; clip = ""; play(c, 0.0)
	if life: life.said = Vector2(9, 9); life.lid = -1.0; life.base.clear(); life.push.clear()
	meshes = PeopleLib.compose(parts, fine); drapes = meshes[0].has_meta("skirt"); hang_ = []; var l := maxi(lod, 0); lod = -1; set_lod(l); var ns := ["i_skin", "i_hair", "i_top", "i_bot", "i_ext"]
	for i in mini(lk.col.size(), 5): if lk.col[i] is Color or str(lk.col[i]) != "": mi.set_instance_shader_parameter(ns[i], Color(lk.col[i]))
	bear()
func set_lod(l: int) -> void:
	l = clampi(l, 0, 2) if l < 3 else (3 if meshes.size() > 3 else 0)          # 3 = every detail, for close-ups of the leading characters
	if l != lod: lod = l; mi.mesh = meshes[l]; sh.mesh = meshes[2 if l == 1 else 1]; sh.visible = l != 2          # the shadow comes from a lighter body: full detail in the shadow map cost more than everything else together
## Nobody to be seen, but the shadow stays (camera inside the head)
func ghost(on: bool) -> void: mi.visible = not on
## Detail for a distance (already corrected for the lens in use). Leading characters have a level of their own for portraits
static var portraits := true
static var SHADE: ShaderMaterial = null
func near(d: float, far := 11.0, gone := 30.0) -> void: set_lod(3 if fine and portraits and d < (1.75 if lod == 3 else 1.60) else (0 if d < far else (1 if d < gone else 2)))
func mood(e: String, v: float, secs := 0.0) -> void:
	if fine: _alive().mood(e, v, secs)
func feel(c: String, hears := false) -> void:
	if fine: _alive().feel(c, hears)
func _alive() -> Face:
	if life == null: life = Face.new(self)
	return life
func play(c: String, fade := 0.22, speed := 1.0, restart := false) -> void:
	if core == null and not lib.has_animation(c): c = "listen" if c.begins_with("hear") else ("talk_c" if c.begins_with("talk") else ("walk" if speed_of(c) > 0.3 else "idle"))
	pace = speed * float(info[c][2])
	if core: held = false; clip = c; firm = not c in LOOSE; core.play(k, Moves.id[c], fade, pace, restart); return
	if c == clip and not restart: return
	var ph := -1.0
	if not restart and clip in GAIT and c in GAIT and ap.current_animation_length > 0.1: ph = ap.current_animation_position / ap.current_animation_length
	clip = c; ap.play(c, fade, 1.0)
	if restart: ap.seek(0.0)
	elif ph >= 0.0: ap.seek(ph * ap.current_animation_length)                    # every gait starts on the left foot, so they change into each other in step
## A clip from the moment between a and b (its seconds) that fits the present pose best; mirror -1 = whichever side fits. Returns that moment
func cue(c: String, a: float, b: float, fade := 0.18, speed := 1.0, mirror := -1) -> float:
	held = false; clip = c; pace = speed; firm = not c in LOOSE; return core.cue(k, Moves.id[c], a, b, mirror, fade, speed)
## Playback rate so that feet match a ground speed (m/s)
func stride(c: String, v: float, fade := 0.22) -> void:
	play(c, fade); var s := float(info[c][0]) * sk.motion_scale; pace = float(info[c][2]) * (clampf(v / s, 0.55, 1.75) if s > 0.1 else 1.0)
	if core: core.pace(k, pace)
## Free movement: from now on the core looks for the recorded moment that fits what drive() and state() say. style = Moves.MEN, ...
var own := 0
func roam(style: int, fade := 0.25) -> void:
	held = false; clip = "move"; pace = 1.0; firm = true; core.roam(k, style | (own if style & Moves.MEN else 0), fade)          # men and women have ways of standing of their own
## One physics step of movement: wished velocity and facing -> what a body can really do. Returns velocity x, z, facing, turning speed
func drive(dt: float, v: Vector3, facing: float) -> Vector4: return core.drive(k, dt, v.x, v.z, facing, 0.0, 0.0)
## What became of it after collisions
func state(v: Vector3, y: float) -> void: core.state(k, v, y)
## Where the body stands in the picture about to be drawn (before advance). The figure may be a hand's breadth ahead or behind: feet do not slide
func stand(p: Vector3, y: float, v: Vector3) -> void: stands = true; core.body(k, p, y, v)
## Somebody new, or put somewhere else: the next place given counts at once, with nothing left of the steps before
func anew() -> void: if core: core.body(k, Vector3(1e5, 0.0, 1e5), 0.0, Vector3.ZERO)
static func length(c: String) -> float: return float(info[c][3])
static func speed_of(c: String) -> float: return float(info[c][0])
const GAIT := ["walk", "walk_f", "walk_b", "walk_c", "walk_quick", "walk_old", "walk_drunk", "walk_hurt", "walk_phone", "gutwalk", "jog", "run", "sprint", "back", "left", "right", "sneak"]
## Seconds until a blow lands, and how far in front of the hips
static func hit_at(c: String) -> float: return float(info[c][5])
static func reach(c: String) -> float: return float(info[c][6])
## How far a clip has carried the person after t seconds of the recording: x to the left, y ahead
static func way_at(c: String, t_: float) -> Vector2:
	if not ways.has(c):
		if Moves.core and Moves.id.has(c): var q: Vector3 = Moves.core.way(Moves.id[c], t_); return Vector2(q.x, q.y)
		return Vector2.ZERO
	var w: PackedVector2Array = ways[c]; var x := clampf(t_ * 30.0, 0.0, w.size() - 1.0); var i := int(x); return w[i].lerp(w[mini(i + 1, w.size() - 1)], x - i)
## The step the clip takes between two moments (seconds of real time since it began), in world space for somebody facing y
func way_step(c: String, t0: float, t1: float, y: float) -> Vector3:
	var k := float(info[c][2]); var d := way_at(c, t1 * k) - way_at(c, t0 * k); return Basis(Vector3.UP, y) * Vector3(d.x, 0, d.y) * sk.motion_scale
## Holds the picture for an instant when a blow lands
var stop_t := 0.0
func stop(t: float) -> void: stop_t = maxf(stop_t, t)
func done() -> bool:
	if core: return held or core.done(k)
	return not ap.is_playing() or (not info[clip][4] and ap.current_animation_position >= ap.current_animation_length - 0.02)
func seek(t: float) -> void:
	if core: core.seek(k, t)
	else: ap.seek(t, true)
## Nothing moves the bones any more: somebody else (a falling body) has them now
func halt(c := "lie_back") -> void:
	held = true; clip = c
	if life: life.rest()
	if ap: ap.stop(true)
## The pose of this moment at once
func pose() -> void:
	if core: held = false; core.step(k, 0.0, sk)
	else: ap.advance(0.0)
	if drapes: drape(1.0)
## 0..1 through a clip that is under way
func along() -> float:
	if core: return core.time(k) / maxf(core.length(core.clip(k)), 0.01)
	return ap.current_animation_position / maxf(ap.current_animation_length, 0.1)
func upper() -> RigMod:
	if mod == null:
		mod = RigMod.new(); mod.rig = self; mod.core = core; mod.k = k
		if core: add_child(mod, false, Node.INTERNAL_MODE_BACK)
		else: sk.add_child(mod); mod.build()
	return mod
## every = animate on every n-th call only (distant people)
func advance(dt: float, every := 1) -> void:
	if core: _advance(dt, every); return
	if stop_t > 0.0: stop_t -= dt; if mod: mod.spring(dt); return
	acc += dt; tick += 1
	if wounds.size(): _bleed(dt)
	if tick % every: return
	var d := acc; acc = 0.0; ap.advance(d * pace)
	if mod: mod.step(d)
	if drapes: drape(d)
func _advance(dt: float, every: int) -> void:
	var frozen := stop_t > 0.0; stop_t -= dt; acc += dt; tick += 1
	if wounds.size(): _bleed(dt)
	if held: stands = false; return
	if tick % every: return
	var d := minf(acc, 0.12); acc = 0.0
	if stands != stood:
		stood = stands
		if not stands: core.body(k, Vector3.ZERO, 0.0, Vector3.ZERO); core.put(k, Moves.BANK, 0.0); core.put(k, Moves.PITCH, 0.0)
	core.put(k, Moves.RATE, 0.0 if frozen else 1.0)
	if (firm and stands) != firm_: firm_ = firm and stands; core.put(k, Moves.LOCKS, 1.0 if firm_ else 0.0)
	if mod: mod.step(d)
	_palms(); var q: Vector4 = core.step(k, d, sk); strike |= int(q.w)
	if drapes: drape(d)
	if stands: off = Vector3(q.x, 0.0, q.y); position.x = q.x; position.z = q.y; rotation = Vector3(0.0, q.z, 0.0)
	stands = false
	if fine and (lod == 0 or lod == 3): _alive().step(d)
func let_go() -> void:
	grips = maxi(grips - 1, 0); if grips == 0: gripping = ""
const WHEEL := ["drive", "wheel", "bike", "bars", "ladder", "m_climb-ladder"]
const CUP := ["aim", "aimp", "shoot"]
## What the fingers do: fists, round the thing that is held, round a steering wheel; otherwise what the clip says. Only near people move every finger
var grasp := ["", ""]          # what the left and the right hand close round, apart from weapons: names of finger poses
func _palms() -> void:
	var l := 0; var r := 0; var up := mod.clip if mod and mod.want > 0.5 else ""
	if fist > 0.5: l = Moves.palm.fist; r = l
	elif up == "" and clip in WHEEL: l = Moves.palm.wheel; r = l
	if gripping != "":
		r = Moves.palm.get(gripping + "_r", 0)
		if up in CUP: l = Moves.palm.cup
		elif up in RigMod.HOLDS and mod.ik_on: l = Moves.palm.get(gripping + "_l", 0)
	if grasp[0] != "" and l == 0: l = Moves.palm.get(grasp[0], 0)
	if grasp[1] != "" and r == 0: r = Moves.palm.get(grasp[1], 0)
	if l != palms[0]: palms[0] = l; core.put(k, Moves.LHAND, l)
	if r != palms[1]: palms[1] = r; core.put(k, Moves.RHAND, r)
	var f := 1 if lod == 0 or lod == 3 or tick & 15 == 0 else 0
	if f != palms[2]: palms[2] = f; core.put(k, Moves.FINE, f)
## How somebody carries himself: the same recorded steps look different on everybody. Hips, width of the steps, back, shoulders, arms
func bear() -> void:
	if core == null: return
	var r := RandomNumberGenerator.new(); r.seed = int(look.get("seed", 1)) * 7 + 3; var f: bool = look.get("sex", 1) == 0; var o: bool = look.get("old", false); var b := {}
	b[Moves.SWAY] = r.randf_range(1.35, 1.85) if f else r.randf_range(0.75, 1.15); b[Moves.NARROW] = r.randf_range(0.016, 0.034) if f else r.randf_range(-0.016, 0.010); b[Moves.CHEST] = r.randf_range(-0.05, 0.03) if f else r.randf_range(-0.05, 0.08); b[Moves.HEAD] = r.randf_range(-0.05, 0.08); b[Moves.SHOULD] = r.randf_range(-0.05, 0.07)
	b[Moves.SWING] = r.randf_range(0.70, 1.15); b[Moves.ABD] = r.randf_range(-0.09, -0.04) if f else r.randf_range(-0.04, 0.07); b[Moves.ELBOW] = r.randf_range(0.02, 0.24) if f else r.randf_range(-0.04, 0.14)
	if o: b[Moves.SWAY] = 0.8; b[Moves.NARROW] = -0.018; b[Moves.CHEST] = r.randf_range(0.16, 0.30); b[Moves.HEAD] = r.randf_range(-0.22, -0.08); b[Moves.SHOULD] = 0.12; b[Moves.SWING] = r.randf_range(0.45, 0.7); b[Moves.ELBOW] = r.randf_range(0.15, 0.35)
	if look.get("kind", "") in ["jude", "wren"]: b[Moves.CHEST] = -0.065; b[Moves.SWING] = 0.95; b[Moves.HEAD] = 0.035
	own = Moves.WOMEN if f else Moves.HE
	b[Moves.LIFE] = 4.5 if look.get("kind", "") in ["jude", "wren"] else 1.6
	for i: int in b: core.put(k, i, b[i])
func bone(n: String) -> Transform3D: return sk.global_transform * sk.get_bone_global_pose(sk.find_bone(n))
static var gore := true
func fx(wet := 0.0, blood := 0.0, burnt := 0.0, flash := 0.0) -> void: mi.set_instance_shader_parameter("i_fx", Vector4(wet, blood if gore else 0.0, burnt, flash))
## Wounds stay where they were struck: the hit is carried back to the body at rest and drawn there. kind: 0 blood, 1 bullet, 2 bruise, 3 cut
const GIRTH := {"pelvis": 0.13, "spine1": 0.12, "spine2": 0.12, "spine3": 0.13, "neck": 0.055, "head": 0.085, "jaw": 0.06, "clav_l": 0.07, "clav_r": 0.07, "uarm_l": 0.05, "uarm_r": 0.05, "farm_l": 0.04, "farm_r": 0.04, "hand_l": 0.03, "hand_r": 0.03, "thigh_l": 0.08, "thigh_r": 0.08, "calf_l": 0.055, "calf_r": 0.055, "foot_l": 0.05, "foot_r": 0.05}
var wounds: Array[Dictionary] = []
func wound_at(p: Vector3, r: float, kind := 0, secs := 2.5) -> String:
	var lp := sk.global_transform.affine_inverse() * p; var best := ""; var bd := 9.0; var bi := 0; var on := Vector3.ZERO
	for n: String in GIRTH:
		var i := sk.find_bone(n)
		if i < 0: continue
		var a := sk.get_bone_global_pose(i).origin; var b := a; var c := sk.get_bone_children(i)
		if c.size(): b = sk.get_bone_global_pose(c[0]).origin
		elif n == "head": b = a + sk.get_bone_global_pose(i).basis.y * 0.16
		var q := Geometry3D.get_closest_point_to_segment(lp, a, b); var d := q.distance_to(lp) - float(GIRTH[n]) * 0.6
		if d < bd: bd = d; best = n; bi = i; on = q
	var away := lp - on; if away.length() < 0.01: away = Vector3(0, 0, 1)
	var t := sk.get_bone_global_rest(bi) * sk.get_bone_global_pose(bi).affine_inverse(); _open(_surface(t * on, (t.basis * away).normalized(), GIRTH[best]), best, r, kind, secs); return best
## The same with the place given in the bone's own space
func wound(bone_: String, at: Vector3, r: float, kind := 0, secs := 2.5) -> void:
	var t := sk.get_bone_global_rest(sk.find_bone(bone_)); var o := t * Vector3(0.0, at.y, 0.02 if bone_ in ["head", "jaw"] else 0.0); var d := t * at - o; _open(_surface(o, d.normalized() if d.length() > 0.005 else Vector3.BACK, GIRTH.get(bone_, 0.08)), bone_, r, kind, secs)
## Where skin or cloth really is, looking from outside along d towards the bone at o (body at rest)
func _surface(o: Vector3, d: Vector3, g: float) -> Vector3:
	var out := g * 1.6 + 0.05
	if meshes.size() and meshes[0].has_meta("shell"):
		var h: Dictionary = (meshes[0].get_meta("shell") as TriangleMesh).intersect_ray(o + d * out, -d)
		if h.size() and (h.position - o).dot(d) > 0.004: return h.position
	return o + d * g
func _open(p: Vector3, bone_: String, r: float, kind: int, secs: float) -> void:
	if not gore: return
	var most := 0.068 if bone_ in ["head", "jaw", "neck"] else 0.15; r = minf(r, most)
	for w in wounds:
		if w.k == kind and (w.p as Vector3).distance_to(p) < (0.07 if kind != 1 else 0.02): w.to = minf(maxf(w.to, r) * 1.14, most); w.v = maxf((w.to - w.r) / secs, 0.01); return
	if wounds.size() >= 4: wounds.remove_at(0)
	wounds.append({p = p, r = 0.012, to = r, v = r / maxf(secs, 0.05), k = kind}); _bleed(0.0)
func _bleed(dt: float) -> void:
	for i in 4:
		if i >= wounds.size(): continue
		var w := wounds[i]
		if dt > 0.0 and w.r >= w.to: continue
		w.r = minf(w.r + w.v * dt, w.to); mi.set_instance_shader_parameter("i_w%d" % i, Vector4(w.p.x, w.p.y, w.p.z, float(w.k) + w.r))
func heal() -> void:
	wounds.clear()
	for i in 4: mi.set_instance_shader_parameter("i_w%d" % i, Vector4.ZERO)
func face(e: String, v: float) -> void:
	if fine and (lod == 0 or lod == 3): var k := PeopleLib.EXPR.find(e); if k >= 0 and mi.mesh.get_blend_shape_count() > k: mi.set_blend_shape_value(k, v)
## Holds something in a hand: node's own origin becomes the grip, +Z along the fingers' pointing direction when aiming
func hold(n: Node3D, side := "r") -> BoneAttachment3D: var b := BoneAttachment3D.new(); b.bone_name = "hand_" + side; sk.add_child(b); b.add_child(n); return b
