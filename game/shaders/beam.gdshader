shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Two soft pools of light in front of a car, laid flat on the road.
varying vec4 c; void vertex() { c = COLOR; }
void fragment() { vec2 q = vec2(UV.x * 2.0 - 1.0, UV.y); float w = 0.10 + q.y * 0.42; float a = (q.x - 0.34) / w, b = (q.x + 0.34) / w; float k = (exp(-a * a * 1.6) + exp(-b * b * 1.6)) * smoothstep(0.0, 0.10, q.y) * pow(1.0 - q.y, 1.5) * (1.0 - smoothstep(0.75, 1.0, abs(q.x))); ALBEDO = c.rgb * k * 0.30 * c.a; ALPHA = 1.0; }
