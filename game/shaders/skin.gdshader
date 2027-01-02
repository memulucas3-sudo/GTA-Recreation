shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// Skin and eyes of the leading characters. ta = colour + how far light runs through (ears, nostrils, lips), tb = relief along u and v, light that reaches it, gloss.
// The phone renderer has no scattering under the skin, so it happens here, light by light: red travels further than green and blue, shadows get a warm edge.
#define HERO
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
varying vec3 soft_n; varying float thin; varying float occ; varying float dens; varying flat float eye; varying float fur; varying vec3 lie;
void vertex() { ao = COLOR.a; vc = COLOR.rgb; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; rest = CUSTOM0.xyz; dens = UV2.x; eye = step(0.5, UV2.y); sunny = cloud_light(MODEL_MATRIX[3].xz); }
vec3 bounce(float a, vec3 c) { vec3 x = 2.0404 * c - 0.3324, y = -4.7951 * c + 0.6417, z = 2.7552 * c + 0.6903; return max(vec3(a), ((a * x + y) * a + z) * a); }      // light thrown to and fro in a hollow takes on the colour of the skin
void fragment() {
	vec3 V = normalize(-VERTEX), N0 = normalize(NORMAL), T = normalize(TANGENT), Q = normalize(BINORMAL); vec4 L = street_light(wp.xz); vec3 em = vec3(0.0), alb, N; float r, a, sp = 0.36;
	if (eye > 0.5) {
		vec2 c = UV - vec2(0.9375, 0.125); vec2 g = vec2(i_gaze.x, -i_gaze.y) * vec2(0.0508, 0.1017); vec2 vt = vec2(dot(V, T), dot(V, Q)) * vec2(0.5, 1.0); c -= g; float q = length(c * vec2(2.0, 1.0)); c -= vt * 0.0085 * smoothstep(0.046, 0.030, q);      // the iris lies behind the cornea
		vec4 A = texture(ta, vec2(0.9375, 0.125) + clamp(c, vec2(-0.0605, -0.121), vec2(0.0605, 0.121))); alb = A.rgb * mix(0.35, 1.0, ao) * mix(1.30, 0.84, smoothstep(0.036, 0.046, q)); N = N0; a = ao; r = 0.12; sp = 0.5; thin = 0.25; fur = 0.0; lie = T;
		vec3 rv = reflect(-V, N); vec3 R = (INV_VIEW_MATRIX * vec4(rv, 0.0)).xyz; float f = 0.028 + 0.5 * pow(1.0 - max(dot(N, V), 0.0), 5.0); em += (indoors(wp) ? room_gloss(R) + g_in.rgb * 14.0 * smoothstep(0.62, 0.70, R.y) * smoothstep(0.90, 0.80, R.y) : street_env(R, wp, L.a, 1.5) * mix(0.5, 1.0, L.a) * mix(0.55, 1.5, smoothstep(-0.05, 0.45, R.y))) * f * ao;
		float cl = smoothstep(0.978, 0.990, dot(rv, vec3(-0.27, 0.36, 0.893))) * 0.80 + 0.10 * smoothstep(0.975, 0.992, dot(rv, vec3(0.34, -0.16, 0.927))); em += cl * (mix(g_au.rgb * 0.55 + 0.10, L.rgb * 0.9 + vec3(0.05, 0.055, 0.07), g_night)) * mix(0.55, 1.0, ao);          // the bright sky (or the next lamp) mirrored in the wet cornea: without it eyes look dead
	} else {
		vec2 way = vc.gb * 2.0 - 1.0; lie = normalize(T * way.x + Q * way.y + N0 * 0.001);          // the way the hair lies
		vec4 A = texture(ta, UV), B = texture(tb, UV), D = texture(tf, vec3(UV * vec2(2.0, 1.0) * dens, 6.0)); vec2 n = B.xy * 2.0 - 1.0; n += (D.xy * 2.0 - 1.0) * 0.55 * smoothstep(0.0, 0.2, 1.0 - A.a * 0.8); N = normalize(T * n.x + Q * n.y + N0 * sqrt(max(0.1, 1.0 - dot(n, n)))); alb = A.rgb * (0.90 + 0.20 * D.b); a = B.z * ao; r = clamp(B.w + (D.a - 0.5) * 0.35, 0.2, 1.0); thin = smoothstep(0.30, 1.0, A.a); fur = 1.0 - smoothstep(0.02, 0.26, A.a); sp *= 1.0 - fur;
		alb = gore(alb, rest, 1.0, r, sp); alb = mix(alb, vec3(0.02, 0.018, 0.016), i_fx.z * 0.92); r = mix(r, r * 0.42, i_fx.x);
	}
	float nv = clamp(dot(N, V), 0.0, 1.0); vec3 nw = (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz; soft_n = normalize(mix(N, N0, 0.72)); occ = a; vec3 b = bounce(a, alb);
	em += alb * lamp_on(L, wp.xz, nw) * g_night * (0.35 + 0.65 * b); em += (alb * 0.7 + alb.r * 0.045) * (L.rgb * 0.55 + vec3(0.050, 0.062, 0.095)) * g_night * pow(1.0 - nv, 3.0) * (0.55 + 0.45 * nw.y) * a; em += alb * i_fx.w;
	em += (alb * 0.55 + alb.r * 0.052) * hemi(nw) * pow(1.0 - nv, 4.0) * a * a * 0.55 * smoothstep(-0.45, 0.35, nw.y) * (1.0 - eye) * (1.0 - fur) * (1.0 - i_fx.z);          // the fine down on skin catches light at the edge, not under the jaw
	if (fur > 0.01) {          // the body of hair shines like the locks that lie over it (strands.gdshader)
		vec3 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz), h = normalize(up + V); float g = clamp(dot(alb, vec3(0.3, 0.5, 0.2)) / max(dot(i_hair.rgb, vec3(0.3, 0.5, 0.2)), 0.004) * 0.70, 0.25, 1.5); lie = normalize(lie + N * (g - 0.75) * 0.34); float th = dot(lie, h), s1 = pow(max(1.0 - th * th, 0.0), 22.0) * g * g, fr = pow(1.0 - nv, 3.0); vec3 tone = alb / max(g, 0.3); vec3 env = mix(g_zen.rgb, L.rgb * 1.2, g_night) * mix(0.6, 1.0, L.a), round_ = mix(mix(g_sky.rgb, g_zen.rgb, 0.18) * vec3(1.06, 1.0, 0.92), L.rgb * 0.8 + vec3(0.05), g_night) * mix(0.45, 1.0, L.a); if (indoors(wp)) { env = g_in.rgb * 1.2; round_ = g_in.rgb * 0.42; }
		em += fur * ((tone * 0.9 + 0.006) * env * s1 * 0.30 * a + round_ * (tone * 0.70 + 0.014) * (0.55 + 2.2 * fr) * g * mix(0.30, 1.0, a) * (1.0 - 0.8 * i_fx.z)); occ = a * mix(0.45, 1.0, clamp(g * g, 0.0, 1.0));
	}
	NORMAL = N; ALBEDO = alb; ROUGHNESS = r; SPECULAR = sp; AO = 1.0; AO_LIGHT_AFFECT = 0.0; EMISSION = em; DYN(alb * b) SHEEN(L.a * a * a * (1.0 - eye) * mix(0.25, 1.0, smoothstep(-0.55, 0.25, (INV_VIEW_MATRIX * vec4(reflect(-V, N), 0.0)).y))) IRRADIANCE.rgb *= b * mix(0.75, 1.0, L.a);
}

float strand(vec3 T, vec3 V, vec3 L, float p) { vec3 h = normalize(L + V); float d = dot(T, h); return smoothstep(-1.0, 0.0, d) * pow(max(1.0 - d * d, 0.0), p); }
float ggx(float nh, float a) { float a2 = a * a; float d = nh * nh * (a2 - 1.0) + 1.0; return a2 / (PI * d * d); }
void light() {
	float s_ = ATTENUATION; CALM(s_) s_ *= sunny;
	float nl = dot(NORMAL, LIGHT), ns = dot(soft_n, LIGHT); vec3 w = mix(vec3(0.105, 0.036, 0.018), vec3(0.58, 0.19, 0.10), thin); vec3 k = vec3(mix(nl, ns, 0.72), mix(nl, ns, 0.36), mix(nl, ns, 0.20)); vec3 d = clamp((k + w) / ((1.0 + w) * (1.0 + w)), 0.0, 1.0);
	if (fur > 0.01) { float q = clamp((nl + 0.40) / 1.40, 0.0, 1.0); d = mix(d, vec3(q * q), fur); }
	vec3 sh = LIGHT_IS_DIRECTIONAL ? vec3(pow(s_, 0.80), pow(s_, 0.96), s_) : vec3(s_); float o = mix(1.0, occ, 0.50); DIFFUSE_LIGHT += LIGHT_COLOR * sh * d * vec3(sqrt(o), o, o) / PI;
	vec3 H = normalize(LIGHT + VIEW); float nh = max(dot(NORMAL, H), 0.0), lh = max(dot(LIGHT, H), 0.0); float a = ROUGHNESS * ROUGHNESS, b = min(a * 2.1 + 0.05, 1.0); float f = 0.028 + 0.972 * pow(1.0 - lh, 5.0); float s = ggx(nh, max(a, 0.012)) / max(4.0 * lh * lh * (ROUGHNESS + 0.5), 0.05);
	if (eye < 0.5) s = mix(s, ggx(nh, b) / max(4.0 * lh * lh * (sqrt(b) + 0.5), 0.05), 0.40);
	SPECULAR_LIGHT += LIGHT_COLOR * s_ * clamp(nl, 0.0, 1.0) * s * f * occ * (1.0 - fur);
	if (fur > 0.01) { vec3 T1 = normalize(lie + NORMAL * 0.10), T2 = normalize(lie - NORMAL * 0.16); float q = clamp(nl * 2.0 + 0.30, 0.0, 1.0) * occ * fur; SPECULAR_LIGHT += LIGHT_COLOR * s_ * q * (strand(T1, VIEW, LIGHT, 60.0) * (ALBEDO * 0.24 + 0.0070) + strand(T2, VIEW, LIGHT, 11.0) * (ALBEDO * mix(0.60, 0.20, smoothstep(0.015, 0.10, ALBEDO.r)) + 0.0014)); }
}
