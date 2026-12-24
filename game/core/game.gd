extends Node
## The running game: shared references and small helpers. Autoloaded as `Game`.
var world: CityWorld; var sky: SkyRig; var fx; var hud; var player; var cam; var traffic; var crowd; var nav: Nav; var audio; var econ; var pace; var story; var law; var act; var arms; var amb: Ambient; var main; var time := 0.0; var paused := false; var mobile := false
func _process(dt: float) -> void: time += dt
func cam_pos() -> Vector3: var c := get_viewport().get_camera_3d(); return c.global_position if c else Vector3.ZERO
func ray(a: Vector3, b: Vector3, mask := 1, skip: Array[RID] = []) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, mask, skip); return world.get_world_3d().direct_space_state.intersect_ray(q)
