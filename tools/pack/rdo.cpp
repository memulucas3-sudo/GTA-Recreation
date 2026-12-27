// Encodes pictures as ASTC so that the package gets small: among equally good blocks the encoder prefers the ones that repeat what came before.
// How far it may go is chosen for every picture by itself: noisy surfaces hide more than calm ones.
//   rdo <block 4|8> <strength> <threads> <in: raw RGBA8 of all levels, picture after picture> <out: blocks> w h levels pictures
// Needs ARM's astcenc 6 (Apache 2.0): g++ -O3 -std=c++17 rdo.cpp -I<astcenc>/Source <astcenc>/build/Source/libastcenc-avx2-static.a -lpthread -lz -o rdo
#include "astcenc.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>
#include <zlib.h>
typedef std::vector<unsigned char> Bytes;
static int B, T;
static const astcenc_swizzle SW { ASTCENC_SWZ_R, ASTCENC_SWZ_G, ASTCENC_SWZ_B, ASTCENC_SWZ_A };
struct Coder {
	astcenc_context *c = nullptr;
	explicit Coder(float lambda) {
		astcenc_config k; unsigned f = lambda > 0 ? ASTCENC_FLG_USE_LZ_RDO : 0;
		if (astcenc_config_init(ASTCENC_PRF_LDR, B, B, 1, ASTCENC_PRE_MEDIUM, f, &k) != ASTCENC_SUCCESS) { puts("config"); exit(1); }
		if (lambda > 0) k.lz_rdo_lambda = lambda;
		if (astcenc_context_alloc(&k, T, &c, nullptr) != ASTCENC_SUCCESS) { puts("context"); exit(1); }
	}
	~Coder() { astcenc_context_free(c); }
	size_t size(int w, int h) { return size_t((w + B - 1) / B) * ((h + B - 1) / B) * 16; }
	void pack(const unsigned char *p, int w, int h, Bytes &out) {
		out.assign(size(w, h), 0); void *sl = (void *)p; astcenc_image im{}; im.dim_x = w; im.dim_y = h; im.dim_z = 1; im.data_type = ASTCENC_TYPE_U8; im.data = &sl; std::vector<std::thread> q;
		for (int t = 0; t < T; t++) q.emplace_back([&, t] { astcenc_compress_image(c, &im, &SW, out.data(), out.size(), t); });
		for (auto &t : q) t.join();
		astcenc_compress_reset(c);
	}
	double error(const unsigned char *p, int w, int h, const Bytes &in) {
		Bytes d(size_t(w) * h * 4); void *sl = d.data(); astcenc_image im{}; im.dim_x = w; im.dim_y = h; im.dim_z = 1; im.data_type = ASTCENC_TYPE_U8; im.data = &sl; std::vector<std::thread> q;
		for (int t = 0; t < T; t++) q.emplace_back([&, t] { astcenc_decompress_image(c, in.data(), in.size(), &im, &SW, t); });
		for (auto &t : q) t.join();
		astcenc_decompress_reset(c); double s = 0; for (size_t i = 0; i < d.size(); i++) { double e = double(d[i]) - p[i]; s += e * e; }
		return s / d.size();
	}
};
static double db(double mse) { return mse < 1e-9 ? 99.0 : 10.0 * std::log10(65025.0 / mse); }
static size_t zipped(const Bytes &b) { uLongf n = compressBound(b.size()); Bytes o(n); compress2(o.data(), &n, b.data(), b.size(), 6); return n; }
int main(int n, char **a) {
	B = atoi(a[1]); double S = atof(a[2]); T = atoi(a[3]); int W = atoi(a[6]), H = atoi(a[7]), L = atoi(a[8]), N = atoi(a[9]); FILE *f = fopen(a[4], "rb"), *o = fopen(a[5], "wb"); Coder plain(0);
	for (int i = 0; i < N; i++) {
		std::vector<Bytes> P; int w = W, h = H;
		for (int l = 0; l < L; l++) { P.emplace_back(size_t(w) * h * 4); if (fread(P[l].data(), 1, P[l].size(), f) != P[l].size()) { puts("short"); return 1; } w = w > 1 ? w / 2 : 1; h = h > 1 ? h / 2 : 1; }
		Bytes b0; plain.pack(P[0].data(), W, H, b0); double p0 = db(plain.error(P[0].data(), W, H, b0)); size_t z0 = zipped(b0);
		// how much may be lost: little where the picture is hard to encode anyway, more where it is far better than an eye can see
		double drop = S * std::fmin(std::fmax(1.8 + (p0 - 36.0) * 0.45, 1.6), 9.0), lo = 0, hi = 0, best = 0, p1 = p0; Bytes keep = b0;
		if (S > 0) {
			double x = 90;
			for (int k = 0; k < 6; k++) {
				Coder c(x); Bytes b; c.pack(P[0].data(), W, H, b); double p = db(c.error(P[0].data(), W, H, b));
				if (p >= p0 - drop) { lo = x; if (x > best) { best = x; keep = b; p1 = p; } if (p < p0 - drop + 0.25) break; } else hi = x;
				x = hi > 0 ? (lo > 0 ? std::sqrt(lo * hi) : hi * 0.45) : x * 2.2; if (x > 1500) break;
			}
		}
		size_t z = zipped(keep), all = 0; fwrite(keep.data(), 1, keep.size(), o); w = W; h = H; Coder *c = nullptr;
		for (int l = 0; l < L; l++) {
			if (l > 0) {
				if (l == 1 || l == 3) { delete c; float x = float(best * (l == 1 ? 0.8 : 0.5)); c = new Coder(x > 1 ? x : 0); }
				Bytes b; (w >= 16 && h >= 16 ? *c : plain).pack(P[l].data(), w, h, b); fwrite(b.data(), 1, b.size(), o); all += zipped(b);
			}
			w = w > 1 ? w / 2 : 1; h = h > 1 ? h / 2 : 1;
		}
		delete c; printf("%d %.1f %.2f %.2f %zu %zu %zu\n", i, best, p0, p1, z0, z, all); fflush(stdout);
	}
	fclose(f); fclose(o); return 0;
}
