shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;
// Baked leaf cards. UV2 = (flutter, season), COLOR = tint * 0.8, occlusion.
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/plant.gdshaderinc"
uniform sampler2D ta : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D tb : filter_linear_mipmap, repeat_disable;
global uniform vec4 g_player;
varying vec3 wp; varying vec3 tint; varying float ao; varying float hy;
varying float sunny;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float h = h21(o.xz * 1.37 + 3.1); vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 d = plant_wind(VERTEX, w, o, UV2.x, h, TIME); hy = w.y - o.y;
	VERTEX += (inverse(mat3(MODEL_MATRIX)) * d); wp = w + d; float s = h21(o.zx * 0.73); tint = COLOR.rgb * 1.25 * mix(0.84, 1.14, h); tint *= mix(vec3(1.0), vec3(1.5, 1.02, 0.55), UV2.y * smoothstep(0.62, 1.0, s)); ao = COLOR.a;
	sunny = cloud_light(wp.xz);
}
// The level is taken half way between the long and the short side of the pixel, so a card seen aslant stays crisp; the smaller pictures keep the cover of the large one.
void fragment() {
	vec2 dx = dFdx(UV) * 2048.0, dy = dFdy(UV) * 2048.0; vec4 A = textureLod(ta, UV, max(0.25 * log2(max(dot(dx, dx) * dot(dy, dy), 1e-6)) - 0.35, 0.0)); ALPHA = A.a; ALPHA_SCISSOR_THRESHOLD = 0.5;
	float nd = length(VERTEX);
	ALPHA *= smoothstep(0.06, 0.34, abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), VERTEX / nd)));      // a card seen from its edge would be a feathery line
	if (nd < 6.0) {                                            // twigs right before the lens, or between it and the player, give way
		vec3 cam = (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; vec3 to = g_player.xyz + vec3(0.0, 1.15, 0.0) - cam; float t = clamp(dot(wp - cam, to) / max(dot(to, to), 0.01), 0.0, 1.0); float q = length(wp - cam - to * t);
		float keep = smoothstep(0.7, 1.9, nd) * mix(1.0, smoothstep(0.35, 1.25, q), step(t, 0.93) * step(dot(to, to), 36.0)); ALPHA *= step(h21(floor(FRAGCOORD.xy) * 0.731), keep);
	}
	vec4 B = texture(tb, UV); vec3 N = normalize(FRONT_FACING ? NORMAL : -NORMAL); vec2 nxy = (B.xy * 2.0 - 1.0) * 0.55; mat3 F = frame(N, VERTEX, UV); vec3 n = normalize(F * vec3(nxy.x, -nxy.y, sqrt(max(0.05, 1.0 - dot(nxy, nxy)))));
	vec3 alb = A.rgb * tint; alb = mix(vec3(dot(alb, vec3(0.30, 0.59, 0.11))), alb, 0.88) * vec3(0.76, 0.74, 0.66); vec4 L = street_light(wp.xz); vec3 nw_ = (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz; float wet = g_wet; NORMAL = n; ALBEDO = alb * mix(1.0, 0.86, wet); ROUGHNESS = mix(0.66, 0.46, wet); SPECULAR = mix(0.13, 0.17, wet); BACKLIGHT = alb * vec3(1.05, 1.0, 0.42) * B.b * 0.75;
	AO = ao * mix(0.55, 1.0, L.a); AO_LIGHT_AFFECT = 0.45; EMISSION = alb * L.rgb * vec3(0.92, 0.88, 1.0) * g_night * exp(-max(hy - 4.2, 0.0) * 0.36) * (0.42 + 0.26 * clamp(-nw_.y, 0.0, 1.0)) * ao; DYN(alb) SHEEN(L.a)
}
#define LEAFY
#define F0 mix(0.0027, 0.0144, g_wet)
#define EDGE 0.10
#include "res://shaders/sunlight.gdshaderinc"
