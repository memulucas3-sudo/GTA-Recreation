shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp;
varying float sunny;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sunny = cloud_light(wp.xz); }
void fragment() { vec4 t = texture(tex, UV); ALPHA = t.a; ALPHA_SCISSOR_THRESHOLD = 0.3; vec4 L = street_light(wp.xz); ALBEDO = t.rgb; ROUGHNESS = 0.45; METALLIC = 0.3; AO = mix(0.5, 1.0, L.a); EMISSION = t.rgb * L.rgb * g_night; DYN(t.rgb) SHEEN(L.a) }
#include "res://shaders/sunlight.gdshaderinc"
