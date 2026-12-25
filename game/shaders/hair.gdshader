shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx, alpha_to_coverage;
// Hair: a closed hull that carries the baked picture of its own strands. A.r = brightness of the strand, A.gb = cos and sin of twice its angle in the texture, A.a = cover;
// B.xy = relief, B.z = light that reaches it
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
global uniform vec4 g_zen; global uniform vec4 g_sky;
varying vec3 tang; varying float occ; varying float fuzz;
void vertex() { PERSON_VERTEX fuzz = max(UV2.y - kind, 0.0) * 2.5; }
void fragment() {
	vec4 A = texture(ta, vec3(UV, layer)), B = texture(tb, vec3(UV, layer)); vec3 N0 = normalize(NORMAL); if (!FRONT_FACING) N0 = -N0;
	mat3 F = frame(N0, VERTEX, UV); vec2 nxy = B.xy * 2.0 - 1.0; vec3 N = normalize(F * vec3(nxy, 0.85)); vec2 dd = A.gb * 2.0 - 1.0; float an = 0.5 * atan(dd.y, dd.x + 1e-5); vec3 T = normalize(F[0] * cos(an) + F[1] * sin(an)); vec3 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); if (dot(T, up) > 0.0) T = -T; float comb = smoothstep(0.15, 0.75, length(dd));     // where hairs cross each other nothing shines
	float g = A.r * 1.4; float a = ao * B.z; vec3 tone = max(i_hair.rgb, vec3(0.0135, 0.0115, 0.0105)); vec3 alb = tone * mix(0.30, 1.30, clamp(g * 0.80, 0.0, 1.0)) * vc; alb = mix(alb, vec3(0.018), i_fx.z * 0.9); alb = mix(alb, alb * vec3(0.55, 0.05, 0.04) + vec3(0.030, 0.0, 0.0), i_fx.y * 0.55);      // even the blackest hair is never coal
	float cut = A.a; if (fuzz > 0.05) { float nd = abs(dot(N0, normalize(-VERTEX))); cut -= fuzz * smoothstep(0.62, 0.05, nd) * (0.25 + 1.1 * texture(g_noise, UV * 5.0).b); }          // frizzy hair has no hard outline
	ALBEDO = alb; ALPHA = clamp(cut, 0.0, 1.0); ALPHA_SCISSOR_THRESHOLD = 0.42; ALPHA_ANTIALIASING_EDGE = 0.30; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(ta, 0).xy);
	vec3 V = normalize(-VERTEX); ROUGHNESS = 0.5; SPECULAR = 0.0; AO = a; AO_LIGHT_AFFECT = 0.55; NORMAL = N; tang = T; occ = a * mix(0.25, 1.0, clamp(g * g, 0.0, 1.0)) * mix(0.35, 1.0, comb);
	// sheen under the open sky and under street lamps: light from above, along the strand
	vec3 h = normalize(up + V); float th = dot(T, h); float s1 = pow(max(1.0 - th * th, 0.0), 24.0) * comb * g * g; vec4 L = street_light(wp.xz); vec3 env = mix(g_zen.rgb, L.rgb * 1.2, g_night) * mix(0.6, 1.0, L.a);
	EMISSION = alb * lamp_on(L, wp.xz, (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz) * g_night * (0.45 + 0.55 * a) + (i_hair.rgb * 0.8 + 0.005) * env * s1 * 0.26 * occ;
	// what the sky all round puts on every single hair, strongest where the head turns away
	float fr = pow(1.0 - clamp(abs(dot(N, V)), 0.0, 1.0), 3.0); vec3 round_ = mix(mix(g_sky.rgb, g_zen.rgb, 0.18) * vec3(1.06, 1.0, 0.92), L.rgb * 0.8 + vec3(0.05), g_night) * mix(0.45, 1.0, L.a); EMISSION += round_ * (tone * 0.60 + 0.0085) * (0.55 + 3.6 * fr) * g * mix(0.35, 1.0, a) * (1.0 - 0.8 * i_fx.z);
	DYN(alb) SHEEN(L.a)
}
float strand(vec3 T, vec3 V, vec3 L, float p) { vec3 h = normalize(L + V); float d = dot(T, h); return smoothstep(-1.0, 0.0, d) * pow(max(1.0 - d * d, 0.0), p); }
void light() {
	float d = dot(NORMAL, LIGHT); vec3 c = LIGHT_COLOR * ATTENUATION; DIFFUSE_LIGHT += c * clamp((d + 0.35) / 1.35, 0.0, 1.0) * clamp((d + 0.35) / 1.35, 0.0, 1.0) / PI * mix(1.0, occ, 0.35);
	vec3 T1 = normalize(tang + NORMAL * 0.10), T2 = normalize(tang - NORMAL * 0.16); float f = clamp(d * 2.0 + 0.25, 0.0, 1.0) * occ;
	SPECULAR_LIGHT += c * f * (strand(T1, VIEW, LIGHT, 64.0) * (ALBEDO * 0.35 + 0.0075) + strand(T2, VIEW, LIGHT, 18.0) * (ALBEDO * 0.8 + 0.002));
}
