shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/env.gdshaderinc"
#include "res://shaders/car.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_disable;
varying vec3 wp; varying vec3 lp; varying vec3 col; varying float ao; varying flat float mat; varying flat vec2 prm; varying float dmg; varying flat vec3 paint; varying flat vec3 paint2; varying vec3 flake; varying vec2 lac; varying flat float sunny;
void vertex() {
	float c = floor(UV2.x + 0.5); float part = floor(c / 32.0); mat = c - part * 32.0; prm = vec2(UV2.y - step(1.0, UV2.y), step(1.0, UV2.y)); col = COLOR.rgb * COLOR.rgb; ao = COLOR.a; lp = VERTEX; dmg = car_vertex(VERTEX, NORMAL, CUSTOM0, part); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sunny = cloud_light(MODEL_MATRIX[3].xz);
	paint = i_wheel.w > 0.5 ? INSTANCE_CUSTOM.rgb : i_paint.rgb; paint2 = i_paint2.rgb;
}
void fragment() {
	vec3 N0 = normalize(NORMAL); bool tex = UV.x < 1.5; vec4 A = tex ? texture(ta, vec3(UV, i_tex.x)) : vec4(0.0); vec4 B = tex ? texture(tb, vec3(UV, i_tex.y)) : vec4(0.5, 0.5, 1.0, 0.0);
	vec2 nxy = B.xy * 2.0 - 1.0; vec3 N = N0; if (tex) { mat3 F = frame(N0, VERTEX, UV); N = normalize(F * vec3(nxy.x, -nxy.y, sqrt(max(0.05, 1.0 - dot(nxy, nxy))))); }
	float line = B.z; float r = prm.x, m = prm.y; vec3 alb = col; float coat = 0.0; vec3 em = vec3(0.0); float li = i_state.x; float ns = texture(g_noise, lp.zy * vec2(0.37, 0.61) + lp.x * 0.21).r;
	bool stick = mat > 12.5 && mat < 13.5; bool pnt = mat < 1.5 || stick; if (pnt) { if (!stick) alb *= (mat < 0.5 ? paint : paint2) * 0.60; else alb *= 0.70; coat = 1.0; r = 0.20; }
	if (mat > 2.5 && mat < 3.5) { coat = 2.4; r = 0.1; alb = vec3(0.012, 0.016, 0.018); }
	alb = mix(alb, A.rgb, A.a); if (A.a > 0.5 && pnt) coat *= 0.55; vec3 glow = mix(vec3(1.0), A.rgb * 1.6, A.a) * B.a;
	bool head = mat > 3.5 && mat < 4.5, tail = mat > 4.5 && mat < 5.5, indl = mat > 5.5 && mat < 6.5, indr = mat > 6.5 && mat < 7.5, rev = mat > 7.5 && mat < 8.5; float blink = step(0.5, fract(g_clock * 1.4));
	if (head) { coat = 1.6; em = vec3(1.0, 0.94, 0.8) * B.a * (bit(li, 0.0) ? 7.0 : 0.0); if (bit(i_tex.w, 6.0)) { em *= 0.0; coat = 0.0; alb *= 0.25; } }
	else if (tail) { coat = 1.1; if (bit(li, 0.0) || bit(li, 1.0)) { alb *= 0.16; coat = 0.45; } em = vec3(1.0, 0.012, 0.004) * B.a * ((bit(li, 0.0) ? 0.95 : 0.0) + (bit(li, 1.0) ? 2.7 : 0.0)); if (bit(i_tex.w, 7.0)) { em *= 0.0; alb *= 0.3; coat = 0.0; } }
	else if (indl || indr) { coat = 1.3; em = vec3(1.0, 0.45, 0.05) * B.a * blink * (bit(li, indl ? 3.0 : 4.0) ? 4.5 : 0.0); }
	else if (rev) { coat = 1.3; em = vec3(1.0, 0.97, 0.9) * B.a * (bit(li, 2.0) ? 3.0 : 0.0); }
	else if (mat > 9.5 && mat < 11.5) { bool red = mat < 10.5; float f = step(0.5, fract(g_clock * 2.6 + (red ? 0.0 : 0.5))) * (0.55 + 0.45 * step(0.5, fract(g_clock * 13.0))); alb = red ? vec3(0.35, 0.01, 0.01) : vec3(0.01, 0.04, 0.40); em = (red ? vec3(1.0, 0.04, 0.02) : vec3(0.05, 0.2, 1.0)) * (bit(li, 5.0) ? f * 9.0 : 0.0); coat = 1.2; }
	else if (mat > 11.5 && mat < 12.5) { em = alb * (bit(li, 6.0) ? 1.6 : 0.05); }
	alb *= mix(0.16, 1.0, line); float dirt = i_state.z * smoothstep(0.95, 0.12, lp.y + ns * 0.35) + i_state.z * 0.25 * ns; if (!head && !tail && mat < 3.5) { alb = mix(alb, vec3(0.13, 0.105, 0.075), clamp(dirt, 0.0, 0.85)); coat *= 1.0 - clamp(dirt * 1.2, 0.0, 0.9); }
	float scr = smoothstep(0.52, 0.75, dmg * 0.75 + ns * 0.45); if (pnt) { alb = mix(alb, vec3(0.20, 0.19, 0.18), scr * 0.75); coat *= 1.0 - scr * 0.8; }
	float bu = i_state.w; if (bu > 0.01) { float k = smoothstep(0.0, 0.7, bu + ns - 0.5); alb = mix(alb, vec3(0.018, 0.016, 0.015) + 0.05 * vec3(0.5, 0.26, 0.14) * step(0.62, ns), k); coat *= 1.0 - k; r = mix(r, 0.95, k); m *= 1.0 - k; em *= 1.0 - k; }
	vec4 L = street_light(wp.xz); vec3 V = normalize(VERTEX); float tn = dot(V, N0); if (tn > -0.10) N0 = normalize(N0 - V * (tn + 0.10)); tn = dot(V, N); if (tn > -0.10) N = normalize(N - V * (tn + 0.10)); vec3 Rv = reflect(V, normalize(mix(N0, N, 0.6))); vec3 Rw = normalize((INV_VIEW_MATRIX * vec4(Rv, 0.0)).xyz); vec3 Nw = (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz; float nv = clamp(dot(-V, N), 0.0, 1.0); float fr = pow(1.0 - nv, 5.0);
	if (pnt) alb *= 0.62 + 0.46 * nv;      // paint is deepest where you look straight into it
	vec3 pc = mat < 0.5 ? paint : paint2; float metal = pnt && !stick ? (0.35 + 0.65 * step(0.30, fract(dot(pc, vec3(37.1, 71.7, 13.3))))) * clamp(coat, 0.0, 1.0) * line : 0.0; flake = (alb * 1.9 + 0.012) * metal; lac = vec2(coat * line, r);      // most paints carry metal flakes, some are plain
	if (coat > 0.01) { vec3 e = street_env(Rw, wp, L.a, pnt ? 1.7 : 0.8); vec3 lmp = street_light(wp.xz + Rw.xz * 7.0).rgb * g_night; e += lmp * smoothstep(0.1, 0.6, Rw.y) * 1.4; em += e * coat * (0.042 + 0.74 * pow(1.0 - nv, 4.4)) * line * mix(0.45, 1.0, ao); }
	if (m > 0.5) { vec3 e = street_env(Rw, wp, L.a, r * 6.0) + street_light(wp.xz + Rw.xz * 5.0).rgb * g_night * 0.8 * max(Rw.y, 0.0); em += alb * e * 0.85 * ao; }
	float wet = g_wet * smoothstep(0.0, 0.6, Nw.y); r = mix(r, r * 0.6, wet); em += alb * lamp_on(L, wp.xz, Nw) * g_night * 0.92 * (0.5 + 0.5 * ao) * (1.0 - m);
	NORMAL = N; ALBEDO = alb * (1.0 - 0.6 * m); ROUGHNESS = r; METALLIC = m * 0.5; SPECULAR = pnt ? 0.5 * coat : 0.4; if (coat > 0.01 || m > 0.5) RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); AO = ao * mix(0.55, 1.0, L.a); AO_LIGHT_AFFECT = 0.35; EMISSION = em; DYN(alb)
}
// The sun on lacquer: a wide glow from the metal flakes in the paint, on top of it the small hard glint of the clear coat
void light() {
	float s_ = ATTENUATION; CALM(s_) s_ *= sunny;
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0); vec3 H = normalize(VIEW + LIGHT); float nh = clamp(dot(NORMAL, H), 0.0, 1.0), vh = clamp(dot(VIEW, H), 0.0, 1.0); vec3 lc = LIGHT_COLOR / PI * s_; DIFFUSE_LIGHT += lc * nl;
	float a2 = max(lac.y * lac.y, 0.002); a2 *= a2; float q = nh * nh * (a2 - 1.0) + 1.0; float gl = a2 / (PI * q * q) * (0.04 + 0.96 * pow(1.0 - vh, 5.0)) * 0.25 / max(vh * vh, 0.10);
	SPECULAR_LIGHT += lc * nl * PI * (flake * pow(nh, 26.0) * 0.45 + gl * max(lac.x, 0.25));
}
