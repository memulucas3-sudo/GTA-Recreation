shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Never seen itself: the light bodies that throw a person's shadow (people/rig.gd).
void fragment() { ALBEDO = vec3(0.0); }
