shader_type canvas_item;
uniform sampler2D scr : hint_screen_texture, filter_nearest, repeat_disable;
uniform int mode = 0;
void fragment() {
	vec3 c = texture(scr, SCREEN_UV).rgb; float l = dot(c, vec3(0.299, 0.587, 0.114)); vec2 d = SCREEN_UV - 0.5; float v = 1.0 - dot(d, d) * 0.75;
	if (mode == 1) c = mix(c, vec3(l), 0.12) * vec3(1.10, 1.0, 0.86) + vec3(0.02, 0.008, 0.0);
	else if (mode == 2) c = mix(c, vec3(l), 0.25) * vec3(0.90, 1.0, 1.12);
	else if (mode == 3) c = vec3(smoothstep(0.02, 0.96, l));
	else if (mode == 4) c = mix(vec3(l), c, 0.62) * 0.84 + vec3(0.075, 0.065, 0.085);
	else if (mode == 5) c = mix(vec3(l) * vec3(0.55, 0.45, 0.95), c * vec3(1.22, 0.92, 1.05), smoothstep(0.05, 0.65, l));
	COLOR = vec4(clamp(c * v, 0.0, 1.0), 1.0);
}
