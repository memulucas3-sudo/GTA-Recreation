// The land from above: colour of the ground at a place, for far ground and for grass. After world.gdshaderinc.
global uniform sampler2D g_sat : source_color, filter_linear_mipmap, repeat_disable;
global uniform sampler2D g_sat2 : source_color, filter_linear_mipmap, repeat_disable;
vec3 sat_map(vec2 p, float metres) { if (home(p)) return textureLod(g_sat, p / WORLD + 0.5, max(log2(metres / 1.5), 0.0)).rgb; return textureLod(g_sat2, county_uv(p), max(log2(metres / 3.0), 0.0)).rgb; }
