// How the sun (or the moon) lights whatever stands in the world. The engine's own rules, with two things put right:
// - it looks a few places of the shadow map up and turns them by another angle in every pixel, which leaves a pattern of dots: the mean over blocks of 2 x 2 pixels takes it away
// - clouds drift over the land and throw their shade (sunny, from cloud_light in the vertex stage)
// MATT = no gloss at all, LEAFY = lets light through (BACKLIGHT), F0 = how much a surface without metal mirrors when one looks straight at it
// EDGE = how much more it mirrors against the light: full for asphalt, glass and paint, hardly at all for leaves and soil, whose own roughness hides the glancing rays
#ifndef EDGE
#define EDGE 1.0
#endif
#ifndef F0
#define F0 0.028
#endif
void light() {
	float s = ATTENUATION; CALM(s) s *= sunny; float nl = max(dot(NORMAL, LIGHT), 0.0); vec3 c = LIGHT_COLOR * s;
#ifdef LEAFY
	DIFFUSE_LIGHT += c * (nl + (1.0 - nl) * BACKLIGHT) / PI;
#else
	DIFFUSE_LIGHT += c * (nl / PI);
#endif
#ifndef MATT
	vec3 h = normalize(VIEW + LIGHT); float nh = max(dot(NORMAL, h), 0.0), lh = max(dot(LIGHT, h), 0.0); float a = max(ROUGHNESS * ROUGHNESS, 0.012); a *= a; float q = nh * nh * (a - 1.0) + 1.0; vec3 f = mix(vec3(F0), ALBEDO, METALLIC); f += (1.0 - f) * pow(1.0 - lh, 5.0) * EDGE;
	SPECULAR_LIGHT += c * f * (nl * min(a / (PI * q * q), 60.0) / max(4.0 * lh * lh * (ROUGHNESS + 0.5), 0.05));
#endif
}
