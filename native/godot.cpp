// Makes the motion core known to the engine as the class "Motion". Plain extension interface, no binding library.
#include "gdextension_interface.h"
#include "motion.h"
#define NB MO_BONES
typedef void (*Fn)(const void *const *a, void *r);
enum { NIL = GDEXTENSION_VARIANT_TYPE_NIL, B = GDEXTENSION_VARIANT_TYPE_BOOL, I = GDEXTENSION_VARIANT_TYPE_INT, F = GDEXTENSION_VARIANT_TYPE_FLOAT, V = GDEXTENSION_VARIANT_TYPE_VECTOR3, V4 = GDEXTENSION_VARIANT_TYPE_VECTOR4, T = GDEXTENSION_VARIANT_TYPE_TRANSFORM3D, O = GDEXTENSION_VARIANT_TYPE_OBJECT, BY = GDEXTENSION_VARIANT_TYPE_PACKED_BYTE_ARRAY };
struct Method { const char *name; Fn fn; int ret; int n; int t[8]; };
static struct {
	GDExtensionInterfaceMemAlloc2 alloc; GDExtensionInterfaceMemFree2 release; GDExtensionInterfaceStringNameNewWithLatin1Chars sn; GDExtensionInterfaceStringNewWithLatin1Chars str; GDExtensionInterfaceClassdbRegisterExtensionClass5 reg; GDExtensionInterfaceClassdbRegisterExtensionClassMethod regm;
	GDExtensionInterfaceClassdbUnregisterExtensionClass unreg; GDExtensionInterfaceClassdbConstructObject2 make; GDExtensionInterfaceObjectSetInstance inst; GDExtensionInterfaceClassdbGetMethodBind bind; GDExtensionInterfaceObjectMethodBindPtrcall call; GDExtensionInterfaceVariantGetType type; GDExtensionInterfacePackedByteArrayOperatorIndexConst bytes;
	GDExtensionVariantFromTypeConstructorFunc from[40]; GDExtensionVariantGetInternalPtrFunc in[40]; GDExtensionClassLibraryPtr lib; GDExtensionMethodBindPtr setr, setp, getr, getp;
} G;
static uint64_t nMotion, nRef, nEmpty, sEmpty; static uint8_t *store;
#define INT(k) (int)(*(const int64_t *)a[k])
#define FLT(k) (float)(*(const double *)a[k])
#define BOO(k) (*(const uint8_t *)a[k] != 0)
#define VEC(k) ((const float *)a[k])
#define RI *(int64_t *)r
#define RF *(double *)r
static void apply(int id, GDExtensionObjectPtr sk, int hip) {
	const float *p = mo_pose(id); if (!p || !sk) return; int64_t b = 0; const void *pa[2] = { &b, p + NB * 4 }; if (hip) G.call(G.setp, sk, pa, 0); for (b = 0; b < NB; b++) { const void *ra[2] = { &b, p + b * 4 }; G.call(G.setr, sk, ra, 0); }
	const float *e = mo_extra(id); if (e) for (int k = 0; k < 28; k++) { b = NB + k; const void *ra[2] = { &b, e + k * 4 }; G.call(G.setr, sk, ra, 0); }
}
static void f_load(const void *const *a, void *r) { int n = INT(1); RI = 0; if (store) G.release(store, false); store = (uint8_t *)G.alloc((size_t)n + 64, false); if (!store) return; const uint8_t *s = G.bytes(a[0], 0); uint8_t *d = (uint8_t *)(((uintptr_t)store + 15) & ~(uintptr_t)15); __builtin_memcpy(d, s, (size_t)n); RI = mo_load(d, n); }
static void f_add(const void *const *a, void *r) { RI = mo_new(BOO(0)); }
static void f_drop(const void *const *a, void *) { mo_free(INT(0)); }
static void f_sex(const void *const *a, void *) { mo_sex(INT(0), BOO(1)); }
static void f_play(const void *const *a, void *) { mo_play(INT(0), INT(1), FLT(2), FLT(3), BOO(4)); }
static void f_cue(const void *const *a, void *r) { RF = mo_cue(INT(0), INT(1), FLT(2), FLT(3), INT(4), FLT(5), FLT(6)); }
static void f_rebase(const void *const *a, void *) { const float *v = VEC(1); mo_rebase(INT(0), v[0], v[1], v[2]); }
static void f_settle(const void *const *a, void *r) { mo_settle(INT(0), (float *)r); }
static void f_pace(const void *const *a, void *) { mo_pace(INT(0), FLT(1)); }
static void f_seek(const void *const *a, void *) { mo_seek(INT(0), FLT(1)); }
static void f_time(const void *const *a, void *r) { RF = mo_time(INT(0)); }
static void f_length(const void *const *a, void *r) { RF = mo_length(INT(0)); }
static void f_clip(const void *const *a, void *r) { RI = mo_clip(INT(0)); }
static void f_done(const void *const *a, void *r) { *(uint8_t *)r = mo_done(INT(0)) != 0; }
static void f_mode(const void *const *a, void *r) { RI = mo_mode(INT(0)); }
static void f_match(const void *const *a, void *) { mo_match(INT(0), (uint32_t)INT(1), FLT(2)); }
static void f_drive(const void *const *a, void *r) { mo_drive(INT(0), FLT(1), FLT(2), FLT(3), FLT(4), FLT(5), FLT(6)); float o[4] = { 0, 0, 0, 0 }; mo_get_drive(INT(0), o); for (int k = 0; k < 4; k++) ((float *)r)[k] = o[k]; }
static void f_body(const void *const *a, void *) { const float *p = VEC(1), *v = VEC(3); mo_body(INT(0), p[0], p[1], p[2], FLT(2), v[0], v[2]); }
static void f_state(const void *const *a, void *) { const float *v = VEC(1); mo_state(INT(0), v[0], v[2], FLT(2)); }
static void f_way(const void *const *a, void *r) { mo_way(INT(0), FLT(1), (float *)r); }
static void f_feet(const void *const *a, void *) { mo_feet(INT(0), FLT(1), FLT(2), FLT(3), VEC(4), VEC(5)); }
static void f_step(const void *const *a, void *r) { int id = INT(0); mo_step(id, FLT(1)); GDExtensionObjectPtr sk = *(GDExtensionObjectPtr const *)a[2]; if (sk) apply(id, sk, 1); const float *p = mo_pose(id); for (int k = 0; k < 4; k++) ((float *)r)[k] = p ? p[NB * 4 + 3 + k] : 0; }
static void f_ankle(const void *const *a, void *r) { const float *p = mo_pose(INT(0)); for (int k = 0; k < 3; k++) ((float *)r)[k] = p ? p[NB * 4 + 8 + INT(1) * 3 + k] : 0; }
static void f_up_play(const void *const *a, void *) { mo_up_play(INT(0), INT(1), FLT(2), BOO(3), FLT(4), BOO(5)); }
static void f_up_pose(const void *const *a, void *) { mo_up_pose(INT(0), INT(1), FLT(2), FLT(3), BOO(4)); }
static void f_up_stop(const void *const *a, void *) { mo_up_stop(INT(0), FLT(1)); }
static void f_up_get(const void *const *a, void *r) { RF = mo_up_get(INT(0), INT(1)); }
static void f_up_set(const void *const *a, void *) { mo_up_set(INT(0), INT(1), FLT(2)); }
static void f_put(const void *const *a, void *) { mo_set(INT(0), INT(1), FLT(2)); }
static void f_gaze(const void *const *a, void *) { const float *p = VEC(2); mo_gaze(INT(0), BOO(1), p[0], p[1], p[2]); }
static void f_grip(const void *const *a, void *) { const float *t = VEC(1); float m[12] = { t[0], t[3], t[6], t[1], t[4], t[7], t[2], t[5], t[8], t[9], t[10], t[11] }; mo_grip(INT(0), m); }
static void f_jolt(const void *const *a, void *) { const float *d = VEC(1); mo_jolt(INT(0), d[0], d[2], FLT(2), BOO(3)); }
static void f_grab(const void *const *a, void *) { GDExtensionObjectPtr sk = *(GDExtensionObjectPtr const *)a[1]; if (!sk) return; float p[NB * 4 + 4]; int64_t b = 0; const void *ga[1] = { &b }; G.call(G.getp, sk, ga, p + NB * 4); for (b = 0; b < NB; b++) G.call(G.getr, sk, ga, p + b * 4); mo_grab(INT(0), p); }
static void f_info(const void *const *a, void *r) { float o[16] = { 0 }; mo_info(INT(0), o); int k = INT(1); RF = k >= 0 && k < 16 ? o[k] : 0; }
static void f_hands(const void *const *a, void *) { const uint8_t *s = G.bytes(a[0], 0); if (s) mo_hands((const float *)s, INT(1)); }
static void f_rows(const void *const *, void *r) { RI = mo_rows(); }
static const Method M[] = {
	{ "load_moves", f_load, I, 2, { BY, I } }, { "add", f_add, I, 1, { B } }, { "drop", f_drop, NIL, 1, { I } }, { "sex", f_sex, NIL, 2, { I, B } }, { "play", f_play, NIL, 5, { I, I, F, F, B } }, { "cue", f_cue, F, 7, { I, I, F, F, I, F, F } }, { "rebase", f_rebase, NIL, 2, { I, V } }, { "pace", f_pace, NIL, 2, { I, F } }, { "seek", f_seek, NIL, 2, { I, F } }, { "time", f_time, F, 1, { I } }, { "length", f_length, F, 1, { I } }, { "clip", f_clip, I, 1, { I } }, { "done", f_done, B, 1, { I } }, { "mode", f_mode, I, 1, { I } },
	{ "roam", f_match, NIL, 3, { I, I, F } }, { "drive", f_drive, V4, 7, { I, F, F, F, F, F, F } }, { "body", f_body, NIL, 4, { I, V, F, V } }, { "state", f_state, NIL, 3, { I, V, F } }, { "way", f_way, V, 2, { I, F } }, { "settle", f_settle, V, 1, { I } }, { "feet", f_feet, NIL, 6, { I, F, F, F, V, V } }, { "step", f_step, V4, 3, { I, F, O } }, { "ankle", f_ankle, V, 2, { I, I } },
	{ "up_play", f_up_play, NIL, 6, { I, I, F, B, F, B } }, { "up_pose", f_up_pose, NIL, 5, { I, I, F, F, B } }, { "up_stop", f_up_stop, NIL, 2, { I, F } }, { "up_get", f_up_get, F, 2, { I, I } }, { "up_set", f_up_set, NIL, 3, { I, I, F } }, { "put", f_put, NIL, 3, { I, I, F } }, { "gaze", f_gaze, NIL, 3, { I, B, V } }, { "grip", f_grip, NIL, 2, { I, T } }, { "jolt", f_jolt, NIL, 4, { I, V, F, B } }, { "grab", f_grab, NIL, 2, { I, O } }, { "info", f_info, F, 2, { I, I } }, { "hands", f_hands, NIL, 2, { BY, I } }, { "rows", f_rows, I, 0, { 0 } },
};
enum { NM = sizeof(M) / sizeof(M[0]) };
static void ptr_call(void *u, GDExtensionClassInstancePtr, const GDExtensionConstTypePtr *a, GDExtensionTypePtr r) { ((const Method *)u)->fn(a, r); }
static void var_call(void *u, GDExtensionClassInstancePtr, const GDExtensionConstVariantPtr *a, GDExtensionInt n, GDExtensionVariantPtr ret, GDExtensionCallError *err) {
	const Method *m = (const Method *)u; if (n != m->n) { err->error = n < m->n ? GDEXTENSION_CALL_ERROR_TOO_FEW_ARGUMENTS : GDEXTENSION_CALL_ERROR_TOO_MANY_ARGUMENTS; err->expected = m->n; return; }
	const void *p[8]; union { int64_t i; double d; uint8_t b; } t[8]; void *none = 0;
	for (int k = 0; k < m->n; k++) {
		int want = m->t[k], got = (int)G.type(a[k]); if (got == want) { p[k] = G.in[want]((GDExtensionVariantPtr)a[k]); continue; }
		if (want == F && got == I) { t[k].d = (double)*(int64_t *)G.in[I]((GDExtensionVariantPtr)a[k]); p[k] = &t[k]; } else if (want == I && got == F) { t[k].i = (int64_t)*(double *)G.in[F]((GDExtensionVariantPtr)a[k]); p[k] = &t[k]; } else if (want == I && got == B) { t[k].i = *(uint8_t *)G.in[B]((GDExtensionVariantPtr)a[k]); p[k] = &t[k]; } else if (want == B && got == I) { t[k].b = *(int64_t *)G.in[I]((GDExtensionVariantPtr)a[k]) != 0; p[k] = &t[k]; } else if (want == O && got == NIL) p[k] = &none;
		else { err->error = GDEXTENSION_CALL_ERROR_INVALID_ARGUMENT; err->argument = k; err->expected = want; return; }
	}
	union { int64_t i; double d; uint8_t b; float f[4]; } r; r.f[0] = r.f[1] = r.f[2] = r.f[3] = 0; m->fn(p, &r); if (m->ret != NIL) G.from[m->ret](ret, &r); err->error = GDEXTENSION_CALL_OK;
}
static int dummy; static GDExtensionObjectPtr create(void *, GDExtensionBool) { GDExtensionObjectPtr o = G.make(&nRef); G.inst(o, &nMotion, &dummy); return o; }
static void destroy(void *, GDExtensionClassInstancePtr) {}
static GDExtensionMethodBindPtr method(const char *c, const char *m, int64_t hash) { uint64_t a, b; G.sn(&a, c, true); G.sn(&b, m, true); return G.bind(&a, &b, hash); }
static void start(void *, GDExtensionInitializationLevel lv) {
	if (lv != GDEXTENSION_INITIALIZATION_SCENE) return; G.sn(&nMotion, "Motion", true); G.sn(&nRef, "RefCounted", true); G.sn(&nEmpty, "", true); G.str(&sEmpty, "");
	G.setr = method("Skeleton3D", "set_bone_pose_rotation", 2823819782LL); G.setp = method("Skeleton3D", "set_bone_pose_position", 1530502735LL); G.getr = method("Skeleton3D", "get_bone_pose_rotation", 476865136LL); G.getp = method("Skeleton3D", "get_bone_pose_position", 711720468LL); if (!G.setr || !G.setp || !G.getr || !G.getp) return;
	GDExtensionClassCreationInfo5 ci; __builtin_memset(&ci, 0, sizeof(ci)); ci.is_exposed = true; ci.create_instance_func = create; ci.free_instance_func = destroy; G.reg(G.lib, &nMotion, &nRef, &ci);
	for (int k = 0; k < NM; k++) {
		uint64_t nm; G.sn(&nm, M[k].name, true); GDExtensionPropertyInfo ar[8], rv; GDExtensionClassMethodArgumentMetadata me[8]; for (int j = 0; j < 8; j++) { ar[j].type = (GDExtensionVariantType)M[k].t[j]; ar[j].name = &nEmpty; ar[j].class_name = &nEmpty; ar[j].hint = 0; ar[j].hint_string = &sEmpty; ar[j].usage = 6; me[j] = M[k].t[j] == I ? GDEXTENSION_METHOD_ARGUMENT_METADATA_INT_IS_INT64 : (M[k].t[j] == F ? GDEXTENSION_METHOD_ARGUMENT_METADATA_REAL_IS_DOUBLE : GDEXTENSION_METHOD_ARGUMENT_METADATA_NONE); } rv = ar[0]; rv.type = (GDExtensionVariantType)M[k].ret;
		GDExtensionClassMethodInfo mi; __builtin_memset(&mi, 0, sizeof(mi)); mi.name = &nm; mi.method_userdata = (void *)&M[k]; mi.call_func = var_call; mi.ptrcall_func = ptr_call; mi.method_flags = GDEXTENSION_METHOD_FLAGS_DEFAULT; mi.has_return_value = M[k].ret != NIL; mi.return_value_info = &rv; mi.return_value_metadata = GDEXTENSION_METHOD_ARGUMENT_METADATA_NONE; mi.argument_count = (uint32_t)M[k].n; mi.arguments_info = ar; mi.arguments_metadata = me; G.regm(G.lib, &nMotion, &mi);
	}
}
static void stop(void *, GDExtensionInitializationLevel lv) { if (lv == GDEXTENSION_INITIALIZATION_SCENE) { G.unreg(G.lib, &nMotion); if (store) { G.release(store, false); store = 0; } } }
#define GET(f, n) if (!(*(void **)&G.f = (void *)gp(n))) return false
extern "C" MO_API GDExtensionBool motion_init(GDExtensionInterfaceGetProcAddress gp, GDExtensionClassLibraryPtr lib, GDExtensionInitialization *in) {
	G.lib = lib; GET(alloc, "mem_alloc2"); GET(release, "mem_free2"); GET(sn, "string_name_new_with_latin1_chars"); GET(str, "string_new_with_latin1_chars"); GET(reg, "classdb_register_extension_class5"); GET(regm, "classdb_register_extension_class_method"); GET(unreg, "classdb_unregister_extension_class"); GET(make, "classdb_construct_object2"); GET(inst, "object_set_instance"); GET(bind, "classdb_get_method_bind"); GET(call, "object_method_bind_ptrcall"); GET(type, "variant_get_type"); GET(bytes, "packed_byte_array_operator_index_const");
	GDExtensionInterfaceGetVariantFromTypeConstructor fr = (GDExtensionInterfaceGetVariantFromTypeConstructor)(void *)gp("get_variant_from_type_constructor"); GDExtensionInterfaceGetVariantGetInternalPtrFunc ig = (GDExtensionInterfaceGetVariantGetInternalPtrFunc)(void *)gp("variant_get_ptr_internal_getter"); if (!fr || !ig) return false;
	static const int ty[] = { B, I, F, V, V4, T, O, BY }; for (int t : ty) { G.from[t] = fr((GDExtensionVariantType)t); G.in[t] = ig((GDExtensionVariantType)t); }
	in->minimum_initialization_level = GDEXTENSION_INITIALIZATION_SCENE; in->userdata = 0; in->initialize = start; in->deinitialize = stop; return true;
}
