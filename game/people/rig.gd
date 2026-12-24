class_name Rig extends Node3D
## An animated person. The base layer plays whole-body clips; an optional upper layer takes over spine, arms and head
## (aiming, reloading, phoning) while the legs keep walking. Also turns the head towards things and moves the jaw.
const SOLE := 0.025
const UPPER := [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
static var lib: AnimationLibrary
static var info: Dictionary
static var skel: Dictionary
var sk: Skeleton3D; var ap: AnimationPlayer; var mi: MeshInstance3D; var mod: RigMod; var meshes := []; var lod := -1; var female := false; var look := {}; var clip := ""; var pace := 1.0; var fine := false; var tick := 0; var acc := 0.0; var parts := []
static func setup() -> void:
	if lib == null: lib = load("res://art/people/anims.res"); info = lib.get_meta("info"); skel = lib.get_meta("skel")
static func skeleton(fem: bool) -> Skeleton3D:
	var s := Skeleton3D.new(); var P: Array = skel.f if fem else skel.m; var n: Array = skel.names
	for i in n.size(): s.add_bone(n[i])
	for i in n.size():
		var pa := int(skel.parents[i]); var o := Vector3(P[i][0], P[i][1], P[i][2])
		if pa >= 0: s.set_bone_parent(i, pa); o -= Vector3(P[pa][0], P[pa][1], P[pa][2])
		s.set_bone_rest(i, Transform3D(Basis(), o))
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
	if c != clip or restart: clip = c; ap.play(c, fade, 1.0); if restart: ap.seek(0.0)
## Playback rate so that feet match a ground speed (m/s)
func stride(c: String, v: float, fade := 0.22) -> void: play(c, fade); var s := float(info[c][0]) * sk.motion_scale; pace = float(info[c][2]) * (clampf(v / s, 0.55, 1.75) if s > 0.1 else 1.0)
static func length(c: String) -> float: return float(info[c][3])
static func speed_of(c: String) -> float: return float(info[c][0])
func done() -> bool: return not ap.is_playing() or (not info[clip][4] and ap.current_animation_position >= ap.current_animation_length - 0.02)
func seek(t: float) -> void: ap.seek(t, true)
func upper() -> RigMod:
	if mod == null: mod = RigMod.new(); mod.rig = self; sk.add_child(mod); mod.build()
	return mod
## every = animate on every n-th call only (distant people)
func advance(dt: float, every := 1) -> void:
	acc += dt; tick += 1
	if tick % every: return
	var d := acc; acc = 0.0; ap.advance(d * pace)
	if mod: mod.step(d)
func bone(n: String) -> Transform3D: return sk.global_transform * sk.get_bone_global_pose(sk.find_bone(n))
func fx(wet := 0.0, blood := 0.0, burnt := 0.0, flash := 0.0) -> void: mi.set_instance_shader_parameter("i_fx", Vector4(wet, blood, burnt, flash))
func face(e: String, v: float) -> void:
	if fine and lod == 0: var k := PeopleLib.EXPR.find(e); if k >= 0 and mi.mesh.get_blend_shape_count() > k: mi.set_blend_shape_value(k, v)
## Holds something in a hand: node's own origin becomes the grip, +Z along the fingers' pointing direction when aiming
func hold(n: Node3D, side := "r") -> BoneAttachment3D: var b := BoneAttachment3D.new(); b.bone_name = "hand_" + side; sk.add_child(b); b.add_child(n); return b
