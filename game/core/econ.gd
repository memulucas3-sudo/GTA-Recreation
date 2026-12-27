class_name Econ extends Node
## Money: cash, bank, loans, shop prices that drift and react to the news, goods trading, property income, health cover, bills, a ledger.
signal changed
var cash := 85.0; var bank := 0.0; var loan := 0.0; var ledger: Array[Dictionary] = []; var days := {}; var own := {}; var idx := {}; var goods := {}; var news: Array[Dictionary] = []; var card := {tier = 0, until = 0}; var evidence := {}; var impound := {}; var outfits := ["work"]; var wearing := "work"; var garage: Array[Dictionary] = []; var meds := 0; var floats := 0; var last_day := 1; var last_h := 8.0; var prop_k := 1.0; var owed := {}; var totals := {earned = 0.0, spent = 0.0}; var _m := 0.0; var rng := RandomNumberGenerator.new(); var boom := {}
const AREA_K := {"downtown": 1.22, "beach": 1.15, "oldquay": 0.96, "northside": 0.90, "industrial": 0.86, "port": 0.86, "midtown": 1.0, "suburb": 1.05, "": 0.92, "close": 1.12, "oldcity": 1.06, "villas": 1.10, "casino": 1.30, "wells": 0.90, "ranch": 0.92, "mainst": 1.02, "village": 0.96, "strip": 0.88}
const KIND := {"food": ["Eat", "food"], "clothes": ["Browse clothes", "shirt"], "weapons": ["Enter Bulwark Supply", "gun"], "paint": ["Respray", "spray"], "pharmacy": ["Enter the pharmacy", "pill"], "clinic": ["Enter the clinic", "medic"], "hospital": ["Health desk", "medic"], "pawn": ["Enter Pilot Pawn", "tag"], "bank": ["Enter Ledger Bank", "bank"], "dealer": ["See the cars", "car"], "home": ["Home", "house"], "biz": ["Business", "case"], "garage": ["Workshop", "wrench"], "police": ["Front desk", "badge"], "station": ["Front desk", "badge"], "fuel": ["Shop & pumps", "fuel"], "radio": ["Radio Undertow", "mast"]}
const HOMES := {"Blue Door flat": 4800, "Fairlie loft": 24000, "Strand penthouse": 95000}
const BIZ := {"Lantern Laundry": [9500, 520], "The Gull & Anchor": [18500, 980], "Fathom Gym": [22000, 1150], "Redline Tyres": [26000, 1300], "Strand Arcade": [29000, 1500], "Cormorant Cinema": [38000, 1900], "Night Heron Club": [64000, 3400]}
const GOODS := {"fish": ["Iced fish", 38, "anchor"], "greens": ["Harrow greens", 26, "food"], "coffee": ["Green coffee", 95, "parcel"], "cloth": ["Denim bolts", 140, "shirt"], "copper": ["Copper coil", 260, "disc"], "radios": ["Ship radios", 420, "mast"]}
const POSTS := {"Dockside Exchange": {p = [-985, 299], k = {"fish": 0.78, "greens": 1.22, "coffee": 0.68, "cloth": 0.74, "copper": 1.10, "radios": 0.72}}, "Clock Market": {p = [-457, 224], k = {"fish": 1.18, "greens": 1.15, "coffee": 1.12, "cloth": 1.20, "copper": 0.96, "radios": 1.08}}, "Pier Traders": {p = [-136, 724], k = {"fish": 1.42, "greens": 1.38, "coffee": 1.34, "cloth": 1.05, "copper": 0.9, "radios": 1.0}}, "Harrow Farm": {p = [-516, -940], k = {"fish": 1.20, "greens": 0.52, "coffee": 1.18, "cloth": 1.12, "copper": 1.28, "radios": 1.34}}, "Ridge Quarry": {p = [1257, -1026], k = {"fish": 1.45, "greens": 1.52, "coffee": 1.40, "cloth": 1.18, "copper": 0.58, "radios": 1.24}}}
const CARGO := {"bike": 1, "sport": 4, "super": 2, "car": 10, "taxi": 8, "police": 8, "suv": 16, "muscle": 8, "truck": 34, "tow": 14, "van": 60, "ambulance": 30, "bus": 40, "bigtruck": 160}
const NEWS := [
	["Storm damage at the breakwater. Boats are staying in and fish is scarce.", "fish", 1.6, 2], ["Record catch overnight. Fish is going for next to nothing.", "fish", 0.55, 2], ["A container ship has unloaded four hundred tonnes of coffee at Marl Docks.", "coffee", 0.6, 2], ["Roasters are fighting over the last sacks of coffee in town.", "coffee", 1.5, 2],
	["Copper thieves have stripped the Foundry Reach substation. Scrap prices are up.", "copper", 1.45, 3], ["Ridge Quarry opens a second shift. Copper gets cheaper.", "copper", 0.65, 2], ["Ferry strike, day two. Denim is stuck on the wrong side of the water.", "cloth", 1.45, 2], ["The coastguard replaces its fleet. Ship radios are in demand.", "radios", 1.4, 2], ["Frost at Harrow Farm. Greens will cost you.", "greens", 1.7, 2],
	["Festival on the Strand. Bars and arcades expect a busy few nights.", "biz", 1.5, 2], ["Rain keeps people at home. Shopkeepers grumble.", "biz", 0.7, 1], ["Pell Maritime buys another block in Marl Docks. Property prices climb.", "prop", 1.12, 3], ["A buyer pulls out of the Crownpoint tower deal. Property dips.", "prop", 0.86, 3], ["Burger prices hit a new high. Owners blame the beef.", "food", 1.35, 2], ["Bulwark Supply holds its autumn sale.", "weapons", 0.75, 2]]
## Things learnt and carried that are neither guns nor money: lock (picks), scanner, fit (0-5 from the gym), trained/temp (day last done), flowers, best (arcade score)
var perks := {}
func perk(k: String) -> float: return float(perks.get(k, 0.0))
func _ready() -> void:
	rng.randomize(); for k in ["food", "clothes", "weapons", "paint", "clinic", "dealer", "fuel", "pawn"]: idx[k] = 1.0
	for p in POSTS: goods[p] = {}; for g in GOODS: goods[p][g] = rng.randf_range(0.92, 1.08)
	if Game.act: _spots.call_deferred()
func _spots() -> void:
	for q: Dictionary in Game.nav.all_():
		if Game.rooms and Game.rooms.serves(q): continue            # has a counter one can walk up to
		if KIND.has(q.kind): var p := Nav.spot(q, "door"); var a: Dictionary = door(q); Game.act.spot("shop:" + q.name + str(int(p.x)), a.pos, 2.6 if q.kind not in ["paint", "garage", "fuel", "dealer"] else 7.0, KIND[q.kind][0], KIND[q.kind][1], Game.hud.screens.shops.shop.bind(q), {car = q.kind in ["paint", "garage", "fuel", "dealer"], label = _label(q)})
	for n in POSTS: var p := post_pos(n); Game.act.spot("post:" + n, p, 7.0, "Trade at " + n, "crate", Game.hud.screens.shops.market.bind(n), {car = true})
func label_of(q: Dictionary, other: String) -> String: return other if q.kind in ["food", "clothes", "weapons", "clinic", "pharmacy", "pawn", "bank"] else q.name
func _label(q: Dictionary) -> String: return q.name if q.kind in ["food", "biz", "home", "clothes", "clinic", "hospital", "bank", "pawn", "pharmacy", "dealer", "paint", "garage", "fuel", "radio"] else KIND[q.kind][0]
func door(q: Dictionary) -> Dictionary:
	var p := Nav.spot(q, "door"); var y := 0.0; var d = q.get("door"); if d is Array and d.size() > 3: y = float(d[3])
	else: y = float(q.get("yaw", 0.0))
	if p == Vector3.INF or p == Vector3.ZERO: p = Vector3(float(q.x), float(q.get("y", 0.0)), float(q.z))
	return {pos = p + Vector3(sin(y), 0, cos(y)) * 1.1, yaw = y}
func post_pos(n: String) -> Vector3: var a: Array = POSTS[n].p; return Vector3(a[0], Game.world.height(a[0], a[1]), a[1])
# ------------------------------------------------------------------ money in and out
func earn(n: float, why := "", cat := "") -> void:
	if absf(n) < 0.5: return
	cash += n; totals.earned += n; note(n, why, cat); changed.emit(); if Game.audio: Game.audio.ui("cash")
	if Game.story and Game.story.has_method("earned"): Game.story.earned(n, cat)
func pay(n: float, why := "", cat := "") -> bool:
	if n > cash + 0.01:
		if n <= cash + bank: bank -= n - cash; cash = 0.0; totals.spent += n; note(-n, why, cat); changed.emit(); return true
		if Game.audio: Game.audio.ui("no")
		if Game.hud: Game.hud.toast("Not enough money", "cash")
		return false
	cash -= n; totals.spent += n; note(-n, why, cat); changed.emit(); if Game.audio: Game.audio.ui("cash")
	return true
func take(n: float, why: String, cat := "") -> float:            # charge what is there; the rest becomes debt
	var a := minf(n, cash); cash -= a; var b := minf(n - a, bank); bank -= b; var rest := n - a - b; loan += rest; totals.spent += a + b; if a + b > 0.5: note(-(a + b), why, cat)
	changed.emit(); return rest
func note(n: float, why: String, cat: String) -> void:
	var d: int = Game.sky.day if Game.sky else 1; ledger.push_front({d = d, h = Game.sky.hour if Game.sky else 0.0, n = n, r = why, c = cat}); if ledger.size() > 160: ledger.pop_back()
	var q: Array = days.get(d, [0.0, 0.0]); q[0 if n > 0 else 1] += absf(n); days[d] = q
func price(base: float, kind := "", at := Vector3.INF) -> float:
	var k: float = idx.get(kind, 1.0); for e in news: if e.g == kind: k *= e.k
	if at != Vector3.INF: k *= AREA_K.get(Nav.district(at), 1.0)
	var v := base * k; return maxf(roundf(v) if v < 100.0 else (roundf(v / 5.0) * 5.0 if v < 2000.0 else roundf(v / 50.0) * 50.0), 1.0)
# ------------------------------------------------------------------ goods
func good_price(post: String, g: String) -> float:
	var k: float = goods[post][g] * POSTS[post].k[g]; for e in news: if e.g == g: k *= e.k
	return maxf(roundf(GOODS[g][1] * k), 1.0)
func hold_car() -> Vehicle:
	var P: Player = Game.player; if P.seated() and P.car: return P.car
	var b: Vehicle = null; var bd := 30.0
	for v: Vehicle in Vehicle.live: if v.owner_tag in ["player", "mine"] and not v.dead: var d := v.global_position.distance_to(P.global_position); if d < bd: bd = d; b = v
	return b
func cargo_of(v: Vehicle) -> Dictionary: return v.get_meta("cargo", {}) if v else {}
func cargo_room(v: Vehicle) -> int:
	var n: int = CARGO.get(v.kind, 8) if v else 0; for k in cargo_of(v).values(): n -= int(k)
	return n
func trade(post: String, g: String, n: int, v: Vehicle) -> bool:          # n > 0 buys, n < 0 sells
	if v == null: return false
	var c := cargo_of(v).duplicate(); var p := good_price(post, g)
	if n > 0:
		if cargo_room(v) < n or not pay(p * n, "%d × %s" % [n, GOODS[g][0]], "goods"): return false
	else: if c.get(g, 0) < -n: return false
	c[g] = int(c.get(g, 0)) + n; if c[g] <= 0: c.erase(g)
	if n < 0: earn(floorf(p * 0.95 * -n), "%d × %s" % [-n, GOODS[g][0]], "goods")
	v.set_meta("cargo", c); goods[post][g] = clampf(goods[post][g] * pow(1.011, n), 0.35, 2.2); return true
func tip() -> String:
	var best := ""; var bk := 1.0
	for g in GOODS: for a in POSTS: for b in POSTS: var r := good_price(b, g) / good_price(a, g); if r > bk and rng.randf() < 0.6: bk = r; best = "%s: buy at %s, sell at %s" % [GOODS[g][0], a, b]
	return best
# ------------------------------------------------------------------ time
func _physics_process(dt: float) -> void:
	_m += dt; if _m < 0.5 or Game.sky == null: return
	_m = 0.0; var h: float = Game.sky.hour; var gone := h - last_h; if gone < 0.0: gone += 24.0
	if gone > 0.25: _hours(gone); if last_h < 6.0 and h >= 6.0 or (h < last_h and (h >= 6.0 or last_h < 6.0)): _day()
	if gone > 0.25: last_h = h
func _hours(n: float) -> void:
	for b in own: if BIZ.has(b) and not (Game.rooms and Game.rooms.past.closed(b)): var o: Dictionary = own[b]; o.till = minf(float(o.till) + daily(b) / 24.0 * n * rng.randf_range(0.8, 1.2), daily(b) * 4.0)
func daily(b: String) -> float:
	var o: Dictionary = own.get(b, {lv = 1, mood = 1.0}); var k: float = o.mood; for e in news: if e.g == "biz": k *= e.k
	return BIZ[b][1] * (1.0 + 0.45 * (float(o.lv) - 1.0)) * k
func skip(hours: float) -> void:
	_hours(hours); var h: float = Game.sky.hour + hours; if (Game.sky.hour < 6.0 and h >= 6.0) or h >= 30.0: _day()
	if h >= 24.0: Game.sky.day += 1; h -= 24.0
	Game.sky.hour = h; last_h = h
func _day() -> void:
	var d: int = Game.sky.day; if bank > 0.0: var i := bank * 0.004; bank += i; if i >= 1.0: note(i, "Interest", "bank")
	if loan > 0.0: loan *= 1.012
	for k in idx: idx[k] = clampf(lerpf(idx[k], 1.0, 0.3) + rng.randf_range(-0.09, 0.09), 0.75, 1.35)
	for p in goods: for g in goods[p]: goods[p][g] = clampf(lerpf(goods[p][g], 1.0, 0.38) + rng.randf_range(-0.10, 0.10), 0.55, 1.6)
	prop_k = clampf(prop_k + rng.randf_range(-0.03, 0.035), 0.7, 1.6)
	for e in news: e.left -= 1
	news = news.filter(func(e): return e.left > 0)
	if news.size() < 2 and rng.randf() < 0.62: publish(rng.randi() % NEWS.size())
	for b in own:
		var o: Dictionary = own[b]; if not BIZ.has(b): continue
		o.mood = clampf(lerpf(float(o.mood), 1.0, 0.25) + rng.randf_range(-0.16, 0.18), 0.55, 1.5)
		if o.get("mgr", false): var n: float = floorf(o.till * 0.88); o.till = 0.0; bank += n; note(n, b + " (paid in)", "property")
		elif rng.randf() < 0.07 and o.till > 200.0 and not o.get("guard", false): var l: float = floorf(o.till * 0.5); o.till -= l; Game.hud.toast("Tallymen robbed %s: %s gone" % [b, UI.money(l)], "case")
	if card.tier > 0 and d >= card.until:
		if cash + bank >= CARD[card.tier].fee: take(CARD[card.tier].fee, "Health card", "health"); card.until = d + 7
		else: card.tier = 0; Game.hud.toast("Your health card has lapsed", "card")
	changed.emit()
func publish(i: int) -> void:
	var n: Array = NEWS[i]; news.append({t = n[0], g = n[1], k = n[2], left = n[3], i = i}); if n[1] == "prop": prop_k *= n[2]
	if Game.audio and Game.audio.has_method("headline"): Game.audio.headline(i)
	if Game.hud: Game.hud.toast(n[0] if String(n[0]).length() < 58 else String(n[0]).get_slice(".", 0) + ".", "mast")
# ------------------------------------------------------------------ health cover, hospital, police
const CARD := [{n = "No cover", fee = 0, t = "You pay every bill yourself."}, {n = "Harbour", fee = 140, t = "Hospital bills capped at $90."}, {n = "Lantern", fee = 480, t = "Free treatment. You keep your weapons when you're knocked out."}, {n = "Breakwater", fee = 1500, t = "Everything in Lantern, half-price medicine, and you heal back to full on your own."}]
func join(t: int) -> bool:
	if not pay(CARD[t].fee, "Health card: " + CARD[t].n, "health"): return false
	card = {tier = t, until = Game.sky.day + 7}; return true
func treated(P: Player) -> void:
	var L := []; var n := 180.0 + minf(cash * 0.06, 900.0); L.append(["Ambulance", 95.0]); L.append([["Stitches", "Two ribs, reset", "Burn dressing", "Concussion check", "Bullet, removed"][rng.randi() % 5], n]); L.append(["Bed, one night", 120.0]); L.append(["Pillow", 14.0]); var sum := 0.0; for q in L: sum += q[1]
	var due := sum; if card.tier == 1: due = 90.0
	elif card.tier >= 2: due = 0.0
	var lost := []; if card.tier < 2: for g in P.guns.keys(): if g != "fist" and Arms.INFO[g].kind != "melee": P.guns[g].ammo = int(P.guns[g].ammo * 0.5); lost.append(g)
	var rest := take(due, "Hospital", "health"); owed = {kind = "hospital", lines = L, sum = sum, due = due, rest = rest, cover = CARD[card.tier].n, half = lost.size() > 0}; Game.sky.hour = fmod(Game.sky.hour + 6.0, 24.0); last_h = Game.sky.hour; P.select("fist"); P.hp = P.max_hp * (0.7 if card.tier == 0 else 1.0)
func booked(P: Player) -> void:
	var lv: int = maxi(Game.law.top, 1); var fine: float = [0.0, 150.0, 400.0, 900.0, 1800.0, 3500.0][mini(lv, 5)]; var L := [["Fine, level %d" % lv, fine]]; var g := {}
	for k in P.guns.keys(): if k != "fist": g[k] = P.guns[k].duplicate(); P.guns.erase(k)
	for k in g:
		if evidence.has(k): evidence[k].ammo += g[k].ammo
		else: evidence[k] = g[k]
	P.gun = "fist"; P._show_gun(); if g.size(): L.append(["Weapons held as evidence", 0.0])
	var v: Vehicle = P.car if P.car else hold_car(); if v and v.owner_tag == "mine": impound = {id = v.id, col = v.paint.to_html(false), col2 = v.paint2.to_html(false), tuned = v.tuned.duplicate(), fee = 220.0}; L.append([v.label() + " impounded", 0.0]); if P.car == null: Game.traffic.give(v)
	var rest := take(fine, "Police fine", "fine"); owed = {kind = "police", lines = L, sum = fine, due = fine, rest = rest, cover = "", half = false}; Game.sky.hour = fmod(Game.sky.hour + 4.0, 24.0); last_h = Game.sky.hour; P.armor = 0.0
func bill() -> void: if owed.size() and Game.hud and Game.hud.screens: Game.hud.screens.show_("bill", owed); owed = {}
# ------------------------------------------------------------------ property
func prop_price(n: String) -> float: var b: float = HOMES[n] if HOMES.has(n) else BIZ[n][0]; return roundf(b * prop_k / 100.0) * 100.0
func buy_prop(n: String) -> bool:
	if own.has(n) or not pay(prop_price(n), n, "property"): return false
	own[n] = {lv = 1, mood = 1.0, till = 0.0, mgr = false, guard = false}; if Game.audio: Game.audio.ui("win")
	Game.hud.big("YOURS", n, 3.0, UI.BRASS); return true
func collect(n: String) -> float:
	var a: float = floorf(own[n].till); own[n].till = 0.0; if a > 0: earn(a, n, "property")
	return a
func worth() -> float:
	var w := cash + bank - loan; for n in own: w += prop_price(n)
	for c in garage: w += Vehicle.PRICE.get(c.id, 0) * 0.5
	return w
## Shops shown on the small map
func marks(p: Vector3, r: float) -> Array:
	var o := []
	for q: Dictionary in Game.nav.pois: if KIND.has(q.kind): var a := Vector3(float(q.x), float(q.get("y", p.y)), float(q.z)); if Vector2(a.x - p.x, a.z - p.z).length() < r: o.append({w = a, ic = KIND[q.kind][1], c = UI.BRASS if own.has(q.name) else UI.SALT, pin = false, l = q.name, s = 17.0})
	for n in POSTS: var a := post_pos(n); if Vector2(a.x - p.x, a.z - p.z).length() < r: o.append({w = a, ic = "crate", c = UI.TIDE, pin = false, l = n, s = 17.0})
	return o
func save() -> Dictionary: return {cash = cash, bank = bank, loan = loan, own = own, idx = idx, goods = goods, news = news, card = card, evidence = evidence, impound = impound, outfits = outfits, wearing = wearing, garage = garage, meds = meds, floats = floats, prop_k = prop_k, totals = totals, perks = perks, ledger = ledger.slice(0, 40), days = days}
func restore(d: Dictionary) -> void:
	for k in ["cash", "bank", "loan", "own", "idx", "goods", "card", "evidence", "impound", "outfits", "wearing", "meds", "floats", "prop_k", "totals", "perks"]: if d.has(k): set(k, d[k])
	news.assign(d.get("news", [])); ledger.assign(d.get("ledger", [])); garage.assign(d.get("garage", [])); days = {}; for k in d.get("days", {}): days[int(k)] = d.days[k]
	card.tier = int(card.tier); card.until = int(card.until); meds = int(meds); last_h = Game.sky.hour; changed.emit()
