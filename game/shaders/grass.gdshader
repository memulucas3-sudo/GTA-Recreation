shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
// Grass that follows the camera: a wrapped field of clumps set onto the height map and thinned by the density map.
#include "res://shaders/world.gdshaderinc"
global uniform vec4 g_player;                                   // xyz position, w radius that flattens grass
uniform sampler2D ta : source_color, filter_linear_mipmap, repeat_disable; uniform sampler2D hf : filter_nearest, repeat_disable; uniform sampler2D dens : filter_linear, repeat_disable;
uniform sampler2D hf2 : filter_nearest, repeat_disable; uniform sampler2D dens2 : filter_linear, repeat_disable;      // the wider county: heights every 6 m, flat within every triangle
#include "res://shaders/sat.gdshaderinc"
const vec3 LAWN = vec3(0.0752, 0.1015, 0.0377);          // mown lawn as ground.gdshader paints it (the map from above only knows the street round a narrow strip)
uniform float span = 56.0;      // the sheet: 2 columns, 4 rows of real grass seen from the side (meadow, lawn, dry, weeds); it stores how light a blade is, 0.30 = as light as the land it grows on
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
	float reach = mix(span * 0.5, 7.0, sqrt(k.z)); float vis = smoothstep(reach, reach * 0.72, L) * 1.0; float r = h21(p * 0.37); float wild = 1.0 - step(0.5, G.g); vis *= mix(smoothstep(0.62, 0.72, G.r), smoothstep(0.08, 0.38, G.r - k.w * 0.50), wild);
	float s = vis * mix(mix(0.20, 0.30, r), mix(0.46, 0.86, r), wild); float y = hgt(p) + (1.0 - wild) * 0.15 - 0.03; s *= 1.0 - 1.4 * G.g * wild; float a = k.w * 6.2831853 + r * 3.0; mat2 M = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))); vec3 v = VERTEX; v.xz = M * v.xz; v *= vec3(s * mix(1.35, 1.0, wild), s * mix(0.85, 1.0, wild), s * mix(1.35, 1.0, wild));
	vec3 w = vec3(p.x, y, p.y) + v; float t = VERTEX.y; float gust = 0.5 + 0.5 * sin(dot(p, g_wind.xy) * 0.22 - TIME * 1.7 + r); w.xz += g_wind.xy * t * t * s * (0.10 + 0.32 * gust) * g_wind.z; w.x += sin(TIME * 4.0 + p.x * 3.0 + p.y) * 0.014 * t * s;
	vec2 pd = w.xz - g_player.xz; float pl = length(pd); float push = smoothstep(g_player.w + 0.35, 0.1, pl) * step(abs(g_player.y - y), 1.5); w.xz += pd / max(pl, 0.05) * push * 0.35 * t; w.y -= push * t * s * 0.6;
	float q = fract(k.w * 7.31 + r); float dry = step(0.30 + r * 0.55, G.b) * wild; float kind = wild < 0.5 ? 1.0 : dry > 0.5 ? 2.0 : q > 0.86 ? 3.0 : 0.0; UV = vec2((UV.x + step(0.5, fract(q * 5.0))) * 0.5, (mix(0.035, 0.985, UV.y) + kind) * 0.25); wp = w; fade = vis; up = t; float mac = textureLod(g_noise, p * 0.013, 1.0).r * 0.6 + textureLod(g_noise, p * 0.0031, 0.0).g * 0.4; vec3 land = wild < 0.5 ? LAWN * mix(0.80, 1.16, mac) : max(sat_map(p, 1.0), LITTER); vec3 tip = mix(land * 1.10, mix(land * 1.08, vec3(0.270, 0.224, 0.122), 0.42), dry) * mix(0.86, 1.18, fract(r * 9.0));
	tint = mix(land * 0.94, tip, smoothstep(0.0, 0.8, t) * (1.0 - 0.45 * smoothstep(reach * 0.35, reach, L))) * (1.0 / 0.30);      // the foot has the colour of the ground it stands on, and far away a tuft melts into the land
	VERTEX = w; NORMAL = normalize(vec3(0.0, 1.0, 0.0) + vec3(v.x, 0.0, v.z) * 0.6);
	sunny = cloud_light(wp.xz);
}
void fragment() {
	vec2 dx = dFdx(UV) * 1024.0, dy = dFdy(UV) * 1024.0; vec4 A = textureLod(ta, UV, clamp(0.25 * log2(max(dot(dx, dx) * dot(dy, dy), 1e-6)) - 0.35, 0.0, 4.0)); if (fade < 0.02) discard; ALPHA = A.a; ALPHA_SCISSOR_THRESHOLD = 0.4; vec3 alb = min(A.rgb * tint, vec3(0.62)) ; vec4 L = street_light(wp.xz); ALBEDO = alb * mix(1.0, 0.8, g_wet); ROUGHNESS = 0.8; NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL); BACKLIGHT = alb * 0.5; AO = mix(0.90, 1.0, up) * mix(0.55, 1.0, L.a); AO_LIGHT_AFFECT = 0.4; EMISSION = alb * L.rgb * g_night * 0.9; DYN(alb) SHEEN(L.a)
}
#define MATT
#define LEAFY
#include "res://shaders/sunlight.gdshaderinc"
