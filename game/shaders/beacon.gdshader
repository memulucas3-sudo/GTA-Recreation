shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Column of light around a place to go: strong at the ground, gone at the top.
instance uniform vec4 tint : source_color = vec4(0.95, 0.72, 0.28, 1.0);
void fragment() {
	float h = 1.0 - UV.y; float a = pow(1.0 - h, 2.6); float bar = smoothstep(0.03, 0.0, abs(fract(h * 3.0 - TIME * 0.45) - 0.5) - 0.02) * 0.18;
	float edge = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))); ALBEDO = tint.rgb; ALPHA = clamp((a * 0.62 + bar * (1.0 - h)) * (0.45 + 0.55 * edge), 0.0, 1.0) * tint.a * (0.85 + 0.15 * sin(TIME * 3.0)) * 0.8;
}
