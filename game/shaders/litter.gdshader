shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
// Paper and leaves on the wind. INSTANCE_CUSTOM.x = cell of drift.png (4 x 2), y = how much it curls, z = tint
#include "res://shaders/world.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
varying vec3 wp; varying flat float tint;
varying float sunny;
void vertex() { vec4 k = INSTANCE_CUSTOM; float c = floor(k.x + 0.5); vec2 q = UV - 0.5; VERTEX.y += (q.x * q.x - 0.08) * k.y + q.x * q.y * k.y * 0.7; NORMAL = normalize(vec3(-(2.0 * q.x + q.y * 0.7) * k.y, 1.0, -q.x * 0.7 * k.y)); UV = (vec2(mod(c, 4.0), floor(c / 4.0)) + UV) * vec2(0.25, 0.5); tint = k.z; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sunny = cloud_light(wp.xz); }
void fragment() { vec4 A = texture(tex, UV); ALPHA = A.a; ALPHA_SCISSOR_THRESHOLD = 0.45; vec3 a = A.rgb * tint * mix(1.0, 0.7, g_wet); vec4 L = street_light(wp.xz); ALBEDO = a; ROUGHNESS = 0.9; NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL); EMISSION = a * L.rgb * g_night * 0.9; RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); DYN(a) }
#define MATT
#include "res://shaders/sunlight.gdshaderinc"
