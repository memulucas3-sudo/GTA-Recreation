// The land from above: colour of the ground at a place, for far ground and for grass. After world.gdshaderinc.
global uniform sampler2D g_sat : source_color, filter_linear_mipmap, repeat_disable;
global uniform sampler2D g_sat2 : source_color, filter_linear_mipmap, repeat_disable;
const vec3 LITTER = vec3(0.072, 0.066, 0.036);      // the map shows the crowns of trees; what lies under them is never darker than this
vec3 sat_map(vec2 p, float metres) { if (home(p)) return textureLod(g_sat, p / WORLD + 0.5, max(log2(metres / 1.5), 0.0)).rgb; return textureLod(g_sat2, county_uv(p), max(log2(metres / 3.0), 0.0)).rgb; }
// where stones lie on the floor of the desert, and where it is bare sand
float gravel(vec2 p) { return smoothstep(0.40, 0.54, texture(g_noise, p * 0.0083).b * 0.7 + texture(g_noise, p * 0.037).r * 0.3); }
