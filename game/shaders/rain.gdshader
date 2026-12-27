shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform, fog_disabled;
// A box of streaks that travels with the camera and wraps round, so rain never runs out.
uniform float now = 0.0; uniform float amount = 1.0; uniform vec3 lit = vec3(0.7); uniform vec3 wind = vec3(1.2, 0.0, 0.5); varying float al;
void vertex() {
	vec3 s = MODEL_MATRIX[3].xyz; float fall = 13.0 + 5.0 * fract(s.x * 7.3); vec3 p = s * vec3(18.0, 14.0, 18.0) + vec3(wind.x, -fall, wind.z) * now; vec3 c = CAMERA_POSITION_WORLD; vec3 box = vec3(18.0, 14.0, 18.0); p = c + mod(p - c + box * 0.5, box) - box * 0.5;
	vec3 d = normalize(vec3(wind.x, -fall, wind.z)); vec3 r = normalize(cross(d, c - p)); float dd = length(c - p); vec3 w = p + d * VERTEX.y * 0.54 + r * VERTEX.x * (0.0030 + dd * 0.0015); al = step(fract(s.y * 13.7 + 0.31), amount) * smoothstep(0.6, 1.8, dd) * (1.0 - smoothstep(6.0, 9.0, dd)); VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz; if (al <= 0.0) VERTEX = vec3(0.0);
}
void fragment() { ALBEDO = lit; ALPHA = al * 0.40 * (1.0 - abs(UV.x * 2.0 - 1.0)) * (1.0 - pow(abs(UV.y * 2.0 - 1.0), 2.0)); }
