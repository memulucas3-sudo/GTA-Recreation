class_name Rig extends Node3D
## An animated person. The base layer plays whole-body clips; an optional upper layer takes over spine, arms and head
## (aiming, reloading, phoning) while the legs keep walking. Also turns the head towards things and moves the jaw.
const SOLE := 0.025
const UPPER := [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
static var lib: AnimationLibrary
static var info: Dictionary
static var skel: Dictionary
static var ways: Dictionary
var sk: Skeleton3D; var ap: AnimationPlayer; var mi: MeshInstance3D; var mod: RigMod; var meshes := []; var lod := -1; var female := false; var look := {}; var clip := ""; var pace := 1.0; var fine := false; var tick := 0; var acc := 0.0; var parts := []
static func setup() -> void:
	if lib == null: lib = load("res://art/people/anims.res"); info = lib.get_meta("info"); skel = lib.get_meta("skel"); ways = lib.get_meta("ways", {})
static func skeleton(fem: bool) -> Skeleton3D:
	var s := Skeleton3D.new(); var P: Array = skel.f if fem else skel.m; var n: Array = skel.names
	for i in n.size(): s.add_bone(n[i])
	for i in n.size():
		var pa := int(skel.parents[i]); var o := Vector3(P[i][0], P[i][1], P[i][2])
		if pa >= 0: s.set_bone_parent(i, pa); o -= Vector3(P[pa][0], P[pa][1], P[pa][2])
		s.set_bone_rest(i, Transform3D(Basis.from_scale(Vector3.ONE * ((1.05 if fem else 1.07) if i == 5 else 1.0)), o))          # heads a touch larger than life: from behind the shoulder they looked small
	s.reset_bone_poses(); s.motion_scale = P[0][1] / skel.m[0][1]; return s
static var _skins := {}
static func skin(fem: bool) -> Skin:
	if not _skins.has(fem):
		var k := Skin.new(); var P: Array = skel.f if fem else skel.m
		for i in P.size(): k.add_bind(i, Transform3D(Basis(), -Vector3(P[i][0], P[i][1], P[i][2])))
		_skins[fem] = k
	return _skins[fem]
## look = {parts: [...], col: [skin, hair, top, bot, ext]}; faces = blend shapes for close-ups
func _init(lk := {}, faces := false) -> void:
	setup(); fine = faces
	if lk.size(): dress(lk)
func dress(lk: Dictionary) -> void:
	look = lk; parts = lk.parts; var fem := false
	if wounds.size() and mi: heal()
	for p in parts: if float(PeopleLib.part(p).meta.get("sex", 1.0)) < 0.5: fem = true
	if sk == null or fem != female:
		if sk: sk.queue_free(); remove_child(sk)
		female = fem; sk = skeleton(fem); sk.name = "Skel"; sk.position.y = SOLE; sk.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL if false else Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE; add_child(sk); mi = MeshInstance3D.new(); mi.name = "Body"; mi.skin = skin(fem); sk.add_child(mi); mi.skeleton = NodePath(".."); mi.custom_aabb = AABB(Vector3(-1.1, -0.9, -1.1), Vector3(2.2, 3.0, 2.2)); mi.layers = 1 | 4
		if ap == null: ap = AnimationPlayer.new(); ap.add_animation_library("", lib); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.playback_default_blend_time = 0.22; add_child(ap)
		ap.root_node = NodePath(".."); mod = null
		if clip: var c := clip; clip = ""; play(c, 0.0)
	meshes = PeopleLib.compose(parts, fine); var l := maxi(lod, 0); lod = -1; set_lod(l); var ns := ["i_skin", "i_hair", "i_top", "i_bot", "i_ext"]
	for i in mini(lk.col.size(), 5): if lk.col[i] is Color or str(lk.col[i]) != "": mi.set_instance_shader_parameter(ns[i], Color(lk.col[i]))
func set_lod(l: int) -> void:
	l = clampi(l, 0, meshes.size() - 1)
	if l != lod: lod = l; mi.mesh = meshes[l]; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func play(c: String, fade := 0.22, speed := 1.0, restart := false) -> void:
	pace = speed * float(info[c][2])
	if c == clip and not restart: return
	var ph := -1.0
	if not restart and clip in GAIT and c in GAIT and ap.current_animation_length > 0.1: ph = ap.current_animation_position / ap.current_animation_length
	clip = c; ap.play(c, fade, 1.0)
	if restart: ap.seek(0.0)
	elif ph >= 0.0: ap.seek(ph * ap.current_animation_length)                    # every gait starts on the left foot, so they change into each other in step
## Playback rate so that feet match a ground speed (m/s)
func stride(c: String, v: float, fade := 0.22) -> void: play(c, fade); var s := float(info[c][0]) * sk.motion_scale; pace = float(info[c][2]) * (clampf(v / s, 0.55, 1.75) if s > 0.1 else 1.0)
static func length(c: String) -> float: return float(info[c][3])
static func speed_of(c: String) -> float: return float(info[c][0])
const GAIT := ["walk", "walk_f", "walk_b", "walk_c", "walk_quick", "walk_old", "walk_drunk", "walk_hurt", "walk_phone", "gutwalk", "jog", "run", "sprint", "back", "left", "right", "sneak"]
## Seconds until a blow lands, and how far in front of the hips
static func hit_at(c: String) -> float: return float(info[c][5])
static func reach(c: String) -> float: return float(info[c][6])
## How far a clip has carried the person after t seconds of the recording: x to the left, y ahead
static func way_at(c: String, t_: float) -> Vector2:
	if not ways.has(c): return Vector2.ZERO
	var w: PackedVector2Array = ways[c]; var x := clampf(t_ * 30.0, 0.0, w.size() - 1.0); var i := int(x); return w[i].lerp(w[mini(i + 1, w.size() - 1)], x - i)
## The step the clip takes between two moments (seconds of real time since it began), in world space for somebody facing y
func way_step(c: String, t0: float, t1: float, y: float) -> Vector3:
	var k := float(info[c][2]); var d := way_at(c, t1 * k) - way_at(c, t0 * k); return Basis(Vector3.UP, y) * Vector3(d.x, 0, d.y) * sk.motion_scale
## Holds the picture for an instant when a blow lands
var stop_t := 0.0
func stop(t: float) -> void: stop_t = maxf(stop_t, t)
func done() -> bool: return not ap.is_playing() or (not info[clip][4] and ap.current_animation_position >= ap.current_animation_length - 0.02)
func seek(t: float) -> void: ap.seek(t, true)
func upper() -> RigMod:
	if mod == null: mod = RigMod.new(); mod.rig = self; sk.add_child(mod); mod.build()
	return mod
## every = animate on every n-th call only (distant people)
func advance(dt: float, every := 1) -> void:
	if stop_t > 0.0: stop_t -= dt; if mod: mod.spring(dt); return
	acc += dt; tick += 1
	if wounds.size(): _bleed(dt)
	if tick % every: return
	var d := acc; acc = 0.0; ap.advance(d * pace)
	if mod: mod.step(d)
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
	var g := float(GIRTH[best]); var away := lp - on; if away.length() < 0.01: away = Vector3(0, 0, 1)
	wound(best, sk.get_bone_global_pose(bi).affine_inverse() * (on + away.normalized() * g), r, kind, secs); return best
## The same with the place given in the bone's own space
func wound(bone_: String, at: Vector3, r: float, kind := 0, secs := 2.5) -> void:
	if not gore: return
	var p := sk.get_bone_global_rest(sk.find_bone(bone_)) * at; var most := 0.068 if bone_ in ["head", "jaw", "neck"] else 0.15; r = minf(r, most)
	for w in wounds:
		if w.k == kind and (w.p as Vector3).distance_to(p) < 0.07: w.to = minf(maxf(w.to, r) * 1.14, most); w.v = maxf((w.to - w.r) / secs, 0.01); return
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
	if fine and lod == 0: var k := PeopleLib.EXPR.find(e); if k >= 0 and mi.mesh.get_blend_shape_count() > k: mi.set_blend_shape_value(k, v)
## Holds something in a hand: node's own origin becomes the grip, +Z along the fingers' pointing direction when aiming
func hold(n: Node3D, side := "r") -> BoneAttachment3D: var b := BoneAttachment3D.new(); b.bone_name = "hand_" + side; sk.add_child(b); b.add_child(n); return b
