shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
// Boats under sail, ferries and airliners seen from afar: vertex colours only; COLOR.a > 0.5 glows at night
#include "res://shaders/world.gdshaderinc"
instance uniform vec4 i_blink = vec4(0.0);
varying vec3 wp; varying vec4 c;
void vertex() { c = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() { vec3 a = c.rgb * c.rgb; ALBEDO = a; ROUGHNESS = 0.7; NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL); BACKLIGHT = a * 0.35; float on = i_blink.x > 0.5 ? step(0.86, fract(g_clock * 0.9 + i_blink.y)) + 0.06 : 1.0; EMISSION = c.a > 0.5 ? a * mix(0.2, 5.0, g_night) * on : vec3(0.0); RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); }
