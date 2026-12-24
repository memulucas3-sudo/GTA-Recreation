shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
// Moths round a lamp and fireflies: soft points of light. COLOR = colour and strength
varying vec4 c;
void vertex() { c = COLOR; MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); VERTEX *= length(MODEL_MATRIX[0].xyz); }
void fragment() { float d = length(UV - 0.5) * 2.0; float a = smoothstep(1.0, 0.0, d); ALBEDO = c.rgb * a * a * c.a; }
