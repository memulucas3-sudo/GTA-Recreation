shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled, ambient_light_disabled;
// Glow of the traffic lights: one quad per head, on whichever of its three lenses is lit. The transform's z axis looks at those the light is meant for; INSTANCE_CUSTOM.r = its place in the rhythm, as in kit.gdshader.
global uniform float g_clock; global uniform float g_night;
varying vec3 tint;
void vertex() {
	float e = INSTANCE_CUSTOM.r; float t = mod(g_clock + mod(e, 100.0) + step(100.0, e) * 20.0, 40.0); float st = t < 16.0 ? -1.0 : (t < 19.0 ? 0.0 : 1.0);          // green below, amber in the middle, red on top
	vec3 c = (MODELVIEW_MATRIX * vec4(0.0, 0.31 * st, 0.02, 1.0)).xyz; float d = max(length(c), 0.01); vec3 way = normalize((MODELVIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz); float look = dot(way, -c / d);
	float s = max(0.36, d * 0.0040); float k = smoothstep(0.03, 0.45, look) * smoothstep(1.5, 5.0, d) * mix(1.0, 0.55, smoothstep(70.0, 320.0, d)) * mix(0.16, 1.0, g_night);
	tint = (st < -0.5 ? vec3(0.09, 1.0, 0.42) : (st < 0.5 ? vec3(1.0, 0.52, 0.07) : vec3(1.0, 0.075, 0.03))) * 0.60 * k;
	vec4 p = PROJECTION_MATRIX * vec4(c + vec3((UV * 2.0 - 1.0) * s, 0.0), 1.0); vec4 n = PROJECTION_MATRIX * vec4(c * max(1.0 - 0.5 / d, 0.3), 1.0);
	POSITION = k < 0.004 || c.z > -0.5 || d > 340.0 ? vec4(0.0, 0.0, -2.0, 1.0) : vec4(p.xy, n.z / n.w * p.w, p.w);
}
void fragment() { float r = length(UV * 2.0 - 1.0); if (r > 1.0) discard; ALBEDO = tint * (pow(1.0 - r, 3.0) * 0.55 + exp(-r * r * 34.0) * 0.9); }
