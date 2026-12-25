// What shines in car paint, glass and wet asphalt: the live colours of the sky above photographs of the town itself (tools/art/envphoto.py), by day and by night. It slides past as things move.
global uniform sampler2D g_env : source_color, filter_linear_mipmap, repeat_enable;       // a street corner by day, half its brightness; a = 1 where something stands, where the sky is a = 0 and r = clouds
global uniform sampler2D g_envn : source_color, filter_linear_mipmap, repeat_enable;      // the same corner under its street lamps, a quarter of its brightness
global uniform vec4 g_sky;      // horizon colour, daylight on the walls
global uniform vec4 g_zen;      // zenith colour, unused
vec3 street_env(vec3 r, vec3 p, float open, float lod) {
	float a = atan(r.x, r.z) / 6.2831853 + (p.x + p.z) * 0.0016; float e = asin(clamp(r.y, -1.0, 1.0)) / 1.5707963; vec2 q = vec2(a, clamp(0.62 - e * (e > 0.0 ? 0.62 * mix(1.0, 1.7, open) : 0.36), 0.01, 0.99));
	vec4 t = textureLod(g_env, q, lod); vec3 sky = mix(g_sky.rgb, g_zen.rgb, smoothstep(0.0, 0.75, r.y)); sky = mix(sky, g_sky.rgb * 1.22 + 0.03 * g_sky.w, t.r * 0.85);
	vec3 wall = t.rgb * 2.0 * g_sky.w * (vec3(0.6) + 0.5 * g_sky.rgb); if (g_night > 0.01) { vec3 town = textureLod(g_lamp, p.xz / WORLD + 0.5, 4.0).rgb; wall += textureLod(g_envn, q, lod).rgb * 4.0 * g_night * clamp(dot(town, vec3(1.5)), 0.0, 1.0); }      // only as bright as the lamps round here: nothing shines like that out in the country
	return mix(sky, wall, t.a);
}
