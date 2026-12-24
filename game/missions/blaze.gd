class_name Blaze extends Node3D
## A fire that stays: flames, smoke, sparks, light, and heat for whoever comes too close.
var k := 1.0; var hot := 1.2; var smoke := 1.0; var t := 0.0; var h := 0.0; var s := 0.0; var l := 0.0
func _ready() -> void: add_to_group("blaze")
func _process(dt: float) -> void:
	if k <= 0.02 or Game.fx == null: return
	var d := global_position.distance_to(Game.cam_pos()); if d > 240.0: return
	t -= dt; s -= dt; l -= dt; var o := global_position
	if t <= 0.0:
		t = (0.045 if d < 40.0 else 0.12) / clampf(k, 0.4, 1.6); var r := 0.75 * k; Game.fx.emit(o + Vector3(randf_range(-r, r), 0.1, randf_range(-r, r)), Vector3(randf_range(-0.3, 0.3), randf_range(1.8, 3.4), randf_range(-0.3, 0.3)) * (0.7 + 0.3 * k), randf_range(0.5, 0.95), 0.75 * k, 0.25 * k, 4 + randi() % 3, Fx.FIRE, Color(1, 0.85, 0.7, 0.9), 1.0, 0.6, -0.6, randf_range(-1, 1), randf() * TAU, 0.0)
		if randf() < 0.18: Game.fx.emit(o + Vector3(0, 0.8, 0), Vector3(randf_range(-1.2, 1.2), randf_range(2.5, 5.0), randf_range(-1.2, 1.2)), randf_range(0.8, 1.6), 0.05, 0.02, 9, Fx.GLOW, Color(1, 0.55, 0.2, 1), 1.0, 0.4, 0.3, 0, 0, 0.0)
	if s <= 0.0: s = 0.24 / clampf(k * smoke, 0.4, 2.0); Game.fx.emit(o + Vector3(randf_range(-0.4, 0.4), 1.5 * k, randf_range(-0.4, 0.4)), Vector3(randf_range(-0.3, 0.5), randf_range(1.6, 2.8), randf_range(-0.3, 0.3)), randf_range(2.6, 4.6), 0.9 * k, 3.4 * k * sqrt(smoke), randi() % 3, Fx.SMOKE, Color(0.10, 0.09, 0.085, 0.62), 0.0, 0.25, -0.35, randf_range(-0.5, 0.5), randf() * TAU, 0.0)
	if l <= 0.0 and d < 70.0: l = 0.09; Game.fx.light(o + Vector3(0, 1.0, 0), Color(1.0, 0.5, 0.18), randf_range(2.2, 3.4) * k, 11.0, 0.14)
func _physics_process(dt: float) -> void:
	h -= dt; if h > 0.0 or k <= 0.1: return
	h = 0.35; var P: Player = Game.player; var r := 1.35 * maxf(k, 0.7)
	if P.on_foot() and P.global_position.distance_to(global_position) < r: P.damage(hot * 4.0, global_position, Vector3.ZERO, null, "fire")
	for q: Ped in Game.crowd.peds: if q.state != Ped.DEAD and q.state != Ped.SCENE and q.team != "ally" and q.global_position.distance_to(global_position) < r: q.damage(hot * 5.0, q.chest(), Vector3.ZERO, null, "fire")
