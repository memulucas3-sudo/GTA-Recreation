shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
// Everybody in the street: one array of sheets (ta = colour as a share of the wearer's own colours, 0.5 = just that; tb = relief along u and v, light that reaches it, gloss).
// UV2.x = layer * 8 + which colour + size of the sheet in metres / 4, UV2.y = kind of surface + 0.05 * which weave (cloth only)
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/person.gdshaderinc"
global uniform vec4 g_sky; global uniform vec4 g_zen;
varying flat float weave; varying flat float dens; varying vec3 soft_n; varying float occ; varying float skin; varying float fur; varying vec3 lie;
const vec3 DARK = vec3(0.0110, 0.0098, 0.0090); const vec2 EYE = vec2(0.3672, 0.9219);          // middle of the eye on every head's sheet
void vertex() {
	PERSON_VERTEX
	float side = fract(UV2.x + 0.002) * 4.0; weave = floor(fract(UV2.y + 0.002) * 20.0 + 0.3); if (kind > 5.5) { vc = COLOR.rgb; weave = 6.0; }
	dens = (kind < 0.5 || kind > 5.5) && side > 0.05 && distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD) < 9.0 ? side / (weave == 2.0 ? 0.050 : (weave == 6.0 ? 0.024 : 0.040)) : 0.0;
}
void fragment() {
	vec4 A = texture(ta, vec3(UV, layer)), B = texture(tb, vec3(UV, layer)); vec2 nxy = B.xy * 2.0 - 1.0; vec3 N0 = normalize(NORMAL), V = normalize(-VERTEX); mat3 F = frame(N0, VERTEX, UV); float a = B.z * ao, r = B.w, sp = 0.35, bri = 1.0;
	if (dens > 0.0) { vec4 D = texture(tf, vec3(UV * dens, weave)); nxy += (D.xy * 2.0 - 1.0) * 0.75; bri = 0.76 + 0.48 * D.b; r = clamp(r + (D.a - 0.5) * 0.28, 0.08, 1.0); }          // near the camera one sees the threads
	vec3 N = normalize(F * vec3(nxy, sqrt(max(0.1, 1.0 - min(dot(nxy, nxy), 0.9))))); float nv = clamp(dot(N, V), 0.0, 1.0); vec3 alb, em = vec3(0.0); skin = 0.0; fur = 0.0; lie = F[1];
	if (kind < 0.5) { alb = mix(A.rgb, A.rgb * tint * 4.66, A.a) * vc * bri; sp = 0.26; }
	else if (kind < 1.5) { alb = mix(tint * A.rgb * 4.66, i_hair.rgb * (0.7 + 0.6 * A.g), A.a); sp = 0.38; skin = 1.0 - A.a; }
	else if (kind < 2.5) { alb = tint * (0.55 + 0.9 * A.g) * vc; sp = 0.5; }
	else if (kind < 3.5) { alb = A.rgb * 0.9; r = 0.10; sp = 0.6; vec3 h = normalize(V + normalize((VIEW_MATRIX * vec4(0.35, 0.75, 0.55, 0.0)).xyz)); em += vec3(0.5) * pow(max(dot(N0, h), 0.0), 220.0); }
	else if (kind < 4.5) { alb = A.rgb * vc * mix(vec3(1.0), tint * 4.66, A.a); }
	else if (kind < 5.5) { alb = A.rgb * vc; em += alb * 1.5 * max(g_night, 0.15); }
	else if (kind < 6.5) {          // photographed skin with the body of hair painted on it, both as a share of the wearer's own colours
		fur = 1.0 - smoothstep(0.02, 0.26, A.a); skin = 1.0 - fur; alb = A.rgb * mix(i_skin.rgb, max(i_hair.rgb, DARK), fur) * 4.66 * (0.58 + 0.42 * bri); sp = 0.36 * skin; vec2 way = vc.gb * 2.0 - 1.0; lie = normalize(F[0] * way.x + F[1] * way.y + N0 * 0.001);
	} else {          // the eye: the iris follows the gaze and lies behind the cornea, the bright sky is mirrored in it
		vec2 c = UV - EYE - vec2(i_gaze.x, -i_gaze.y) * 0.0603; float q = length(c); c -= vec2(dot(V, F[0]), dot(V, F[1])) * 0.0050 * smoothstep(0.0273, 0.0178, q); vec3 ir = texture(ta, vec3(EYE + clamp(c, vec2(-0.0718), vec2(0.0718)), layer)).rgb; N = N0; nv = clamp(dot(N, V), 0.0, 1.0); a = ao; alb = ir * mix(0.35, 1.0, ao) * mix(1.30, 0.84, smoothstep(0.0214, 0.0273, q)); r = 0.12; sp = 0.5;
		vec3 rv = reflect(-V, N), rw = (INV_VIEW_MATRIX * vec4(rv, 0.0)).xyz; em += (indoors(wp) ? room_gloss(rw) + g_in.rgb * 14.0 * smoothstep(0.62, 0.70, rw.y) * smoothstep(0.90, 0.80, rw.y) : hemi(rw)) * (0.02 + 0.4 * pow(1.0 - nv, 5.0)) * ao; em += (smoothstep(0.978, 0.990, dot(rv, vec3(-0.27, 0.36, 0.893))) * 0.80 + 0.10 * smoothstep(0.975, 0.992, dot(rv, vec3(0.34, -0.16, 0.927)))) * mix(g_au.rgb * 0.55 + 0.10, vec3(0.30, 0.28, 0.26), g_night) * mix(0.55, 1.0, ao);
	}
	alb = min(alb, vec3(0.86)); if (kind < 2.5 || (kind > 3.5 && kind < 6.5)) { vec3 dry = alb; alb = gore(alb, rest, max(skin, fur), r, sp); alb = mix(alb, min(alb, dry * 0.45 + vec3(0.019, 0.0011, 0.0010)), fur); }          // hair soaks it up: dark and wet, no bright spots
	 alb = mix(alb, vec3(0.02, 0.018, 0.016), i_fx.z * 0.92); alb *= 1.0 - 0.35 * i_fx.x * (1.0 - skin) * step(kind, 6.5); r = mix(r, r * 0.5, i_fx.x);
	vec4 L = street_light(wp.xz); vec3 nw = (INV_VIEW_MATRIX * vec4(N, 0.0)).xyz;
	// lamps light a person from above, the ground and the shop fronts throw some of it back, and the edge of the figure catches the glow of the street behind
	em += alb * lamp_on(L, wp.xz, nw) * g_night * (0.45 + 0.55 * a); em += (alb * 0.7 + 0.018) * (L.rgb * 0.55 + vec3(0.050, 0.062, 0.095)) * g_night * pow(1.0 - nv, 3.0) * (0.55 + 0.45 * nw.y) * a; em += alb * i_fx.w;
	if (kind < 1.5 || (kind > 5.5 && kind < 6.5)) em += (1.0 - fur) * (alb * mix(0.70, 0.45, skin) + mix(0.010, alb.r * 0.05, skin)) * hemi(nw) * pow(1.0 - nv, 3.0) * a * a * 0.50 * smoothstep(-0.45, 0.35, nw.y) * (1.0 - i_fx.z);          // loose fibres and the down on skin stand off the edge and shine
	if (fur > 0.01) {          // painted hair shines like the locks that lie over it (strands.gdshader)
		vec3 h = normalize(normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz) + V); float g = clamp(dot(alb, vec3(0.3, 0.5, 0.2)) / dot(max(i_hair.rgb, DARK), vec3(0.3, 0.5, 0.2)) * 1.25, 0.25, 1.5); lie = normalize(lie + N * (g - 0.75) * 0.34); float th = dot(lie, h), s1 = pow(max(1.0 - th * th, 0.0), 22.0) * g * g, fr = pow(1.0 - nv, 3.0); vec3 tone = alb / max(g, 0.3);
		vec3 env = mix(g_zen.rgb, L.rgb * 1.2, g_night) * mix(0.6, 1.0, L.a), round_ = mix(mix(g_sky.rgb, g_zen.rgb, 0.18) * vec3(1.06, 1.0, 0.92), L.rgb * 0.8 + vec3(0.05), g_night) * mix(0.45, 1.0, L.a); if (indoors(wp)) { env = g_in.rgb * 1.2; round_ = g_in.rgb * 0.42; } em += fur * ((tone * 0.9 + 0.006) * env * s1 * 0.30 * a + round_ * (tone * 0.70 + 0.014) * (0.55 + 2.2 * fr) * g * mix(0.30, 1.0, a) * (1.0 - 0.8 * i_fx.z)); a = a * mix(1.0, mix(0.45, 1.0, clamp(g * g, 0.0, 1.0)), fur);
	}
	soft_n = normalize(mix(N, N0, 0.70)); occ = a; NORMAL = N; ALBEDO = alb; ROUGHNESS = r; SPECULAR = sp; AO = a * mix(0.6, 1.0, L.a); AO_LIGHT_AFFECT = 0.0; EMISSION = em; DYN(alb * a) SHEEN(L.a * a * mix(0.30, 1.0, smoothstep(-0.55, 0.25, (INV_VIEW_MATRIX * vec4(reflect(-V, N), 0.0)).y)))          // what mirrors the ground or the own shirt mirrors no sky
}
float ggx(float nh, float a) { float a2 = a * a; float d = nh * nh * (a2 - 1.0) + 1.0; return a2 / (PI * d * d); }
float strand(vec3 T, vec3 V, vec3 L, float p) { vec3 h = normalize(L + V); float d = dot(T, h); return smoothstep(-1.0, 0.0, d) * pow(max(1.0 - d * d, 0.0), p); }
// cloth lets a little light round the edge; under skin red travels further than green and blue
void light() {
	float s_ = ATTENUATION; CALM(s_) s_ *= sunny;
	float nl = dot(NORMAL, LIGHT), ns = dot(soft_n, LIGHT); vec3 w = mix(vec3(0.10), vec3(0.12, 0.045, 0.025), skin), k = mix(vec3(nl), vec3(mix(nl, ns, 0.70), mix(nl, ns, 0.36), mix(nl, ns, 0.20)), skin); vec3 d = clamp((k + w) / ((1.0 + w) * (1.0 + w)), 0.0, 1.0);
	if (fur > 0.01) { float q = clamp((nl + 0.40) / 1.40, 0.0, 1.0); d = mix(d, vec3(q * q), fur); }
	float o = mix(1.0, occ, 0.50); DIFFUSE_LIGHT += LIGHT_COLOR * s_ * d * vec3(mix(o, sqrt(o), skin), o, o) / PI;
	vec3 H = normalize(LIGHT + VIEW); float nh = max(dot(NORMAL, H), 0.0), lh = max(dot(LIGHT, H), 0.0); float a = ROUGHNESS * ROUGHNESS, f0 = 0.08 * SPECULAR_AMOUNT; float f = f0 + (1.0 - f0) * pow(1.0 - lh, 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * s_ * clamp(nl, 0.0, 1.0) * occ * f * (1.0 - fur) * ggx(nh, max(a, 0.012)) / max(4.0 * lh * lh * (ROUGHNESS + 0.5), 0.05);
	if (fur > 0.01) { vec3 T1 = normalize(lie + NORMAL * 0.10), T2 = normalize(lie - NORMAL * 0.16); float q = clamp(nl * 2.0 + 0.30, 0.0, 1.0) * occ * fur; SPECULAR_LIGHT += LIGHT_COLOR * s_ * q * (strand(T1, VIEW, LIGHT, 60.0) * (ALBEDO * 0.24 + 0.0070) + strand(T2, VIEW, LIGHT, 11.0) * (ALBEDO * mix(0.60, 0.20, smoothstep(0.015, 0.10, ALBEDO.r)) + 0.0014)); }
}
