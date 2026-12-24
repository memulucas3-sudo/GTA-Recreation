extends Node3D
## Builds the running game: world, sky, people, traffic, player, camera, interface.
var world: CityWorld; var input: Controls; var cam: FollowCam; var pl: Player; var ready_ := false
func _ready() -> void:
	Game.main = self; Game.mobile = OS.has_feature("mobile"); world = CityWorld.new(); add_child(world); world.setup(); Game.world = world; Game.sky = world.sky
	var nav := Nav.new(world.graph); Game.nav = nav; var tr := Traffic.new(); tr.name = "Traffic"; add_child(tr); tr.setup(world, nav); Game.traffic = tr; var cr := Crowd.new(); cr.name = "Crowd"; add_child(cr); cr.setup(world, nav); Game.crowd = cr
	input = Controls.new(); add_child(input); pl = Player.new(); pl.name = "Player"; add_child(pl); pl.input = input; cam = FollowCam.new(); add_child(cam); cam.pl = pl; pl.cam = cam; Game.player = pl; Game.cam = cam; cam.current = true; pl.dress(Looks.cast("jude"))
	for n in ["fx", "arms", "law", "act", "audio", "econ", "hud", "story"]:
		var path: String = {"fx": "res://fx/fx.gd", "arms": "res://combat/arms.gd", "law": "res://core/law.gd", "act": "res://core/interact.gd", "audio": "res://audio/sound.gd", "econ": "res://core/econ.gd", "hud": "res://ui/hud.gd", "story": "res://missions/story.gd"}[n]
		if ResourceLoader.exists(path): var o: Node = load(path).new(); o.name = n.capitalize(); Game.set(n, o); add_child(o)
	Store.read(); Store.apply(false); if Store.boot == "load" and Store.pending.size(): var q: Array = Store.pending.pos; var y: float = Store.pending.yaw; Store.restore(); start(Vector3(q[0], q[1], q[2]), y); Store.boot = ""; return
	start(Vector3(-588, 0, 52), PI * 0.5)
func start(p: Vector3, yaw: float) -> void:
	place(p, yaw); ready_ = true
## Move the player somewhere far away: loads the ground first
func place(p: Vector3, yaw := 0.0) -> void:
	world.focus = p; world.prime(p); var h := world.height(p.x, p.z); await get_tree().physics_frame
	var r := Game.ray(Vector3(p.x, maxf(p.y, h) + 2.2, p.z), Vector3(p.x, h - 3.0, p.z), 1); pl.warp(r.position + Vector3(0, 0.03, 0) if r.size() else Vector3(p.x, h + 0.1, p.z), yaw); Game.traffic.center = p; Game.crowd.center = p; Game.traffic.time = 0.0; Game.time = 0.0
func _physics_process(dt: float) -> void:
	if pl == null: return
	input.sample(dt); var v := pl.vel(); var p := pl.global_position; world.focus = p; world.focus_vel = v; Game.traffic.center = p; Game.traffic.center_v = v; Game.crowd.center = p; Game.crowd.center_v = v
	if world.sky: Vehicle.night = world.sky.night; Vehicle.world = world
