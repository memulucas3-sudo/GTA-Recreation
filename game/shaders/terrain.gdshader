shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// Open land. The map of the land gives the colour, photographs give the structure: near and far ground match, and no tile shows from a hill.
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/sat.gdshaderinc"
#include "res://shaders/ground_mean.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
varying vec3 wp; varying vec4 w; varying float dry;      // weights: grass, dry grass, rock, sand; dry 0.02 ... 0.2 = a ploughed field and which way its furrows run (then the fourth weight is bare earth), 0.22 ... 1 = desert
varying float sunny;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; w = COLOR; dry = UV2.x; sunny = cloud_light(wp.xz); }
// one kind of ground: photograph up close, beyond 14 ... 55 m a wider, turned copy
#define LAY(K, LN, UV_, INV) if (K > 0.03) { vec2 u1 = UV_; vec4 A = vec4(0.0), B = vec4(0.0); if (fd < 0.99) { A += texture(ta, vec3(u1, LN)) * (1.0 - fd); B += texture(tb, vec3(u1, LN)) * (1.0 - fd); } if (fd > 0.01) { vec2 u2 = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * u1 * 0.23; A += texture(ta, vec3(u2, LN), ff) * fd; B += texture(tb, vec3(u2, LN), ff) * fd; } float q = K * (0.35 + A.a); q *= q * q; rat += A.rgb * INV * q; nr += vec3(B.xy * 2.0 - 1.0, B.z) * q; ao += B.w * q; tot += q; }
void fragment() {
	vec3 N = normalize(NORMAL); vec2 p = wp.xz; vec4 nn = texture(g_noise, p * 0.045); vec4 k = max(w + (nn.r - 0.5) * vec4(0.7, 0.7, 0.4, 0.2), 0.0) * step(0.004, w); float dist = length(VERTEX); float fd = smoothstep(14.0, 55.0, dist); float ff = smoothstep(70.0, 260.0, dist) * 4.0;
	vec3 rat = vec3(0.0); vec3 nr = vec3(0.0); float ao = 0.0, tot = 0.0; float field = step(0.012, dry) * step(dry, 0.21);
	LAY(k.x, 6.0, p * 0.36, INV6) LAY(k.y, 7.0, p * 0.33, INV7) LAY(k.z, 10.0, p * 0.125, INV10)
	if (field > 0.5) { float a = (dry - 0.02) * 17.4533; float c = cos(a), s = sin(a); LAY(k.w, 13.0, vec2(p.x * c + p.y * s, p.y * c - p.x * s) * 0.1667, INV13) } else { float gv = gravel(p) * step(0.21, dry); LAY(k.w * (1.0 - gv), 9.0, p * 0.25, INV9) LAY(k.w * gv, 8.0, p * 0.25, INV8) }
	tot = max(tot, 1e-5); rat /= tot; nr /= tot; ao /= tot; vec3 land = max(sat_map(p, max(1.0, dist * 0.02)), LITTER); vec3 alb = land * rat * mix(0.80, 1.20, nn.g); mat3 F = frame(N, VERTEX, p); NORMAL = normalize(F * vec3(nr.x, -nr.y, sqrt(max(0.05, 1.0 - dot(nr.xy, nr.xy)))));
	vec4 L = street_light(p); float shore = smoothstep(1.1, 0.25, wp.y); alb *= mix(1.0, 0.55, max(shore, g_wet * 0.55)); ALBEDO = alb; ROUGHNESS = mix(nr.z, 0.25, max(shore, g_wet * 0.35)); SPECULAR = 0.3; AO = ao * mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.2; EMISSION = alb * L.rgb * g_night * 1.0; DYN(alb) SHEEN(1.0)
}
#define F0 0.0144
#define EDGE 0.30
#include "res://shaders/sunlight.gdshaderinc"
