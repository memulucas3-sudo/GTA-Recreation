extends Node
## Finds jumps in what is really drawn: hips, head, hands and feet of everybody near the camera, picture by picture, after everything that bends the bones.
## A jump is a step in one picture that fits neither the one before nor the one after.
const BONES := [0, 5, 10, 19, 27, 31]
const NAMES := ["hips", "head", "hand_l", "hand_r", "foot_l", "foot_r"]
const TOO := [0.075, 0.085, 0.20, 0.20, 0.14, 0.14]
var radius := 25.0; var on := false; var seen := {}; var found := {}; var pics := 0; var watched := 0; var log_ := false; var t0 := 0.0
class Track:
	var p := []; var c := []; var u := []; var at := []; var s := []; var o := []; var f := -1
func begin(r: float) -> void: radius = r; on = true; found = {}; seen = {}; pics = 0; watched = 0; t0 = Game.time; process_priority = 900
func _process(_d: float) -> void:
	if not on: return
	pics += 1
	if pics % 30 == 1: _search(get_tree().root)
func _search(n: Node) -> void:
	for c in n.get_children(true):
		if c is Rig:
			if not c.is_in_group("rigs"): c.add_to_group("rigs"); c.sk.skeleton_updated.connect(_drawn.bind(c))
		elif not (c is MeshInstance3D or c is CollisionShape3D): _search(c)
func _who(r: Rig) -> Array:
	var o := r.get_parent(); var n: Node = o
	while n and not (n is Ped or n is Player): n = n.get_parent()
	var st := "?"; var a := ""
	if n is Ped: st = "ped " + String(["walk", "stand", "wait", "talk", "flee", "cower", "fight", "shoot", "chase", "down", "dead", "ride", "scene", "goto", "sit", "surrender", "follow"][n.state] if n.state < 17 else str(n.state)); a = n.act if n.act != "" else n.mo
	elif n is Player: st = "JUDE %d" % n.state; a = n.act if n.act != "" else n.mo
	return [n, st, a, "fall" if n and n.get("ragd") != null else ""]
func _clip(r: Rig) -> String:
	if r.held: return "(" + r.clip + ")"
	return String(Moves.list[int(Moves.core.info(r.k, 0))].name) if r.core else r.clip
func _drawn(r: Rig) -> void:
	if Engine.is_in_physics_frame(): return          # not a picture: the pose is set again before anything is drawn
	if not on or not is_instance_valid(r) or not r.is_inside_tree() or not r.is_visible_in_tree(): return
	var T := r.sk.get_global_transform_interpolated()
	if T.origin.distance_to(Game.cam_pos()) > radius: seen.erase(r.get_instance_id()); return
	var id := r.get_instance_id(); var t: Track = seen.get(id)
	if t == null: t = Track.new(); seen[id] = t
	if t.f == pics: t.p.pop_back(); t.c.pop_back(); t.u.pop_back(); t.at.pop_back(); t.s.pop_back(); t.o.pop_back()          # drawn twice in one picture: the last one counts
	elif t.f != pics - 1: t.p.clear(); t.c.clear(); t.u.clear(); t.at.clear(); t.s.clear(); t.o.clear()
	t.f = pics; watched += 1
	var w := _who(r); var q := []
	if w[0] is Ped and w[0].age < 0.07: seen.erase(id); return          # in the picture somebody is placed the engine still reports the spot before (drawn right, though)
	for b: int in BONES: q.append(T * r.sk.get_bone_global_pose(b).origin)
	t.p.append(q); t.c.append(_clip(r)); t.u.append(r.mod.clip if r.mod and r.mod.want > 0.3 else ""); t.at.append(Game.time - t0); t.s.append("%s %s%s" % [w[1], w[2], (" " + String(w[3])) if w[3] != "" else ""])
	t.o.append([(w[0] as Node3D).get_global_transform_interpolated().origin if w[0] else Vector3.ZERO, r.position, r.rotation.y, (w[0] as Node3D).rotation.y if w[0] else 0.0])
	if t.p.size() < 4: return
	var worst := 0.0; var line := ""; var wi := 0
	for i in BONES.size():
		var a: Vector3 = t.p[1][i] - t.p[0][i]; var b: Vector3 = t.p[2][i] - t.p[1][i]; var c: Vector3 = t.p[3][i] - t.p[2][i]; var j := minf((b - a).length(), (b - c).length())
		if j > float(TOO[i]) and j / float(TOO[i]) > worst: worst = j / float(TOO[i]); wi = i; line = "%s %.0f cm" % [NAMES[i], j * 100.0]
	if worst > 0.0:
		var key := "%s | %s > %s" % [t.s[2], t.c[1], t.c[2]] + (" | %s > %s" % [t.u[1], t.u[2]] if t.u[1] != t.u[2] or t.u[2] != "" else "")
		if t.s[1] != t.s[2]: key = "%s >> " % t.s[1] + key
		if not found.has(key): found[key] = [0, 0.0, "", 0.0]
		found[key][0] += 1
		if worst > float(found[key][1]): found[key][1] = worst; found[key][2] = line; found[key][3] = t.at[2]
		if log_: prints("   ", range(4).map(func(z): return "%s %s" % [t.c[z], ((t.p[z][wi] as Vector3) - (t.p[z][0] as Vector3)).snapped(Vector3.ONE * 0.01)]))
		if log_: prints("  node", range(4).map(func(z): return roundi(rad_to_deg(t.o[z][3]))), "rig", range(4).map(func(z): return roundi(rad_to_deg(t.o[z][2]))), (t.o[2][0] as Vector3).snapped(Vector3.ONE * 0.1), "age %.2f" % float(w[0].age) if w[0] is Ped else "", "dist %.0f" % T.origin.distance_to(Game.cam_pos()), "seen" if Game.cam.is_position_in_frustum(T.origin + Vector3(0, 1, 0)) else "behind")
		if log_: print("   %.2f  %s  %s   (node %.0f cm, rig %.0f cm %.0f deg, node %.0f deg)" % [t.at[2], line, key, (t.o[2][0] as Vector3).distance_to(t.o[1][0]) * 100.0, (t.o[2][1] as Vector3).distance_to(t.o[1][1]) * 100.0, rad_to_deg(wrapf(float(t.o[2][2]) - float(t.o[1][2]), -PI, PI)), rad_to_deg(wrapf(float(t.o[2][3]) - float(t.o[1][3]), -PI, PI))])
	t.p.pop_front(); t.c.pop_front(); t.u.pop_front(); t.at.pop_front(); t.s.pop_front(); t.o.pop_front()
func end() -> void:
	on = false; var k := found.keys(); k.sort_custom(func(a, b): return float(found[a][1]) * int(found[a][0]) > float(found[b][1]) * int(found[b][0])); var n := 0
	for x in k: n += int(found[x][0])
	print("JUMPS: %d in %d pictures, %.0f people a picture" % [n, pics, float(watched) / maxf(pics, 1)])
	for x in k.slice(0, 26): print("   %3d x  worst %s at %.1f s  %s" % [found[x][0], found[x][2], found[x][3], x])
