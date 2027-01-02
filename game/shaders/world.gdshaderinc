// Shared by every world surface: baked street lighting, sky visibility, wetness.
global uniform sampler2D g_lamp : filter_linear_mipmap, repeat_disable;
global uniform sampler2D g_lamp2 : filter_linear_mipmap, repeat_disable;     // the same for the whole county, 3 m a point
global uniform sampler2D g_noise : filter_linear_mipmap, repeat_enable;
global uniform sampler2D g_grime : filter_linear_mipmap, repeat_enable;      // 4 m a side: r run-off streaks, g blotches, b flaking (rank 0..1), a fine grain
global uniform float g_night;
global uniform float g_wet;
global uniform float g_clock;
global uniform vec4 g_wind;
global uniform vec4 g_l0; global uniform vec4 g_l0c; global uniform vec4 g_l1; global uniform vec4 g_l1c;      // two passing lights: position + reach, colour
global uniform vec4 g_spot; global uniform vec4 g_spotd;                                                              // headlamps: middle + half spacing, direction + strength
global uniform vec4 g_in; global uniform vec4 g_inb; global uniform vec4 g_ind;                                       // lamplit room around the player: colour + ceiling height; middle x z + long axis / half length; cross axis / half width + floor height
global uniform vec4 g_au; global uniform vec4 g_ah; global uniform vec4 g_ad; global uniform vec4 g_ax;                  // light from all round: sky above + sun direction x, level + sun direction z, thrown up by the street, thrown back by the sunny side
global uniform vec4 g_cloud;                                                                                         // shade of the clouds: how far they have drifted x z, how much of the sky they cover, how deep their shade is
// 1 = full sun, less under a cloud. Looked up per corner: the clouds are hundreds of metres wide
float cloud_light(vec2 p) { if (IN_SHADOW_PASS) return 1.0; float n = textureLod(g_noise, (p + g_cloud.xy) * 0.00083, 0.0).r; return 1.0 - g_cloud.w * smoothstep(0.0, 0.16, n - 1.0 + g_cloud.z); }
#define CALM(s) { s -= dFdx(s) * (mod(floor(FRAGCOORD.x), 2.0) - 0.5); s -= dFdy(s) * (mod(floor(FRAGCOORD.y), 2.0) - 0.5); s = clamp(s, 0.0, 1.0); }
const float WORLD = 3072.0; const float COUNTY = 6144.0; const vec2 CORNER = vec2(1536.0, 4608.0);
bool home(vec2 p) { return max(abs(p.x), abs(p.y)) < 1536.0; }                 // Port Maren has its own, finer pictures
vec2 county_uv(vec2 p) { return (p + CORNER) / COUNTY; }
vec4 lamp_map(vec2 p, float lod) { if (home(p)) return textureLod(g_lamp, p / WORLD + 0.5, lod); return textureLod(g_lamp2, county_uv(p), max(lod - 1.0, 0.0)); }
const vec3 IRON = vec3(1.02, 0.82, 0.66);          // the colour the basin's sand and rock have from sun and iron
// how dry the land is: the basin round Cinder Wells (same shape as in tools/world/layout.py)
float desert(vec2 p) { return (1.0 - smoothstep(1050.0, 1560.0, length(p - vec2(3310.0, -2060.0)))) * smoothstep(2180.0, 2680.0, p.x); }
// What reaches a surface that lies in the shade, by the way it faces (n = normal in the world)
vec3 hemi(vec3 n) { return (n.y > 0.0 ? mix(g_ah.rgb, g_au.rgb, n.y) : mix(g_ah.rgb, g_ad.rgb, -n.y)) + g_ax.rgb * max(-(n.x * g_au.w + n.z * g_ah.w), 0.0); }
vec3 spark_light(vec4 l, vec3 c, vec3 p, vec3 n) { vec3 d = l.xyz - p; float q = dot(d, d); float a = max(1.0 - q / (l.w * l.w), 0.0); return c * a * a * (0.35 + 0.65 * max(dot(n, d) * inversesqrt(q + 0.01), 0.0)); }
vec3 dyn_sparks(vec3 p, vec3 n) {
	vec3 c = vec3(0.0); if (g_l0.w > 0.0) c += spark_light(g_l0, g_l0c.rgb, p, n); if (g_l1.w > 0.0) c += spark_light(g_l1, g_l1c.rgb, p, n);
	if (g_spotd.w > 0.0) {
		vec3 d = p - g_spot.xyz; float z = dot(d, g_spotd.xyz);
		if (z > 0.1 && z < 70.0) { vec2 r = normalize(vec2(g_spotd.z, -g_spotd.x) + 1e-5); float x = dot(d.xz, r); float y = d.y - g_spotd.y * z; float w = 0.16 + z * 0.30, h = 0.14 + z * 0.115; float a = (x - g_spot.w) / w, b = (x + g_spot.w) / w; float e = (y + 0.035 * z) / h; float k = exp(-a * a * 1.7) + exp(-b * b * 1.7); k *= exp(-e * e * (e > 0.0 ? 2.6 : 1.1)) * (1.0 - smoothstep(38.0, 70.0, z)) / (1.0 + z * z * 0.0035); c += vec3(1.0, 0.93, 0.80) * k * g_spotd.w * (0.38 + 0.62 * max(dot(n, -normalize(d)), 0.0)); }
	}
	return c;
}
// the lamplit room round the camera: does this place lie in it, how much of its light reaches a side that faces n, and what a gloss mirrors in it (walls in the middle, the ceiling with its lamps above)
bool indoors(vec3 p) { if (p.y > g_in.w || p.y < g_ind.z) return false; vec2 q = p.xz - g_inb.xy; return abs(dot(q, g_inb.zw)) < 1.0 && abs(dot(q, g_ind.xy)) < 1.0; }
vec3 room_light(vec3 n) { return g_in.rgb * (mix(0.30, 0.80, n.y * 0.5 + 0.5) + 0.62 * max(n.y * 0.80 + n.x * 0.30 + n.z * 0.38, 0.0)); }
vec3 room_gloss(vec3 r) { return g_in.rgb * (mix(0.10, 0.42, smoothstep(-0.7, 0.2, r.y)) + 1.5 * smoothstep(0.30, 0.92, r.y)); }
vec3 dyn_light(vec3 p, vec3 n) { vec3 c = dyn_sparks(p, n); if (indoors(p)) c += room_light(n); return c; }
#define DYN(a) { vec3 dyn_n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 dyn_c = dyn_sparks(wp, dyn_n); float dyn_o = 1.0; if (indoors(wp)) { dyn_c += room_light(dyn_n); dyn_o = g_ind.w; } EMISSION += (a) * dyn_c; IRRADIANCE = vec4(hemi(dyn_n) * dyn_o, 1.0); }          // g_ind.w: how much of the daylight finds its way into the room
// what the surroundings throw back at a flat angle: the light of this street, not that of an open field
#define SHEEN(k) { RADIANCE = vec4(mix(g_ah.rgb, g_au.rgb, 0.35) * (k), 1.0); if (indoors(wp)) RADIANCE.rgb = RADIANCE.rgb * g_ind.w + room_gloss((INV_VIEW_MATRIX * vec4(reflect(normalize(VERTEX), NORMAL), 0.0)).xyz); }
// lamp light at a place on the ground (rgb) and how much open sky there is above it (a). Soft shoulder under the lamps; between two of them it is a third to a quarter as bright.
// Lamps in the ground that shine up the walls of a landmark: pools of warm light, brightest on what looks down or sideways
vec3 flood_light(vec3 p, vec3 n) { float u = p.x * 0.62 + p.z * 0.79; return vec3(1.0, 0.76, 0.46) * (0.74 + 0.26 * sin(u * 0.9 + sin(u * 0.23) * 2.0)) * (0.66 - 0.44 * n.y) * g_night * 1.25; }
vec4 street_light(vec2 xz) { vec4 l = lamp_map(xz, 0.0); l.rgb *= l.rgb * 1.6; float m = max(max(l.r, max(l.g, l.b)), 1e-4); l.rgb *= vec3(1.07, 0.93, 0.74) * 1.42 * pow(m, 0.30) / (1.0 + 0.22 * m); return l; }
// the same light on something that stands there: n = its normal in the world, h = metres above the street
// The same light on a body: the map gets brighter towards the lamp, so its slope tells where the lamp stands. The side turned to it is lit, the other falls into shade
vec3 lamp_on(vec4 L, vec2 xz, vec3 n) {
	const float e = 1.6; float m = dot(L.rgb, vec3(0.35, 0.50, 0.15)) + 0.004; vec2 g = vec2(dot(street_light(xz + vec2(e, 0.0)).rgb, vec3(0.35, 0.50, 0.15)), dot(street_light(xz + vec2(0.0, e)).rgb, vec3(0.35, 0.50, 0.15))) + 0.004 - m;
	vec3 d = normalize(vec3(g.x * 4.6 / m, 1.0, g.y * 4.6 / m)); return L.rgb * (0.34 + 0.92 * max(dot(n, d) * 0.85 + 0.15, 0.0));
}
mat3 frame(vec3 N, vec3 p, vec2 uv) {
	vec3 dp1 = dFdx(p), dp2 = dFdy(p); vec2 d1 = dFdx(uv), d2 = dFdy(uv);
	vec3 a = cross(dp2, N), b = cross(N, dp1); vec3 T = a * d1.x + b * d2.x; vec3 B = a * d1.y + b * d2.y;
	float m = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-18)) * (dot(cross(dp1, dp2), p) > 0.0 ? -1.0 : 1.0); return mat3(T * m, B * m, N);   // the sign makes u and v point the true way whatever the renderer's screen direction
}
float h11(float p) { p = fract(p * 0.1031); p *= p + 33.33; p *= p + p; return fract(p); }
float h21(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
