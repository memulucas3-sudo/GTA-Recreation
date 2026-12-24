// Vehicle vertices know their moving part (door, lid, wheel...) and its hinge; dents push panels in.
instance uniform vec4 i_paint : source_color = vec4(0.35, 0.04, 0.03, 1.0);
instance uniform vec4 i_paint2 : source_color = vec4(0.75, 0.74, 0.7, 1.0);
instance uniform vec4 i_wheel = vec4(0.0);      // steer, front spin, rear spin, 1 = paint comes from instance custom
instance uniform vec4 i_susp = vec4(0.0);
instance uniform vec4 i_door = vec4(0.0);       // open angle FL FR RL RR
instance uniform vec4 i_lid = vec4(0.0);        // bonnet, boot, front bumper droop, rear bumper droop
instance uniform vec4 i_state = vec4(0.0, 0.0, 0.15, 0.0);  // lights bits, missing-parts bits, dirt, burnt
instance uniform vec4 i_tex = vec4(0.0, 0.0, -1.0, 0.0);    // overlay layer, detail layer, only-this-part, broken glass bits
instance uniform vec4 i_d0 = vec4(0.0); instance uniform vec4 i_d1 = vec4(0.0); instance uniform vec4 i_d2 = vec4(0.0); instance uniform vec4 i_d3 = vec4(0.0); instance uniform vec4 i_d4 = vec4(0.0); instance uniform vec4 i_d5 = vec4(0.0);
vec2 rot2(vec2 v, float a) { float c = cos(a), s = sin(a); return vec2(v.x * c - v.y * s, v.x * s + v.y * c); }
float n3(vec3 p) { return sin(p.x * 11.0 + 1.7 * sin(p.z * 7.0)) * sin(p.y * 13.0 + 1.3 * sin(p.x * 5.0)) * sin(p.z * 9.0 + p.y * 4.0); }
void dent(vec4 d, inout vec3 v, inout vec3 n, inout float dmg) {
	if (d.w <= 0.001) return; vec3 q = v - d.xyz; float r = 0.42 + d.w * 0.75; float k = smoothstep(r, 0.0, length(q)); vec3 dir = normalize(vec3(-d.x, (0.55 - d.y) * 0.4, -d.z * 0.55) + 1e-4); float c = n3(v * 1.35);
	v += dir * d.w * k * (0.75 + 0.55 * c); n = normalize(n + k * min(d.w * 3.2, 1.0) * vec3(n3(v.yzx * 1.6), n3(v.zxy * 1.7), n3(v * 1.9)) * 0.9); dmg = max(dmg, k * min(d.w * 4.0, 1.0));
}
bool bit(float mask, float i) { return mod(floor(mask / exp2(i)), 2.0) > 0.5; }
float car_vertex(inout vec3 v, inout vec3 n, vec4 cu, float part) {
	vec3 o = cu.xyz; float dmg = 0.0;
	if ((i_tex.z > -0.5 && abs(part - i_tex.z) > 0.1) || (i_tex.z < -0.5 && bit(i_state.y, part))) { v = vec3(0.0, 0.5, 0.0); return 0.0; }
	if (part > 8.5 && part < 12.5) {
		int k = int(part - 8.5); vec3 p = v - o; bool fr = k < 2; float sp = fr ? i_wheel.y : i_wheel.z; p.yz = rot2(p.yz, sp); n.yz = rot2(n.yz, sp); if (fr) { p.zx = rot2(p.zx, i_wheel.x); n.zx = rot2(n.zx, i_wheel.x); } v = p + o + vec3(0.0, i_susp[k], 0.0); return 0.0;
	}
	if (part > 12.5) { v -= o; float a = i_wheel.x; v.zx = rot2(v.zx, a); n.zx = rot2(n.zx, a); v += o; }
	dent(i_d0, v, n, dmg); dent(i_d1, v, n, dmg); dent(i_d2, v, n, dmg); dent(i_d3, v, n, dmg); dent(i_d4, v, n, dmg); dent(i_d5, v, n, dmg);
	if (part > 0.5 && part < 4.5) { int k = int(part - 0.5); float a = i_door[k] * (k == 0 || k == 2 ? -1.0 : 1.0); v -= o; v.zx = rot2(v.zx, a); n.zx = rot2(n.zx, a); v += o; }
	else if (part > 4.5 && part < 6.5) { float a = part < 5.5 ? -i_lid.x : i_lid.y; v -= o; v.yz = rot2(v.yz, a); n.yz = rot2(n.yz, a); v += o; }
	else if (part > 6.5 && part < 8.5) { float a = part < 7.5 ? i_lid.z : i_lid.w; v -= o; v.xy = rot2(v.xy, a); n.xy = rot2(n.xy, a); v += o - vec3(0.0, abs(a) * 0.5, 0.0); }
	return dmg;
}
