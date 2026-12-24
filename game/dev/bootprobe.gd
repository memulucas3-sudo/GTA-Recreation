extends Node
## Starts the real start scene and reports how the hand-over to the game went.
func _ready() -> void:
	var t0 := Time.get_ticks_msec(); var tree := get_tree(); var me := self; get_parent().remove_child.call_deferred(self); await tree.process_frame
	tree.root.add_child(me); tree.change_scene_to_file("res://start.tscn"); var last := ""
	while Time.get_ticks_msec() - t0 < 60000:
		await tree.process_frame
		if Boot.on and Boot.on.line != last: last = Boot.on.line; print("%5d ms  %3d%%  %s" % [Time.get_ticks_msec() - t0, int(Boot.on.want * 100), last])
		if Game.main and Game.main.ready_ and Boot.on == null: break
	for i in 90: await tree.process_frame
	print("%5d ms  running: menu %s  screen %s  player %s  audio %s  process_mode %d" % [Time.get_ticks_msec() - t0, Game.story.menu, Game.hud.screens.name_, Game.player.global_position, Game.audio != null, Game.main.process_mode]); tree.quit()
