shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Clothes and boots of the leading characters: one painted sheet (ta = colour + metal, tb = relief, light, gloss) and, close up, the threads of the cloth themselves (tf)
#define HERO
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
varying float dens; varying flat float weave; varying float f0_; varying float occ;
void vertex() { ao = COLOR.a; vc = COLOR.rgb; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; rest = CUSTOM0.xyz; dens = UV2.x; weave = floor(UV2.y * 20.0 + 0.5); sunny = cloud_light(MODEL_MATRIX[3].xz); }
void fragment() {
	vec4 A = texture(ta, UV), B = texture(tb, UV), D = texture(tf, vec3(UV * dens, weave)); vec3 V = normalize(-VERTEX), N0 = normalize(NORMAL); float me = A.a; vec2 n = B.xy * 2.0 - 1.0; n += (D.xy * 2.0 - 1.0) * 0.80 * (1.0 - me);
	vec3 N = normalize(normalize(TANGENT) * n.x + normalize(BINORMAL) * n.y + N0 * sqrt(max(0.1, 1.0 - min(dot(n, n), 0.9)))); float a = B.z * ao, r = clamp(B.w + (D.a - 0.5) * 0.30, 0.08, 1.0), sp = mix(0.26, 0.5, me); vec3 alb = A.rgb * vc * (0.72 + 0.56 * D.b);
	alb = gore(alb, rest, 0.0, r, sp); alb = mix(alb, vec3(0.02, 0.018, 0.016), i_fx.z * 0.92); alb *= 1.0 - 0.38 * i_fx.x * (1.0 - me); r = mix(r, r * 0.55, i_fx.x); float nv = clamp(dot(N, V), 0.0, 1.0);
	vec4 L = street_light(wp.xz); vec3 nw = (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz; vec3 em = alb * lamp_on(L, wp.xz, nw) * g_night * (0.40 + 0.60 * a); em += (alb * 0.7 + 0.014) * (L.rgb * 0.55 + vec3(0.050, 0.062, 0.095)) * g_night * pow(1.0 - nv, 3.0) * (0.55 + 0.45 * nw.y) * a; em += alb * i_fx.w;
	em += (alb * 0.75 + 0.012) * hemi(nw) * pow(1.0 - nv, 3.0) * a * 0.55 * (1.0 - me) * (1.0 - i_fx.z);          // loose fibres stand off the cloth and shine at the edge
	NORMAL = N; ALBEDO = alb; ROUGHNESS = r; SPECULAR = sp; f0_ = 0.16 * sp * sp; occ = a; METALLIC = me; AO = a * mix(0.6, 1.0, L.a); AO_LIGHT_AFFECT = 0.45; EMISSION = em; DYN(alb * mix(0.35, 1.0, a)) SHEEN(L.a * mix(1.0, 1.6, me))
}
// cloth is a loose surface: a little light finds its way round the edge
void light() {
	float s = ATTENUATION; CALM(s) s *= sunny; float nl = dot(NORMAL, LIGHT); vec3 c = LIGHT_COLOR * s; DIFFUSE_LIGHT += c * (clamp((nl + 0.10) / 1.21, 0.0, 1.0) * mix(1.0, occ, 0.50) / PI);
	vec3 h = normalize(VIEW + LIGHT); float nh = max(dot(NORMAL, h), 0.0), lh = max(dot(LIGHT, h), 0.0); float a = max(ROUGHNESS * ROUGHNESS, 0.012); a *= a; float q = nh * nh * (a - 1.0) + 1.0; vec3 f = mix(vec3(f0_), ALBEDO, METALLIC); f += (1.0 - f) * pow(1.0 - lh, 5.0);
	SPECULAR_LIGHT += c * f * (max(nl, 0.0) * occ * min(a / (PI * q * q), 60.0) / max(4.0 * lh * lh * (ROUGHNESS + 0.5), 0.05));
}
