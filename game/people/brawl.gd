class_name Brawl
## Hand to hand. What every blow does, where it lands, and everything that happens at the moment it connects.
## damage, zone (head, gut, floor), side it comes from as the one struck sees it (+1 left, -1 right, 0 front), weight (0 light, 1 solid, 2 heavy), sound
const BLOW := {
	"jab": [5.0, "head", 0, 0, "punch"], "jab_b": [5.0, "head", 0, 0, "punch"], "cross": [9.0, "head", 0, 1, "punch"], "cross_b": [9.0, "head", 0, 1, "punch"],
	"hook": [11.0, "head", -1, 1, "punch"], "body_r": [9.0, "gut", 1, 1, "kick"], "body_l": [9.0, "gut", -1, 1, "kick"], "uppercut": [14.0, "head", 0, 2, "crunch"],
	"haymaker": [18.0, "head", 1, 2, "crunch"], "kick": [15.0, "gut", 0, 2, "kick"], "knee": [14.0, "gut", 0, 2, "kick"],
	"punt": [14.0, "floor", 0, 2, "kick"], "stomp": [17.0, "floor", 0, 2, "crunch"],
	"swing": [27.0, "head", 1, 2, "bat"], "club": [24.0, "head", 1, 2, "bat"], "chop": [30.0, "floor", 0, 2, "bat"]}
## What one says to the other with the fists: runs of blows that flow into each other
const RUNS := [["jab", "cross", "hook", "haymaker"], ["jab_b", "cross_b", "body_l", "body_r", "uppercut"], ["cross", "body_l", "hook", "kick"], ["jab", "jab_b", "cross_b", "uppercut"], ["body_r", "body_l", "hook", "haymaker"], ["jab_b", "cross_b", "kick"]]
static func has(c: String) -> bool: return BLOW.has(c)
static func zone(c: String) -> String: return BLOW[c][1]
static func weight(c: String) -> int: return BLOW[c][3]
static func lying(q: Node3D) -> bool: return q.state == Ped.DOWN if q is Ped else bool(q.get("down"))
## Where to aim: at the feet of somebody standing; of somebody who lies there, at whichever of head, chest and hips is nearest
static func spot(q: Node3D, from: Vector3) -> Vector3:
	if not lying(q): return q.global_position
	var r: Rig = q.rig; var b := q.global_position; var bd := 1e9
	for n: String in ["head", "spine3", "pelvis"]:
		var p := r.bone(n).origin; var d := Vector2(p.x - from.x, p.z - from.z).length()
		if d < bd: bd = d; b = p
	return b
## Speed along the line to the foe that makes the blow arrive exactly where he stands (l = distance from hips to hips)
static func warp(c: String, l: float) -> float:
	var h := Rig.hit_at(c); var w := Rig.way_at(c, h * float(Rig.info[c][2])).y; return clampf((l - Rig.reach(c) - 0.10 - w) / maxf(h, 0.14), -1.6, 3.4)
## Step d of `a`, kept from ending inside `b`: two people who hit each other stand about an arm's length apart
static func room(a: Node3D, b: Node3D, d: Vector3, c := "") -> Vector3:
	if b == null or not is_instance_valid(b) or lying(b) or absf(a.global_position.y - b.global_position.y) > 1.2: return d
	var gap := 0.52 if c == "knee" else 0.70; var v := a.global_position + d - b.global_position; v.y = 0.0; var l := v.length(); var need := gap - l
	if l < 1.3:                                                    # whoever doubles over brings his head forward: skulls never meet
		var ra: Rig = a.rig; var rb: Rig = b.rig; var h := ra.bone("head").origin + d - rb.bone("head").origin
		if absf(h.y) < 0.42: h.y = 0.0; need = maxf(need, (0.26 if c == "knee" else 0.40) - h.length())
	if need <= 0.0: return d
	var y: float = a.get("yaw"); return d + (v / l if l > 0.03 else -Vector3(sin(y), 0, cos(y))) * minf(need, 0.045)
## Which way the blow travels, for somebody who faces f
static func dir(c: String, f: Vector3) -> Vector3:
	var s: int = BLOW[c][2]; var l := Vector3(f.z, 0, -f.x)                      # his left
	if s != 0: return (f * 0.45 + l * float(s) * (0.9 if zone(c) == "head" else 0.5)).normalized()
	return (f + Vector3.UP * (0.55 if c == "uppercut" else (-0.5 if zone(c) == "floor" else 0.0))).normalized()
static func at(foe: Node3D, c: String, f: Vector3) -> Vector3:
	var r: Rig = foe.rig
	match zone(c):
		"gut": return r.bone("spine2").origin - f * 0.13
		"floor": return spot(foe, foe.global_position - f) + Vector3(0, 0.06, 0)
	return r.bone("head").origin + Vector3(0, 0.05, 0) - f * 0.09
## The blow of clip c by `by`, who faces f, connects with foe (a Ped or the player) for n points
static func land(by: Node3D, foe: Node3D, c: String, f: Vector3, n: float) -> void:
	var p := at(foe, c, f); var d := dir(c, f); var w := weight(c); var X: Fx = Game.fx; var mine: bool = by == Game.player; var me: bool = foe == Game.player; var bat: bool = BLOW[c][4] == "bat"; var frac: float = foe.hp / maxf(foe.hp0 if foe is Ped else foe.max_hp, 1.0)
	if foe is Ped and foe.wards(c):
		foe.guarded(n, c, by)
		if by.rig: by.rig.stop(0.04)
		if Game.audio: Game.audio.at("punch", p, -5.0, 0.85)
		if mine: Game.cam.add_shake(0.12)
		return
	if me and foe.guard and f.dot(Vector3(sin(foe.yaw), 0, cos(foe.yaw))) < -0.2 and zone(c) != "floor":                     # caught on the forearms
		foe.guarded(n, c, by)
		if Game.audio: Game.audio.at("punch", p, -5.0, 0.85)
		return
	var k := (0.45 + 0.4 * w + (0.9 if bat else 0.0)) * (1.0 if zone(c) != "gut" else 0.0) * (0.35 if frac > 0.85 and not bat else 1.0) + (0.5 if frac < 0.3 else 0.0)
	foe.damage(n, p, d * [1.3, 1.9, 2.9][w] * (1.35 if bat else 1.0), by, "blunt", c)
	for r: Rig in [by.rig, foe.rig]: if r: r.stop(0.035 + 0.030 * w + (0.02 if bat else 0.0))              # the moment of contact stands still for an instant
	if X:
		if k > 0.3: X.gore(p, d, k)
		if w > 0: X.sweat(p, d, 1.0 + w)
	if Game.audio:
		Game.audio.at(BLOW[c][4], p, 0.0 if mine or me else -3.0, randf_range(0.94, 1.06))
		if w == 2 and (frac < 0.45 or bat): Game.audio.at("crunch", p, -4.0, randf_range(0.9, 1.1))
	if mine or me:
		var cam: FollowCam = Game.cam; cam.add_shake([0.16, 0.30, 0.50][w] * (1.25 if me or bat else 1.0)); cam.punch(d, [0.4, 0.8, 1.5][w])
		if Game.mobile and Game.hud and Game.hud.haptic: Input.vibrate_handheld([18, 32, 60][w])
