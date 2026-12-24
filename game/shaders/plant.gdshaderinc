// Wind shared by bark, leaves and their shadows so a tree moves as one piece.
vec3 plant_wind(vec3 v, vec3 w, vec3 o, float flutter, float h, float t) {
	float ws = g_wind.z; float y = max(v.y, 0.0); float gust = 0.55 + 0.45 * sin(dot(o.xz, g_wind.xy) * 0.05 - t * 0.8 + h * 1.5) * sin(t * 0.31 + o.x * 0.013);
	float bend = ws * gust * y * y / (y + 9.0) * 0.03; vec3 p = vec3(g_wind.x, 0.0, g_wind.y) * bend * (0.75 + 0.35 * sin(t * 1.7 + h * 6.28));
	float f = flutter * (0.35 + 0.65 * gust) * (0.4 + ws); p += vec3(sin(t * 3.1 + w.x * 1.9 + w.y * 0.7), sin(t * 4.3 + w.z * 2.3 + w.x) * 0.6, cos(t * 3.7 + w.z * 1.7 + w.y)) * f * 0.03; return p;
}
