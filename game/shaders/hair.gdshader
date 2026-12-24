shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
void vertex() { PERSON_VERTEX }
void fragment() {
	vec4 A = texture(ta, vec3(UV, layer)), B = texture(tb, vec3(UV, layer)); vec3 N = normalize(NORMAL); if (!FRONT_FACING) N = -N;   // cards are lit by the direction the lock faces, whichever side is seen
	 mat3 F = frame(N, VERTEX, UV); vec2 nxy = B.xy * 2.0 - 1.0; N = normalize(F * vec3(nxy, 0.8)); vec3 T = normalize(F[1]); vec3 V = normalize(-VERTEX); vec3 l = normalize((VIEW_MATRIX * vec4(0.35, 0.8, 0.45, 0.0)).xyz); vec3 h = normalize(l + V); float th = dot(T, h); float aniso = pow(sqrt(max(0.0, 1.0 - th * th)), 60.0);
	vec4 L = street_light(wp.xz); vec3 alb = i_hair.rgb * (0.45 + 1.1 * A.g) * vc; alb = mix(alb, vec3(0.02), i_fx.z * 0.9); ALBEDO = alb; ALPHA = A.a; ALPHA_SCISSOR_THRESHOLD = 0.16 + 0.52 * fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))); ROUGHNESS = 0.55; SPECULAR = 0.25; float a = ao * B.z; AO = a; AO_LIGHT_AFFECT = 0.6; NORMAL = N;
	EMISSION = (i_hair.rgb + 0.012) * aniso * 0.42 * a * a * mix(1.0, 0.15, g_night) * L.a + alb * L.rgb * g_night * (0.5 + 0.5 * a); DYN(alb)
}
