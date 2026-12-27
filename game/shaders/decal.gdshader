shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 wp;
varying float sunny;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sunny = cloud_light(wp.xz); }
void fragment() {      // road paint: driven over, dusty, never quite white
	vec4 t = texture(tex, UV); vec4 L = street_light(wp.xz); vec3 c = t.rgb * COLOR.rgb; float g = dot(c, vec3(0.30, 0.59, 0.11)); vec2 wn = texture(g_noise, wp.xz * 0.37).rb; ALBEDO = mix(vec3(g), c, 0.80) * mix(0.86, 0.66, smoothstep(0.35, 0.75, wn.x)) * (0.90 + 0.20 * wn.y); ALPHA = t.a * COLOR.a; ROUGHNESS = mix(mix(0.50, 0.82, smoothstep(0.012, 0.07, g)), 0.30, g_wet); SPECULAR = 0.4;
	AO = mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.15; EMISSION = ALBEDO * L.rgb * g_night * 1.0; DYN(ALBEDO) SHEEN(L.a)
}
#define F0 0.026
#include "res://shaders/sunlight.gdshaderinc"
