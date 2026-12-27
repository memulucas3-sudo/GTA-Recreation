shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform, fog_disabled;
// The jets of a fountain, all in one draw call. Every spot of the picture asks when its water left the nozzle: once on the way up, once on the way down.
#include "res://shaders/world.gdshaderinc"
uniform vec3 lit = vec3(0.9); uniform vec3 shd = vec3(0.4);
varying vec2 at; varying flat vec4 k; varying vec3 wp;
void vertex() {
	vec3 p = MODEL_MATRIX[3].xyz; float ph = INSTANCE_CUSTOM.x; float h = INSTANCE_CUSTOM.y * (0.74 + 0.26 * sin(g_clock * 0.85 + ph * 6.2831853)); float w = 0.26 + 0.24 * h;      // height now, half width
	vec3 c = CAMERA_POSITION_WORLD - p; vec3 r = normalize(cross(vec3(0.0, 1.0, 0.0), c) + vec3(1e-4, 0.0, 0.0)); at = vec2(VERTEX.x * 2.0 * w, VERTEX.y * h * 1.10); k = vec4(sqrt(19.62 * h), ph, h, w); wp = p + r * at.x + vec3(0.0, at.y, 0.0) + vec3(g_wind.x, 0.0, g_wind.y) * g_wind.z * at.y * at.y * 0.012; VERTEX = (VIEW_MATRIX * vec4(wp, 1.0)).xyz;
}
void fragment() {
	float v0 = k.x, d2 = v0 * v0 - 19.62 * at.y; float d = sqrt(max(d2, 0.0)); float t1 = (v0 - d) / 9.81, t2 = (v0 + d) / 9.81; float s1 = 0.035 + 0.15 * t1, s2 = 0.05 + 0.27 * t2; float r1 = at.x / s1, r2 = at.x / s2;
	float n1 = texture(g_noise, vec2(r1 * 0.055 + k.y * 7.0, (t1 - g_clock) * 0.55)).r, n2 = texture(g_noise, vec2(r2 * 0.12 + k.y * 3.1, (t2 - g_clock) * 0.42)).g, n3 = texture(g_noise, vec2(at.x * 1.9 + k.y, (t2 - g_clock) * 1.6)).b;
	float up = exp(-r1 * r1 * 1.4) * smoothstep(0.26, 0.56, n1 + 0.20 * exp(-r1 * r1 * 3.0)); float down = exp(-r2 * r2 * 1.1) * smoothstep(0.40, 0.70, n2 * 0.62 + n3 * 0.42) * 0.62; float crown = exp(-pow((at.y - k.z * 0.94) / (0.10 * k.z), 2.0)) * exp(-r2 * r2 * 1.6) * smoothstep(0.32, 0.66, n3) * 0.8;
	float a = clamp(up * 0.92 + down + crown, 0.0, 1.0) * smoothstep(-0.6, 0.5, d2) * smoothstep(0.0, 0.10, at.y + 0.05); if (a < 0.02) discard;
	vec3 c = mix(shd, lit, clamp(0.45 + 0.65 * n1 + 0.25 * at.y / k.z, 0.0, 1.0)) * vec3(0.94, 0.98, 1.0); c += lamp_map(wp.xz, 1.0).rgb * g_night * 0.8 + vec3(0.10, 0.34, 0.36) * g_night * exp(-at.y * 0.7);
	ALBEDO = c * a; ALPHA = a * 0.94;
}
