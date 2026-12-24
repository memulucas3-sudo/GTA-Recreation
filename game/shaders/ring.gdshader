shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Soft pulsing ring on the ground under pickups and marked places.
instance uniform vec4 tint : source_color = vec4(0.95, 0.78, 0.35, 1.0); instance uniform float teeth = 0.0;
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float r = length(q); float a = atan(q.y, q.x); float p = 0.75 + 0.25 * sin(TIME * 3.0); float ring = exp(-pow((r - 0.80) / 0.045, 2.0)); float seg = teeth > 0.5 ? smoothstep(-0.1, 0.1, sin(a * teeth + TIME * 1.6) + 0.35) : 1.0; float in_ = (1.0 - smoothstep(0.0, 0.8, r)) * 0.16 + smoothstep(0.45, 0.8, r) * (1.0 - smoothstep(0.8, 0.84, r)) * 0.12;
	ALBEDO = tint.rgb; ALPHA = (ring * seg * 0.9 + in_) * p * tint.a * (1.0 - smoothstep(0.92, 1.0, r)) * 0.75;
}
