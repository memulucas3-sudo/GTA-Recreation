extends Node
## Saves in a running game, loads it again through the real reload path, and checks that things still run.
func _ready() -> void:
	var tree := get_tree(); var me := self; get_parent().remove_child.call_deferred(self); await tree.process_frame
	tree.root.add_child(me); Store.boot = "test"; tree.change_scene_to_file("res://main.tscn")
	for i in 240: await tree.process_frame
	Game.econ.earn(777, "Test", "other"); Game.main.place(Vector3(-456, 0, 236), 1.0)
	for i in 120: await tree.process_frame
	print("saved ", Store.save(3), "  cash ", Game.econ.cash, "  at ", Game.player.global_position.snappedf(0.1), "  live ", Vehicle.live.size()); Boot.up(tree); Store.load_(3)
	for i in 420: await tree.process_frame
	print("loaded  cash ", Game.econ.cash, "  at ", Game.player.global_position.snappedf(0.1), "  live ", Vehicle.live.size(), " valid ", Vehicle.live.filter(func(v): return is_instance_valid(v)).size(), "  curtain ", Boot.on != null, "  mode ", Game.main.process_mode, "  peds ", Game.crowd.peds.size(), "  cars ", Game.traffic.cars.size()); tree.quit()
