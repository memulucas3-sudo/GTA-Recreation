class_name Quality
## Turns the quality setting into engine and world settings
const CARS := [0.7, 0.85, 1.0, 1.15]; const PEOPLE := [0.65, 0.85, 1.0, 1.15]
static func apply(q: int, scale: float, crowd: float) -> void:
	var t: SceneTree = Game.get_tree(); var vp := t.root; vp.scaling_3d_scale = scale; vp.texture_mipmap_bias = [0.25, 0.0, -0.10, -0.15][q];          # the engine itself already adds log2(scale)
	vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_2X, Viewport.MSAA_4X][q]; vp.mesh_lod_threshold = [3.0, 2.0, 1.2, 1.0][q]
	RenderingServer.directional_shadow_atlas_set_size([1024, 2048, 2048, 4096][q], true); RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_HIGH][q])
	if Game.sky and Game.sky.env: Game.sky.env.glow_enabled = q > 0
	if Game.sky and Game.sky.sun: Game.sky.sun.directional_shadow_max_distance = [40.0, 58.0, 100.0, 130.0][q]; Game.sky.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL if q < 2 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	if Game.world: Game.world.radius = [130.0, 165.0, 200.0, 230.0][q]; Game.world.set_grass([520, 1300, 2700, 4300][q], [17.0, 25.0, 34.0, 42.0][q]); Game.world.props.rescale([0.6, 0.8, 1.0, 1.25][q])
	if Game.rooms: Game.rooms.level(q)
	Vehicle.lod_k = [0.55, 0.75, 1.0, 1.3][q]; Rig.portraits = q > 0
	if Game.traffic: Game.traffic.fyaw = INF; Game.traffic.density = crowd * float(CARS[q])
	if Game.crowd: Game.crowd.density = crowd * float(PEOPLE[q])
	if Game.fx: Game.fx.q = [0.45, 0.7, 1.0, 1.2][q]
