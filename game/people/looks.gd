class_name Looks extends RefCounted
## Wardrobe: who wears what. A look is {parts, col [skin, hair, top, bottom, extra], sex, name, voice}
const MEN := [["head_m1", "#5c3724", "#0c0806"], ["head_m2", "#c49470", "#0e0b0a"], ["head_m3", "#cfa086", "#b8b4ac"], ["head_m4", "#a87250", "#15100d"], ["head_m5", "#d9a88c", "#7a5a30"], ["head_m6", "#8a5a3e", "#0d0a08"]]
const WOMEN := [["head_f1", "#d0a07c", "#0e0b0a"], ["head_f2", "#6b4230", "#0c0806"], ["head_f3", "#d4a68e", "#c4c0ba"], ["head_f4", "#b47e5a", "#1a100b"], ["head_f5", "#dcae94", "#a07a42"], ["head_f6", "#8f5e42", "#0e0a08"]]
const HAIR_M := {"head_m1": ["crop", "afro", "curls"], "head_m2": ["quiff", "crop", "sidepart"], "head_m3": ["thinning", "sidepart"], "head_m4": ["curls", "crop", "slick"], "head_m5": ["sidepart", "quiff", "crop"], "head_m6": ["crop", "afro", "curls"]}
const HAIR_F := {"head_f1": ["bob", "long", "bun"], "head_f2": ["puff", "bun", "pixie"], "head_f3": ["bob", "bun", "pixie"], "head_f4": ["waves", "long", "pony"], "head_f5": ["waves", "pony", "bob"], "head_f6": ["puff", "waves", "bun"]}
const TOPC := ["#8d3a32", "#2f4a68", "#3d5a45", "#c9c2b0", "#4a4d52", "#b98a2c", "#5b3b62", "#2c2f36", "#8fa3ad", "#b55f3c", "#6d7b4a", "#d8d2c4"]; const BOTC := ["#31435c", "#26303f", "#3a3f45", "#5b523f", "#2b2a2e", "#6b6a52", "#4a5a74"]; const SHOE := ["#2a1d16", "#5a3d28", "#d0cfca", "#1c1c1e", "#7a2c2c", "#2d4a7a"]
## [parts after head+hair, top colours, bottom colours, weight per district type]
const FITM := [
	{p = ["tee_m", "arms_m", "jeans_m", "sneaker_m"], w = "ctbn"}, {p = ["hoodie_m", "hands_m", "jeans_m", "sneaker_m"], w = "ctni"}, {p = ["flannel_m", "arms_m", "chinos_m", "boot_m"], w = "ist"}, {p = ["suit_m", "hands_m", "chinos_m", "oxford_m"], w = "dd", t = ["#3b3f45", "#23262c", "#39424f", "#5b5148"], same = true, s = ["#1c1412", "#3a2418"]}, {p = ["bomber_m", "hands_m", "jeans_m", "sneaker_m"], w = "nto", t = ["#20242a", "#3d4a3a", "#5b2333", "#4b4030"]}, {p = ["oldman_m", "hands_m", "chinos_m", "oxford_m"], w = "sto", t = ["#6d5a45", "#5a6158", "#6b4a44"], old = true}, {p = ["tee_m", "arms_m", "shorts_m", "legs_m", "sneaker_m"], w = "bbs"}, {p = ["hoodie_m", "hands_m", "joggers_m", "sneaker_m"], w = "nbst", t = ["#5a5c60", "#26282d", "#4a2a2a"], b = ["#3b3d42", "#26282d"]}, {p = ["hivis_m", "hands_m", "cargo_m", "boot_m"], hat = "hardhat_m", w = "iii", t = ["#2d3b52"], b = ["#3a3f45"], s = ["#c98a2a", "#d8d2c4"]}, {p = ["tee_m", "arms_m", "chinos_m", "sneaker_m"], hat = "cap_m", w = "bto"}]
const FITF := [
	{p = ["tee_f", "arms_f", "jeans_f", "sneaker_f"], w = "ctbno"}, {p = ["tee_f", "arms_f", "shorts_f", "legs_f", "sneaker_f"], w = "bbs"}, {p = ["blazer_f", "hands_f", "trousers_f", "oxford_f"], w = "ddt", t = ["#6a2f3a", "#2f3547", "#3a3f3a", "#7a6a55"], b = ["#2b2a2e", "#26282d"], s = ["#1a1414"]}, {p = ["coat_f", "hands_f", "trousers_f", "oxford_f"], w = "dto", t = ["#4a5c4e", "#6b5540", "#4b4f5e", "#7a4038"], b = ["#3a3532", "#26282d"], s = ["#2a1c16"]}, {p = ["dress_f", "armsfull_f", "legs_f", "flat_f"], w = "bosd", t = ["#2f5a66", "#7a3a44", "#4a5a3c", "#a8782f"], s = ["#8a3a3a", "#2a1c16"]}, {p = ["tank_f", "armsfull_f", "leggings_f", "sneaker_f"], w = "bbsn", t = ["#3d8f8a", "#a8485a", "#4a4d8a"], b = ["#26262b", "#2f3a4a"], jog = true}, {p = ["blouse_f", "hands_f", "skirt_f", "legs_f", "flat_f"], w = "dto", t = ["#d8d2c4", "#b9c4c9", "#c9a9a0"], b = ["#2f3547", "#3a2a30"], s = ["#1c1c22"]}, {p = ["hoodie_f", "hands_f", "jeans_f", "sneaker_f"], w = "ntsc"}]
const FIRST_M := ["Marek", "Dele", "Tobias", "Anton", "Ravi", "Callum", "Luis", "Piet", "Jonah", "Emeka", "Stellan", "Hugo", "Omar", "Felix", "Bram", "Niko"]; const FIRST_F := ["Ines", "Petra", "Amara", "Noor", "Freya", "Lucia", "Tamsin", "Oda", "Yara", "Greta", "Mina", "Solveig", "Ada", "Roos", "Keiko", "Edda"]; const LAST := ["Vance", "Okoro", "Lindqvist", "Marsh", "Ferreira", "Dunmore", "Haas", "Achebe", "Rook", "Tan", "Bellamy", "Kowal", "Strand", "Mbeki", "Pryce", "Sorn"]
const CODE := {"downtown": "d", "midtown": "t", "oldquay": "o", "beach": "b", "northside": "n", "industrial": "i", "port": "i", "suburb": "s", "": "s"}
static func pick(a: Array, r: RandomNumberGenerator): return a[r.randi() % a.size()]
static func random(seed_: int, district := "midtown", sex := -1, want := "") -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = seed_; var f := (r.randf() < 0.5) if sex < 0 else sex == 0; var code: String = CODE.get(district, "t")
	if code == "i" and sex < 0 and r.randf() < 0.45: f = false
	var fits := []
	for x in (FITF if f else FITM):
		for ch in x.w: if ch == code: fits.append(x)
		if want == "jog" and (x.has("jog") or "joggers_m" in x.p): fits = [x]; break
	if fits.is_empty(): fits = FITF if f else FITM
	var o: Dictionary = pick(fits, r); var hd: Array = pick(WOMEN if f else MEN, r); if o.has("old") and r.randf() < 0.7: hd = MEN[2]
	var hat: String = o.get("hat", ""); if hat == "" and r.randf() < 0.10 and not o.has("same") and not "dress_f" in o.p: hat = ("cap" if r.randf() < 0.6 else "beanie") + ("_f" if f else "_m")
	var hair: String = ("hair_under_f" if f else "hair_under_m") if hat else "hair_" + str(pick((HAIR_F if f else HAIR_M)[hd[0]], r)); var parts := [hd[0], hair]
	if hat: parts.append(hat)
	parts.append_array(o.p); var top: String = pick(o.get("t", TOPC), r); var bot: String = top if o.has("same") else pick(o.get("b", BOTC), r)
	return {parts = parts, col = [hd[1], hd[2], top, bot, pick(o.get("s", SHOE), r)], sex = 0 if f else 1, name = str(pick(FIRST_F if f else FIRST_M, r)) + " " + str(pick(LAST, r)), old = hd[0] == "head_m3" or hd[0] == "head_f3", seed = seed_, kind = "ped"}
static func police(seed_: int) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = seed_; var f := r.randf() < 0.35; var hd: Array = pick(WOMEN.filter(func(x): return x[0] != "head_f3") if f else MEN.filter(func(x): return x[0] != "head_m3"), r); var x := "_f" if f else "_m"
	return {parts = [hd[0], "hair_under" + x, "copcap" + x, "police" + x, "hands" + x, "duty" + x, "boot" + x], col = [hd[1], hd[2], "#28344b", "#1b2130", "#141414"], sex = 0 if f else 1, name = "Officer " + str(pick(LAST, r)), seed = seed_, kind = "cop", old = false}
static func tallyman(seed_: int) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = seed_; var hd: Array = pick([MEN[0], MEN[1], MEN[3], MEN[4], MEN[5]], r); var bean := r.randf() < 0.45; var parts := [hd[0], "hair_under_m" if bean else "hair_" + str(pick(["crop", "slick"], r))]
	if bean: parts.append("beanie_m")
	parts.append_array(["bomber_m" if r.randf() < 0.65 else "hoodie_m", "hands_m", pick(["jeans_m", "cargo_m", "joggers_m"], r), pick(["sneaker_m", "boot_m"], r)]); return {parts = parts, col = [hd[1], hd[2], pick(["#20242a", "#2b2620", "#1d2620"], r), pick(["#4b5260", "#26282d", "#3a3b38"], r), "#2b2c30" if bean else "#c9a21c"], sex = 1, name = "Tallyman", seed = seed_, kind = "gang", old = false}
const CAST := {
	"jude": {parts = ["head_jude", "hair_jude", "jude_m", "hands_jude", "jeans_jude", "boot_jude"], col = ["#b98262", "#2f221b", "#33475c", "#31435c", "#5a3d28"], sex = 1, name = "Jude Calloway"},
	"wren": {parts = ["head_wren", "hair_pony", "wren_f", "hands_f", "jeans_f", "boot_f"], col = ["#c78e6c", "#3a1d12", "#2c211c", "#26303f", "#2a1d16"], sex = 0, name = "Wren Calloway"},
	"pell": {parts = ["head_pell", "hair_slick", "pell_m", "hands_m", "chinos_m", "oxford_m"], col = ["#c99a80", "#8c8a86", "#2a2624", "#1c1c1e", "#1a1210"], sex = 1, name = "Magnus Pell"},
	"haran": {parts = ["head_haran", "hair_pixie", "haran_f", "hands_f", "trousers_f", "boot_f"], col = ["#cc9c82", "#8a7f6e", "#a58d68", "#26282d", "#3a281c"], sex = 0, name = "Insp. Ilse Haran"},
	"tully": {parts = ["head_tully", "hair_curls", "bomber_m", "hands_m", "jeans_m", "sneaker_m"], col = ["#d3a084", "#6a2a10", "#4a2a2a", "#31435c", "#d0cfca"], sex = 1, name = "Tully Brandt"},
	"abena": {parts = ["head_abena", "hair_puff", "tank_f", "armsfull_f", "duty_f", "boot_f"], col = ["#5a3524", "#0d0906", "#8a6a34", "#3a4552", "#3a281c"], sex = 0, name = "Abena Osei"},
	"nadia": {parts = ["head_nadia", "hair_long", "hoodie_f", "hands_f", "jeans_f", "sneaker_f"], col = ["#b98060", "#120c0a", "#5b2f4a", "#26282d", "#d0cfca"], sex = 0, name = "Nadia Quill"},
	"crow": {parts = ["head_crow", "hair_crop", "bomber_m", "hands_m", "cargo_m", "boot_m"], col = ["#b88060", "#1a1410", "#1d2024", "#33342f", "#c9a21c"], sex = 1, name = "Crow"}}
static func cast(n: String) -> Dictionary: var d: Dictionary = CAST[n].duplicate(true); d.kind = n; d.seed = hash(n); d.old = false; d.face = true; return d
