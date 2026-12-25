extends Node
## Starts the real start scene and reports how the hand-over to the game went. LIMIT = seconds; OUT = prefix for pictures; GO=1 also starts a new game
var t0 := Time.get_ticks_msec(); var pre := OS.get_environment("OUT"); var shots := 0
func now() -> float: return (Time.get_ticks_msec() - t0) * 0.001
func snap(n: String) -> void:
	if pre == "" or DisplayServer.get_name() == "headless": return
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(pre + n + ".png"); print("%7.1f s  picture %s" % [now(), n])
func _ready() -> void:
	var lim := maxf(OS.get_environment("LIMIT").to_float(), 60.0); var tree := get_tree(); var me := self; get_parent().remove_child.call_deferred(self); await tree.process_frame
	tree.root.add_child(me); process_mode = Node.PROCESS_MODE_ALWAYS; tree.change_scene_to_file("res://start.tscn"); var last := ""; var plain := false; var pics := {}
	while now() < lim:
		await tree.process_frame
		if Boot.on and Boot.on.line != last:
			last = Boot.on.line; print("%7.1f s  %3d%%  %s  mem %d MB" % [now(), int(Boot.on.want * 100), last, OS.get_static_memory_usage() / 1048576])
			if last.begins_with("Unpacking") and not plain and OS.get_environment("NOPLAIN") == "": plain = true; preload("res://dev/plain.gd").run(get_viewport())
		if Boot.on and Boot.on.want > 0.3 and not pics.has("load"): pics["load"] = 1; await snap("load")
		if Game.main and Game.main.ready_ and Boot.on == null: break
	print("%7.1f s  running: menu %s  screen %s" % [now(), Game.story.menu if Game.story else null, Game.hud.screens.name_ if Game.hud else null])
	for i in 8: await tree.process_frame
	await snap("title")
	if OS.get_environment("GO") != "" and Game.story:
		Game.story.new_game("jude"); print("%7.1f s  new game" % now()); var t1 := now(); var k := 0; var f0 := Engine.get_process_frames()
		while now() < lim and now() - t1 < 150.0:
			await tree.process_frame
			if now() - t1 > 20.0 * (k + 1): k += 1; print("%7.1f s  frames %d  player %s  cells %d  pending %s  screen %s" % [now(), Engine.get_process_frames() - f0, Game.player.global_position, Game.world.cells.size(), Game.world.pending.size(), Game.hud.screens.name_]); await snap("g%d" % k)
	print("%7.1f s  end: player %s  audio %s  process_mode %d  mem %d MB" % [now(), Game.player.global_position, Game.audio != null, Game.main.process_mode, OS.get_static_memory_usage() / 1048576]); tree.quit()
