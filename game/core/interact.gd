class_name Interact extends Node
## Finds what the "use" button would do right now: doors, people, machines, benches, mission spots.
var spots := {}; var best := {}; var _t := 0.0; var near_props: Array[Dictionary] = []; var _pt := 0.0; var bench := Transform3D(); var sitting := false; var buddy: Ped; var greeted := {}
const PROPS := {"vending": ["Snack  $3", "food"], "stall": ["Something fresh  $9", "food"], "kiosk": ["Read the news  $2", "chart"], "booth": ["Call a taxi", "phone"], "bench": ["Sit down", "use"], "telescope": ["Look through", "aim"], "pump": ["Fill up", "fuel"]}
func spot(id: String, p: Vector3, r: float, label: String, ic: String, call: Callable, o := {}) -> void: var d := {p = p, r = r, label = label, icon = ic, call = call, car = false, foot = true, prio = 0.0, when = Callable()}; d.merge(o, true); spots[id] = d
func drop(id: String) -> void: spots.erase(id)
func _physics_process(dt: float) -> void:
	var P: Player = Game.player; if P == null or Game.hud == null: return
	_t -= dt; _pt -= dt
	if sitting and (P.input.move.length() > 0.35 or P.state != Player.SCENE): _stand()
	if _t > 0.0: return
	_t = 0.12
	if _pt <= 0.0: _pt = 0.7; _props(P)
	best = _pick(P); Game.hud.offer(best)
func _pick(P: Player) -> Dictionary:
	if sitting: return {label = "Stand up", icon = "use", call = _stand}
	if P.state == Player.SWIM: var q := P.near_ladder(); return {label = "Climb the ladder", icon = "use", call = P.climb_ladder.bind(q)} if q.size() else {}
	var foot := P.state == Player.FOOT and not P.down and P.act == ""; var car := P.state == Player.CAR and P.car and P.car.linear_velocity.length() < 3.0
	if not foot and not car: return {}
	var p := P.global_position; var b := {}; var bd := 1e9
	for d: Dictionary in spots.values():
		if (foot and not d.foot) or (car and not d.car): continue
		var l := Vector2(p.x - d.p.x, p.z - d.p.z).length(); if l > d.r or absf(p.y - d.p.y) > 3.5: continue
		if d.when.is_valid() and not d.when.call(): continue
		var s: float = l - d.prio * 10.0; if s < bd: bd = s; b = d
	if not foot: return b
	if P.gun_out() and P.aiming: return _rob(P)
	for q in near_props:
		var l: float = p.distance_to(q.p); if l < q.r and l + 0.6 < bd: bd = l + 0.6; b = q
	var f := Vector3(sin(P.yaw), 0, cos(P.yaw))
	for o: Ped in Game.crowd.peds:
		if o.busy() or not o.talkable or o.team == "tally" and o.foe != null or o.state in [Ped.FLEE, Ped.COWER, Ped.FIGHT, Ped.SHOOT, Ped.CHASE, Ped.SURRENDER] or o.visible == false: continue
		var v := o.global_position - p; var l := v.length(); if l > 2.3 or v.normalized().dot(f) < 0.15: continue
		if l < bd: bd = l; b = {label = "Talk to " + o.look.name if o.keep else "Talk", icon = "talk", call = talk.bind(o)}
	return b
func _rob(P: Player) -> Dictionary:
	for o: Ped in Game.crowd.peds:
		if o.team == "civ" and not o.keep and o.state in [Ped.SURRENDER, Ped.COWER] and o.cash > 0 and o.global_position.distance_to(P.global_position) < 3.0: return {label = "Take the wallet", icon = "cash", call = take_wallet.bind(o)}
	return {}
func take_wallet(o: Ped) -> void:
	var n: int = o.cash; o.cash = 0; o.tell(Lines.pick("rob", o.look)); Game.player.rig.upper().play("use", 0.1, false); Game.econ.earn(n, "Stolen wallet", "crime"); Game.law.crime("assault", o.global_position, o)
# ------------------------------------------------------------------ people
func talk(o: Ped) -> void:
	var P: Player = Game.player; if o == null or o.busy(): return
	if o.has_meta("talk"): var c: Callable = o.get_meta("talk"); c.call(o); return
	buddy = o; var d := P.global_position - o.global_position; o.state = Ped.STAND; o.act_t = 40.0; o.yaw = atan2(d.x, d.z); o.want = o.yaw; P.want = atan2(-d.x, -d.z); P.yaw = P.want
	var h: float = Game.sky.hour; var k := "hello"; if Game.sky.rain > 0.3 and randf() < 0.6: k = "hello_rain"
	elif (h > 22.0 or h < 5.0) and o.look.get("kind", "") == "ped": k = "hello_night"
	if greeted.get(o, 0) > 3 or o.wary > 0.0: o.tell(Lines.pick("busy", o.look)); _end(o); return
	greeted[o] = greeted.get(o, 0) + 1; o.tell(Lines.pick(k, o.look)); o.rig.play(["talk", "talk_b", "talk_c"][randi() % 3], 0.4)
	if o.team == "tally" or Game.hud.screens == null: return
	var fl: bool = Game.econ != null and Game.econ.perk("flowers") > 0.0 and o.team == "civ"; var opts := ["Heard anything?", "Where can I find…", "Nice jacket.", "You smell of fish.", "Never mind."]; if o.team == "police": opts = ["Where can I find…", "Nice hat.", "Never mind."]
	if fl: opts.push_front("Give them flowers.")
	var i: int = await Game.hud.screens.choose(o.look.name, opts, o); if not is_instance_valid(o) or o.busy(): return
	match opts[i] if i >= 0 else "":
		"Heard anything?": var q := Lines.pick("gossip", o.look); o.tell(q, 4.0); if randf() < 0.5 and Game.econ: Game.hud.toast(Game.econ.tip(), "chart")
		"Where can I find…":
			var W := [["Something to eat", "food"], ["A doctor", "clinic"], ["New paint", "paint"], ["A gun shop", "weapons"], ["Clothes", "clothes"], ["The bank", "bank"]]; var j: int = await Game.hud.screens.choose(o.look.name, W.map(func(x): return x[0]) + ["Never mind."], o)
			if is_instance_valid(o) and not o.busy() and j >= 0 and j < W.size(): var q: Dictionary = Game.nav.poi(W[j][1], P.global_position); o.tell(Lines.pick("where", o.look)); o.rig.play("point", 0.2); Game.hud.waypoint(q.pos); Game.hud.toast(q.name + " marked", "pin")
		"Give them flowers.":
			Game.econ.perks["flowers"] = Game.econ.perk("flowers") - 1.0; P.rig.upper().play("give", 0.15, false); o.tell(Lines.pick("thanks", o.look)); o.rig.mood("smile", 1.0, 4.0); o.brave = 0.5; var F: Array = Game.hud.screens.shops._floats_left()
			if F.size() and randf() < 0.6: Game.hud.waypoint(F[0]); Game.hud.toast("They tell you where a glass float is", "float")
			else: Game.hud.toast(Game.econ.tip(), "chart")
		"Nice jacket.", "Nice hat.": o.tell(Lines.pick("praise", o.look)); o.rig.mood("smile", 0.8, 4.0)
		"You smell of fish.":
			if randf() < 0.18 + o.brave * 0.4 and o.team == "civ": o.tell(Lines.pick("insult_fight", o.look)); o.foe = P; o.state = Ped.FIGHT; return
			else: o.tell(Lines.pick("insult", o.look)); o.wary = 20.0
	_end(o)
func _end(o: Ped) -> void:
	buddy = null; await get_tree().create_timer(2.4).timeout
	if is_instance_valid(o) and o.state == Ped.STAND and not o.keep and o.room < 0: var i: int = Game.nav.near_walk(o.global_position); if i >= 0: o.start_walk(i)
# ------------------------------------------------------------------ things in the street
func _props(P: Player) -> void:
	near_props.clear(); if P.state != Player.FOOT and P.state != Player.CAR: return
	for k: String in PROPS:
		for t: Transform3D in Game.world.props.find(k, P.global_position, 5.0):
			if k == "stall" and Game.crowd.seller(t) == null: continue                     # nobody there to sell anything
			var c: Callable = _use_prop.bind(k, t); near_props.append({p = t.origin, r = {"stall": 2.6, "kiosk": 2.4, "pump": 3.0}.get(k, 1.7), label = PROPS[k][0], icon = PROPS[k][1], call = c})
func _use_prop(k: String, t: Transform3D) -> void:
	var P: Player = Game.player; var E = Game.econ; var d := t.origin - P.global_position; if k != "bench": P.want = atan2(d.x, d.z); P.yaw = P.want
	match k:
		"vending", "stall":
			var o: Ped = Game.crowd.seller(t) if k == "stall" else null; if k == "stall" and o == null: return
			var c := 3.0 if k == "vending" else 9.0; if P.hp >= P.max_hp: Game.hud.toast("You're not hungry"); return
			if E.pay(c, "Snack", "food"):
				if o: o.rig.upper().play("give", 0.15, false); o.say("thanks", true)
				P.rig.upper().play("use", 0.1, false); await get_tree().create_timer(0.5).timeout; P.hp = minf(P.hp + (18.0 if k == "vending" else 40.0), P.max_hp); P.stamina = 100.0; if Game.audio: Game.audio.at("can" if k == "vending" else "eat", t.origin)
		"kiosk": if E.pay(2.0, "The Maren Ledger", "other"): Game.hud.screens.show_("news")
		"booth": Game.hud.screens.show_("taxi")
		"bench": bench = t; sitting = true; P.state = Player.SCENE; P.velocity = Vector3.ZERO; var f := t.basis.z.normalized(); P.global_position = t * Vector3(0, 0.0, 0.52); P.yaw = atan2(f.x, f.z); P.want = P.yaw; P.rotation.y = P.yaw; P.rig.play("sit", 0.35); P.rig.position = Vector3(0, 0, -0.42); Game.sky.minute_len = 0.12; Game.hud.hint("Time passes faster while you sit.", 4.0)
		"telescope": Game.hud.screens.show_("map")
		"pump": if Game.story and Game.story.has_method("fuel"): Game.story.fuel()
func _stand() -> void:
	sitting = false; var P: Player = Game.player; Game.sky.minute_len = 1.0; P.rig.position = Vector3.ZERO; P.rig.play("idle", 0.3)
	if P.state == Player.SCENE: P.state = Player.FOOT
