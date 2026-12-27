shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx, ambient_light_disabled;
// Lamplit interiors, baked by tools/world/indoors.py: COLOR = lamp light (square root of a quarter) + how much daylight finds its way in.
// UV2.x = layer + 16 metal + 32 glowing + 64 picture from the goods sheet, UV2.y = packed albedo + roughness / 16. Exact numbers, so this surface is stored uncompressed.
#include "res://shaders/world.gdshaderinc"
global uniform vec4 g_sky; global uniform vec4 g_zen;
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
uniform sampler2D goods : source_color, filter_linear_mipmap_anisotropic, repeat_disable;      // wares, books, signs and screens of the walk-in shops
uniform float power = 2.3; uniform float lamps = 1.0;             // lamps: 0 = switched off, their panels are just grey
varying vec3 wp; varying vec3 lit; varying float sky; varying flat vec3 al0; varying flat vec4 k; varying flat float gd;
varying float sunny;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float c = floor(UV2.x + 0.5); gd = step(63.5, c); c -= gd * 64.0; k.w = step(31.5, c); c -= k.w * 32.0; k.z = step(15.5, c); k.x = c - k.z * 16.0; float q = floor(UV2.y); k.y = clamp((UV2.y - q) * 16.0 / 15.0, 0.06, 1.0);
	float b = floor(q / 2048.0); q -= b * 2048.0; float g = floor(q / 32.0); vec3 a = vec3((q - g * 32.0) / 31.0, g / 63.0, b / 31.0); al0 = a * a; lit = COLOR.rgb * COLOR.rgb * 4.0 * power; sky = COLOR.a;
	sunny = cloud_light(wp.xz);
}
void fragment() {
	vec4 A = texture(ta, vec3(UV, k.x)); vec4 B = texture(tb, vec3(UV, k.x)); vec3 N = normalize(NORMAL); vec2 nxy = B.xy * 2.0 - 1.0; mat3 F = frame(N, VERTEX, UV); vec3 M = normalize(F * vec3(nxy.x, -nxy.y, sqrt(max(0.05, 1.0 - dot(nxy, nxy)))));
	vec3 own = al0; if (gd > 0.5) { own *= texture(goods, UV).rgb; A.rgb = vec3(0.5); }
	vec3 alb = own * min(A.rgb * 2.0, vec3(1.9)); vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; vec3 V = normalize(-VERTEX); float relief = clamp(1.0 + dot(M - N, up + V * 0.5) * 1.3, 0.4, 1.7) * mix(1.0, B.w, 0.8); float r = clamp(k.y * B.z * 2.0, 0.05, 1.0);
	vec3 day = mix(g_sky.rgb, g_zen.rgb, 0.45) * sky * 0.62; float fr = 0.04 + 0.5 * pow(1.0 - clamp(dot(M, V), 0.0, 1.0), 4.0); float gl = (1.0 - r) * (1.0 - r);
	ALBEDO = alb * (1.0 - k.z * 0.4); ROUGHNESS = r; METALLIC = 0.0; SPECULAR = 0.4; NORMAL = M; vec3 all_ = lit * relief + day * B.w;
	EMISSION = k.w > 0.5 ? (k.z > 0.5 ? mix(g_sky.rgb, g_zen.rgb, 0.35) * al0 * 1.5 : own * (mix(2.6, 1.7, gd) * lamps + (1.0 - lamps) * (lit * 0.8 + day))) : ALBEDO * all_ + all_ * (fr * gl * 0.55 + k.z * alb * (0.25 + 0.5 * pow(clamp(dot(M, normalize(up + V)), 0.0, 1.0), 12.0))) + alb * dyn_sparks(wp, (INV_VIEW_MATRIX * vec4(M, 0.0)).xyz);
	if (k.z > 0.5 && k.w < 0.5) {                                        // metal mirrors the room: dark floor, middling walls, bright ceiling with its lamps
		vec3 R = (INV_VIEW_MATRIX * vec4(reflect(-V, M), 0.0)).xyz; float sh = 1.0 - r; float e = mix(0.20, 0.60, smoothstep(-0.45, 0.05, R.y)) - 0.30 * sh * smoothstep(0.16, 0.0, abs(R.y - 0.04)) + 0.55 * smoothstep(0.20, 0.70, R.y);
		e += sh * (0.22 * sin(R.x * 6.0 + wp.x) * sin(R.z * 5.0 + wp.z) + 2.2 * smoothstep(0.80, 0.96, R.y * 0.82 + 0.57 * sin(atan(R.x, R.z) * 2.0 + 0.6) * sqrt(max(1.0 - R.y * R.y, 0.0))));
		ALBEDO = al0 * 0.12; EMISSION = min(A.rgb * 2.0, vec3(1.6)) * (al0 * (1.0 - fr) + fr) * (lit * 1.15 + day) * max(mix(0.62, e, sh), 0.03) * mix(1.0, B.w, 0.6) + al0 * 0.6 * dyn_sparks(wp, (INV_VIEW_MATRIX * vec4(M, 0.0)).xyz);
	}
	ALBEDO *= 1.0 - 0.45 * smoothstep(0.28, 0.80, dot(alb, vec3(0.21, 0.72, 0.07)));      // sun through the window on white shelves must not burn out
}
#define F0 0.026
#include "res://shaders/sunlight.gdshaderinc"
