shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, fog_disabled, ambient_light_disabled;
// The part of the sky a car hides from the road under and beside it. INSTANCE_CUSTOM: half width and half length of the car, size of the quad, all in metres. COLOR.a: how much of it.
// Outside its outline the car stands like a wall of 1 m, half the sky away at its foot and hardly any of it a good metre further; below it only a slit of 22 cm lets light in.
// Only what comes from all round is dimmed (sky and street lamps): where the sun reaches the road the patch is as faint as in life, in the shade it is what holds the car to the ground.
#include "res://shaders/world.gdshaderinc"
varying flat vec4 k; varying flat float al; varying flat float amb; varying flat float sunny;
void vertex() {
	k = INSTANCE_CUSTOM; al = COLOR.a; vec2 c = MODEL_MATRIX[3].xz; amb = dot(hemi(vec3(0.0, 1.0, 0.0)) + street_light(c).rgb * 0.8, vec3(0.30, 0.59, 0.11)); sunny = cloud_light(c);
	vec3 v = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; vec4 p = PROJECTION_MATRIX * vec4(v, 1.0); vec4 q = PROJECTION_MATRIX * vec4(v * (1.0 - 0.06 / max(length(v), 0.2)), 1.0);
	POSITION = vec4(p.xy, q.z / q.w * p.w, p.w);
}
void fragment() {
	const float R = 0.40; vec2 q = abs(UV - 0.5) * k.zw - k.xy + R; float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - R;
	float o = d > 0.0 ? 0.5 - 0.5 * d / sqrt(d * d + 0.95) : 0.5 - 0.5 * d / sqrt(d * d + 0.05);
	ALBEDO = vec3(0.0); ROUGHNESS = 1.0; SPECULAR = 0.0; ALPHA = o * al * (1.0 - smoothstep(0.55, 1.25, d));
}
void light() { float s = ATTENUATION; CALM(s) ALPHA *= amb / (amb + dot(LIGHT_COLOR, vec3(0.30, 0.59, 0.11)) * s * sunny * max(abs(dot(NORMAL, LIGHT)), 0.0) / PI + 1e-4); }
