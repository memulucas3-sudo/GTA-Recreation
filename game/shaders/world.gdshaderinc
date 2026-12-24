// Shared by every world surface: baked street lighting, sky visibility, wetness.
global uniform sampler2D g_lamp : filter_linear, repeat_disable;
global uniform sampler2D g_noise : filter_linear_mipmap, repeat_enable;
global uniform float g_night;
global uniform float g_wet;
global uniform float g_clock;
global uniform vec4 g_wind;
const float WORLD = 3072.0;
vec4 street_light(vec2 xz) { vec4 l = textureLod(g_lamp, xz / WORLD + 0.5, 0.0); l.rgb *= l.rgb * 1.6; float m = max(l.r, max(l.g, l.b)); l.rgb *= smoothstep(0.0, 1.15, m) * 0.95; return l; }
mat3 frame(vec3 N, vec3 p, vec2 uv) {
	vec3 dp1 = dFdx(p), dp2 = dFdy(p); vec2 d1 = dFdx(uv), d2 = dFdy(uv);
	vec3 a = cross(dp2, N), b = cross(N, dp1); vec3 T = a * d1.x + b * d2.x; vec3 B = a * d1.y + b * d2.y;
	float m = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12)) * (dot(cross(dp1, dp2), p) > 0.0 ? -1.0 : 1.0); return mat3(T * m, B * m, N);   // the sign makes u and v point the true way whatever the renderer's screen direction
}
float h11(float p) { p = fract(p * 0.1031); p *= p + 33.33; p *= p + p; return fract(p); }
float h21(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
