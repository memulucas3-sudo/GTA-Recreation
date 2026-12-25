class_name LooseProp extends RigidBody3D
## A prop that has been knocked free and now obeys physics.
var kind; var life := 0.0; var custom := Color.WHITE
func build(K, shapes: Array, t: Transform3D, cu: Color) -> void:
	kind = K; custom = cu; mass = clampf(float(K.meta.mass), 1.0, 400.0); collision_layer = 16; collision_mask = 1 | 2 | 4 | 8 | 16; continuous_cd = false; var pm := PhysicsMaterial.new(); pm.friction = 0.7; pm.bounce = float(K.meta.get("bounce", 0.15)); physics_material_override = pm
	for s in shapes: var c := CollisionShape3D.new(); c.shape = s[0]; c.transform = s[1]; add_child(c)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = K.res.lods[0]; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D(Basis().scaled(t.basis.get_scale()), Vector3.ZERO)); mm.set_instance_custom_data(0, cu); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; add_child(mi)
## Kicked loose by somebody whose legs are still in it: the two only touch again once they are apart. Otherwise it would be shot away.
var by: PhysicsBody3D
func pass_by(who: PhysicsBody3D) -> void: by = who; add_collision_exception_with(who)
func _physics_process(dt: float) -> void:
	life += dt
	if by == null or life < 0.3: return
	if not is_instance_valid(by): by = null; return
	var d := global_position - by.global_position; var r := 0.42 + 0.5 * Vector2(float(kind.meta.hi[0]) - float(kind.meta.lo[0]), float(kind.meta.hi[2]) - float(kind.meta.lo[2])).length()
	if Vector2(d.x, d.z).length() > r or absf(d.y) > 2.2 or life > 6.0: remove_collision_exception_with(by); by = null
