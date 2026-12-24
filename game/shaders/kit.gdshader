shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// Painted metal, timber, concrete... one material for trim and props. UV2.x = layer + 16 * flag, UV2.y = roughness + 1 metal + 2 emissive.
#include "res://shaders/world.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
uniform float lift = 0.0;
varying vec3 wp; varying vec3 col; varying flat float layer; varying flat vec2 prm; varying flat vec4 inst; varying flat float flag; varying float ao;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float c = floor(UV2.x + 0.5); flag = floor(c / 16.0); layer = c - flag * 16.0; prm = UV2; inst = INSTANCE_CUSTOM; col = COLOR.rgb * COLOR.rgb; ao = COLOR.a;
}
void fragment() {
	vec4 A = texture(ta, vec3(UV, layer)); vec4 B = texture(tb, vec3(UV, layer)); vec3 N = normalize(NORMAL); vec3 V = normalize(VERTEX);
	float e = step(1.98, prm.y); float r = prm.y - e * 2.0; float m = step(1.0, r); r -= m;
	vec3 base = col; if (flag > 0.5 && flag < 1.5) base *= inst.rgb;
	vec3 alb = base * min(A.rgb * 2.0, vec3(1.9)); vec2 nxy = B.xy * 2.0 - 1.0; mat3 F = frame(N, VERTEX, UV); NORMAL = normalize(F * vec3(nxy.x, -nxy.y, sqrt(max(0.05, 1.0 - dot(nxy, nxy)))));
	vec4 L = street_light(wp.xz + (INV_VIEW_MATRIX * vec4(N, 0.0)).xz * 0.8); float up = clamp((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y, 0.0, 1.0); alb *= mix(1.0, 0.72, g_wet * up * (1.0 - m)); r = clamp(r * B.z * 2.0, 0.04, 1.0); r = mix(r, r * 0.45, g_wet * up);
	vec3 em = alb * L.rgb * g_night * 0.95 * (0.6 + 0.4 * ao);
	if (e > 0.5) {
		if (flag > 1.5 && flag < 4.5) {                    // traffic light lenses: inst.a = offset + 100 * axis
			float axis = step(100.0, inst.a); float t = mod(g_clock + mod(inst.a, 100.0) + axis * 20.0, 40.0); float st = t < 16.0 ? 4.0 : (t < 19.0 ? 3.0 : 2.0); em = base * (abs(flag - st) < 0.5 ? 4.5 : 0.05);
		} else if (flag > 4.5 && flag < 5.5) em = base * mix(0.12, 5.0, g_night);
		else em = base * mix(0.9, 3.2, g_night);
	}
	ALBEDO = alb; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.5; AO = ao * B.w * mix(0.55, 1.0, L.a); AO_LIGHT_AFFECT = 0.3; EMISSION = em; DYN(alb)
}
