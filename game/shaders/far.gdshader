shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
#include "res://shaders/world.gdshaderinc"
global uniform sampler2D g_sat : source_color, filter_linear_mipmap, repeat_disable;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() { vec2 uv = wp.xz / WORLD + 0.5; vec3 c = texture(g_sat, uv).rgb; vec4 L = street_light(wp.xz); ALBEDO = c * mix(0.85, 1.12, texture(g_noise, wp.xz * 0.02).r); ROUGHNESS = 1.0; AO = mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.2; EMISSION = c * L.rgb * g_night * 1.05; DYN(c) }
