shader_type canvas_item;
uniform vec4 box; uniform float cut = 18.0; varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() { vec2 p = wp - box.xy; vec2 q = abs(p) - box.zw; float d = max(max(q.x, q.y), max(p.x - p.y, p.y - p.x) * 0.7071 - (box.z + box.w - cut) * 0.7071); COLOR.a *= clamp(0.5 - d, 0.0, 1.0); }
