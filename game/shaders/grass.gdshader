shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;
// Grass that follows the camera: a wrapped field of clumps set onto the height map and thinned by the density map.
#include "res://shaders/world.gdshaderinc"
global uniform vec4 g_player;                                   // xyz position, w radius that flattens grass
uniform sampler2D ta : source_color, filter_linear_mipmap, repeat_disable; uniform sampler2D hf : filter_nearest, repeat_disable; uniform sampler2D dens : filter_linear, repeat_disable;
uniform sampler2D hf2 : filter_nearest, repeat_disable; uniform sampler2D dens2 : filter_linear, repeat_disable;      // the wider county: heights every 6 m, flat within every triangle
#include "res://shaders/sat.gdshaderinc"
uniform float span = 56.0; uniform vec4 cell_a = vec4(0.877, 0.502, 0.9985, 0.748); uniform vec4 cell_b = vec4(0.377, 0.752, 0.4985, 0.998);
varying vec3 tint; varying vec3 wp; varying float fade; varying float up;
float hgt2(vec2 p) {
	vec2 q = (p + CORNER) / 6.0; ivec2 i = clamp(ivec2(floor(q)), ivec2(0), ivec2(1023)); vec2 f = q - vec2(i); float a = texelFetch(hf2, i, 0).r, d = texelFetch(hf2, i + ivec2(1, 1), 0).r;
	if (f.x > f.y) { float b = texelFetch(hf2, i + ivec2(1, 0), 0).r; return a + (b - a) * f.x + (d - b) * f.y; }
	float c = texelFetch(hf2, i + ivec2(0, 1), 0).r; return a + (c - a) * f.y + (d - c) * f.x;
}
float hgt(vec2 p) { if (!home(p)) return hgt2(p); vec2 q = (p + 1536.0) / 3.0; ivec2 i = ivec2(floor(q)); vec2 f = q - vec2(i); i = clamp(i, ivec2(0), ivec2(1023)); float a = texelFetch(hf, i, 0).r, b = texelFetch(hf, i + ivec2(1, 0), 0).r, c = texelFetch(hf, i + ivec2(0, 1), 0).r, d = texelFetch(hf, i + ivec2(1, 1), 0).r; return mix(mix(a, b, f.x), mix(c, d, f.x), f.y); }
varying float sunny;
void vertex() {
	vec4 k = INSTANCE_CUSTOM; vec3 c = CAMERA_POSITION_WORLD; vec2 o = k.xy * span; vec2 p = o + span * floor((c.xz - o) / span + 0.5); float L = distance(p, c.xz); vec3 G = home(p) ? textureLod(dens, p / WORLD + 0.5, 0.0).rgb : textureLod(dens2, county_uv(p), 0.0).rgb;
	float reach = mix(span * 0.5, 7.0, sqrt(k.z)); float vis = smoothstep(reach, reach * 0.72, L) * 1.0; float r = h21(p * 0.37); float wild = 1.0 - step(0.5, G.g); vis *= mix(smoothstep(0.62, 0.72, G.r), smoothstep(0.02, 0.35, G.r - k.w * 0.55), wild);
	float s = vis * mix(mix(0.13, 0.24, r), mix(0.45, 0.95, r), wild); float y = hgt(p) + G.g * 0.15 - 0.03; float a = k.w * 6.2831853 + r * 3.0; mat2 M = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))); vec3 v = VERTEX; v.xz = M * v.xz; v *= vec3(s * mix(2.6, 1.0, wild), s, s * mix(2.6, 1.0, wild));
	vec3 w = vec3(p.x, y, p.y) + v; float t = VERTEX.y; float gust = 0.5 + 0.5 * sin(dot(p, g_wind.xy) * 0.22 - TIME * 1.7 + r); w.xz += g_wind.xy * t * t * s * (0.10 + 0.32 * gust) * g_wind.z; w.x += sin(TIME * 4.0 + p.x * 3.0 + p.y) * 0.02 * t * s;
	vec2 pd = w.xz - g_player.xz; float pl = length(pd); float push = smoothstep(g_player.w + 0.35, 0.1, pl) * step(abs(g_player.y - y), 1.5); w.xz += pd / max(pl, 0.05) * push * 0.35 * t; w.y -= push * t * s * 0.6;
	vec4 uvr = G.b > 0.45 + r * 0.5 ? cell_b : cell_a; UV = mix(uvr.xy, uvr.zw, UV); wp = w; fade = vis; up = t; vec3 ground = sat_map(p, 1.0); tint = mix(vec3(0.92), ground * 4.6, 0.72) * mix(0.68, 0.98, r); VERTEX = w; NORMAL = normalize(vec3(0.0, 1.0, 0.0) + vec3(v.x, 0.0, v.z) * 0.6);
	sunny = cloud_light(wp.xz);
}
void fragment() {
	vec4 A = texture(ta, UV, -0.5); if (fade < 0.02) discard; ALPHA = A.a; ALPHA_SCISSOR_THRESHOLD = 0.4; vec3 alb = A.rgb * tint * mix(0.45, 1.05, up); vec4 L = street_light(wp.xz); ALBEDO = alb * mix(1.0, 0.8, g_wet); ROUGHNESS = 0.8; NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL); BACKLIGHT = alb * 0.5; AO = mix(0.5, 1.0, up) * mix(0.55, 1.0, L.a); AO_LIGHT_AFFECT = 0.4; EMISSION = alb * L.rgb * g_night * 0.9; DYN(alb) SHEEN(L.a)
}
#define MATT
#define LEAFY
#include "res://shaders/sunlight.gdshaderinc"
