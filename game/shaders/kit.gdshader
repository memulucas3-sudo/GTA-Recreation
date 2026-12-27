shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// Painted metal, timber, concrete... one material for trim and props. UV2.x = layer + 16 * flag, UV2.y = roughness + 1 metal + 2 emissive.
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
uniform float soil = 1.0;         // 0 for things carried about
uniform float street = 1.0;       // how much of the street lamps' light reaches it: roofs lie above them
// how each of the 16 surfaces takes dirt, and how it rusts: smooth worn-paint rust galvanised planks grain concrete plastic rubber fabric leather brick tar corrugated shingle stone
const float DIRT[16] = { 0.62, 0.95, 0.55, 0.90, 0.80, 0.65, 1.0, 0.70, 0.5, 0.55, 0.4, 0.95, 0.55, 1.0, 0.7, 1.0 };
const float RUST[16] = { 0.22, 1.0, 0.0, 0.42, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.9, 0.0, 0.0 };
varying vec3 wp; varying vec3 col; varying flat float layer; varying flat vec2 prm; varying flat vec4 inst; varying flat float flag; varying float ao; varying vec4 lp; varying flat float rnd;
varying float sunny;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float c = floor(UV2.x + 0.5); flag = floor(c / 16.0); layer = c - flag * 16.0; prm = UV2; inst = INSTANCE_CUSTOM; col = COLOR.rgb * COLOR.rgb; ao = COLOR.a;
	lp = vec4(VERTEX, NORMAL.y); rnd = 0.5 + 0.5 * sin(MODEL_MATRIX[3].x * 1.7 + MODEL_MATRIX[3].z * 2.3);
	sunny = cloud_light(wp.xz);
}
void fragment() {
	vec4 A = texture(ta, vec3(UV, layer)); vec4 B = texture(tb, vec3(UV, layer)); vec3 N = normalize(NORMAL); vec3 V = normalize(VERTEX); int li = int(layer);
	float e = step(1.98, prm.y); float r = prm.y - e * 2.0; float m = step(1.0, r); r -= m;
	vec3 base = col; if (flag > 0.5 && flag < 1.5) base *= inst.rgb;
	float bl = dot(base, vec3(0.2126, 0.7152, 0.0722)); vec3 calm = mix(vec3(bl), base, mix(0.80, 1.0, m)) * (1.0 - 0.30 * smoothstep(0.30, 0.85, bl) * (1.0 - m)); calm = mix(base, calm, soil);      // sun and salt take the edge off every colour
	vec3 alb = mix(calm, base, e) * min(A.rgb * 2.0, vec3(1.9)); vec2 nxy = B.xy * 2.0 - 1.0; mat3 F = frame(N, VERTEX, UV); NORMAL = normalize(F * vec3(nxy.x, -nxy.y, sqrt(max(0.05, 1.0 - dot(nxy, nxy)))));
	r = clamp(r * B.z * 2.0, 0.04, 1.0);
	if (soil > 0.01 && e < 0.5 && li > 3 && li < 6) { float g = dot(alb, vec3(0.30, 0.55, 0.15)); alb = mix(alb, vec3(1.04, 0.97, 0.88) * g * 0.94, soil * (0.34 + 0.22 * rnd)); }      // timber left out in the salt air goes grey
	if (li == 14 && soil > 0.01) { vec2 q = vec2(lp.x + lp.y * 0.4, lp.z + lp.y * 0.4) * 0.043; float a = texture(g_noise, q).r, b = texture(g_noise, q * 4.1).g, c = texture(g_noise, q * 1.7 + 0.31).g; alb *= (0.62 + 0.76 * a) * (0.86 + 0.28 * b); alb = mix(alb, vec3(0.075, 0.080, 0.042), smoothstep(0.52, 0.86, c * 0.6 + b * 0.5) * 0.45); }      // slates and tiles: patched, streaked and mossy
	if (soil > 0.01 && e < 0.5) {
		float flatf = smoothstep(0.55, 0.80, abs(lp.w)); vec4 G = texture(g_grime, mix(vec2(lp.x + lp.z * 0.73, -lp.y), lp.xz, step(0.68, abs(lp.w))) * 0.25); float nook = 1.0 - ao; float k = soil * (0.55 + 0.75 * rnd);
		float ru = RUST[li] * smoothstep(0.025, -0.025, G.b - RUST[li] * k * (0.075 + 0.16 * nook + 0.05 * G.r)); alb = mix(alb, vec3(0.105, 0.042, 0.017) * (0.55 + 0.9 * G.a), ru * 0.9); m *= 1.0 - ru; r = mix(r, 0.93, ru);
		float d = clamp(max(G.g - 0.36, 0.0) * 1.15 + G.r * 0.55 * (1.0 - flatf) + nook * 0.70, 0.0, 0.85) * DIRT[li] * k; alb = mix(alb, alb * vec3(0.40, 0.36, 0.31) + vec3(0.010, 0.008, 0.006), d); r = mix(r, 0.88, d * 0.55); m *= 1.0 - 0.55 * d;
		alb = mix(alb, vec3(0.175, 0.155, 0.125), flatf * step(0.0, lp.w) * (0.10 + 0.22 * G.g) * DIRT[li] * k * (1.0 - g_wet)); alb *= 0.90 + 0.20 * G.a;
	}
	vec4 L = street_light(wp.xz + (INV_VIEW_MATRIX * vec4(N, 0.0)).xz * 0.8); float up = clamp((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y, 0.0, 1.0); alb *= mix(1.0, 0.72, g_wet * up * (1.0 - m)); r = mix(r, r * 0.45, g_wet * up);
	vec3 em = alb * L.rgb * g_night * street * (0.86 + 0.24 * (INV_VIEW_MATRIX * vec4(N, 0.0)).y) * (0.6 + 0.4 * ao);
	if (flag > 5.5 && flag < 6.5) em += alb * flood_light(wp, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	if (e > 0.5) {
		if (flag > 1.5 && flag < 4.5) {                    // traffic light lenses: inst.a = offset + 100 * axis
			float axis = step(100.0, inst.a); float t = mod(g_clock + mod(inst.a, 100.0) + axis * 20.0, 40.0); float st = t < 16.0 ? 4.0 : (t < 19.0 ? 3.0 : 2.0); em = base * (abs(flag - st) < 0.5 ? 4.5 : 0.05);
		} else if (flag > 4.5 && flag < 5.5) em = base * mix(0.12, 5.0, g_night);
		else if (flag > 6.5 && flag < 7.5) em = base * mix(0.75, 4.4, g_night) * (0.22 + 0.78 * step(0.45, fract((UV.x + UV.y) * 0.8 - g_clock * 1.4)));      // running lights
		else if (flag > 7.5) em = base * mix(0.75, 3.6, g_night) * (0.72 + 0.28 * sin(g_clock * 9.0 + lp.x * 1.3 + lp.y * 0.7) * sin(g_clock * 5.3 + lp.y * 0.9));      // flames
		else em = base * mix(0.9, 3.2, g_night);
	}
	if (flag > 8.5) {      // still water in a basin: ripples, a net of light on the floor, the street on its surface; lit from below at night
		vec2 q = wp.xz; float t = g_clock; vec2 n1 = texture(g_noise, q * 0.19 + vec2(t * 0.019, t * 0.012)).rg - 0.5, n2 = texture(g_noise, q * 0.53 + vec2(-t * 0.027, t * 0.021)).gb - 0.5; vec3 Vw = (INV_VIEW_MATRIX * vec4(V, 0.0)).xyz; float nearby = 1.0 - smoothstep(12.0, 60.0, length(VERTEX));
		vec3 nw = normalize(vec3((n1.x + n2.x * 0.7) * 0.34 * mix(0.35, 1.0, nearby), 1.0, (n1.y + n2.y * 0.7) * 0.34 * mix(0.35, 1.0, nearby))); vec2 b = q + Vw.xz / max(-Vw.y, 0.25) * 0.75 + nw.xz * 0.8; float a1 = texture(g_noise, b * 0.115 + vec2(t * 0.016, 0.0)).r, a2 = texture(g_noise, b * 0.137 - vec2(0.0, t * 0.018)).g; float net = pow(1.0 - min(abs(a1 - a2) * 5.5, 1.0), 3.0) * nearby;
		vec2 tl = abs(fract(b * 3.0) - 0.5); float lines = smoothstep(0.43, 0.49, max(tl.x, tl.y)) * nearby * nearby; alb = base * (0.64 + 0.78 * net) * (1.0 - 0.30 * lines) + vec3(0.02, 0.05, 0.05) * net; r = 0.07; m = 0.0; NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz); vec3 rv = reflect(Vw, nw); rv.y = abs(rv.y) + 0.01; float fr = 0.03 + 0.97 * pow(1.0 - clamp(-dot(Vw, nw), 0.0, 1.0), 5.0);
		em = alb * L.rgb * g_night * 0.5 + base * vec3(0.9, 1.05, 1.0) * (0.55 + 0.9 * net) * g_night * 0.85 + street_env(normalize(rv), wp, L.a, 1.2) * min(fr * 1.6 + 0.02, 0.92);
	}
	ALBEDO = alb; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.42; AO = ao * B.w * mix(0.52, 1.0, L.a); AO_LIGHT_AFFECT = 0.35; EMISSION = em; DYN(alb)
	if (m > 0.3) { vec3 Rw = (INV_VIEW_MATRIX * vec4(reflect(V, NORMAL), 0.0)).xyz; RADIANCE = vec4(street_env(normalize(Rw), wp, L.a, r * 6.5) * mix(0.6, 1.0, L.a), 1.0); } else SHEEN(L.a)
}
#include "res://shaders/sunlight.gdshaderinc"
