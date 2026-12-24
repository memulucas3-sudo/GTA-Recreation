shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
void vertex() { PERSON_VERTEX }
void fragment() {
	vec4 A = texture(ta, vec3(UV, layer)), B = texture(tb, vec3(UV, layer)); vec2 nxy = B.xy * 2.0 - 1.0; vec3 N0 = normalize(NORMAL); mat3 F = frame(N0, VERTEX, UV); vec3 N = normalize(F * vec3(nxy, sqrt(max(0.1, 1.0 - dot(nxy, nxy))))); float a = B.z * ao, r = B.w; vec3 alb; vec3 em = vec3(0.0); float sp = 0.35;
	vec3 V = normalize(-VERTEX); float nv = clamp(dot(N, V), 0.0, 1.0);
	if (kind < 0.5) { alb = mix(A.rgb, A.rgb * tint * 2.0, A.a) * vc; em += alb * pow(1.0 - nv, 3.0) * 0.05; sp = 0.25; }
	else if (kind < 1.5) { alb = tint * A.rgb * 2.0; float lum = dot(tint, vec3(0.33)); alb = mix(alb, i_hair.rgb * (0.7 + 0.6 * A.g), A.a); alb += (1.0 - A.a) * vec3(0.05, 0.012, 0.006) * pow(1.0 - nv, 2.5) * smoothstep(0.03, 0.4, lum) * 1.6; sp = 0.42; }
	else if (kind < 2.5) { alb = tint * (0.55 + 0.9 * A.g) * vc; sp = 0.5; }
	else if (kind < 3.5) { alb = A.rgb * 0.9; r = 0.06; sp = 0.6; vec3 h = normalize(V + normalize((VIEW_MATRIX * vec4(0.35, 0.75, 0.55, 0.0)).xyz)); em += vec3(0.5) * pow(max(dot(N0, h), 0.0), 220.0); }
	else if (kind < 4.5) { alb = A.rgb * vc * mix(vec3(1.0), tint * 2.0, A.a); }
	else { alb = A.rgb * vc; em += alb * 1.5 * max(g_night, 0.15); }
	if (kind < 2.5 || kind > 3.5) alb = gore(alb, rest, r, sp); alb = mix(alb, vec3(0.02, 0.018, 0.016), i_fx.z * 0.92); r = mix(r, r * 0.5, i_fx.x);
	vec4 L = street_light(wp.xz); vec3 nw = (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz;
	// lamps light a person from above, the ground and the shop fronts throw some of it back, and the edge of the figure catches the glow of the street behind
	em += alb * L.rgb * g_night * (0.50 + 0.50 * a) * (0.80 + 0.42 * nw.y + 0.10 * nw.x); em += (alb * 0.7 + 0.018) * (L.rgb * 0.55 + vec3(0.050, 0.062, 0.095)) * g_night * pow(1.0 - nv, 3.0) * (0.55 + 0.45 * nw.y) * a; em += alb * i_fx.w;
	NORMAL = N; ALBEDO = alb; ROUGHNESS = r; SPECULAR = sp; AO = a * mix(0.6, 1.0, L.a); AO_LIGHT_AFFECT = 0.45; EMISSION = em; DYN(alb)
}
