shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;
#include "res://shaders/world.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 wp; varying float em;
varying float sunny;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; em = COLOR.a; if (UV2.x > 0.0) UV.x += UV2.x * floor(mod(INSTANCE_CUSTOM.a + 0.5, max(UV2.y, 1.0))); sunny = cloud_light(wp.xz); }
void fragment() { vec4 t = texture(tex, UV); ALPHA = t.a; ALPHA_SCISSOR_THRESHOLD = 0.45; vec4 L = street_light(wp.xz); ALBEDO = t.rgb; ROUGHNESS = 0.55; AO = mix(0.45, 1.0, L.a); EMISSION = t.rgb * (L.rgb * 1.1 * g_night + em * mix(0.06, 1.7, g_night)); DYN(t.rgb) SHEEN(L.a) }
#define F0 0.040
#include "res://shaders/sunlight.gdshaderinc"
