shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled, ambient_light_disabled;
// Glow round every street lamp of the city: a halo that never gets smaller than a point, so that the far streets glitter, and near by a faint cone of light in the damp air.
// UV2.x: 0 = halo, 1 = cone. The transform holds the place of the lens and, in its scale, the height above the street.
#include "res://shaders/world.gdshaderinc"
varying vec3 tint; varying flat float part; varying float k; varying vec2 cone;
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz; float h = length(MODEL_MATRIX[1].xyz); vec3 v = (VIEW_MATRIX * vec4(c, 1.0)).xyz; float d = length(v); part = UV2.x; cone = vec2(0.0, 1.0); vec3 l = textureLod(g_lamp, c.xz / WORLD + 0.5, 0.0).rgb; tint = l * l + 0.02; tint = tint / max(tint.r, max(tint.g, tint.b)) * vec3(1.0, 0.86, 0.68); vec2 q = UV * 2.0 - 1.0;
	if (g_night < 0.03 || v.z > 2.0) POSITION = vec4(0.0, 0.0, -2.0, 1.0);
	else if (part < 0.5) { float s = max(h * 0.10 + 0.25, d * 0.0052); k = mix(1.0, 0.75, smoothstep(60.0, 400.0, d)) * smoothstep(0.6, 3.0, d); vec3 p = v - normalize(v) * 0.35 + vec3(q * s, 0.0); POSITION = PROJECTION_MATRIX * vec4(p, 1.0); }
	else {
		k = smoothstep(95.0, 45.0, d) * smoothstep(1.5, 7.0, d); if (k < 0.004) POSITION = vec4(0.0, 0.0, -2.0, 1.0);
		else { vec3 to = CAMERA_POSITION_WORLD - c; vec3 r = normalize(vec3(to.z, 0.0, -to.x) + vec3(1e-4, 0.0, 0.0)); float hw = mix(0.10, h * 0.62, UV.y); cone = vec2(q.x * hw, hw); vec3 p = c + r * cone.x - vec3(0.0, UV.y * h * 0.97, 0.0); POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(p, 1.0)); }
	}
}
void fragment() {
	float a; vec2 q = UV * 2.0 - 1.0;
	if (part < 0.5) { float r = min(length(q), 1.0); a = pow(1.0 - r, 3.0) * 0.55 + exp(-r * r * 38.0) * 1.1; }
	else { float x = 1.0 - min(abs(cone.x) / max(cone.y, 0.001), 1.0); a = x * x * (3.0 - 2.0 * x) * pow(1.0 - UV.y, 1.35) * smoothstep(0.0, 0.05, UV.y) * (0.075 + 0.10 * g_wet); }
	ALBEDO = tint * a * k * g_night;
}
