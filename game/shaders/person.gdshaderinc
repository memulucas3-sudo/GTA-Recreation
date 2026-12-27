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
// one wound: blood soaks in round it and runs down in thin streams, a bruise only darkens, a bullet leaves a hole
void hurt_at(vec4 w, vec3 p, float n, inout float blood, inout float dark, inout float hole) {
	float k = floor(w.w), r = w.w - k; if (r < 0.004) return;
	vec3 d = p - w.xyz; float l = length(d); if (l > r * 3.6 + 0.05) return;
	if (k > 1.5 && k < 2.5) { dark = max(dark, smoothstep(1.0, 0.25, l / r + (n - 0.5) * 0.5)); return; }
	vec3 e = d; e.y *= d.y < 0.0 ? 0.62 : 1.25; float q = length(e) / (r * 0.62) + (n - 0.5) * 1.7; float b = smoothstep(1.0, 0.72, q);
	float lane = texture(g_noise, vec2((p.x + p.z * 0.83 + w.x) * 1.35, w.y * 3.0 + 0.31)).b, side = length(d.xz) / (r * 0.95), run = (lane * 1.5 - 0.42 - side * side * 0.8) * r * 4.2;      // how far each stream has come
	b = max(b, smoothstep(0.0, 0.006, run + d.y) * step(d.y, 0.0) * smoothstep(1.05, 0.8, side) * smoothstep(0.34, 0.46, lane + (n - 0.5) * 0.25)); blood = max(blood, b);
	if (k > 0.5 && k < 1.5) hole = max(hole, smoothstep(0.011, 0.006, l)); if (k > 2.5) hole = max(hole, smoothstep(0.006, 0.002, abs(d.y + d.x * 0.6)) * smoothstep(0.055, 0.045, l));
}
vec3 gore(vec3 alb, vec3 p, inout float r, inout float sp) {
	float s = i_w0.w + i_w1.w + i_w2.w + i_w3.w + i_fx.y; if (s < 0.004) return alb;
	float n = texture(g_noise, vec2(p.x + p.z * 0.7, p.y * 0.55) * 2.3).r * 0.62 + texture(g_noise, vec2(p.x - p.z, p.y) * 9.0).g * 0.38; float b = 0.0, k = 0.0, h = 0.0;
	hurt_at(i_w0, p, n, b, k, h); hurt_at(i_w1, p, n, b, k, h); hurt_at(i_w2, p, n, b, k, h); hurt_at(i_w3, p, n, b, k, h);
	float spat = texture(g_noise, p.xy * 3.1 + p.z * 2.3).b * 0.75 + texture(g_noise, vec2(p.x + p.z, p.y) * 1.1).r * 0.35; float th = 1.06 - i_fx.y * 0.62; b = max(b, smoothstep(th, th + 0.05, spat));      // spatter all over
	alb = mix(alb, alb * vec3(0.50, 0.30, 0.42), k * 0.75); alb = mix(alb, alb * vec3(0.16, 0.02, 0.02) + vec3(0.085, 0.003, 0.002), b * 0.93); alb = mix(alb, vec3(0.012, 0.001, 0.001), h); r = mix(r, 0.24, b * 0.85); sp = mix(sp, 0.55, b); return alb;
}
