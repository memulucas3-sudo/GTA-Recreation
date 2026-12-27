class_name SkyRig extends Node3D
## Sun, moon, sky dome, fog, colour grade and weather, all driven by the clock.
var hour := 10.0                       # 0..24
var day := 1
var minute_len := 1.0                  # real seconds per game minute
var rain := 0.0; var rain_target := 0.0; var wet := 0.0; var cover := 0.35; var cover_target := 0.35
var sun: DirectionalLight3D; var env: Environment; var cam_env: WorldEnvironment; var dome: MeshInstance3D; var sky_mat: ShaderMaterial; var refl: ProceduralSkyMaterial
var night := 0.0; var lit := 0.0; var clock := 0.0; var clouds := 0.0; var flash := 0.0; var fixed := false; var bright := 1.0; var _sky_t := 0.0; var fog_k := 1.0; var dust := 0.0; var blow := 0.0
# hour, zenith, horizon, sun colour, sun energy, ambient energy, cloud lit, cloud dark
const K := [
	[0.0, Color(0.030, 0.046, 0.098), Color(0.150, 0.138, 0.172), Color(0.66, 0.73, 0.88), 0.46, 0.42, Color(0.19, 0.18, 0.21), Color(0.055, 0.058, 0.082)],
	[5.0, Color(0.040, 0.060, 0.120), Color(0.19, 0.17, 0.20), Color(0.66, 0.73, 0.88), 0.40, 0.44, Color(0.20, 0.19, 0.22), Color(0.06, 0.063, 0.085)],
	[6.3, Color(0.17, 0.23, 0.36), Color(0.80, 0.52, 0.36), Color(1.0, 0.55, 0.28), 0.9, 0.55, Color(1.0, 0.62, 0.42), Color(0.22, 0.21, 0.27)],
	[8.0, Color(0.23, 0.37, 0.56), Color(0.77, 0.74, 0.67), Color(1.0, 0.86, 0.69), 1.9, 0.80, Color(1.0, 0.92, 0.80), Color(0.46, 0.48, 0.52)],
	[12.0, Color(0.21, 0.37, 0.58), Color(0.74, 0.77, 0.77), Color(1.0, 0.955, 0.87), 2.3, 0.95, Color(1.0, 0.98, 0.94), Color(0.55, 0.58, 0.62)],
	[16.5, Color(0.22, 0.35, 0.54), Color(0.80, 0.75, 0.64), Color(1.0, 0.87, 0.68), 2.05, 0.85, Color(1.0, 0.93, 0.80), Color(0.50, 0.50, 0.52)],
	[18.2, Color(0.22, 0.32, 0.46), Color(0.84, 0.70, 0.54), Color(1.0, 0.74, 0.46), 1.85, 0.78, Color(0.98, 0.80, 0.60), Color(0.41, 0.39, 0.41)],
	[19.1, Color(0.15, 0.22, 0.35), Color(0.82, 0.52, 0.33), Color(1.0, 0.56, 0.27), 1.45, 0.70, Color(0.95, 0.60, 0.42), Color(0.28, 0.26, 0.30)],
	[19.9, Color(0.060, 0.090, 0.17), Color(0.36, 0.27, 0.27), Color(0.8, 0.42, 0.32), 0.30, 0.56, Color(0.38, 0.28, 0.29), Color(0.09, 0.095, 0.13)],
	[21.0, Color(0.034, 0.052, 0.110), Color(0.165, 0.148, 0.180), Color(0.66, 0.73, 0.88), 0.44, 0.44, Color(0.20, 0.185, 0.215), Color(0.058, 0.060, 0.085)],
	[24.0, Color(0.030, 0.046, 0.098), Color(0.150, 0.138, 0.172), Color(0.66, 0.73, 0.88), 0.46, 0.42, Color(0.19, 0.18, 0.21), Color(0.055, 0.058, 0.082)]]
var k_sun := 0.58; var k_amb := 1.0; var k_low := 0.5; var k_exp := 1.0; var k_nig := 2.3      # strength of sun and daylight against the brightness of the sky
func _ready() -> void:
	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sun.directional_shadow_max_distance = 110.0; sun.directional_shadow_split_1 = 0.22; sun.shadow_bias = 0.07; sun.shadow_normal_bias = 2.3; sun.shadow_blur = 0.7; sun.directional_shadow_blend_splits = true; sun.light_angular_distance = 0.0; add_child(sun)
	env = Environment.new(); env.background_mode = Environment.BG_COLOR; refl = ProceduralSkyMaterial.new(); refl.sun_angle_max = 8.0; refl.use_debanding = false; var sk := Sky.new(); sk.sky_material = refl; sk.radiance_size = Sky.RADIANCE_SIZE_64; sk.process_mode = Sky.PROCESS_MODE_INCREMENTAL; env.sky = sk
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.ambient_light_sky_contribution = 0.55; env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.tonemap_white = 6.0; env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_sky_affect = 0.0; env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_strength = 1.0; env.glow_bloom = 0.02; env.glow_hdr_threshold = 1.15; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; env.adjustment_enabled = true
	env.adjustment_color_correction = _grade()
	cam_env = WorldEnvironment.new(); cam_env.environment = env; add_child(cam_env)
	dome = MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 900.0; sp.height = 1800.0; sp.radial_segments = 24; sp.rings = 12; dome.mesh = sp; sky_mat = ShaderMaterial.new(); sky_mat.shader = load("res://shaders/skydome.gdshader"); sky_mat.set_shader_parameter("clouds", load("res://art/tex/clouds.png")); sky_mat.render_priority = 100; dome.material_override = sky_mat; dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; dome.extra_cull_margin = 16384; dome.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(dome); apply(true)
## The film look: a 32-step colour table made by tools/art/grade.py
static func _grade() -> Texture3D:
	var n := 32; var d := FileAccess.get_file_as_bytes("res://art/tex/grade.bin"); if d.size() != n * n * n * 4: return null
	var L: Array[Image] = []; for z in n: L.append(Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, d.slice(z * n * n * 4, (z + 1) * n * n * 4)))
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGBA8, n, n, n, false, L); return t
func _process(dt: float) -> void:
	if not fixed:
		hour += dt / (60.0 * minute_len)
		if hour >= 24.0: hour -= 24.0; day += 1
	clock += dt; clouds += dt * 0.00045 * (1.0 + rain * 2.0); rain = move_toward(rain, rain_target, dt * 0.05); cover = move_toward(cover, cover_target, dt * 0.02); wet = move_toward(wet, 1.0 if rain > 0.15 else 0.0, dt * (0.05 if rain > 0.15 else 0.012)); flash = maxf(flash - dt * 4.0, 0.0); _sky_t -= dt
	apply(_sky_t <= 0.0)
	if _sky_t <= 0.0: _sky_t = 0.8
	_eye(dt)
	var c := get_viewport().get_camera_3d()
	if c: dome.global_position = c.global_position
## The eye gets used to the light: where everything in view lies in the shade it sees more, out in the sun a little less.
## Rays through the picture find out how much of it the sun reaches (the phone renderer has no measuring of its own)
var exp_ := 1.25; var adapt := 1.0; var lum_ := 0.66; var to_sun := Vector3.ZERO; var plain := 0.0; var _et := 0.0
func _eye(dt: float) -> void:
	_et -= dt; var soon: bool = Game.time < 1.5
	if _et <= 0.0 and plain > 0.05 and Game.cam:
		_et = 0.09; var c := get_viewport().get_camera_3d()
		if c:
			var s := get_viewport().get_visible_rect().size; var o := c.global_position; var h := Game.ray(o, o + c.project_ray_normal(Vector2(randf_range(0.06, 0.94) * s.x, randf_range(0.30, 0.97) * s.y)) * 80.0, 1); var l := 0.92
			if h.size(): var p: Vector3 = h.position + h.normal * 0.06; l = 0.28 if h.normal.dot(to_sun) < 0.05 or Game.ray(p, p + to_sun * 170.0, 1).size() else 1.0
			lum_ = lerpf(lum_, l, 0.30 if soon else 0.05)
	var goal := lerpf(1.0, clampf(pow(0.66 / maxf(lum_, 0.2), 0.60), 0.95, 1.5), clampf(plain, 0.0, 1.0))
	if Game.rooms and Game.rooms.here: goal = minf(goal, 1.10)
	adapt = lerpf(adapt, goal, 1.0 - exp(-dt * (7.0 if soon else 1.1))); env.tonemap_exposure = exp_ * adapt
func apply(slow := false) -> void:
	var i := 0
	while i < K.size() - 2 and hour >= K[i + 1][0]: i += 1
	var a: Array = K[i]; var b: Array = K[i + 1]; var t: float = clampf((hour - a[0]) / (b[0] - a[0]), 0, 1); var gl := clampf(cover * 1.1 - 0.35 + rain * 0.6, 0, 1)
	var ze: Color = a[1].lerp(b[1], t); var ho: Color = a[2].lerp(b[2], t); var sc: Color = a[3].lerp(b[3], t); var se: float = lerpf(a[4], b[4], t); var am: float = lerpf(a[5], b[5], t); var cl: Color = a[6].lerp(b[6], t); var cd: Color = a[7].lerp(b[7], t); var lum := ho.get_luminance(); var grey := Color(lum * 0.72, lum * 0.76, lum * 0.80); ze = ze.lerp(grey, gl * 0.85); ho = ho.lerp(grey * 1.08, gl * 0.8); cl = cl.lerp(grey * 1.1, gl * 0.8); cd = cd.lerp(grey * 0.7, gl * 0.6)
	if dust > 0.01: var sand := Color(0.92, 0.72, 0.50) * minf(lum * 1.12, 0.9); ho = ho.lerp(sand, dust * 0.78); ze = ze.lerp(sand * 0.72, dust * 0.50); cl = cl.lerp(sand, dust * 0.5); se *= 1.0 - 0.38 * dust
	var is_day := hour > 5.6 and hour < 19.6; var ph := (hour - 5.6) / 14.0 if is_day else fposmod(hour - 19.6, 24.0) / 10.0; var el := sin(clampf(ph, 0, 1) * PI); var az := lerpf(-1.25, 1.35, clampf(ph, 0, 1)); var e := deg_to_rad(5.0 + 53.0 * el); var dir := Vector3(-sin(az) * cos(e), sin(e), cos(az) * 0.62 * cos(e) + 0.2).normalized()
	night = clampf(maxf(smoothstep(18.9, 20.2, hour), 1.0 - smoothstep(5.2, 6.4, hour)) + gl * 0.12, 0, 1)
	lit = clampf(maxf(smoothstep(17.5, 18.5, hour), 1.0 - smoothstep(6.2, 7.2, hour)) + gl * 0.12, 0, 1)      # the lamps come on while there is still light in the sky
	var low := (1.0 - smoothstep(0.30, 0.85, el)) * (1.0 - night) if is_day else 0.0      # low sun: the streets lie in the shade of the houses and live on what the sky gives
	am *= 1.0 + k_low * low
	var fade := clampf(minf(absf(hour - 5.6), absf(hour - 19.6)) * 2.6, 0.02, 1.0); sun.light_color = sc; sun.light_energy = se * (k_sun if is_day else 1.0) * (1.0 - gl * 0.82) * fade; sun.look_at_from_position(Vector3.ZERO, -dir, Vector3.UP)
	sky_mat.set_shader_parameter("sun_dir", dir if is_day else Vector3(0, -1, 0)); sky_mat.set_shader_parameter("moon_dir", dir if not is_day else Vector3(0, -1, 0)); sky_mat.set_shader_parameter("zenith", ze); sky_mat.set_shader_parameter("horizon", ho); sky_mat.set_shader_parameter("sun_col", sc * (se / 2.0) * (1.0 - gl)); sky_mat.set_shader_parameter("cloud_lit", cl); sky_mat.set_shader_parameter("cloud_dark", cd); sky_mat.set_shader_parameter("cover", cover); sky_mat.set_shader_parameter("stars", clampf(night * 1.4 - 0.4, 0, 1) * (1.0 - gl)); sky_mat.set_shader_parameter("clouds_t", clouds); sky_mat.set_shader_parameter("flash", flash); sky_mat.set_shader_parameter("haze", clampf((fog_k - 1.5) * 0.30, 0.0, 0.93))
	env.background_color = ho; env.fog_light_color = ho.lerp(ze, 0.25); env.fog_light_energy = 1.0; env.fog_sun_scatter = 0.12 * (1.0 - gl) * (1.0 if is_day else 0.0); env.fog_density = (0.00075 + 0.0005 * night + rain * 0.0016 + gl * 0.0003) * fog_k; env.ambient_light_energy = am * lerpf(k_amb, k_nig, night) + flash * 0.8; env.ambient_light_color = ho.lerp(Color(0.62, 0.60, 0.56), 0.35).lerp(Color(0.60, 0.56, 0.60), low * 0.85).lerp(Color(0.325, 0.350, 0.415), night); env.ambient_light_sky_contribution = lerpf(0.55, 0.25, night)
	# the same light once more for the shaders, by direction: blue from above, warm from the sunlit street and from the houses across it
	var hz := ho.srgb_to_linear(); var zn := ze.srgb_to_linear(); var ct := env.ambient_light_sky_contribution; var A := env.ambient_light_color.srgb_to_linear() * env.ambient_light_energy * (1.0 - ct); var sl := sc.srgb_to_linear() * sun.light_energy; var hd := Vector2(dir.x, dir.z); var hs := hd.length(); hd /= maxf(hs, 0.001)
	var up_ := A + (hz * 0.6 + zn * 0.4) * ct; var sd := A + (hz * 0.50 + zn * 0.175) * ct; var gb := Color(sl.r, sl.g * 0.93, sl.b * 0.82) * dir.y * 0.055; var ac := Color(sl.r, sl.g * 0.92, sl.b * 0.80) * hs * 0.085; sd = sd * 0.86 + gb * 0.8; var cool := (1.0 - night) * (1.0 - gl) * (1.0 - low * 0.55); up_ = Color(up_.r * lerpf(1.0, 0.84, cool), up_.g * lerpf(1.0, 0.97, cool), up_.b * lerpf(1.0, 1.24, cool)); sd = Color(sd.r * lerpf(1.0, 0.90, cool), sd.g * lerpf(1.0, 0.98, cool), sd.b * lerpf(1.0, 1.16, cool)); var dn := A * 0.42 + gb * 2.0
	RenderingServer.global_shader_parameter_set("g_au", Vector4(up_.r, up_.g, up_.b, hd.x)); RenderingServer.global_shader_parameter_set("g_ah", Vector4(sd.r, sd.g, sd.b, hd.y)); RenderingServer.global_shader_parameter_set("g_ad", Vector4(dn.r, dn.g, dn.b, 0.0)); RenderingServer.global_shader_parameter_set("g_ax", Vector4(ac.r, ac.g, ac.b, 0.0))
	env.adjustment_saturation = lerpf(0.97, 0.95, night) - gl * 0.08; env.adjustment_contrast = 1.0; exp_ = (lerpf(1.25, 1.30, night) + 0.12 * low + 0.50 * gl * (1.0 - night)) * bright * k_exp; env.tonemap_exposure = exp_ * adapt; to_sun = dir if is_day else Vector3.ZERO; plain = (1.0 - night) * (1.0 - gl) * fade
	var hn := hour + 24.0 if hour < 12.0 else hour; var late := smoothstep(22.0, 25.5, hn) * (1.0 - 0.6 * smoothstep(28.6, 30.4, hn))      # how many windows are dark already
	var hl := ho.srgb_to_linear(); var zl := ze.srgb_to_linear(); var wl := lerpf(1.0, 0.03, night) * (1.0 - gl * 0.25); RenderingServer.global_shader_parameter_set("g_sky", Vector4(hl.r * 1.45 + flash * 0.4, hl.g * 1.45 + flash * 0.4, hl.b * 1.45 + flash * 0.5, wl)); RenderingServer.global_shader_parameter_set("g_zen", Vector4(zl.r * 1.8 + hl.r * 0.14, zl.g * 1.8 + hl.g * 0.14, zl.b * 1.6 + hl.b * 0.12, late))
	RenderingServer.global_shader_parameter_set("g_cloud", Vector4(-clock * 5.2, -clock * 1.9, 0.24 + 0.58 * cover, 0.62 * (1.0 - night) * (1.0 - gl)))      # shade of single clouds, drifting over the land
	RenderingServer.global_shader_parameter_set("g_night", lit); RenderingServer.global_shader_parameter_set("g_wet", wet); RenderingServer.global_shader_parameter_set("g_rain", rain); RenderingServer.global_shader_parameter_set("g_clock", clock)
	if slow: refl.sky_top_color = ze.lerp(cl, cover * 0.35); refl.sky_horizon_color = ho; refl.ground_horizon_color = ho.darkened(0.35); refl.ground_bottom_color = Color(0.20, 0.185, 0.165) * clampf(se * 0.45, 0.04, 1.0); refl.sky_curve = 0.12
