#ifdef HERO
uniform sampler2D ta : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D tb : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray tf : filter_linear_mipmap, repeat_enable;      // fine weaves, leather, pores: relief, brightness, gloss
#else
uniform sampler2DArray ta : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray tf : filter_linear_mipmap, repeat_enable;
#endif
instance uniform vec4 i_skin : source_color = vec4(0.62, 0.42, 0.31, 1.0);
instance uniform vec4 i_hair : source_color = vec4(0.09, 0.06, 0.04, 1.0);
instance uniform vec4 i_top : source_color = vec4(0.5, 0.5, 0.5, 1.0);
instance uniform vec4 i_bot : source_color = vec4(0.5, 0.5, 0.5, 1.0);
instance uniform vec4 i_ext : source_color = vec4(0.5, 0.5, 0.5, 1.0);
instance uniform vec4 i_fx = vec4(0.0);       // wet, blood, burnt, flash
instance uniform vec4 i_w0 = vec4(0.0);       // wounds: place on the body at rest, size (whole part: 0 blood, 1 bullet hole, 2 bruise, 3 cut)
instance uniform vec4 i_w1 = vec4(0.0);
instance uniform vec4 i_w2 = vec4(0.0);
instance uniform vec4 i_w3 = vec4(0.0);
instance uniform vec4 i_gaze = vec4(0.0);     // where the eyes look: to the left, up (radians)
varying flat vec3 tint; varying flat float layer; varying flat float kind; varying flat float slot; varying vec3 wp; varying float ao; varying vec3 vc; varying vec3 rest; varying flat float sunny;
#define PERSON_VERTEX float _a = floor(UV2.x + 0.002); layer = floor(_a / 8.0); slot = _a - layer * 8.0; kind = floor(UV2.y + 0.5); ao = COLOR.a; vc = COLOR.rgb * COLOR.rgb; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; rest = CUSTOM0.xyz; sunny = cloud_light(MODEL_MATRIX[3].xz); tint = slot < 0.5 ? vec3(1.0) : (slot < 1.5 ? i_skin.rgb : (slot < 2.5 ? i_hair.rgb : (slot < 3.5 ? i_top.rgb : (slot < 4.5 ? i_bot.rgb : i_ext.rgb))));
// One wound at rest place w.xyz. n: two noises, skin: 1 on bare skin and hair, 0 on cloth. blood: how much of it lies there (0 to 1: a film, a stream, a clot).
void hurt_at(vec4 w, vec3 p, vec2 n, float bare, inout float blood, inout float dark, inout float hole) {
	float k = floor(w.w), r = w.w - k; if (r < 0.004) return;
	vec3 d = p - w.xyz; float l = length(d); if (l > r * 3.6 + 0.05) return;
	if (k > 1.5 && k < 2.5) { dark = max(dark, smoothstep(1.0, 0.25, l / r + (n.x - 0.5) * 0.5)); return; }
	if (bare > 0.5) {          // a split in the skin, a thin smeared film round it, and streams that find their way down, each with a bead at its end
		float u = w.y > 1.46 ? (atan(p.x, p.z - 0.05) - atan(w.x, w.z - 0.05)) * 0.095 : d.x + d.z * 0.83, gap = clamp(r * 0.38, 0.011, 0.020), id = floor(u / gap + 0.5), h = h11(id * 7.31 + floor(w.x * 900.0) + 31.0), c = u / gap + (texture(g_noise, vec2(id * 0.173 + w.x * 7.0, p.y * 1.7)).g - 0.5) * 0.62;
		float side = id * gap / (r * 0.85), far = r * (0.35 + 3.2 * h * h) * (1.0 - side * side) * step(abs(side), 1.0), top = r * 0.16 * (1.0 - side * side), y = -d.y, end = far - y;
		float wide = mix(0.0013, 0.0027, h11(id * 3.7 + 5.0)) * (1.0 + 0.55 * smoothstep(0.012, 0.002, end)) * sqrt(clamp(end / 0.0035, 0.0, 1.0)) * step(-top, y) * step(0.3, abs(id) < 0.5 ? 1.0 : h), off = abs(c - id) * gap;
		float run = smoothstep(wide + 0.0007, max(wide - 0.0007, 0.0), off) * step(0.0002, wide) * mix(0.62, 0.90, smoothstep(0.014, 0.003, end));
		float clot = smoothstep(1.0, 0.45, length(vec3(d.x, d.y * 1.7, d.z)) / (r * 0.34) + (n.x - 0.5) * 1.3 + (n.y - 0.5) * 0.9), film = smoothstep(1.05, 0.25, l / (r * 0.95) + (n.y - 0.5) * 1.5 + (n.x - 0.5) * 0.9) * 0.34;
		blood = max(blood, max(max(run, clot), film)); if (k > 2.5 || k < 0.5) hole = max(hole, smoothstep(0.0016, 0.0004, abs(d.y + d.x * 0.45 + (n.y - 0.5) * 0.004)) * smoothstep(r * 0.30, r * 0.18, l) * 0.8);
	} else {          // cloth drinks it: one stain that spreads, longer downwards, wettest in the middle, with a darker rim
		vec3 e = d; e.y *= d.y < 0.0 ? 0.55 : 1.15; float q = length(e) / (r * 0.80) + (n.x - 0.5) * 0.70 + (n.y - 0.5) * 0.35; blood = max(blood, smoothstep(1.03, 0.94, q) * (0.72 + 0.16 * smoothstep(0.72, 0.95, q) + 0.20 * smoothstep(0.6, 0.1, q)));
	}
	if (k > 0.5 && k < 1.5) hole = max(hole, smoothstep(0.0075, 0.0052, l + (n.y - 0.5) * 0.003));
}
// drops that flew: balls strewn in space, the surface cuts round spots of every size out of them
float drops_(vec3 p, float cell, float much) { vec3 i = floor(p / cell), f = p - (i + 0.5) * cell; vec3 q = fract(i * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yxz + 33.33); q = fract((q.xxy + q.yxx) * q.zyx); float b = fract(q.x * 91.7 + q.y * 37.1); float r = cell * (0.07 + 0.30 * b * b); return step(fract(q.z * 53.0 + q.x * 17.0), much) * smoothstep(r, r * 0.80, length(f - (q - 0.5) * cell * 0.38)); }
vec3 gore(vec3 alb, vec3 p, float bare, inout float r, inout float sp) {
	float s = i_w0.w + i_w1.w + i_w2.w + i_w3.w + i_fx.y; if (s < 0.004) return alb;
	vec2 n = vec2(texture(g_noise, vec2(p.x + p.z * 0.7, p.y * 0.8) * 2.3).r, texture(g_noise, vec2(p.x - p.z, p.y) * 7.0).g); float b = 0.0, k = 0.0, h = 0.0;
	hurt_at(i_w0, p, n, bare, b, k, h); hurt_at(i_w1, p, n, bare, b, k, h); hurt_at(i_w2, p, n, bare, b, k, h); hurt_at(i_w3, p, n, bare, b, k, h);
	if (i_fx.y > 0.01) { float m = i_fx.y * smoothstep(0.38, 0.66, n.x); b = max(b, 0.85 * max(drops_(p, 0.0165, m * 1.7), drops_(p + 3.7, 0.0072, m * 1.5))); }
	alb = mix(alb, alb * vec3(0.50, 0.30, 0.42), k * 0.75);
	float thin = min(b * 2.2, 1.0), deep = smoothstep(0.35, 1.0, b); alb = mix(alb, alb * vec3(0.62, 0.085, 0.070) + vec3(0.030, 0.0012, 0.0010), thin); alb = mix(alb, vec3(0.098, 0.0042, 0.0034), deep * mix(0.80, 0.94, bare)); alb = mix(alb, vec3(0.016, 0.001, 0.001), h);
	r = mix(r, bare > 0.5 ? 0.20 : 0.60, thin * 0.85); sp = mix(sp, bare > 0.5 ? 0.55 : 0.30, thin); return alb;
}
