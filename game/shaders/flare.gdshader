shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled, ambient_light_disabled;
// Lamps of cars as an eye sees them at night: a hot point, a soft halo, and a flash when a headlamp shines straight at one. One instance per car, all cars in one draw call.
// The transform is the car's. COLOR = left headlamp x, y, z and how bright; INSTANCE_CUSTOM = left rear lamp x, y, z and how bright (1 lights, 3 braking). UV2.x: 0, 1 front left/right, 2, 3 rear left/right.
// The halo never gets smaller than a point, so that far streets glitter. In depth only it comes a good metre closer to the eye: the car's own body does not cut it.
global uniform float g_night;
varying vec3 tint; varying flat float beam;
void vertex() {
	float i = floor(UV2.x + 0.5); bool front = i < 1.5; float side = mod(i, 2.0) < 0.5 ? 1.0 : -1.0; vec4 l = front ? COLOR : INSTANCE_CUSTOM; if (l.x < 0.1) { l.x = 0.0; if (side < 0.0) l.w = 0.0; }          // a motorbike has one of each
	vec3 c = (MODELVIEW_MATRIX * vec4(l.x * side, l.y, l.z, 1.0)).xyz; float d = max(length(c), 0.01); vec3 way = normalize((MODELVIEW_MATRIX * vec4(front ? side * 0.05 : 0.0, front ? -0.03 : 0.0, front ? 1.0 : -1.0, 0.0)).xyz);
	float look = dot(way, -c / d); beam = front ? pow(max(look, 0.0), 10.0) : 0.0; float seen = smoothstep(0.02, 0.45, look);
	float s = front ? max(0.34 + 0.50 * beam, d * (0.0048 + 0.0050 * beam)) : max(0.26 + 0.05 * l.w, d * (0.0034 + 0.0007 * l.w));
	float k = l.w * seen * smoothstep(0.7, 3.0, d) * mix(1.0, 0.7, smoothstep(80.0, 260.0, d)) * mix(0.22, 1.0, g_night);
	tint = (front ? vec3(1.0, 0.95, 0.84) * (0.42 + 1.10 * beam) : vec3(1.0, 0.022, 0.008) * 0.62) * k;
	vec4 p = PROJECTION_MATRIX * vec4(c + vec3((UV * 2.0 - 1.0) * s, 0.0), 1.0); vec4 n = PROJECTION_MATRIX * vec4(c * max(1.0 - 1.3 / d, 0.3), 1.0);
	POSITION = k < 0.004 || c.z > -0.4 ? vec4(0.0, 0.0, -2.0, 1.0) : vec4(p.xy, n.z / n.w * p.w, p.w);
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float r = length(q); if (r > 1.0) discard;
	float a = pow(1.0 - r, 3.0) * 0.50 + exp(-r * r * 60.0) * 1.30; float x = 1.0 - min(abs(q.x), 1.0), y = 1.0 - min(abs(q.y), 1.0);
	a += beam * (exp(-abs(q.y) * 46.0) * x * x + exp(-abs(q.x) * 46.0) * y * y * 0.6) * 0.45;          // four faint rays
	ALBEDO = tint * a;
}
