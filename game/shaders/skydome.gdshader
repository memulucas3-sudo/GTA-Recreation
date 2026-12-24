shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, fog_disabled, shadows_disabled, ambient_light_disabled;
// Hand-tuned atmosphere: gradient, sun and moon, drifting cloud sheets, stars. Drawn on a dome that follows the camera.
uniform vec3 sun_dir = vec3(0.3, 0.6, 0.2); uniform vec3 moon_dir = vec3(-0.3, 0.5, 0.2); uniform vec3 zenith : source_color; uniform vec3 horizon : source_color; uniform vec3 sun_col : source_color; uniform vec3 cloud_lit : source_color; uniform vec3 cloud_dark : source_color; uniform float cover = 0.45; uniform float stars = 0.0; uniform float clouds_t = 0.0; uniform float flash = 0.0;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 dir;
void vertex() { dir = normalize(VERTEX); POSITION = PROJECTION_MATRIX * VIEW_MATRIX * MODEL_MATRIX * vec4(VERTEX, 1.0); POSITION.z = POSITION.w * 0.000001; }
float dens(vec2 p) { return texture(noise, p).r * 0.62 + texture(noise, p * 2.7 + 0.13).g * 0.27 + texture(noise, p * 7.3 + clouds_t * 0.3).b * 0.11; }
void fragment() {
	vec3 d = normalize(dir); float h = max(d.y, 0.0); float sd = max(dot(d, sun_dir), 0.0); float k = pow(clamp(h * 1.25, 0.0, 1.0), 0.46); vec3 mid = zenith * 1.45 + vec3(0.010, 0.026, 0.030) * sun_col.b * (1.0 - stars);   // a clear blue between the haze and the zenith, not the grey the two would mix to
	vec3 c = mix(mix(horizon, mid, smoothstep(0.02, 0.86, k)), zenith, smoothstep(0.45, 1.0, k));
	c += sun_col * (pow(sd, 6.0) * 0.12 * (1.0 - h) + pow(sd, 48.0) * 0.28); float disk = smoothstep(0.99955, 0.9998, sd); float md = max(dot(d, moon_dir), 0.0);
	float st = 0.0; if (stars > 0.01 && d.y > 0.0) { vec2 g = d.xz / (0.35 + d.y) * 150.0; vec2 i = floor(g); float r = fract(sin(dot(i, vec2(12.9898, 78.233))) * 43758.5453); vec2 of = vec2(fract(r * 91.7), fract(r * 57.3)) * 0.6 + 0.2; st = step(0.975, r) * smoothstep(0.17, 0.0, length(fract(g) - of)) * stars * smoothstep(0.05, 0.6, h) * (0.15 + 0.75 * fract(r * 313.0)); }
	vec3 mo = vec3(0.85, 0.9, 1.0) * (smoothstep(0.9994, 0.99965, md) + pow(md, 220.0) * 0.10) * stars;
	float a = 0.0;
	if (d.y > 0.015) {
		vec2 p = d.xz / (d.y + 0.16) * 0.085 + vec2(clouds_t, clouds_t * 0.37); float n = dens(p); float th = mix(0.66, 0.34, cover); a = smoothstep(th, th + 0.2, n) * smoothstep(0.015, 0.16, d.y);
		float s = dens(p + sun_dir.xz * 0.014); float lit = clamp(0.62 + (n - s) * 3.2, 0.0, 1.0); vec3 cc = mix(cloud_dark, cloud_lit, lit) + sun_col * pow(sd, 10.0) * 0.5 * (1.0 - a * 0.7); c = mix(c + sun_col * disk * 9.0 + st + mo, cc, a * 0.94);
	} else c += sun_col * disk * 9.0 * step(0.0, d.y);
	c = mix(c, horizon * 0.82, smoothstep(0.0, -0.25, d.y)); ALBEDO = c + vec3(0.5, 0.55, 0.7) * flash * (0.3 + a);
}
