class_name Solid extends StaticBody3D
## A prop placed by a mission: full mesh, its own collision, optional hit points.
var hp := 0.0; var gone := false; var kind := ""; var mi: MeshInstance3D; var K: PropField.Kind; var shapes: Array[CollisionShape3D] = []
func make(k: String) -> Solid:
	kind = k; collision_layer = 1; collision_mask = 0; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; look(k); return self
func look(k: String) -> void:
	K = Game.world.props.kinds[k]
	if mi == null: mi = MeshInstance3D.new(); add_child(mi)
	mi.mesh = K.res.lods[0]
	for c in shapes: c.queue_free()
	shapes.clear()
	for b in K.meta.box:
		var c := CollisionShape3D.new(); var q := BoxShape3D.new(); q.size = Vector3(float(b[3]), float(b[4]), float(b[5])) * 2.0; c.shape = q; c.position = Vector3(float(b[0]), float(b[1]), float(b[2])); add_child(c); shapes.append(c)
func hurt(_n: float, _at: Vector3, _by: Object) -> void: pass
