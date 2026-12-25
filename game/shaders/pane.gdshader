shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_premul_alpha;
// Clear glass of the walk-in shops: the street and the sky lie on it, more so at a flat angle; from inside it only catches the lamps. UV2.x > 31.5 = panes of cases and fridges
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
varying vec3 wp; varying vec3 wn; varying flat float within;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = MODEL_NORMAL_MATRIX * NORMAL; within = step(31.5, UV2.x); }
void fragment() {
	vec3 V = normalize(wp - CAMERA_POSITION_WORLD); vec3 n = normalize(wn); float c = dot(V, n); float behind = step(0.0, c); n *= 1.0 - 2.0 * behind; c = abs(c);
	float f = pow(1.0 - c, 5.0); float room = max(within, behind); vec2 w = vec2(h21(floor(wp.xz * 0.7 + 0.5) + floor(wp.y * 0.6)), h21(floor(wp.xz * 0.9 + 3.5))) - 0.5; vec3 rv = reflect(V, normalize(n + vec3(w.x, w.y * 0.6, -w.x) * 0.02));
	vec3 e = room > 0.5 ? vec3(0.55, 0.50, 0.42) * (0.35 + 0.65 * smoothstep(0.1, 0.9, rv.y)) : street_env(rv, wp, 0.35, clamp(-VERTEX.z * 0.02, 0.0, 4.0)); float k = mix(0.085 + 0.90 * f, 0.03 + 0.42 * f, room);
	float dust = texture(g_grime, vec2(wp.x + wp.z, wp.y) * 0.31).g * 0.035 * (1.0 - within); ALBEDO = e * k + vec3(dust) * mix(0.35, 1.0, 1.0 - g_night) * 0.5; ALPHA = clamp(k + 0.03 + dust, 0.0, 1.0);
}
