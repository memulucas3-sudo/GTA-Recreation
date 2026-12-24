shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform, fog_disabled;
// Particles that fly by themselves: the instance matrix holds start position, velocity, birth, life, sizes and spin.
uniform sampler2D tex : filter_linear_mipmap, repeat_disable; uniform float now = 0.0; uniform vec3 lit = vec3(0.9); uniform vec3 shd = vec3(0.4);
varying flat vec4 tint; varying flat vec4 k; varying vec2 uv;
void vertex() {
	vec3 v0 = MODEL_MATRIX[0].xyz; vec3 b = MODEL_MATRIX[1].xyz; vec3 s = MODEL_MATRIX[2].xyz; vec3 p = MODEL_MATRIX[3].xyz; float t = now - b.x; float a = t / max(b.y, 0.001); vec2 q = VERTEX.xy; uv = vec2(q.x + 0.5, 0.5 - q.y);
	float cell = INSTANCE_CUSTOM.x; float mode = floor(cell / 16.0); cell -= mode * 16.0; uv = (vec2(mod(cell, 4.0), floor(cell / 4.0)) + clamp(uv, 0.006, 0.994)) * 0.25; tint = COLOR; k = vec4(a, mode, INSTANCE_CUSTOM.y, 0.0);
	if (a < 0.0 || a >= 1.0) { VERTEX = vec3(0.0); }
	else {
		float dr = INSTANCE_CUSTOM.z; float g = INSTANCE_CUSTOM.w; vec3 vel;
		if (dr > 0.05) { float e = exp(-dr * t); p += v0 * (1.0 - e) / dr; p.y -= g * (t / dr - (1.0 - e) / (dr * dr)); vel = v0 * e - vec3(0.0, g * (1.0 - e) / dr, 0.0); } else { p += v0 * t; p.y -= 0.5 * g * t * t; vel = v0 - vec3(0.0, g * t, 0.0); }
		float sz = mix(s.x, s.y, 1.0 - (1.0 - a) * (1.0 - a)); vec3 c = CAMERA_POSITION_WORLD - p; float cd = max(length(c), 0.01); c /= cd; vec3 w;
		if (b.z > 50.0) { vec3 d = vel / max(length(vel), 0.01); vec3 r = normalize(cross(d, c)); float len = max(length(vel) * (b.z - 50.0) * 0.01, sz); w = p + d * q.x * len + r * q.y * sz; }
		else { float r = b.z + s.z * t; float cs = cos(r); float sn = sin(r); vec2 z = vec2(q.x * cs - q.y * sn, q.x * sn + q.y * cs) * sz; w = p + INV_VIEW_MATRIX[0].xyz * z.x + INV_VIEW_MATRIX[1].xyz * z.y; if (mode < 2.0) { w += c * min(sz * 0.32, cd * 0.4); k.w = clamp((cd - sz * 0.45) * 1.5, 0.0, 1.0); } else { k.w = 1.0; } }
		if (b.z > 50.0) { k.w = 1.0; }
		VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
	}
}
void fragment() {
	vec3 t = texture(tex, uv).rgb; float a = k.x; vec3 c; float al;
	if (k.y < 0.5) { float er = a * 0.8; al = clamp((t.r - er * (1.0 - t.b) * 0.9) / (1.0 - er * 0.45), 0.0, 1.0); al *= tint.a * min(a * 9.0, 1.0) * (1.0 - a * a) * k.w; c = tint.rgb * mix(shd, lit, t.g) * al; }
	else if (k.y < 1.5) {
		float er = a * 0.75; al = clamp((t.r - er * (1.0 - t.b) * 0.9) / (1.0 - er * 0.5), 0.0, 1.0) * min(a * 14.0, 1.0) * tint.a * k.w * (1.0 - a * a * a); float hot = clamp((t.g * 0.62 + t.b * 0.45) * 1.55 - a * 1.35 + 0.02, 0.0, 1.0) * smoothstep(0.0, 0.35, t.r);
		vec3 fire = mix(vec3(0.42, 0.03, 0.002), vec3(1.0, 0.27, 0.03), smoothstep(0.05, 0.42, hot)); fire = mix(fire, vec3(1.0, 0.68, 0.24), smoothstep(0.40, 0.78, hot)); fire = mix(fire, vec3(1.0, 0.92, 0.66), smoothstep(0.80, 1.0, hot)); float smoke = 1.0 - smoothstep(0.03, 0.34, hot); c = mix(fire * k.z * (0.35 + 1.4 * hot), tint.rgb * mix(shd, lit, t.g) * 0.5, smoke) * al; al *= mix(0.35, 0.95, smoke); }
	else if (k.y < 2.5) { float f = (1.0 - a) * tint.a; c = (tint.rgb * t.r + vec3(0.75) * t.g * t.r) * f * k.z; al = 0.0; }
	else { al = smoothstep(0.25, 0.5, t.r) * tint.a * (1.0 - smoothstep(0.7, 1.0, a)); c = tint.rgb * mix(shd, lit, t.g) * al * k.z; }
	ALBEDO = c; ALPHA = al;
}
