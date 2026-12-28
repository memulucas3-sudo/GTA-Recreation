shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;
#include "res://shaders/world.gdshaderinc"
#include "res://shaders/sat.gdshaderinc"
instance uniform int hide = 0;      // of the 4 x 4 cells in a square of the wider county: those that are drawn from close by
varying vec3 wp;
varying float sunny;
void vertex() { int c = int(UV2.x + 0.5); if (((hide >> ((c % 4) + 4 * ((c / 32) % 4))) & 1) == 1) VERTEX = vec3(0.0, -900.0, 0.0); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sunny = cloud_light(wp.xz); }
void fragment() { vec3 c = sat_map(wp.xz, max(length(dFdx(wp.xz)), length(dFdy(wp.xz)))); vec4 L = street_light(wp.xz); ALBEDO = c * mix(0.85, 1.12, texture(g_noise, wp.xz * 0.02).r); ROUGHNESS = 1.0; AO = mix(0.5, 1.0, L.a); AO_LIGHT_AFFECT = 0.2; EMISSION = c * L.rgb * g_night * 1.05; RADIANCE = vec4(0.0, 0.0, 0.0, 1.0); DYN(c) }
#define MATT
#include "res://shaders/sunlight.gdshaderinc"
