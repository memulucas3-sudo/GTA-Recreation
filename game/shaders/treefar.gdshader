shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;
// Distant trees: upright photographs that turn to the camera. Custom = species, yaw, size, hue. They vanish where real trees are drawn.
#include "res://shaders/world.gdshaderinc"
uniform sampler2D ta : source_color, filter_linear_mipmap, repeat_disable; uniform sampler2D tb : filter_linear_mipmap, repeat_disable;
uniform float near = 80.0; uniform float far = 900.0; uniform float height[10];
varying vec3 wp; varying vec3 R; varying vec3 F; varying float hue; varying float hy;
varying float sunny;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec4 k = INSTANCE_CUSTOM; vec3 c = CAMERA_POSITION_WORLD; vec2 d = c.xz - o.xz; float L = length(d); int sp = int(k.x + 0.5); float S = height[sp] * k.z;
	F = vec3(d.x, 0.0, d.y) / max(L, 0.01); R = vec3(F.z, 0.0, -F.x); float on = step(near, L) * step(L, far); wp = o + (R * VERTEX.x * S + vec3(0.0, VERTEX.y * S, 0.0)) * on; hy = VERTEX.y * S;
	float a = mod(atan(F.x, F.z) - k.y, 6.2831853); float v = mod(floor(a / 6.2831853 * 6.0 + 0.5), 6.0); float i = float(sp) * 6.0 + v; vec2 t = vec2(mod(i, 8.0), floor(i / 8.0)); UV = (t + vec2(0.004) + UV * 0.992) / 8.0; hue = k.w; VERTEX = (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
	sunny = cloud_light(o.xz);
}
void fragment() {
	vec4 A = texture(ta, UV, -0.5); vec2 dx = dFdx(UV) * 2048.0, dy = dFdy(UV) * 2048.0; float mip = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)))); ALPHA = A.a * (1.0 + mip * 0.12); ALPHA_SCISSOR_THRESHOLD = 0.42;
	vec4 B = texture(tb, UV); vec2 n = B.xy * 2.0 - 1.0; vec3 N = normalize(R * n.x + vec3(0.0, n.y, 0.0) + F * sqrt(max(0.05, 1.0 - dot(n, n)))); NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.0)).xyz); if (!FRONT_FACING) NORMAL = NORMAL;
	vec3 alb = A.rgb * mix(0.84, 1.14, hue); alb = mix(vec3(dot(alb, vec3(0.30, 0.59, 0.11))), alb, 0.88) * vec3(0.82, 0.80, 0.71); vec4 L = street_light(wp.xz); ALBEDO = alb; ROUGHNESS = 1.0; BACKLIGHT = alb * vec3(0.5, 0.55, 0.28); AO = mix(0.35, 1.0, B.b) * mix(0.6, 1.0, L.a); AO_LIGHT_AFFECT = 0.45; EMISSION = alb * L.rgb * g_night * exp(-max(hy - 4.2, 0.0) * 0.36) * 0.55; RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); DYN(alb)
}
#define MATT
#define LEAFY
#include "res://shaders/sunlight.gdshaderinc"
