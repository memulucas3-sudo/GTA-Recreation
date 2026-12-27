shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx, depth_draw_always, ambient_light_disabled;
#include "res://shaders/world.gdshaderinc"
global uniform vec4 g_sky; global uniform vec4 g_zen;
uniform sampler2D hmap2 : filter_linear, repeat_disable; uniform sampler2D hmap : filter_linear, repeat_disable;     // r = land height near the shore, packed 0..1 over -6..+2 m
uniform vec3 deep : source_color = vec3(0.012, 0.045, 0.06); uniform vec3 shallow : source_color = vec3(0.05, 0.2, 0.2);
varying vec3 wp;
varying float sunny;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float d = length(wp.xz - (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xz); float k = smoothstep(260.0, 40.0, d); VERTEX.y += k * (sin(wp.x * 0.11 + TIME * 0.9) * 0.10 + sin(wp.z * 0.16 - TIME * 1.15 + wp.x * 0.05) * 0.09); sunny = cloud_light(wp.xz); }
void fragment() {
	vec2 p = wp.xz; float t = TIME; float dist = length(VERTEX); vec2 n = (texture(g_noise, p * 0.021 + vec2(t * 0.007, t * 0.004)).rg - 0.5) * 1.1 + (texture(g_noise, p * 0.073 - vec2(t * 0.013, -t * 0.009)).gb - 0.5) * 0.8; vec2 n2 = texture(g_noise, p * 0.31 + vec2(-t * 0.031, t * 0.027)).rb - 0.5; n = mix(n + n2 * 0.7, n * 0.35, smoothstep(30.0, 420.0, dist));
	vec3 V = normalize((INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz - wp); vec3 N = normalize(vec3(n.x * 0.34, 1.0, n.y * 0.34)); NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.0)).xyz); float h = -6.0; vec2 q2 = county_uv(p); if (home(p)) h = textureLod(hmap, p / WORLD + 0.5, 0.0).r * 8.0 - 6.0; else if (min(q2.x, q2.y) > 0.0 && max(q2.x, q2.y) < 1.0) h = textureLod(hmap2, q2, 0.0).r * 8.0 - 6.0;
	float dep = clamp(-h / 6.0, 0.0, 1.0); vec3 c = mix(shallow, deep, pow(dep, 0.55)); float wave = sin(h * 5.2 + t * 0.85 + texture(g_noise, p * 0.012).r * 7.0) * 0.5 + 0.5; float foam = smoothstep(-0.75, -0.05, h) * smoothstep(0.42, 0.85, wave * 0.55 + texture(g_noise, p * 0.23 + n * 0.06).g * 0.62); foam = max(foam, smoothstep(-0.16, 0.02, h) * smoothstep(0.25, 0.70, texture(g_noise, p * 0.41 - vec2(0.0, t * 0.02)).b + 0.18 * wave) * 0.8);
	vec4 L = street_light(p); ALBEDO = mix(c, vec3(0.62, 0.66, 0.66), foam); ROUGHNESS = mix(0.07 + 0.10 * smoothstep(60.0, 600.0, dist), 0.8, foam); SPECULAR = 0.65; METALLIC = 0.0; // the sky mirrored by hand: waves that tip away from you bounce the light up again instead of showing a black underside
	vec3 R = reflect(-V, N); R = normalize(vec3(R.x, abs(R.y) + 0.015, R.z)); float fr = 0.02 + 0.80 * pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.2); vec3 sky = mix(g_sky.rgb, g_zen.rgb, smoothstep(0.0, 0.62, R.y)) * 0.70; vec3 amb = mix(g_sky.rgb, g_zen.rgb, 0.45) * 0.62;
	EMISSION = sky * fr * (1.0 - foam) + ALBEDO * amb + L.rgb * g_night * (0.10 + foam * 0.4); DYN(vec3(0.10 + foam * 0.6))
}
#define F0 0.068
#include "res://shaders/sunlight.gdshaderinc"
