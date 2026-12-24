extends Node
## Are all street lines voiced and do their clips decode? Also checks what talking to someone returns.
func _ready() -> void:
	var a := Sound.new(); add_child(a); await get_tree().process_frame; var miss := 0; var bad := 0; var n := 0; var ex := []
	for i in 400:
		var k: String = ["hello", "hello_rain", "hello_night", "busy", "gossip", "where", "praise", "insult", "insult_fight", "thanks", "help", "rob"][i % 12]
		var q := Lines.pick(k, Looks.random(i * 7919 + 3, ["midtown", "port", "beach", "downtown", "suburb"][i % 5], -1, "")); n += 1
		if q[0] == "": miss += 1; ex.append([k, q]); continue
		if not a.has_clip(q[1]): miss += 1; ex.append(q); continue
		if a.voice(q[1], null) <= 0.0: bad += 1; ex.append(["null", q[1]])
	print("lines ", n, "  not voiced ", miss, "  not decoded ", bad, "  ", ex.slice(0, 6)); get_tree().quit()
