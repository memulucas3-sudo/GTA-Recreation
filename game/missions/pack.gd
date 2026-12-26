class_name Pack extends RefCounted
## The Tallymen on wheels. They drive like the police do, but they answer to somebody else.
var searching := false; var level := 2; var last_pos := Vector3.ZERO; var units: Array = []; var story; var gun := ""; var kinds := ["brawler", "corvane", "highmoor"]; var crew := 2; var t := 0.0; var patience := 80.0; var quiet := 0.0; var out: Array[Ped] = []
func radius() -> float: return 90.0
func officer(at: Vector3, _l: int) -> Ped: var p: Ped = story.foe(at, gun if randf() < 0.75 else ""); out.append(p); return p
func _arms_for(_c: Ped, _i: int) -> void: pass
func send(near := 55.0, far := 150.0) -> bool:
	var a := Law.lane_for(Game.player, near, far); if a.is_empty(): return false
	var rc: RoadCar = Game.traffic.spawn(kinds[randi() % kinds.size()], a[0], a[1], Color(["#17191c", "#22262b", "#3a2a18"][randi() % 3])); rc.keep = true; rc.wake(); rc.look = Game.crowd.ready_look(Looks.tallyman); var u := Law.Unit.new(); u.setup(self, rc); u.crew = crew; units.append(u); Game.hud.blip("pack%d" % u.seed_, rc.v, "enemy", UI.RUST); return true
func alive() -> int:
	var n := 0
	for u in units: if is_instance_valid(u.v) and not u.v.dead and u.rc: n += 1
	return n
func step(dt: float) -> void:
	t += dt; last_pos = Game.player.global_position
	for u in units.duplicate():
		if not is_instance_valid(u.v) or u.v.dead or u.v.hp < u.v.hp0 * 0.22 or t > patience and not Game.traffic.seen(u.v.global_position) or u.v.global_position.distance_to(last_pos) > 240.0:
			Game.hud.unblip("pack%d" % u.seed_)
			if is_instance_valid(u.v) and not u.v.dead and u.rc and u.v.hp >= u.v.hp0 * 0.22: u.drop(true)
			elif is_instance_valid(u.v) and u.rc: u.rc.chase = null; u.rc.keep = false; if not u.v.dead: Game.traffic.abandon(u.rc)
			u.rc = null; units.erase(u)
func stop() -> void:
	for u in units.duplicate():
		Game.hud.unblip("pack%d" % u.seed_)
		if u.rc and is_instance_valid(u.v): u.leave() if not u.v.dead else u.drop()
	units.clear()
