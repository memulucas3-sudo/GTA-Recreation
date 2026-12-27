class_name Shops extends RefCounted
## The counters: food, clothes, weapons, paint, garage, dealer, bank, property, clinic, market, taxi.
var S; var q := {}; var demo: Vehicle; var dress0 := {}; var focus := Vector3.INF; var ang := 0.0; var dist := 4.0; var high := 1.2; var shift := 0.6; var tab := ""; var kind_i := 0; var pick := {}
const MENU := {"Perch Burger": [["Double perch stack", 13, 55, "Two fillets, one bad decision"], ["Cheese perch", 9, 35, "The classic"], ["Salt fries", 5, 18, "With actual salt"], ["Lime float", 4, 12, "Mostly foam"]], "Slab Pizza": [["Whole slab", 16, 70, "Feeds four, or you"], ["Anchovy slice", 6, 26, "An acquired taste"], ["Garlic knots", 5, 18, "Six in a bag"]], "Copperline Coffee": [["Flat white", 5, 12, "You'll run for longer"], ["Cinnamon bun", 5, 22, "Still warm"], ["Breakfast roll", 9, 40, "Egg, bacon, regret"]], "Noodle Pier": [["Harbour ramen", 14, 62, "Whatever came in this morning"], ["Chilli noodles", 10, 42, "Bring a napkin"], ["Prawn crackers", 4, 14, "Loud"]], "Cinder BBQ": [["Rack of ribs", 19, 80, "Smoked since yesterday"], ["Brisket roll", 11, 46, "Falls apart. So will you"], ["Burnt ends", 8, 30, "The best bit"]], "Kettle & Crumb": [["Pot of tea", 4, 12, "Strong"], ["Cheese toastie", 7, 32, "Cut in triangles"], ["Lemon cake", 6, 24, "Gran's recipe, allegedly"]], "Osei's Kitchen": [["Jollof and chicken", 12, 65, "Abena's mother doesn't do small plates"], ["Kelewele", 6, 26, "Spiced fried plantain"], ["Ginger beer", 4, 14, "It bites"]], "Saffron House": [["Lamb biryani", 17, 78, "Lift the lid slowly"], ["Butter chicken", 14, 60, "With two naans"], ["Mango lassi", 5, 18, "Cold"]], "Beacon Stop": [["Hot dog", 5, 22, "Been turning since noon"], ["Energy drink", 4, 10, "Tastes blue"], ["Crisps", 3, 9, "Air, mainly"]]}
## What the places without a menu of their own serve; a fifth number = how strong it is
const HOUSE := {"bar": [["Slipway lager", 5, 6, "Cold, at least", 1.0], ["Harbour stout", 7, 10, "A meal, in its way", 1.2], ["Dark rum", 8, 4, "What sailors swear by, and at", 1.7], ["Fisherman's breakfast", 11, 2, "Whisky, an egg, no questions", 2.4], ["Salted peanuts", 3, 8, "Everybody's hands have been in these"], ["Ginger beer", 4, 14, "You're driving"]],
	"cafe": [["Black coffee", 3, 10, "Hot, brown, honest"], ["Bacon roll", 7, 36, "Brown sauce or go home"], ["Slice of cake", 5, 20, "It was fresh this morning"]], "diner": [["Fish supper", 13, 62, "In yesterday's Ledger"], ["All-day breakfast", 11, 55, "Also served at night"], ["Milkshake", 5, 16, "The spoon stands up"]],
	"grocer": [["Cheese and pickle roll", 5, 24, "Mostly pickle"], ["Tinned sardines", 3, 14, "Eat them outside, please"], ["Pint of milk", 2, 10, "Goes off tomorrow"], ["Bottle of rum", 16, 3, "Paper bag included", 2.8]], "Salt Scoop": [["Sea salt caramel, two scoops", 6, 22, "People queue for this"], ["Liquorice cone", 4, 14, "People don't queue for this"], ["Hot chocolate", 5, 18, "With a biscuit"]],
	"Paper Lantern": [["Pork dumplings", 9, 40, "Eight, unless you look hungry"], ["Hot and sour soup", 7, 32, "Clears the head"], ["Jasmine tea", 3, 10, "Pot for one"]], "Hook Line Bait": [["Tub of ragworm", 4, -3, "That is bait. You know that"], ["Flask of soup", 5, 24, "What the regulars drink"], ["Bottle of rum", 16, 3, "For the cold", 2.8]], "Gannet News": [["Chocolate bar", 2, 9, "Slightly melted"], ["Energy drink", 4, 10, "Tastes blue"], ["Mints", 1, 2, "You could use one"]],
	"Night Heron": [["Night Heron", 14, 5, "Gin, and something the colour of the harbour", 2.0], ["Wrong Boat", 13, 5, "Tequila. You'll wake up on it", 2.2], ["Tap water", 0, 6, "The barman sighs"]], "Moth & Flame": [["Candle Snuffer", 13, 4, "It's on fire. Blow first", 2.3], ["House red", 8, 6, "From a box, with dignity", 1.3], ["Olives", 6, 14, "Four of them"]]}
const WEAR := {
	"jude": [["work", "Work clothes", 0, []], ["tee", "Harbour tee", 35, ["tee_m", "arms_m", "jeans_m", "sneaker_m"], ["#8d3a32", "#31435c", "#b9b5ac"]], ["shorts", "Strand shorts", 48, ["tee_m", "arms_m", "shorts_m", "legs_m", "sneaker_m"], ["#d8d2c4", "#4a5a74", "#b9b5ac"]], ["hoodie", "Dock hoodie", 85, ["hoodie_m", "hands_jude", "jeans_m", "sneaker_m"], ["#3d5a45", "#26303f", "#1c1c1e"]], ["track", "Night shift set", 110, ["hoodie_m", "hands_jude", "joggers_m", "sneaker_m"], ["#2c2f36", "#2b2a2e", "#b9b5ac"]], ["flannel", "Foundry flannel", 125, ["flannel_m", "hands_jude", "jeans_m", "boot_m"], ["#7a2f28", "#5b523f", "#5a3d28"]], ["bomber", "Quay bomber", 260, ["bomber_m", "hands_jude", "cargo_m", "boot_m"], ["#39443a", "#33342f", "#2a1d16"]], ["suit", "Crownpoint suit", 980, ["suit_m", "hands_jude", "chinos_m", "oxford_m"], ["#23262c", "#23262c", "#1a1210"]]],
	"wren": [["work", "Work clothes", 0, []], ["tee", "Harbour tee", 35, ["tee_f", "arms_f", "jeans_f", "sneaker_f"], ["#2f4a68", "#31435c", "#b9b5ac"]], ["shorts", "Strand shorts", 48, ["tee_f", "arms_f", "shorts_f", "legsfull_f", "sneaker_f"], ["#d8d2c4", "#4a5a74", "#b9b5ac"]], ["run", "Runner's kit", 90, ["tank_f", "armsfull_f", "leggings_f", "sneaker_f"], ["#b55f3c", "#2b2a2e", "#b9b5ac"]], ["hoodie", "Undertow hoodie", 85, ["hoodie_f", "hands_wren", "jeans_f", "sneaker_f"], ["#5b3b62", "#26303f", "#1c1c1e"]], ["dress", "Saturday dress", 160, ["dress_f", "armsfull_f", "legs_f", "flat_f"], ["#7a2f28", "#7a2f28", "#2a1d16"]], ["coat", "Long coat", 420, ["coat_f", "hands_wren", "trousers_f", "oxford_f"], ["#8a7450", "#26282d", "#1a1414"]], ["blazer", "Crownpoint blazer", 860, ["blazer_f", "hands_wren", "trousers_f", "oxford_f"], ["#2f3547", "#26282d", "#1a1414"]]]}
const COLOURS := [["Brick", "#8c1c13"], ["Harbour blue", "#1d3a5f"], ["Coal", "#17191c"], ["Salt", "#d9d4c5"], ["Slate", "#4b4f54"], ["Kelp", "#2f5d50"], ["Rust", "#a34a1c"], ["Mustard", "#b98a1a"], ["Plum", "#4a2140"], ["Sky", "#6f9bb5"], ["Sand", "#a08a63"], ["Lime", "#7d9a2c"], ["Coral", "#c4574a"], ["Pearl", "#b5b8ba"], ["Pine", "#22382c"], ["Rose", "#a8717c"]]
const CARS := ["pipkin", "kestrel", "corvane", "haulette", "drover", "highmoor", "brawler", "vantro", "serrano"]
func _init(s) -> void: S = s
var P: Player:
	get: return Game.player
var E: Econ:
	get: return Game.econ
## Somebody stands at the counter of a room (world/rooms.gd)
const WHAT := {"cafe": "food", "diner": "food", "bar": "food", "grocer": "food", "clothes": "clothes", "pharmacy": "pharmacy", "clinic": "clinic", "books": "books", "records": "records", "guns": "weapons", "pawn": "pawn", "bank": "bank", "office": "office", "laundry": "laundry", "arcade": "arcade", "gym": "gym", "hardware": "hardware", "florist": "florist", "flat": "home", "lobby": "lobby"}
var room: Rooms.Room
func counter(R: Rooms.Room) -> void:
	room = R; var p := R.poi.duplicate(); if p.is_empty(): p = {name = R.title(), kind = WHAT[R.kind], x = R.xf.origin.x, z = R.xf.origin.z, district = Nav.district(R.xf.origin)}
	if p.name == "": p.name = {"cafe": "Corner cafe", "diner": "Diner", "bar": "Bar", "grocer": "Corner shop", "clothes": "Clothes", "pharmacy": "Pharmacy", "clinic": "Surgery", "books": "Books", "records": "Records", "guns": "Guns", "pawn": "Pawnbroker", "bank": "Bank", "laundry": "Laundry", "arcade": "Arcade", "gym": "Gym", "hardware": "Hardware", "florist": "Flowers"}.get(R.kind, "Reception")
	p.room = R.kind; q = p; tab = ""; S.show_("shop", p)
func closet(p: Dictionary) -> void: q = p; tab = "wardrobe"; S.show_("shop", p)
func shop(p: Dictionary) -> void: room = null; q = p; tab = ""; S.show_("shop", p)
func market(n: String) -> void: S.show_("market", n)
func use_medkit() -> void: if E.meds > 0 and P.hp < P.max_hp: E.meds -= 1; P.hp = minf(P.hp + 60.0, P.max_hp); Game.hud.toast("Patched up. %d left" % E.meds, "medic")
func say(k: String) -> String:
	var she: bool = hash(q.get("name", "")) % 2 == 1; if room and is_instance_valid(room.keeper): she = room.keeper.look.sex == 0
	var l := Lines.pick(k, {voice = "fa" if she else "mb"}, "shop"); if Game.audio and l[1]: Game.audio.voice(l[1], null)
	return l[0]
# ------------------------------------------------------------------ looking at things while the game is paused
func stage(p: Vector3, d: float, h: float, a: float, side := 0.6) -> void: focus = p; dist = d; high = h; ang = a; shift = side; Game.cam.cine = true; tick(0.0)
func tick(dt: float) -> void:
	if focus == Vector3.INF: return
	ang += dt * 0.25; var o := Vector3(sin(ang), 0, cos(ang)); var c := focus + o * dist + Vector3(0, high, 0); var r := Vector3.UP.cross(o).normalized(); var h := Game.ray(focus + Vector3(0, 0.8, 0), c, 1); if h.size(): c = h.position + (focus - c).normalized() * 0.25
	Game.cam.fov = 48.0; Game.cam.look_at_from_position(c, focus + r * dist * shift * 0.42 + Vector3(0, high * 0.25, 0))
func end() -> void:
	if focus != Vector3.INF and Game.cam: Game.cam.cine = false          # only a shop's own view: the title screen and scenes keep theirs
	focus = Vector3.INF
	if demo: Game.traffic.give(demo); demo = null
	if dress0.size(): P.dress(dress0); dress0 = {}
# ------------------------------------------------------------------ one screen per kind of shop
func _shop(p: Dictionary) -> void: q = p; call("s_" + {"station": "police", "hospital": "clinic"}.get(p.kind, p.kind))
func at() -> Vector3: return Vector3(float(q.x), 0, float(q.z))
func s_food() -> void:
	var v: VBoxContainer = S.panel(520, q.name, say("food"), 1, "food", true); var c: VBoxContainer = S.scroll(v); for m in MENU.get(q.name, HOUSE.get(q.name, HOUSE.get(q.get("room", ""), MENU["Perch Burger"]))): var pr := E.price(m[1], "food", at()) if m[1] > 0 else 0.0; S.item(c, m[0], "%s  (%s%d health)" % [m[3], "+" if m[2] >= 0 else "−", absi(m[2])], UI.money(pr) if pr > 0.0 else "Free", eat.bind(m, pr))
var drinks := 0
func eat(m: Array, pr: float) -> void:
	if m.size() > 4 or m[2] < 5:
		if pr > 0.0 and not E.pay(pr, m[0], "food"): return
		P.hp = clampf(P.hp + m[2], 5.0, P.max_hp); S.cash_now(); if Game.audio: Game.audio.ui("eat")
		if m.size() > 4: P.rig.upper().play("drink", 0.2, false); Game.cam.tipsy = minf(Game.cam.tipsy + float(m[4]), 9.0); if Game.cam.tipsy > 7.6: S.close(); blackout()
		return
	if P.hp >= P.max_hp and P.stamina > 95.0: Game.hud.toast("You're full", "food"); return
	if E.pay(pr, m[0], "food"): P.hp = minf(P.hp + m[2], P.max_hp); P.stamina = 100.0; Game.cam.tipsy = maxf(Game.cam.tipsy - 1.0, 0.0); S.cash_now(); if Game.audio: Game.audio.ui("eat")
func s_fuel() -> void:
	var v: VBoxContainer = S.panel(520, "Beacon Stop", "Open all hours", 1, "fuel", true); var c: VBoxContainer = S.scroll(v); var car := E.hold_car()
	if car: S.item(c, "Nitro bottle", "Three shots for your " + car.label(), UI.money(180), func(): if E.pay(180, "Nitro", "car"): car.set_meta("nitro", int(car.get_meta("nitro", 0)) + 3); S.cash_now(), UI.tex("bolt")); S.item(c, "Car wash", "Get the harbour off it", UI.money(8), func(): if E.pay(8, "Car wash", "car"): car.dirt = 0.0; car._dirty = true; S.cash_now(), UI.tex("spray")); fix_row(c, car)
	for m in MENU["Beacon Stop"]: var pr := E.price(m[1], "food", at()); S.item(c, m[0], "%s  (+%d health)" % [m[3], m[2]], UI.money(pr), eat.bind(m, pr))
	S.item(c, "Fire bottle", "For the barbecue, obviously", UI.money(140), func(): if E.pay(140, "Fire bottle", "weapons"): P.give_gun("molotov", 1, true); S.cash_now(), UI.arm_tex("molotov"))
func fix_row(c: Control, car: Vehicle) -> void: var k := 1.0 - car.hp / car.hp0; var pr := roundf(k * (Vehicle.PRICE.get(car.id, 9000) * 0.04 + 80.0)) + (0.0 if k < 0.02 else 20.0); S.item(c, "Repair", car.label() + (" is in good shape" if k < 0.02 else ": %d%% damaged" % int(k * 100)), UI.money(pr), func(): if E.pay(pr, "Repairs", "car"): car.fix(); S.again(), UI.tex("wrench"), k < 0.02)
func s_weapons() -> void:
	var v: VBoxContainer = S.panel(640, q.name, say("weapons"), 1, "gun", true); var c: VBoxContainer = S.scroll(v); var need := 0.0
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
	if room and Game.rooms.here == room: P.yaw = room.yaw(0.0); P.want = P.yaw; P.rotation.y = P.yaw                # turned to the room, where there is space to look at oneself
	stage(P.global_position + Vector3(0, 0.95, 0), 2.7, 0.35, P.yaw + 0.25, 0.9)
	for w in WEAR[P.who]:
		var mine: bool = w[0] in E.outfits; if not sell and not mine: continue
		var pr := E.price(w[2], "clothes", at()) if sell else 0.0; var b: UI.Btn = S.item(c, w[1], "Wearing it" if E.wearing == w[0] else ("Yours" if mine else ""), "" if mine else UI.money(pr), _wear.bind(w, pr))
		b.focus_entered.connect(func(): P.dress(look_of(w)))
func _wear(w: Array, pr: float) -> void:
	if not w[0] in E.outfits:
		if not E.pay(pr, w[1], "clothes"): return
		E.outfits.append(w[0])
	E.wearing = w[0]; dress0 = look_of(w); P.dress(dress0); _unseen("Nobody is looking for those clothes"); S.again()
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
	var v: VBoxContainer = S.panel(540, q.name, say("pawn"), 1, "tag", true); var c: VBoxContainer = S.scroll(v); var car := E.hold_car()
	if car and car.owner_tag == "player": var w := roundf(Vehicle.PRICE.get(car.id, 9000) * 0.14 * lerpf(0.3, 1.0, car.hp / car.hp0) / 10.0) * 10.0; S.item(c, "Sell the %s outside" % car.label(), "No papers, no questions", UI.money(w), func(): _part_with(car); E.earn(w, "Sold a car, no papers", "crime"); S.again(), UI.tex("car"), false, UI.GREEN)
	for n in P.guns.keys():
		if n == "fist": continue
		var I: Dictionary = Arms.INFO[n]; var w := roundf(I.price * 0.4); S.item(c, "Sell " + I.label, "", UI.money(w), func(): _sell_gun(n, w); S.again(), UI.arm_tex(n), false, UI.GREEN)
	if q.name == "Volt Electronics": _perk(c, "scanner", "Police scanner", "You shake them off a third faster", 380, "radio")
	if q.name == "Key & Lock": _perk(c, "lock", "Set of picks", "Locked cars open without a sound", 220, "lock")
	for n in ["bat", "crowbar", "wrench", "pistol"]: if not P.guns.has(n): var I: Dictionary = Arms.INFO[n]; var pr := roundf(I.price * 0.8); S.item(c, I.label, "Second hand", UI.money(pr), func(): if E.pay(pr, I.label, "weapons"): P.give_gun(n, 15, true); S.again(), UI.arm_tex(n))
func _sell_gun(n: String, w: float) -> void:
	P.guns.erase(n); E.earn(w, "Sold " + Arms.INFO[n].label, "weapons")
	if P.gun == n: P.select("fist")
func s_pharmacy() -> void:
	var v: VBoxContainer = S.panel(500, q.name, say("clinic"), 1, "pill", true); var k := 0.5 if E.card.tier >= 3 else 1.0; var a := E.price(18 * k, "clinic"); var b := E.price(55 * k, "clinic")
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
	if tab == "serve": call("s_" + WHAT[q.room]); return
	var n: String = q.name; var v: VBoxContainer = S.panel(540, n, "Yours" if E.own.has(n) else "For sale", 1, "case", true)
	if q.has("room"): S.item(v, Rooms.DESK[q.room][0], "What everybody else comes in for", "", func(): tab = "serve"; S.again(), UI.tex(Rooms.DESK[q.room][1]))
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
# ------------------------------------------------------------------ the smaller trades
## Changed, washed, gone: whoever was looking for you is looking for somebody else
func _unseen(why: String) -> void: if Game.law.level in [1, 2] and Game.law.searching: Game.law.clear(true); Game.hud.toast(why, "shirt")
## One drink too many
func blackout() -> void:
	P.input.locked = true; Game.hud.fade(1.0, 1.6); await Game.main.get_tree().create_timer(2.0).timeout; E.skip(fposmod(7.4 - Game.sky.hour, 24.0)); Game.cam.tipsy = 1.6; P.hp = maxf(P.hp * 0.6, 25.0); var lost := floorf(minf(E.cash * 0.2, randf_range(12.0, 90.0))); if lost > 0.0: E.cash -= lost; E.note(-lost, "Last night", "other"); E.changed.emit()
	var L := [Vector3(209, 10.4, -72), Vector3(-136, 3.8, 790), Vector3(-448, 6.3, 214), Vector3(-1010, 3.4, 80), Vector3(20, 2.6, 712)]; L.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_to(P.global_position) < b.distance_to(P.global_position)); await Game.main.place(L[randi() % 2], randf() * TAU); await Game.main.get_tree().create_timer(0.8).timeout
	Game.hud.fade(0.0, 1.8); P.input.locked = false; P.rig.play("up_back", 0.0, 1.0, true); Game.hud.big("THE MORNING AFTER", "You don't remember walking here" + (". %s is missing too" % UI.money(lost) if lost > 0.0 else ""), 4.5, UI.BRASS); if P.stats is Dictionary: P.stats["blackouts"] = int(P.stats.get("blackouts", 0)) + 1
func s_laundry() -> void:
	var v: VBoxContainer = S.panel(500, q.name, "Forty minutes, warm", 1, "shirt", true); var bad: bool = P.rig.wounds.size() > 0 or P.hp < P.max_hp * 0.8
	S.item(v, "Wash what you're wearing", "Blood comes out if you're quick" if bad else "It could do with it", UI.money(4), func(): if E.pay(4, "Laundry", "other"): S.close(); _wait(0.67, func(): P.rig.heal(); P.rig.fx(0.0, 0.0, 0.0); _unseen("Clean clothes. Nobody remembers a clean shirt"); Game.hud.toast("Clean and dry", "shirt")), UI.tex("shirt")); S.para(v, "Bloodstained clothes get talked about. Clean ones don't.")
## The clock moves on while the picture is dark
func _wait(hours: float, then: Callable) -> void: P.input.locked = true; Game.hud.fade(1.0, 0.5); await Game.main.get_tree().create_timer(0.9).timeout; E.skip(hours); then.call(); await Game.main.get_tree().create_timer(0.3).timeout; Game.hud.fade(0.0, 0.7); P.input.locked = false
func s_gym() -> void:
	var fit := int(E.perk("fit")); var today: bool = int(E.perks.get("trained", -1)) == int(Game.sky.day); var v: VBoxContainer = S.panel(540, q.name, "Towels are extra", 1, "fist", true); S.row(v, "Strength", "%d of 5" % fit, UI.GREEN, 24); S.row(v, "Your blows land", "%d%% harder" % (fit * 6)); S.row(v, "Health", "up to %d" % (100 + fit * 5))
	for o in [["Heavy bag", "An hour on the bag. Your hands will hate you", 20], ["Free weights", "An hour under the bar. So will your back", 20]]: S.item(v, o[0], o[1] if fit < 5 else "There's nothing left to teach you", UI.money(o[2]), func(): if E.pay(o[2], "Training", "health"): S.close(); _wait(1.0, _trained), UI.tex("fist"), today or fit >= 5)
	if today and fit < 5: S.para(v, "Enough for today. Come back tomorrow.")
func _trained() -> void: E.perks["fit"] = E.perk("fit") + 1.0; E.perks["trained"] = int(Game.sky.day); fitness(); P.stamina = 20.0; P.hp = P.max_hp; Game.hud.big("STRONGER", "Strength %d of 5" % int(E.perk("fit")), 3.0, UI.GREEN)
func fitness() -> void: P.max_hp = 100.0 + 5.0 * E.perk("fit")
func s_hardware() -> void:
	var v: VBoxContainer = S.panel(560, q.name, "Mind the ladder", 1, "wrench", true); var c: VBoxContainer = S.scroll(v)
	for n in ["wrench", "crowbar", "bat", "molotov"]: var I: Dictionary = Arms.INFO[n]; var has: bool = P.guns.has(n) and I.kind == "melee"; var pr := E.price(I.price, "weapons", at()); S.item(c, I.label, {"wrench": "For pipes, mostly", "crowbar": "Opens things", "bat": "The sports shelf is over there", "molotov": "Lamp oil, a bottle and a rag. Sold separately"}[n], "Yours" if has else UI.money(pr), func(): if E.pay(pr, I.label, "weapons"): P.give_gun(n, 1, true); S.again(), UI.arm_tex(n), has)
	_perk(c, "lock", "Set of picks", "Locked cars open without a sound", 220, "lock"); var car := E.hold_car(); if car: fix_row(c, car)
func _perk(c: Control, k: String, n: String, t: String, base: float, ic: String) -> void: var has := E.perk(k) > 0.0; var pr := E.price(base, "", at()); S.item(c, n, t, "Yours" if has else UI.money(pr), func(): if E.pay(pr, n, "other"): E.perks[k] = 1.0; S.again(), UI.tex(ic), has)
func s_florist() -> void:
	var v: VBoxContainer = S.panel(500, q.name, "Cut this morning", 1, "tag", true); var n := int(E.perk("flowers")); var pr := E.price(12, "", at()); S.item(v, "Bunch of flowers", "Give them to somebody in the street. You carry %d of 5" % n, UI.money(pr), func(): if E.pay(pr, "Flowers", "other"): E.perks["flowers"] = E.perk("flowers") + 1.0; S.again(), UI.tex("heart"), n >= 5); S.para(v, "People tell you things when you hand them flowers.")
func s_books() -> void:
	var v: VBoxContainer = S.panel(540, q.name, "No reading without buying", 1, "chart", true); var c: VBoxContainer = S.scroll(v); var left: Array = _floats_left()
	S.item(c, "Tide tables, 1926", "Somebody has marked where a glass float washed up" if left.size() else "You've found every float in it", UI.money(45), func(): if E.pay(45, "Tide tables", "other"): var p: Vector3 = left[0]; Game.hud.waypoint(p); S.close(); Game.hud.toast("Glass float marked on your map", "float"), UI.tex("float"), left.is_empty())
	S.item(c, "The quiet lock", "By a retired gentleman of Foundry Reach. Locked cars open without a sound", "Yours" if E.perk("lock") > 0.0 else UI.money(180), func(): if E.pay(180, "The quiet lock", "other"): E.perks["lock"] = 1.0; S.again(), UI.tex("lock"), E.perk("lock") > 0.0)
	S.item(c, "A paperback", "Two hours gone, and you feel better for it", UI.money(8), func(): if E.pay(8, "Paperback", "other"): S.close(); _wait(2.0, func(): P.hp = minf(P.hp + 20.0, P.max_hp); Game.hud.toast(["The butler did it", "It was the lighthouse keeper all along", "You liked the dog best", "Nobody marries anybody in the end"][randi() % 4], "chart")), UI.tex("chart")); S.item(c, "The Maren Ledger", "Today's news and prices", UI.money(2), func(): if E.pay(2.0, "The Maren Ledger", "other"): S.show_("news"), UI.tex("chart"))
func _floats_left() -> Array:
	var F: Array = Game.nav.g.places.floats; var have: Dictionary = Game.story.side.floats; var L := []; for i in F.size(): if not have.has(i) and not have.has(str(i)): L.append(Vector3(F[i][0], F[i][1], F[i][2]))
	var o := P.global_position; L.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_to(o) < b.distance_to(o)); return L
func s_records() -> void:
	var v: VBoxContainer = S.panel(560, q.name, "You break it, you like it", 1, "radio", true); var c: VBoxContainer = S.scroll(v); S.para(c, "Pick a record and it goes on the shop's turntable.", 18)
	for st in Sound.STN: for g in st.songs: S.item(c, g[1], g[2] + "   " + st.n, "Listen", func(): Game.rooms.put_on(g[0]); Game.hud.toast(g[1] + "  ·  " + g[2], "radio"); S.close(), UI.tex("disc"))
func s_arcade() -> void:
	var v: VBoxContainer = S.panel(500, q.name, "Change machine is broken", 1, "disc", true); S.row(v, "Your best", str(int(E.perk("best"))), UI.BRASS, 26); S.item(v, "Tide Runner", "One coin, one boat, no brakes", UI.money(1), func(): if E.pay(1, "Arcade", "other"): S.show_("cabinet"), UI.tex("float")); S.para(v, "Beat 40 for a prize. Beat 100 and the owner stops smiling.")
func _cabinet(_d) -> void: var g := Cabinet.new(S, _scored); S.add_child(g); S.body = g
func _scored(n: int) -> void:
	var best := int(E.perk("best")); if n <= best: return
	E.perks["best"] = float(n); for m in [[40, 60.0], [100, 250.0], [200, 1000.0]]: if best < m[0] and n >= m[0]: E.earn(m[1], "Arcade prize", "job"); Game.hud.toast("Prize: " + UI.money(m[1]), "cash")
## Offices: insurers, printers, a hostel, the harbour company. What they do depends on the name over the door
func s_office() -> void:
	var n: String = q.name
	if n == "Port Maren Police": s_police(); return
	var v: VBoxContainer = S.panel(560, n, {"Halyard Insurance": "Health cards while you wait", "Quill Print Co.": "Proofs by noon", "Blue Door Hostel": "Lockout at ten", "Pell Maritime": "By appointment only", "Brandt Motors": "Accounts department", "Calloway Tow & Salvage": "Accounts department"}.get(n, "Please take a seat"), 1, "case", true); var free_: bool = not (Game.story and Game.story.on_job()) and int(E.perks.get("temp", -1)) != int(Game.sky.day)
	match n:
		"Halyard Insurance": cover(v); return
		"Blue Door Hostel": S.item(v, "A bed for the night", "Bunk nine. Somebody snores", UI.money(15), func(): if E.pay(15, "Hostel", "travel"): S.show_("sleep"), UI.tex("moon"))
		"Quill Print Co.": S.item(v, "Deliver this morning's leaflets", "A parcel round, paid by the drop", "", func(): S.close(); Game.story.side.start("parcel"), UI.tex("parcel"), Game.story == null or Game.story.on_job())
		"Pell Maritime": S.para(v, "\"Mr Pell does not see people without an appointment. Mr Pell does not give appointments.\"")
	var pay := 38.0 + float(hash(n + str(Game.sky.day)) % 30); S.item(v, "Three hours of filing", "They're short of people today" if free_ else "Nothing more today", UI.money(pay), func(): E.perks["temp"] = int(Game.sky.day); S.close(); _wait(3.0, func(): E.earn(pay, "Temp work", "job"); Game.hud.toast("Your eyes hurt. The money's real", "case")), UI.tex("case"), not free_, UI.GREEN)
func s_lobby() -> void:
	var v: VBoxContainer = S.panel(520, q.name, "The porter looks up from the crossword", 1, "talk", true); S.item(v, "Heard anything?", "He hears everything", UI.money(10), func(): if E.pay(10, "The porter", "other"): S.close(); if room and is_instance_valid(room.keeper): room.keeper.tell(Lines.pick("gossip", room.keeper.look), 4.0); Game.hud.toast(E.tip(), "chart"), UI.tex("talk")); S.item(v, "Is the roof open?", "\"The lift goes all the way up. I didn't say that.\"", "", func(): S.close(), UI.tex("arrow"))
