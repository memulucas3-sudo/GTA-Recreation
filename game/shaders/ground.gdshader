shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
varying vec3 wp; varying flat float layer; varying flat vec3 lt; varying flat int road; varying vec2 lane;
// the middle of the inner lane and the width of a lane, by kind of road (0 = none): boulevard, avenue, street, lane, country road, expressway, ramp, trunk road
const vec2 LANE[9] = vec2[](vec2(0.0), vec2(3.75, 3.6), vec2(2.1, 3.5), vec2(1.95, 0.0), vec2(1.9, 0.0), vec2(2.15, 0.0), vec2(2.9, 3.7), vec2(0.0), vec2(2.35, 3.6));
varying float sunny; varying float f0_;
void vertex() { float l2 = floor(UV2.x + 0.5); road = int(floor(l2 / 16.0 + 0.01)); layer = l2 - 16.0 * float(road); lane = vec2(UV2.y, COLOR.a); lt = layer < 0.5 ? vec3(0.95, 0.955, 0.98) : (layer < 1.5 ? vec3(0.94, 0.95, 1.01) : vec3(0.88)); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sunny = cloud_light(wp.xz); }
void fragment() {
	// no two stretches of road alike: slide the tile to a new place wherever a slow noise passes the next whole number, and blend across the seam
	vec2 gx = dFdx(UV), gy = dFdy(UV); float qn = layer < 1.5 || (layer > 5.5 && layer < 10.5) ? 64.0 : (layer < 2.5 ? 4.0 : (layer < 3.5 ? 2.0 : 0.0)); vec4 A; vec4 B;
	if (qn > 0.0) {
		float s = texture(g_noise, wp.xz * 0.0047).b * 9.0; float i = floor(s), m = smoothstep(0.28, 0.72, s - i); vec2 oa = floor(fract(sin(vec2(i * 3.17 + 1.0, i * 7.31 + 2.0)) * 43.7) * qn) / qn, ob = floor(fract(sin(vec2(i * 3.17 + 4.17, i * 7.31 + 9.31)) * 43.7) * qn) / qn;
		if (m < 0.995) { A = textureGrad(ta, vec3(UV + oa, layer), gx, gy); B = textureGrad(tb, vec3(UV + oa, layer), gx, gy); if (m > 0.005) { A = mix(A, textureGrad(ta, vec3(UV + ob, layer), gx, gy), m); B = mix(B, textureGrad(tb, vec3(UV + ob, layer), gx, gy), m); } }
		else { A = textureGrad(ta, vec3(UV + ob, layer), gx, gy); B = textureGrad(tb, vec3(UV + ob, layer), gx, gy); }
	} else { A = textureGrad(ta, vec3(UV, layer), gx, gy); B = textureGrad(tb, vec3(UV, layer), gx, gy); }
	if (layer < 2.5) A.rgb += max((layer < 1.5 ? 0.047 : 0.105) - dot(A.rgb, vec3(0.21, 0.72, 0.07)), 0.0) * 0.80 * vec3(1.05, 1.0, 0.90);      // cracks and joints fill up with grit; they are never black
	vec3 V = normalize(VERTEX); vec3 N = normalize(NORMAL);
	float up = smoothstep(0.5, 0.9, (INV_VIEW_MATRIX * vec4(N, 0.0)).y);
	vec2 nz = texture(g_noise, wp.xz * 0.013).rg; float macro = nz.r * 0.6 + texture(g_noise, wp.xz * 0.0031).g * 0.4;
	vec3 alb = A.rgb * lt * COLOR.rgb * mix(0.80, 1.16, macro);
	if (layer > 6.5 && layer < 10.5) alb *= mix(vec3(1.0), IRON, desert(wp.xz));
	float rut = 0.0;
	if (road > 0) {      // where the wheels run the stones are polished and pale, between them the oil has dripped; dust collects by the kerb
		vec2 q = LANE[road]; float w = abs(lane.x) - q.x; if (q.y > 0.0 && w > q.y * 0.5) w -= q.y; w += (nz.r - 0.5) * 0.55; float a = abs(w); vec2 n2 = texture(g_noise, wp.xz * 0.043 + 0.31).gb;
		rut = smoothstep(0.46, 0.08, abs(a - 0.78)) * lane.y; float oil = smoothstep(0.62, 0.05, a) * lane.y * mix(0.35, 1.0, smoothstep(0.30, 0.72, n2.x)), off = smoothstep(1.25, 1.75, a) * lane.y;
		alb *= 1.0 + rut * mix(0.05, 0.13, n2.y) - oil * 0.27; alb *= mix(vec3(1.0), vec3(1.035, 1.0, 0.93), off * 0.8);
	}
	vec4 L = street_light(wp.xz);
	float hard = 1.0 - step(5.5, layer) * step(layer, 9.5);          // soil and grass soak water up
	float wet = g_wet * up; float pud = smoothstep(0.52, 0.72, nz.g * 0.75 + (1.0 - A.a) * 0.42 + rut * 0.05) * hard * wet;
	alb *= mix(1.0, mix(0.72, 0.46, hard), wet); float rough = mix(B.z, mix(B.z, 0.34, hard), wet); rough -= rut * 0.10 * (1.0 - wet); rough = mix(rough, 0.04, pud); alb = mix(alb, alb * 0.55, pud);
	vec3 nm = vec3(B.xy * 2.0 - 1.0, 0.0); nm.xy *= (1.0 - pud * 0.96) * (1.0 - rut * 0.40); nm.z = sqrt(max(0.05, 1.0 - dot(nm.xy, nm.xy)));
	mat3 F = frame(N, V * length(VERTEX), UV); NORMAL = normalize(F * vec3(nm.x, -nm.y, nm.z));
	ALBEDO = alb; ROUGHNESS = rough; SPECULAR = mix(0.35, 0.6, wet); f0_ = mix(0.020, 0.058, wet); METALLIC = 0.0;
	AO = B.w * mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.15; RADIANCE = vec4(wet > 0.05 ? vec3(0.0) : mix(g_ah.rgb, g_au.rgb, 0.35) * L.a, 1.0);
	vec3 lamp = L.rgb * g_night; vec3 e = alb * lamp * (0.70 + 0.5 * B.w) * 1.0;
	if (wet > 0.05) {      // the street mirrored in the wet: sharp in the puddles, drawn out into streaks on the damp asphalt between them
		vec3 Vw = (INV_VIEW_MATRIX * vec4(V, 0.0)).xyz; vec3 nw = normalize(mix(vec3(0.0, 1.0, 0.0), (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz, mix(0.30, 0.04, pud))); float fr = 0.02 + 0.98 * pow(1.0 - clamp(-dot(Vw, nw), 0.0, 1.0), 5.0); vec3 rv = reflect(Vw, nw); rv.y = abs(rv.y) + 0.004;
		vec3 mir = street_env(normalize(rv), wp, L.a, mix(3.2, 0.8, pud)); if (pud < 0.95) mir = mix(mir * 0.42 + street_env(normalize(rv + vec3(0.0, 0.09, 0.0)), wp, L.a, 3.6) * 0.33 + street_env(normalize(rv + vec3(0.0, 0.22, 0.0)), wp, L.a, 4.0) * 0.25, mir, pud);
		vec2 d = normalize(Vw.xz + 1e-4); vec3 lp = street_light(wp.xz + d * 5.0).rgb * 0.55 + street_light(wp.xz + d * 11.0).rgb * 0.45; e += (mir * mix(0.52, 1.0, pud) + lp * g_night * 0.26) * fr * wet * hard;
	}
	EMISSION = e; DYN(alb)
}
#define F0 f0_
#include "res://shaders/sunlight.gdshaderinc"
