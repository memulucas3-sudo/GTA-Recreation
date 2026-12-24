// Cheap believable reflections: live sky colours above a neutral street panorama that slides past as things move.
global uniform sampler2D g_env : source_color, filter_linear_mipmap, repeat_enable;
global uniform vec4 g_sky;      // horizon colour, brightness of lit walls
global uniform vec4 g_zen;      // zenith colour, unused
vec3 street_env(vec3 r, vec3 p, float open, float lod) {
	float a = atan(r.x, r.z) / 6.2831853 + (p.x + p.z) * 0.0016; float e = asin(clamp(r.y, -1.0, 1.0)) / 1.5707963; vec4 t = textureLod(g_env, vec2(a * 2.0, clamp(0.62 - e * (e > 0.0 ? 0.62 * mix(1.0, 1.7, open) : 0.36), 0.02, 0.98)), lod);
	vec3 sky = mix(g_sky.rgb, g_zen.rgb, smoothstep(0.0, 0.75, r.y)); vec3 wall = t.rgb * g_sky.w * (vec3(0.6) + 0.5 * g_sky.rgb); return mix(sky, wall, t.a);
}
