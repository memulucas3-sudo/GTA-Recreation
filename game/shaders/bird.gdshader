shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
// Gulls, pigeons and crows. INSTANCE_CUSTOM = wing beat phase, strength of the beat, kind (0 gull, 1 pigeon, 2 crow), 1 = wings folded.
// COLOR.r = part / 8: 0 body, 1 inner wing, 2 outer wing, 3 beak, 4 tail, 5 neck, 6 legs, 7 head
#include "res://shaders/world.gdshaderinc"
varying vec3 wp; varying flat float part; varying vec2 sp; varying flat float kind;
void vertex() {
	vec4 k = INSTANCE_CUSTOM; part = floor(COLOR.r * 8.0 + 0.5); sp = UV; kind = floor(k.z + 0.5);
	if (part > 0.5 && part < 2.5) {
		float s = sign(VERTEX.x); float x = abs(VERTEX.x); float a1 = sin(k.x) * 0.80 * k.y + mix(0.12, 0.05, k.y); float a2 = a1 + sin(k.x - 1.1) * 0.70 * k.y - mix(0.22, 0.05, k.y); float d1 = min(x, 0.28) - 0.04, d2 = max(x - 0.28, 0.0);
		vec3 open = vec3(0.04 + cos(a1) * d1 + cos(a2) * d2, VERTEX.y + sin(a1) * d1 + sin(a2) * d2, VERTEX.z); float t = clamp((x - 0.04) / 0.58, 0.0, 1.0); vec3 shut = vec3(0.062 * (1.0 - 0.55 * t), 0.022 + VERTEX.z * 0.40, 0.085 - t * 0.36);
		float a = part < 1.5 ? a1 : a2; VERTEX = mix(open, shut, k.w); NORMAL = normalize(mix(vec3(-sin(a), cos(a), 0.0), vec3(0.9, 0.45, 0.0), k.w)); VERTEX.x *= s; NORMAL.x *= s;
	}
	if (part > 5.5 && part < 6.5) VERTEX = mix(vec3(VERTEX.x, -0.03, VERTEX.z - 0.06), VERTEX, k.w);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 a; bool wing = part > 0.5 && part < 2.5;
	if (kind < 0.5) { a = wing ? mix(vec3(0.36, 0.40, 0.45), vec3(0.025), step(0.80, sp.x)) : vec3(0.80, 0.80, 0.78); if (wing && sp.y > 0.86) a = vec3(0.75); if (part > 2.5 && part < 3.5) a = vec3(0.80, 0.42, 0.05); if (part > 5.5 && part < 6.5) a = vec3(0.62, 0.36, 0.30); }
	else if (kind < 1.5) { a = wing ? mix(vec3(0.30, 0.32, 0.36), vec3(0.06, 0.065, 0.08), max(step(0.86, sp.x), step(0.62, sp.y) * step(sp.y, 0.74))) : vec3(0.17, 0.19, 0.23); if (part > 4.5 && part < 5.5) a = mix(vec3(0.05, 0.16, 0.12), vec3(0.16, 0.06, 0.18), sp.y); if (part > 3.5 && part < 4.5) a = mix(vec3(0.22, 0.24, 0.28), vec3(0.04), step(0.75, sp.y)); if (part > 2.5 && part < 3.5) a = vec3(0.10); if (part > 5.5 && part < 6.5) a = vec3(0.45, 0.10, 0.08); if (part > 6.5) a = vec3(0.12, 0.14, 0.17); }
	else a = part > 2.5 && part < 3.5 ? vec3(0.03) : vec3(0.014, 0.015, 0.019);
	vec4 L = street_light(wp.xz); ALBEDO = a; ROUGHNESS = 0.8; NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL); EMISSION = a * L.rgb * g_night * 0.6; RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); DYN(a)
}
