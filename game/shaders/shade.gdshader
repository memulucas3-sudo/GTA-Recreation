shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Never seen itself: the light bodies that throw a person's shadow (people/rig.gd).
// They are coarser than what one sees, so they lie a finger's breadth inside it: else their flat faces stick out here and there and throw hard patches of shade on the very head or back they belong to.
const float IN = 0.011;
void vertex() { VERTEX -= NORMAL * IN; }
void fragment() { ALBEDO = vec3(0.0); }
