extends Node3D
## Builds the running game: world, sky, people, traffic, player, camera, interface.
var world: CityWorld; var input: Controls; var cam: FollowCam; var pl: Player; var ready_ := false
func _ready() -> void:
	Vehicle.live.clear(); Game.main = self; Game.mobile = OS.has_feature("mobile"); if Boot.on: process_mode = Node.PROCESS_MODE_DISABLED
	Boot.warm(); await Boot.step("Raising the city", 0.60)
	world = CityWorld.new(); add_child(world); world.setup(); Game.world = world; Game.sky = world.sky
	await Boot.step("Opening the streets", 0.72)
	var nav := Nav.new(world.graph); Game.nav = nav; var tr := Traffic.new(); tr.name = "Traffic"; add_child(tr); tr.setup(world, nav); Game.traffic = tr; var cr := Crowd.new(); cr.name = "Crowd"; add_child(cr); cr.setup(world, nav); Game.crowd = cr; var mv := Movers.new(); mv.name = "Movers"; add_child(mv); mv.setup(world.graph.places.get("movers", [])); var we := Weather.new(); we.name = "Weather"; add_child(we); Game.weather = we
	await Boot.step("Waking people up", 0.78); PeopleLib.warm(); cr.prewarm(20); tr.prewarm(26)
	input = Controls.new(); add_child(input); pl = Player.new(); pl.name = "Player"; add_child(pl); pl.input = input; cam = FollowCam.new(); add_child(cam); cam.pl = pl; pl.cam = cam; Game.player = pl; Game.cam = cam; cam.current = true; pl.dress(Looks.cast("jude"))
	for n in ["fx", "amb", "arms", "law", "act", "rooms", "audio", "econ", "pace", "hud", "story"]:
		var path: String = {"fx": "res://fx/fx.gd", "amb": "res://fx/ambient.gd", "arms": "res://combat/arms.gd", "law": "res://core/law.gd", "act": "res://core/interact.gd", "rooms": "res://world/rooms.gd", "audio": "res://audio/sound.gd", "econ": "res://core/econ.gd", "pace": "res://core/pace.gd", "hud": "res://ui/hud.gd", "story": "res://missions/story.gd"}[n]
		if n in ["fx", "arms", "audio", "econ"]: await Boot.step({"fx": "Laying out the weather", "arms": "Checking the locks", "audio": "Tuning the radio", "econ": "Counting the money"}[n], {"fx": 0.82, "arms": 0.86, "audio": 0.90, "econ": 0.95}[n])
		if ResourceLoader.exists(path): var o: Node = load(path).new(); o.name = n.capitalize(); Game.set(n, o); add_child(o)
	process_mode = Node.PROCESS_MODE_INHERIT; Store.kept = []; Store.read(); preload("res://core/guard.gd").ease(); Store.apply(false); Boot.done(); get_tree().create_timer(20.0, true, false, true).timeout.connect(preload("res://core/guard.gd").good); if Store.boot == "load" and Store.pending.size(): var q: Array = Store.pending.pos; var y: float = Store.pending.yaw; Store.restore(); start(Vector3(q[0], q[1], q[2]), y); Store.boot = "run"; _measured(); return
	start(Vector3(-588, 0, 52), PI * 0.5)
func start(p: Vector3, yaw: float) -> void:
	place(p, yaw); ready_ = true
func _measured() -> void: if Store.report != "": Store.report = ""; Game.hud.screens.show_("bench")          # after a load; over the title, title() calls it once its first picture is up
## The performance test rides through the whole county; afterwards the game goes on exactly where it was left, or the title comes back if it was started there
func measure() -> void:
	var home: bool = Game.story.menu
	if home: Game.story.leave_title(); Game.hud.fade(0.0, 0.0)
	elif not Store.save(9): return
	var b := Bench.new(); add_child(b); Store.report = await b.run(); var f := FileAccess.open("user://performance.txt", FileAccess.WRITE)
	if f: f.store_string(Store.report); f.close()
	print(Store.report); b.queue_free(); Store.boot = ""
	if home: Store.again()
	else: Store.load_(9)
## Move the player somewhere far away: loads the ground first
func place(p: Vector3, yaw := 0.0) -> void:
	world.focus = p; world.prime(p); var h := world.height(p.x, p.z); await get_tree().physics_frame
	var r := Game.ray(Vector3(p.x, maxf(p.y, h) + 2.2, p.z), Vector3(p.x, h - 3.0, p.z), 1); pl.warp(r.position + Vector3(0, 0.03, 0) if r.size() else Vector3(p.x, h + 0.1, p.z), yaw); Game.traffic.center = p; Game.crowd.center = p; Game.traffic.time = 0.0; Game.time = 0.0
func _physics_process(dt: float) -> void:
	if pl == null: return
	input.sample(dt); var v := pl.vel(); var p := pl.global_position; world.focus = p; world.focus_vel = v; Game.traffic.center = p; Game.traffic.center_v = v; Game.crowd.center = p; Game.crowd.center_v = v
	if world.sky: Vehicle.night = world.sky.lit; Vehicle.world = world
	_catch_fall(p, dt)
var deep := 0.0
## Nobody falls out of the world: back up to the surface, car and all
func _catch_fall(p: Vector3, dt: float) -> void:
	deep = deep + dt if ready_ and p.y < world.height(p.x, p.z) - 2.4 else 0.0
	if deep < 0.35 or pl.state == Player.DEADS: return
	deep = 0.0; world.prime(p); var h := maxf(world.height(p.x, p.z), 0.0); await get_tree().physics_frame
	var r := Game.ray(Vector3(p.x, h + 60.0, p.z), Vector3(p.x, h - 3.0, p.z), 1); var to: Vector3 = r.position if r.size() else Vector3(p.x, h, p.z); var i := Game.nav.near_walk(Vector3(p.x, h, p.z))
	if to.y > h + 1.5 and i >= 0: to = Game.nav.g.walk[i]
	if pl.seated() and pl.car: pl.car.global_transform = Transform3D(Basis(Vector3.UP, pl.car.global_rotation.y), to + Vector3(0, 0.4, 0)); pl.car.linear_velocity = Vector3.ZERO; pl.car.angular_velocity = Vector3.ZERO; pl.car.reset_physics_interpolation()
	elif not pl.seated(): pl.warp(to + Vector3(0, 0.05, 0), pl.yaw)
func _exit_tree() -> void: PeopleLib.finish()
