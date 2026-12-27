shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Two soft pools of light in front of a car, laid on the road: COLOR = its height under the near end, the middle and the far end, and how it falls to the side.
// The surface lies barely above the road and comes 5 cm closer to the eye in depth only, so that it neither sinks into the road nor covers the shoes of people standing in it.
global uniform float g_night;
void vertex() {
	float t = UV.y * 2.0 - 1.0;
	VERTEX.y += 0.012 + COLOR.g + (COLOR.b - COLOR.r) * 0.5 * t + (COLOR.r + COLOR.b - 2.0 * COLOR.g) * 0.5 * t * t + COLOR.a * (UV.x - 0.5);
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; vec4 p = PROJECTION_MATRIX * vec4(v, 1.0); vec4 q = PROJECTION_MATRIX * vec4(v * (1.0 - 0.05 / max(length(v), 0.2)), 1.0);
	POSITION = vec4(p.xy, q.z / q.w * p.w, p.w);
}
// Dipped headlamps: nothing right at the bumper, brightest some three metres ahead, then two fans that run into one another
void fragment() {
	float d = UV.y * 11.0, x = (UV.x - 0.5) * 6.4, w = 0.34 + 0.17 * d, a = (x - 0.60) / w, b = (x + 0.60) / w;
	float k = (exp(-a * a) + exp(-b * b)) * 0.55 / (0.30 + w) * smoothstep(0.2, 3.4, d) * (1.0 - smoothstep(4.0, 11.0, d)) * (1.0 - smoothstep(0.66, 1.0, abs(UV.x * 2.0 - 1.0)));
	ALBEDO = vec3(1.0, 0.92, 0.78) * k * 0.17 * g_night; ALPHA = 1.0;
}
