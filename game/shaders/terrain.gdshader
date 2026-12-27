shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
varying vec3 wp; varying vec4 w; varying float dry;
varying float sunny;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; w = COLOR; dry = UV2.x; sunny = cloud_light(wp.xz); }
void fragment() {
	vec3 N = normalize(NORMAL); vec2 p = wp.xz; float n1 = texture(g_noise, p * 0.011).r, n2 = texture(g_noise, p * 0.0027).g; vec4 k = max(w + (n1 - 0.5) * 0.5 * vec4(1.0, 1.0, 0.6, 0.3), 0.0) * step(0.004, w);
	float dist = length(VERTEX); float fd = smoothstep(14.0, 55.0, dist); float ff = smoothstep(70.0, 260.0, dist) * 5.0;      // from afar a wider, turned copy hides the repeat
	vec4 ls = vec4(6.0, 7.0, 10.0, 9.0); vec4 sc = vec4(0.36, 0.33, 0.125, 0.25); vec3 alb = vec3(0.0); vec3 nr = vec3(0.0); float ao = 0.0, tot = 0.0;
	for (int i = 0; i < 4; i++) { if (k[i] > 0.03) { vec2 uv = p * sc[i]; vec4 A = vec4(0.0), B = vec4(0.0); if (fd < 0.99) { A += texture(ta, vec3(uv, ls[i])) * (1.0 - fd); B += texture(tb, vec3(uv, ls[i])) * (1.0 - fd); } if (fd > 0.01) { vec2 u2 = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * uv * 0.23; A += texture(ta, vec3(u2, ls[i]), ff) * fd; B += texture(tb, vec3(u2, ls[i]), ff) * fd; } if (i > 1) A.rgb *= mix(vec3(1.0), IRON, dry); float q = pow(k[i] * (0.35 + A.a), 3.0); alb += A.rgb * q; nr += vec3(B.xy * 2.0 - 1.0, B.z) * q; ao += B.w * q; tot += q; } }
	tot = max(tot, 1e-5); alb /= tot; nr /= tot; ao /= tot; alb *= mix(0.78, 1.18, n2) * mix(0.88, 1.1, n1); mat3 F = frame(N, VERTEX, p); NORMAL = normalize(F * vec3(nr.x, -nr.y, sqrt(max(0.05, 1.0 - dot(nr.xy, nr.xy)))));
	vec4 L = street_light(p); float shore = smoothstep(1.1, 0.25, wp.y); alb *= mix(1.0, 0.55, max(shore, g_wet * 0.55)); ALBEDO = alb; ROUGHNESS = mix(nr.z, 0.25, max(shore, g_wet * 0.35)); SPECULAR = 0.3; AO = ao * mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.2; EMISSION = alb * L.rgb * g_night * 1.0; DYN(alb) SHEEN(1.0)
}
#define F0 0.0144
#include "res://shaders/sunlight.gdshaderinc"
