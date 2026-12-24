class_name Shops extends RefCounted
## The counters: food, clothes, weapons, paint, garage, dealer, bank, property, clinic, market, taxi.
var S; var q := {}; var demo: Vehicle; var dress0 := {}; var focus := Vector3.INF; var ang := 0.0; var dist := 4.0; var high := 1.2; var shift := 0.6; var tab := ""; var kind_i := 0; var pick := {}
const MENU := {"Perch Burger": [["Double perch stack", 13, 55, "Two fillets, one bad decision"], ["Cheese perch", 9, 35, "The classic"], ["Salt fries", 5, 18, "With actual salt"], ["Lime float", 4, 12, "Mostly foam"]], "Slab Pizza": [["Whole slab", 16, 70, "Feeds four, or you"], ["Anchovy slice", 6, 26, "An acquired taste"], ["Garlic knots", 5, 18, "Six in a bag"]], "Copperline Coffee": [["Flat white", 5, 12, "You'll run for longer"], ["Cinnamon bun", 5, 22, "Still warm"], ["Breakfast roll", 9, 40, "Egg, bacon, regret"]], "Noodle Pier": [["Harbour ramen", 14, 62, "Whatever came in this morning"], ["Chilli noodles", 10, 42, "Bring a napkin"], ["Prawn crackers", 4, 14, "Loud"]], "Cinder BBQ": [["Rack of ribs", 19, 80, "Smoked since yesterday"], ["Brisket roll", 11, 46, "Falls apart. So will you"], ["Burnt ends", 8, 30, "The best bit"]], "Kettle & Crumb": [["Pot of tea", 4, 12, "Strong"], ["Cheese toastie", 7, 32, "Cut in triangles"], ["Lemon cake", 6, 24, "Gran's recipe, allegedly"]], "Osei's Kitchen": [["Jollof and chicken", 12, 65, "Abena's mother doesn't do small plates"], ["Kelewele", 6, 26, "Spiced fried plantain"], ["Ginger beer", 4, 14, "It bites"]], "Saffron House": [["Lamb biryani", 17, 78, "Lift the lid slowly"], ["Butter chicken", 14, 60, "With two naans"], ["Mango lassi", 5, 18, "Cold"]], "Beacon Stop": [["Hot dog", 5, 22, "Been turning since noon"], ["Energy drink", 4, 10, "Tastes blue"], ["Crisps", 3, 9, "Air, mainly"]]}
const WEAR := {
	"jude": [["work", "Work clothes", 0, []], ["tee", "Harbour tee", 35, ["tee_m", "arms_m", "jeans_m", "sneaker_m"], ["#8d3a32", "#31435c", "#d0cfca"]], ["shorts", "Strand shorts", 48, ["tee_m", "arms_m", "shorts_m", "legs_m", "sneaker_m"], ["#d8d2c4", "#4a5a74", "#d0cfca"]], ["hoodie", "Dock hoodie", 85, ["hoodie_m", "hands_m", "jeans_m", "sneaker_m"], ["#3d5a45", "#26303f", "#1c1c1e"]], ["track", "Night shift set", 110, ["hoodie_m", "hands_m", "joggers_m", "sneaker_m"], ["#2c2f36", "#2b2a2e", "#d0cfca"]], ["flannel", "Foundry flannel", 125, ["flannel_m", "arms_m", "chinos_m", "boot_m"], ["#7a2f28", "#5b523f", "#5a3d28"]], ["bomber", "Quay bomber", 260, ["bomber_m", "hands_m", "cargo_m", "boot_m"], ["#39443a", "#33342f", "#2a1d16"]], ["suit", "Crownpoint suit", 980, ["suit_m", "hands_m", "chinos_m", "oxford_m"], ["#23262c", "#23262c", "#1a1210"]]],
	"wren": [["work", "Work clothes", 0, []], ["tee", "Harbour tee", 35, ["tee_f", "arms_f", "jeans_f", "sneaker_f"], ["#2f4a68", "#31435c", "#d0cfca"]], ["shorts", "Strand shorts", 48, ["tee_f", "arms_f", "shorts_f", "legs_f", "sneaker_f"], ["#d8d2c4", "#4a5a74", "#d0cfca"]], ["run", "Runner's kit", 90, ["tank_f", "armsfull_f", "leggings_f", "sneaker_f"], ["#b55f3c", "#2b2a2e", "#d0cfca"]], ["hoodie", "Undertow hoodie", 85, ["hoodie_f", "hands_f", "jeans_f", "sneaker_f"], ["#5b3b62", "#26303f", "#1c1c1e"]], ["dress", "Saturday dress", 160, ["dress_f", "armsfull_f", "legs_f", "flat_f"], ["#7a2f28", "#7a2f28", "#2a1d16"]], ["coat", "Long coat", 420, ["coat_f", "hands_f", "trousers_f", "oxford_f"], ["#8a7450", "#26282d", "#1a1414"]], ["blazer", "Crownpoint blazer", 860, ["blazer_f", "hands_f", "trousers_f", "oxford_f"], ["#2f3547", "#26282d", "#1a1414"]]]}
const COLOURS := [["Brick", "#8c1c13"], ["Harbour blue", "#1d3a5f"], ["Coal", "#17191c"], ["Salt", "#d9d4c5"], ["Slate", "#4b4f54"], ["Kelp", "#2f5d50"], ["Rust", "#a34a1c"], ["Mustard", "#b98a1a"], ["Plum", "#4a2140"], ["Sky", "#6f9bb5"], ["Sand", "#a08a63"], ["Lime", "#7d9a2c"], ["Coral", "#c4574a"], ["Pearl", "#b5b8ba"], ["Pine", "#22382c"], ["Rose", "#a8717c"]]
const CARS := ["pipkin", "kestrel", "corvane", "haulette", "drover", "highmoor", "brawler", "vantro", "serrano"]
func _init(s) -> void: S = s
var P: Player:
	get: return Game.player
var E: Econ:
	get: return Game.econ
func shop(p: Dictionary) -> void: q = p; tab = ""; S.show_("shop", p)
func market(n: String) -> void: S.show_("market", n)
func use_medkit() -> void: if E.meds > 0 and P.hp < P.max_hp: E.meds -= 1; P.hp = minf(P.hp + 60.0, P.max_hp); Game.hud.toast("Patched up. %d left" % E.meds, "medic")
func say(k: String) -> String:
	var l := Lines.pick(k, {voice = "fa" if hash(q.get("name", "")) % 2 else "mb"}, "shop"); if Game.audio and l[1]: Game.audio.voice(l[1], null)
	return l[0]
# ------------------------------------------------------------------ looking at things while the game is paused
func stage(p: Vector3, d: float, h: float, a: float, side := 0.6) -> void: focus = p; dist = d; high = h; ang = a; shift = side; Game.cam.cine = true; tick(0.0)
func tick(dt: float) -> void:
	if focus == Vector3.INF: return
	ang += dt * 0.25; var o := Vector3(sin(ang), 0, cos(ang)); var c := focus + o * dist + Vector3(0, high, 0); var r := Vector3.UP.cross(o).normalized(); var h := Game.ray(focus + Vector3(0, 0.8, 0), c, 1); if h.size(): c = h.position + (focus - c).normalized() * 0.25
	Game.cam.fov = 48.0; Game.cam.look_at_from_position(c, focus + r * dist * shift * 0.42 + Vector3(0, high * 0.25, 0))
func end() -> void:
	focus = Vector3.INF; if Game.cam: Game.cam.cine = false
	if demo: Game.traffic.give(demo); demo = null
	if dress0.size(): P.dress(dress0); dress0 = {}
# ------------------------------------------------------------------ one screen per kind of shop
func _shop(p: Dictionary) -> void: q = p; call("s_" + {"station": "police", "hospital": "clinic"}.get(p.kind, p.kind))
func at() -> Vector3: return Vector3(float(q.x), 0, float(q.z))
func s_food() -> void:
	var v: VBoxContainer = S.panel(520, q.name, say("food"), 1, "food", true); var c: VBoxContainer = S.scroll(v); for m in MENU.get(q.name, MENU["Perch Burger"]): var pr := E.price(m[1], "food", at()); S.item(c, m[0], "%s  (+%d health)" % [m[3], m[2]], UI.money(pr), eat.bind(m, pr))
func eat(m: Array, pr: float) -> void:
	if P.hp >= P.max_hp and P.stamina > 95.0: Game.hud.toast("You're full", "food"); return
	if E.pay(pr, m[0], "food"): P.hp = minf(P.hp + m[2], P.max_hp); P.stamina = 100.0; S.cash_now(); if Game.audio: Game.audio.ui("eat")
func s_fuel() -> void:
	var v: VBoxContainer = S.panel(520, "Beacon Stop", "Open all hours", 1, "fuel", true); var c: VBoxContainer = S.scroll(v); var car := E.hold_car()
	if car: S.item(c, "Nitro bottle", "Three shots for your " + car.label(), UI.money(180), func(): if E.pay(180, "Nitro", "car"): car.set_meta("nitro", int(car.get_meta("nitro", 0)) + 3); S.cash_now(), UI.tex("bolt")); S.item(c, "Car wash", "Get the harbour off it", UI.money(8), func(): if E.pay(8, "Car wash", "car"): car.dirt = 0.0; car._dirty = true; S.cash_now(), UI.tex("spray")); fix_row(c, car)
	for m in MENU["Beacon Stop"]: var pr := E.price(m[1], "food", at()); S.item(c, m[0], "%s  (+%d health)" % [m[3], m[2]], UI.money(pr), eat.bind(m, pr))
	S.item(c, "Fire bottle", "For the barbecue, obviously", UI.money(140), func(): if E.pay(140, "Fire bottle", "weapons"): P.give_gun("molotov", 1, true); S.cash_now(), UI.arm_tex("molotov"))
func fix_row(c: Control, car: Vehicle) -> void: var k := 1.0 - car.hp / car.hp0; var pr := roundf(k * (Vehicle.PRICE.get(car.id, 9000) * 0.04 + 80.0)) + (0.0 if k < 0.02 else 20.0); S.item(c, "Repair", car.label() + (" is in good shape" if k < 0.02 else ": %d%% damaged" % int(k * 100)), UI.money(pr), func(): if E.pay(pr, "Repairs", "car"): car.fix(); S.again(), UI.tex("wrench"), k < 0.02)
func s_weapons() -> void:
	var v: VBoxContainer = S.panel(640, "Bulwark Supply", say("weapons"), 1, "gun", true); var c: VBoxContainer = S.scroll(v); var need := 0.0
	for n in P.guns: var I: Dictionary = Arms.INFO[n]; if int(I.mag) > 0 and I.kind != "throw": need += maxf(float(I.max) - P.guns[n].ammo, 0.0) * E.price(I.ammo * 10.0, "weapons", at()) * 0.1
	if need > 1.0: S.item(c, "Fill everything up", "All the ammunition you can carry", UI.money(need), func(): if E.pay(need, "Ammunition", "weapons"): fill_up(); S.again(), UI.tex("reload"))
	S.item(c, "Body armour", "Stops most of a bullet", UI.money(E.price(320, "weapons", at())), func(): if P.armor < 99.0 and E.pay(E.price(320, "weapons", at()), "Body armour", "weapons"): P.armor = 100.0; S.again(), UI.arm_tex("vest"), P.armor >= 99.0)
	for n in Arms.ORDER:
		if n == "fist": continue
		var I: Dictionary = Arms.INFO[n]; var has: bool = P.guns.has(n); var pr := E.price(I.price, "weapons", at()); var sub := "Damage %d   %s" % [int(I.dmg * float(I.get("pellets", 1))), "Magazine %d" % I.mag if int(I.mag) > 1 else "By hand" if I.kind == "melee" else "Single"]
		if not has: S.item(c, I.label, sub, UI.money(pr), func(): if E.pay(pr, I.label, "weapons"): P.give_gun(n, int(I.mag) * 2 if I.kind != "throw" else 1, true); S.again(), UI.arm_tex(n))
		elif int(I.mag) > 0:
			var k: int = maxi(int(I.mag) * 2, 1) if I.kind not in ["throw", "rocket"] else 1; var pa := maxf(E.price(float(I.ammo) * k, "weapons", at()), 1.0); S.item(c, I.label + (" ammo × %d" % k if I.kind != "throw" else ""), "You have %d" % (P.guns[n].ammo + (P.guns[n].mag if I.kind != "throw" else 0)), UI.money(pa), func(): if P.guns[n].ammo < I.max and E.pay(pa, I.label + " ammo", "weapons"): P.guns[n].ammo = mini(P.guns[n].ammo + k, I.max); S.again(), UI.arm_tex(n), P.guns[n].ammo >= I.max, UI.GREEN)
		else: S.item(c, I.label, "Yours", "", func(): pass, UI.arm_tex(n), true)
func fill_up() -> void: for n in P.guns: var I: Dictionary = Arms.INFO[n]; if int(I.mag) > 0 and I.kind != "throw": P.guns[n].ammo = int(I.max); P.guns[n].mag = int(I.mag)
func look_of(w: Array) -> Dictionary:
	var l := Looks.cast(P.who); if w[3].size(): l.parts = [l.parts[0], l.parts[1]] + w[3]; l.col = [l.col[0], l.col[1], w[4][0], w[4][1], w[4][2]]
	return l
func s_clothes() -> void: wardrobe(true)
func wardrobe(sell: bool) -> void:
	var v: VBoxContainer = S.panel(470, q.name if sell else "Wardrobe", say("clothes") if sell else "Everything you own", 1, "shirt", sell); var c: VBoxContainer = S.scroll(v); if dress0.is_empty(): dress0 = current_look()
	stage(P.global_position + Vector3(0, 0.95, 0), 2.7, 0.35, P.yaw + 0.25, 0.9)
	for w in WEAR[P.who]:
		var mine: bool = w[0] in E.outfits; if not sell and not mine: continue
		var pr := E.price(w[2], "clothes", at()) if sell else 0.0; var b: UI.Btn = S.item(c, w[1], "Wearing it" if E.wearing == w[0] else ("Yours" if mine else ""), "" if mine else UI.money(pr), _wear.bind(w, pr))
		b.focus_entered.connect(func(): P.dress(look_of(w)))
func _wear(w: Array, pr: float) -> void:
	if not w[0] in E.outfits:
		if not E.pay(pr, w[1], "clothes"): return
		E.outfits.append(w[0])
	E.wearing = w[0]; dress0 = look_of(w); P.dress(dress0); S.again()
func current_look() -> Dictionary:
	for w in WEAR[P.who]: if w[0] == E.wearing: return look_of(w)
	return Looks.cast(P.who)
func s_paint() -> void:
	var car := P.car; var v: VBoxContainer = S.panel(470, "Quick Coat", say("paint"), 1, "spray", true); if car == null: S.para(v, "Drive something in and we'll talk."); return
	stage(car.global_position + Vector3(0, 0.6, 0), 6.2, 1.7, car.global_rotation.y + 0.7, 0.8); var was := [car.paint]; var hot: bool = Game.law.level > 0; if hot: S.para(v, "Police are looking for this car. New paint, and they're looking for a different one." if Game.law.searching else "Not with the police right outside. Lose them first.", 19, UI.BRASS)
	var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 8); g.add_theme_constant_override("v_separation", 8); v.add_child(g); var pr := E.price(140, "paint", at()); var sel := [car.paint]
	for k in COLOURS: var b := UI.btn("", func(): car.paint = Color(k[1]); sel[0] = car.paint; car._dirty = true; car.set_col(), "", 54); b.custom_minimum_size.x = 98; var sb := UI.box(Color(k[1]), 9, 2); b.add_theme_stylebox_override("normal", sb); b.add_theme_stylebox_override("hover", sb); b.add_theme_stylebox_override("pressed", sb); b.tint = UI.SALT; g.add_child(b)
	S.item(v, "Paint it", "Includes a repair", UI.money(pr), func(): if E.pay(pr, "Respray", "car"): was[0] = sel[0]; _sprayed(car, hot); S.close(), UI.tex("check"), hot and not Game.law.searching)
	pick = {undo = func(): car.paint = was[0]; car.set_col()}; S.closed.connect(func(): if is_instance_valid(car): car.paint = was[0]; car._dirty = true; car.set_col(), CONNECT_ONE_SHOT)
func _sprayed(car: Vehicle, hot: bool) -> void:
	car.fix(); car.dirt = 0.0; car.set_meta("painted", 1)
	if Game.audio: Game.audio.spray(car.global_position)
	if hot: Game.law.clear()
## Out of the car first, then it goes
func _part_with(car: Vehicle) -> void:
	if P.car == car: P.leave_car(true)
	Game.traffic.give(car)
func s_garage() -> void:
	if tab == "wardrobe": tab = ""; wardrobe(false); return
	var car := E.hold_car(); var v: VBoxContainer = S.panel(560, q.name, say("garage"), 1, "wrench", true); var c: VBoxContainer = S.scroll(v)
	if car:
		stage(car.global_position + Vector3(0, 0.6, 0), 6.0, 1.6, car.global_rotation.y + 0.6, 0.8); fix_row(c, car); var base: float = Vehicle.PRICE.get(car.id, 9000) * 0.05 + 300.0; if E.own.has("Redline Tyres"): base *= 0.7
		for u in [["engine", "Engine", 1.0, "Quicker, faster"], ["tyres", "Tyres and brakes", 0.6, "Grips harder, stops sooner"], ["armour", "Armour plates", 0.9, "Takes more punishment"]]:
			var lv: int = car.tuned.get(u[0], 0); var pr: float = roundf(base * u[2] * [1.0, 2.2, 4.0][mini(lv, 2)] / 10.0) * 10.0; S.item(c, u[1] + ("" if lv == 0 else "  level %d" % lv), u[3], UI.money(pr) if lv < 3 else "Best there is", func(): if E.pay(pr, u[1], "car"): car.tuned[u[0]] = lv + 1; S.again(), UI.tex("wrench"), lv >= 3)
		S.item(c, "Store the " + car.label(), "%d of 6 bays used" % E.garage.size(), "", func(): stash(car); S.again(), UI.tex("house"), E.garage.size() >= 6 or car.owner_tag.begins_with("story"))
	for i in E.garage.size(): var g: Dictionary = E.garage[i]; S.item(c, Vehicle.LABEL.get(g.id, g.id), "In bay %d" % (i + 1), "Take out", func(): S.close(); fetch(i, Nav.spot(q, "yard")), UI.tex("car"))
	S.item(c, "Office cot", "Sleep and save", "", func(): S.show_("sleep"), UI.tex("moon")); S.item(c, "Locker", "Change clothes", "", func(): tab = "wardrobe"; S.again(), UI.tex("shirt"))
func stash(car: Vehicle) -> void:
	if P.car == car: P.leave_car(true); P._leave_done(car)
	E.garage.append({id = car.id, col = car.paint.to_html(false), col2 = car.paint2.to_html(false), tuned = car.tuned.duplicate(), hp = car.hp / car.hp0}); Game.traffic.give(car)
func fetch(i: int, p: Vector3) -> Vehicle: var g: Dictionary = E.garage[i]; E.garage.remove_at(i); return bring(g, p)
func bring(g: Dictionary, p: Vector3) -> Vehicle:
	var h := Game.ray(p + Vector3(0, 3, 0), p - Vector3(0, 4, 0), 1); var at_: Vector3 = h.position if h.size() else p; var v: Vehicle = Game.traffic.take(g.id, Transform3D(Basis(Vector3.UP, float(g.get("yaw", 0.0))), at_ + Vector3(0, 0.08, 0)), Vehicle.PHYS, Color(g.col)); v.paint2 = Color(g.get("col2", "#c9c7c0")); v.tuned = g.get("tuned", {}).duplicate(); for k in v.tuned: v.tuned[k] = int(v.tuned[k])
	v.hp = v.hp0 * float(g.get("hp", 1.0)); v.owner_tag = "mine"; v.set_col(); v.park(); Game.hud.blip("mine", v, "car", UI.TIDE, false, "Your " + v.label()); return v
func s_dealer() -> void:
	var v: VBoxContainer = S.panel(520, "Brandt Motors", say("dealer"), 1, "car", true); var c: VBoxContainer = S.scroll(v); var a: Dictionary = Game.nav.poi("dealer", P.global_position); var f := Vector3(sin(a.yaw), 0, cos(a.yaw)); var show_at: Vector3 = a.pos + f * 2.4; var mine := E.hold_car()
	if mine and mine.owner_tag == "mine": var w := roundf(Vehicle.PRICE.get(mine.id, 9000) * 0.55 * lerpf(0.4, 1.0, mine.hp / mine.hp0) / 50.0) * 50.0; S.item(c, "Sell your " + mine.label(), "With papers", UI.money(w), func(): _part_with(mine); E.earn(w, "Sold " + mine.label(), "car"); S.again(), UI.tex("swap"), false, UI.GREEN)
	for n in CARS:
		var pr := E.price(Vehicle.PRICE[n], "dealer"); var T: Dictionary = Vehicle.TUNE[Vehicle.kind_res(n).meta.kind].duplicate(); T.merge(Vehicle.ONLY.get(n, {}), true); var b: UI.Btn = S.item(c, Vehicle.LABEL[n], "%d km/h   holds %d crates" % [int(float(T.top) * 3.6), Econ.CARGO.get(Vehicle.kind_res(n).meta.kind, 8)], UI.money(pr), buy_car.bind(n, pr, a, show_at))
		b.focus_entered.connect(preview.bind(n, show_at, a.yaw))
	preview(CARS[0], show_at, a.yaw)
func preview(n: String, p: Vector3, yaw: float) -> void:
	if demo and demo.id == n: return
	if demo: Game.traffic.give(demo)
	var h := Game.ray(p + Vector3(0, 3, 0), p - Vector3(0, 4, 0), 1); var o: Vector3 = h.position if h.size() else p; demo = Game.traffic.take(n, Transform3D(Basis(Vector3.UP, yaw + PI * 0.5), o + Vector3(0, 0.02, 0)), Vehicle.PHYS, Color(COLOURS[hash(n) % COLOURS.size()][1])); demo.owner_tag = "demo"; demo.park(); stage(o + Vector3(0, 0.6, 0), 6.4, 1.5, yaw + 0.5 if focus == Vector3.INF else ang, 0.8)
func buy_car(n: String, pr: float, _a: Dictionary, p: Vector3) -> void:
	preview(n, p, _a.yaw); if not E.pay(pr, Vehicle.LABEL[n], "car"): return
	demo.owner_tag = "mine"; Game.hud.blip("mine", demo, "car", UI.TIDE, false, "Your " + demo.label()); demo = null; S.close(); Game.hud.big("YOURS", Vehicle.LABEL[n], 3.0, UI.BRASS)
func s_pawn() -> void:
	var v: VBoxContainer = S.panel(540, "Pilot Pawn", say("pawn"), 1, "tag", true); var c: VBoxContainer = S.scroll(v); var car := E.hold_car()
	if car and car.owner_tag == "player": var w := roundf(Vehicle.PRICE.get(car.id, 9000) * 0.14 * lerpf(0.3, 1.0, car.hp / car.hp0) / 10.0) * 10.0; S.item(c, "Sell the %s outside" % car.label(), "No papers, no questions", UI.money(w), func(): _part_with(car); E.earn(w, "Sold a car, no papers", "crime"); S.again(), UI.tex("car"), false, UI.GREEN)
	for n in P.guns.keys():
		if n == "fist": continue
		var I: Dictionary = Arms.INFO[n]; var w := roundf(I.price * 0.4); S.item(c, "Sell " + I.label, "", UI.money(w), func(): _sell_gun(n, w); S.again(), UI.arm_tex(n), false, UI.GREEN)
	for n in ["bat", "crowbar", "wrench", "pistol"]: if not P.guns.has(n): var I: Dictionary = Arms.INFO[n]; var pr := roundf(I.price * 0.8); S.item(c, I.label, "Second hand", UI.money(pr), func(): if E.pay(pr, I.label, "weapons"): P.give_gun(n, 15, true); S.again(), UI.arm_tex(n))
func _sell_gun(n: String, w: float) -> void:
	P.guns.erase(n); E.earn(w, "Sold " + Arms.INFO[n].label, "weapons")
	if P.gun == n: P.select("fist")
func s_pharmacy() -> void:
	var v: VBoxContainer = S.panel(500, "Tidewell Pharmacy", say("clinic"), 1, "pill", true); var k := 0.5 if E.card.tier >= 3 else 1.0; var a := E.price(18 * k, "clinic"); var b := E.price(55 * k, "clinic")
	S.item(v, "Painkillers", "+25 health now", UI.money(a), func(): if P.hp < P.max_hp and E.pay(a, "Painkillers", "health"): P.hp = minf(P.hp + 25, P.max_hp); S.cash_now(), UI.tex("pill")); S.item(v, "Medkit to go", "+60 health when you need it. You carry %d of 5" % E.meds, UI.money(b), func(): if E.meds < 5 and E.pay(b, "Medkit", "health"): E.meds += 1; S.again(), UI.arm_tex("medkit"), E.meds >= 5); S.para(v, "Use medkits from the weapon ring.")
func s_clinic() -> void:
	var v: VBoxContainer = S.panel(560, q.name, say("clinic"), 1, "medic", true); var free: bool = E.card.tier >= 2; var pr := 0.0 if free else roundf((P.max_hp - P.hp) * 1.1); S.item(v, "See a doctor", "Back to full health", UI.money(pr) if pr > 0 else "Covered", func(): if pr <= 0.0 or E.pay(pr, "Doctor", "health"): P.hp = P.max_hp; S.again(), UI.tex("heart"), P.hp >= P.max_hp); cover(v)
func _card(_d) -> void: var v: VBoxContainer = S.panel(560, "Maren health card", "Renews every seven days", 1, "card", true); cover(v)
func cover(v: Control) -> void:
	v.add_child(UI.label("HEALTH CARD", 17, UI.BRASS, UI.bold))
	for i in range(1, 4): var C: Dictionary = Econ.CARD[i]; var on: bool = E.card.tier == i; S.item(v, C.n + ("  until day %d" % E.card.until if on else ""), C.t, "Yours" if on else UI.money(C.fee), func(): if E.join(i): S.again(), UI.arm_tex("card"), on)
	if E.card.tier == 0: S.para(v, "Without one, you pay for every night in hospital.")
func s_police() -> void:
	var v: VBoxContainer = S.panel(540, q.name, "Take a ticket", 1, "badge", true); var c: VBoxContainer = S.scroll(v); var none := true
	for n in E.evidence.keys(): var I: Dictionary = Arms.INFO[n]; var pr := maxf(roundf(I.price * 0.3), 10.0); none = false; S.item(c, I.label, "Held as evidence", UI.money(pr), func(): if E.pay(pr, "Evidence release", "fine"): var g: Dictionary = E.evidence[n]; E.evidence.erase(n); P.give_gun(n, int(g.ammo), true); S.again(), UI.arm_tex(n))
	if E.impound.size(): none = false; S.item(c, Vehicle.LABEL.get(E.impound.id, "Car"), "In the pound", UI.money(E.impound.fee), func(): if E.pay(E.impound.fee, "Impound fee", "fine"): var g: Dictionary = E.impound; E.impound = {}; S.close(); var a: Dictionary = Game.nav.poi("police", P.global_position); bring(g, a.pos + Vector3(sin(a.yaw), 0, cos(a.yaw)) * 5.0), UI.tex("car"))
	if none: S.para(c, "Nothing here for you. That's a good thing.")
func s_radio() -> void: var v: VBoxContainer = S.panel(520, "Radio Undertow", "101.9, on the wrong side of the harbour", 1, "mast", true); var pr := 400.0; S.para(v, "Nadia sells adverts between songs. A mention tonight brings people to your businesses tomorrow."); S.item(v, "Advert on the night show", "Your businesses earn 30% more for a day", UI.money(pr), func(): if E.pay(pr, "Radio advert", "property"): for b in E.own: if E.own[b].has("mood"): E.own[b].mood = minf(float(E.own[b].mood) + 0.3, 1.6); S.again(), UI.tex("mast"), E.own.keys().filter(func(x): return Econ.BIZ.has(x)).is_empty())
# ------------------------------------------------------------------ homes and businesses
func s_home() -> void:
	var n: String = q.name; if tab == "wardrobe": tab = ""; wardrobe(false); return
	var v: VBoxContainer = S.panel(500, n, "Yours" if E.own.has(n) else "For sale", 1, "house", true)
	if not E.own.has(n): S.para(v, {"Blue Door flat": "One room above a tailor. The door sticks when it rains.", "Fairlie loft": "Brick walls, big windows, and neighbours who mind their own business.", "Strand penthouse": "The whole top floor. You can see the lighthouse from the bath."}[n], 21, UI.SALT); S.item(v, "Buy it", "Sleep, save and change here", UI.money(E.prop_price(n)), func(): if E.buy_prop(n): S.close(), UI.tex("check")); return
	S.item(v, "Sleep", "Rest up and save", "", func(): S.show_("sleep"), UI.tex("moon")); S.item(v, "Wardrobe", "Change clothes", "", func(): tab = "wardrobe"; S.again(), UI.tex("shirt")); S.item(v, "Sell it", "", UI.money(E.prop_price(n) * 0.85), func(): E.own.erase(n); E.earn(E.prop_price(n) * 0.85, "Sold " + n, "property"); S.close(), UI.tex("swap"), false, UI.GREEN)
func _sleep(_d) -> void:
	var v: VBoxContainer = S.panel(460, "Get some sleep", "", 0, "moon"); for o in [["Until morning", 7.0], ["Until noon", 12.0], ["Until evening", 19.0], ["Until midnight", 23.9]]: S.item(v, o[0], "", "%02d:%02d" % [int(o[1]), int(fmod(o[1], 1.0) * 60)], func(): rest(o[1]))
func rest(h: float) -> void:
	S.close(); P.input.locked = true; Game.hud.fade(1.0, 0.6); await Game.main.get_tree().create_timer(0.9).timeout; var d: float = fposmod(h - Game.sky.hour, 24.0); E.skip(d); P.hp = P.max_hp; P.stamina = 100.0; Game.sky._sky_t = 0.0; Store.save(0); await Game.main.get_tree().create_timer(0.7).timeout; Game.hud.fade(0.0, 0.9); P.input.locked = false; Game.hud.toast("Rested. Game saved", "save")
func s_biz() -> void:
	var n: String = q.name; var v: VBoxContainer = S.panel(540, n, "Yours" if E.own.has(n) else "For sale", 1, "case", true)
	if not E.own.has(n): S.item(v, "Buy the business", "About %s a day" % UI.money(Econ.BIZ[n][1]), UI.money(E.prop_price(n)), func(): if E.buy_prop(n): S.close(), UI.tex("check"))
	else:
		var o: Dictionary = E.own[n]; S.row(v, "Takings per day", UI.money(E.daily(n)), UI.GREEN); S.row(v, "How business is going", "Slow" if o.mood < 0.8 else ("Busy" if o.mood > 1.2 else "Steady")); S.item(v, "Empty the till", "It fills up after four days", UI.money(o.till), func(): E.collect(n); S.again(), UI.tex("cash"), o.till < 1.0, UI.GREEN); var up: float = roundf(Econ.BIZ[n][0] * 0.4 * o.lv / 50.0) * 50.0
		S.item(v, "Refurbish  level %d" % o.lv, "45% more a day", UI.money(up) if o.lv < 3 else "Done", func(): if E.pay(up, n + " refurbishment", "property"): o.lv += 1; S.again(), UI.tex("wrench"), o.lv >= 3); S.item(v, "Hire a manager", "Pays the takings into your bank, keeps 12%", UI.money(1500) if not o.mgr else "Hired", func(): if E.pay(1500, "Manager", "property"): o.mgr = true; S.again(), UI.tex("bank"), o.mgr); S.item(v, "Hire a guard", "Keeps the Tallymen out of the till", UI.money(900) if not o.guard else "Hired", func(): if E.pay(900, "Guard", "property"): o.guard = true; S.again(), UI.tex("shield"), o.guard)
	if n == "Redline Tyres": var car := E.hold_car(); if car and car.owner_tag == "player": var w := roundf(Vehicle.PRICE.get(car.id, 9000) * 0.2 * lerpf(0.3, 1.0, car.hp / car.hp0) / 10.0) * 10.0; S.item(v, "Sell the %s for parts" % car.label(), "No papers, no questions", UI.money(w), func(): _part_with(car); E.earn(w, "Sold a car, no papers", "crime"); S.again(), UI.tex("car"), false, UI.GREEN)
func _property(_d) -> void:
	var v: VBoxContainer = S.panel(600, "Property", "Prices are at %d%% of normal" % int(E.prop_k * 100), 1, "house", true); var c: VBoxContainer = S.scroll(v)
	for n in Econ.HOMES.keys() + Econ.BIZ.keys(): var mine: bool = E.own.has(n); var p: Dictionary = Game.nav.named(n); S.item(c, n, ("In the till: " + UI.money(E.own[n].till) if Econ.BIZ.has(n) else "Yours") if mine else ("About %s a day" % UI.money(Econ.BIZ[n][1]) if Econ.BIZ.has(n) else "A place to sleep and save"), "Yours" if mine else UI.money(E.prop_price(n)), func(): Game.hud.waypoint(E.door(p).pos); S.close(); Game.hud.toast(n + " marked", "pin"), UI.tex("house" if Econ.HOMES.has(n) else "case"), false, UI.GREEN if mine else UI.BRASS)
# ------------------------------------------------------------------ bank, market, taxi
func s_bank() -> void: _bank(null)
func _bank(_d) -> void:
	var v: VBoxContainer = S.panel(540, "Ledger Bank", "Savings earn 0.4% a day", 1, "bank", true); S.row(v, "Account", UI.money(E.bank), UI.TIDE, 26); S.row(v, "Loan", UI.money(E.loan), UI.RUST if E.loan > 0 else UI.SALT, 26); var mx := maxf(roundf((E.worth() + 1500.0) * 0.5 / 100.0) * 100.0, 500.0); v.add_child(HSeparator.new())
	for o in [["Pay in everything", "dep", 1.0], ["Pay in half", "dep", 0.5], ["Take out everything", "wd", 1.0], ["Take out half", "wd", 0.5]]:
		var n: float = floorf((E.cash if o[1] == "dep" else E.bank) * o[2]); S.item(v, o[0], "", UI.money(n), func(): move(n if o[1] == "dep" else -n); S.again(), null, n < 1.0)
	S.item(v, "Borrow", "1.2% a day. You can owe up to " + UI.money(mx), UI.money(500), func(): E.loan += 500.0; E.cash += 500.0; E.note(500, "Loan", "bank"); E.changed.emit(); S.again(), null, E.loan + 500.0 > mx); var due := minf(E.loan, E.cash); S.item(v, "Pay back", "", UI.money(due), func(): E.loan -= due; E.cash -= due; E.note(-due, "Loan repaid", "bank"); E.changed.emit(); S.again(), null, due < 1.0)
func move(n: float) -> void: E.cash -= n; E.bank += n; E.changed.emit(); if Game.audio: Game.audio.ui("cash")
func _market(n: String) -> void:
	var car := E.hold_car(); var v: VBoxContainer = S.panel(760, n, ("%s, room for %d more" % [car.label(), E.cargo_room(car)]) if car else "Bring a vehicle to load", 1, "crate", true); var c: VBoxContainer = S.scroll(v); var has := E.cargo_of(car)
	for g in Econ.GOODS:
		var pr := E.good_price(n, g); var usual: float = Econ.GOODS[g][1]; var k := pr / usual; var h := HBoxContainer.new(); c.add_child(h); h.add_child(S._ic(Econ.GOODS[g][2], 36, UI.BRASS)); var t := VBoxContainer.new(); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; t.add_theme_constant_override("separation", -4); h.add_child(t); t.add_child(UI.label(Econ.GOODS[g][0], 23)); t.add_child(UI.label("cheap" if k < 0.85 else ("dear" if k > 1.15 else "normal"), 17, UI.GREEN if k < 0.85 else (UI.RUST if k > 1.15 else UI.DIM), UI.med)); var l := UI.label(UI.money(pr), 24, UI.BRASS, UI.bold); l.custom_minimum_size.x = 74; h.add_child(l); var w := UI.label("× %d" % int(has.get(g, 0)), 22, UI.SALT if has.has(g) else Color(UI.SALT, 0.3)); w.custom_minimum_size.x = 52; h.add_child(w)
		for o in [["+1", 1], ["+10", 10], ["Sell 1", -1], ["Sell all", -int(has.get(g, 0))]]:
			var b := UI.btn(o[0], func(): if E.trade(n, g, o[1], car): S.again(), "", 46); b.custom_minimum_size.x = 74 if o[1] <= 0 else 60; b.disabled = car == null or (o[1] > 0 and (E.cargo_room(car) < o[1] or E.cash + E.bank < pr * o[1])) or (o[1] <= 0 and int(has.get(g, 0)) < maxi(-o[1], 1)); h.add_child(b)
	S.para(v, "Prices move when you trade. Read the news at a kiosk or on your phone to find the best route.", 17)
func _taxi(_d) -> void:
	var v: VBoxContainer = S.panel(520, "Maren Cabs", "Skip the traffic", 1, "taxi", true); if Game.law.level > 0: S.para(v, "\"Not with that many sirens behind you, friend.\""); return
	if P.state != Player.FOOT or (Game.story and Game.story.has_method("on_job") and Game.story.on_job()): S.para(v, "\"Call us when you've got a minute to stand still.\""); return
	var c: VBoxContainer = S.scroll(v); var L := []
	if Game.hud.blips.has("mark"): L.append(["Your waypoint", Game.hud.blip_pos(Game.hud.blips.mark), "pin"])
	L.append(["Calloway garage", E.door(Game.nav.poi("garage", Vector3.ZERO)).pos, "wrench"])
	for n in Econ.HOMES: if E.own.has(n): L.append([n, E.door(Game.nav.named(n)).pos, "house"])
	for k in [["plaza", "Clock Market"], ["pier", "Strand Pier"], ["park", "Lantern Park"], ["bank", "Ledger Bank"], ["dealer", "Brandt Motors"], ["hospital", "St. Aldwyn Hospital"], ["light", "Calder Point Light"], ["lookout", "Beacon Lookout"], ["farm", "Harrow Farm"]]: L.append([k[1], Game.nav.poi(k[0], P.global_position).pos, "flag"])
	for o in L: var d: float = P.global_position.distance_to(o[1]); if d > 90.0: var pr := roundf(6.0 + d * 0.022); S.item(c, o[0], "%.1f km" % (d * 0.001), UI.money(pr), func(): if E.pay(pr, "Taxi", "travel"): ride(o[1], d), UI.tex(o[2]))
func ride(p: Vector3, d: float) -> void:
	S.close(); P.input.locked = true; Game.hud.fade(1.0, 0.6); await Game.main.get_tree().create_timer(0.8).timeout; E.skip(d / 9000.0); var i: int = Game.nav.near_walk(p); var w: Vector3 = Game.nav.g.walk[i] if i >= 0 and Game.nav.g.walk[i].distance_to(p) < 60.0 else p; await Game.main.place(w, 0.0); await Game.main.get_tree().create_timer(0.5).timeout; Game.hud.fade(0.0, 0.7); P.input.locked = false
