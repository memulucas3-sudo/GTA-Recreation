class_name Tank extends Solid
## A fuel tank: bullets make it leak and burn, a rocket ends it.
var leak := 0.0; var fire: Blaze; var by_: Object
func put(st, p: Vector3, yaw: float) -> Tank:
	make("fueltank"); hp = 420.0; add_to_group("blast"); set_meta("hit", hurt); Game.world.add_child(self); global_transform = Transform3D(Basis(Vector3.UP, yaw), st.ground(p)); st.things.append(self); Game.hud.blip("tank%d" % get_instance_id(), self, "heat", UI.RUST, true); return self
func hurt(n: float, _at: Vector3, by: Object) -> void:
	if gone: return
	hp -= n; by_ = by
	if hp < 250.0 and fire == null: fire = Blaze.new(); add_child(fire); fire.position = Vector3(0.8, 0.4, 1.2); fire.k = 0.6; leak = 7.0
	if hp <= 0.0: _go()
func _physics_process(dt: float) -> void:
	if leak > 0.0 and not gone:
		leak -= dt
		if leak <= 0.0: _go()
func _go() -> void:
	gone = true; Game.hud.unblip("tank%d" % get_instance_id()); look("fueltank_x"); var p := global_position + Vector3(0, 1.4, 0); remove_from_group("blast"); Game.fx.explosion(p, 15.0, 300.0, by_, self); Game.cam.add_shake(1.0)
	for i in 5: var a := i * TAU / 5.0; Game.fx.fire_pool(global_position + Vector3(cos(a), 0, sin(a)) * randf_range(2.5, 4.5), 1.6, 40.0, null)
	if fire == null: fire = Blaze.new(); add_child(fire)
	fire.position = Vector3(0, 0.9, 0); fire.k = 1.6; fire.smoke = 2.0
func _exit_tree() -> void: if Game.hud: Game.hud.unblip("tank%d" % get_instance_id())
