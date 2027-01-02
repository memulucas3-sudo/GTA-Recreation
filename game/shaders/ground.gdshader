shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
#include "res://shaders/sat.gdshaderinc"
#include "res://shaders/ground_mean.gdshaderinc"
#include "res://shaders/tall.gdshaderinc"
const vec3 DUST = vec3(1.72, 1.50, 1.34); const vec3 SANDY = vec3(0.97, 0.86, 0.88);      // what the basin does to trodden earth and to sand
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
	if (layer > 5.5 && layer < 6.5) alb *= vec3(0.70, 0.80, 0.98);          // mown lawn: greyer than the photograph, or the evening sun turns it yellow
	if (layer > 6.5 && layer < 10.5) alb *= mix(vec3(1.0), layer > 7.5 && layer < 8.5 ? DUST : (layer > 8.5 && layer < 9.5 ? SANDY : IRON), desert(wp.xz));
	if (road == 0 && lane.y < 0.996 && layer > 6.5) {      // the border of bare earth: ragged tongues of it reach into the land, whose colour takes over
		float m = smoothstep(0.34, 0.62, lane.y + (A.a - 0.5) * 0.55 + (nz.r - 0.5) * 0.5 + (texture(g_noise, wp.xz * 0.21).g - 0.5) * 0.6); vec3 inv = layer < 7.5 ? INV7 : (layer < 8.5 ? INV8 : INV9);
		float de = step(0.5, desert(wp.xz)); float gv = de * step(0.5, gravel(wp.xz)); vec2 lu = wp.xz * mix(0.36, 0.25, de); vec3 C = textureGrad(ta, vec3(lu, mix(6.0, 9.0 - gv, de)), dFdx(lu), dFdy(lu)).rgb * (de > 0.5 ? (gv > 0.5 ? INV8 : INV9) : INV6);
		vec3 there = max(sat_map(wp.xz, max(1.0, length(VERTEX) * 0.02)), LITTER) * mix(0.80, 1.20, texture(g_noise, wp.xz * 0.045).g); alb = mix(there * mix(C, vec3(dot(A.rgb * inv, vec3(0.3, 0.5, 0.2))), smoothstep(0.0, 0.55, lane.y)), alb, m);
	}
	float rut = 0.0;
	if (road > 0) {      // where the wheels run the stones are polished and pale, between them the oil has dripped; dust collects by the kerb
		vec2 q = LANE[road]; float w = abs(lane.x) - q.x; if (q.y > 0.0 && w > q.y * 0.5) w -= q.y; w += (nz.r - 0.5) * 0.55; float a = abs(w); vec2 n2 = texture(g_noise, wp.xz * 0.043 + 0.31).gb;
		rut = smoothstep(0.46, 0.08, abs(a - 0.78)) * lane.y; float oil = smoothstep(0.62, 0.05, a) * lane.y * mix(0.35, 1.0, smoothstep(0.30, 0.72, n2.x)), off = smoothstep(1.25, 1.75, a) * lane.y;
		alb *= 1.0 + rut * mix(0.05, 0.13, n2.y) - oil * 0.27; alb *= mix(vec3(1.0), vec3(1.035, 1.0, 0.93), off * 0.8);
	}
	vec4 L = street_light(wp.xz);
	float hard = 1.0 - step(5.5, layer) * step(layer, 9.5);          // soil and grass soak water up
	float wet = g_wet * up; float pv = nz.g * 0.75 + (1.0 - A.a) * 0.42 + rut * 0.05, pf = min(fwidth(pv) * 1.6, 0.40), pud = smoothstep(0.615 - pf, 0.835 + pf, pv) * hard * wet;      // far off a puddle's edge is as wide as the pixel
	alb *= mix(1.0, mix(0.72, 0.46, hard), wet); float rough = mix(B.z, mix(B.z, 0.34, hard), wet); rough -= rut * 0.10 * (1.0 - wet); rough = mix(rough, 0.04, pud); alb = mix(alb, alb * 0.55, pud);
	vec3 nm = vec3(B.xy * 2.0 - 1.0, 0.0); nm.xy *= (1.0 - pud * 0.96) * (1.0 - rut * 0.40); nm.z = sqrt(max(0.05, 1.0 - dot(nm.xy, nm.xy)));
	mat3 F = frame(N, V * length(VERTEX), UV); NORMAL = normalize(F * vec3(nm.x, -nm.y, nm.z));
	ALBEDO = alb; ROUGHNESS = rough; SPECULAR = mix(0.35, 0.6, wet); f0_ = mix(0.020, 0.058, wet); METALLIC = 0.0;
	AO = B.w * mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.15; RADIANCE = vec4(wet > 0.05 ? vec3(0.0) : mix(g_ah.rgb, g_au.rgb, 0.35) * L.a, 1.0);
	vec3 lamp = L.rgb * g_night; vec3 e = alb * lamp * (0.70 + 0.5 * B.w) * 1.0;
	if (wet > 0.05) {      // the street mirrored in the wet: sharp in the puddles, drawn out into streaks on the damp asphalt between them
		vec3 Vw = (INV_VIEW_MATRIX * vec4(V, 0.0)).xyz; float far_ = length(VERTEX); vec2 rp = g_rain > 0.04 && pud > 0.05 && far_ < 18.0 ? ripples(wp.xz) * pud * min(g_rain * 2.0, 1.0) * (1.0 - far_ / 18.0) * 0.16 : vec2(0.0);
		vec3 nw = normalize(mix(vec3(0.0, 1.0, 0.0), (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz, mix(0.20, 0.03, pud)) + vec3(rp.x, 0.0, rp.y)); float fr = 0.02 + 0.98 * pow(1.0 - clamp(-dot(Vw, nw), 0.0, 1.0), 5.0); vec3 rv = reflect(Vw, nw); rv.y = abs(rv.y) + 0.004;
		float near_ = 1.0 - smoothstep(14.0, 42.0, far_); vec3 mir = street_mirror(normalize(rv), wp, 1.0 - pud, mix(0.5, A.a, near_), near_);
		vec2 d = normalize(rv.xz + 1e-4); vec3 lp = vec3(0.0);
		if (g_night > 0.03) {      // the lamps themselves: where the mirrored ray passes the height of the lamp heads, the map of the light tells whether one hangs there. The grain of the asphalt throws the ray up and down, which draws the lights out towards the eye
			float ri = rv.y / max(length(rv.xz), 0.05); vec3 l1 = street_light(wp.xz + d * clamp(4.8 / ri, 2.0, 70.0)).rgb, l2 = street_light(wp.xz + d * clamp(2.7 / ri, 1.5, 45.0)).rgb; float m1 = max(l1.r, max(l1.g, l1.b)), m2 = max(l2.r, max(l2.g, l2.b));
			vec2 h = min(vec2(m1, m2) * 0.62, vec2(1.0)); h *= h; h *= h; lp = (l1 * h.x * 0.42 + l2 * h.y * 0.24) * mix(1.0, 1.5, pud) + street_light(wp.xz + d * 6.0).rgb * 0.08;
		}
		e += (mir * mix(0.66, 0.90, pud) + lp * g_night) * fr * wet * hard;
	}
	EMISSION = e; DYN(alb)
}
#define F0 f0_
#include "res://shaders/sunlight.gdshaderinc"
