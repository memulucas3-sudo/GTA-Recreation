shader_type spatial;
render_mode cull_back, blend_mix, depth_draw_never, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
#include "res://shaders/car.gdshaderinc"
varying vec3 wp; varying vec3 lp; varying flat float gid; varying float dmg;
void vertex() { float c = floor(UV2.x + 0.5); float part = floor(c / 32.0); gid = CUSTOM0.w; lp = VERTEX; dmg = car_vertex(VERTEX, NORMAL, CUSTOM0, part); if (bit(i_tex.w, gid)) VERTEX = vec3(0.0, 0.5, 0.0); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 N = normalize(NORMAL), V = normalize(VERTEX); vec3 Rw = normalize((INV_VIEW_MATRIX * vec4(reflect(V, N), 0.0)).xyz); float fr = pow(1.0 - clamp(dot(-V, N), 0.0, 1.0), 4.0); vec4 L = street_light(wp.xz); vec3 e = street_env(Rw, wp, L.a, 0.3) + street_light(wp.xz + Rw.xz * 6.0).rgb * g_night * 0.7 * max(Rw.y, 0.0);
	float ck = smoothstep(0.25, 0.5, dmg); vec2 q = lp.x * vec2(1.0, 0.2) + lp.zy * vec2(1.3, 1.0); vec4 nz = texture(g_noise, q * 0.9); float web = smoothstep(0.045, 0.0, abs(nz.r - 0.5)) + smoothstep(0.04, 0.0, abs(nz.g - 0.52)); web *= ck;
	float a = 0.52 + 0.45 * fr; ALBEDO = mix(vec3(0.008, 0.012, 0.013), vec3(0.6, 0.65, 0.66), min(web, 1.0) * 0.7); ALPHA = clamp(a + web * 0.5 + i_state.w * 0.4, 0.0, 1.0); ROUGHNESS = 0.08; SPECULAR = 0.6; EMISSION = e * (0.10 + 0.85 * fr) * (1.0 - i_state.w) / max(ALPHA, 0.3) * 0.75; NORMAL = N;
}
