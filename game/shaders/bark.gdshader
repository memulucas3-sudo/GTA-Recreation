shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/plant.gdshaderinc"
uniform sampler2DArray ta : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_enable;
varying vec3 wp; varying vec4 col; varying flat float layer; varying float hy;
varying float sunny;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float h = h21(o.xz * 1.37 + 3.1); vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 d = plant_wind(VERTEX, w, o, 0.0, h, TIME); hy = w.y - o.y;
	VERTEX += (inverse(mat3(MODEL_MATRIX)) * d); wp = w + d; col = COLOR; layer = floor(UV2.x + 0.5);
	sunny = cloud_light(wp.xz);
}
void fragment() {
	vec4 A = texture(ta, vec3(UV, layer)); vec4 B = texture(tb, vec3(UV, layer)); vec2 nxy = B.xy * 2.0 - 1.0; mat3 F = frame(normalize(NORMAL), VERTEX, UV); NORMAL = normalize(F * vec3(nxy.x, -nxy.y, sqrt(max(0.05, 1.0 - dot(nxy, nxy)))));
	vec3 alb = A.rgb * col.rgb * mix(1.0, 0.62, g_wet); alb *= 1.0 / (1.0 + 0.95 * max(dot(alb, vec3(0.3, 0.6, 0.1)) - 0.22, 0.0) / 0.4); vec4 L = street_light(wp.xz); ALBEDO = alb; ROUGHNESS = mix(B.z, 0.5, g_wet); SPECULAR = 0.25; AO = col.a * (0.5 + 0.5 * A.a) * mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.3; EMISSION = alb * lamp_on(L, wp.xz, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) * g_night * exp(-max(hy - 4.0, 0.0) * 0.24) * 0.62; DYN(alb) SHEEN(L.a)
}
#define F0 0.010
#include "res://shaders/sunlight.gdshaderinc"
