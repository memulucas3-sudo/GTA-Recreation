shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// Building fronts. The tile (ta, tb) holds windows, sills, doors and the dirt around them; the wall between them is one of 16 photographed claddings (wa, wb) at true size.
// UV = bays, floors (v 0 = top of the wall); UV2.x = tile + 64 * cladding, UV2.y = seed; COLOR = square root of the wall colour, a = height above the street / 20.
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray wa : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray wb : filter_linear_mipmap, repeat_enable;
uniform vec4 tile[48];            // width m, height m, glass share, wall share
uniform vec4 clad[16];            // size m, how readily paint flakes off, how strongly run-off shows, reflectance shift
uniform sampler2D rooms : source_color, filter_linear_mipmap, repeat_disable;   // photographs of the 20 kinds of walk-in rooms (4 x 5, half their brightness); they stand in for the real ones from far away
varying vec3 wp; varying vec3 wn; varying flat float layer; varying flat float seed; varying float hgt; varying vec2 wuv; varying flat float wl; varying vec3 col;
varying float sunny; varying float f0_;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 nl = normalize(NORMAL); wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); float c = floor(UV2.x + 0.5); wl = floor(c / 64.0); layer = c - wl * 64.0; seed = UV2.y; hgt = COLOR.a; col = COLOR.rgb * COLOR.rgb;
	vec2 r = nl.xz * inversesqrt(max(dot(nl.xz, nl.xz), 1e-6)); wuv = vec2(dot(VERTEX.xz, vec2(r.y, -r.x)), -VERTEX.y);
	sunny = cloud_light(wp.xz);
}
// a walk-in shop from across the street: where the line of sight meets the box behind this bay, then back onto the photograph of its room. n = its number
vec3 room(vec2 uv, vec3 rd, vec2 sz, float n, float px, float swap) {
	vec2 f = fract(uv); vec3 bx = vec3(sz.x, n > 18.5 ? 3.78 : 3.36, 7.5); vec3 p = vec3(f.x * bx.x, min((1.0 - f.y) * sz.y, bx.y - 0.01), 0.0); vec3 iv = 1.0 / (rd + vec3(1e-4));
	vec3 t3 = max((bx - p) * iv, -p * iv); float t = min(min(t3.x, t3.y), t3.z); vec3 q = clamp((p + rd * t) / bx, vec3(0.0), vec3(1.0)); float s = 1.0 / (1.0 + q.z * 1.1739);
	vec2 a = clamp((q.xy - 0.5) * s + 0.5, vec2(0.012), vec2(0.988)); a.x = mix(a.x, 1.0 - a.x, swap); float lod = clamp(log2(max(px * 512.0 * s, 1.0)), 0.0, 4.5); return textureLod(rooms, (vec2(mod(n, 4.0), floor(n / 4.0)) + vec2(a.x, 1.0 - a.y)) * vec2(0.25, 0.2), lod).rgb * 2.0;
}
// what one makes out behind the window of a flat or an office: a pale ceiling, a coloured wall, the dark of the floor; hung = curtain, blind or net in front of it
vec3 flat_room(vec2 uv, vec3 rd, vec2 sz, vec2 id, float r, bool office, out float hung) {
	vec2 f = fract(uv); vec3 bx = vec3(sz.x, sz.y - 0.35, 4.6); vec3 p = vec3(f.x * bx.x, min((1.0 - f.y) * sz.y, bx.y - 0.01), 0.0); vec3 iv = 1.0 / (rd + vec3(1e-4)); vec3 t3 = max((bx - p) * iv, -p * iv); float t = min(min(t3.x, t3.y), t3.z); vec3 h = p + rd * t; vec3 q = h / bx;
	vec3 paint = mix(mix(vec3(0.52, 0.46, 0.36), vec3(0.36, 0.42, 0.44), step(0.45, h11(r * 3.7))), vec3(0.46, 0.34, 0.28), step(0.75, h11(r * 6.1))); vec2 lp = vec2(0.5 * bx.x, 0.5 * bx.z); float up = step(t3.y, min(t3.x, t3.z)) * step(0.0, rd.y); float dn = step(t3.y, min(t3.x, t3.z)) * step(rd.y, 0.0);
	float d2 = dot(h.xz - lp, h.xz - lp) + 0.5 * (bx.y - h.y) * (bx.y - h.y); float lit = 0.30 + 0.85 / (1.0 + d2 * 0.55); vec3 c = mix(paint, vec3(0.66, 0.62, 0.55), up); c = mix(c, vec3(0.20, 0.15, 0.11), dn) * lit;
	float tall = smoothstep(0.0, 0.02, q.z - 0.97) * step(abs(q.x - 0.2 - 0.6 * h11(r * 8.3)), 0.13) * step(q.y, 0.68); c *= 1.0 - 0.62 * tall;                  // a cupboard, a door
	if (office) { vec2 g = abs(fract(h.xz * vec2(0.55, 0.42) + 0.2) - 0.5); c = mix(c, vec3(1.25, 1.22, 1.1), up * step(g.x, 0.26) * step(g.y, 0.13)); }
	float k = h11(r * 31.7); hung = 0.0; vec3 cloth = vec3(0.0);
	if (office) { float drop = k < 0.45 ? 0.15 + 0.85 * h11(r * 17.3) : 0.0; hung = step(f.y, drop) * (0.55 + 0.45 * smoothstep(0.25, 0.75, fract(f.y * sz.y * 16.0))); cloth = vec3(0.50, 0.49, 0.46); }
	else if (k < 0.34) { hung = 0.72 + 0.10 * sin(f.x * 95.0 + 3.0 * sin(f.x * 11.0)); cloth = vec3(0.60, 0.57, 0.50) * (0.86 + 0.14 * sin(f.x * 95.0 + 3.0 * sin(f.x * 11.0))); }                  // net curtain right across
	else if (k < 0.78) { float w = 0.20 + 0.16 * h11(r * 5.1); float sd = abs(f.x - 0.5 + 0.04 * (h11(r * 9.1) - 0.5)); hung = smoothstep(w, w + 0.012, sd) * 0.97; float fold = 0.74 + 0.26 * sin(f.x * 118.0 + 2.0 * sin(f.x * 17.0)); cloth = mix(mix(vec3(0.46, 0.40, 0.31), vec3(0.34, 0.20, 0.17), step(0.66, h11(r * 7.7))), vec3(0.24, 0.29, 0.31), step(0.84, h11(r * 2.9))) * fold; }
	else { float drop = 0.25 + 0.6 * h11(r * 17.3); hung = step(f.y, drop) * 0.96; cloth = vec3(0.56, 0.52, 0.43) * (0.92 + 0.08 * f.y / drop); }
	return mix(c, cloth * (0.55 + 0.35 * lit), hung);
}
void fragment() {
	vec4 T = tile[int(layer)]; vec4 K = clad[int(wl)]; vec2 uv = UV; float px = length(fwidth(uv)); float farf = smoothstep(0.10, 0.28, px); float dist = -VERTEX.z;
	vec4 A = texture(ta, vec3(uv, layer)); vec4 B = texture(tb, vec3(uv, layer)); vec2 wq = wuv / K.x; vec2 gx = dFdx(wq), gy = dFdy(wq);
	float glass = mix(smoothstep(0.72, 0.88, A.a), T.z, farf); float wall = mix(1.0 - smoothstep(0.12, 0.4, A.a), T.w, farf); float solid = 1.0 - glass;
	vec3 N = normalize(NORMAL); vec3 nw = normalize(wn); vec3 R = normalize(vec3(nw.z, 0.0, -nw.x) + vec3(1e-5, 0.0, 0.0));
	vec3 Rv = (VIEW_MATRIX * vec4(R, 0.0)).xyz, Uv = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; vec2 nm = B.xy * 2.0 - 1.0; float rough = B.z, cav = B.w; float metres = hgt * 20.0; float age = h11(fract(seed) * 171.3 + 0.7);
	float gr = texture(g_noise, vec2(wp.x + wp.z, wp.y) * 0.045).r; vec3 wc = col * A.rgb * 2.0; vec3 alb = A.rgb;
	if (wall > 0.02) { vec4 P = textureGrad(wa, vec3(wq, wl), gx, gy); wc *= P.rgb * 2.5; if (dist < 120.0) { vec4 Q = textureGrad(wb, vec3(wq, wl), gx, gy); nm += (Q.xy * 2.0 - 1.0) * wall * 0.95; rough = mix(rough, Q.z, wall * 0.85); cav *= mix(1.0, Q.w, wall * 0.9); } }
	// what years of weather do: flaked paint, run-off from the top of the wall, soot in the lee, splashed dirt at the foot
	vec4 G = texture(g_grime, wuv * 0.25); float below = max(uv.y * T.y, 0.0); float fl = wall * smoothstep(0.02, -0.02, G.b - K.y * age * smoothstep(0.35, 0.75, gr + 0.25 * exp(-metres * 0.4)) * 0.22);
	wc = mix(wc, vec3(0.27, 0.225, 0.18) * (0.75 + 0.5 * G.a), fl * 0.85); alb = mix(alb, wc, wall);
	float run = G.r * K.z * (0.22 + 0.78 * exp(-below * 0.28)); float soil = clamp(run * (0.45 + 0.75 * age) + max(G.g - 0.40, 0.0) * (0.35 + 0.55 * age) + exp(-metres * 1.5) * (0.22 + 0.55 * G.g), 0.0, 0.85);
	alb *= mix(vec3(1.0), (1.0 - soil * vec3(0.62, 0.67, 0.73)) * (0.80 + 0.36 * gr) * (0.93 + 0.14 * G.a), solid); rough = mix(rough, 0.92, soil * 0.35 * solid);
	if (wp.y < 1.6) { float q = wp.y + (gr - 0.5) * 0.9; alb *= mix(vec3(1.0), vec3(0.30, 0.36, 0.24), smoothstep(1.15, 0.35, q)); rough = mix(rough, 0.35, smoothstep(0.55, 0.15, q)); }
	vec4 L = street_light(wp.xz + nw.xz * 1.8); float sky = mix(mix(0.40, 1.0, L.a), 1.0, 1.0 - exp(-max(metres, 0.0) / 15.0)) * mix(0.80, 1.0, smoothstep(0.0, 1.8, metres)); vec3 n = normalize(N + (Rv * nm.x + Uv * nm.y) * 0.9);
	vec3 em = vec3(0.0); vec2 id = floor(uv + vec2(0.0001)); float num = floor(seed) - 1.0; bool shop = layer > 21.5 && layer < 26.5 && num > -0.5 && num < 19.5; bool office = !shop && (layer > 25.5 && layer < 26.5 || layer > 3.5 && layer < 8.5 || layer > 17.5 && layer < 18.5 || layer > 19.5 && layer < 21.5); float r = h21(id + fract(seed) * 53.1 + floor(layer) * 1.7);
	bool gold = layer > 41.5 && layer < 42.5; bool front = layer > 43.5 && (layer < 45.5 || layer > 46.5); float on = shop || front ? 1.0 : step(mix(0.58, 0.88, g_zen.w), r);       // fewer lit rooms after midnight
	vec3 warm = mix(vec3(1.0, 0.68, 0.36), vec3(0.86, 0.94, 1.0), office ? step(0.35, h11(r * 91.0)) : step(0.80, h11(r * 91.0)));
	if (layer > 43.5 && layer < 44.5) {                              // two rows of running lights over the doors of a casino
		vec2 m = vec2(uv.x * 5.0, (1.0 - fract(uv.y)) * 5.4); float k = floor(m.x * 4.0); vec2 q = vec2((fract(m.x * 4.0) - 0.5) * 0.25, min(abs(m.y - 3.73), abs(m.y - 4.71))); float lamp = smoothstep(0.066, 0.044, length(q)), halo = exp(-dot(q, q) * 90.0); float run_ = 0.35 + 0.65 * step(0.5, fract((k + floor(g_clock * 6.0) * (m.y > 4.2 ? 1.0 : -1.0)) / 3.0));
		em += vec3(1.0, 0.74, 0.36) * run_ * (lamp * mix(0.55, 4.2, g_night) + halo * 0.55 * g_night * (1.0 - farf));
	}
	if (glass > 0.02) {
		vec3 Vw = (INV_VIEW_MATRIX * vec4(normalize(VERTEX), 0.0)).xyz; vec3 rd = vec3(dot(Vw, R), Vw.y, max(-dot(Vw, nw), 0.02)); vec2 f = fract(uv); float day = 1.0 - g_night;
		if (shop) em += room(uv, rd, T.xy, num, px, step(23.5, layer) * step(layer, 24.5)) * glass;      // with the door on the right the room is laid out the other way round
		else {
			bool stained = layer > 35.5 && layer < 36.5 && num > 31.5; float hung = 0.0; vec3 c = vec3(0.30, 0.26, 0.20); float near = stained ? 0.0 : 1.0 - smoothstep(70.0, 110.0, dist);
			if (stained) {
				vec2 g = floor(f * vec2(17.0, 22.0)); float h = h21(g + id * 7.3 + 3.1), v = 0.55 + 0.45 * h21(g * 1.7 + 9.0); vec3 sc = h < 0.34 ? vec3(0.05, 0.13, 0.62) : (h < 0.58 ? vec3(0.62, 0.05, 0.06) : (h < 0.76 ? vec3(0.78, 0.50, 0.06) : (h < 0.9 ? vec3(0.05, 0.38, 0.17) : vec3(0.75, 0.70, 0.58))));
				em += mix(sc, vec3(0.34, 0.24, 0.24), farf) * v * glass * mix(0.10 * day, 1.15, g_night); on = 0.0; c = vec3(0.0);
			}
			if (near > 0.01) c = mix(c, flat_room(uv, rd, T.xy, id, r, office, hung), near);
			em += c * glass * (mix(vec3(0.045), 0.17 * mix(g_sky.rgb, vec3(1.0), 0.5), hung * near) * day + warm * on * g_night * mix(0.42, 1.0, h11(r * 57.0 + 3.0)) * mix(1.85, 1.15, hung * near));
		}
		// the street and the sky in the pane; no two panes hang quite alike
		vec2 pane = floor(f * vec2(2.0, 2.0)); vec2 tl = (vec2(h21(id * 3.7 + pane + seed), h21(id * 5.3 + pane * 1.7 + seed + 4.0)) - 0.5) * 0.035; vec3 ng = normalize(nw + R * (nm.x * 0.12 + tl.x) + vec3(0.0, nm.y * 0.12 + tl.y, 0.0)); vec3 rv = reflect(Vw, ng); float fr = pow(1.0 - clamp(-dot(Vw, ng), 0.0, 1.0), 5.0); float coat = gold ? 0.38 : layer > 5.5 && layer < 7.5 ? 0.34 : (layer > 17.5 && layer < 18.5 ? 0.26 : 0.085 + 0.025 * (layer < 21.5 || layer > 31.5 && layer < 43.5 ? 1.0 : 0.0));
		em += street_env(rv, wp, clamp(metres / 45.0, 0.0, 1.0), clamp(dist * 0.02, 0.0, 4.0)) * (coat + (0.92 - coat) * fr) * glass * (0.40 + 0.60 * (1.0 - 0.45 * G.g)) * mix(sky, 1.0, 0.5) * (gold ? vec3(1.0, 0.74, 0.36) : layer > 6.5 && layer < 7.5 ? vec3(1.0, 0.80, 0.60) : vec3(0.95, 1.0, 1.0));
		alb = mix(alb, vec3(0.010, 0.013, 0.015), glass); rough = mix(rough, 0.10, glass); n = normalize(mix(n, normalize(N + (Rv * nm.x + Uv * nm.y) * 0.2), glass));
	}
	ALBEDO = alb; NORMAL = n; ROUGHNESS = mix(rough, rough * 0.72, g_wet * solid); SPECULAR = mix(0.32, 0.12, glass); f0_ = mix(0.0164, 0.0023, glass); METALLIC = 0.0; AO = cav * sky; AO_LIGHT_AFFECT = 0.25; RADIANCE = vec4(g_ah.rgb * sky * solid, 1.0);
	if (g_night > 0.01) { vec3 far_ = street_light(wp.xz + nw.xz * 5.5).rgb; vec3 l_ = max(L.rgb * smoothstep(9.0, 1.0, metres), far_ * exp(-max(metres - 6.0, 0.0) * 0.13)); em += alb * l_ * g_night * (0.34 + 0.70 * max(dot(n, normalize(N * 0.78 + Uv * 0.62)), 0.0)) * mix(0.70, 1.0, cav) * 1.15; }
	if (num > 34.5) em += alb * flood_light(wp, (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz) * (1.0 - glass);
	EMISSION = em; DYN(alb)
}
#define F0 f0_
#include "res://shaders/sunlight.gdshaderinc"
