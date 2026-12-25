shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable; varying flat vec3 k;
void vertex() { float c = INSTANCE_CUSTOM.x; UV = (vec2(mod(c, 4.0), floor(c / 4.0)) + clamp(UV, 0.008, 0.992)) * 0.25; k = vec3(INSTANCE_CUSTOM.y, INSTANCE_CUSTOM.z, (c > 3.5 && c < 6.5) || c > 12.5 ? 0.13 : 0.5); }
void fragment() { vec4 t = texture(tex, UV); ALBEDO = t.rgb * COLOR.rgb; ALPHA = t.a * COLOR.a; ROUGHNESS = k.x; SPECULAR = k.z; EMISSION = t.rgb * COLOR.rgb * k.y; }
