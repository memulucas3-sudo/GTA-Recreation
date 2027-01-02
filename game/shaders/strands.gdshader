shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx, alpha_to_coverage;
// Hair as locks of painted strands: ta.r = how light a hair is, g = how high it lies in its lock, b = its slant across the ribbon, a = cover. Colour from the wearer (i_hair).
#define HERO
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
global uniform vec4 g_zen; global uniform vec4 g_sky;
uniform sampler2D ts : filter_linear_mipmap, repeat_disable;
varying vec3 tang; varying float occ; varying flat float lash;
void vertex() { ao = COLOR.a; vc = COLOR.rgb; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; lash = step(0.5, UV2.y); sunny = cloud_light(MODEL_MATRIX[3].xz); }
void fragment() {
	vec4 A = texture(ts, UV); vec3 V = normalize(-VERTEX), N = normalize(NORMAL); if (dot(N, V) < -0.25) N = -N;
	ALPHA = A.a; ALPHA_SCISSOR_THRESHOLD = 0.15; ALPHA_ANTIALIASING_EDGE = 0.25; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(ts, 0));          // together 0.40: strands.py makes the smaller pictures for exactly this edge
	float s = (A.b - 0.5) * PI; vec3 T = normalize(normalize(BINORMAL) * cos(s) + normalize(TANGENT) * sin(s)); vec3 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); float ink = dot(vc, vec3(0.3333)), low = mix(0.45, 1.0, min(2.0 * ink * ink, 1.0)), g = A.r * 1.5, a = ao * mix(0.62, 1.0, A.g) * low;          // ink = how light the painted hair below is, low = how much of the light gets in there: the lock takes both over, else single locks lie on fair and grey heads like flakes
	
	vec3 tone = max(i_hair.rgb, vec3(0.0135, 0.0115, 0.0105)); vec3 alb = tone * mix(0.55, 1.75, clamp(g * 0.72, 0.0, 1.0)) * vc * mix(0.86, 1.0, smoothstep(0.5, 0.95, ink)); alb = mix(alb, vec3(0.012, 0.009, 0.007) + tone * 0.12, lash); alb = mix(alb, vec3(0.018), i_fx.z * 0.9); alb = mix(alb, alb * vec3(0.55, 0.05, 0.04) + vec3(0.030, 0.0, 0.0), i_fx.y * 0.55 * (1.0 - lash)); alb *= 1.0 - 0.45 * i_fx.x;
	ALBEDO = alb; ROUGHNESS = 0.5; SPECULAR = 0.0; AO = a; AO_LIGHT_AFFECT = 0.45; NORMAL = N; T = normalize(T + N * (g - 0.75) * 0.34); tang = T; occ = a * mix(mix(0.45, 1.0, clamp(g * g, 0.0, 1.0)), 1.0, 1.0 - low);
	vec3 h = normalize(up + V); float th = dot(T, h); float s1 = pow(max(1.0 - th * th, 0.0), 22.0) * g * g; vec4 L = street_light(wp.xz); vec3 env = mix(g_zen.rgb, L.rgb * 1.2, g_night) * mix(0.6, 1.0, L.a); vec3 nw = (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz; bool in_ = indoors(wp); if (in_) env = g_in.rgb * 1.2;
	EMISSION = alb * lamp_on(L, wp.xz, nw) * g_night * (0.45 + 0.55 * a) + (tone * ink * 0.9 + 0.006) * env * s1 * 0.30 * occ * (1.0 - 0.7 * lash);
	float fr = pow(1.0 - clamp(abs(dot(N, V)), 0.0, 1.0), 3.0); vec3 round_ = mix(mix(g_sky.rgb, g_zen.rgb, 0.18) * vec3(1.06, 1.0, 0.92), L.rgb * 0.8 + vec3(0.05), g_night) * mix(0.45, 1.0, L.a); if (in_) round_ = g_in.rgb * 0.42; EMISSION += round_ * (tone * mix(ink, 1.0, 0.25) * 0.70 + 0.014) * (0.55 + 2.2 * fr) * g * mix(0.30, 1.0, a) * (1.0 - 0.8 * i_fx.z) * (1.0 - lash);
	DYN(alb * a) SHEEN(L.a)
}
float strand(vec3 T, vec3 V, vec3 L, float p) { vec3 h = normalize(L + V); float d = dot(T, h); return smoothstep(-1.0, 0.0, d) * pow(max(1.0 - d * d, 0.0), p); }
void light() {
	float s_ = ATTENUATION; CALM(s_) s_ *= sunny;
	float d = dot(NORMAL, LIGHT); vec3 c = LIGHT_COLOR * s_; float w = clamp((d + 0.40) / 1.40, 0.0, 1.0); DIFFUSE_LIGHT += c * w * w / PI * mix(1.0, occ, 0.45);
	vec3 T1 = normalize(tang + NORMAL * 0.10), T2 = normalize(tang - NORMAL * 0.16); float f = clamp(d * 2.0 + 0.30, 0.0, 1.0) * occ * (1.0 - 0.8 * lash);
	SPECULAR_LIGHT += c * f * (strand(T1, VIEW, LIGHT, 60.0) * (ALBEDO * 0.26 + 0.0075) + strand(T2, VIEW, LIGHT, 12.0) * (ALBEDO * mix(0.66, 0.24, smoothstep(0.015, 0.10, ALBEDO.r)) + 0.0016));
}
