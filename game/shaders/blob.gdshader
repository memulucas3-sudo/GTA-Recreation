shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Soft contact shadow under cars and people. INSTANCE_CUSTOM: half size of the solid core as a share of the quad (x, z), quad size in metres.
varying flat vec4 k; varying flat float al;
void vertex() { k = INSTANCE_CUSTOM; al = COLOR.a; }
void fragment() { vec2 p = abs(UV - 0.5) * 2.0 * k.zw * 0.5; vec2 q = max(p - k.xy, 0.0); vec2 soft = max(k.zw * 0.5 - k.xy, vec2(0.01)); float d = length(q / soft); float a = 1.0 - smoothstep(0.0, 1.0, d); ALBEDO = vec3(0.0); ALPHA = a * a * al; }
