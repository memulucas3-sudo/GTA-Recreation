shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, world_vertex_coords;
// Blood, scorch marks, tyre tracks, stains: lit like the ground they lie on (lamps at night, the lamplit room indoors, shadows of buildings)
#include "res://shaders/world.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable; varying flat vec3 k; varying vec3 wp;
void vertex() { float c = floor(INSTANCE_CUSTOM.x); UV = (vec2(mod(c, 4.0), floor(c / 4.0)) + clamp(UV, 0.008, 0.992)) * 0.25; k = vec3(INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.z, (c > 3.5 && c < 6.5) || c > 12.5 ? 0.13 : 0.5); wp = VERTEX; VERTEX += (CAMERA_POSITION_WORLD - VERTEX) * 0.007; }          // a little towards the eye along the line of sight: it stays where it is in the picture and the unevenness of the ground no longer bites pieces out of it
void fragment() {
	vec4 t = texture(tex, UV); vec3 a = t.rgb * COLOR.rgb; ALBEDO = a; ALPHA = t.a * COLOR.a; ROUGHNESS = k.x; SPECULAR = k.z; vec2 q = wp.xz - g_inb.xy;
	bool room = wp.y < g_in.w && wp.y > g_ind.z - 0.15 && abs(dot(q, g_inb.zw)) < 1.0 && abs(dot(q, g_ind.xy)) < 1.0; vec4 L = street_light(wp.xz); AO = room ? 0.04 : mix(0.5, 1.0, L.a); if (room) SPECULAR *= 0.25; AO_LIGHT_AFFECT = 0.0; EMISSION = a * k.y;
	if (!room) EMISSION += a * L.rgb * g_night;
	DYN(a)
}
