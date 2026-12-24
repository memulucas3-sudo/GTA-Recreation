shader_type spatial;
render_mode unshaded, cull_disabled;
// Used only offline to photograph trees for their distant billboards. mode 0 = colour, 1 = normal and occlusion.
uniform sampler2D la : source_color, filter_linear_mipmap; uniform sampler2D lb : filter_linear_mipmap; uniform sampler2DArray ba : source_color, filter_linear_mipmap, repeat_enable;
uniform int mode = 0; uniform bool leaf = true;
varying vec4 c; varying flat float layer;
vec3 unsrgb(vec3 v) { return mix(v / 12.92, pow((v + 0.055) / 1.055, vec3(2.4)), step(0.04045, v)); }
void vertex() { c = COLOR; layer = floor(UV2.x + 0.5); }
void fragment() {
	vec4 A = leaf ? texture(la, UV) : texture(ba, vec3(UV, layer)); if (leaf) { ALPHA = A.a; ALPHA_SCISSOR_THRESHOLD = 0.4; }
	vec3 N = normalize(FRONT_FACING ? NORMAL : -NORMAL); vec3 alb = A.rgb * c.rgb * (leaf ? 1.25 : 1.0);
	ALBEDO = mode == 0 ? alb : unsrgb(vec3(N.xy * 0.5 + 0.5, c.a));
}
