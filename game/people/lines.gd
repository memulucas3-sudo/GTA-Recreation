class_name Lines
## What people in the street say. The same file feeds the voice recordings (tools/audio/voices.py), so text and voice always match.
static var D := {}; static var _last := {}
static func setup() -> void: if D.is_empty(): D = JSON.parse_string(FileAccess.get_file_as_string("res://people/lines.json"))
static func group(look: Dictionary) -> String: return {"cop": "cop", "gang": "gang"}.get(look.get("kind", ""), "civ")
## Who lends the cries to a voice of the story
static func cries(look: Dictionary) -> String: var v := voice(look); return {"tully": "mb", "abena": "fb", "tallya": "ganga", "tallyb": "gangb", "crow": "gangb", "pell": "oldm", "nadia": "fc", "haran": "copf", "mama": "oldf"}.get(v, v)
static func voice(look: Dictionary) -> String:
	if look.has("voice"): return look.voice
	var s: int = absi(int(look.get("seed", 0))); var f: bool = int(look.get("sex", 1)) == 0
	match look.get("kind", ""):
		"cop": return "copf" if f else "copm"
		"gang": return "gangf" if f else ["ganga", "gangb"][s % 2]
	if look.get("old", false): return "oldf" if f else "oldm"
	return (["fa", "fb", "fc"] if f else ["ma", "mb", "mc"])[s / 7 % 3]
## What the one you play mutters → [text, clip name]
static func hero(kind: String, who: String) -> Array:
	setup(); var L: Array = D.hero[kind]; var i := randi() % L.size()
	if _last.get("hero" + kind, -1) == i: i = (i + 1) % L.size()
	_last["hero" + kind] = i; return [L[i], "%s_hero_%s_%d" % [who, kind, i]]
## → [text, clip name]
static func pick(kind: String, look: Dictionary, grp := "") -> Array:
	setup(); var g := grp if grp else group(look); var L: Array = D.get(g, {}).get(kind, [])
	if L.is_empty(): g = "civ"; L = D.civ.get(kind, [])
	if L.is_empty(): return ["", ""]
	var k := g + kind; var i := randi() % L.size()
	if L.size() > 1 and _last.get(k, -1) == i: i = (i + 1) % L.size()
	_last[k] = i; return [L[i], "%s_%s_%s_%d" % [voice(look), g, kind, i]]
