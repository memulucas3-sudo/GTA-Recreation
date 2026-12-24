shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
uniform vec4 tile[32];            // width m, height m, glass share, tintable share
uniform float detail = 1.0;       // 0 disables parallax rooms
varying vec3 wp; varying vec3 wn; varying flat float layer; varying flat float seed; varying float hgt;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); layer = floor(UV2.x + 0.5); seed = UV2.y; hgt = COLOR.a; }
vec3 room(vec2 uv, vec3 rd, vec2 sz, vec2 id, bool shop, float lit, out float glow) {
	// box room behind each bay: x right, y up, z inward (metres)
	vec2 f = fract(uv); vec3 bx = vec3(sz.x, sz.y, shop ? 7.0 : 4.6); vec3 p = vec3(f.x * bx.x, (1.0 - f.y) * bx.y, 0.0); vec3 iv = 1.0 / (rd + vec3(1e-4));
	vec3 t3 = max((bx - p) * iv, -p * iv); float t = min(min(t3.x, t3.y), t3.z); vec3 h = p + rd * t; vec3 q = h / bx; float r1 = h21(id + seed * 91.7), r2 = h21(id * 1.7 + 13.1 + seed * 37.0);
	vec3 wall = mix(vec3(0.62, 0.56, 0.46), vec3(0.42, 0.5, 0.52), r1); wall = mix(wall, vec3(0.6, 0.42, 0.33), step(0.8, r2)); vec3 c = wall; glow = 1.0;
	if (t == t3.y) { c = rd.y < 0.0 ? vec3(0.24, 0.17, 0.12) : vec3(0.85); if (rd.y > 0.0) { vec2 g = abs(q.xz - vec2(0.5, 0.35)); glow = 1.0 + 3.0 * smoothstep(0.16, 0.08, max(g.x, g.y)); } }
	else if (t == t3.x) c *= 0.72;
	else if (shop) { vec2 g = vec2(q.x * 11.0, q.y * 6.0); vec2 k = floor(g), m = fract(g); float s = h21(k + id * 7.0); vec3 pr = 0.45 + 0.45 * cos(6.283 * (s + vec3(0.0, 0.33, 0.6))); float it = step(0.1, m.x) * step(m.x, 0.9) * step(0.12, m.y) * step(m.y, 0.35 + 0.55 * h11(s * 77.0)); c = mix(wall * 0.55, pr, it * step(q.y, 0.75)); }
	else { float d = step(abs(q.x - 0.25 - 0.5 * r2), 0.13) * step(q.y, 0.72); c = mix(c, vec3(0.2, 0.15, 0.12), d * step(0.35, r1)); vec2 g = abs(vec2(q.x - 0.7 + 0.5 * r1, q.y - 0.58)); c = mix(c, 0.5 + 0.4 * cos(6.283 * (r2 + vec3(0.1, 0.4, 0.7))), step(g.x, 0.1) * step(g.y, 0.11)); }
	return c * (0.55 + 0.45 * (1.0 - q.z)) * (0.6 + 0.4 * q.y);
}
void fragment() {
	vec4 T = tile[int(layer)]; vec2 uv = UV; float px = length(fwidth(uv)); float farf = smoothstep(0.10, 0.28, px);
	vec4 A = texture(ta, vec3(uv, layer)); vec4 B = texture(tb, vec3(uv, layer));
	float glass = mix(smoothstep(0.72, 0.88, A.a), T.z, farf); float tint = mix(1.0 - smoothstep(0.12, 0.4, A.a), T.w, farf);
	vec3 N = normalize(NORMAL); vec3 nw = normalize(wn); vec3 R = normalize(vec3(nw.z, 0.0, -nw.x) + vec3(1e-5, 0.0, 0.0));
	vec3 Rv = (VIEW_MATRIX * vec4(R, 0.0)).xyz, Uv = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; vec3 nm = B.xyz * 2.0 - 1.0; vec3 n = normalize(N + Rv * nm.x * 0.9 + Uv * nm.y * 0.9);
	vec3 alb = A.rgb * mix(vec3(1.0), COLOR.rgb * 1.6, tint);
	vec4 L = street_light(wp.xz + nw.xz * 1.8); float gr = texture(g_noise, vec2(wp.x + wp.z, wp.y) * 0.045).r; float metres = hgt * 20.0;
	float grime = mix(0.72, 1.0, smoothstep(0.0, 0.22, hgt + gr * 0.12)); alb *= mix(1.0, (0.84 + 0.26 * gr) * grime, 1.0 - glass);
	float sky = mix(mix(0.48, 1.0, L.a), 1.0, clamp(metres / 60.0, 0.0, 1.0)); float rough = B.z; vec3 em = vec3(0.0); vec2 id = floor(uv + vec2(0.0001)); bool shop = layer > 21.5 && layer < 25.5 || layer > 25.5 && layer < 26.5; float r = h21(id + seed * 53.1);
	float on = shop ? step(0.12, r) : step(mix(0.62, 0.86, step(0.5, fract(g_clock * 0.0417 + 0.29))), r);       // fewer lit rooms after midnight
	vec3 warm = mix(vec3(1.0, 0.72, 0.42), vec3(0.86, 0.94, 1.0), step(0.72, h11(r * 91.0 + seed))); 
	if (glass > 0.02) {
		vec3 Vw = (INV_VIEW_MATRIX * vec4(normalize(VERTEX), 0.0)).xyz; vec3 rd = vec3(dot(Vw, R), Vw.y, max(-dot(Vw, nw), 0.02)); vec3 c; float glow = 1.0; float near = (1.0 - smoothstep(55.0, 80.0, -VERTEX.z)) * detail;
		if (near > 0.01) c = room(uv, rd, T.xy, id, shop, on, glow); else c = vec3(0.4, 0.36, 0.3);
		c = mix(vec3(0.42, 0.37, 0.3), c, near); float bl = step(0.62, h11(r * 31.7)); float drop = 0.25 + 0.6 * h11(r * 17.3); vec2 f = fract(uv); float cu = step(0.45, h11(r * 11.9)) * (1.0 - bl); float cw = 0.24 + 0.12 * h11(r * 5.1); float fold = 0.8 + 0.2 * sin(f.x * 130.0); if (!shop) c = mix(c, mix(vec3(0.62, 0.54, 0.42), vec3(0.5, 0.28, 0.22), step(0.7, h11(r * 7.7))) * fold, cu * step(cw, abs(f.x - 0.5)) * 0.9);
		if (!shop) { float cv = bl * step(f.y, drop); c = mix(c, vec3(0.72, 0.68, 0.58) * (0.86 + 0.14 * sin(f.y * 160.0)), cv * 0.9); glow = mix(glow, 0.7, cv); }
		float day = 1.0 - g_night; vec3 inner = c * mix(shop ? 0.30 : 0.07, 0.04, g_night); em += inner * glass * (0.35 + 0.65 * day);
		float lum = shop ? 0.95 : mix(0.22, 0.95, h11(r * 57.0 + 3.0)); em += c * c * warm * glow * on * g_night * glass * lum * 1.5; alb = mix(alb, vec3(0.012, 0.016, 0.018), glass); rough = mix(rough, 0.05, glass); n = normalize(mix(n, normalize(N + Rv * nm.x * 0.25 + Uv * nm.y * 0.25), glass));
	}
	ALBEDO = alb; NORMAL = n; ROUGHNESS = mix(rough, rough * 0.75, g_wet); SPECULAR = mix(0.35, 0.9, glass); METALLIC = 0.0; AO = B.w * sky; AO_LIGHT_AFFECT = 0.2;
	EMISSION = em + alb * L.rgb * g_night * 1.0 * exp(-max(metres - 3.0, 0.0) * 0.16); DYN(alb)
}
