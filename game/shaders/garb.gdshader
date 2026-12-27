shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Clothes and boots of the leading characters: one painted sheet (ta = colour + metal, tb = relief, light, gloss) and, close up, the threads of the cloth themselves (tf)
#define HERO
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
varying float dens; varying flat float weave;
void vertex() { ao = COLOR.a; vc = COLOR.rgb; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; rest = CUSTOM0.xyz; dens = UV2.x; weave = floor(UV2.y * 20.0 + 0.5); }
void fragment() {
	vec4 A = texture(ta, UV), B = texture(tb, UV), D = texture(tf, vec3(UV * dens, weave)); vec3 V = normalize(-VERTEX), N0 = normalize(NORMAL); float me = A.a; vec2 n = B.xy * 2.0 - 1.0; n += (D.xy * 2.0 - 1.0) * 0.80 * (1.0 - me);
	vec3 N = normalize(normalize(TANGENT) * n.x + normalize(BINORMAL) * n.y + N0 * sqrt(max(0.1, 1.0 - min(dot(n, n), 0.9)))); float a = B.z * ao, r = clamp(B.w + (D.a - 0.5) * 0.30, 0.08, 1.0), sp = mix(0.26, 0.5, me); vec3 alb = A.rgb * vc * (0.72 + 0.56 * D.b);
	alb = gore(alb, rest, r, sp); alb = mix(alb, vec3(0.02, 0.018, 0.016), i_fx.z * 0.92); alb *= 1.0 - 0.38 * i_fx.x * (1.0 - me); r = mix(r, r * 0.55, i_fx.x); float nv = clamp(dot(N, V), 0.0, 1.0);
	vec4 L = street_light(wp.xz); vec3 nw = (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz; vec3 em = alb * lamp_on(L, wp.xz, nw) * g_night * (0.40 + 0.60 * a); em += (alb * 0.7 + 0.014) * (L.rgb * 0.55 + vec3(0.050, 0.062, 0.095)) * g_night * pow(1.0 - nv, 3.0) * (0.55 + 0.45 * nw.y) * a; em += alb * i_fx.w;
	em += (alb * 0.75 + 0.012) * hemi(nw) * pow(1.0 - nv, 3.0) * a * 0.55 * (1.0 - me) * (1.0 - i_fx.z);          // loose fibres stand off the cloth and shine at the edge
	NORMAL = N; ALBEDO = alb; ROUGHNESS = r; SPECULAR = sp; METALLIC = me; AO = a * mix(0.6, 1.0, L.a); AO_LIGHT_AFFECT = 0.45; EMISSION = em; DYN(alb) SHEEN(L.a * mix(1.0, 1.6, me))
}
