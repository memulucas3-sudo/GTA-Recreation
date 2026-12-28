shader_type spatial;
render_mode skip_vertex_transform, cull_disabled, shadows_disabled;
// Rubble: thrown on a ballistic path, one small bounce, then it lies on the ground until its life is over.
uniform float now = 0.0; varying flat vec3 col; varying flat float metal;
const float G = 13.5;
vec3 spin_(vec3 v, vec3 a, float r) { return v * cos(r) + cross(a, v) * sin(r) + a * dot(a, v) * (1.0 - cos(r)); }
void vertex() {
	vec3 v = MODEL_MATRIX[0].xyz; vec3 b = MODEL_MATRIX[1].xyz; vec3 s = MODEL_MATRIX[2].xyz; vec3 p = MODEL_MATRIX[3].xyz; float t = now - b.x; float a = t / max(b.y, 0.001); col = COLOR.rgb; metal = COLOR.a;
	if (a < 0.0 || a >= 1.0) { VERTEX = vec3(0.0); }
	else {
		float gy = b.z; float tl = (v.y + sqrt(max(v.y * v.y + 2.0 * G * max(p.y - gy, 0.0), 0.0))) / G; float vy2 = min((G * tl - v.y) * 0.28, 3.0); float t2 = 2.0 * vy2 / G; float turn;
		if (t < tl) { p += v * t; p.y -= 0.5 * G * t * t; turn = t; } else { p.xz += v.xz * tl; float u = min(t - tl, t2); p.xz += v.xz * 0.4 * u; p.y = gy + vy2 * u - 0.5 * G * u * u; turn = tl + u * 0.6; }
		vec3 ax = normalize(vec3(sin(s.z * 7.1), cos(s.z * 3.7), sin(s.z * 5.3 + 1.0)) + 0.001); vec3 sh = vec3(1.0, 0.35 + 0.6 * fract(s.z * 1.7), 0.5 + 0.7 * fract(s.z * 2.9)) * s.x * min((1.0 - a) * 8.0, 1.0); vec3 q = spin_(VERTEX * sh, ax, s.z * 6.0 + s.y * turn); p.y += s.x * 0.18;
		VERTEX = (VIEW_MATRIX * vec4(p + q, 1.0)).xyz; NORMAL = normalize((VIEW_MATRIX * vec4(spin_(NORMAL, ax, s.z * 6.0 + s.y * turn), 0.0)).xyz);
	}
}
void fragment() { ALBEDO = col; ROUGHNESS = mix(0.9, 0.4, metal); METALLIC = metal * 0.6; SPECULAR = 0.35; RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); }
