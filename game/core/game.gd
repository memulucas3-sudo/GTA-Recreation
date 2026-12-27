extends Node
## The running game: shared references and small helpers. Autoloaded as `Game`.
var world: CityWorld; var sky: SkyRig; var fx; var hud; var player; var cam; var traffic; var crowd; var nav: Nav; var audio; var econ; var pace; var story; var law; var act; var arms; var amb: Ambient; var rooms: Rooms; var weather: Weather; var main; var time := 0.0; var paused := false; var mobile := false
func _process(dt: float) -> void:
	time += dt
	if slow_t > 0.0: slow_t -= dt / maxf(Engine.time_scale, 0.05); if slow_t <= 0.0: Engine.time_scale = 1.0
var slow_t := 0.0
## Time stretches for a moment (the blow that ends a fight)
func slow(k: float, secs: float) -> void:
	if Engine.time_scale > 0.95 and not paused: Engine.time_scale = k; slow_t = secs
func cam_pos() -> Vector3: var c := get_viewport().get_camera_3d(); return c.global_position if c else Vector3.ZERO
## How much nearer things look through the lens in use (long lenses in scenes and scopes)
func zoom() -> float: var c := get_viewport().get_camera_3d(); return clampf(tan(deg_to_rad(c.fov) * 0.5) / 0.6, 0.05, 1.15) if c else 1.0
func ray(a: Vector3, b: Vector3, mask := 1, skip: Array[RID] = []) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, mask, skip); return world.get_world_3d().direct_space_state.intersect_ray(q)
