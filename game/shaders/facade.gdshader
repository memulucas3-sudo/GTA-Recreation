shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// Building fronts. The tile (ta, tb) holds windows, sills, doors and the dirt around them; the wall between them is one of 16 photographed claddings (wa, wb) at true size.
// UV = bays, floors (v 0 = top of the wall); UV2.x = tile + 32 * cladding, UV2.y = seed; COLOR = square root of the wall colour, a = height above the street / 20.
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray wa : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray wb : filter_linear_mipmap, repeat_enable;
uniform vec4 tile[32];            // width m, height m, glass share, wall share
uniform vec4 clad[16];            // size m, how readily paint flakes off, how strongly run-off shows, reflectance shift
uniform sampler2D rooms : source_color, filter_linear_mipmap, repeat_disable;   // 16 furnished rooms, the far wall takes 0.46 of each picture
uniform float detail = 1.0;       // 0 disables parallax rooms
varying vec3 wp; varying vec3 wn; varying flat float layer; varying flat float seed; varying float hgt; varying vec2 wuv; varying flat float wl; varying vec3 col;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 nl = normalize(NORMAL); wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); float c = floor(UV2.x + 0.5); wl = floor(c / 32.0); layer = c - wl * 32.0; seed = UV2.y; hgt = COLOR.a; col = COLOR.rgb * COLOR.rgb;
	vec2 r = nl.xz * inversesqrt(max(dot(nl.xz, nl.xz), 1e-6)); wuv = vec2(dot(VERTEX.xz, vec2(r.y, -r.x)), -VERTEX.y);
}
vec3 room(vec2 uv, vec3 rd, vec2 sz, vec2 id, bool shop, float px, float lay) {
	// where the line of sight meets the box behind this bay (x right, y up, z inward, metres), then back onto the picture of a room
	vec2 f = fract(uv); vec3 bx = vec3(sz.x, sz.y, shop ? 7.0 : 4.6); vec3 p = vec3(f.x * bx.x, (1.0 - f.y) * bx.y, 0.0); vec3 iv = 1.0 / (rd + vec3(1e-4));
	vec3 t3 = max((bx - p) * iv, -p * iv); float t = min(min(t3.x, t3.y), t3.z); vec3 q = clamp((p + rd * t) / bx, vec3(0.0), vec3(1.0)); float s = 1.0 / (1.0 + q.z * 1.1739);
	vec2 a = (q.xy - 0.5) * s + 0.5; float sd = fract(seed); float want = floor(seed) - 1.0; float r = h21(id * 1.31 + sd * 41.7); float n = floor(r * 7.99) + (shop ? 0.0 : 8.0); if (shop) n = want > -0.5 ? want : 7.0; if (lay > 25.5) n = shop ? 7.0 : n;
	if (h21(id + seed * 7.3) > 0.5) a.x = 1.0 - a.x;
	a = clamp(a, vec2(0.012), vec2(0.988)); float lod = clamp(log2(max(px * 512.0 * s, 1.0)), 0.0, 4.5); return textureLod(rooms, (vec2(mod(n, 4.0), floor(n / 4.0)) + vec2(a.x, 1.0 - a.y)) * 0.25, lod).rgb * mix(vec3(1.0), 0.75 + 0.5 * vec3(h21(id + 3.1), h21(id + 5.7), h21(id + 9.2)), shop ? 0.12 : 0.35);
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
	vec4 L = street_light(wp.xz + nw.xz * 1.8); float sky = mix(mix(0.46, 1.0, L.a), 1.0, clamp(metres / 60.0, 0.0, 1.0)); vec3 n = normalize(N + (Rv * nm.x + Uv * nm.y) * 0.9);
	vec3 em = vec3(0.0); vec2 id = floor(uv + vec2(0.0001)); bool shop = layer > 21.5 && layer < 26.5; float r = h21(id + seed * 53.1);
	float on = shop ? step(0.12, r) : step(mix(0.62, 0.86, step(0.5, fract(g_clock * 0.0417 + 0.29))), r);       // fewer lit rooms after midnight
	vec3 warm = mix(vec3(1.0, 0.72, 0.42), vec3(0.86, 0.94, 1.0), step(0.72, h11(r * 91.0 + seed)));
	if (glass > 0.02) {
		vec3 Vw = (INV_VIEW_MATRIX * vec4(normalize(VERTEX), 0.0)).xyz; vec3 rd = vec3(dot(Vw, R), Vw.y, max(-dot(Vw, nw), 0.02)); vec3 c; float glow = 1.0; float near = (1.0 - smoothstep(55.0, 80.0, dist)) * detail; vec2 f = fract(uv);
		c = vec3(0.26, 0.20, 0.13); if (near > 0.01) c = mix(c, room(uv, rd, T.xy, id, shop, px, layer), near); float bl = step(0.62, h11(r * 31.7)); float drop = 0.25 + 0.6 * h11(r * 17.3); float cu = step(0.45, h11(r * 11.9)) * (1.0 - bl); float cw = 0.24 + 0.12 * h11(r * 5.1); float fold = 0.8 + 0.2 * sin(f.x * 130.0); if (!shop) c = mix(c, mix(vec3(0.62, 0.54, 0.42), vec3(0.5, 0.28, 0.22), step(0.7, h11(r * 7.7))) * fold, cu * step(cw, abs(f.x - 0.5)) * 0.9);
		if (!shop) { float cv = bl * step(f.y, drop); c = mix(c, vec3(0.72, 0.68, 0.58) * (0.86 + 0.14 * sin(f.y * 160.0)), cv * 0.9); glow = mix(glow, 0.7, cv); }
		float day = 1.0 - g_night; vec3 inner = c * mix(shop ? 0.50 : 0.17, 0.05, g_night); em += inner * glass * (0.35 + 0.65 * day);
		float lum = shop ? 0.95 : mix(0.22, 0.95, h11(r * 57.0 + 3.0)); em += c * mix(vec3(1.0), warm, 0.45) * glow * on * g_night * glass * lum * 1.35;
		// the street and the sky in the pane; no two panes hang quite alike
		vec2 pane = floor(f * vec2(2.0, 2.0)); vec2 tl = (vec2(h21(id * 3.7 + pane + seed), h21(id * 5.3 + pane * 1.7 + seed + 4.0)) - 0.5) * 0.035; vec3 ng = normalize(nw + R * (nm.x * 0.12 + tl.x) + vec3(0.0, nm.y * 0.12 + tl.y, 0.0)); vec3 rv = reflect(Vw, ng); float fr = pow(1.0 - clamp(-dot(Vw, ng), 0.0, 1.0), 5.0); float coat = layer > 5.5 && layer < 7.5 ? 0.34 : (layer > 17.5 && layer < 18.5 ? 0.26 : (shop ? 0.05 : 0.10));
		em += street_env(rv, wp, clamp(metres / 45.0, 0.0, 1.0), clamp(dist * 0.02, 0.0, 4.0)) * (coat + (0.92 - coat) * fr) * glass * mix(1.0 - 0.45 * G.g, 1.0, 0.4) * mix(sky, 1.0, 0.5) * (layer > 6.5 && layer < 7.5 ? vec3(1.0, 0.80, 0.60) : vec3(0.95, 1.0, 1.0));
		alb = mix(alb, vec3(0.010, 0.013, 0.015), glass); rough = mix(rough, 0.10, glass); n = normalize(mix(n, normalize(N + (Rv * nm.x + Uv * nm.y) * 0.2), glass));
	}
	ALBEDO = alb; NORMAL = n; ROUGHNESS = mix(rough, rough * 0.72, g_wet * solid); SPECULAR = mix(0.32, 0.12, glass); METALLIC = 0.0; AO = cav * sky; AO_LIGHT_AFFECT = 0.25;
	if (g_night > 0.01) { vec3 far_ = street_light(wp.xz + nw.xz * 5.5).rgb; vec3 l_ = max(L.rgb * smoothstep(9.0, 1.0, metres), far_ * exp(-max(metres - 6.0, 0.0) * 0.13)); em += alb * l_ * g_night * (0.34 + 0.70 * max(dot(n, normalize(N * 0.78 + Uv * 0.62)), 0.0)) * mix(0.70, 1.0, cav) * 1.15; }
	EMISSION = em; DYN(alb)
}
