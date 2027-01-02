// SALTLINE motion core. See motion.h. Written without the C library so that one source runs everywhere.
#include "motion.h"
typedef float f32; typedef int32_t i32; typedef uint32_t u32; typedef int16_t i16; typedef uint8_t u8;
#define NB MO_BONES
#define FI static inline __attribute__((always_inline))
// ------------------------------------------------------------------ the few library functions the compiler may ask for
extern "C" __attribute__((visibility("hidden"), no_builtin("memset"))) void *memset(void *d, int c, size_t n) { u8 *p = (u8 *)d; for (size_t i = 0; i < n; i++) { p[i] = (u8)c; __asm__ volatile("" : : : ); } return d; }
extern "C" __attribute__((visibility("hidden"), no_builtin("memcpy"))) void *memcpy(void *__restrict d, const void *__restrict s, size_t n) { u8 *p = (u8 *)d; const u8 *q = (const u8 *)s; for (size_t i = 0; i < n; i++) { p[i] = q[i]; __asm__ volatile("" : : : ); } return d; }
extern "C" __attribute__((visibility("hidden"), no_builtin("memmove"))) void *memmove(void *d, const void *s, size_t n) { u8 *p = (u8 *)d; const u8 *q = (const u8 *)s; if (p < q) for (size_t i = 0; i < n; i++) { p[i] = q[i]; __asm__ volatile("" : : : ); } else for (size_t i = n; i > 0; i--) { p[i - 1] = q[i - 1]; __asm__ volatile("" : : : ); } return d; }
// ------------------------------------------------------------------ numbers
static const f32 PI = 3.14159265358979f, TAU = 6.28318530717959f, LN2 = 0.69314718056f;
FI f32 ab(f32 x) { return __builtin_fabsf(x); }
FI f32 rt(f32 x) { return __builtin_sqrtf(x > 0 ? x : 0); }
FI f32 mn(f32 a, f32 b) { return a < b ? a : b; }
FI f32 mx(f32 a, f32 b) { return a > b ? a : b; }
FI f32 cl(f32 x, f32 a, f32 b) { return x < a ? a : (x > b ? b : x); }
FI f32 fl(f32 x) { i32 i = (i32)x; f32 f = (f32)i; return f > x ? f - 1.0f : f; }
FI f32 mix(f32 a, f32 b, f32 t) { return a + (b - a) * t; }
FI f32 sm(f32 x) { x = cl(x, 0, 1); return x * x * (3 - 2 * x); }
FI f32 wrap(f32 a) { return a - TAU * fl(a / TAU + 0.5f); }
static f32 sn(f32 x) { x = wrap(x); if (x > PI * 0.5f) x = PI - x; else if (x < -PI * 0.5f) x = -PI - x; f32 y = x * x; return x * (1.0f + y * (-1.6666654611e-1f + y * (8.3321608736e-3f + y * (-1.9515295891e-4f + y * 2.6e-6f)))); }
FI f32 cs(f32 x) { return sn(x + PI * 0.5f); }
static f32 at2(f32 y, f32 x) {
	f32 ax = ab(x), ay = ab(y), m = mx(ax, ay); if (m < 1e-20f) return 0; f32 a = mn(ax, ay) / m, s = a * a;
	f32 r = a * (0.99997726f + s * (-0.33262347f + s * (0.19354346f + s * (-0.11643287f + s * (0.05265332f + s * -0.01172120f)))));
	if (ay > ax) r = PI * 0.5f - r; if (x < 0) r = PI - r; return y < 0 ? -r : r;
}
static f32 ex(f32 x) {                     // e^x
	x = cl(x, -60, 60) * 1.44269504f; f32 i = fl(x), f = x - i; f32 p = 1.0f + f * (0.69314718f + f * (0.24022651f + f * (0.05550411f + f * (0.00961813f + f * 0.00133336f + f * f * 0.000154f))));
	union { f32 f; i32 i; } u; u.i = ((i32)i + 127) << 23; return p * u.f;
}
struct V3 { f32 x, y, z; };
struct Q { f32 x, y, z, w; };
FI V3 v3(f32 x, f32 y, f32 z) { V3 v = { x, y, z }; return v; }
FI V3 operator+(V3 a, V3 b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
FI V3 operator-(V3 a, V3 b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
FI V3 operator*(V3 a, f32 k) { return v3(a.x * k, a.y * k, a.z * k); }
FI f32 dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
FI V3 cross(V3 a, V3 b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
FI f32 len(V3 a) { return rt(dot(a, a)); }
FI V3 nz(V3 a) { f32 l = len(a); return l > 1e-8f ? a * (1.0f / l) : v3(0, 1, 0); }
FI V3 lerp(V3 a, V3 b, f32 t) { return a + (b - a) * t; }
FI Q q4(f32 x, f32 y, f32 z, f32 w) { Q q = { x, y, z, w }; return q; }
FI Q operator*(Q a, Q b) { return q4(a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z); }
FI Q inv(Q q) { return q4(-q.x, -q.y, -q.z, q.w); }
FI V3 rot(Q q, V3 v) { V3 u = v3(q.x, q.y, q.z), t = cross(u, v) * 2.0f; return v + t * q.w + cross(u, t); }
FI Q nq(Q q) { f32 l = rt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w); l = l > 1e-9f ? 1.0f / l : 0; return q4(q.x * l, q.y * l, q.z * l, q.w * l); }
FI Q pos(Q q) { return q.w < 0 ? q4(-q.x, -q.y, -q.z, -q.w) : q; }
FI f32 dotq(Q a, Q b) { return a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w; }
FI Q nlerp(Q a, Q b, f32 t) { f32 s = dotq(a, b) < 0 ? -t : t, r = 1 - t; return nq(q4(a.x * r + b.x * s, a.y * r + b.y * s, a.z * r + b.z * s, a.w * r + b.w * s)); }
static V3 lg(Q q) { q = pos(q); V3 v = v3(q.x, q.y, q.z); f32 s = len(v); if (s < 1e-6f) return v * 2.0f; return v * (2.0f * at2(s, q.w) / s); }        // rotation vector
static Q xp(V3 v) { f32 a = len(v); if (a < 1e-6f) return nq(q4(v.x * 0.5f, v.y * 0.5f, v.z * 0.5f, 1)); f32 s = sn(a * 0.5f) / a; return q4(v.x * s, v.y * s, v.z * s, cs(a * 0.5f)); }
FI Q slerp(Q a, Q b, f32 t) { if (t <= 0) return a; if (t >= 1) return b; Q d = pos(b * inv(a)); return nq(xp(lg(d) * t) * a); }
FI Q axis(V3 n, f32 a) { f32 s = sn(a * 0.5f); return q4(n.x * s, n.y * s, n.z * s, cs(a * 0.5f)); }
static Q arc(V3 a, V3 b) { f32 d = dot(a, b); if (d < -0.9999f) return axis(ab(a.x) < 0.8f ? nz(cross(a, v3(1, 0, 0))) : nz(cross(a, v3(0, 1, 0))), PI); V3 c = cross(a, b); return nq(q4(c.x, c.y, c.z, 1 + d)); }
// ---- springs
FI f32 damp(f32 half, f32 dt) { return ex(-LN2 * dt / (half + 1e-5f)); }                       // what is left after dt
FI void decay(V3 &x, V3 &v, f32 half, f32 dt) { f32 y = 2.0f * LN2 / (half + 1e-5f); V3 j = v + x * y; f32 e = ex(-y * dt); x = (x + j * dt) * e; v = (v - j * (y * dt)) * e; }
FI void spring(f32 &x, f32 &v, f32 g, f32 half, f32 dt) { f32 y = 2.0f * LN2 / (half + 1e-5f), j0 = x - g, j1 = v + j0 * y, e = ex(-y * dt); x = e * (j0 + j1 * dt) + g; v = e * (v - j1 * y * dt); }
static void glide(f32 &x, f32 &v, f32 &a, f32 vg, f32 half, f32 dt) {                                // position with a wished speed
	f32 y = 2.0f * LN2 / (half + 1e-5f), j0 = v - vg, j1 = a + j0 * y, e = ex(-y * dt); x = e * ((-j1) / (y * y) + (-j0 - j1 * dt) / y) + j1 / (y * y) + j0 / y + vg * dt + x; v = e * (j0 + j1 * dt) + vg; a = e * (a - j1 * y * dt);
}
// ------------------------------------------------------------------ the library of clips
struct Clip { i32 first, count; f32 fps; u32 flags; f32 speed, cost; u32 tags; i32 cyc; };
enum { LOOP = 1, MATCH = 2, MIRROR = 4, STAND = 8, IDLE = 16 }; enum : u32 { RUNNING = 1u << 12, AIMING = 1u << 8 };
static struct { i32 nc, nf, nr; const i32 *par; V3 jt[2][NB], of[2][NB]; f32 sc[2]; V3 curl[NB]; const Clip *c; const f32 *hip, *root; const i16 *q; const u8 *con; } D;
enum { ROWS = 180000, FT = 28, BOX = 16 };
static f32 *F; static f32 *Bmin, *Bmax; static i32 *Rc, *Rf; static f32 Fm[FT], Fs[FT]; static i32 rowof[512][2]; static Q arm_[2][2];                          // how arms hang when nothing happens
static const i32 SW[NB] = { 0, 1, 2, 3, 4, 5, 6, 16, 17, 18, 19, 20, 21, 22, 23, 24, 7, 8, 9, 10, 11, 12, 13, 14, 15, 29, 30, 31, 32, 25, 26, 27, 28 };
static u8 heap[ROWS * FT * 4 + (ROWS / BOX + 2) * FT * 8 + ROWS * 8 + 4096] __attribute__((aligned(64))); static size_t used_;
static void *take(size_t n) { n = (n + 63) & ~(size_t)63; void *p = heap + used_; used_ += n; return used_ <= sizeof(heap) ? p : 0; }
FI Q frq(i32 f, i32 b) { const i16 *p = D.q + (size_t)(f * NB + b) * 4; const f32 k = 1.0f / 32767.0f; return q4(p[0] * k, p[1] * k, p[2] * k, p[3] * k); }
FI f32 span(const Clip &c) { return c.cyc > 0 ? (f32)c.cyc : (f32)(c.count - 1); }                  // frames in one turn
// Pose of a clip at a (broken) frame number; mirrored on demand. r = x, z, yaw of the path
static void sample(const Clip &c, f32 f, i32 mir, Q *q, V3 &hip, f32 *r) {
	f32 n = span(c), turns = 0; if ((c.flags & LOOP) || c.cyc > 0) { turns = fl(f / n); f -= turns * n; } else f = cl(f, 0, n);
	i32 i = (i32)f; if (i > c.count - 2) i = c.count - 2; if (i < 0) i = 0; f32 t = cl(f - i, 0, 1); i32 a = c.first + i, b = a + 1;
	if (q) for (i32 k = 0; k < NB; k++) { i32 s = mir ? SW[k] : k; Q w = nlerp(frq(a, s), frq(b, s), t); if (mir) { w.y = -w.y; w.z = -w.z; } q[k] = w; }
	const f32 *h0 = D.hip + a * 3, *h1 = D.hip + b * 3; hip = v3(mix(h0[0], h1[0], t), mix(h0[1], h1[1], t), mix(h0[2], h1[2], t)); if (mir) hip.x = -hip.x;
	if (r) { const f32 *r0 = D.root + a * 3, *r1 = D.root + b * 3; for (i32 k = 0; k < 3; k++) r[k] = mix(r0[k], r1[k], t); if (mir) { r[0] = -r[0]; r[2] = -r[2]; } }
}
// How far the path runs between two frame numbers, seen from the first one
static void travel(const Clip &c, f32 f0, f32 f1, i32 mir, f32 &dx, f32 &dz, f32 &dy) {
	V3 h; f32 a[3], b[3]; f32 n = (f32)(c.count - 1); f0 = cl(f0, 0, n); f1 = cl(f1, 0, n);
	Clip k = c; k.cyc = 0; k.flags &= ~(u32)LOOP; sample(k, f0, mir, 0, h, a); sample(k, f1, mir, 0, h, b); f32 x = b[0] - a[0], z = b[1] - a[1], s = sn(-a[2]), o = cs(-a[2]); dx = x * o + z * s; dz = -x * s + z * o; dy = wrap(b[2] - a[2]);
}
static void chain(const Q *q, V3 hip, const V3 *of, i32 last, Q *G, V3 *P) { G[0] = q[0]; P[0] = hip; for (i32 b = 1; b <= last; b++) { i32 p = D.par[b]; P[b] = P[p] + rot(G[p], of[b]); G[b] = G[p] * q[b]; } }
static void legs_of(const Q *q, V3 hip, const V3 *of, V3 *ank, V3 *toe, Q *fr) {                // both ankles and balls of the feet
	for (i32 s = 0; s < 2; s++) { i32 b = 25 + 4 * s; Q g = q[0]; V3 p = hip + rot(g, of[b]); g = g * q[b]; p = p + rot(g, of[b + 1]); g = g * q[b + 1]; p = p + rot(g, of[b + 2]); g = g * q[b + 2]; ank[s] = p; toe[s] = p + rot(g, of[b + 3]); if (fr) fr[s] = g; }
}
FI u8 contact(const Clip &c, f32 f, i32 mir) { f32 n = span(c); if ((c.flags & LOOP) || c.cyc > 0) f -= fl(f / n) * n; i32 i = (i32)(cl(f, 0, (f32)(c.count - 1)) + 0.5f); u8 k = D.con[c.first + (i >= c.count ? c.count - 1 : i)]; return mir ? (u8)(((k & 1) << 1) | ((k >> 1) & 1)) : (u8)(k & 3); }
// What a moment looks like to the search: feet, their speed, the speed of the hips, the way ahead
static void feature(const Clip &c, i32 i, i32 mir, f32 *o) {
	Q q[NB]; V3 h, a[2], t[2], wp[2][2], wh[2]; f32 r[3], r0[3]; f32 dt = 1.0f / c.fps; sample(c, (f32)i, mir, q, h, r0); legs_of(q, h, D.of[0], a, t, 0); o[0] = t[0].x; o[1] = t[0].y; o[2] = t[0].z; o[3] = t[1].x; o[4] = t[1].y; o[5] = t[1].z;
	i32 n = c.count - 1, lo = i > 0 ? i - 1 : i, hi = i < n ? i + 1 : i; Clip k = c; k.cyc = 0; k.flags &= ~(u32)LOOP;
	for (i32 e = 0; e < 2; e++) { sample(k, (f32)(e ? hi : lo), mir, q, h, r); legs_of(q, h, D.of[0], a, t, 0); f32 s = sn(r[2]), u = cs(r[2]); for (i32 f = 0; f < 2; f++) wp[e][f] = v3(t[f].x * u + t[f].z * s + r[0], t[f].y, -t[f].x * s + t[f].z * u + r[1]); wh[e] = v3(h.x * u + h.z * s + r[0], h.y, -h.x * s + h.z * u + r[1]); }
	f32 g = 1.0f / ((hi - lo) * dt), s = sn(-r0[2]), u = cs(-r0[2]); V3 vv[3] = { (wp[1][0] - wp[0][0]) * g, (wp[1][1] - wp[0][1]) * g, (wh[1] - wh[0]) * g };
	for (i32 e = 0; e < 3; e++) { o[6 + e * 3] = vv[e].x * u + vv[e].z * s; o[7 + e * 3] = vv[e].y; o[8 + e * 3] = -vv[e].x * s + vv[e].z * u; }
	for (i32 e = 0; e < 3; e++) {
		f32 fut = i + (e + 1) * c.fps / 3.0f, over = mx(fut - n, 0) * dt, dx, dz, dy; travel(c, (f32)i, mn(fut, (f32)n), mir, dx, dz, dy);
		if (over > 0) { f32 ex_, ez, ey; f32 b = mx((f32)(n - 9), 0); travel(c, b, (f32)n, mir, ex_, ez, ey); f32 vx = ex_ / ((n - b) * dt), vz = ez / ((n - b) * dt); if (vx * vx + vz * vz < 0.12f) vx = vz = 0; f32 y = dy - ey; dx += (vx * cs(y) + vz * sn(y)) * over; dz += (-vx * sn(y) + vz * cs(y)) * over; }
		o[15 + e * 2] = dx; o[16 + e * 2] = dz; o[21 + e * 2] = sn(dy); o[22 + e * 2] = cs(dy);
	}
	o[27] = 0;
}
static const f32 WGT[FT] = { 0.75f, 0.75f, 0.75f, 0.75f, 0.75f, 0.75f, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1.5f, 1.5f, 1.5f, 1.5f, 1.5f, 1.5f, 0 };
static const i32 GRP[FT] = { 0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 7 };
int mo_load(const u8 *d, int size) {
	const i32 *h = (const i32 *)d; if (size < 64 || h[0] != 0x31564f4d || h[1] != NB) return 0; D.nc = h[2]; D.nf = h[3]; const u8 *p = d + 16; if (D.nc > 512) return 0;
	D.par = (const i32 *)p; p += NB * 4; const f32 *j = (const f32 *)p; p += NB * 24; for (i32 s = 0; s < 2; s++) for (i32 b = 0; b < NB; b++) { D.jt[s][b] = v3(j[0], j[1], j[2]); j += 3; i32 a = D.par[b]; D.of[s][b] = a < 0 ? D.jt[s][b] : D.jt[s][b] - D.jt[s][a]; }
	D.sc[0] = 1; D.sc[1] = D.jt[1][0].y / D.jt[0][0].y; const f32 *k = (const f32 *)p; p += NB * 12; for (i32 b = 0; b < NB; b++) D.curl[b] = v3(k[b * 3], k[b * 3 + 1], k[b * 3 + 2]);
	D.c = (const Clip *)p; p += D.nc * sizeof(Clip); D.hip = (const f32 *)p; p += (size_t)D.nf * 12; D.root = (const f32 *)p; p += (size_t)D.nf * 12; D.q = (const i16 *)p; p += (size_t)D.nf * NB * 8; D.con = p; p += D.nf; if (p - d > size) return 0;
	i32 nr = 0; for (i32 c = 0; c < D.nc; c++) { rowof[c][0] = rowof[c][1] = -1; const Clip &C = D.c[c]; if (!(C.flags & MATCH)) continue; i32 n = C.cyc > 0 ? C.cyc : C.count; for (i32 m = 0; m < ((C.flags & MIRROR) ? 2 : 1); m++) { rowof[c][m] = nr; nr += (n + BOX - 1) / BOX * BOX; } }
	if (nr > ROWS) return 0; D.nr = nr; used_ = 0; F = (f32 *)take((size_t)nr * FT * 4 + 64); Rc = (i32 *)take(nr * 4 + 64); Rf = (i32 *)take(nr * 4 + 64); Bmin = (f32 *)take((size_t)(nr / BOX + 1) * FT * 4); Bmax = (f32 *)take((size_t)(nr / BOX + 1) * FT * 4); if (!Bmax) return 0;
	for (i32 c = 0; c < D.nc; c++) for (i32 m = 0; m < 2; m++) if (rowof[c][m] >= 0) { const Clip &C = D.c[c]; i32 n = C.cyc > 0 ? C.cyc : C.count, w = (n + BOX - 1) / BOX * BOX, r = rowof[c][m]; for (i32 i = 0; i < w; i++) { i32 e = i < n ? i : n - 1; Rc[r + i] = c * 2 + m; Rf[r + i] = i < n ? i : -1; feature(C, e, m, F + (size_t)(r + i) * FT); } }
	f32 var[8] = { 0 }; i32 cnt[8] = { 0 }; for (i32 e = 0; e < FT; e++) { f32 s = 0, q = 0; double S = 0, T = 0; for (i32 r = 0; r < nr; r++) { f32 x = F[(size_t)r * FT + e]; S += x; T += (double)x * x; } s = (f32)(S / mx(nr, 1)); q = (f32)(T / mx(nr, 1)) - s * s; Fm[e] = s; var[GRP[e]] += rt(q); cnt[GRP[e]]++; }
	for (i32 e = 0; e < FT; e++) { f32 s = var[GRP[e]] / mx(cnt[GRP[e]], 1); Fs[e] = WGT[e] / mx(s, 1e-4f); }
	for (i32 r = 0; r < nr; r++) for (i32 e = 0; e < FT; e++) { f32 &x = F[(size_t)r * FT + e]; x = (x - Fm[e]) * Fs[e]; }
	for (i32 b = 0; b < nr / BOX; b++) for (i32 e = 0; e < FT; e++) { f32 lo = 1e9f, hi = -1e9f; for (i32 r = 0; r < BOX; r++) { f32 x = F[(size_t)(b * BOX + r) * FT + e]; lo = mn(lo, x); hi = mx(hi, x); } Bmin[b * FT + e] = lo; Bmax[b * FT + e] = hi; }
	for (i32 z = 0; z < 2; z++) arm_[z][0] = arm_[z][1] = q4(0, 0, 0, 1);
	for (i32 c = 0; c < D.nc; c++) if (D.c[c].flags & STAND) { Q q[NB]; V3 h; sample(D.c[c], 0, 0, q, h, 0); for (i32 z = 0; z < 2; z++) { arm_[z][0] = q[8 + 9 * z]; arm_[z][1] = q[9 + 9 * z]; } break; }
	return 1;
}
int mo_clips(void) { return D.nc; }
int mo_rows(void) { return D.nr; }
float mo_length(int c) { return c >= 0 && c < D.nc ? span(D.c[c]) / D.c[c].fps : 0; }
FI f32 cost(const f32 *q, i32 r, f32 best) { const f32 *f = F + (size_t)r * FT; f32 s = 0; for (i32 e = 0; e < 16; e++) { f32 d = q[e] - f[e]; s += d * d; } if (s >= best) return s; for (i32 e = 16; e < FT; e++) { f32 d = q[e] - f[e]; s += d * d; } return s; }
static i32 search(const f32 *q, u32 mask, bool fast, bool rest, i32 near_, f32 &best, i32 only = -1) {
	i32 at = -1; for (i32 c = only < 0 ? 0 : only; c < (only < 0 ? D.nc : only + 1); c++) {
		const Clip &C = D.c[c]; if (!(C.tags & mask) || ((C.tags & RUNNING) && !fast) || (rest && !(C.flags & STAND)) || (only < 0 && (C.flags & IDLE))) continue;
		for (i32 m = 0; m < 2; m++) {
			i32 r0 = rowof[c][m]; if (r0 < 0) continue; i32 n = C.cyc > 0 ? C.cyc : C.count, stop = C.cyc > 0 ? n : n - (i32)(C.fps * 0.25f); if (only >= 0 && C.cyc <= 0) { i32 l = n - (i32)(C.fps * 4.5f); stop = l > n / 2 ? l : n / 2; }          // a waiting take wants some of it left
			for (i32 b = 0; b * BOX < stop; b++) {
				const f32 *lo = Bmin + (size_t)(r0 / BOX + b) * FT, *hi = Bmax + (size_t)(r0 / BOX + b) * FT; f32 s = C.cost; for (i32 e = 0; e < FT; e++) { f32 d = q[e] - cl(q[e], lo[e], hi[e]); s += d * d; } if (s >= best) continue;
				for (i32 i = b * BOX; i < stop && i < (b + 1) * BOX; i++) { if (near_ >= 0 && r0 + i > near_ - 12 && r0 + i < near_ + 12) continue; f32 k = C.cost + cost(q, r0 + i, best - C.cost); if (k < best) { best = k; at = r0 + i; } }
			}
		}
	}
	return at;
}
// ------------------------------------------------------------------ people
struct Lock { bool state, lock; V3 point, off, offv, target, pos, vel; f32 d0, up; };
struct Up { i32 clip; f32 t, pace, w, want, fade, x; bool lock, sweep; i32 pclip; f32 pt, pw, pfade; };
struct Actor { bool moved; f32 mvy; V3 mvd;
	bool used; i32 fem; i32 mode; i32 clip, mir; f32 t, pace, half; bool fresh;                     // t in frames
	Q off[NB]; V3 offw[NB], hoff, hoffv; Q base[NB], prev[NB]; V3 hip, phip; f32 pdt;
	V3 body, bv; f32 byaw; f32 ax, az, ayaw, rvx, rvz, rvy;                                          // body, figure, left-over path speed
	f32 svx, svz, sax, saz, syaw, sw, gx, gz, gyaw, hm, ht, pgx, pgz; f32 timer, hold; u32 mask; f32 lastcost; i32 hops; u32 dice; i32 seen[2]; f32 linger, sty; f32 rate, rest, cvx, cvz;
	Up up; f32 par[MO_PARAMS]; bool gz_on; Q fin[2][15]; f32 tw[4], ext[28 * 4]; bool fin_on; V3 gzp; f32 gx_, gy_, gvx, gvy; f32 grip[12]; f32 ik; V3 jo, jv, jh, jw; f32 kick, kicku, jaw, slump, lean, twist;
	Lock lk[2]; f32 gw, gh[2]; V3 gn[2]; f32 foot[2], drop, dip, dipv; V3 nrm[2]; f32 bank, pitch; i32 strike; f32 lw[2];
	Q out[NB]; f32 res[NB * 4 + 16];
};
static Actor A[MO_ACTORS];
#define OK(a) if (a < 0 || a >= MO_ACTORS || !A[a].used) return
int mo_new(int fem) {
	for (i32 i = 0; i < MO_ACTORS; i++) if (!A[i].used) { Actor &a = A[i]; memset(&a, 0, sizeof(a)); a.used = true; a.fem = fem ? 1 : 0; a.clip = -1; a.up.clip = -1; a.up.pclip = -1; a.pace = 1; a.rate = 1; a.mask = 1; a.half = 0.1f; a.par[MO_LOCKS] = 1; a.par[MO_LIFE] = 0; a.par[MO_RATE] = 1; a.par[MO_ACC] = 1; a.par[MO_SWAY] = 1; a.par[MO_SWING] = 1; a.dice = (u32)i * 2654435761u + 77u; a.linger = 1; a.nrm[0] = a.nrm[1] = a.gn[0] = a.gn[1] = v3(0, 1, 0); for (i32 b = 0; b < NB; b++) a.off[b] = a.base[b] = a.prev[b] = a.out[b] = q4(0, 0, 0, 1); a.hip = a.phip = D.jt[0][0]; return i; }
	return -1;
}
void mo_free(int a) { OK(a); A[a].used = false; }
void mo_sex(int a, int f) { OK(a); A[a].fem = f ? 1 : 0; }
// Carries the momentum of what was visible over into the new movement, where it fades out. d = the new pose now, n = a moment later
static void take_over(Actor &a, const Clip &c, f32 f, i32 mir, f32 half) {
	a.moved = false;
	Q q0[NB], q1[NB]; V3 h0, h1; f32 e = c.fps / 60.0f; sample(c, f, mir, q0, h0, 0); sample(c, f + e * a.pace, mir, q1, h1, 0); f32 iv = a.pdt > 1e-4f ? 1.0f / a.pdt : 0;
	if (a.fresh || half <= 0.0005f) { a.fresh = false; for (i32 b = 0; b < NB; b++) { a.off[b] = q4(0, 0, 0, 1); a.offw[b] = v3(0, 0, 0); } a.hoff = a.hoffv = v3(0, 0, 0); return; }
	for (i32 b = 0; b < NB; b++) { V3 w = iv > 0 ? lg(a.base[b] * inv(a.prev[b])) * iv : v3(0, 0, 0), v = lg(q1[b] * inv(q0[b])) * 60.0f; f32 l = len(w); if (l > 18) w = w * (18 / l); a.off[b] = pos(a.base[b] * inv(q0[b])); a.offw[b] = w - v; }
	V3 hv = iv > 0 ? (a.hip - a.phip) * iv : v3(0, 0, 0); f32 l = len(hv); if (l > 4) hv = hv * (4 / l); a.hoff = a.hip - h0; a.hoffv = hv - (h1 - h0) * 60.0f; a.half = half;
}
// How long a change has to take so that no foot and no hand flies: the further it has to go, the slower the change
static f32 soft(const Actor &a, const Clip &c, f32 f, i32 mir, f32 half) {
	if (a.fresh || a.clip < 0 || half <= 0.0005f || half >= 0.12f) return half; Q q[NB], G[NB]; V3 h, P0[NB], P1[NB]; sample(c, f, mir, q, h, 0); chain(a.base, a.hip, D.of[0], NB - 1, G, P0); chain(q, h, D.of[0], NB - 1, G, P1);
	f32 m = mx(mx(len(P1[27] - P0[27]), len(P1[31] - P0[31])) / 4.5f, mx(len(P1[10] - P0[10]), len(P1[19] - P0[19])) / 9.0f); m = mx(m, mx(len(P1[0] - P0[0]) / 2.5f, len(P1[5] - P0[5]) / 3.5f)); return mx(half, mn(0.51f * m, 0.12f));
}
FI bool cyclic(const Clip &c) { return (c.flags & LOOP) || c.cyc > 0; }
void mo_play(int i, int clip, f32 fade, f32 pace, int restart) {
	OK(i); Actor &a = A[i]; a.pace = pace; if (clip < 0 || clip >= D.nc) return; if (a.mode == 0 && clip == a.clip && !restart) return; const Clip &c = D.c[clip]; f32 f = 0;
	if (!restart && a.mode == 0 && a.clip >= 0 && cyclic(c) && cyclic(D.c[a.clip]) && c.speed > 0.05f && D.c[a.clip].speed > 0.05f) f = a.t / span(D.c[a.clip]) * span(c);          // gaits change into each other in step
	if (a.clip < 0) a.fresh = true; take_over(a, c, f, 0, soft(a, c, f, 0, fade * 0.42f)); a.mode = 0; a.clip = clip; a.mir = 0; a.t = f;
}
f32 mo_cue(int i, int clip, f32 t0, f32 t1, int mirror, f32 fade, f32 pace) {
	if (i < 0 || i >= MO_ACTORS || !A[i].used || clip < 0 || clip >= D.nc) return 0; Actor &a = A[i]; const Clip &c = D.c[clip]; f32 n = span(c), f0 = cl(t0 * c.fps, 0, n), f1 = cl(t1 * c.fps, f0, n), best = 1e9f, at = f0; i32 side = mirror > 0 ? 1 : 0;
	if (a.clip >= 0 && !a.fresh && (f1 > f0 || mirror < 0)) {
		V3 k[2], p1[2], p0[2]; legs_of(a.base, a.hip, D.of[0], k, p1, 0); legs_of(a.prev, a.phip, D.of[0], k, p0, 0); f32 iv = a.pdt > 1e-4f ? 1.0f / a.pdt : 0; V3 v[2] = { (p1[0] - p0[0]) * iv, (p1[1] - p0[1]) * iv }; Q q[NB]; V3 h, h2, r[2], s[2];
		for (i32 m = mirror < 0 ? 0 : side; m <= (mirror < 0 ? 1 : side); m++) for (f32 f = f0; f <= f1 + 0.01f; f += 2) {
			sample(c, f, m, q, h, 0); legs_of(q, h, D.of[0], k, r, 0); sample(c, f + 1, m, q, h2, 0); legs_of(q, h2, D.of[0], k, s, 0); f32 e = (h.y - a.hip.y) * (h.y - a.hip.y) * 60; for (i32 z = 0; z < 2; z++) { V3 d = r[z] - p1[z], w = (s[z] - r[z]) * (c.fps * pace) - v[z]; e += dot(d, d) * 40 + dot(w, w) * 0.5f; }
			if (e < best) { best = e; at = f; side = m; }
		}
	}
	if (a.clip < 0) a.fresh = true; a.pace = pace; take_over(a, c, at, side, soft(a, c, at, side, fade * 0.42f)); a.mode = 0; a.clip = clip; a.mir = side; a.t = at; return at / c.fps;
}
void mo_pace(int i, f32 p) { OK(i); A[i].pace = p; }
void mo_seek(int i, f32 t) {                                                                  // somebody who can be seen gets to the new moment without a jump
	OK(i); Actor &a = A[i]; if (a.clip < 0) return; const Clip &c = D.c[a.clip]; f32 f = t * c.fps;
	if (!a.fresh && a.mode == 0 && ab(f - a.t) > 0.01f) { Q q0[NB], q1[NB]; V3 h0, h1; sample(c, a.t, a.mir, q0, h0, 0); sample(c, f, a.mir, q1, h1, 0); for (i32 b = 0; b < NB; b++) a.off[b] = pos(nq(a.off[b] * q0[b] * inv(q1[b]))); a.hoff = a.hoff + h0 - h1; a.half = mx(a.half, 0.04f); }
	a.t = f;
}
f32 mo_time(int i) { if (i < 0 || i >= MO_ACTORS || !A[i].used || A[i].clip < 0) return 0; return A[i].t / D.c[A[i].clip].fps; }
int mo_clip(int i) { return i >= 0 && i < MO_ACTORS && A[i].used ? A[i].clip : -1; }
int mo_mode(int i) { return i >= 0 && i < MO_ACTORS && A[i].used ? A[i].mode : 0; }
int mo_done(int i) { if (i < 0 || i >= MO_ACTORS || !A[i].used || A[i].clip < 0) return 1; Actor &a = A[i]; const Clip &c = D.c[a.clip]; return a.mode == 0 && !cyclic(c) && a.t >= span(c) - 0.02f * c.fps; }
void mo_match(int i, u32 mask, f32 fade) { OK(i); Actor &a = A[i]; if (mask != a.mask) a.timer = 0; a.mask = mask; if (a.mode == 1) return; a.mode = 1; a.timer = 0; a.hold = fade; a.svx = a.bv.x; a.svz = a.bv.z; a.sax = a.saz = 0; a.sw = 0; }
// Legs can only push so hard: how long a change of speed takes follows from how big it is
static f32 ease_move(f32 vx, f32 vz, f32 gx, f32 gz, f32 acc) {
	f32 v = rt(vx * vx + vz * vz), g = rt(gx * gx + gz * gz), dx = gx - vx, dz = gz - vz, d = rt(dx * dx + dz * dz) * 0.51f / acc;
	if (g < 0.1f) return cl(d / 10.0f, 0.19f, 0.32f); if (v > 0.8f && vx * gx + vz * gz < 0.2f * v * g) return cl(d / 7.0f, 0.22f, 0.55f); return cl(d / 6.5f, 0.20f, 0.42f);
}
static f32 ease_turn(f32 v, f32 da) { return cl(0.11f + 0.018f * v + 0.03f * ab(da) + 0.012f * v * ab(da), 0.12f, 0.34f); }
void mo_drive(int i, f32 dt, f32 gx, f32 gz, f32 gyaw, f32 hm, f32 ht) {
	OK(i); Actor &a = A[i]; f32 k = a.par[MO_ACC]; a.gx = gx; a.gz = gz; a.gyaw = gyaw; f32 e = ease_move(a.svx, a.svz, gx, gz, k), v = rt(a.svx * a.svx + a.svz * a.svz), t = ease_turn(v, wrap(gyaw - a.syaw)) / mx(k, 0.3f); a.hm = hm > 0 ? hm : mx(e, a.hm - 0.30f * dt); if (v > 1.0f && a.svx * gx + a.svz * gz < -0.25f * v * rt(gx * gx + gz * gz)) t = mx(t, cl(e * 0.92f, 0.2f, 0.48f));               // turning right round: brake first, the body comes about as the speed crosses zero
	a.ht = ht > 0 ? ht : mx(t, a.ht - 0.30f * dt);
	f32 x = 0, z = 0; glide(x, a.svx, a.sax, gx, a.hm, dt); glide(z, a.svz, a.saz, gz, a.hm, dt); f32 g = a.syaw + wrap(gyaw - a.syaw); spring(a.syaw, a.sw, g, a.ht, dt); a.syaw = wrap(a.syaw);
	// the body also goes a little towards the figure, so neither has to drag the other along: planted feet stay planted
	a.cvx = a.cvz = 0; if (a.mode == 1 && dt > 0) { f32 ox = a.ax - a.body.x, oz = a.az - a.body.z, l = rt(ox * ox + oz * oz), s = mn(l * 3.2f, 0.12f + 0.30f * mx(v, rt(gx * gx + gz * gz))); if (l > 0.004f) { a.cvx = ox / l * s; a.cvz = oz / l * s; } }
}
void mo_get_drive(int i, f32 *o) { OK(i); Actor &a = A[i]; o[0] = a.svx + a.cvx; o[1] = a.svz + a.cvz; o[2] = a.syaw; o[3] = a.sw; }
void mo_state(int i, f32 vx, f32 vz, f32 yaw) {
	OK(i); Actor &a = A[i]; vx -= a.cvx; vz -= a.cvz; f32 dvx = vx - a.svx, dvz = vz - a.svz; if (dvx * dvx + dvz * dvz > 0.0025f) { a.svx = vx; a.svz = vz; a.sax *= 0.5f; a.saz *= 0.5f; } if (ab(wrap(yaw - a.syaw)) > 0.002f) a.syaw = yaw;
}
void mo_body(int i, f32 x, f32 y, f32 z, f32 yaw, f32 vx, f32 vz) {
	OK(i); Actor &a = A[i]; f32 jx = x - a.body.x, jz = z - a.body.z; if (jx * jx + jz * jz > 4.0f || ab(y - a.body.y) > 3.0f) { a.ax = x; a.az = z; a.ayaw = a.syaw = a.gyaw = yaw; a.sw = 0; a.svx = a.gx = vx; a.svz = a.gz = vz; a.sax = a.saz = 0; a.rest = 0; for (i32 s = 0; s < 2; s++) { a.lk[s].lock = a.lk[s].state = false; a.lk[s].d0 = a.lk[s].up = 0; a.lk[s].off = a.lk[s].offv = v3(0, 0, 0); a.lk[s].target = v3(1e9f, 0, 0); } if (jx * jx + jz * jz > 100.0f) { a.fresh = true; for (i32 b = 0; b < NB; b++) { a.off[b] = q4(0, 0, 0, 1); a.offw[b] = v3(0, 0, 0); } a.hoff = a.hoffv = v3(0, 0, 0); } }      // was put somewhere else
	else if (a.mode == 0 && ab(wrap(yaw - a.syaw)) > 0.35f) { a.syaw = a.gyaw = yaw; a.sw = 0; }          // a take played while somebody else turned the body: what comes next starts from the heading it has now, not from the one before
	a.body = v3(x, y, z); a.byaw = yaw; a.bv = v3(vx, 0, vz);
}
void mo_way(int c, f32 t, f32 *o) { o[0] = o[1] = o[2] = 0; if (c < 0 || c >= D.nc) return; V3 h; Clip k = D.c[c]; k.cyc = 0; k.flags &= ~(u32)LOOP; f32 r[3], r0[3]; sample(k, 0, 0, 0, h, r0); sample(k, t * k.fps, 0, 0, h, r); for (i32 e = 0; e < 3; e++) o[e] = r[e] - r0[e]; }
void mo_feet(int i, f32 w, f32 hl, f32 hr, const f32 *nl, const f32 *nr) { OK(i); Actor &a = A[i]; a.gw = w; a.gh[0] = hl; a.gh[1] = hr; a.gn[0] = v3(nl[0], nl[1], nl[2]); a.gn[1] = v3(nr[0], nr[1], nr[2]); }
// ---- on top
void mo_up_play(int i, int clip, f32 fade, int lock, f32 pace, int restart) {
	OK(i); Up &u = A[i].up; if (clip < 0 || clip >= D.nc) return; if (clip != u.clip || restart) { if (u.w > 0.05f && u.clip >= 0) { u.pclip = u.clip; u.pt = u.t; u.pw = 1; u.pfade = mx(fade, 0.02f); } else u.pclip = -1; u.t = 0; }
	u.clip = clip; u.pace = pace; u.fade = fade; u.lock = lock != 0; u.want = 1; u.sweep = false;
}
void mo_up_pose(int i, int clip, f32 x, f32 fade, int lock) {
	OK(i); Up &u = A[i].up; if (clip < 0 || clip >= D.nc) return; if (clip != u.clip) { if (u.w > 0.05f && u.clip >= 0) { u.pclip = u.clip; u.pt = u.t; u.pw = 1; u.pfade = mx(fade, 0.02f); } else u.pclip = -1; }
	u.clip = clip; u.fade = fade; u.lock = lock != 0; u.want = 1; u.sweep = true; u.pace = 0; u.t = (cl(x, -1, 1) * 0.5f + 0.5f) * span(D.c[clip]);
}
void mo_up_stop(int i, f32 fade) { OK(i); A[i].up.want = 0; A[i].up.fade = fade; }
f32 mo_up_get(int i, int k) { if (i < 0 || i >= MO_ACTORS || !A[i].used) return 0; Up &u = A[i].up; switch (k) { case 0: return u.w; case 1: return u.want; case 2: return (f32)u.clip; case 3: return u.clip < 0 ? 0 : u.t / D.c[u.clip].fps; case 4: return u.w < 0.01f || u.clip < 0 || (!u.sweep && !cyclic(D.c[u.clip]) && u.t >= span(D.c[u.clip]) - 0.02f * D.c[u.clip].fps) ? 1.0f : 0.0f; } return 0; }
void mo_up_set(int i, int k, f32 v) { OK(i); Up &u = A[i].up; if (k == 0) u.w = v; else if (k == 3 && u.clip >= 0) u.t = v * D.c[u.clip].fps; else if (k == 5) u.pace = v; }
void mo_set(int i, int k, f32 v) { OK(i); if (k >= 0 && k < MO_PARAMS) A[i].par[k] = v; if (k == MO_KICK) A[i].kick = v; if (k == MO_KICKUP) A[i].kicku = v; if (k == MO_DIP) A[i].dipv -= v; }
void mo_gaze(int i, int on, f32 x, f32 y, f32 z) { OK(i); A[i].gz_on = on != 0; A[i].gzp = v3(x, y, z); }
void mo_grip(int i, const f32 *m) { OK(i); for (i32 k = 0; k < 12; k++) A[i].grip[k] = m[k]; }
void mo_jolt(int i, f32 x, f32 z, f32 k, int low) { OK(i); Actor &a = A[i]; V3 r = v3(z, x * 0.9f, -x * 0.7f) * k; if (low) { a.jv = a.jv + r * 5.0f; a.jw = a.jw + v3(-r.x * 6, r.y * 4, r.z * 4); } else { a.jw = a.jw + r * 15.0f; a.jv = a.jv + r * 5.5f; } }
void mo_rebase(int i, f32 dx, f32 dy, f32 dz) {
	OK(i); Actor &a = A[i]; f32 iv = 1.0f / D.sc[a.fem], s = sn(-a.ayaw), o = cs(-a.ayaw); V3 d = v3(dx * o + dz * s, dy, -dx * s + dz * o) * iv; a.body = a.body + v3(dx, dy, dz); a.ax += dx; a.az += dz; a.hip = a.hip - d; a.phip = a.phip - d; a.hoff = a.hoff - d;
	for (i32 k = 0; k < 2; k++) { a.lk[k].lock = a.lk[k].state = false; a.lk[k].off = a.lk[k].offv = v3(0, 0, 0); a.lk[k].target = v3(1e9f, 0, 0); }
}
// At the end of a take that has wandered off (getting up, rolling over): the figure's place becomes the spot under its hips and its heading that of the hips. Nothing that is drawn moves. o = new place x, z and heading for whoever owns the figure
void mo_settle(int i, f32 *o) {
	OK(i); Actor &a = A[i]; f32 k = D.sc[a.fem]; V3 fw = rot(a.base[0], v3(0, 0, 1)); f32 y = at2(fw.x, fw.z), s = sn(a.ayaw), c = cs(a.ayaw); V3 d = v3(a.hip.x, 0, a.hip.z); a.ax += (d.x * c + d.z * s) * k; a.az += (-d.x * s + d.z * c) * k; a.ayaw = wrap(a.ayaw + y);
	Q t = axis(v3(0, 1, 0), -y); a.hip = rot(t, a.hip - d); a.phip = rot(t, a.phip - d); a.base[0] = nq(t * a.base[0]); a.prev[0] = nq(t * a.prev[0]); a.body.x = a.ax; a.body.z = a.az; a.byaw = a.syaw = a.gyaw = a.ayaw; a.sw = 0; a.bv = v3(0, 0, 0); a.svx = a.svz = a.gx = a.gz = a.sax = a.saz = 0;
	if (a.moved) { d = rot(axis(v3(0, 1, 0), a.mvy), d); a.mvd = a.mvd + d; a.mvy = wrap(a.mvy + y); } else { a.moved = true; a.mvd = d; a.mvy = y; }          // as long as the same take goes on
	o[0] = a.ax; o[1] = a.az; o[2] = a.ayaw;
}
void mo_grab(int i, const f32 *p) { OK(i); Actor &a = A[i]; for (i32 b = 0; b < NB; b++) a.base[b] = a.prev[b] = nq(q4(p[b * 4], p[b * 4 + 1], p[b * 4 + 2], p[b * 4 + 3])); f32 s = 1.0f / D.sc[a.fem]; a.hip = a.phip = v3(p[NB * 4], p[NB * 4 + 1], p[NB * 4 + 2]) * s; a.fresh = false; a.pdt = 0; a.ax = a.body.x; a.az = a.body.z; a.ayaw = a.byaw; for (i32 k = 0; k < 2; k++) a.lk[k].lock = a.lk[k].state = false; }
// ------------------------------------------------------------------ one step
static void query(Actor &a, f32 *q) {
	f32 iv = 1.0f / D.sc[a.fem];
	if (a.mode == 1 && a.clip >= 0 && rowof[a.clip][a.mir] >= 0 && a.hold < 0) { const Clip &c = D.c[a.clip]; f32 n = span(c), f = a.t; if (cyclic(c)) f -= fl(f / n) * n; i32 r = rowof[a.clip][a.mir] + (i32)(cl(f, 0, n - 1) + 0.5f); const f32 *s = F + (size_t)r * FT; for (i32 e = 0; e < 15; e++) q[e] = s[e]; }
	else {                                   // coming from somewhere else: look at the pose itself
		V3 k[2], t0[2], t1[2]; legs_of(a.base, a.hip, D.of[0], k, t1, 0); legs_of(a.prev, a.phip, D.of[0], k, t0, 0); f32 d = a.pdt > 1e-4f ? 1.0f / a.pdt : 0, s = sn(-a.ayaw), o = cs(-a.ayaw), bx = (a.bv.x * o + a.bv.z * s) * iv, bz = (-a.bv.x * s + a.bv.z * o) * iv; f32 v[15] = { t1[0].x, t1[0].y, t1[0].z, t1[1].x, t1[1].y, t1[1].z };
		for (i32 e = 0; e < 2; e++) { V3 w = (t1[e] - t0[e]) * d; v[6 + e * 3] = w.x + bx; v[7 + e * 3] = w.y; v[8 + e * 3] = w.z + bz; } V3 w = (a.hip - a.phip) * d; v[12] = w.x + bx; v[13] = w.y; v[14] = w.z + bz; for (i32 e = 0; e < 15; e++) q[e] = (v[e] - Fm[e]) * Fs[e];
	}
	f32 s = sn(-a.ayaw), o = cs(-a.ayaw);
	for (i32 e = 0; e < 3; e++) {
		f32 T = (e + 1) / 3.0f, x = a.body.x, z = a.body.z, vx = a.svx, vz = a.svz, ax = a.sax, az = a.saz, y = a.syaw, w = a.sw; glide(x, vx, ax, a.gx, a.hm, T); glide(z, vz, az, a.gz, a.hm, T); spring(y, w, a.syaw + wrap(a.gyaw - a.syaw), a.ht, T);
		f32 dx = (x - a.ax) * iv, dz = (z - a.az) * iv; f32 v[4] = { dx * o + dz * s, -dx * s + dz * o, sn(y - a.ayaw), cs(y - a.ayaw) }; q[15 + e * 2] = (v[0] - Fm[15 + e * 2]) * Fs[15 + e * 2]; q[16 + e * 2] = (v[1] - Fm[16 + e * 2]) * Fs[16 + e * 2]; q[21 + e * 2] = (v[2] - Fm[21 + e * 2]) * Fs[21 + e * 2]; q[22 + e * 2] = (v[3] - Fm[22 + e * 2]) * Fs[22 + e * 2];
	}
	q[27] = 0;
}
static void match(Actor &a, f32 dt) {
	f32 v2 = a.svx * a.svx + a.svz * a.svz, g2 = a.gx * a.gx + a.gz * a.gz; bool fast = v2 > 4.0f || g2 > 4.0f; a.rest = g2 < 0.01f && v2 < 0.02f && ab(wrap(a.gyaw - a.syaw)) < 0.15f ? a.rest + dt : 0; bool rest = a.rest > 0.45f;
	const Clip *c = a.clip >= 0 ? &D.c[a.clip] : 0; bool in = c && a.hold < 0 && rowof[a.clip][a.mir] >= 0 && (c->tags & a.mask) && !(rest && !(c->flags & (STAND | IDLE))); bool end = !in || (!cyclic(*c) && a.t >= span(*c) - 2.0f); a.timer -= dt;
	f32 ch = (a.gx - a.pgx) * (a.gx - a.pgx) + (a.gz - a.pgz) * (a.gz - a.pgz); bool jump = ch > 0.8f; if (jump) { a.pgx = a.gx; a.pgz = a.gz; } else if (a.timer <= 0) { a.pgx = a.gx; a.pgz = a.gz; }
	// whoever stands for a while shifts his weight, looks about, takes half a step: a long take of somebody waiting, left to run
	bool idle = c && (c->flags & IDLE), wait = a.par[MO_LIFE] > 0 && a.rest > a.par[MO_LIFE] * a.linger && !(a.mask & AIMING); if (idle && a.rest > 0 && !end && !(a.mask & AIMING)) return;
	if (a.timer > 0 && !end && !jump && !(wait && !idle)) return; f32 q[FT]; query(a, q); f32 best = 1e9f; i32 cur = -1, only = -1;
	if (wait) {                                                                                                          // any of them, but neither the one just seen nor the one before
		i32 k = 0; for (i32 z = 0; z < D.nc; z++) if ((D.c[z].flags & IDLE) && (D.c[z].tags & a.mask)) k++;
		for (i32 go = 0; k && go < 6; go++) { a.dice = a.dice * 1664525u + 1013904223u; i32 h = (i32)((a.dice >> 16) % (u32)k); for (i32 z = 0; z < D.nc; z++) if ((D.c[z].flags & IDLE) && (D.c[z].tags & a.mask) && h-- == 0) { only = z; break; } if (only != a.seen[0] && only != a.seen[1]) break; }
		a.seen[1] = a.seen[0]; a.seen[0] = only; a.linger = 0.5f + ((a.dice >> 8) & 255) / 170.0f;
	}
	if (!end && only < 0) { f32 f = a.t, n = span(*c); if (cyclic(*c)) f -= fl(f / n) * n; cur = rowof[a.clip][a.mir] + (i32)(cl(f, 0, n - 1) + 0.5f); best = cost(q, cur, 1e9f) + c->cost; a.lastcost = best; best *= jump ? 0.98f : 0.92f; }
	i32 r = search(q, a.mask, fast, rest && only < 0, cur, best, only); a.timer = 0.13f; if (r < 0) return; i32 nc = Rc[r] >> 1, nm = Rc[r] & 1; const Clip &C = D.c[nc]; f32 h = a.hold >= 0 ? mx(a.hold * 0.42f, 0.0f) : rest ? 0.17f : 0.095f; a.hold = -1; a.lastcost = best; a.hops++; if (a.clip < 0) a.fresh = true;
	f32 dx, dz, dy, ex_, ez, ey; if (c) { f32 w = mn(a.t, (f32)(c->count - 2)); travel(*c, w, w + 1, a.mir, dx, dz, dy); dx *= c->fps; dz *= c->fps; dy *= c->fps; } else dx = dz = dy = 0; travel(C, (f32)Rf[r], (f32)Rf[r] + 1, nm, ex_, ez, ey); a.rvx += dx - ex_ * C.fps; a.rvz += dz - ez * C.fps; a.rvy += dy - ey * C.fps;
	take_over(a, C, (f32)Rf[r], nm, h); a.clip = nc; a.mir = nm; a.t = (f32)Rf[r];
}
// Two bones reach for a point; the knee keeps the side it bends to
static void reach(V3 S, V3 E, V3 W, V3 T, V3 pole, Q &u, Q &l) {
	f32 a = len(E - S), c = len(W - E); V3 d = T - S; f32 n = cl(len(d), ab(a - c) + 0.02f, (a + c) * 0.9985f); d = nz(d); T = S + d * n; pole = pole - d * dot(pole, d); pole = nz(pole); f32 x = (a * a - c * c + n * n) / (2 * n); V3 E2 = S + d * x + pole * rt(a * a - x * x);
	Q qa = arc(nz(E - S), nz(E2 - S)), qb = arc(nz(W - E), nz(T - E2)); u = nq(qa * u); l = nq(qb * l);
}
static void feet(Actor &a, f32 dt, Q *G, V3 *P, Q *L, u8 con) {
	const V3 *of = D.of[a.fem]; f32 k = D.sc[a.fem]; V3 an[2], to[2]; Q fr[2]; { V3 hip = a.hip * k; Q g0[NB]; for (i32 b = 0; b < NB; b++) g0[b] = a.base[b]; legs_of(g0, a.hip, D.of[0], an, to, fr); for (i32 s = 0; s < 2; s++) { an[s] = an[s] * k; to[s] = an[s] + rot(fr[s], of[28 + 4 * s]); } (void)hip; }
	f32 s_ = sn(a.ayaw), o_ = cs(a.ayaw), kg = 1 - damp(0.032f, dt); a.strike = 0; f32 tallest = 0;
	for (i32 s = 0; s < 2; s++) { f32 want = a.gw > 0 ? cl(a.gh[s], -0.42f, 0.42f) * a.gw : 0; a.foot[s] += (want - a.foot[s]) * kg; a.nrm[s] = nz(lerp(a.nrm[s], a.gw > 0 ? a.gn[s] : v3(0, 1, 0), kg)); }
	V3 tw[2]; for (i32 s = 0; s < 2; s++) {
		Lock &l = a.lk[s]; if (a.sty > 0.01f) to[s].x -= (s ? -1.0f : 1.0f) * a.par[MO_NARROW] * a.sty; f32 rest = D.jt[a.fem][28 + 4 * s].y; V3 w = v3(to[s].x * o_ + to[s].z * s_ + a.ax, to[s].y + a.foot[s], -to[s].x * s_ + to[s].z * o_ + a.az); bool on = ((con >> s) & 1) && a.par[MO_LOCKS] > 0.5f; bool calm = a.mode == 1 && a.rest > 0.45f, steps = true; f32 hl = l.d0 > 0 ? (calm ? 0.125f : a.mode == 0 ? 0.060f : 0.075f) : 0.10f;          // a planted foot that is needed elsewhere takes a step, it never slides
		
		if (dt <= 0 || l.target.x > 1e8f) { l.pos = l.target = w; l.off = l.offv = v3(0, 0, 0); l.lock = false; tw[s] = w; continue; }
		V3 v = (w - l.target) * (1.0f / dt); f32 vl = len(v); if (vl > 12) v = v * (12 / vl); l.target = w; decay(l.off, l.offv, hl, dt); l.pos = (l.lock ? l.point : w) + l.off; f32 gap = len(l.point - w); bool far = l.lock && (calm ? ((gap > 0.05f && vl < 0.14f) || gap > 0.24f) && (a.lk[1 - s].d0 <= 0 || gap > 0.40f) : gap > 0.17f);
		if (on && !l.state) { l.lock = true; l.point = l.pos; l.point.y = mn(l.pos.y, rest + 0.05f + a.foot[s]); l.off = l.pos - l.point; l.offv = v3(0, 0, 0); a.strike |= 1 << s; }
		else if ((l.lock && !on) || far) { l.lock = false; l.off = l.pos - w; l.offv = v * -1.0f; f32 ol = len(l.offv); if (ol > 3) l.offv = l.offv * (3 / ol); }
		if (far && steps && on) { f32 ox = l.off.x, oz = l.off.z; l.d0 = rt(ox * ox + oz * oz); l.offv = v3(0, 0, 0); }
		if (l.d0 > 0) { f32 g = rt(l.off.x * l.off.x + l.off.z * l.off.z), p = cl(1 - g / l.d0, 0, 1); if (p > 0.93f || !steps || !on) { l.d0 = 0; if (steps && on) { l.lock = true; l.point = l.pos; l.off = l.offv = v3(0, 0, 0); a.strike |= 1 << s; } } else l.up = 4 * p * (1 - p) * mn(0.075f, 0.015f + 0.22f * l.d0); }
		if (l.d0 <= 0) l.up *= damp(0.05f, dt); l.pos.y += l.up;
		l.state = on; tw[s] = l.pos; f32 b = l.lock ? 1.0f : 0.0f; a.lw[s] += (b - a.lw[s]) * (1 - damp(0.05f, dt));
	}
	f32 low = mn(mn(a.foot[0], a.foot[1]), 0); a.drop += (low - a.drop) * (1 - damp(0.055f, dt)); (void)tallest; spring(a.dip, a.dipv, 0, 0.12f, dt); a.dip = cl(a.dip, -0.34f, 0.05f);
	V3 t2[2], a2[2]; Q f2[2]; f32 need = 0; V3 hipw = P[0]; hipw.y += a.drop + a.dip;
	for (i32 s = 0; s < 2; s++) {                                                             // back into the figure's space
		f32 x = tw[s].x - a.ax, z = tw[s].z - a.az; t2[s] = v3(x * o_ - z * s_, tw[s].y, x * s_ + z * o_); f32 up = cl(1 - (to[s].y - D.jt[a.fem][28 + 4 * s].y) / 0.20f, 0, 1); V3 n = a.nrm[s]; n = v3(n.x * o_ - n.z * s_, n.y, n.x * s_ + n.z * o_); Q tilt = arc(v3(0, 1, 0), nz(lerp(v3(0, 1, 0), n, up))); f2[s] = nq(tilt * fr[s]); a2[s] = t2[s] - rot(f2[s], of[28 + 4 * s]);
		f32 sole = mn(a2[s].y - a.foot[s] - D.jt[a.fem][27 + 4 * s].y + 0.012f, t2[s].y - a.foot[s] - D.jt[a.fem][28 + 4 * s].y + 0.004f); if (sole < 0 && a.par[MO_LOCKS] > 0.5f) a2[s].y -= sole;                      // no sole in the ground
		i32 b = 25 + 4 * s; V3 S = hipw + rot(G[0], of[b]); f32 L_ = len(of[b + 1]) + len(of[b + 2]); V3 d = a2[s] - S; f32 hz = d.x * d.x + d.z * d.z, m = L_ * 0.997f; if (a.lw[s] > 0.3f && hz < m * m) { f32 h = rt(m * m - hz); need = mx(need, (-d.y - h) * a.lw[s]); }
	}
	hipw.y -= mn(need, 0.10f); V3 sh = hipw - P[0]; for (i32 b = 0; b < NB; b++) P[b] = P[b] + sh;
	for (i32 s = 0; s < 2; s++) {
		i32 b = 25 + 4 * s; V3 S = P[0] + rot(G[0], of[b]); Q u = G[b], l = G[b + 1]; V3 E = S + rot(u, of[b + 1]), W = E + rot(l, of[b + 2]); V3 pole = E - (S + W) * 0.5f; V3 d = nz(W - S); pole = pole - d * dot(pole, d); V3 fwd = rot(u, v3(0, 0, 1)); fwd = fwd - d * dot(fwd, d); pole = pole * 6.0f + nz(fwd) * 0.12f;
		reach(S, E, W, a2[s], pole, u, l); L[b] = nq(inv(G[0]) * u); L[b + 1] = nq(inv(u) * l); L[b + 2] = nq(inv(l) * f2[s]); f32 pt = a.lw[s]; V3 toe = rot(f2[s], v3(0, 0, 1)); f32 down = toe.y; if (pt > 0.02f && down < 0) L[b + 3] = nq(axis(v3(1, 0, 0), at2(down, rt(1 - down * down)) * pt * 0.9f) * nlerp(L[b + 3], q4(0, 0, 0, 1), pt));
	}
}
// ---- hands with every finger and arms that twist along their length: bones of their own, derived from the recorded pose
static struct { i32 n; Q q[48][15]; } HP;          // poses of the left hand: 0 open, 1 at rest, 2 fist, then whatever is held (tools/art/handpose.py); thumb 3, index 3, middle 3, ring 3, little finger 3
void mo_hands(const f32 *p, int n) { HP.n = n > 48 ? 48 : n; for (i32 i = 0; i < HP.n; i++) for (i32 k = 0; k < 15; k++, p += 4) HP.q[i][k] = nq(q4(p[0], p[1], p[2], p[3])); }
const f32 *mo_extra(int i) { return i >= 0 && i < MO_ACTORS && A[i].used && A[i].fin_on && A[i].par[MO_FINE] > 0.5f ? A[i].ext : 0; }
static void fine(Actor &a, f32 dt, Q *L) {
	f32 go = a.fin_on ? 1 - damp(0.05f, dt) : 1.0f; const f32 G1 = 0.0174533f; const V3 *J = D.jt[a.fem];
	for (i32 h = 0; h < 2; h++) {
		i32 b = h ? 19 : 10, w = (i32)(a.par[h ? MO_RHAND : MO_LHAND] + 0.5f); Q t[15];
		if (w > 0 && w <= HP.n) for (i32 k = 0; k < 15; k++) t[k] = HP.q[w - 1][k];
		else {          // the recordings only know "index finger" and "the other three"
			f32 x[2] = { wrap(2 * at2(dot(v3(L[b + 2].x, L[b + 2].y, L[b + 2].z), D.curl[b + 2]), L[b + 2].w)) - 18 * G1, wrap(2 * at2(dot(v3(L[b + 4].x, L[b + 4].y, L[b + 4].z), D.curl[b + 4]), L[b + 4].w)) - 26 * G1 };
			for (i32 z = 0; z < 2; z++) x[z] = cl(x[z] > 0 ? x[z] / (44 * G1) : x[z] / ((z ? 20 : 14) * G1), -1.0f, 1.0f);
			for (i32 k = 0; k < 15; k++) { f32 v = x[k >= 3 && k < 6 ? 0 : 1]; t[k] = v >= 0 ? nlerp(HP.q[1][k], HP.q[2][k], v) : nlerp(HP.q[1][k], HP.q[0][k], -v); } }
		Q *f = a.fin[h]; for (i32 k = 0; k < 15; k++) { if (h) { t[k].y = -t[k].y; t[k].z = -t[k].z; } f[k] = a.fin_on ? nq(nlerp(f[k], t[k], go)) : t[k]; }
		Q o[14]; o[2] = f[0]; o[3] = f[2]; o[4] = f[5]; for (i32 k = 0; k < 9; k++) o[5 + k] = f[6 + k]; L[b + 1] = f[1]; L[b + 2] = f[3]; L[b + 3] = f[4];
		// the skin of the forearm follows the wrist half way, that of the shoulder keeps back
		i32 u = h ? 17 : 8; for (i32 z = 0; z < 2; z++) { V3 ax = nz(J[u + z + 1] - J[u + z]); Q q = L[z ? u + 2 : u]; f32 d = dot(v3(q.x, q.y, q.z), ax), m = rt(d * d + q.w * q.w), &s = a.tw[h * 2 + z], T = wrap(2 * at2(d, q.w)); T = s + wrap(T - s); if (ab(T) > 4.0f) T = wrap(T); T *= sm(cl((m - 0.25f) / 0.3f, 0, 1)); s = a.fin_on ? s + (T - s) * go : T; o[z] = axis(ax, (z ? 0.6f : -0.6f) * s); }
		f32 *e = a.ext + 56 * h; for (i32 k = 0; k < 14; k++) { e[k * 4] = o[k].x; e[k * 4 + 1] = o[k].y; e[k * 4 + 2] = o[k].z; e[k * 4 + 3] = o[k].w; }
	}
	a.fin_on = true;
}
void mo_step(int i, f32 dt) {
	OK(i); Actor &a = A[i]; if (dt < 0) return; if (a.mode == 1) match(a, dt); if (a.clip < 0) return; const Clip &c = D.c[a.clip]; f32 k = D.sc[a.fem];
	// ---- time and path
	f32 f0 = a.t, dc = dt * a.par[MO_RATE];
	if (a.mode == 1) {
		f32 w = mn(f0, (f32)(c.count - 2)), dx, dz, dy; travel(c, mx(w - 2, 0), mn(w + 3, (f32)(c.count - 1)), a.mir, dx, dz, dy); f32 T = (mn(w + 3, (f32)(c.count - 1)) - mx(w - 2, 0)) / c.fps, v = rt(dx * dx + dz * dz) / mx(T, 1e-3f) * k, u = rt(a.svx * a.svx + a.svz * a.svz), r = 1; if (v > 0.5f && u > 0.4f) r = cl(u / v, 0.82f, 1.32f); a.rate += (r - a.rate) * (1 - damp(0.08f, dt));
		f32 f1 = f0 + dc * c.fps * a.rate; f32 n = span(c); if (!cyclic(c)) f1 = mn(f1, n); travel(c, f0, f1, a.mir, dx, dz, dy); f32 e = damp(0.10f, dt); dx = dx * k + a.rvx * dt * k; dz = dz * k + a.rvz * dt * k; dy += a.rvy * dt; a.rvx *= e; a.rvz *= e; a.rvy *= e;
		f32 s = sn(a.ayaw), o = cs(a.ayaw); a.ax += dx * o + dz * s; a.az += -dx * s + dz * o; a.ayaw = wrap(a.ayaw + dy); if (cyclic(c) && f1 >= n) f1 -= n; a.t = f1;
		f32 gx = a.body.x - a.ax, gz = a.body.z - a.az, g = rt(gx * gx + gz * gz), m = g * (1 - damp(0.12f, dt)); m = mn(m, 0.45f * u * dt + 0.0006f); if (g > 1e-5f) { a.ax += gx / g * m; a.az += gz / g * m; g -= m; } f32 far = 0.16f + 0.05f * mn(u, 2.0f); if (g > far) { gx = a.body.x - a.ax; gz = a.body.z - a.az; f32 q = 1 - far / rt(gx * gx + gz * gz); a.ax += gx * q; a.az += gz * q; }
		f32 t = wrap(a.syaw - a.ayaw), y = t * (1 - damp(0.14f, dt)), lim = (0.5f * ab(a.sw) + 0.12f + 0.35f * mn(u, 2.0f)) * dt; y = cl(y, -lim, lim); a.ayaw = wrap(a.ayaw + y); t = wrap(a.syaw - a.ayaw); f32 most = a.up.lock && a.up.want > 0.5f ? 0.75f : 1.25f; if (ab(t) > most) a.ayaw = wrap(a.syaw - (t > 0 ? most : -most));
	} else {
		a.t = f0 + dc * c.fps * a.pace; f32 n = span(c); if (cyclic(c)) { if (a.t >= n) a.t -= n * fl(a.t / n); } else a.t = cl(a.t, 0, n); a.rvx = a.rvz = a.rvy = 0;
		f32 gx = a.body.x - a.ax, gz = a.body.z - a.az, e = damp(0.09f, dt), g = rt(gx * gx + gz * gz); if (g > 0.35f) e *= 0.35f / g; a.ax = a.body.x - gx * e; a.az = a.body.z - gz * e; a.ayaw = wrap(a.byaw - wrap(a.byaw - a.ayaw) * e);
	}
	// ---- the recorded pose with what is left of the one before
	Q q[NB]; V3 h; sample(c, a.t, a.mir, q, h, 0); if (a.moved) { Q t = axis(v3(0, 1, 0), -a.mvy); h = rot(t, h - a.mvd); q[0] = nq(t * q[0]); } if (dt > 0) { for (i32 b = 0; b < NB; b++) a.prev[b] = a.base[b]; a.phip = a.hip; a.pdt = dt; }
	{ f32 y = 2.0f * LN2 / (a.half + 1e-5f), e = ex(-y * dt); for (i32 b = 0; b < NB; b++) { V3 x = lg(a.off[b]), &v = a.offw[b]; if (dot(x, x) + dot(v, v) < 1e-9f) { a.base[b] = q[b]; a.off[b] = q4(0, 0, 0, 1); v = v3(0, 0, 0); continue; } V3 j = v + x * y; x = (x + j * dt) * e; v = (v - j * (y * dt)) * e; a.off[b] = xp(x); a.base[b] = nq(a.off[b] * q[b]); } decay(a.hoff, a.hoffv, a.half, dt); a.hip = h + a.hoff; }
	if (a.fresh) { a.fresh = false; for (i32 b = 0; b < NB; b++) { a.base[b] = a.prev[b] = q[b]; a.off[b] = q4(0, 0, 0, 1); a.offw[b] = v3(0, 0, 0); } a.hip = a.phip = h; a.hoff = a.hoffv = v3(0, 0, 0); }
	Q L[NB], G[NB]; V3 P[NB]; for (i32 b = 0; b < NB; b++) L[b] = a.base[b]; V3 hip = a.hip * k;
	// ---- the way somebody carries himself: hips, back, shoulders, how far the arms swing
	{ f32 on = a.mode == 1 || c.speed > 0.05f || (c.flags & (STAND | IDLE)) ? 1.0f : 0.0f; a.sty += (on - a.sty) * (1 - damp(0.15f, dt)); f32 w = a.sty; const f32 *p = a.par;
		if (w > 0.01f) {
			f32 g = (p[MO_SWAY] - 1) * w; if (ab(g) > 0.01f) { V3 up_ = rot(L[0], v3(0, 1, 0)), fw = rot(L[0], v3(0, 0, 1)); f32 rl = -at2(up_.x, up_.y), yw = at2(fw.x, fw.z); Q d = axis(v3(0, 1, 0), cl(yw * g * 0.6f, -0.2f, 0.2f)) * axis(v3(0, 0, 1), cl(rl * g, -0.16f, 0.16f)); Q was = L[0]; L[0] = nq(d * L[0]); L[1] = nq(inv(L[0]) * was * L[1]); }
			f32 ch = p[MO_CHEST] * w, hd = p[MO_HEAD] * w, sh = p[MO_SHOULD] * w; if (ab(ch) > 0.002f) { Q s = axis(v3(1, 0, 0), ch / 3); L[1] = s * L[1]; L[2] = s * L[2]; L[3] = s * L[3]; } if (ab(hd) > 0.002f) { L[4] = axis(v3(1, 0, 0), hd * 0.6f) * L[4]; L[5] = axis(v3(1, 0, 0), hd * 0.4f) * L[5]; }
			for (i32 z = 0; z < 2; z++) { i32 b = 7 + 9 * z; f32 m = z ? -1.0f : 1.0f; if (ab(sh) > 0.002f) L[b] = axis(v3(0, 1, 0), m * sh) * L[b]; f32 sw = 1 + (p[MO_SWING] - 1) * w; if (ab(sw - 1) > 0.01f) { L[b + 1] = arm_[z][0] * nq(xp(lg(pos(inv(arm_[z][0]) * L[b + 1])) * sw)); L[b + 2] = arm_[z][1] * nq(xp(lg(pos(inv(arm_[z][1]) * L[b + 2])) * mn(sw, 1.15f))); }
				f32 ad = p[MO_ABD] * w, el = p[MO_ELBOW] * w; if (ab(ad) > 0.002f) L[b + 1] = axis(v3(0, 0, 1), m * ad) * L[b + 1]; if (ab(el) > 0.002f) { V3 ax_ = rot(inv(L[b + 2]), v3(1, 0, 0)); L[b + 2] = L[b + 2] * axis(ax_, -el); } } } }
	// ---- the body leans into curves and speed changes over its feet
	{ f32 e = 1 - damp(0.09f, dt); a.bank += (a.par[MO_BANK] - a.bank) * e; a.pitch += (a.par[MO_PITCH] - a.pitch) * e; if (ab(a.bank) + ab(a.pitch) > 1e-3f) { Q t = axis(v3(0, 0, 1), -a.bank) * axis(v3(1, 0, 0), a.pitch); hip = rot(t, hip); L[0] = nq(nlerp(q4(0, 0, 0, 1), t, 0.8f) * L[0]); Q s = axis(v3(1, 0, 0), a.pitch * 0.25f); L[2] = nq(s * L[2]); L[4] = nq(axis(v3(1, 0, 0), -a.pitch * 0.5f) * axis(v3(0, 0, 1), a.bank * 0.5f) * L[4]); } }
	// ---- arms, back and head may do something of their own
	Up &u = a.up; { f32 s = dt / mx(u.fade, 0.01f); u.w = u.w < u.want ? mn(u.w + s, u.want) : mx(u.w - s, u.want); }
	if (u.w > 0.001f && u.clip >= 0) {
		const Clip &C = D.c[u.clip]; if (!u.sweep) { u.t += dc * C.fps * u.pace; if (!cyclic(C)) u.t = mn(u.t, span(C)); else if (u.t >= span(C)) u.t -= span(C); } Q s[NB], p[NB]; V3 hh; sample(C, u.t, 0, s, hh, 0);
		if (u.pclip >= 0) { u.pw -= dt / u.pfade; if (u.pw <= 0) u.pclip = -1; else { const Clip &O = D.c[u.pclip]; u.pt += u.sweep ? 0 : dt * O.fps; sample(O, u.pt, 0, p, hh, 0); f32 e = sm(u.pw); for (i32 b = 0; b < 25; b++) s[b] = slerp(s[b], p[b], e); } }
		f32 e = sm(u.w), off_ = cl(wrap(a.byaw - a.ayaw), -1.0f, 1.0f); for (i32 b = 1; b < 25; b++) { if (b == 6) continue; Q r = s[b]; if (b == 1 && u.lock) r = nq(inv(L[0]) * axis(v3(0, 1, 0), off_) * s[0] * r); L[b] = e < 0.999f ? slerp(L[b], r, e) : r; }
		a.kick *= damp(0.05f, dt); a.kicku *= damp(0.077f, dt); if (a.kick > 0.002f || a.kicku > 0.002f) { L[3] = axis(v3(1, 0, 0), -a.kick * 0.10f) * L[3]; L[18] = axis(v3(1, 0, 0), -a.kicku * 0.28f) * L[18]; }
	} else if (u.want < 0.5f) { u.clip = -1; u.pclip = -1; }
	a.twist += (a.par[MO_TWIST] - a.twist) * (1 - damp(0.05f, dt)); if (ab(a.twist) * u.w > 0.01f) for (i32 b = 1; b < 4; b++) L[b] = axis(v3(0, 1, 0), a.twist * u.w / 3) * L[b];
	a.slump += (a.par[MO_SLUMP] - a.slump) * (1 - damp(0.06f, dt)); if (a.slump > 0.01f) { L[1] = axis(v3(1, 0, 0), a.slump * 0.75f) * L[1]; L[4] = axis(v3(1, 0, 0), a.slump * 0.8f) * L[4]; }
	a.lean += (a.par[MO_LEAN] - a.lean) * (1 - damp(0.05f, dt)); if (ab(a.lean) > 0.01f) L[1] = axis(v3(0, 0, -1), a.lean) * L[1];
	// ---- head and eyes go ahead of the body, the chest follows a little
	{ f32 wx = 0, wy = 0; if (a.gz_on) { f32 s = sn(-a.ayaw), o = cs(-a.ayaw); V3 d = a.gzp - v3(a.ax, a.body.y + D.jt[a.fem][5].y, a.az); d = v3(d.x * o + d.z * s, d.y, -d.x * s + d.z * o); f32 y = at2(d.x, d.z); if (ab(y) < 2.0f) { wx = cl(y, -1.2f, 1.2f); wy = cl(-at2(d.y, rt(d.x * d.x + d.z * d.z)), -0.6f, 0.6f); } }
		spring(a.gx_, a.gvx, wx, 0.13f, dt); spring(a.gy_, a.gvy, wy, 0.13f, dt); if (ab(a.gx_) + ab(a.gy_) > 0.005f) { L[3] = axis(v3(0, 1, 0), a.gx_ * 0.14f) * L[3]; L[4] = axis(v3(0, 1, 0), a.gx_ * 0.36f) * axis(v3(1, 0, 0), a.gy_ * 0.4f) * L[4]; L[5] = axis(v3(0, 1, 0), a.gx_ * 0.45f) * axis(v3(1, 0, 0), a.gy_ * 0.6f) * L[5]; } }
	// ---- a blow runs through back and head as through a spring
	if (dot(a.jo, a.jo) + dot(a.jv, a.jv) + dot(a.jh, a.jh) + dot(a.jw, a.jw) > 1e-5f) {
		f32 t = mn(dt, 0.05f); i32 n = 1 + (i32)(t / 0.0085f); t /= n; for (i32 z = 0; z < n; z++) { a.jv = a.jv + (a.jo * -170.0f - a.jv * 11.0f) * t; a.jo = a.jo + a.jv * t; f32 l = len(a.jo); if (l > 0.62f) a.jo = a.jo * (0.62f / l); a.jw = a.jw + ((a.jh - a.jo * 0.6f) * -230.0f - a.jw * 11.0f) * t; a.jh = a.jh + a.jw * t; l = len(a.jh); if (l > 0.95f) a.jh = a.jh * (0.95f / l); }
		Q s = xp(a.jo * (1.0f / 3)), hd = xp(a.jh * 0.5f); for (i32 b = 1; b < 4; b++) L[b] = s * L[b]; L[4] = hd * L[4]; L[5] = hd * L[5];
	} else a.jo = a.jv = a.jh = a.jw = v3(0, 0, 0);
	a.jaw += (a.par[MO_TALK] - a.jaw) * (1 - damp(0.032f, dt)); if (a.jaw > 0.01f) L[6] = axis(v3(1, 0, 0), a.jaw * 0.30f) * L[6];
	for (i32 b = 0; b < NB; b++) L[b] = nq(L[b]); chain(L, hip, D.of[a.fem], NB - 1, G, P);
	// ---- left hand on a long gun
	{ f32 w = a.par[MO_IK] > 0.5f && u.want > 0.5f ? 1.0f : 0.0f; a.ik = a.ik < w ? mn(a.ik + dt * 6, w) : mx(a.ik - dt * 6, w); f32 e = a.ik * u.w;
		if (e > 0.01f) { const f32 *m = a.grip; V3 g = P[19] + rot(G[19], v3(m[9], m[10], m[11])); V3 bx = v3(m[0], m[1], m[2]), by = v3(m[3], m[4], m[5]), bz = v3(m[6], m[7], m[8]); f32 tr = bx.x + by.y + bz.z; Q r; if (tr > 0) { f32 s = rt(tr + 1) * 2; r = q4((by.z - bz.y) / s, (bz.x - bx.z) / s, (bx.y - by.x) / s, 0.25f * s); } else if (bx.x > by.y && bx.x > bz.z) { f32 s = rt(1 + bx.x - by.y - bz.z) * 2; r = q4(0.25f * s, (by.x + bx.y) / s, (bz.x + bx.z) / s, (by.z - bz.y) / s); } else if (by.y > bz.z) { f32 s = rt(1 + by.y - bx.x - bz.z) * 2; r = q4((by.x + bx.y) / s, 0.25f * s, (bz.y + by.z) / s, (bz.x - bx.z) / s); } else { f32 s = rt(1 + bz.z - bx.x - by.y) * 2; r = q4((bz.x + bx.z) / s, (bz.y + by.z) / s, 0.25f * s, (bx.y - by.x) / s); }
			Q hq = slerp(G[10], nq(G[19] * r), e); V3 T = lerp(P[10], g, e), S = P[8], E = P[9], W = P[10]; Q ua = G[8], fa = G[9]; V3 d = nz(T - S), pole = E - S; pole = pole - d * dot(pole, d); reach(S, E, W, T, pole, ua, fa); L[8] = nq(inv(G[7]) * ua); L[9] = nq(inv(ua) * fa); L[10] = nq(inv(fa) * hq); } }
	u8 con = contact(c, a.t, a.mir); feet(a, dt, G, P, L, con);
	if (a.par[MO_FINE] > 0.5f && HP.n > 2) fine(a, dt, L);
	for (i32 b = 0; b < NB; b++) { a.out[b] = L[b]; a.res[b * 4] = L[b].x; a.res[b * 4 + 1] = L[b].y; a.res[b * 4 + 2] = L[b].z; a.res[b * 4 + 3] = L[b].w; } f32 *r = a.res + NB * 4; r[0] = P[0].x; r[1] = P[0].y; r[2] = P[0].z; f32 dx = a.ax - a.body.x, dz = a.az - a.body.z, s = sn(-a.byaw), o = cs(-a.byaw); r[3] = dx * o + dz * s; r[4] = -dx * s + dz * o; r[5] = wrap(a.ayaw - a.byaw); r[6] = (f32)a.strike; r[7] = (f32)con;
	V3 ank[2], toe[2]; legs_of(L, P[0], D.of[a.fem], ank, toe, 0); for (i32 z = 0; z < 2; z++) { r[8 + z * 3] = ank[z].x; r[9 + z * 3] = ank[z].y; r[10 + z * 3] = ank[z].z; }
}
const f32 *mo_pose(int i) { return i >= 0 && i < MO_ACTORS && A[i].used ? A[i].res : 0; }
int mo_info(int i, f32 *o) { if (i < 0 || i >= MO_ACTORS || !A[i].used) return 0; Actor &a = A[i]; o[0] = (f32)a.clip; o[1] = a.t; o[2] = a.lastcost; o[3] = (f32)a.hops; o[4] = a.rate; o[5] = a.lk[0].lock; o[6] = a.lk[1].lock; o[7] = a.ax; o[8] = a.az; o[9] = a.ayaw; o[10] = (f32)a.mir; return 11; }
