shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, diffuse_lambert, specular_schlick_ggx, shadows_disabled;
#include "res://shaders/world.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 t = texture(tex, UV); vec4 L = street_light(wp.xz); ALBEDO = t.rgb * COLOR.rgb; ALPHA = t.a * COLOR.a; ROUGHNESS = mix(0.8, 0.35, g_wet); SPECULAR = 0.4;
	AO = mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.15; EMISSION = ALBEDO * L.rgb * g_night * 1.0; DYN(ALBEDO)
}
