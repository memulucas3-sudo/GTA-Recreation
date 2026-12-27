// What a wet street shows: the sky over the gap between the houses, and the houses themselves, as tall as they really stand there (tools/world/tallmap.py). Needs world.gdshaderinc and env.gdshaderinc before it.
global uniform sampler2D g_tall : filter_linear_mipmap, repeat_disable;       // the old square, 1.5 m a pixel, 1 = 63.75 m
global uniform sampler2D g_tall2 : filter_linear_mipmap, repeat_disable;      // the county, 3 m a pixel
global uniform float g_rain;
float tall_at(vec2 p, float lod) { return 63.75 * (home(p) ? textureLod(g_tall, p / WORLD + 0.5, lod).r : textureLod(g_tall2, county_uv(p), max(lod - 1.0, 0.0)).r); }
// r = way of the mirrored ray, soft = how blurred (0 a puddle, 1 damp asphalt), j = 0-1 how the grain of the ground shifts it
// near = 1 close by, 0 far off: windows and shop fronts narrower than a pixel melt into their mean, otherwise they flicker
vec3 street_mirror(vec3 r, vec3 p, float soft, float j, float near) {
	float fl = max(length(r.xz), 0.05); vec2 d = r.xz / fl; float rise = r.y / fl, hit = 0.0, hh = 0.0, ss = 0.0, s = 3.4 * mix(0.85, 1.35, j);
	for (int i = 0; i < 6; i++) {
		float h = s * rise, t = tall_at(p.xz + d * s, 0.2 + soft * 1.8), w = 0.5 + soft * 2.6 + s * 0.02; float k = smoothstep(-w, w, t - h) * smoothstep(0.5, 2.5, t) * (1.0 - hit);
		hit += k; hh += k * h; ss += k * s; s *= 1.62;
	}
	vec3 sky = mix(g_sky.rgb, g_zen.rgb, smoothstep(0.0, 0.75, r.y)); sky *= 0.86 + 0.28 * textureLod(g_noise, d * (0.10 / (rise + 0.35)) + TIME * 0.0006, 2.0 + soft).r;
	if (hit < 0.01) return sky;
	hh /= hit; ss /= hit; vec2 q = p.xz + d * ss; vec2 n = textureLod(g_noise, q * 0.011, 2.0).rg; float along = dot(q, vec2(0.33, 0.29));
	vec3 wall = mix(vec3(0.31, 0.245, 0.195), vec3(0.37, 0.355, 0.33), smoothstep(0.42, 0.58, n.r)) * (0.55 + 0.9 * n.g);
	float f = fract(hh / 3.3), win = smoothstep(0.28, 0.40, f) * smoothstep(0.96, 0.84, f) * smoothstep(0.34, 0.42, fract(along)) * step(3.6, hh); win = mix(0.22, win, near); wall *= 1.0 - 0.45 * win * (1.0 - soft);
	wall *= g_sky.w * (vec3(0.6) + 0.5 * g_sky.rgb);
	float shop = exp(-hh * 0.42) * mix(0.50, smoothstep(0.35, 0.60, fract(along * 0.43 + n.r)), near); wall += vec3(1.0, 0.74, 0.44) * shop * (0.14 + 0.34 * g_night);
	wall += vec3(1.0, 0.66, 0.34) * g_night * 0.42 * win * mix(0.38, step(0.62, h21(floor(vec2(hh / 3.3, along)))), near) * (1.0 - soft * 0.6);
	return mix(sky, wall, hit);
}
// rings where drops strike a puddle, one to a cell, each in its own time
vec2 ripples(vec2 p) {
	vec2 o = vec2(0.0);
	for (int i = 0; i < 2; i++) {
		vec2 q = p * (i == 0 ? 2.1 : 3.0) + float(i) * 17.3, c = floor(q); float a = h21(c), b = h21(c + 5.7), k = fract(TIME * (0.8 + 0.5 * a) + b); vec2 d = q - c - 0.5 - (vec2(a, b) - 0.5) * 0.4; float r = length(d), w = k * 0.42;
		o += d / max(r, 0.02) * sin((r - w) * 42.0) * smoothstep(0.10, 0.0, abs(r - w)) * (1.0 - k) * (1.0 - k);
	}
	return o;
}
